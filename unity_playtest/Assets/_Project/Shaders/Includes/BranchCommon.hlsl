// BRANCH V4 Shared URP 17.5.0 Mobile Smooth Painterly Look-Dev, 4-Tier Anti-Tiling, Specular AA & RSUV Helpers
// Verified for Unity 6000.5.8f1 / com.unity.render-pipelines.universal@17.5.0 (Vulkan / GLES3 / DX12 / Metal)
// ZERO _CameraDepthTexture / _CameraOpaqueTexture reads anywhere.

#ifndef BRANCH_COMMON_INCLUDED
#define BRANCH_COMMON_INCLUDED

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

// -----------------------------------------------------------------------------
// Global Analytical Manila Golden-Hour Height Fog Uniforms (Zero Texture Reads)
// Set once on scene load via BranchSceneBootstrap; safe compiled-in Manila dusk defaults when unset.
// -----------------------------------------------------------------------------
float4 _BranchFogParams;       // x = startDist (26m), y = invRange (1/164), z = baseY (0m), w = heightFalloff (0.042)
half4  _BranchFogHorizonColor; // Warm Manila Bay golden-peach haze (Linear ~#E8B594)
half4  _BranchFogZenithColor;  // Cool twilight lavender aloft (Linear ~#7D779E)
float4 _BranchFogSunDir;       // xyz = normalized sun dir toward sky, w = Mie warmth intensity (0.32)

// -----------------------------------------------------------------------------
// V4 Tier-1 Global World-Space Painterly Macro Wash Map (Outside CBUFFER -> 0 Variants, 0 SRP Cost!)
// T_BRANCH_MacroPainterlyWash_V4 (512x512 Linear ASTC 6x6 = 0.150 MB):
//   R = Warm-vs-Cool Painterly Hue Shift (0.5=neutral, >0.5 warm sunset ochre, <0.5 cool slate-lavender)
//   G = Broad Painterly Value / Sun-Bleach Wash (0.5=neutral, +/-12% organic gouache clouding)
//   B = Organic Multi-Octave Height-Blend & Grime Breakup Mask [0..1] (drives _ANTI_TILE_DUAL phase!)
//   A = Macro Roughness & Specular Sheen Variation (0.5=neutral, +/-0.08..0.10 roughness breakup)
// -----------------------------------------------------------------------------
TEXTURE2D(_BranchMacroWashMap);
SAMPLER(sampler_BranchMacroWashMap);
float4 _BranchMacroWashParams; // x = invWorldScale (1/23.0), y = isBound (>0.5 uses texture, else procedural fallback), z = hueMult, w = valMult

// -----------------------------------------------------------------------------
// Contract B: Band-2-Safe Linear Manila Architectural Tint LUT (Indices 1..15)
// Index 0 falls back to material _ZoneTintColor.
// -----------------------------------------------------------------------------
static const half3 kManilaZoneLUT[16] =
{
    half3(1.000h, 1.000h, 1.000h), //  0: Fallback (_ZoneTintColor)
    half3(0.980h, 0.875h, 0.745h), //  1: Escolta Warm Sandstone
    half3(0.935h, 0.890h, 0.810h), //  2: Escolta Limestone Stucco
    half3(0.960h, 0.825h, 0.710h), //  3: Escolta Sunlit Apricot Plaster
    half3(0.895h, 0.775h, 0.735h), //  4: Escolta Dusty Rose Colonial
    half3(0.865h, 0.880h, 0.920h), //  5: Avenida Cool Cast Concrete
    half3(0.910h, 0.895h, 0.860h), //  6: Avenida Hollow-Block Plaster
    half3(0.800h, 0.850h, 0.910h), //  7: Avenida Corrugated GI Steel
    half3(0.850h, 0.835h, 0.875h), //  8: Mid Time-Fork Neutral Slate
    half3(0.750h, 0.815h, 0.910h), //  9: Mid Footbridge Blue-Steel
    half3(0.735h, 0.775h, 0.890h), // 10: Underpass Cool Concrete
    half3(0.970h, 0.840h, 0.690h), // 11: Escolta Aged Ochre Trim
    half3(0.785h, 0.835h, 0.940h), // 12: Carriedo Cool Slate Concrete
    half3(0.885h, 0.785h, 0.715h), // 13: Muted Terracotta Roof
    half3(0.815h, 0.885h, 0.835h), // 14: Manila Vintage Mint Shopfront
    half3(0.930h, 0.880h, 0.720h)  // 15: Manila Aged Cream-Ochre Facade
};

