Shader "KALYEAH/KardingWallRevealURP"
{
    Properties
    {
        [HDR] _CoreColor("Core Heat Color", Color) = (1.0, 0.28, 0.02, 1)
        [HDR] _RimColor("Luminous Rim Color", Color) = (1.0, 0.82, 0.18, 1)
        _Strength("Emission Strength", Range(0, 6)) = 2.8
        _Alpha("Master Opacity", Range(0, 1)) = 0.92
        _CoreAlpha("Core Alpha", Range(0, 1)) = 0.54
        _RimAlpha("Rim Alpha", Range(0, 1)) = 1.00
        _RimPow("Fresnel Power", Range(0.5, 6)) = 1.45
        _ScanlineAmt("Thermal Scanline Strength (0=Natural Heat, 1=Thermal)", Range(0, 1)) = 0.0
        _NoiseScale("Heat Shimmer Noise Scale", Float) = 4.2
        _DriftSpeed("Heat Rise Speed", Float) = 1.15
        _BeamMode("Mode (0=Silhouette, 1=DuskShaft, 2=ChalkCrest, 3=GroundEcho, 4=ThroughWallWave)", Float) = 0.0
        _ShaftHeight("Shaft Height (BeamMode=1)", Float) = 6.5
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+180"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "KardingThroughWallReveal"
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            ZTest Always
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
                float3 positionOS : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                float3 normalWS   : TEXCOORD2;
                float2 uv         : TEXCOORD3;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _CoreColor;
                half4 _RimColor;
                float _Strength;
                float _Alpha;
                float _CoreAlpha;
                float _RimAlpha;
                float _RimPow;
                float _ScanlineAmt;
                float _NoiseScale;
                float _DriftSpeed;
                float _BeamMode;
                float _ShaftHeight;
            CBUFFER_END

            float hash31(float3 p)
            {
                p = frac(p * 0.1031);
                p += dot(p, p.yzx + 33.33);
                return frac((p.x + p.y) * p.z);
            }

            float vnoise(float3 p)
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
                float nx00 = lerp(n000, n100, f.x);
                float nx10 = lerp(n010, n110, f.x);
                float nx01 = lerp(n001, n101, f.x);
                float nx11 = lerp(n011, n111, f.x);
                return lerp(lerp(nx00, nx10, f.y), lerp(nx01, nx11, f.y), f.z);
            }

            float fbm(float3 p)
            {
                float v = 0.0;
                float a = 0.55;
                for (int k = 0; k < 3; k++)
                {
                    v += a * vnoise(p);
                    p = p * 2.07 + float3(13.1, 7.7, 5.3);
                    a *= 0.48;
                }
                return saturate(v);
            }

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                VertexPositionInputs vp = GetVertexPositionInputs(IN.positionOS.xyz);
                VertexNormalInputs vn = GetVertexNormalInputs(IN.normalOS);
                OUT.positionCS = vp.positionCS;
                OUT.positionOS = IN.positionOS.xyz;
                OUT.positionWS = vp.positionWS;
                OUT.normalWS = vn.normalWS;
                OUT.uv = IN.uv;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float3 N = normalize(IN.normalWS);
                float3 V = normalize(GetWorldSpaceViewDir(IN.positionWS));
                float ndv = saturate(abs(dot(N, V)));
                float facing = 1.0 - ndv;
                float t = _Time.y;

                // Mode 1: Tall Dappled Golden Atmospheric Dusk Light-Shaft (readable across the whole 72m map!)
                if (_BeamMode > 0.5 && _BeamMode < 1.5)
                {
                    float softCore = pow(ndv, 1.65);
                    float h01 = saturate(IN.positionOS.y / max(0.5, _ShaftHeight));
                    float vFade = smoothstep(0.0, 0.12, h01) * (1.0 - smoothstep(0.28, 1.0, h01));
                    float dust = lerp(0.55, 1.0, fbm(IN.positionWS * 0.65 - float3(0, t * 0.45, 0)));
                    float a = softCore * vFade * dust * _Alpha * 0.62;
                    half3 col = lerp(_CoreColor.rgb, _RimColor.rgb, softCore) * _Strength;
                    return half4(col, saturate(a));
                }

                // Mode 2: Powdery Street-Chalk Crest / Chalk Numeral
                if (_BeamMode >= 1.5 && _BeamMode < 2.5)
                {
                    float grain = lerp(0.76, 1.0, fbm(IN.positionOS * 14.0));
                    half3 col = lerp(_CoreColor.rgb, _RimColor.rgb, 0.55 + 0.45 * facing) * _Strength;
                    return half4(col, saturate(_Alpha * grain));
                }

                // Mode 3: Soft Organic Acoustic Ground-Echo Pool
                if (_BeamMode >= 2.5 && _BeamMode < 3.5)
                {
                    float3 p = IN.positionOS;
                    float n = fbm(IN.positionWS * 0.85 + float3(t * 0.35, 0, t * 0.25));
                    float r = length(p.xz) + (n - 0.5) * 0.16;
                    float band = smoothstep(0.24, 0.70, r) * (1.0 - smoothstep(0.76, 1.02, r));
                    float a = band * lerp(0.42, 1.0, n) * _Alpha * 0.82;
                    half3 col = lerp(_CoreColor.rgb, _RimColor.rgb, saturate(r)) * _Strength;
                    return half4(col, saturate(a));
                }

                // Mode 4: Refined Map-Wide Through-Wall Honey-Gold & Moon-Silver Recon Frontier!
                // Lets players watch the luminous frontier wash smoothly through buildings across the darkened barangay!
                if (_BeamMode >= 3.5)
                {
                    float h = saturate(IN.uv.y);
                    float n = fbm(IN.positionWS * 0.14 - float3(0, t * 0.72, 0));
                    float baseBand = smoothstep(0.0, 0.035, h) * (1.0 - smoothstep(0.055, 0.20, h));
                    float upperMist = smoothstep(0.04, 0.18, h) * (1.0 - smoothstep(0.24, 0.78, h)) * smoothstep(0.35, 0.82, n);
                    float a = (baseBand * lerp(0.60, 1.0, n) * 0.42 + upperMist * 0.16) * _Alpha;
                    half3 col = lerp(_CoreColor.rgb, _RimColor.rgb, saturate(baseBand * 0.92 + n * 0.25)) * _Strength;
                    return half4(col, saturate(a));
                }

                // Mode 0: Through-Wall Reveal Silhouette (Natural Heat-Shimmer OR Thermal Scanline!)
                float rim = pow(facing, _RimPow);
                float shimmer = lerp(0.82, 1.24, fbm(IN.positionWS * _NoiseScale - float3(0, t * _DriftSpeed, 0)));
                float scanWave = lerp(0.74, 1.26, 0.5 + 0.5 * sin(IN.positionWS.y * 55.0 - t * 6.5));
                float mod = lerp(shimmer, scanWave * shimmer, _ScanlineAmt);

                half3 col = lerp(_CoreColor.rgb, _RimColor.rgb, rim) * (_Strength * mod);
                float a = lerp(_CoreAlpha, _RimAlpha, rim) * _Alpha;
                return half4(col, saturate(a));
            }
            ENDHLSL
        }
    }
    FallBack Off
}
