Shader "KALYEAH/NardaV3BanigScrollURP"
{
    Properties
    {
        [HDR] _WeaveA("Banig Dark Jade", Color) = (0.04, 0.34, 0.32, 1)
        [HDR] _WeaveB("Banig Light Jade", Color) = (0.14, 0.68, 0.58, 1)
        [HDR] _RimColor("Solar Gold Fresnel Rim", Color) = (1.00, 0.96, 0.80, 1)
        _WeaveScale("Banig Checker Scale", Float) = 26.0
        _BodyStrength("Body Glow", Range(0, 5)) = 1.15
        _RimStrength("Rim Glow", Range(0, 6)) = 3.0
        _CoreOpacity("Center Opacity", Range(0, 1)) = 0.72
        _EdgeOpacity("Edge Opacity", Range(0, 1)) = 0.98
        _Alpha("Master Alpha", Range(0, 1)) = 1.0
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+64"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "ForwardV3BanigScroll"
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite On
            Cull Off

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
                float3 positionWS : TEXCOORD1;
                float3 normalWS   : TEXCOORD2;
                float2 uv         : TEXCOORD0;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _WeaveA;
                half4 _WeaveB;
                half4 _RimColor;
                float _WeaveScale;
                float _BodyStrength;
                float _RimStrength;
                float _CoreOpacity;
                float _EdgeOpacity;
                float _Alpha;
            CBUFFER_END

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                VertexPositionInputs posIn = GetVertexPositionInputs(IN.positionOS.xyz);
                VertexNormalInputs normIn = GetVertexNormalInputs(IN.normalOS);
                OUT.positionCS = posIn.positionCS;
                OUT.positionWS = posIn.positionWS;
                OUT.normalWS   = normIn.normalWS;
                OUT.uv         = IN.uv;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float3 N = normalize(IN.normalWS);
                float3 V = normalize(GetWorldSpaceViewDir(IN.positionWS));
                float ndv = saturate(abs(dot(N, V)));
                float facing = saturate(1.0 - pow(ndv, 1.55));

                // 45-degree Filipino Banig diagonal diamond lattice!
                float2 ruv = float2(
                    IN.uv.x * 0.7071 - IN.uv.y * 0.7071,
                    IN.uv.x * 0.7071 + IN.uv.y * 0.7071
                ) * _WeaveScale;
                float2 cell = floor(ruv);
                float chk = fmod(abs(cell.x + cell.y), 2.0);
                half3 weaveCol = lerp(_WeaveA.rgb, _WeaveB.rgb, (half)chk);

                // Subtle 3D S-wave curvature light across scroll surface
                float3 Lkey = normalize(float3(0.35, 0.85, 0.40));
                float ndl = saturate(abs(dot(N, Lkey)) * 0.5 + 0.5);
                half3 col = lerp(weaveCol * (half)(0.75 + 0.45 * ndl), _RimColor.rgb, (half)(facing * 0.82));
                float str = lerp(_BodyStrength, _RimStrength, facing);
                float a = saturate(lerp(_CoreOpacity, _EdgeOpacity, facing) * _Alpha);
                return half4(col * (half)str, (half)a);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
