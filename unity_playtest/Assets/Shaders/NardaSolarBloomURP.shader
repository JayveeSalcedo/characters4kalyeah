Shader "KALYEAH/NardaSolarBloomURP"
{
    Properties
    {
        [HDR] _CenterColor("Radiant Center Color", Color) = (1.00, 0.96, 0.80, 1)
        [HDR] _HaloColor("Outer Solar Halo Color", Color) = (1.00, 0.72, 0.16, 1)
        _Strength("Emission Strength", Range(0, 10)) = 2.85
        _Alpha("Master Alpha", Range(0, 1)) = 0.98
        _EdgePow("Core Falloff Power", Range(0.5, 6)) = 2.6
        [Enum(UnityEngine.Rendering.CullMode)] _Cull("Cull Mode", Float) = 2
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+68"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "ForwardSolarBloom"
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
                half4 _CenterColor;
                half4 _HaloColor;
                float _Strength;
                float _Alpha;
                float _EdgePow;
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
                // 1:1 Blender make_solar_core_bloom_mat: blazing white-gold core fading softly to 0.0 at sphere rim!
                float3 N = normalize(IN.normalWS);
                float3 V = normalize(GetWorldSpaceViewDir(IN.positionWS));
                float ndv = saturate(abs(dot(N, V)));
                float falloff = pow(ndv, max(0.5, _EdgePow));
                half3 col = lerp(_HaloColor.rgb, _CenterColor.rgb, (half)falloff) * (half)_Strength * IN.color.rgb;
                float a = saturate(falloff * _Alpha * IN.color.a);
                return half4(col, (half)a);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
