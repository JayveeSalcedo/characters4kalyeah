Shader "BRANCH/VFX/BuyBarrierFloorCrack"
{
    Properties
    {
        [Header(V6 Glowing Floor Fissure Cool Cyan Palette RSUV bit 0)]
        [HDR] _AttackerColor("Attacker Cool Cyan Spill Color", Color) = (0.22, 0.80, 1.00, 1)
        [HDR] _CoreColor("White Hot Fissure Throat Color", Color) = (0.76, 0.97, 1.00, 1)
        [HDR] _DefenderColor("Defender Crimson Spill Color", Color) = (0.96, 0.22, 0.30, 1)
        _RimDarkColor("Chiseled Fracture Edge Dark Color", Color) = (0.04, 0.09, 0.15, 1)

        [Header(Procedural Jagged Crack and Soft Ground Light Bleed)]
        _CrackFrequency("World Jagged Crack Frequency", Float) = 1.15
        _CrackJaggedness("Crack Lateral Wander Strength", Range(0.2, 1.4)) = 0.92
        _CrackWidthUV("Fissure Throat Half Width UV", Range(0.012, 0.09)) = 0.036
        _FloorBleedStrength("Soft Cyan Floor Light Spill Opacity", Range(0.0, 0.95)) = 0.56
        _CoreBoostHDR("Fissure Core HDR Glow Multiplier", Range(0.8, 2.2)) = 1.42
        _EndFadeUV("Barrier Wall End Pinch Feather UV", Range(0.02, 0.22)) = 0.075
        _PulseSpeed("Fissure Energy Shimmer Speed", Float) = 0.95
    }

    SubShader
    {
        // V6 Procedural Glowing Jagged Floor Fissure Strip (0.70m wide decal directly under each Buy Barrier):
        // - 0 textures (0.00 MB VRAM), 0 Depth/Opaque reads, 100% SRP Batcher compatible!
        // - Chiseled dark fracture lip + radiant #B8F4FF jagged fissure + soft #38CCFF floor spill
        // - Smoothly fades to 0.000 alpha well inside strip perimeter -> ZERO rectangular quad outline!
        Tags
        {
            "RenderPipeline" = "UniversalPipeline"
            "RenderType" = "Transparent"
            "Queue" = "Transparent-10"
            "IgnoreProjector" = "True"
        }
        LOD 100

        HLSLINCLUDE
        #include "Includes/BranchCommon.hlsl"

        CBUFFER_START(UnityPerMaterial)
            half4 _AttackerColor;
            half4 _CoreColor;
            half4 _DefenderColor;
            half4 _RimDarkColor;
            float _CrackFrequency;
            float _CrackJaggedness;
            half  _CrackWidthUV;
            half  _FloorBleedStrength;
            half  _CoreBoostHDR;
            half  _EndFadeUV;
            float _PulseSpeed;
        CBUFFER_END

        float BranchTriWave(float x)
        {
            return abs(frac(x) - 0.5) * 4.0 - 1.0;
        }
        ENDHLSL

        Pass
        {
            Name "FloorCrackForward"
            Tags { "LightMode" = "UniversalForward" }

            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off
            Offset -1, -1

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex CrackVert
            #pragma fragment CrackFrag

            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv         : TEXCOORD0; // uv.x = along barrier span, uv.y = across 0.70m width (0.5 = center)
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv         : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings CrackVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                VertexPositionInputs posInputs = GetVertexPositionInputs(input.positionOS.xyz);
                output.positionCS = posInputs.positionCS;
                output.positionWS = posInputs.positionWS;
                output.uv         = input.uv;
                return output;
            }

            half4 CrackFrag(Varyings input) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                uint teamBit = unity_RendererUserValue & 1u;
                half3 spillCol = (teamBit == 0u) ? _AttackerColor.rgb : _DefenderColor.rgb;
                half3 coreCol  = (teamBit == 0u) ? _CoreColor.rgb     : lerp(_DefenderColor.rgb, half3(1.0h, 0.90h, 0.88h), 0.72h);

                half uvX = half(saturate(input.uv.x));
                half uvY = half(saturate(input.uv.y));

                // World-space meters along barrier span (1:1 on both 0-deg EW and 90-deg NS barriers!)
                float alongM = input.positionWS.x + input.positionWS.z;

                // 1. Multi-octave piecewise-linear jagged stone fracture path centered around uv.y = 0.5
                float f = max(_CrackFrequency, 0.25);
                float jag1 = BranchTriWave(alongM * 0.42 * f + 0.17) * 0.082;
                float jag2 = BranchTriWave(alongM * 1.18 * f + 0.63) * 0.042;
                float jag3 = BranchTriWave(alongM * 2.85 * f + 0.31) * 0.018;
                float centerY = 0.5 + (jag1 + jag2 + jag3) * _CrackJaggedness;

                // Smoothly pinch crack closed at both wall ends & guarantee 0.000 alpha at strip edges
                half endFade = smoothstep(0.0h, max(_EndFadeUV, 0.03h), min(uvX, 1.0h - uvX));
                half edgeY   = smoothstep(0.0h, 0.24h, min(uvY, 1.0h - uvY));

                half widthVar   = 0.72h + 0.56h * half(sin(alongM * 1.75 + 0.9) * 0.5 + 0.5);
                half crackHalfW = _CrackWidthUV * widthVar * (0.20h + 0.80h * endFade);

                half distMain = half(abs(float(uvY) - centerY));

                // 2. Angular secondary hairline fracture spurs radiating out from the main rift
                float spurFreq = 0.78 * f;
                float spurCell = floor(alongM * spurFreq);
                float spurU    = frac(alongM * spurFreq) - 0.5;
                float spurSign = (frac(spurCell * 0.371 + 0.13) > 0.5) ? 1.0 : -1.0;
                float spurY    = centerY + spurSign * abs(spurU) * 0.48;
                float spurSpan = smoothstep(0.36, 0.02, abs(spurU));
                half  distSpur = half(abs(float(uvY) - spurY) + (1.0 - spurSpan) * 0.28);
                half  distMin  = min(distMain, distSpur * 1.38h + 0.012h);

                // 3. Band-limited anti-aliased masks (zero jagged shimmer at oblique angles!)
                half fw        = max(half(fwidth(input.uv.y)) * 1.20h, 0.004h);
                half coreMask  = (1.0h - smoothstep(crackHalfW * 0.52h, crackHalfW * 0.52h + fw, distMain)) * endFade;
                half crackBody = (1.0h - smoothstep(crackHalfW, crackHalfW + fw * 1.45h, distMin)) * endFade;
                half rimDark   = (1.0h - smoothstep(crackHalfW + 0.016h, crackHalfW + 0.036h + fw, distMin)) * (1.0h - crackBody) * endFade * edgeY;
                half bleedGlow = half(exp(-float(distMain) * 7.2)) * _FloorBleedStrength * endFade * edgeY;

                // Subtle living energy pulse traveling along the floor fissure
                half shimmer = 0.88h + 0.12h * half(sin(alongM * 2.35 - _Time.y * _PulseSpeed * 3.0) * 0.5 + 0.5);

                half alpha = saturate(max(max(crackBody * 0.96h, rimDark * 0.78h), bleedGlow * shimmer));
                if (alpha <= 0.004h)
                    discard;

                // 4. Layered color composite: dark stone fracture bevel -> luminous cool cyan spill -> hot white-cyan rift
                half3 col = spillCol * (0.92h * shimmer);
                col = lerp(col, _RimDarkColor.rgb, saturate(rimDark * 0.85h * (1.0h - crackBody)));
                col = lerp(col, spillCol * (1.18h * shimmer), crackBody);
                col = lerp(col, coreCol * (_CoreBoostHDR * shimmer), coreMask);

                col = BranchApplyHeightFog(col, input.positionWS);
                return half4(col, alpha);
            }
            ENDHLSL
        }
    }

    FallBack Off
}
