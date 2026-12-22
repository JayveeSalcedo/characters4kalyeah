Shader "KALYEAH/NardaV3StreakWaveURP"
{
    Properties
    {
        [HDR] _LeadColor("Razor Leading / Core Color", Color) = (1.00, 0.96, 0.80, 1)
        [HDR] _TrailColor("Trailing Wake / Edge Color", Color) = (0.08, 0.86, 0.74, 1)
        _Strength("Emission Strength", Range(0, 8)) = 4.2
        _Alpha("Master Alpha", Range(0, 1)) = 0.96
        _Mode("Mode (0=Wave/Slash, 1=Tether, 2=IsoLane)", Float) = 0
        _ScrollSpeed("Scroll / Pulse Speed", Float) = 2.4
        [Enum(UnityEngine.Rendering.CompareFunction)] _ZTest("ZTest", Float) = 4
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+66"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "ForwardV3StreakWave"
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
                float2 uv         : TEXCOORD0;
                half4  color      : COLOR;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _LeadColor;
                half4 _TrailColor;
                float _Strength;
                float _Alpha;
                float _Mode;
                float _ScrollSpeed;
            CBUFFER_END

            float hash21(float2 p)
            {
                p = frac(p * float2(123.34, 456.21));
                p += dot(p, p + 45.32);
                return frac(p.x * p.y);
            }

            float vnoise2(float2 p)
            {
                float2 i = floor(p);
                float2 f = frac(p);
                f = f * f * (3.0 - 2.0 * f);
                float a = hash21(i);
                float b = hash21(i + float2(1, 0));
                float c = hash21(i + float2(0, 1));
                float d = hash21(i + float2(1, 1));
                return lerp(lerp(a, b, f.x), lerp(c, d, f.x), f.y);
            }

            float fbm2(float2 p)
            {
                float v = 0.0; float a = 0.5;
                for (int k = 0; k < 3; k++) { v += a * vnoise2(p); p = p * 2.1 + float2(3.7, 8.2); a *= 0.55; }
                return v;
            }

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                OUT.positionCS = TransformObjectToHClip(IN.positionOS.xyz);
                OUT.uv = IN.uv;
                OUT.color = IN.color;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float2 uv = IN.uv;
                float a = 0.0;
                half3 col = _TrailColor.rgb;

                if (_Mode < 0.5)
                {
                    // Mode 0: Razor Leading-Edge Streaked Crescent Wave & Curved Shear-Slash!
                    // UV.x tapers smoothly to 0 at arc tips (0 & 1); UV.y = 0 razor leading lip -> UV.y = 1 streaked fade!
                    float tip = pow(saturate(1.0 - abs(uv.x - 0.5) * 2.0), 1.45);
                    float n = fbm2(float2(uv.x * 22.0, uv.y * 4.0 - _Time.y * _ScrollSpeed));
                    float streaks = smoothstep(0.36, 0.72, n) * pow(saturate(1.0 - uv.y / 0.94), 1.75);
                    float lead = saturate(1.0 - uv.y / 0.16);
                    float shape = max(lead, streaks);
                    a = saturate(shape * tip * _Alpha * IN.color.a);
                    col = lerp(_TrailColor.rgb, _LeadColor.rgb, (half)lead);
                }
                else if (_Mode < 1.5)
                {
                    // Mode 1: Tapered Spiraling Silk-Energy Mist Tether Tendrils!
                    float crossFade = pow(saturate(1.0 - abs(uv.y - 0.5) * 2.0), 1.85);
                    float endFade   = saturate(1.0 - abs(uv.x - 0.5) * 2.0);
                    float pulse = 0.78 + 0.22 * sin(uv.x * 28.0 - _Time.y * _ScrollSpeed * 4.0);
                    a = saturate(crossFade * pow(endFade, 0.45) * pulse * _Alpha * IN.color.a);
                    col = lerp(_TrailColor.rgb, _LeadColor.rgb, (half)crossFade);
                }
                else
                {
                    // Mode 2: Valorant Iso-Style Map-Spanning Aim Corridor Ground Lane!
                    // UV.x = 0..1 across corridor width (5.6m), UV.y = 0..1 along length (28.0m forward!)
                    float edgeDist = abs(uv.x - 0.5) * 2.0; // 0 center .. 1 side rail
                    float railGlow = smoothstep(0.76, 0.98, edgeDist) * (1.0 - smoothstep(0.98, 1.0, edgeDist));
                    float laneMist = fbm2(float2(uv.x * 5.0, uv.y * 14.0 - _Time.y * _ScrollSpeed * 0.75));
                    // Animated forward-sweeping distance wave pulses traveling from Narda -> 28m end!
                    float wave = pow(saturate(0.5 + 0.5 * sin((uv.y * 6.0 - _Time.y * _ScrollSpeed * 0.85) * 6.28318)), 6.0);
                    float farFade = saturate(1.0 - smoothstep(0.88, 1.0, uv.y)) * smoothstep(0.0, 0.04, uv.y);
                    float interior = (0.14 + 0.16 * laneMist + 0.30 * wave) * (1.0 - smoothstep(0.92, 1.0, edgeDist));
                    float mask = saturate(interior + railGlow * 0.85) * farFade;
                    a = saturate(mask * _Alpha * IN.color.a);
                    col = lerp(_TrailColor.rgb, _LeadColor.rgb, (half)saturate(railGlow + wave * 0.75));
                }

                return half4(col * (half)_Strength * IN.color.rgb, (half)a);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
