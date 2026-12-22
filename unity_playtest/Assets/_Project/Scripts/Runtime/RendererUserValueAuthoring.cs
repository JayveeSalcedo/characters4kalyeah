using UnityEngine;

namespace Branch.Rendering
{
    /// <summary>
    /// Contract B locked team / tactical rim presets for SH_Char_StylizedHero (bits 0..2).
    /// </summary>
    public enum HeroTeamRimPreset : byte
    {
        LocalWarm = 0,             // #FFE0B2 (neutral 0u fallback)
        EnemyCrimson = 1,          // #FF3B2F
        EnemyColorblindYellow = 2, // #FFE600
        AllyCyan = 3,              // #38D9FF
        AllyEmerald = 4,           // #2CE6A8
        ShieldGold = 5,            // #FFD166
        VeilViolet = 6             // #B56BFF (ReconViolet)
    }

    /// <summary>
    /// Zero-Update() [ExecuteAlways] authoring & runtime helper for Unity 6.3-6.5 Renderer Shader User Value (RSUV).
    /// Strictly invokes MeshRenderer.SetShaderUserValue(uint) or SkinnedMeshRenderer.SetShaderUserValue(uint)
    /// (never MaterialPropertyBlock, never base Renderer) so SRP Batcher and GPU Resident Drawer remain unbroken.
    /// </summary>
    [ExecuteAlways]
    [DisallowMultipleComponent]
    public sealed class RendererUserValueAuthoring : MonoBehaviour
    {
        public enum TargetMode
        {
            Environment = 0,
            Hero = 1,
            BuyBarrier = 2,
            Raw = 3
        }

        [Header("Target Scope")]
        [SerializeField] private TargetMode mode = TargetMode.Environment;
        [SerializeField] private bool applyToChildRenderers = true;

        [Header("Environment (SH_Env_StylizedLit / SH_Env_FakeInteriorWindow)")]
        [Tooltip("If true and all fields are neutral, emits 0u so shaders hit the lightmap-safe neutral fallback.")]
        [SerializeField] private bool useNeutralZeroWhenDefault = true;
        [Range(0, 15)] [SerializeField] private int zonePaletteIndex = 0;
        [Range(0.88f, 1.105f)] [SerializeField] private float microValue = 1.0f;
        [Range(0f, 1.99f)] [SerializeField] private float grimeMultiplier = 1.0f;
        [Range(0, 15)] [SerializeField] private int windowSeed = 0;
        [Range(0.5f, 2.0f)] [SerializeField] private float glowBoost = 1.0f;
        [Range(0f, 1f)] [SerializeField] private float eventPulseOrDamage = 0f;

        [Header("Hero (SH_Char_StylizedHero V2)")]
        [SerializeField] private HeroTeamRimPreset teamRimPreset = HeroTeamRimPreset.LocalWarm;
        [Range(0f, 1f)] [SerializeField] private float localFadeAlpha = 1.0f;
        [Range(0f, 1.99f)] [SerializeField] private float rimScale = 1.0f;
        [Range(0f, 1f)] [SerializeField] private float hitFlash = 0f;
        [Range(0f, 1f)] [SerializeField] private float statusOverlay = 0f;

        [Header("Buy Barrier (SH_VFX_BuyBarrier)")]
        [SerializeField] private bool isDefenderBarrier = false;

        [Header("Raw / Debug")]
        [SerializeField] private uint rawPackedValue = 0u;

        private MeshRenderer[] m_CachedMeshRenderers;
        private SkinnedMeshRenderer[] m_CachedSkinnedRenderers;
        private bool m_RenderersCached;

        public uint CurrentPackedValue => ComputePackedValue();
        public float LocalFadeAlpha => localFadeAlpha;

        private void OnEnable()
        {
            RefreshRendererCache();
            Apply();
        }

        private void OnValidate()
        {
            RefreshRendererCache();
            Apply();
        }

        public void RefreshRendererCache()
        {
            if (applyToChildRenderers)
            {
                m_CachedMeshRenderers = GetComponentsInChildren<MeshRenderer>(true);
                m_CachedSkinnedRenderers = GetComponentsInChildren<SkinnedMeshRenderer>(true);
            }
            else
            {
                var mr = GetComponent<MeshRenderer>();
                m_CachedMeshRenderers = mr != null ? new[] { mr } : System.Array.Empty<MeshRenderer>();

                var smr = GetComponent<SkinnedMeshRenderer>();
                m_CachedSkinnedRenderers = smr != null ? new[] { smr } : System.Array.Empty<SkinnedMeshRenderer>();
            }

            m_RenderersCached = true;
        }

