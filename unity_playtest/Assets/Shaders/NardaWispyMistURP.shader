Shader "KALYEAH/NardaWispyMistURP"
{
    Properties
    {
        [HDR] _ColorA("Deep Mist Color", Color) = (0.03, 0.36, 0.40, 1)
        [HDR] _ColorB("Luminous Mist Core", Color) = (0.42, 0.94, 0.96, 1)
        _Strength("Emission Strength", Range(0, 6)) = 1.35
        _Alpha("Master Alpha", Range(0, 1)) = 0.90
        _MaxAlpha("Max Density Cap", Range(0, 1)) = 0.46
        _NoiseScale("Noise Scale", Float) = 3.4
        _Distortion("Curl Distortion", Range(0, 2)) = 0.85
        _ErosionLo("Erosion Low", Range(0, 1)) = 0.36
        _ErosionHi("Erosion High", Range(0, 1)) = 0.76
        _EdgePow("Fresnel Feather Power", Range(0.5, 6)) = 3.2
        _DriftSpeed("Vertical Curl Speed", Float) = 0.55
        _RadialFade("Use Radial Ground Fade (0/1)", Float) = 0.0
        _ZFadeHeight("Vertical Object-Y Fade Height (0=Off)", Float) = 0.0
        _TrailEdgeFade("Use UV.y Trail Edge Feather (0/1)", Float) = 0.0
        [Enum(UnityEngine.Rendering.CullMode)] _Cull("Cull Mode", Float) = 0
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+48"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "ForwardWispyMist"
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
                float2 uv         : TEXCOORD0;
                half4  color      : COLOR;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv         : TEXCOORD0;
                float3 positionOS : TEXCOORD1;
                float3 positionWS : TEXCOORD2;
                float3 normalWS   : TEXCOORD3;
                half4  color      : COLOR;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _ColorA;
                half4 _ColorB;
                float _Strength;
                float _Alpha;
                float _MaxAlpha;
                float _NoiseScale;
                float _Distortion;
                float _ErosionLo;
                float _ErosionHi;
                float _EdgePow;
                float _DriftSpeed;
                float _RadialFade;
                float _ZFadeHeight;
                float _TrailEdgeFade;
            CBUFFER_END

            // Smooth 3D gradient Perlin-style noise (matches Blender ShaderNodeTexNoise smoothly!)
            float3 grad3(float3 i)
            {
                float3 p = frac(i * float3(0.1031, 0.1030, 0.0973));
                p += dot(p, p.yxz + 33.33);
                return normalize(frac((p.xxy + p.yxx) * p.zyx) * 2.0 - 1.0 + 1e-5);
            }

            float gnoise3(float3 p)
            {
                float3 i = floor(p);
                float3 f = frac(p);
                float3 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);

                float n000 = dot(grad3(i + float3(0,0,0)), f - float3(0,0,0));
                float n100 = dot(grad3(i + float3(1,0,0)), f - float3(1,0,0));
                float n010 = dot(grad3(i + float3(0,1,0)), f - float3(0,1,0));
                float n110 = dot(grad3(i + float3(1,1,0)), f - float3(1,1,0));
                float n001 = dot(grad3(i + float3(0,0,1)), f - float3(0,0,1));
                float n101 = dot(grad3(i + float3(1,0,1)), f - float3(1,0,1));
                float n011 = dot(grad3(i + float3(0,1,1)), f - float3(0,1,1));
                float n111 = dot(grad3(i + float3(1,1,1)), f - float3(1,1,1));

                float nx00 = lerp(n000, n100, u.x);
                float nx10 = lerp(n010, n110, u.x);
                float nx01 = lerp(n001, n101, u.x);
                float nx11 = lerp(n011, n111, u.x);
                float nxy0 = lerp(nx00, nx10, u.y);
                float nxy1 = lerp(nx01, nx11, u.y);
                return saturate(lerp(nxy0, nxy1, u.z) * 0.68 + 0.5);
            }

            // 5-octave Blender-matched FBM (Roughness = 0.62) normalized cleanly to [0..1]
            float fbm3(float3 p)
            {
                float v = 0.0;
                float a = 0.50;
                float norm = 0.0;
                for (int k = 0; k < 5; k++)
                {
                    v += a * gnoise3(p);
                    norm += a;
                    p = p * 2.03 + float3(13.1, 7.7, 5.3);
                    a *= 0.62;
                }
                return v / max(norm, 0.001);
            }

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                VertexPositionInputs posIn = GetVertexPositionInputs(IN.positionOS.xyz);
                VertexNormalInputs normIn = GetVertexNormalInputs(IN.normalOS);
                OUT.positionCS = posIn.positionCS;
                OUT.uv = IN.uv;
                OUT.positionOS = IN.positionOS.xyz;
                OUT.positionWS = posIn.positionWS;
                OUT.normalWS = normIn.normalWS;
                OUT.color = IN.color;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                // True 1:1 metre object space (with bake_space_transform=True, Unity Y is up, XZ is ground!)
                float t = _Time.y * _DriftSpeed;
                float3 p = IN.positionOS * _NoiseScale + float3(t * 0.24, -t * 0.90, -t * 0.28);

                // Domain-warped curling vapor tendrils (1:1 with Blender NoiseTexture Distortion = 0.85!)
                float3 warp = float3(
                    gnoise3(p * 0.85 + float3(2.1, 4.3, 1.7)),
                    gnoise3(p * 0.85 + float3(8.4, 1.2, 6.5)),
                    gnoise3(p * 0.85 + float3(3.7, 9.1, 2.8))
                ) - 0.5;
                float n = fbm3(p + warp * (_Distortion * 1.45));
                float erode = smoothstep(_ErosionLo, _ErosionHi, n);

                // Soft silhouette edge feathering (0.0 at grazing borders -> ZERO plastic bubble rim!)
                float3 N = normalize(IN.normalWS);
                float3 V = normalize(GetWorldSpaceViewDir(IN.positionWS));
                float ndv = saturate(abs(dot(N, V)));
                float feath = pow(ndv, max(0.5, _EdgePow));

                float mask = erode;
                if (_RadialFade > 0.5)
                {
                    // Organic noise-perturbed smoky radial dissipation + strict outer zero-clamp -> ZERO disc edge!
                    float r = length(IN.positionOS.xz);
                    float rSmoky = r + (n - 0.5) * 0.42;
                    float rf = saturate((0.88 - rSmoky) / (0.88 - 0.12));
                    float outerGuard = smoothstep(0.98, 0.72, r);
                    mask *= pow(rf, 1.80) * outerGuard;
                }
                else
                {
                    mask *= feath;
                }

                // Vertical Unity-Y top/bottom soft fade for open vortex veils (ZERO top cutoff line!)
                if (_ZFadeHeight > 0.01)
                {
                    float h = IN.positionOS.y;
                    float hBot = smoothstep(0.02, _ZFadeHeight * 0.24, h);
                    float hTop = 1.0 - smoothstep(_ZFadeHeight * 0.40, _ZFadeHeight * 0.94, h);
                    mask *= hBot * hTop;
                }

                // Optional UV.y soft feather for TrailRenderer mist sheaths (ZERO ribbon stripe borders!)
                if (_TrailEdgeFade > 0.5)
                {
                    float edgeV = sin(saturate(IN.uv.y) * 3.14159265);
                    mask *= pow(max(edgeV, 0.0), 1.75);
                }

                float a = saturate(mask * _Alpha * _MaxAlpha * IN.color.a);
                half3 col = lerp(_ColorA.rgb, _ColorB.rgb, (half)erode) * (half)_Strength * IN.color.rgb;
                return half4(col, (half)a);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
