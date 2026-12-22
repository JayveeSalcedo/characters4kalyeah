Shader "BRANCH/Env/BridgeUnderGlowV7"
{
    Properties
    {
        [Header(V8 Pure Cool Tone Cyan Under Plate Perimeter Rift Glow)]
        [HDR] _CoreCyanColor("Under Lip Bright Cool Cyan Core", Color) = (0.45, 0.95, 1.00, 1)
        [HDR] _OuterCyanColor("Outward Glacier Cyan Floor Spill", Color) = (0.07, 0.70, 0.96, 1)

        [Header(Exponential Outward Spill Zero Hard Outer Border)]
        _GlowIntensity("Bloom Safe Peak HDR Intensity", Range(0.4, 1.6)) = 1.28
        _CoreOpacity("Under Lip Core Opacity V Near 0", Range(0.2, 0.98)) = 0.84
        _SpillStrength("Outward Ground Light Bleed Strength", Range(0.1, 1.2)) = 0.64
        _CoreFalloff("Inner Cyan Core Tightness", Range(3.0, 16.0)) = 8.4
        _SpillFalloff("Outward Exponential Decay Rate", Range(1.5, 8.0)) = 3.5
        _PulseSpeed("Perimeter Traveling Shimmer Speed", Float) = 1.15
        _PulseAmplitude("Rift Breath Modulation", Range(0.0, 0.35)) = 0.14
        _WaveScale("Perimeter Shimmer Frequency", Float) = 2.4
    }

    SubShader
    {
        // V8 Pure Cool-Tone Cyan Outward Perimeter Under-Glow Skirt for Thick Silver Bridge A & B Plates:
        // - 0 textures (+0.00 MB VRAM), 0 Depth/Opaque reads, 100% SRP Batcher compatible (CB=1)!
        // - Premultiplied Alpha (Blend One OneMinusSrcAlpha) at Queue Transparent-8 (2992) + Offset -1, -1:
        //   crisp icy #CCFAFF/#73F2FF cool-cyan under silver overhang (V=0) -> smooth #12B3F5/#0A78B8
        //   glacier-cyan floor seep (ZERO purple/violet/magenta!) -> strictly 0.000 alpha before outer V=1 edge!
        Tags
        {
            "RenderPipeline" = "UniversalPipeline"
            "RenderType" = "Transparent"
            "Queue" = "Transparent-8"
            "IgnoreProjector" = "True"
        }
        LOD 100

        HLSLINCLUDE
        #include "Includes/BranchCommon.hlsl"

        CBUFFER_START(UnityPerMaterial)
            half4 _CoreCyanColor;
            half4 _OuterCyanColor;
            half  _GlowIntensity;
            half  _CoreOpacity;
            half  _SpillStrength;
            half  _CoreFalloff;
            half  _SpillFalloff;
            float _PulseSpeed;
            half  _PulseAmplitude;
            float _WaveScale;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "BridgeUnderGlowForward"
            Tags { "LightMode" = "UniversalForward" }

            Blend One OneMinusSrcAlpha
            ZWrite Off
            Cull Off
            Offset -1, -1

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex UnderGlowVert
            #pragma fragment UnderGlowFrag

            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv         : TEXCOORD0; // U = 0..N along perimeter run, V = 0 under silver lip -> 1 outer edge (0.42m)
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv         : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings UnderGlowVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                VertexPositionInputs posInputs = GetVertexPositionInputs(input.positionOS.xyz);
                output.positionCS = posInputs.positionCS;
                output.positionWS = posInputs.positionWS;
                output.uv         = input.uv;
                return output;
            }

            half4 UnderGlowFrag(Varyings input) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half v = half(saturate(input.uv.y));
                // Hard outer-edge smooth dissolve: strictly 0.000 before V=1 so ZERO hard quad border ever shows!
                half outerFade = smoothstep(1.0h, 0.72h, v);
                if (outerFade <= 0.001h)
                    discard;

                // Gentle traveling cool-cyan shimmer along the outer silver plate perimeter (U = 0..N)
                float t = _Time.y * _PulseSpeed;
                float uPhase = input.uv.x * _WaveScale;
                float wPhase = (input.positionWS.x * 0.93 + input.positionWS.z * 1.17) * 1.65;
                half waveA   = half(sin(uPhase - t * 1.70) * 0.5 + 0.5);
                half waveB   = half(cos(wPhase + t * 1.10 + sin(uPhase * 0.5)) * 0.5 + 0.5);
                half shimmer = waveA * 0.58h + waveB * 0.42h;
                half breath  = (1.0h - _PulseAmplitude) + _PulseAmplitude * half(sin(t * 1.90 + waveA * 1.45) * 0.5 + 0.5);

                // Exponential under-lip cyan core (V=0) -> soft outward glacier-cyan floor bleed (V=0.15..0.85)
                half vSoft    = saturate(v + (0.5h - shimmer) * (0.055h * v * (1.0h - v)));
                half coreMask = half(exp(-float(vSoft) * float(_CoreFalloff))) * outerFade;
                half spill    = half(exp(-float(vSoft) * float(_SpillFalloff))) * outerFade;

                // Pure cool-tone cyan gradient (ZERO purple/violet/magenta!):
                // deep glacier cyan (#0A78B8) -> vibrant cool cyan (#12B3F5) -> electric cyan (#73F2FF) -> crisp white-cyan lip (#CCFAFF)
                half3 deepCyan = _OuterCyanColor.rgb * half3(0.55h, 0.74h, 0.88h);
                half  midMix   = smoothstep(0.05h, 0.45h, spill);
                half  cyanMix  = smoothstep(0.08h, 0.65h, coreMask);
                half  hotLip   = smoothstep(0.68h, 0.96h, coreMask);
                half3 glowCol  = lerp(deepCyan, _OuterCyanColor.rgb, midMix);
                glowCol        = lerp(glowCol, _CoreCyanColor.rgb, cyanMix);
                glowCol        = lerp(glowCol, half3(0.80h, 0.98h, 1.00h), hotLip * 0.45h);
                half  hdrScale = min(_GlowIntensity * breath * (0.90h + shimmer * 0.20h), 1.42h);

                // Premultiplied alpha: crisp luminous cool-cyan tucked under silver overhang + soft floor light bleed
                half alphaOut   = saturate(coreMask * _CoreOpacity + spill * 0.24h);
                half3 premulRGB = glowCol * (hdrScale * (coreMask * 0.86h + spill * _SpillStrength));
                premulRGB       = min(premulRGB, half3(1.36h, 1.48h, 1.54h));

                // Distance fade into horizon haze cleanly without lifting distant additive edges
                float camDist  = length(_WorldSpaceCameraPos - input.positionWS);
                half distAtten = 1.0h - half(saturate((camDist - 46.0) * (1.0 / 34.0)));
                return half4(premulRGB * distAtten, alphaOut * distAtten);
            }
            ENDHLSL
        }
    }

    FallBack Off
}