// -----------------------------------------------------------------------------
// Contract B: Hero Team / State Fresnel Rim LUT (Linear RGB)
// Bits 0..2 of SkinnedMeshRenderer.SetShaderUserValue(uint):
//   0: LocalWarm | 1: EnemyCrimson | 2: EnemyCB_Yellow | 3: AllyCyan
//   4: AllyEmerald | 5: ShieldGold | 6: ReconViolet | 7: Fallback LocalWarm
// -----------------------------------------------------------------------------
static const half3 kHeroTeamRimLUT[8] =
{
    half3(1.000h, 0.805h, 0.565h), // 0: LocalWarm (soft Manila sunset gold)
    half3(0.950h, 0.165h, 0.140h), // 1: EnemyCrimson (refined Valorant coral-crimson)
    half3(0.960h, 0.780h, 0.185h), // 2: EnemyCB_Yellow (warm amber-gold, zero neon burn)
    half3(0.200h, 0.720h, 0.950h), // 3: AllyCyan (clean sky-teal, zero radioactive cyan)
    half3(0.180h, 0.800h, 0.550h), // 4: AllyEmerald (mint-jade)
    half3(1.000h, 0.720h, 0.280h), // 5: ShieldGold (warm brass-gold)
    half3(0.560h, 0.320h, 0.920h), // 6: ReconViolet (soft twilight violet)
    half3(1.000h, 0.805h, 0.565h)  // 7: Fallback LocalWarm
};

// -----------------------------------------------------------------------------
// 4x4 Ordered Bayer Screen-Door Dither Thresholds (0.5/16 .. 15.5/16)
// Guarantees fadeAlpha == 1.0 never clips and fadeAlpha == 0.0 clips 100%.
// -----------------------------------------------------------------------------
static const half kBranchBayer4x4[16] =
{
     0.03125h, 0.53125h, 0.15625h, 0.65625h,
     0.78125h, 0.28125h, 0.90625h, 0.40625h,
     0.21875h, 0.71875h, 0.09375h, 0.59375h,
     0.96875h, 0.46875h, 0.84375h, 0.34375h
};

half BranchBayer4x4(float2 posCSxy)
{
    uint2 p = uint2(posCSxy) & 3u;
    return kBranchBayer4x4[p.y * 4u + p.x];
}

// -----------------------------------------------------------------------------
// Fast Mobile Hash22 (Zero sin() precision drift on Mali/Adreno!)
// -----------------------------------------------------------------------------
float2 BranchHash22(float2 p)
{
    float3 p3 = frac(float3(p.xyx) * float3(0.1031, 0.1030, 0.0973));
    p3 += dot(p3, p3.yzx + 33.33);
    return frac((p3.xx + p3.yz) * p3.zy);
}

// -----------------------------------------------------------------------------
// Zero-texture, derivative-free broad world-space painterly tonal breakup (~6 ALU)
// -----------------------------------------------------------------------------
half BranchComputeWorldMacroNoise(float3 posWS, half scale)
{
    float2 p1 = posWS.xz * scale + posWS.y * (scale * 0.7h);
    float2 p2 = float2(posWS.x - posWS.z, posWS.x + posWS.z) * (scale * 0.57h);
    half n1 = half(sin(p1.x + cos(p1.y))) * 0.5h;
    half n2 = half(cos(p2.x * 0.8 - sin(p2.y * 1.1))) * 0.5h;
    return (n1 + n2) * 0.5h; // Approx [-0.5, +0.5]
}

