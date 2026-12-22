Shader "KALYEAH/JumongNaturalMistAuraURP"
{
    Properties
    {
        [HDR] _ColorA("Primary / Inner Warm Color", Color) = (1.00, 0.80, 0.38, 1)
        [HDR] _ColorB("Secondary / Outer Mist Color", Color) = (0.82, 0.89, 0.96, 1)
        _Strength("Emission Strength", Range(0, 4)) = 1.0
        _Alpha("Master Opacity", Range(0, 1)) = 0.80
        _NoiseScale("Noise Scale", Float) = 4.5
        _DriftSpeed("Drift Speed", Float) = 0.55
        _HollowCenter("Hollow Center (Mist)", Range(0, 1)) = 1.0
        _VfxMode("Mode (0=ChalkRing, 1=GroundMist, 2=AuraSunbeams, 3=BreezeRibbon, 4=WispyDust, 5=SoftMote, 6=SunbeamDome, 7=ChalkBakaSilhouette)", Float) = 0.0
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+55"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "JumongNaturalMistAura"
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
                half4 _ColorA;
                half4 _ColorB;
                float _Strength;
                float _Alpha;
                float _NoiseScale;
                float _DriftSpeed;
                float _HollowCenter;
                float _VfxMode;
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
                return lerp(lerp(lerp(n000, n100, f.x), lerp(n010, n110, f.x), f.y),
                            lerp(lerp(n001, n101, f.x), lerp(n011, n111, f.x), f.y), f.z);
            }

            float fbm3(float3 p)
            {
                float v = 0.0;
                float a = 0.55;
                for (int k = 0; k < 4; k++)
                {
                    v += a * vnoise3(p);
                    p = p * 2.03 + float3(11.7, 5.3, 8.9);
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

                // Mode 0: Authentic Powdery Hand-Drawn Street-Chalk Ring / Glyph (3D-meter grain!)
                if (_VfxMode < 0.5)
                {
                    float vFade = sin(saturate(IN.uv.y) * 3.14159265);
                    vFade = smoothstep(0.0, 0.72, vFade);
                    float fine   = fbm3(IN.positionWS * (_NoiseScale * 3.6));
                    float stroke = fbm3(IN.positionWS * 1.15);
                    float chalk  = smoothstep(0.14, 0.56, fine * stroke * 1.65);
                    float a = vFade * lerp(0.28, 1.0, chalk) * _Alpha;
                    half3 col = lerp(_ColorB.rgb, _ColorA.rgb, chalk) * _Strength;
                    return half4(col, saturate(a));
                }

                // Mode 1: Silky Low-Hugging Swirling Atmospheric Ground Mist (center-clear warm aura -> cool mist rim!)
                if (_VfxMode < 1.5)
                {
                    float rLen = length(IN.uv - float2(0.5, 0.5));
                    float3 pW = float3(IN.uv * _NoiseScale, t * _DriftSpeed * 0.25);
                    float warp = fbm3(pW * 0.9 + float3(3.1, 7.4, -t * 0.12));
                    float wisps = fbm3(pW + float3(warp * 1.4, -warp * 1.2, t * 0.10));
                    float wMask = smoothstep(0.36, 0.80, wisps);

                    float env;
                    if (_HollowCenter > 0.5)
                    {
                        float inF = smoothstep(0.11, 0.27, rLen);
                        float outF = 1.0 - smoothstep(0.34, 0.49, rLen);
                        env = inF * outF;
                    }
                    else
                    {
                        env = 1.0 - smoothstep(0.18, 0.49, rLen);
                    }

                    half3 col = lerp(_ColorA.rgb, _ColorB.rgb, smoothstep(0.14, 0.42, rLen)) * _Strength;
                    float a = wMask * env * _Alpha;
                    return half4(col, saturate(a));
                }

                // Mode 2: Feathered Golden-Hour Aura Sunbeam Curtain (INVERTED Fresnel -> ZERO cone edges, ZERO top line!)
                if (_VfxMode < 2.5)
                {
                    float v = saturate(IN.uv.y);
                    float rays = fbm3(float3(IN.uv.x * 16.0, v * 1.4 - t * _DriftSpeed * 0.45, t * 0.14));
                    float rayMask = smoothstep(0.32, 0.78, rays);
                    float botIn = smoothstep(0.0, 0.14, v);
                    float topOut = pow(saturate(1.0 - v / 0.88), 2.45);
                    float softEdge = pow(ndv, 2.35);
                    float a = lerp(0.06, 1.0, rayMask) * botIn * topOut * softEdge * _Alpha;
                    half3 col = lerp(_ColorA.rgb, _ColorB.rgb, smoothstep(0.05, 0.65, v)) * _Strength;
                    return half4(col, saturate(a));
                }

                // Mode 3: Silky Sunlit Afternoon Breeze Ribbon / Meteor Dive Wind-Veil
                if (_VfxMode < 3.5)
                {
                    float uFade = smoothstep(0.0, 0.18, IN.uv.x) * (1.0 - smoothstep(0.80, 1.0, IN.uv.x));
                    float vFade = sin(saturate(IN.uv.y) * 3.14159265);
                    vFade = vFade * vFade;
                    float wisp = fbm3(float3(IN.uv.x * 6.5 - t * _DriftSpeed * 2.2, IN.uv.y * 2.4, 1.3));
                    float a = uFade * vFade * lerp(0.45, 1.0, smoothstep(0.22, 0.80, wisp)) * _Alpha;
                    half3 col = lerp(_ColorA.rgb, _ColorB.rgb, vFade) * _Strength;
                    return half4(col, saturate(a));
                }

                // Mode 4: Wispy 3D-Noise-Eroded Manila Afternoon Dust Cloud / Floating Mist Wisp!
                if (_VfxMode < 4.5)
                {
                    float softCore = pow(ndv, 2.30);
                    float n = fbm3(IN.positionOS * _NoiseScale + float3(t * _DriftSpeed * 0.35, -t * _DriftSpeed * 0.25, 0));
                    float wisp = smoothstep(0.30, 0.74, n);
                    float a = softCore * wisp * _Alpha;
                    half3 col = lerp(_ColorA.rgb, _ColorB.rgb, saturate(N.y * 0.5 + 0.5)) * _Strength;
                    return half4(col, saturate(a));
                }

                // Mode 5: Glowing Alitaptap Sun-Dust Mote / Radial Ground Aura Halo
                if (_VfxMode < 5.5)
                {
                    float soft = pow(ndv, 1.85);
                    float a = soft * _Alpha;
                    half3 col = lerp(_ColorB.rgb, _ColorA.rgb, soft) * _Strength;
                    return half4(col, saturate(a));
                }

                // Mode 6: Whisper-Soft Sunbeam Air-Shimmer Dome (grazing golden-ivory rim wave)
                if (_VfxMode < 6.5)
                {
                    float vD = saturate(IN.uv.y);
                    float vEnv = smoothstep(0.0, 0.24, vD) * (1.0 - smoothstep(0.80, 1.0, vD));
                    float rim = pow(facing, 2.65);
                    half3 dCol = lerp(_ColorB.rgb, _ColorA.rgb, facing) * _Strength;
                    return half4(dCol, saturate(rim * vEnv * _Alpha));
                }

                // Mode 7: Playful Street-Chalk Crouching Baka Silhouette (front-face shell, airy golden core -> bold chalk outline!)
                float frontFace = step(0.0, dot(N, V));
                float bGrain = fbm3(IN.positionOS * (_NoiseScale * 3.5) + float3(0.0, t * _DriftSpeed * 0.20, 0.0));
                float chalkTex = lerp(0.68, 1.0, smoothstep(0.18, 0.80, bGrain));
                float rimB = pow(facing, 1.85);
                half3 bCol = lerp(_ColorA.rgb, _ColorB.rgb, smoothstep(0.18, 0.78, facing)) * _Strength;
                float bAlpha = lerp(0.22, 0.94, rimB) * chalkTex * _Alpha * frontFace;
                return half4(bCol, saturate(bAlpha));
            }
            ENDHLSL
        }
    }
    Fallback Off
}
