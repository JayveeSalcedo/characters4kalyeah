Shader "KALYEAH/NardaV3CrystalVoronoiURP"
{
    Properties
    {
        [HDR] _BodyColor("Body Crystal Color", Color) = (0.16, 0.055, 0.012, 1)
        [HDR] _RimColor("Fresnel Rim Color", Color) = (1.00, 0.68, 0.14, 1)
        [HDR] _VeinColor("Voronoi Fissure Color", Color) = (1.00, 0.90, 0.45, 1)
        _BodyStrength("Body Glow Strength", Range(0, 6)) = 0.65
        _RimStrength("Rim Glow Strength", Range(0, 8)) = 3.2
        _VeinBoost("Voronoi Vein Boost", Range(0, 6)) = 2.4
        _CrackScale("Voronoi Crack Scale", Float) = 12.0
        _CrackWidth("Voronoi Crack Width", Range(0.0, 0.25)) = 0.032
        _CoreOpacity("Center Opacity", Range(0, 1)) = 0.86
        _EdgeOpacity("Rim Opacity", Range(0, 1)) = 0.99
        _FresnelPow("Fresnel Power", Range(0.5, 5)) = 1.65
        _Specular("Bevel Specular Highlight", Range(0, 2)) = 0.65
        _Alpha("Master Alpha", Range(0, 1)) = 1.0
        [Enum(UnityEngine.Rendering.CullMode)] _Cull("Cull Mode", Float) = 2
        [Enum(Off,0,On,1)] _ZWrite("ZWrite", Float) = 1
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
            Name "ForwardV3CrystalVoronoi"
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite [_ZWrite]
            Cull [_Cull]

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionOS : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                float3 normalWS   : TEXCOORD2;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _BodyColor;
                half4 _RimColor;
                half4 _VeinColor;
                float _BodyStrength;
                float _RimStrength;
                float _VeinBoost;
                float _CrackScale;
                float _CrackWidth;
                float _CoreOpacity;
                float _EdgeOpacity;
                float _FresnelPow;
                float _Specular;
                float _Alpha;
            CBUFFER_END

            float3 hash33(float3 p)
            {
                p = float3(
                    dot(p, float3(127.1, 311.7,  74.7)),
                    dot(p, float3(269.5, 183.3, 246.1)),
                    dot(p, float3(113.5, 271.9, 124.6))
                );
                return frac(sin(p) * 43758.5453123);
            }

            // 1:1 Blender Voronoi DISTANCE_TO_EDGE in 3D object-space metres!
            float voronoiEdge3D(float3 x)
            {
                float3 n = floor(x);
                float3 f = frac(x);
                float3 mg = 0, mr = 0;
                float md = 8.0;
                for (int k = -1; k <= 1; k++)
                for (int j = -1; j <= 1; j++)
                for (int i = -1; i <= 1; i++)
                {
                    float3 g = float3(i, j, k);
                    float3 o = hash33(n + g);
                    float3 r = g + o - f;
                    float d = dot(r, r);
                    if (d < md) { md = d; mr = r; mg = g; }
                }
                md = 8.0;
                for (int k2 = -1; k2 <= 1; k2++)
                for (int j2 = -1; j2 <= 1; j2++)
                for (int i2 = -1; i2 <= 1; i2++)
                {
                    float3 g = mg + float3(i2, j2, k2);
                    float3 o = hash33(n + g);
                    float3 r = g + o - f;
                    if (dot(mr - r, mr - r) > 0.00001)
                        md = min(md, dot(0.5 * (mr + r), normalize(r - mr)));
                }
                return md;
            }

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                VertexPositionInputs posIn = GetVertexPositionInputs(IN.positionOS.xyz);
                VertexNormalInputs normIn = GetVertexNormalInputs(IN.normalOS);
                OUT.positionCS = posIn.positionCS;
                OUT.positionOS = IN.positionOS.xyz;
                OUT.positionWS = posIn.positionWS;
                OUT.normalWS   = normIn.normalWS;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float3 N = normalize(IN.normalWS);
                float3 V = normalize(GetWorldSpaceViewDir(IN.positionWS));
                float ndv = saturate(abs(dot(N, V)));
                float facing = saturate(1.0 - pow(ndv, max(0.35, _FresnelPow)));

                // Hybrid 3D studio directional lighting + sharp crystal bevel specular so knuckles, facets & blade spines POP!
                float3 Lkey = normalize(float3(0.45, 0.82, 0.35));
                float3 H = normalize(Lkey + V);
                float ndl = saturate(dot(N, Lkey) * 0.5 + 0.5);
                float spec = pow(saturate(dot(N, H)), 28.0) * _Specular;

                // Crisp 3D Voronoi fissures (skipped if _CrackWidth <= 0.001 for ultra-clean trim/gems!)
                float vein = 0.0;
                if (_CrackWidth > 0.001)
                {
                    float ed = voronoiEdge3D(IN.positionOS * _CrackScale);
                    vein = 1.0 - smoothstep(0.0, _CrackWidth, ed);
                }

                half3 litBody = _BodyColor.rgb * (half)(0.65 + 0.70 * ndl) + _RimColor.rgb * (half)(spec * 0.85);
                half3 rimCol  = lerp(litBody, _RimColor.rgb, (half)facing);
                half3 finalCol = lerp(rimCol, _VeinColor.rgb, (half)vein);
                float glowStr = lerp(_BodyStrength, _RimStrength, facing) + vein * _VeinBoost;
                half3 outRgb = finalCol * (half)max(0.25, glowStr);

                float op = max(lerp(_CoreOpacity, _EdgeOpacity, facing), vein);
                float a = saturate(op * _Alpha);
                return half4(outRgb, (half)a);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