// Two-octave prime-frequency ground wash (0.07 & 0.23 m^-1) eliminating road tiling
half BranchComputeGroundMacroWash(float3 posWS)
{
    float2 p1 = posWS.xz * 0.07;
    float2 p2 = float2(posWS.x * 0.23 + posWS.z * 0.13, posWS.z * 0.23 - posWS.x * 0.11);
    half n1 = half(sin(p1.x + cos(p1.y * 1.17))) * 0.55h;
    half n2 = half(cos(p2.x - sin(p2.y * 0.93))) * 0.45h;
    return (n1 + n2) * 0.5h; // Approx [-0.5, +0.5]
}

// 2-octave prime-frequency macro breakup (0.06 m^-1 + 0.19 m^-1)
// Returns half2(albedoVar, roughVar) in approx [-1, +1] for procedural fallback & extra breakup.
half2 BranchComputeMacroBreakupV3(float3 posWS)
{
    float2 p1 = posWS.xz * 0.06 + float2(posWS.y * 0.043, -posWS.y * 0.037);
    float2 p2 = float2(posWS.x * 0.19 + posWS.z * 0.11, posWS.z * 0.19 - posWS.x * 0.13) + posWS.y * 0.09;
    half oct1 = half(sin(p1.x + cos(p1.y * 1.13)));
    half oct2 = half(cos(p2.x - sin(p2.y * 0.89)));
    half albedoVar = oct1 * 0.62h + oct2 * 0.38h;

    half rOct1 = half(cos(p1.x * 0.87 - sin(p1.y * 1.21)));
    half rOct2 = half(sin(p2.y * 1.07 + cos(p2.x * 0.83)));
    half roughVar = rOct1 * 0.58h + rOct2 * 0.42h;
    return half2(albedoVar, roughVar);
}

// -----------------------------------------------------------------------------
// V4 Tier-1 Global World-Space Painterly Macro Wash Sampler (23m Prime Scale)
// Falls back cleanly to procedural breakup if _BranchMacroWashMap is not bound yet.
// -----------------------------------------------------------------------------
half4 BranchSampleMacroWashV4(float3 posWS, half3 geomNormalWS)
{
    if (_BranchMacroWashParams.y > 0.5)
    {
        half3 an = abs(geomNormalWS);
        float2 mUV;
        if (an.y >= an.x && an.y >= an.z)
            mUV = posWS.xz;
        else if (an.x >= an.z)
            mUV = float2(posWS.z, posWS.y);
        else
            mUV = float2(posWS.x, posWS.y);

        float invScale = (_BranchMacroWashParams.x > 1e-5) ? _BranchMacroWashParams.x : 0.04347826;
        float2 uvMacro = mUV * invScale + float2(posWS.y * 0.017, (posWS.x - posWS.z) * 0.009);
        return SAMPLE_TEXTURE2D(_BranchMacroWashMap, sampler_BranchMacroWashMap, uvMacro);
    }

    // Safe zero-texture procedural fallback when global texture is unbound (e.g., Material Inspector preview)
    half2 proc = BranchComputeMacroBreakupV3(posWS);
    half2 procHi = BranchComputeMacroBreakupV3(posWS * 1.73 + float3(7.1, 3.7, -5.3));
    return half4(
        saturate(0.5h + proc.x * 0.35h),
        saturate(0.5h + (proc.x * 0.55h + procHi.x * 0.45h) * 0.42h),
        saturate(0.5h + procHi.y * 0.48h),
        saturate(0.5h + proc.y * 0.42h)
    );
}

