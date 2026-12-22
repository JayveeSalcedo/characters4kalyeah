Shader "KALYEAH/JumongEarthChalkRiftURP"
{
    Properties
    {
        _EarthColor("Cracked Asphalt / Earth Bed", Color) = (0.075, 0.062, 0.052, 1)
        _ChalkColor("Powdery Street Chalk Dust", Color) = (0.90, 0.84, 0.70, 1)
        [HDR] _CoreGlowColor("Warm Honey-Gold Center Filament", Color) = (1.00, 0.72, 0.16, 1)
        [HDR] _RimGlowColor("Warm Sunlit Chalk-Gold Rim", Color) = (0.94, 0.78, 0.44, 1)
        _EmissionStrength("Golden Crack Glow Strength", Range(0, 4)) = 1.65
        _Alpha("Master Opacity", Range(0, 1)) = 1.0
        _CrackScale("Primary Voronoi Scale", Float) = 5.4
        _CrackReveal("Radial Reveal 0..1", Range(0, 1)) = 1.0
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+35"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "JumongEarthChalkRift"
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off
            Offset -2, -2

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv         : TEXCOORD0;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv         : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _EarthColor;
                half4 _ChalkColor;
                half4 _CoreGlowColor;
                half4 _RimGlowColor;
                float _EmissionStrength;
                float _Alpha;
                float _CrackScale;
                float _CrackReveal;
            CBUFFER_END

            float2 hash22(float2 p)
            {
                float3 p3 = frac(float3(p.xyx) * float3(0.1031, 0.1030, 0.0973));
                p3 += dot(p3, p3.yzx + 33.33);
                return frac((p3.xx + p3.yz) * p3.zy);
            }

            float vnoise2(float2 p)
            {
                float2 i = floor(p);
                float2 f = frac(p);
                f = f * f * (3.0 - 2.0 * f);
                float a = hash22(i + float2(0, 0)).x;
                float b = hash22(i + float2(1, 0)).x;
                float c = hash22(i + float2(0, 1)).x;
                float d = hash22(i + float2(1, 1)).x;
                return lerp(lerp(a, b, f.x), lerp(c, d, f.x), f.y);
            }

            float fbm2(float2 p)
            {
                float v = 0.0;
                float a = 0.55;
                for (int k = 0; k < 4; k++)
                {
                    v += a * vnoise2(p);
                    p = p * 2.04 + float2(7.3, 13.1);
                    a *= 0.48;
                }
                return saturate(v);
            }

            // Authentic 2D Voronoi Distance-To-Edge matching Blender ShaderNodeTexVoronoi (DISTANCE_TO_EDGE)!
            float voronoiEdge(float2 x)
            {
                float2 n = floor(x);
                float2 f = frac(x);

                float2 mg, mr;
                float md = 8.0;
                for (int j = -1; j <= 1; j++)
                {
                    for (int i = -1; i <= 1; i++)
                    {
                        float2 g = float2((float)i, (float)j);
                        float2 o = hash22(n + g) * 0.92 + 0.04;
                        float2 r = g + o - f;
                        float d = dot(r, r);
                        if (d < md)
                        {
                            md = d;
                            mr = r;
                            mg = g;
                        }
                    }
                }

                md = 8.0;
                for (int j = -1; j <= 1; j++)
                {
                    for (int i = -1; i <= 1; i++)
                    {
                        float2 g = mg + float2((float)i, (float)j);
                        float2 o = hash22(n + g) * 0.92 + 0.04;
                        float2 r = g + o - f;
                        float2 diff = r - mr;
                        if (dot(diff, diff) > 0.00001)
                        {
                            md = min(md, dot(0.5 * (mr + r), normalize(diff)));
                        }
                    }
                }
                return md;
            }

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                VertexPositionInputs vp = GetVertexPositionInputs(IN.positionOS.xyz);
                OUT.positionCS = vp.positionCS;
                OUT.uv = IN.uv;
                OUT.positionWS = vp.positionWS;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float2 uv = IN.uv;
                float rLen = length(uv - float2(0.5, 0.5));
                float maxR = 0.48 * max(0.05, _CrackReveal);
                if (rLen > 0.49) discard;

                // Noise-warped UVs matching Blender organic jagged fractures
                float2 warp = float2(fbm2(uv * 7.5), fbm2(uv * 7.5 + float2(19.4, 5.2))) - 0.5;
                float2 wUV = uv + warp * 0.11;

                float v1 = voronoiEdge(wUV * _CrackScale);
                float v2 = voronoiEdge(wUV * (_CrackScale * 2.25)) + 0.018;
                float vorMin = min(v1, v2);

                float rFade = 1.0 - smoothstep(0.0, maxR, rLen);
                float rFadeSoft = smoothstep(maxR, maxR * 0.55, rLen);

                float crackVal = vorMin - 0.012 * rFade;

                // Layer 1: Rich dark broken Manila asphalt fissure bed
                float darkMask = 1.0 - smoothstep(0.036, 0.095, crackVal);

                // Layer 2: Delicate grainy powdery street-chalk dust along crack shoulders
                float grain = fbm2(uv * 72.0);
                float chalkBand = smoothstep(0.006, 0.026, crackVal) * (1.0 - smoothstep(0.032, 0.072, crackVal));
                float chalkDust = chalkBand * saturate(grain * 1.15) * 0.58;

                // Layer 3: Hairline warm golden-afternoon magic filament deep inside each crack core!
                float glowMask = 1.0 - smoothstep(0.003, 0.022, crackVal);
                float shimmer = 0.90 + 0.10 * sin(_Time.y * 3.8 - rLen * 16.0);

                half3 glowCol = lerp(_CoreGlowColor.rgb, _RimGlowColor.rgb, saturate(rLen * 2.4));
                half3 baseCol = lerp(_EarthColor.rgb, _ChalkColor.rgb, chalkDust);
                half3 finalCol = lerp(baseCol, glowCol * (_EmissionStrength * shimmer), glowMask);

                // Soft darkened epicenter scorch / dust recess under Jumong's slam crouch
                float centerSoft = (1.0 - smoothstep(0.0, 0.22, rLen)) * 0.58;
                float alpha = max(darkMask, centerSoft) * rFadeSoft * _Alpha;

                return half4(finalCol, saturate(alpha));
            }
            ENDHLSL
        }
    }
    Fallback Off
}
