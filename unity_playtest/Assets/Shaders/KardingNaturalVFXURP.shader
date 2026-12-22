Shader "KALYEAH/KardingNaturalVFXURP"
{
    Properties
    {
        [HDR] _ColorA("Primary Shadow / Deep Night Color", Color) = (0.106, 0.137, 0.220, 1)
        [HDR] _ColorB("Moonlight / Warm Accent Color", Color) = (0.561, 0.698, 0.859, 1)
        [HDR] _WarmColor("Streetlamp Gold Undertone", Color) = (0.95, 0.68, 0.30, 1)
        _Strength("Emission / Brightness", Range(0, 6)) = 1.35
        _Alpha("Master Opacity", Range(0, 1)) = 0.85
        _NoiseScale("Organic Noise Scale", Float) = 1.2
        _DriftSpeed("Turbulence Speed", Float) = 0.85
        _VfxMode("Mode (0=NightDust, 1=ShockwaveRing, 2=PollenDome, 3=WindArc, 4=MapWaveWall, 5=MoonCanopy)", Float) = 0.0
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+60"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "KardingNaturalVFX"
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
                half4 _WarmColor;
                float _Strength;
                float _Alpha;
                float _NoiseScale;
                float _DriftSpeed;
                float _VfxMode;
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
                return lerp(lerp(lerp(n000, n100, f.x), lerp(n010, n110, f.x), f.y),
                            lerp(lerp(n001, n101, f.x), lerp(n011, n111, f.x), f.y), f.z);
            }

            float fbm(float3 p)
            {
                float v = 0.0;
                float a = 0.55;
                for (int k = 0; k < 4; k++)
                {
                    v += a * vnoise(p);
                    p = p * 2.02 + float3(11.3, 5.9, 8.7);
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

                // Mode 0: Velvety Moonlit Night Concrete Dust Plumes (Option A: Midnight-Slate Body + Cool Silver-Moon Rim + Subtle Streetlamp Gold Underglow!)
                if (_VfxMode < 0.5)
                {
                    float nBig  = fbm(IN.positionWS * (_NoiseScale * 0.34) - float3(0, t * 0.32, 0));
                    float nFine = fbm(IN.positionWS * (_NoiseScale * 0.82) - float3(t * 0.14, t * 0.46, 0));
                    float billow = saturate(nBig * 0.68 + nFine * 0.38);
                    // Ultra-soft feathered cloud edge (zero polygonal/potato edges against dark sky!)
                    float softEdge = pow(ndv, 2.25);
                    float wispMask = smoothstep(0.24, 0.84, billow);
                    float a = softEdge * lerp(0.32, 0.96, wispMask) * _Alpha;

                    // Cool moonlit top/rim vs deep velvety midnight-slate core + delicate warm streetlamp bounce near base!
                    float moonRim = saturate(pow(facing, 1.45) * 0.65 + saturate(N.y * 0.55 + 0.30) * 0.55);
                    float underWarm = saturate((-N.y * 0.65 + 0.35)) * smoothstep(0.35, 0.85, billow) * 0.42;
                    half3 col = lerp(_ColorA.rgb, _ColorB.rgb, saturate(moonRim * 0.72 + wispMask * 0.32));
                    col = lerp(col, _WarmColor.rgb, underWarm);
                    return half4(col * _Strength, saturate(a));
                }

                // Mode 1: Premium Dual-Layer 22m Nocturnal Shockwave Ring (Razor Honey-Gold Leading Crest + Velvety Moonlit Mist Wake!)
                if (_VfxMode < 1.5)
                {
                    float3 p = IN.positionOS;
                    float n = fbm(IN.positionWS * 0.28 + float3(t * _DriftSpeed * 0.6, 0, -t * _DriftSpeed * 0.45));
                    float nFine = fbm(IN.positionWS * 0.85 - float3(t * 0.4, 0, t * 0.35));
                    float r = length(p.xz) + (n - 0.5) * 0.14;

                    // Crisp luminous leading ripple (r = 0.72..0.90) + silky trailing indigo-silver mist wake (r = 0.26..0.82)
                    float leadEdge = smoothstep(0.68, 0.81, r) * (1.0 - smoothstep(0.83, 0.97, r));
                    float mistWake = smoothstep(0.22, 0.62, r) * (1.0 - smoothstep(0.76, 1.06, r)) * lerp(0.25, 0.85, n);
                    float a = saturate(leadEdge * lerp(0.78, 1.0, nFine) * 0.96 + mistWake * 0.46) * _Alpha;

                    half3 wakeCol = lerp(_ColorA.rgb, _ColorB.rgb, saturate(n * 0.75 + (r - 0.3) * 0.6));
                    half3 col = lerp(wakeCol, _WarmColor.rgb * 1.25, saturate(leadEdge * 1.15));
                    return half4(col * _Strength, saturate(a));
                }

                // Mode 2: Volumetric Pollen / Take-Off Burst Dome (used by Salagubang takeoff & dart impact)
                if (_VfxMode < 2.5)
                {
                    float n = fbm(IN.positionWS * (_NoiseScale * 0.5) + float3(t * _DriftSpeed, -t * 0.4, 0));
                    float rim = lerp(0.35, 1.0, pow(facing, 1.6));
                    float a = rim * lerp(0.32, 0.96, n) * _Alpha;
                    half3 col = lerp(_ColorA.rgb, _ColorB.rgb, saturate(n * 0.75 + rim * 0.35)) * _Strength;
                    return half4(col, saturate(a));
                }

                // Mode 3: Silky Moon-Silver & Periwinkle Sweeping Wind-Gust Arcs w/ Whisper-Thin Streetlamp-Gold Core Filament!
                if (_VfxMode < 3.5)
                {
                    float n3 = fbm(IN.positionWS * 0.58 - float3(t * _DriftSpeed * 1.35, t * 0.35, 0));
                    float lenFade = pow(sin(saturate(IN.uv.x) * 3.14159), 1.55);
                    float widFade = pow(sin(saturate(IN.uv.y) * 3.14159), 1.45);
                    float coreFilament = pow(sin(saturate(IN.uv.y) * 3.14159), 4.5) * lenFade;
                    float silky = lerp(0.42, 1.0, smoothstep(0.22, 0.80, n3));
                    float a3 = (lenFade * widFade * silky * 0.78 + coreFilament * 0.38) * _Alpha;

                    half3 col3 = lerp(_ColorA.rgb, _ColorB.rgb, saturate(silky * 0.75 + widFade * 0.35));
                    col3 = lerp(col3, _WarmColor.rgb * 1.15, saturate(coreFilament * 0.78));
                    return half4(col3 * _Strength, saturate(a3));
                }

                // Mode 4: MASSIVE 72m MAP-WIDE "MALIWANAG ANG BUWAN" NIGHT RECON WAVE CURTAIN!
                // Velvety cerulean-indigo night mist + luminous honey/streetlamp-gold ground frontier + moon-silver upper wisps!
                if (_VfxMode < 4.5)
                {
                    float h = saturate(IN.uv.y);
                    float3 wp = IN.positionWS;
                    float nBig  = fbm(wp * 0.12 - float3(0, t * 0.65, 0) + float3(t * 0.25, 0, -t * 0.18));
                    float nFine = fbm(wp * 0.36 - float3(0, t * 1.15, 0));
                    float mist  = saturate(nBig * 0.65 + nFine * 0.42);

                    // Refined luminous honey-gold frontier hugging streets/rooftops + tall silky moon-indigo atmospheric mist rising to 20m!
                    float goldFrontier = smoothstep(0.0, 0.045, h) * (1.0 - smoothstep(0.075, 0.26, h));
                    float silverCrest  = smoothstep(0.03, 0.16, h) * (1.0 - smoothstep(0.24, 0.62, h)) * smoothstep(0.32, 0.82, mist);
                    float tallCurtain  = smoothstep(0.02, 0.14, h) * (1.0 - smoothstep(0.38, 0.98, h)) * smoothstep(0.26, 0.78, mist);

                    float alpha = (goldFrontier * lerp(0.72, 1.0, mist) * 0.90 + silverCrest * 0.42 + tallCurtain * 0.46) * _Alpha;
                    half3 nightVeil = lerp(_ColorA.rgb, _ColorB.rgb, saturate(mist * 0.72 + (1.0 - h) * 0.25));
                    half3 col = lerp(nightVeil, _WarmColor.rgb * 1.25, saturate(goldFrontier * 1.05));
                    return half4(col * _Strength, saturate(alpha));
                }

                // Mode 5: Overhead Moonlit Silver-Indigo Atmospheric Wind Canopy (delicate silk mist across night sky!)
                float h5 = saturate(IN.uv.y);
                float n5 = fbm(IN.positionWS * 0.08 + float3(t * 0.32, -t * 0.24, t * 0.22));
                float band5 = smoothstep(0.0, 0.22, h5) * (1.0 - smoothstep(0.58, 1.0, h5));
                float a5 = band5 * smoothstep(0.32, 0.84, n5) * _Alpha * 0.46;
                half3 col5 = lerp(_ColorA.rgb, _ColorB.rgb, saturate(n5 * 0.85)) * _Strength;
                return half4(col5, saturate(a5));
            }
            ENDHLSL
        }
    }
    FallBack Off
}