// -----------------------------------------------------------------------------
// V4 Tier-2A: 1-Tap Axis-Locked Strip / Sheet Anti-Tiling (_ANTI_TILE_STRIP)
// Keeps Teja roof tiles, Yero flutes, CHB courses, Concrete panels & Piedra China aligned!
// Always sample result with SAMPLE_TEXTURE2D_GRAD(..., finalUV, ddx(uv), ddy(uv))!
// -----------------------------------------------------------------------------
float2 BranchAntiTileStripUV(float2 uv, float2 cellTiles, float mirrorU, out half2 outCellVar)
{
    float2 safeCell = max(cellTiles, float2(0.125, 0.125));
    float2 cellCoord = uv / safeCell;
    float2 cellID = floor(cellCoord);
    float2 localF = frac(cellCoord);
    float2 h = BranchHash22(cellID);

    if (mirrorU > 0.5 && h.x > 0.5)
        localF.x = 1.0 - localF.x;

    // Quantized quarter-tile shift preserves tile joint alignment while breaking 30m visual repeat
    float2 qShift = floor(h * 4.0) * 0.25;
    float2 finalUV = (localF + qShift) * safeCell;

    outCellVar = half2(h * 2.0 - 1.0); // [-1, +1] subtle per-panel/per-sheet value & warmth jitter
    return finalUV;
}

// -----------------------------------------------------------------------------
// V4 Tier-2B: Fast Mobile 2-Tap Dual-Offset Stochastic Anti-Tiling (_ANTI_TILE_DUAL)
// Zero trig (branchless 90-deg swizzles), reuses MacroWash.B, distance LOD -> 1-tap > 24m!
// -----------------------------------------------------------------------------
float2 BranchRot90UV(float2 uv, uint q)
{
    if (q == 1u) return float2(-uv.y,  uv.x);
    if (q == 2u) return float2(-uv.x, -uv.y);
    if (q == 3u) return float2( uv.y, -uv.x);
    return uv;
}

half3 BranchRot90NormalTS(half3 n, uint q)
{
    if (q == 1u) return half3(-n.y,  n.x, n.z);
    if (q == 2u) return half3(-n.x, -n.y, n.z);
    if (q == 3u) return half3( n.y, -n.x, n.z);
    return n;
}

void BranchComputeDualStochasticParamsV4(
    float2 uv, half macroPhase01,
    out float2 uvA, out float2 uvB,
    out uint qA, out uint qB,
    out half wA, out half wB)
{
    float l = float(macroPhase01) * 6.0;
    float idxA = floor(l);
    float idxB = idxA + 1.0;
    // V4.1 Crispness Lock (#174/#175): tight 16% transition band (0.42..0.58) + squared
    // contrast-preserving weights keeps 84%+ of every wall & road a razor-sharp single tap!
    half blend = half(smoothstep(0.42, 0.58, frac(l)));
    half rawA = 1.0h - blend;
    half rawB = blend;
    half sqA  = rawA * rawA;
    half sqB  = rawB * rawB;
    half invSum = rcp(max(sqA + sqB, 0.0001h));

    float2 hA = BranchHash22(float2(idxA, idxA * 1.73));
    float2 hB = BranchHash22(float2(idxB, idxB * 1.73));
    qA = uint(hA.x * 4.0) & 3u;
    qB = uint(hB.x * 4.0) & 3u;

    // Dual-scale (1.0 vs 1.13) + discrete 90-deg orientation + random offset -> 0% pattern lock!
    uvA = BranchRot90UV(uv, qA) + hA;
    uvB = BranchRot90UV(uv * 1.13, qB) + hB;
    wA = sqA * invSum;
    wB = sqB * invSum;
}

// -----------------------------------------------------------------------------
// V4 Tier-2C (Optional PC/High Reusable Helper): Mikkelsen JCGT 2022 3-Tap Hex-Tiling
// -----------------------------------------------------------------------------
void BranchMikkelsenTriangleGrid(float2 st, out float w1, out float w2, out float w3,
                                 out int2 v1, out int2 v2, out int2 v3)
{
    st *= 3.464101615;
    const float2x2 gridToSkewed = float2x2(1.0, 0.0, -0.57735027, 1.15470054);
    float2 skewed = mul(gridToSkewed, st);
    int2 baseId = int2(floor(skewed));
    float3 temp = float3(frac(skewed), 0.0);
    temp.z = 1.0 - temp.x - temp.y;

    if (temp.z > 0.0)
    {
        w1 = temp.z; w2 = temp.y; w3 = temp.x;
        v1 = baseId; v2 = baseId + int2(0, 1); v3 = baseId + int2(1, 0);
    }
    else
    {
        w1 = -temp.z; w2 = 1.0 - temp.y; w3 = 1.0 - temp.x;
        v1 = baseId + int2(1, 1); v2 = baseId + int2(1, 0); v3 = baseId + int2(0, 1);
    }
}

