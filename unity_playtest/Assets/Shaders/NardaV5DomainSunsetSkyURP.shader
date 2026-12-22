Shader "KALYEAH/NardaV5DomainSunsetSkyURP"
{
    Properties
    {
        [HDR] _HorizonApricot("Horizon Sunset Apricot", Color) = (0.99, 0.69, 0.52, 1)
        [HDR] _MidPeach("Mid Golden-Peach Glow", Color) = (1.00, 0.84, 0.63, 1)
        [HDR] _UpperCream("Upper Sunset Cream-Seafoam", Color) = (0.94, 0.92, 0.87, 1)
        [HDR] _ZenithMint("Zenith Pastel Mint-Aqua", Color) = (0.56, 0.84, 0.86, 1)
        [HDR] _LeftMintWash("Left Mint Sky Breeze", Color) = (0.69, 0.91, 0.90, 1)
        [HDR] _RightSunsetWash("Right Warm Sunset Glow", Color) = (1.00, 0.77, 0.54, 1)
        [HDR] _WispColor("Distant Sunlit Cloud Highlight", Color) = (1.00, 0.94, 0.82, 1)
        _Strength("Sky Brightness", Range(0, 2)) = 0.92
        _GlobalFade("Global Fade", Range(0, 1)) = 1.0
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Opaque"
            "Queue"="Geometry-5"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "ForwardDomainSunsetSky"
            Cull Off
            ZWrite On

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
                float3 posOS      : TEXCOORD0;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _HorizonApricot;
                half4 _MidPeach;
                half4 _UpperCream;
                half4 _ZenithMint;
                half4 _LeftMintWash;
                half4 _RightSunsetWash;
                half4 _WispColor;
                float _Strength;
                float _GlobalFade;
            CBUFFER_END

            float hash31(float3 p)
            {
                p = frac(p * 0.1031);
                p += dot(p, p.yzx + 33.33);
                return frac((p.x + p.y) * p.z);
            }

            float vnoise3(float3 x)
            {
                float3 i = floor(x);
                float3 f = frac(x);
                f = f * f * (3.0 - 2.0 * f);
                return lerp(
                    lerp(lerp(hash31(i + float3(0,0,0)), hash31(i + float3(1,0,0)), f.x),
                         lerp(hash31(i + float3(0,1,0)), hash31(i + float3(1,1,0)), f.x), f.y),
                    lerp(lerp(hash31(i + float3(0,0,1)), hash31(i + float3(1,0,1)), f.x),
                         lerp(hash31(i + float3(0,1,1)), hash31(i + float3(1,1,1)), f.x), f.y),
                    f.z
                );
            }

            float fbm3(float3 p)
            {
                float v = 0.0; float a = 0.5;
                for (int k = 0; k < 3; k++) { v += a * vnoise3(p); p = p * 2.05 + float3(3.1, 7.4, 1.9); a *= 0.52; }
                return v;
            }

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                OUT.positionCS = TransformObjectToHClip(IN.positionOS.xyz);
                OUT.posOS = IN.positionOS.xyz;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float y01 = saturate((IN.posOS.y + 1.5) / 14.0);
                float x01 = saturate((IN.posOS.x + 18.0) / 36.0);

                half3 sky = lerp(_HorizonApricot.rgb, _MidPeach.rgb, (half)smoothstep(0.05, 0.32, y01));
                sky = lerp(sky, _UpperCream.rgb, (half)smoothstep(0.32, 0.60, y01));
                sky = lerp(sky, _ZenithMint.rgb, (half)smoothstep(0.60, 0.90, y01));

                half3 horizWash = lerp(_LeftMintWash.rgb, _RightSunsetWash.rgb, (half)smoothstep(0.12, 0.88, x01));
                sky = lerp(sky, horizWash, (half)0.28);

                // Soft painted distant sunset horizon cloud wisps drifting slowly overhead!
                float3 wp = float3(IN.posOS.x * 0.14 + _Time.y * 0.025, IN.posOS.y * 0.42, IN.posOS.z * 0.14);
                float n = fbm3(wp);
                float wisp = smoothstep(0.52, 0.76, n) * 0.58;
                float band = smoothstep(0.14, 0.42, y01) * smoothstep(0.82, 0.45, y01);
                sky = lerp(sky, _WispColor.rgb, (half)(wisp * band));

                return half4(sky * (half)(_Strength * max(_GlobalFade, 0.05)), 1.0);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