        public uint ComputePackedValue()
        {
            switch (mode)
            {
                case TargetMode.Environment:
                    return PackEnvironment(
                        zonePaletteIndex,
                        microValue,
                        grimeMultiplier,
                        windowSeed,
                        glowBoost,
                        eventPulseOrDamage,
                        useNeutralZeroWhenDefault);

                case TargetMode.Hero:
                    return PackHero(teamRimPreset, rimScale, hitFlash, statusOverlay, localFadeAlpha);

                case TargetMode.BuyBarrier:
                    return PackBuyBarrier(isDefenderBarrier);

                case TargetMode.Raw:
                default:
                    return rawPackedValue;
            }
        }

        public void Apply()
        {
            if (!m_RenderersCached)
                RefreshRendererCache();

            uint packed = ComputePackedValue();
            rawPackedValue = packed;
            ApplyRaw(packed);
        }

        public void ApplyRaw(uint packedValue)
        {
            if (!m_RenderersCached)
                RefreshRendererCache();

            rawPackedValue = packedValue;

            if (m_CachedMeshRenderers != null)
            {
                for (int i = 0; i < m_CachedMeshRenderers.Length; i++)
                {
                    if (m_CachedMeshRenderers[i] != null)
                        m_CachedMeshRenderers[i].SetShaderUserValue(packedValue);
                }
            }

            if (m_CachedSkinnedRenderers != null)
            {
                for (int i = 0; i < m_CachedSkinnedRenderers.Length; i++)
                {
                    if (m_CachedSkinnedRenderers[i] != null)
                        m_CachedSkinnedRenderers[i].SetShaderUserValue(packedValue);
                }
            }
        }

        public void SetEnvironmentValues(
            int paletteIdx,
            float microVal = 1.0f,
            float grimeMult = 1.0f,
            int winSeed = 0,
            float windowGlowBoost = 1.0f,
            float pulseOrDamage = 0f)
        {
            mode = TargetMode.Environment;
            zonePaletteIndex = Mathf.Clamp(paletteIdx, 0, 15);
            microValue = Mathf.Clamp(microVal, 0.88f, 1.105f);
            grimeMultiplier = Mathf.Clamp(grimeMult, 0f, 1.99f);
            windowSeed = Mathf.Clamp(winSeed, 0, 15);
            glowBoost = Mathf.Clamp(windowGlowBoost, 0.5f, 2.0f);
            eventPulseOrDamage = Mathf.Clamp01(pulseOrDamage);
            Apply();
        }

        /// <summary>
        /// Zero-GC runtime updater for destructible shutter crack wear or live objective pulses (bits 24..31).
        /// </summary>
        public void SetEventPulse(float pulse01)
        {
            eventPulseOrDamage = Mathf.Clamp01(pulse01);
            Apply();
        }

        /// <summary>
        /// Zero-GC runtime updater for hero team Fresnel rim, hit-flash, status overlay, and optional Bayer fade.
        /// </summary>
        public void SetHeroState(
            HeroTeamRimPreset preset,
            float rimScaleMult = 1.0f,
            float hitFlash01 = 0f,
            float statusOverlay01 = 0f,
            float fadeAlpha = 1.0f)
        {
            mode = TargetMode.Hero;
            teamRimPreset = preset;
            rimScale = Mathf.Clamp(rimScaleMult, 0f, 1.99f);
            hitFlash = Mathf.Clamp01(hitFlash01);
            statusOverlay = Mathf.Clamp01(statusOverlay01);
            localFadeAlpha = Mathf.Clamp01(fadeAlpha);
            Apply();
        }

        /// <summary>
        /// Zero-GC tight-wall Bayer 4x4 screen-door dither fade updater (packs 5-bit fade into Hero RSUV bits 3..7).
        /// alpha = 1.0f -> fully opaque (0u fade bits); alpha = 0.0f -> fully clipped.
        /// </summary>
        public void SetHeroLocalFade(float alpha)
        {
            float clamped = Mathf.Clamp01(alpha);
            if (mode == TargetMode.Hero && Mathf.Abs(localFadeAlpha - clamped) < 0.004f)
                return;

            mode = TargetMode.Hero;
            localFadeAlpha = clamped;
            Apply();
        }

        /// <summary>
        /// Zero-GC runtime rim intensity override (e.g., set to 0.0f when occluded behind BranchTacticalSmoke!).
        /// </summary>
        public void SetHeroRimScale(float scale)
        {
            float clamped = Mathf.Clamp(scale, 0f, 1.99f);
            if (mode == TargetMode.Hero && Mathf.Abs(rimScale - clamped) < 0.004f)
                return;

            mode = TargetMode.Hero;
            rimScale = clamped;
            Apply();
        }