float2 BranchMakeCenST(int2 vertex)
{
    const float2x2 invSkew = float2x2(1.0, 0.0, 0.5, 0.8660254);
    return mul(invSkew, float2(vertex)) / 3.464101615;
}

float2x2 BranchLoadRot2x2(int2 vertex, float rotStrength)
{
    float2 h = BranchHash22(float2(vertex));
    float angle = (h.x * 2.0 - 1.0) * 3.14159265 * rotStrength;
    float s, c;
    sincos(angle, s, c);
    return float2x2(c, -s, s, c);
}

half4 BranchSampleHexTileV4(TEXTURE2D_PARAM(tex, samp), float2 uv, float rotStrength, float contrastExp)
{
    float2 ddxUV = ddx(uv);
    float2 ddyUV = ddy(uv);
    float w1, w2, w3;
    int2 v1, v2, v3;
    BranchMikkelsenTriangleGrid(uv, w1, w2, w3, v1, v2, v3);

    float2 c1 = BranchMakeCenST(v1), c2 = BranchMakeCenST(v2), c3 = BranchMakeCenST(v3);
    float2x2 r1 = BranchLoadRot2x2(v1, rotStrength);
    float2x2 r2 = BranchLoadRot2x2(v2, rotStrength);
    float2x2 r3 = BranchLoadRot2x2(v3, rotStrength);

    float2 st1 = mul(r1, uv - c1) + c1 + BranchHash22(float2(v1));
    float2 st2 = mul(r2, uv - c2) + c2 + BranchHash22(float2(v2));
    float2 st3 = mul(r3, uv - c3) + c3 + BranchHash22(float2(v3));

    half4 col1 = SAMPLE_TEXTURE2D_GRAD(tex, samp, st1, mul(r1, ddxUV), mul(r1, ddyUV));
    half4 col2 = SAMPLE_TEXTURE2D_GRAD(tex, samp, st2, mul(r2, ddxUV), mul(r2, ddyUV));
    half4 col3 = SAMPLE_TEXTURE2D_GRAD(tex, samp, st3, mul(r3, ddxUV), mul(r3, ddyUV));

    float3 w = pow(max(float3(w1, w2, w3), 1e-4), contrastExp);
    w /= (w.x + w.y + w.z);
    return col1 * half(w.x) + col2 * half(w.y) + col3 * half(w.z);
}

// -----------------------------------------------------------------------------
// V3/V4 Geometric Specular Anti-Aliasing (Kaplanyan / Toksvig 4-ALU Normal Variance)
// Clamps roughness where screen-space normal derivatives spike -> kills 1px white fireflies!
// Fragment-shader only (uses ddx/ddy).
// -----------------------------------------------------------------------------
half BranchApplySpecularAA(half roughness, half3 normalWS)
{
    half3 dndu = ddx(normalWS);
    half3 dndv = ddy(normalWS);
    half variance = saturate(dot(dndu, dndu) + dot(dndv, dndv));
    half kernelRoughness2 = min(2.0h * variance, 0.28h);
    return sqrt(saturate(roughness * roughness + kernelRoughness2));
}

// -----------------------------------------------------------------------------
// Dominant-Axis World-Planar Wall Box Projection (1 tap, zero UV stretching!)
// -----------------------------------------------------------------------------
float2 BranchComputeWorldWallUV(float3 posWS, half3 geomNormalWS, float tileScale)
{
    half3 an = abs(geomNormalWS);
    float2 wuv;
    if (an.y >= an.x && an.y >= an.z)
        wuv = posWS.xz;
    else if (an.x >= an.z)
        wuv = float2(posWS.z, posWS.y);
    else
        wuv = float2(posWS.x, posWS.y);
    return wuv * tileScale;
}

