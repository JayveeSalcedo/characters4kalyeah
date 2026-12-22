Shader "BRANCH/VFX/BuyBarrier"
{
    Properties
    {
        [Header(V6 Cool Cyan Team Energy Palette RSUV bit 0)]
        [HDR] _AttackerColor("Attacker Cool Cyan Body Color", Color) = (0.22, 0.80, 1.00, 1)
        [HDR] _CoreColor("Floor Crack Hot Core Cyan Color", Color) = (0.72, 0.96, 1.00, 1)
        [HDR] _UpperColor("Upper Dissipating Azure Fade Color", Color) = (0.08, 0.56, 0.92, 1)
        [HDR] _DefenderColor("Defender Crimson Body Color", Color) = (0.96, 0.22, 0.30, 1)

        [Header(V6 Less Transparent Rising Curtain Zero Borders)]
        _BaseOpacity("Lower Curtain Base Opacity 0p62 to 0p82", Range(0.25, 0.95)) = 0.74
        _VerticalFadePower("Upward Fade Exponent 1p6 to 1p85", Range(1.1, 3.0)) = 1.72
        _ScrollSpeed("Rising Energy Wisp Speed", Float) = 0.85
        _WispScale("World Horizontal Wisp Frequency", Float) = 1.35
        _WispStrength("Painterly Wisp Density Modulation", Range(0.0, 0.55)) = 0.26
        _SideFadeWidth("Soft Horizontal Edge Dissolve UV", Range(0.02, 0.22)) = 0.08
        _FresnelPower("Soft Grazing Lift Power", Range(1.0, 5.0)) = 2.6

        [Header(Legacy Unused Properties Kept for SRP Material Parity)]
        _BaseAlpha("Legacy Base Alpha Unused in V6", Range(0.05, 0.95)) = 0.74
        _EdgeAlpha("Legacy Edge Alpha Unused in V6", Range(0.25, 0.95)) = 0.82
        _GridScale("Legacy Grid Scale Unused in V6", Float) = 3.2
        _BorderWidth("Legacy Border Unused in V6", Range(0.005, 0.12)) = 0.0
        _EmitterFrameInset("Legacy Frame Inset Unused in V6", Range(0.01, 0.15)) = 0.045
        _BaseEmitterHeightUV("Legacy Emitter Height Unused in V6", Range(0.02, 0.25)) = 0.12
        _TopFadeStartUV("Legacy Top Fade Unused in V6", Range(0.35, 0.95)) = 0.55
    }

    SubShader
    {
        // V6 Valorant-Style Cool-Cyan Rising Buy Phase Barrier Curtain:
        // - Less transparent rich glowing energy emerging from floor crack (alpha ~0.64..0.80 near floor)
        // - Smooth upward fade pow(1 - uv.y, 1.72) -> 0.00 with organic rising painterly energy wisps
        // - STRICTLY ZERO top outline, ZERO bottom stripe, ZERO rectangular frame/rail borders!
        // - ZERO Depth/Opaque reads, 0 textures, 100% SRP Batcher compatible!
        Tags
        {
            "RenderPipeline" = "UniversalPipeline"
            "RenderType" = "Transparent"
            "Queue" = "Transparent+10"
            "IgnoreProjector" = "True"
        }
        LOD 100

        HLSLINCLUDE
        #include "Includes/BranchCommon.hlsl"

        CBUFFER_START(UnityPerMaterial)
            half4 _AttackerColor;
            half4 _CoreColor;
            half4 _UpperColor;
            half4 _DefenderColor;
            half  _BaseOpacity;
            half  _VerticalFadePower;
            float _ScrollSpeed;
            float _WispScale;
            half  _WispStrength;
            half  _SideFadeWidth;
            half  _FresnelPower;
            half  _BaseAlpha;
            half  _EdgeAlpha;
            float _GridScale;
            half  _BorderWidth;
            half  _EmitterFrameInset;
            half  _BaseEmitterHeightUV;
            half  _TopFadeStartUV;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }

            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex BarrierVert
            #pragma fragment BarrierFrag

            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                float2 uv         : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv         : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                half3  normalWS   : TEXCOORD2;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings BarrierVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                VertexPositionInputs posInputs = GetVertexPositionInputs(input.positionOS.xyz);
                output.positionCS = posInputs.positionCS;
                output.positionWS = posInputs.positionWS;
                output.normalWS   = half3(TransformObjectToWorldNormal(input.normalOS));
                output.uv         = input.uv;
                return output;
            }

            half4 BarrierFrag(Varyings input, bool isFrontFace : SV_IsFrontFace) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                // RSUV bit 0: 0 = Attacker Cool Icy Cyan (#38CCFF), 1 = Defender Crimson
                uint teamBit = unity_RendererUserValue & 1u;
                half3 bodyCol  = (teamBit == 0u) ? _AttackerColor.rgb : _DefenderColor.rgb;
                half3 coreCol  = (teamBit == 0u) ? _CoreColor.rgb     : lerp(_DefenderColor.rgb, half3(1.0h, 0.88h, 0.86h), 0.65h);
                half3 upperCol = (teamBit == 0u) ? _UpperColor.rgb    : (_DefenderColor.rgb * half3(0.72h, 0.42h, 0.56h));

                half3 n = NormalizeNormalPerPixel(isFrontFace ? input.normalWS : -input.normalWS);
                half3 v = GetWorldSpaceNormalizeViewDir(input.positionWS);
                half ndv = saturate(dot(n, v));
                half fresnel = half(pow(max(0.0001, 1.0 - float(ndv)), float(_FresnelPower)));
                half obliqueSoft = lerp(0.76h, 1.0h, smoothstep(0.04h, 0.24h, ndv));

                half uvX = half(saturate(input.uv.x));
                half uvY = half(saturate(input.uv.y));

                // 1. World-space rising painterly energy wisps & mist ribbons (AA band-limited, ZERO grid/scanlines!)
                float alongM = input.positionWS.x + input.positionWS.z;
                float t      = _Time.y * _ScrollSpeed;
                float fwWisp = max(fwidth(alongM) * _WispScale, 0.001);
                half  hiBand = 1.0h - smoothstep(0.22h, 0.52h, half(fwWisp));

                float wPhase1 = alongM * _WispScale + sin(input.positionWS.y * 0.85 - t * 1.15) * 0.80;
                float wPhase2 = alongM * (_WispScale * 2.25) - input.positionWS.y * 1.35 + t * 1.75 + sin(alongM * 0.65) * 1.30;
                half  wisp1   = half(sin(wPhase1) * 0.5 + 0.5);
                half  wisp2   = half(cos(wPhase2) * 0.5 + 0.5) * hiBand;
                half  plume   = wisp1 * 0.62h + wisp2 * 0.38h;

                // Gentle buoyant upward pulse wave drifting from floor crack into open air
                half risingWave = half(pow(saturate(sin(input.positionWS.y * 1.35 - t * 2.40 + wisp1 * 1.6) * 0.5 + 0.5), 3.0));

                // 2. Smooth Upward Dissipation pow(1 - uv.y, 1.72) -> 0.00 (STRICTLY ZERO top/bottom/side borders!)
                // Organic wisp perturbation softens the upper dissipation silhouette so zero flat line ever appears.
                half warpedY     = saturate(uvY - (plume - 0.5h) * (0.14h * uvY * (1.0h - uvY)));
                half baseDensity = half(pow(max(0.0001, 1.0 - float(warpedY)), float(_VerticalFadePower)));
                half topZeroLock = smoothstep(1.0h, 0.84h, uvY); // Guarantees alpha == 0.000 strictly below top edge!
                half sideDist    = min(uvX, 1.0h - uvX);
                half sideFeather = smoothstep(0.0h, max(_SideFadeWidth, 0.03h), sideDist + (plume - 0.5h) * 0.025h);

                // 3. Soft Organic Floor-Crack Energy Plume (NO hard bottom line or rectangular bar!)
                half crackPlume = half(exp(-float(uvY) * 5.2)) * (0.86h + 0.28h * plume);

                // 4. Final Substantial Lower-Curtain Opacity (~0.64..0.80 at base -> smooth 0.00 at top!)
                half wispMod = lerp(1.0h, 0.82h + plume * 0.36h + risingWave * 0.14h, _WispStrength);
                half alpha   = saturate((_BaseOpacity * baseDensity * wispMod + crackPlume * 0.12h + fresnel * 0.09h * baseDensity) * topZeroLock * sideFeather * obliqueSoft);
                if (alpha <= 0.004h)
                    discard;

                // 5. Cool Icy VALORANT Cyan Vertical Gradient (#B8F4FF fissure core -> #38CCFF body -> #1490EB upper fade)
                half3 col = lerp(upperCol, bodyCol, smoothstep(0.06h, 0.68h, baseDensity));
                col += bodyCol * (risingWave * 0.14h * baseDensity + wisp2 * 0.12h * baseDensity);
                col = lerp(col, coreCol * 1.24h, saturate(crackPlume * 0.74h + wisp2 * crackPlume * 0.22h));

                col = BranchApplyHeightFog(col, input.positionWS);
                return half4(col, alpha);
            }
            ENDHLSL
        }
    }

    FallBack Off
}
