Shader "BRANCH/Env/BridgeRiftSealV7"
{
    Properties
    {
        [Header(V8 Bridge Area Pure Cool Cyan Organic Cracks Zero Textures)]
        [HDR] _CoreCyanColor("Hot Inner Glacial Cyan Core", Color) = (0.80, 0.98, 1.00, 1)
        [HDR] _EdgeCyanColor("Primary Cool Cyan Fissure", Color) = (0.18, 0.87, 1.00, 1)
        _DeepVoidColor("Outer Recessed Glacier Depth", Color) = (0.03, 0.28, 0.44, 1)

        [Header(Organic Variable Width Fracture And Calm Valorant Pulse)]
        _GlowIntensity("Bloom Safe Cool Cyan Glow", Range(0.4, 2.0)) = 1.24
        _PulseSpeed("Gentle Rift Breath Speed", Float) = 1.10
        _PulseAmplitude("Rift Breath Amplitude", Range(0.0, 0.35)) = 0.12
        _FlowScale("World Rift Shimmer Frequency", Float) = 3.4
        _CoreWidth("Base Crack Core Width", Range(0.15, 0.85)) = 0.44
        _WidthVarStrength("Organic Pinch Pool Variation", Range(0.0, 0.65)) = 0.42
        _CrackMeander("Organic Center Fracture Shift", Range(0.0, 0.30)) = 0.14
        _FresnelPower("Dimensional Edge Fresnel Power", Range(1.0, 5.0)) = 2.4
    }

    SubShader
    {
        // V8 Ancestral Bridge Area Pure Cool-Tone Cyan Irregular Fracture Crack Shader:
        // - 0 textures (+0.00 MB VRAM), 0 Depth/Opaque reads, 100% SRP Batcher compatible (CB=1)!
        // - Queue Geometry+6 (2006) + Offset -1, -1 -> zero floor z-fighting, crisp 3D recess depth!
        // - Strictly pure cool-tone cyan ramp (#CCFAFF -> #2EDEFF -> #084770, ZERO purple/violet!)
        // - 3-octave world-space pinch/pool width variation + center meander + fwidth AA (no thin-line crawl!).
        Tags
        {
            "RenderPipeline" = "UniversalPipeline"
            "RenderType" = "Opaque"
            "Queue" = "Geometry+6"
            "IgnoreProjector" = "True"
        }
        LOD 150

        HLSLINCLUDE
        #include "Includes/BranchCommon.hlsl"

        CBUFFER_START(UnityPerMaterial)
            half4 _CoreCyanColor;
            half4 _EdgeCyanColor;
            half4 _DeepVoidColor;
            half  _GlowIntensity;
            float _PulseSpeed;
            half  _PulseAmplitude;
            float _FlowScale;
            half  _CoreWidth;
            half  _WidthVarStrength;
            half  _CrackMeander;
            half  _FresnelPower;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "BridgeRiftForward"
            Tags { "LightMode" = "UniversalForward" }

            ZWrite On
            Cull Back
            Offset -1, -1

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex RiftVert
            #pragma fragment RiftFrag

            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                float2 uv         : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv         : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                half3  normalWS   : TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings RiftVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                VertexPositionInputs posInputs = GetVertexPositionInputs(input.positionOS.xyz);
                output.positionCS = posInputs.positionCS;
                output.positionWS = posInputs.positionWS;
                output.normalWS   = half3(TransformObjectToWorldNormal(input.normalOS));
                output.uv         = input.uv;
                return output;
            }

            half4 RiftFrag(Varyings input) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half3 n = NormalizeNormalPerPixel(input.normalWS);
                half3 v = GetWorldSpaceNormalizeViewDir(input.positionWS);
                half ndv = saturate(dot(n, v));
                half fresnel = half(pow(max(0.0001, 1.0 - float(ndv)), float(_FresnelPower)));

                // Gentle traveling cool-cyan shimmer along jagged fracture cracks & Splitter tip vein
                float t = _Time.y * _PulseSpeed;
                float wCoord = (input.positionWS.x * 1.13 + input.positionWS.z * 0.91 + input.positionWS.y * 1.47) * _FlowScale;
                half waveA = half(sin(wCoord - t * 1.75) * 0.5 + 0.5);
                half waveB = half(cos(wCoord * 1.62 + t * 1.05 + sin(wCoord * 0.45)) * 0.5 + 0.5);
                half shimmer = waveA * 0.58h + waveB * 0.42h;
                half breath  = (1.0h - _PulseAmplitude) + _PulseAmplitude * half(sin(t * 1.95 + waveA * 1.35) * 0.5 + 0.5);

                // V8 Organic irregular variable-width fracture modulation (world-space prime wavelengths)
                // Works alongside jagged varying-width geometry so zero straight ruler lines exist!
                float pA = input.positionWS.x * 2.17 + input.positionWS.z * 1.73;
                float pB = input.positionWS.x * 4.61 - input.positionWS.z * 3.89;
                float pC = input.positionWS.x * 0.91 + input.positionWS.z * 1.29;

                half meander   = half(sin(pA) * 0.55 + cos(pB + sin(pC) * 1.40) * 0.45) * _CrackMeander;
                half widthWave = half(sin(pC * 1.35 + cos(pA * 0.72)) * 0.52 + cos(pB * 0.68) * 0.48);
                half effCoreW  = clamp(_CoreWidth * (1.0h + widthWave * _WidthVarStrength), 0.14h, 0.78h);

                // Cross-crack distance (U=0..1 across width w/ 0.5 center, V=0..N along length) + fwidth AA guard
                half uCentered = half(frac(input.uv.x)) - 0.5h + meander;
                half crossDist = saturate(abs(uCentered) * 2.0h);
                half aa = max(half(fwidth(crossDist)), 0.035h);

                half coreEdge = clamp(effCoreW * (0.88h + shimmer * 0.20h), 0.12h, 0.90h);
                half coreMask = 1.0h - smoothstep(max(coreEdge - aa * 1.5h, 0.0h), min(coreEdge + aa * 1.5h, 0.98h), crossDist);
                half midMask  = 1.0h - smoothstep(max(effCoreW * 0.75h - aa, 0.04h), min(0.95h + aa, 1.0h), crossDist);

                // Pure cool-tone cyan ramp: deep cold glacier teal (#084770) -> electric cool cyan (#2EDEFF) -> icy core (#CCFAFF)
                half3 col = lerp(_DeepVoidColor.rgb, _EdgeCyanColor.rgb, saturate(midMask * 0.88h + fresnel * 0.36h + shimmer * 0.18h));
                col = lerp(col, _CoreCyanColor.rgb, saturate(coreMask * (0.82h + shimmer * 0.18h) + ndv * 0.12h * coreMask));
                col = lerp(col, _EdgeCyanColor.rgb * 1.06h, fresnel * 0.28h * (1.0h - coreMask * 0.6h));

                // Bloom-safe calm glow cap so 1.30m heroes remain razor-readable directly over Bridge A & B!
                col = min(col * (_GlowIntensity * breath), half3(1.38h, 1.52h, 1.60h));
                col = BranchApplyHeightFog(col, input.positionWS);

                return half4(col, 1.0h);
            }
            ENDHLSL
        }

        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }

            ZWrite On
            ColorMask R
            Cull Back
            Offset -1, -1

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex RiftDepthVert
            #pragma fragment RiftDepthFrag

            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            struct Attributes { float4 positionOS : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings   { float4 positionCS : SV_POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID UNITY_VERTEX_OUTPUT_STEREO };

            Varyings RiftDepthVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                return output;
            }

            half RiftDepthFrag(Varyings input) : SV_TARGET
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                return input.positionCS.z;
            }
            ENDHLSL
        }
    }

    FallBack Off
}