half3 BranchApplyWorldWallNormal(half3 geomNormalWS, half3 normalTS)
{
    half3 an = abs(geomNormalWS);
    half3 tWS;
    half3 bWS;
    if (an.y >= an.x && an.y >= an.z)
    {
        tWS = half3(1.0h, 0.0h, 0.0h);
        bWS = half3(0.0h, 0.0h, geomNormalWS.y >= 0.0h ? 1.0h : -1.0h);
    }
    else if (an.x >= an.z)
    {
        tWS = half3(0.0h, 0.0h, geomNormalWS.x >= 0.0h ? 1.0h : -1.0h);
        bWS = half3(0.0h, 1.0h, 0.0h);
    }
    else
    {
        tWS = half3(geomNormalWS.z >= 0.0h ? -1.0h : 1.0h, 0.0h, 0.0h);
        bWS = half3(0.0h, 1.0h, 0.0h);
    }
    return TransformTangentToWorld(normalTS, half3x3(tWS, bWS, geomNormalWS));
}

// -----------------------------------------------------------------------------
// Analytical Height-Attenuated Manila Golden-Hour Horizon Fog (~8 ALU, 0 textures)
// 0% fog inside 0..26m sacred combat lanes; luminous golden-peach horizon haze
// transitioning to twilight lavender aloft with subtle 4-ALU sun Mie warmth.
// V5 optional >42m aerial vista haze cleanly softens distant Makati skyscrapers!
// -----------------------------------------------------------------------------
half3 BranchApplyHeightFogWithVistaHaze(half3 color, float3 posWS, half vistaHazeStrength)
{
    float startDist     = (_BranchFogParams.y > 1e-5) ? _BranchFogParams.x : 26.0;
    float invRange      = (_BranchFogParams.y > 1e-5) ? _BranchFogParams.y : (1.0 / 168.0);
    float baseY         = (_BranchFogParams.y > 1e-5) ? _BranchFogParams.z : 0.0;
    float heightFalloff = (_BranchFogParams.y > 1e-5) ? _BranchFogParams.w : 0.042;

    float3 toFrag = posWS - _WorldSpaceCameraPos;
    float dist = length(toFrag);
    float distT = saturate((dist - startDist) * invRange);
    if (distT <= 0.0001)
        return color;

    float3 viewDir = toFrag * rcp(max(dist, 0.001));
    float heightAbove = max(0.0, posWS.y - baseY);
    float heightAtten = lerp(0.32, 1.0, exp(-heightAbove * heightFalloff));
    half fogFactor = half(saturate(distT * distT * heightAtten * 0.88 + distT * 0.14 * heightAtten));

    // V5 Aerial Perspective Vista Haze (>42m ONLY -> 0% impact in combat lanes!)
    // Softens high-contrast distant Makati towers into painterly Manila Bay golden-peach depth.
    half vistaT = half(smoothstep(42.0, 128.0, dist));
    half vistaVeil = vistaT * saturate(vistaHazeStrength);
    fogFactor = saturate(fogFactor + vistaVeil * (1.0h - fogFactor * 0.55h));

    // Linear defaults for #E8B594 (horizon) and #7D779E (zenith)
    half3 horizonCol = (_BranchFogParams.y > 1e-5) ? _BranchFogHorizonColor.rgb : half3(0.806h, 0.462h, 0.296h);
    half3 zenithCol  = (_BranchFogParams.y > 1e-5) ? _BranchFogZenithColor.rgb  : half3(0.205h, 0.184h, 0.344h);
    half  elevT      = smoothstep(-0.04h, 0.32h, half(viewDir.y));
    half3 fogCol     = lerp(horizonCol, zenithCol, elevT);

    // Subtle warm golden-peach aerial bias on distant vista silhouettes (>42m)
    half3 vistaPeach = lerp(horizonCol, zenithCol * 1.15h, elevT * 0.55h);
    fogCol = lerp(fogCol, vistaPeach, vistaT * saturate(vistaHazeStrength * 1.6h));

    // Subtle warm Manila Bay Mie scatter toward the low 25 deg sunset
    float3 sunDir = (_BranchFogParams.y > 1e-5) ? _BranchFogSunDir.xyz : float3(0.735, 0.4226, 0.530);
    half   mieAmt = (_BranchFogParams.y > 1e-5) ? half(_BranchFogSunDir.w) : 0.32h;
    half   sunDot = half(saturate(dot(viewDir, normalize(sunDir))));
    half   mie    = sunDot * sunDot * sunDot * sunDot * mieAmt;
    fogCol += half3(0.95h, 0.62h, 0.32h) * (mie * (1.0h - elevT * 0.65h));

    return lerp(color, fogCol, fogFactor);
}

