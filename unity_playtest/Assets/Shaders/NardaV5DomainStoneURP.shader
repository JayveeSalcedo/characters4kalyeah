Shader "KALYEAH/NardaV5DomainStoneURP"
{
    Properties
    {
        _CenterStone("Center Sunlit Sandstone", Color) = (0.76, 0.61, 0.48, 1)
        _MidStone("Mid Peach Sandstone", Color) = (0.67, 0.51, 0.42, 1)
        _OuterStone("Outer Dusty Terracotta", Color) = (0.56, 0.41, 0.35, 1)
        _MortarColor("Warm Umber Mortar", Color) = (0.43, 0.32, 0.28, 1)
        _CourtRadius("Court Radius", Float) = 4.65
        _RingStep("Concentric Ring Step", Float) = 0.92
        _AmbientLift("Warm Sunlit Bounce", Range(0, 1)) = 0.42
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Opaque"
            "Queue"="Geometry"
            "RenderPipeline"="UniversalPipeline"
        }

        Pass
        {
            Name "ForwardDomainStone"
            Tags { "LightMode"="UniversalForward" }
            Cull Back
            ZWrite On

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 posOS      : TEXCOORD0;
                float3 posWS      : TEXCOORD1;
                float3 normalWS   : TEXCOORD2;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _CenterStone;
                half4 _MidStone;
                half4 _OuterStone;
                half4 _MortarColor;
                float _CourtRadius;
                float _RingStep;
                float _AmbientLift;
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
                return lerp(
                    lerp(hash21(i), hash21(i + float2(1, 0)), f.x),
                    lerp(hash21(i + float2(0, 1)), hash21(i + float2(1, 1)), f.x),
                    f.y
                );
            }

            float fbm2(float2 p)
            {
                float v = 0.0; float a = 0.5;
                for (int k = 0; k < 3; k++) { v += a * vnoise2(p); p = p * 2.08 + float2(3.7, 8.1); a *= 0.54; }
                return v;
            }

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                VertexPositionInputs vpi = GetVertexPositionInputs(IN.positionOS.xyz);
                OUT.positionCS = vpi.positionCS;
                OUT.posOS = IN.positionOS.xyz;
                OUT.posWS = vpi.positionWS;
                OUT.normalWS = TransformObjectToWorldNormal(IN.normalOS);
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                // Object-space radial coordinates (Unity XZ plane = horizontal flagstone court!)
                float2 xz = IN.posOS.xz;
                float r = length(xz);
                float rn = saturate(r / max(_CourtRadius, 0.01));

                // Concentric flagstone mortar joints every _RingStep (0.92m)
                float ringMod = fmod(r, _RingStep);
                float ringMask = smoothstep(0.0, 0.028, ringMod) * smoothstep(_RingStep, _RingStep - 0.028, ringMod);

                // 16 radial pie-slab mortar joints (suppressed inside r < 0.92m center bullseye!)
                float ang = atan2(xz.y, xz.x);
                float angFrac = frac((ang / 6.2831853) * 16.0 + 8.0);
                float angMask = smoothstep(0.0, 0.026, angFrac) * smoothstep(1.0, 0.974, angFrac);
                float innerClear = smoothstep(0.96, 0.85, r);
                angMask = max(angMask, innerClear);

                // Also keep outer curved curb bevel clean without distracting vertical stripes
                float topFace = smoothstep(-0.04, -0.005, IN.posOS.y);
                float stoneFace = lerp(1.0, ringMask * angMask, topFace);

                // Painterly sunlit sandstone mottling & micro limestone grain
                float nBig = fbm2(xz * 1.15);
                float nFine = vnoise2(xz * 16.0);
                float colF = saturate(rn * 0.72 + (nBig - 0.35) * 0.45);

                half3 stoneCol = lerp(_CenterStone.rgb, _MidStone.rgb, (half)smoothstep(0.18, 0.58, colF));
                stoneCol = lerp(stoneCol, _OuterStone.rgb, (half)smoothstep(0.56, 0.94, colF));
                stoneCol *= (half)(0.94 + 0.12 * nFine);

                half3 albedo = lerp(_MortarColor.rgb, stoneCol, (half)stoneFace);

                // Real URP Main Light + Soft Realtime Shadows so Narda & Opponent ground crisply onto the court!
                float3 N = normalize(IN.normalWS);
                float4 shadowCoord = TransformWorldToShadowCoord(IN.posWS);
                Light mainLight = GetMainLight(shadowCoord);
                float ndl = saturate(dot(N, mainLight.direction));
                float shadow = lerp(0.54, 1.0, mainLight.shadowAttenuation);

                half3 warmSun = mainLight.color * (half)(ndl * shadow * 0.78);
                half3 bounce = half3(1.00, 0.90, 0.78) * (half)(_AmbientLift + 0.18 * shadow);
                half3 litCol = albedo * (warmSun + bounce);
                return half4(litCol, 1.0);
            }
            ENDHLSL
        }

        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
    }
    FallBack "Universal Render Pipeline/Lit"
}
