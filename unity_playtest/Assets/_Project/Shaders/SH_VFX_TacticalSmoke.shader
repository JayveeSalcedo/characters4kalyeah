Shader "BRANCH/VFX/TacticalSmoke"
{
    Properties
    {
        [Header(Valorant Crisp Hollow Smoke Orb Zero Particle Overdraw)]
        _OuterCoreColor("Outer Smoke Core Color", Color) = (0.20, 0.24, 0.34, 1)
        _OuterLitColor("Outer Sunlit Rim Color", Color) = (0.64, 0.58, 0.62, 1)
        [HDR] _EdgeAccentColor("Faction Rim Accent Color", Color) = (0.32, 0.85, 0.96, 1)
        _InnerDomeColor("Inside Hollow Dome Color", Color) = (0.15, 0.17, 0.24, 1)
        _InnerAlpha("Inside Hollow Opacity", Range(0.4, 0.98)) = 0.88

        [Header(Stylized Billow Motion and Edge)]
        _SwirlSpeed("Billow Swirl Speed", Float) = 0.45
        _SwirlScale("Billow Frequency", Float) = 1.65
        _DisplaceAmp("Vertex Billow Amplitude", Range(0.0, 0.2)) = 0.06
        _RimPower("Outer Rim Power", Range(1.0, 5.0)) = 2.2
        _RimStrength("Outer Rim Intensity", Range(0.0, 1.2)) = 0.48
        _FadeProgress("Spawn or Dissolve Progress", Range(0.0, 1.0)) = 1.0
    }

    SubShader
    {
        // Pass 1 = 100% Opaque Outer Shell (ZWrite On, ZERO TBDR transparent overdraw!)
        // Pass 2 = Inside Hollow Shell (Cull Front, renders clean interior dome when inside!)
        Tags
        {
            "RenderPipeline" = "UniversalPipeline"
            "RenderType" = "Opaque"
            "Queue" = "Geometry+100"
            "IgnoreProjector" = "True"
        }
        LOD 150

        HLSLINCLUDE
        #include "Includes/BranchCommon.hlsl"

        CBUFFER_START(UnityPerMaterial)
            half4 _OuterCoreColor;
            half4 _OuterLitColor;
            half4 _EdgeAccentColor;
            half4 _InnerDomeColor;
            half  _InnerAlpha;
            float _SwirlSpeed;
            float _SwirlScale;
            float _DisplaceAmp;
            half  _RimPower;
            half  _RimStrength;
            half  _FadeProgress;
        CBUFFER_END

        half SmokeBillowNoise(float3 p, float t)
        {
            float3 a = p * _SwirlScale + float3(t, -t * 0.7, t * 0.5);
            float3 b = p * (_SwirlScale * 1.9) - float3(t * 0.6, t * 1.1, -t * 0.8);
            half n1 = half(sin(a.x + cos(a.y + sin(a.z)))) * 0.5h + 0.5h;
            half n2 = half(cos(b.y + sin(b.z + cos(b.x)))) * 0.5h + 0.5h;
            return n1 * 0.62h + n2 * 0.38h;
        }
        ENDHLSL

        // =====================================================================
        // PASS 1: Opaque Crisp Stylized Outer Shell (ZWrite On, Zero Overdraw!)
        // =====================================================================
        Pass
        {
            Name "SmokeOuterOpaque"
            Tags { "LightMode" = "UniversalForward" }

            ZWrite On
            Cull Back

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex SmokeOuterVert
            #pragma fragment SmokeOuterFrag

            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionOS : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                half3  normalWS   : TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings SmokeOuterVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float t = _Time.y * _SwirlSpeed;
                half billow = SmokeBillowNoise(input.positionOS.xyz, t) - 0.5h;
                float3 displacedOS = input.positionOS.xyz + input.normalOS * (float(billow) * _DisplaceAmp);

                VertexPositionInputs posInputs = GetVertexPositionInputs(displacedOS);
                output.positionCS = posInputs.positionCS;
                output.positionOS = input.positionOS.xyz;
                output.positionWS = posInputs.positionWS;
                output.normalWS   = half3(TransformObjectToWorldNormal(input.normalOS));
                return output;
            }

            half4 SmokeOuterFrag(Varyings input) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                // Clean Bayer dither during rapid 0.25s spawn/dissolve only
                if (_FadeProgress < 0.99h)
                    clip(_FadeProgress - BranchBayer4x4(input.positionCS.xy));

                half3 n = NormalizeNormalPerPixel(input.normalWS);
                half3 v = GetWorldSpaceNormalizeViewDir(input.positionWS);
                half ndv = saturate(dot(n, v));

                half cloud = SmokeBillowNoise(input.positionOS, _Time.y * _SwirlSpeed);
                half topLight = saturate(n.y * 0.55h + 0.45h);
                half band = smoothstep(0.28h, 0.78h, cloud * 0.65h + topLight * 0.45h);

                half rim = half(pow(max(0.0001, 1.0 - float(ndv)), float(_RimPower)));
                half3 col = lerp(_OuterCoreColor.rgb, _OuterLitColor.rgb, band);
                col += _EdgeAccentColor.rgb * (rim * _RimStrength);

                col = BranchApplyHeightFog(col, input.positionWS);
                return half4(col, 1.0h);
            }
            ENDHLSL
        }

        // =====================================================================
        // PASS 2: Hollow Interior Dome (Visible Only When Inside Orb!)
        // =====================================================================
        Pass
        {
            Name "SmokeInnerHollow"
            Tags { "LightMode" = "SRPDefaultUnlit" }

            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Front

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex SmokeInnerVert
            #pragma fragment SmokeInnerFrag

            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionOS : TEXCOORD0;
                half3  normalWS   : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings SmokeInnerVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                VertexPositionInputs posInputs = GetVertexPositionInputs(input.positionOS.xyz);
                output.positionCS = posInputs.positionCS;
                output.positionOS = input.positionOS.xyz;
                output.normalWS   = half3(TransformObjectToWorldNormal(input.normalOS));
                return output;
            }

            half4 SmokeInnerFrag(Varyings input) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half cloud = SmokeBillowNoise(input.positionOS, _Time.y * _SwirlSpeed * 0.7);
                half3 col = _InnerDomeColor.rgb * (0.82h + cloud * 0.35h) + _EdgeAccentColor.rgb * 0.08h;
                return half4(col, _InnerAlpha * _FadeProgress);
            }
            ENDHLSL
        }
    }

    FallBack Off
}