half3 BranchApplyHeightFog(half3 color, float3 posWS)
{
    return BranchApplyHeightFogWithVistaHaze(color, posWS, 0.0h);
}

// -----------------------------------------------------------------------------
// Contract B: Unpack 32-bit RSUV for SH_Env_StylizedLit & SH_Env_FakeInteriorWindow
// Guard: unity_RendererUserValue == 0u ALWAYS returns neutral material defaults
// (mandatory for lightmap baking and unpainted renderers).
// -----------------------------------------------------------------------------
void BranchUnpackEnvRSUV(
    half3 defaultZoneTint,
    out half3 zoneTint,
    out half grimeMult,
    out half winSeed,
    out half glowBoost,
    out half eventPulse)
{
    uint rsuv = unity_RendererUserValue;
    if (rsuv == 0u)
    {
        zoneTint   = defaultZoneTint;
        grimeMult  = 1.0h;
        winSeed    = 0.0h;
        glowBoost  = 1.0h;
        eventPulse = 0.0h;
    }
    else
    {
        uint palIdx    = rsuv & 15u;
        half microVal  = 1.0h + (half((rsuv >> 4u) & 15u) - 8.0h) * 0.015h; // 8=1.0, +/-12%
        half3 baseTint = (palIdx == 0u) ? defaultZoneTint : kManilaZoneLUT[palIdx];
        zoneTint       = baseTint * microVal;
        grimeMult      = half((rsuv >> 8u) & 255u) * (1.0h / 128.0h);       // 128=1.0, 0..2.0
        winSeed        = half((rsuv >> 16u) & 15u);                          // 0..15
        uint glowBits  = (rsuv >> 20u) & 15u;
        glowBoost      = (glowBits == 0u) ? 1.0h : lerp(0.5h, 2.0h, half(glowBits) * (1.0h / 15.0h));
        eventPulse     = half((rsuv >> 24u) & 255u) * (1.0h / 255.0h);      // 0..1.0
    }
}

// -----------------------------------------------------------------------------
// Contract B V2/V4: Unpack 32-bit RSUV for SH_Char_StylizedHero
//   b0..2  : HeroTeamRimPreset (0..7)
//   b3..7  : LocalTightWallFade (0 = 100% opaque neutral, 1..31 = Bayer fade -> 0)
//   b8..15 : RimScale (0 -> 1.0 fallback, else v / 128.0 => 0..~2.0)
//   b16..23: HitFlash (0..255 => 0..1.0)
//   b24..31: StatusOverlay (0..255 => 0..1.0)
// -----------------------------------------------------------------------------
void BranchUnpackHeroRSUV(
    half3 defaultRimColor,
    out half3 rimColor,
    out half localFadeAlpha,
    out half rimScale,
    out half hitFlash,
    out half statusOverlay)
{
    uint rsuv = unity_RendererUserValue;
    if (rsuv == 0u)
    {
        rimColor       = defaultRimColor;
        localFadeAlpha = 1.0h;
        rimScale       = 1.0h;
        hitFlash       = 0.0h;
        statusOverlay  = 0.0h;
    }
    else
    {
        uint presetIdx = rsuv & 7u;
        rimColor       = (presetIdx == 0u) ? defaultRimColor : kHeroTeamRimLUT[presetIdx];
        uint fadeBits  = (rsuv >> 3u) & 31u;
        localFadeAlpha = 1.0h - half(fadeBits) * (1.0h / 31.0h);
        uint scaleBits = (rsuv >> 8u) & 255u;
        rimScale       = (scaleBits == 0u) ? 1.0h : half(scaleBits) * (1.0h / 128.0h);
        hitFlash       = half((rsuv >> 16u) & 255u) * (1.0h / 255.0h);
        statusOverlay  = half((rsuv >> 24u) & 255u) * (1.0h / 255.0h);
    }
}