        public void SetBuyBarrierTeam(bool isDefender)
        {
            mode = TargetMode.BuyBarrier;
            isDefenderBarrier = isDefender;
            Apply();
        }

        /// <summary>
        /// Contract B exact 32-bit packing for SH_Env_StylizedLit & SH_Env_FakeInteriorWindow.
        /// </summary>
        public static uint PackEnvironment(
            int zonePaletteIdx = 0,
            float microVal = 1.0f,
            float grimeMult = 1.0f,
            int winSeed = 0,
            float glowBoost = 1.0f,
            float eventPulse = 0.0f,
            bool returnZeroWhenNeutral = true)
        {
            uint pal = (uint)Mathf.Clamp(zonePaletteIdx, 0, 15);
            uint micro = (uint)Mathf.Clamp(Mathf.RoundToInt(8.0f + (microVal - 1.0f) / 0.015f), 0, 15);
            uint grime = (uint)Mathf.Clamp(Mathf.RoundToInt(grimeMult * 128.0f), 0, 255);
            uint seed = (uint)Mathf.Clamp(winSeed, 0, 15);

            uint glow;
            if (glowBoost <= 1.0f)
                glow = (uint)Mathf.Clamp(Mathf.RoundToInt((glowBoost - 0.5f) / 0.5f * 8.0f), 0, 8);
            else
                glow = (uint)Mathf.Clamp(8 + Mathf.RoundToInt((glowBoost - 1.0f) * 7.0f), 8, 15);

            uint pulse = (uint)Mathf.Clamp(Mathf.RoundToInt(Mathf.Clamp01(eventPulse) * 255.0f), 0, 255);

            if (returnZeroWhenNeutral &&
                pal == 0u && micro == 8u && grime == 128u && seed == 0u && glow == 8u && pulse == 0u)
            {
                return 0u;
            }

            return pal
                 | (micro << 4)
                 | (grime << 8)
                 | (seed << 16)
                 | (glow << 20)
                 | (pulse << 24);
        }

        /// <summary>
        /// Contract B V2 exact 32-bit packing for SH_Char_StylizedHero:
        /// - 0u = LocalWarm, fade=1.0 (opaque), rimScale=1.0, hitFlash=0.0, statusOverlay=0.0
        /// - b0..2  : HeroTeamRimPreset (0..6)
        /// - b3..7  : LocalTightWallFade (0 = 1.0 opaque, 1..31 = Bayer 4x4 fade -> 0.0)
        /// - b8..15 : RimScale (0 -> 1.0 fallback; 1..255 -> v / 128.0; note rimScale == 0 uses 1 -> ~0.008 or explicit 0)
        /// - b16..23: HitFlash (0..255 => 0..1.0)
        /// - b24..31: StatusOverlay (0..255 => 0..1.0)
        /// </summary>
        public static uint PackHero(
            HeroTeamRimPreset teamRim = HeroTeamRimPreset.LocalWarm,
            float rimScale = 1.0f,
            float hitFlash = 0.0f,
            float statusOverlay = 0.0f,
            float localFadeAlpha = 1.0f)
        {
            uint preset = (uint)teamRim & 0x7u;
            uint fadeBits = (uint)Mathf.Clamp(Mathf.RoundToInt((1.0f - Mathf.Clamp01(localFadeAlpha)) * 31.0f), 0, 31);
            uint rimBits = Mathf.Approximately(rimScale, 1.0f)
                ? 0u
                : (uint)Mathf.Clamp(Mathf.RoundToInt(rimScale * 128.0f), 1, 255);
            uint flashBits = (uint)Mathf.Clamp(Mathf.RoundToInt(Mathf.Clamp01(hitFlash) * 255.0f), 0, 255);
            uint statusBits = (uint)Mathf.Clamp(Mathf.RoundToInt(Mathf.Clamp01(statusOverlay) * 255.0f), 0, 255);

            return preset
                 | (fadeBits << 3)
                 | (rimBits << 8)
                 | (flashBits << 16)
                 | (statusBits << 24);
        }

        public static uint PackBuyBarrier(bool isDefender) => isDefender ? 1u : 0u;

        public static void SetOnMeshRenderer(MeshRenderer renderer, uint packedValue)
        {
            if (renderer != null)
                renderer.SetShaderUserValue(packedValue);
        }

        public static void SetOnSkinnedMeshRenderer(SkinnedMeshRenderer renderer, uint packedValue)
        {
            if (renderer != null)
                renderer.SetShaderUserValue(packedValue);
        }
    }
}
