Shader "KALYEAH/NardaV3AstralDomeURP"
{
    Properties
    {
        [HDR] _AbyssColor("Deep Cosmos Abyss Color", Color) = (0.005, 0.022, 0.034, 1)
        [HDR] _HorizonColor("Emerald Horizon Fog", Color) = (0.015, 0.140, 0.160, 1)
        [HDR] _AuroraColor("Drifting Aurora Current", Color) = (0.04, 0.54, 0.52, 1)
        [HDR] _SeamColor("Barangay Gold Floor Seam", Color) = (1.00, 0.68, 0.14, 1)
        _Strength("Overall Strength", Range(0, 4)) = 1.45
        _GlobalFade("Global Fade", Range(0, 1)) = 1.0
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+10"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "ForwardV3AstralDome"
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionOS : TEXCOORD0;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _AbyssColor;
                half4 _HorizonColor;
                half4 _AuroraColor;
                half4 _SeamColor;
                float _Strength;
                float _GlobalFade;
            CBUFFER_END

            float hash31(float3 p)
            {
                p = frac(p * 0.1031);
                p += dot(p, p.yzx + 33.33);
                return frac((p.x + p.y) * p.z);
            }

            float vnoise3(float3 p)
            {
                float3 i = floor(p);
                float3 f = frac(p);
                f = f * f * (3.0 - 2.0 * f);
                float n000 = hash31(i + float3(0,0,0));
                float n100 = hash31(i + float3(1,0,0));
                float n010 = hash31(i + float3(0,1,0));
                float n110 = hash31(i + float3(1,1,0));
                float n001 = hash31(i + float3(0,0,1));
                float n101 = hash31(i + float3(1,0,1));
                float n011 = hash31(i + float3(0,1,1));
                float n111 = hash31(i + float3(1,1,1));
                return lerp(
                    lerp(lerp(n000, n100, f.x), lerp(n010, n110, f.x), f.y),
                    lerp(lerp(n001, n101, f.x), lerp(n011, n111, f.x), f.y),
                    f.z
                );
            }

            float fbm3(float3 p)
            {
                float v = 0.0; float a = 0.5; float norm = 0.0;
                for (int k = 0; k < 4; k++)
                {
                    v += a * vnoise3(p); norm += a;
                    p = p * 2.05 + float3(5.2, 9.7, 3.1);
                    a *= 0.55;
                }
                return v / max(norm, 0.001);
            }

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                OUT.positionCS = TransformObjectToHClip(IN.positionOS.xyz);
                OUT.positionOS = IN.positionOS.xyz;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                // True Unity Y-up height in metres (0m at floor -> 3.85m at dome apex!)
                float h = max(0.0, IN.positionOS.y);
                float hz = pow(saturate(1.0 - h / 1.25), 1.8);

                // Flowing vertical Astral Aurora Currents drifting upward in the twilight dome!
                float3 ap = float3(IN.positionOS.x * 1.45, h * 0.42 - _Time.y * 0.28, IN.positionOS.z * 1.45);
                float warp = fbm3(ap * 0.85) * 1.15;
                float n = fbm3(ap + float3(warp, 0.0, -warp));
                float aurora = smoothstep(0.46, 0.74, n) * 0.58 * saturate(h / 0.35);

                // Warm Barangay Amber-Gold rim right along the floor horizon seam!
                float seam = saturate(1.0 - h / 0.24) * 0.78;

                half3 c = lerp(_AbyssColor.rgb, _HorizonColor.rgb, (half)hz);
                c = lerp(c, _AuroraColor.rgb, (half)aurora);
                c = lerp(c, _SeamColor.rgb, (half)seam);

                return half4(c * (half)_Strength, (half)saturate(_GlobalFade * 0.985));
            }
            ENDHLSL
        }
    }
    FallBack Off
}
