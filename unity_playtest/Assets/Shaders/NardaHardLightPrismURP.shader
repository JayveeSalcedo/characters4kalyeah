Shader "KALYEAH/NardaHardLightPrismURP"
{
    Properties
    {
        [HDR] _CoreColor("Core Glass Color", Color) = (0.08, 0.86, 0.74, 1)
        [HDR] _EdgeColor("Rim Refraction Color", Color) = (0.58, 0.96, 1.00, 1)
        _Strength("Emission Strength", Range(0, 8)) = 2.85
        _Alpha("Master Alpha", Range(0, 1)) = 0.92
        _CoreOpacity("Center Glass Opacity", Range(0, 1)) = 0.24
        _EdgeOpacity("Rim Opacity", Range(0, 1)) = 0.86
        _FresnelPow("Fresnel Power", Range(0.5, 5)) = 1.65
        [Enum(UnityEngine.Rendering.CullMode)] _Cull("Cull Mode", Float) = 0
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+62"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "ForwardHardLightPrism"
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull [_Cull]

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                half4  color      : COLOR;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD1;
                float3 normalWS   : TEXCOORD2;
                half4  color      : COLOR;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _CoreColor;
                half4 _EdgeColor;
                float _Strength;
                float _Alpha;
                float _CoreOpacity;
                float _EdgeOpacity;
                float _FresnelPow;
            CBUFFER_END

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                VertexPositionInputs posIn = GetVertexPositionInputs(IN.positionOS.xyz);
                VertexNormalInputs normIn = GetVertexNormalInputs(IN.normalOS);
                OUT.positionCS = posIn.positionCS;
                OUT.positionWS = posIn.positionWS;
                OUT.normalWS = normIn.normalWS;
                OUT.color = IN.color;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float3 N = normalize(IN.normalWS);
                float3 V = normalize(GetWorldSpaceViewDir(IN.positionWS));
                float ndv = saturate(abs(dot(N, V)));
                float facing = saturate(1.0 - pow(ndv, max(0.35, _FresnelPow)));
                half3 col = lerp(_CoreColor.rgb, _EdgeColor.rgb, (half)facing) * (half)_Strength * IN.color.rgb;
                float a = saturate(lerp(_CoreOpacity, _EdgeOpacity, facing) * _Alpha * IN.color.a);
                return half4(col, (half)a);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
