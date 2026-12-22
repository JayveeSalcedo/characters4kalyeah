Shader "BRANCH/VFX/FountainJet"
{
    Properties
    {
        [Header(Translucent Scrolling Aerated Fountain Water Ribbon)]
        _WaterTint("Translucent Aqua Stream Tint", Color) = (0.28, 0.64, 0.76, 1)
        _FrothColor("Aerated Sunlit Froth Highlight", Color) = (0.98, 0.94, 0.86, 1)
        _BaseOpacity("Core Stream Translucency", Range(0.05, 0.85)) = 0.34
        _FrothOpacity("Peak Aerated Froth Opacity", Range(0.20, 0.98)) = 0.78

        [Header(Scrolling Flow Streaks and Splash Impact)]
        _FlowSpeed("Downward Stream Scroll Speed", Float) = 2.65
        _StreakScale("Water Streak Density UV XY", Vector) = (5.5, 4.2, 0, 0)
        _SplashBoost("Impact Splash Foam Boost", Range(0.0, 1.0)) = 0.55
        _EdgeSoftness("Lateral Ribbon Feather Power", Range(0.4, 2.5)) = 0.85
        _FresnelPower("Grazing Rim Sparkle Power", Range(1.0, 5.0)) = 2.4
    }

    SubShader
    {
        // Lightweight Mobile Alpha-Blended Scrolling Aerated Fountain Jet Ribbon:
        // Replaces opaque toothpaste tubes (Shot3) with translucent sparkling water!
        // ZERO _CameraDepthTexture copies, ZERO texture fetches, 100% SRP Batcher & Instancing compatible!
        Tags
        {
            "RenderPipeline" = "UniversalPipeline"
            "RenderType" = "Transparent"
            "Queue" = "Transparent"
            "IgnoreProjector" = "True"
        }
        LOD 100

        HLSLINCLUDE
        #include "Includes/BranchCommon.hlsl"

        CBUFFER_START(UnityPerMaterial)
            half4  _WaterTint;
            half4  _FrothColor;
            float4 _StreakScale;
            half   _BaseOpacity;
            half   _FrothOpacity;
            float  _FlowSpeed;
            half   _SplashBoost;
            half   _EdgeSoftness;
            half   _FresnelPower;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "FountainJetForward"
            Tags { "LightMode" = "UniversalForward" }

            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex JetVert
            #pragma fragment JetFrag

            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                float2 uv         : TEXCOORD0; // uv.x = across ribbon width [0..1], uv.y = spout (0) -> basin splash (1)
                half4  color      : COLOR;     // R = extra foam boost, A = opacity mask
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv         : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                half3  normalWS   : TEXCOORD2;
                half4  color      : TEXCOORD3;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings JetVert(Attributes input)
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
                output.color      = input.color;
                return output;
            }

            half4 JetFrag(Varyings input, bool isFrontFace : SV_IsFrontFace) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half uvX = saturate(half(input.uv.x));
                half uvY = saturate(half(input.uv.y));

                // 1. Soft lateral ribbon feathering + spout-to-basin longitudinal envelope (NO rigid pipe edges!)
                half lateralArch = sin(uvX * 3.14159265h);
                half lateralFade = half(pow(max(0.0001, float(lateralArch)), float(_EdgeSoftness)));
                half spoutFade   = smoothstep(0.0h, 0.08h, uvY);
                half basinFade   = smoothstep(1.0h, 0.86h, uvY);
                half envelope    = lateralFade * spoutFade * basinFade;
                if (envelope <= 0.01h)
                    discard;

                // 2. Dual-layer downward scrolling aerated water streaks with fwidth() band-limiting (ZERO shimmer!)
                float t = _Time.y * _FlowSpeed;
                float2 flowUV1 = float2(input.uv.x * _StreakScale.x, input.uv.y * _StreakScale.y - t);
                float2 flowUV2 = float2(input.uv.x * (_StreakScale.x * 1.65) + 1.37, input.uv.y * (_StreakScale.y * 1.45) - t * 1.42);

                half fw1 = max(half(length(fwidth(flowUV1))), 0.01h);
                half band1 = 1.0h - smoothstep(0.45h, 1.35h, fw1);

                half strand1 = half(sin(flowUV1.x * 6.28318 + sin(flowUV1.y * 3.14159) * 0.85) * 0.5 + 0.5);
                half strand2 = half(cos(flowUV2.x * 6.28318 - cos(flowUV2.y * 4.71239) * 0.70) * 0.5 + 0.5);
                half droplets = saturate(strand1 * 0.58h + strand2 * 0.42h);
                droplets = lerp(0.5h, smoothstep(0.22h, 0.82h, droplets), band1);

                // Aerated white foam concentrates along core stream, top spout lip, and basin impact zone!
                half spoutFoam  = 1.0h - smoothstep(0.02h, 0.24h, uvY);
                half splashZone = smoothstep(0.68h, 0.94h, uvY) * _SplashBoost;
                half frothMask  = saturate(droplets * 0.68h + spoutFoam * 0.35h + splashZone + (input.color.r - 0.5h) * 0.25h);

                // 3. Soft sunset Fresnel catchlight across curved water arc
                half3 n = NormalizeNormalPerPixel(isFrontFace ? input.normalWS : -input.normalWS);
                half3 v = GetWorldSpaceNormalizeViewDir(input.positionWS);
                half ndv = saturate(dot(n, v));
                half fresnel = half(pow(max(0.0001, 1.0 - float(ndv)), float(_FresnelPower)));

                half3 streamCol = lerp(_WaterTint.rgb, _FrothColor.rgb, saturate(frothMask * 0.85h + fresnel * 0.35h));
                half  alpha     = saturate(lerp(_BaseOpacity, _FrothOpacity, frothMask) * envelope * input.color.a);

                streamCol = BranchApplyHeightFog(streamCol, input.positionWS);
                return half4(streamCol, alpha);
            }
            ENDHLSL
        }
    }

    FallBack Off
}
