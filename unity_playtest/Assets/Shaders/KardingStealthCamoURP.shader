Shader "KALYEAH/KardingStealthCamoURP"
{
    Properties
    {
        _BaseMap("Base Texture", 2D) = "white" {}
        [HDR] _RimColor("Stealth Shimmer Rim", Color) = (0.52, 0.88, 1.0, 1)
        _CloakFactor("Cloak Amount (0=Solid, 1=Akshan Stealth)", Range(0, 1)) = 0.0
        _MinBodyAlpha("Minimum Stealth Body Alpha", Range(0.02, 0.5)) = 0.14
        _RimPow("Shimmer Fresnel Power", Range(1.0, 6.0)) = 3.2
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+35"
            "RenderPipeline"="UniversalPipeline"
        }

        Pass
        {
            Name "KardingAkshanStealth"
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Back

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                float2 uv         : TEXCOORD0;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv         : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                float3 normalWS   : TEXCOORD2;
            };

            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);

            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST;
                half4 _RimColor;
                float _CloakFactor;
                float _MinBodyAlpha;
                float _RimPow;
            CBUFFER_END

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                VertexPositionInputs vp = GetVertexPositionInputs(IN.positionOS.xyz);
                VertexNormalInputs vn = GetVertexNormalInputs(IN.normalOS);
                OUT.positionCS = vp.positionCS;
                OUT.uv = TRANSFORM_TEX(IN.uv, _BaseMap);
                OUT.positionWS = vp.positionWS;
                OUT.normalWS = vn.normalWS;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                half4 tex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, IN.uv);
                float3 N = normalize(IN.normalWS);
                float3 V = normalize(GetWorldSpaceViewDir(IN.positionWS));
                float facing = 1.0 - saturate(abs(dot(N, V)));
                float rim = pow(facing, _RimPow);
                float shimmer = 0.85 + 0.15 * sin(IN.positionWS.y * 18.0 - _Time.y * 4.5);

                half3 ghostCol = lerp(tex.rgb * 0.55 + half3(0.10, 0.18, 0.24), _RimColor.rgb * 1.45, rim) * shimmer;
                half3 finalCol = lerp(tex.rgb, ghostCol, _CloakFactor);
                float cloakAlpha = saturate(_MinBodyAlpha + rim * 0.42 * shimmer);
                float finalAlpha = lerp(1.0, cloakAlpha, _CloakFactor);
                return half4(finalCol, finalAlpha);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
