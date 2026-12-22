Shader "KALYEAH/NardaV3RiftWallURP"
{
    Properties
    {
        [HDR] _BaseColor("Ground Tear Amber-Gold", Color) = (1.00, 0.72, 0.14, 1)
        [HDR] _CoreColor("Deep Dimensional Emerald-Teal", Color) = (0.01, 0.26, 0.34, 1)
        [HDR] _StreakColor("Electric Jade-Cyan Upward Strands", Color) = (0.10, 0.94, 0.92, 1)
        [HDR] _CrackColor("Voronoi Fracture Filament", Color) = (0.64, 0.98, 1.00, 1)
        _Strength("Emission Strength", Range(0, 8)) = 2.45
        _Alpha("Master Alpha", Range(0, 1)) = 0.94
        _ScrollSpeed("Upward Strand Speed", Float) = 2.6
        _CrackScale("Voronoi Fracture Scale", Float) = 2.4
        _WaveAmp("Vertex Undulation Amp", Float) = 0.055
        [Enum(UnityEngine.Rendering.CompareFunction)] _ZTest("ZTest", Float) = 4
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
            Name "ForwardV3RiftWall"
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            ZTest [_ZTest]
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
                float3 posOS      : TEXCOORD0;
                float3 normalWS   : TEXCOORD1;
                float3 viewDirWS  : TEXCOORD2;
                float2 uv         : TEXCOORD3;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _BaseColor;
                half4 _CoreColor;
                half4 _StreakColor;
                half4 _CrackColor;
                float _Strength;
                float _Alpha;
                float _ScrollSpeed;
                float _CrackScale;
                float _WaveAmp;
            CBUFFER_END

            float hash21(float2 p)
            {
                p = frac(p * float2(123.34, 456.21));
                p += dot(p, p + 45.32);
                return frac(p.x * p.y);
            }

            float3 hash33(float3 p)
            {
                p = frac(p * float3(0.1031, 0.1030, 0.0973));
                p += dot(p, p.yxz + 33.33);
                return frac((p.xxy + p.yxx) * p.zyx);
            }

            float vnoise2(float2 p)
            {
                float2 i = floor(p);
                float2 f = frac(p);
                f = f * f * (3.0 - 2.0 * f);
                return lerp(
                    lerp(hash21(i), hash21(i + float2(1, 0)), f.x),
                    lerp(hash21(i + float2(0, 1)), hash21(i + float2(1, 1)), f.x),
                    f.y
                );
            }

            float fbm2(float2 p)
            {
                float v = 0.0; float a = 0.5;
                for (int k = 0; k < 3; k++) { v += a * vnoise2(p); p = p * 2.12 + float2(3.7, 8.2); a *= 0.54; }
                return v;
            }

            float voronoiEdge3D(float3 x)
            {
                float3 n = floor(x);
                float3 f = frac(x);
                float md1 = 8.0;
                float md2 = 8.0;
                for (int k = -1; k <= 1; k++)
                for (int j = -1; j <= 1; j++)
                for (int i = -1; i <= 1; i++)
                {
                    float3 g = float3(i, j, k);
                    float3 o = hash33(n + g);
                    float3 r = g + o - f;
                    float d = dot(r, r);
                    if (d < md1) { md2 = md1; md1 = d; }
                    else if (d < md2) { md2 = d; }
                }
                return sqrt(md2) - sqrt(md1);
            }

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                float3 pos = IN.positionOS.xyz;
                // Living volumetric plasma ripple across the 5.6m curved wall curtain!
                float env = sin(saturate(IN.uv.y) * 3.14159);
                float ripple = (sin(IN.uv.x * 16.0 - _Time.y * 5.2 + IN.uv.y * 4.5) * 0.65
                              + cos(IN.uv.x * 27.0 + _Time.y * 3.8) * 0.35) * _WaveAmp * env;
                pos += IN.normalOS * ripple;

                VertexPositionInputs vpi = GetVertexPositionInputs(pos);
                OUT.positionCS = vpi.positionCS;
                OUT.posOS = pos;
                OUT.normalWS = TransformObjectToWorldNormal(IN.normalOS);
                OUT.viewDirWS = GetWorldSpaceViewDir(vpi.positionWS);
                OUT.uv = IN.uv;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float2 uv = IN.uv;
                float3 N = normalize(IN.normalWS);
                float3 V = normalize(IN.viewDirWS);
                float fresnel = pow(saturate(1.0 - abs(dot(N, V))), 2.1);

                // 1. High-contrast upward-streaming vertical dimensional energy strands!
                float nStr = fbm2(float2(uv.x * 18.0, uv.y * 2.2 - _Time.y * _ScrollSpeed));
                float nStr2 = fbm2(float2(uv.x * 32.0 + 4.1, uv.y * 3.8 - _Time.y * (_ScrollSpeed * 1.35)));
                float strands = smoothstep(0.32, 0.74, nStr * 0.68 + nStr2 * 0.32);

                // 2. Razor-thin 3D Voronoi spatial fracture veins drifting subtly upward!
                float vorE = voronoiEdge3D(IN.posOS * _CrackScale + float3(0.0, -_Time.y * 0.55, 0.0));
                float cracks = smoothstep(0.036, 0.004, vorE);

                // 3. Height palette: Solar Amber-Gold ground tear -> Emerald-Jade -> Deep Abyss Teal -> Ice-Cyan Aurora!
                float baseSeam = saturate(1.0 - uv.y / 0.15);
                float upperAurora = smoothstep(0.42, 0.88, uv.y);
                half3 col = lerp(_CoreColor.rgb, _StreakColor.rgb, (half)(strands * 0.78 + upperAurora * 0.38));
                col = lerp(col, _BaseColor.rgb, (half)(pow(baseSeam, 1.35)));
                col = lerp(col, _CrackColor.rgb, (half)(cracks * 0.85));
                col += _StreakColor.rgb * (half)(fresnel * 0.55);

                // 4. Seamless feathered aurora wisp dissolve at crown (ZERO hard polygon edge!)
                float vWisp = uv.y - strands * 0.22;
                float topFade = saturate(1.0 - smoothstep(0.48, 0.90, vWisp)) * saturate(1.0 - smoothstep(0.80, 0.97, uv.y));
                float sideSoft = smoothstep(0.0, 0.03, uv.x) * smoothstep(1.0, 0.97, uv.x);

                float baseOp = max(0.34 + 0.44 * strands + 0.24 * fresnel + 0.38 * baseSeam, cracks * 0.92);
                float alpha = saturate(baseOp * topFade * sideSoft * _Alpha);
                float emit = _Strength * (0.72 + 0.62 * strands + 0.85 * cracks + 0.70 * baseSeam);

                return half4(col * (half)emit, (half)alpha);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