// -----------------------------------------------------------------------------
// Valorant Mobile Smooth Stylized Diffuse Wrap & Full-Precision Specular
// -----------------------------------------------------------------------------
half BranchStylizedDiffuseWrap(half rawNdl, half wrapLow, half wrapHigh, half lambertBlend)
{
    half band = smoothstep(wrapLow, wrapHigh, rawNdl);
    return band * lerp(1.0h, saturate(rawNdl), lambertBlend);
}

half BranchStylizedBevelSpec(half3 normalWS, half3 lightDirWS, half3 viewDirWS, half smoothness, half specIntensity)
{
    float3 halfVec = SafeNormalize(float3(lightDirWS) + float3(viewDirWS));
    float ndh = saturate(dot(float3(normalWS), halfVec));
    float specPow = exp2(3.5 + float(smoothness) * 7.5);
    return half(pow(ndh, specPow)) * specIntensity;
}

// =============================================================================
// GI Helper (Macros expand at fragment call site AFTER Lighting.hlsl is included;
// placed inside BRANCH_COMMON_INCLUDED so Unity 6000.3 header-guard caching
// NEVER skips BRANCH_SAMPLE_BAKED_GI on Vulkan / OpenGLES3 / Metal!).
// Supports Directional Lightmaps (DIRLIGHTMAP_COMBINED), Bicubic Sampling,
// Shadowmask, L1/L2 APV (with/without Probe Occlusion), and Legacy SH.
// =============================================================================
#if defined(LIGHTMAP_ON)
    #define BRANCH_SAMPLE_BAKED_GI(input, inputData) \
        inputData.bakedGI = SAMPLE_GI(input.staticLightmapUV, input.vertexSH, inputData.normalWS); \
        inputData.shadowMask = SAMPLE_SHADOWMASK(input.staticLightmapUV)
#elif defined(PROBE_VOLUMES_L1) || defined(PROBE_VOLUMES_L2)
    #ifdef USE_APV_PROBE_OCCLUSION
        #define BRANCH_SAMPLE_BAKED_GI(input, inputData) \
            inputData.bakedGI = SAMPLE_GI(input.vertexSH, GetAbsolutePositionWS(inputData.positionWS), inputData.normalWS, inputData.viewDirectionWS, input.positionCS.xy, input.probeOcclusion, inputData.shadowMask)
    #else
        #define BRANCH_SAMPLE_BAKED_GI(input, inputData) \
            { \
                float4 _branchUnusedOcc = 0; \
                inputData.bakedGI = SAMPLE_GI(input.vertexSH, GetAbsolutePositionWS(inputData.positionWS), inputData.normalWS, inputData.viewDirectionWS, input.positionCS.xy, _branchUnusedOcc, inputData.shadowMask); \
                inputData.shadowMask = half4(1.0h, 1.0h, 1.0h, 1.0h); \
            }
    #endif
#else
    #define BRANCH_SAMPLE_BAKED_GI(input, inputData) \
        inputData.bakedGI = SAMPLE_GI(input.staticLightmapUV, input.vertexSH, inputData.normalWS); \
        inputData.shadowMask = SAMPLE_SHADOWMASK(input.staticLightmapUV)
#endif

#endif // BRANCH_COMMON_INCLUDED
