Shader "KALYEAH/NardaChalkStrokeURP"
{
    Properties
    {
        [HDR] _ChalkColor("Chalk Core Color", Color) = (0.95, 0.96, 0.92, 1)
        [HDR] _RiftColor("Rift Glow Edge Color", Color) = (0.20, 0.90, 0.80, 1)
        _Strength("Glow Strength", Range(0, 6)) = 1.25
        _Alpha("Master Alpha", Range(0, 1)) = 0.92
        _GritScale("Concrete Grit Noise Scale", Float) = 92.0
        _DustScale("Chalk Smudge Noise Scale", Float) = 24.0
        [Enum(UnityEngine.Rendering.CompareFunction)] _ZTest("ZTest", Float) = 4
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+52"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "ForwardChalkStroke"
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
                float2 uv         : TEXCOORD0;
                half4  color      : COLOR;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionOS : TEXCOORD1;
                float2 uv         : TEXCOORD0;
                half4  color      : COLOR;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _ChalkColor;
                half4 _RiftColor;
                float _Strength;
                float _Alpha;
                float _GritScale;
                float _DustScale;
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
                float v = 0.0;
                float a = 0.50;
                float norm = 0.0;
                for (int k = 0; k < 4; k++)
                {
                    v += a * vnoise3(p);
                    norm += a;
                    p = p * 2.08 + float3(7.3, 11.1, 3.9);
                    a *= 0.62;
                }
                return v / max(norm, 0.001);
            }

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                OUT.positionCS = TransformObjectToHClip(IN.positionOS.xyz);
                OUT.positionOS = IN.positionOS.xyz;
                OUT.uv = IN.uv;
                OUT.color = IN.color;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                // Cross-stroke UV.y distance from center [0..1] (0 = dense chalk core, 1 = powdery feathered border)
                float edgeDist = abs(IN.uv.y - 0.5) * 2.0;

                // True 1:1 metre object space concrete asphalt grit + powdery chalk smudge breakup!
                float nGrit = fbm3(IN.positionOS * _GritScale);
                float nDust = fbm3(IN.positionOS * _DustScale);
                float dustOff = lerp(-0.34, 0.36, saturate((nDust - 0.25) / 0.50));
                float edgeNoisy = edgeDist + dustOff;

                float strokeProf = saturate((0.98 - edgeNoisy) / (0.98 - 0.26));
                // Authentic dry-chalk skipping pores on rough concrete (crisp readability from TPS distance!)
                float gritMask = lerp(0.36, 1.0, smoothstep(0.32, 0.66, nGrit));
                // Subtle hand-pressure variation along the stroke length
                float pressure = lerp(0.76, 1.0, smoothstep(0.25, 0.72, nDust));

                float a = saturate(strokeProf * gritMask * pressure * _Alpha * IN.color.a);
                half3 col = lerp(_RiftColor.rgb, _ChalkColor.rgb, (half)pow(strokeProf, 0.75)) * (half)_Strength * IN.color.rgb;
                return half4(col, (half)a);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
