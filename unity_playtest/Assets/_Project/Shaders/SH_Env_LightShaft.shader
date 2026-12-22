Shader "BRANCH/Env/LightShaft"
{
    Properties
    {
        [Header(Manila Golden Hour Light Shaft Zero Depth)]
        [HDR] _BeamColor("Dusk Sunbeam Color Golden Peach", Color) = (1.0, 0.831, 0.580, 1)
        _BeamAlpha("Max Beam Opacity Subtle 0p09 to 0p16", Range(0.0, 0.4)) = 0.13
        _ViewFadePower("Edge On View Fade Power", Range(0.5, 4.0)) = 1.6
        _ProxFadeStart("Camera Proximity Fade Start Meters", Float) = 4.0
        _ProxFadeRange("Camera Proximity Fade Range Meters", Float) = 8.0
        _ShimmerSpeed("Subtle Dust Shimmer Speed", Float) = 0.55
    }

    SubShader
    {
        // Additive Volumetric-Look Sunbeam Card - ZERO _CameraDepthTexture reads!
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
            half4 _BeamColor;
            half  _BeamAlpha;
            half  _ViewFadePower;
            float _ProxFadeStart;
            float _ProxFadeRange;
            float _ShimmerSpeed;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }

            Blend SrcAlpha One
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex ShaftVert
            #pragma fragment ShaftFrag

            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                float2 uv         : TEXCOORD0; // uv.y: 0=bottom air fade, 1=truss/pier source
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

            Varyings ShaftVert(Attributes input)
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

            half4 ShaftFrag(Varyings input) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half3 n = NormalizeNormalPerPixel(input.normalWS);
                half3 v = GetWorldSpaceNormalizeViewDir(input.positionWS);

                // Pure zero-depth analytical fades (eliminates floor seams, paper edge-on artifacts & crosshair washout!)
                half longFade = smoothstep(0.0h, 0.22h, half(input.uv.y)) * smoothstep(1.0h, 0.28h, half(input.uv.y));
                half edgeFade = half(sin(saturate(input.uv.x) * 3.14159265));
                half viewFade = half(pow(max(0.0001, abs(dot(n, v))), float(_ViewFadePower)));

                float camDist = length(_WorldSpaceCameraPos - input.positionWS);
                half proxFade = half(saturate((camDist - _ProxFadeStart) / max(0.01, _ProxFadeRange)));
                half farFade  = 1.0h - half(saturate((camDist - 52.0) * (1.0 / 32.0)));

                half shimmer  = 0.88h + 0.12h * half(sin(input.uv.x * 10.0 + _Time.y * _ShimmerSpeed));
                half alpha    = longFade * edgeFade * viewFade * proxFade * farFade * shimmer * _BeamAlpha;

                return half4(_BeamColor.rgb, alpha);
            }
            ENDHLSL
        }
    }

    FallBack "Hidden/Universal Render Pipeline/FallbackError"
}
