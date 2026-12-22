Shader "BRANCH/Char/ContactShadow"
{
    Properties
    {
        [Header(Grounded Hero Foot Blob Shadow Zero Depth Reads)]
        _ShadowColor("Shadow Cool Indigo Tint", Color) = (0.10, 0.11, 0.21, 1)
        _ShadowOpacity("Peak Foot Contact Opacity", Range(0.0, 0.9)) = 0.56
        _CoreRadius("Inner Soft Core Radius", Range(0.05, 0.75)) = 0.26
        _FalloffPower("Radial Edge Falloff Power", Range(1.0, 4.0)) = 2.15
        _OvalScale("Footprint Oval XY Scale", Vector) = (1.0, 1.12, 0, 0)
    }

    SubShader
    {
        // 1-Quad Grounded Blob Contact Shadow under Hero Feet:
        // ZERO _CameraDepthTexture reads, ZERO texture fetches, 100% SRP Batcher & Instancing compatible!
        Tags
        {
            "RenderPipeline" = "UniversalPipeline"
            "RenderType" = "Transparent"
            "Queue" = "AlphaTest+15"
            "IgnoreProjector" = "True"
        }
        LOD 100

        HLSLINCLUDE
        #include "Includes/BranchCommon.hlsl"

        CBUFFER_START(UnityPerMaterial)
            half4 _ShadowColor;
            half  _ShadowOpacity;
            half  _CoreRadius;
            half  _FalloffPower;
            half4 _OvalScale;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "ContactShadowForward"
            Tags { "LightMode" = "UniversalForward" }

            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            ZTest LEqual
            Offset -1, -2
            Cull Off

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex ContactShadowVert
            #pragma fragment ContactShadowFrag

            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv         : TEXCOORD0;
                half4  color      : COLOR;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv         : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                half   vertAlpha  : TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings ContactShadowVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                VertexPositionInputs posInputs = GetVertexPositionInputs(input.positionOS.xyz);
                output.positionCS = posInputs.positionCS;
                output.positionWS = posInputs.positionWS;
                output.uv         = input.uv;
                output.vertAlpha  = input.color.a;
                return output;
            }

            half4 ContactShadowFrag(Varyings input) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                // Smooth radial Gaussian-like footprint disc with tight sole-contact core (0 texture taps, 0 depth reads!)
                half2 centered = (half2(input.uv) - 0.5h) * 2.0h * _OvalScale.xy;
                half r = length(centered);
                if (r >= 1.0h)
                    discard;

                half radial = smoothstep(1.0h, _CoreRadius, r);
                half alpha  = half(pow(max(0.0001, float(radial)), float(_FalloffPower))) * _ShadowOpacity * input.vertAlpha;

                // Tight foot-sole contact occlusion core keeps sandals/shoes firmly planted on stone & asphalt
                half coreBoost = smoothstep(0.52h, 0.0h, r) * 0.24h * _ShadowOpacity * input.vertAlpha;
                alpha = saturate(alpha + coreBoost);

                // Subtle warm-indigo edge shift prevents harsh black hover blobs against sunlit stone
                half3 edgeTinted = lerp(_ShadowColor.rgb * half3(1.15h, 1.06h, 1.02h), _ShadowColor.rgb, smoothstep(0.75h, 0.25h, r));
                half3 col = BranchApplyHeightFog(edgeTinted, input.positionWS);
                return half4(col, alpha);
            }
            ENDHLSL
        }
    }

    FallBack Off
}
