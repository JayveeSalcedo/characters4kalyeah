using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kalyeah.Playtest
{
    /// <summary>
    /// 1:1 Blender-Faithful Authentic Filipino Tie-Dye Street-Craft Props & Natural VFX Factory for Hero #7: C10_Tere
    /// (Controller — Dr. Kwak-Kwak Knot / Goma Pitikan Sleep / Trumpo Spinning Top)!
    /// Loads all 4 watertight hero props (SM_Prop_KwakKnotOrb, SM_Prop_GomaBand, SM_Prop_Trumpo, SM_Prop_TrumpoTansan)
    /// and all 5 organic sunlit-BRANCH VFX meshes (SM_FX_Tere_KwakTetherZone, SM_FX_Tere_SleepZzzHalo,
    /// SM_FX_Tere_TrumpoDizzyVortex, SM_FX_Tere_DizzyHeadSpiral, SM_FX_Tere_GroundPreviewRing) from
    /// Resources/TereVFX/, mapping ALL 14 Blender submesh material slots accurately by exact material name
    /// so ZERO grey fallback materials exist.
    /// Wraps every Blender FBX inside an identity Y-up pivot (InstantiateWrapped) preserving Blender's -90 deg X
    /// axis conversion cleanly.
    /// </summary>
    public static class TereVFXFactory
    {
        // Authentic 1990s Filipino Tie-Dye, Goma Pitikan & Trumpo Palette calibrated 1:1 to build_tere_props_vfx.py!
        public static readonly Color ColTieDyeTurq  = new Color(0.160f, 0.840f, 0.900f, 1.00f); // vibrant aqua-turquoise tie-dye spiral
        public static readonly Color ColTieDyeLav   = new Color(0.640f, 0.400f, 0.960f, 1.00f); // dreamy amethyst-lavender tie-dye
        public static readonly Color ColTieDyeMag   = new Color(0.930f, 0.300f, 0.680f, 1.00f); // juicy berry-magenta rose tie-dye
        public static readonly Color ColTieDyeMari  = new Color(0.990f, 0.770f, 0.200f, 1.00f); // sunlit marigold-amber tie-dye flash
        public static readonly Color ColTieDyeCream = new Color(0.970f, 0.950f, 0.990f, 1.00f); // bleached cotton tie-dye cinch crease

        public static readonly Color ColGomaCoral   = new Color(0.960f, 0.340f, 0.540f, 1.00f); // classic Filipino coral-pink goma band
        public static readonly Color ColGomaAccent  = new Color(0.985f, 0.480f, 0.320f, 1.00f); // vibrant coral-tangerine elastic tie band
        public static readonly Color ColGomaLav     = new Color(0.720f, 0.440f, 0.960f, 1.00f); // dreamy lavender elastic sheen

        public static readonly Color ColWoodHoney   = new Color(0.770f, 0.560f, 0.330f, 1.00f); // bayabas/narra honey-teak hardwood
        public static readonly Color ColWoodGold    = new Color(0.990f, 0.800f, 0.220f, 1.00f); // hand-painted marigold spin stripe
        public static readonly Color ColSteelNail   = new Color(0.865f, 0.895f, 0.935f, 1.00f); // brushed forged steel trumpo nail
        public static readonly Color ColCordHemp    = new Color(0.915f, 0.855f, 0.725f, 1.00f); // natural Filipino abaca tyate cord
        public static readonly Color ColTansanRed   = new Color(0.890f, 0.160f, 0.180f, 1.00f); // retro crimson sari-sari tansan cap

        public static readonly Color ColChalkViolet = new Color(0.560f, 0.260f, 0.940f, 1.00f); // deep braided violet street-chalk edge
        public static readonly Color ColChalkTeal   = new Color(0.160f, 0.855f, 0.905f, 1.00f); // crisp vivid turquoise street-chalk core
        public static readonly Color ColMistLav     = new Color(0.665f, 0.440f, 0.965f, 1.00f); // dreamy lavender tie-dye swirl mist
        public static readonly Color ColMistTurq    = new Color(0.180f, 0.860f, 0.920f, 1.00f); // silky vivid turquoise swirl mist

        public static readonly Color ColSleepBot    = new Color(0.410f, 0.510f, 0.925f, 1.00f); // pastel twilight-indigo cloud underside
        public static readonly Color ColSleepMid    = new Color(0.640f, 0.720f, 0.975f, 1.00f); // soft lullaby periwinkle mid-cloud
        public static readonly Color ColSleepTop    = new Color(0.840f, 0.910f, 1.000f, 1.00f); // airy sky-lavender cloud crown
        public static readonly Color ColZzzCore     = new Color(0.965f, 0.945f, 1.000f, 1.00f); // luminous pastel lavender-white Z core
        public static readonly Color ColZzzRim      = new Color(0.350f, 0.520f, 0.965f, 1.00f); // twilight-periwinkle contour rim
        public static readonly Color ColDizzyGold   = new Color(1.000f, 0.880f, 0.420f, 1.00f); // sunlit butter-gold dizzy star-bead

        // Native Blender prop dimensions & VFX unit radii (metres, matching build_tere_props_vfx.py)
        public const float NATIVE_TETHER_RADIUS  = 2.00f;
        public const float NATIVE_VORTEX_RADIUS  = 2.00f;
        public const float NATIVE_PREVIEW_RADIUS = 2.00f;
        public const float NATIVE_GOMA_LEN       = 0.140f; // 0.140m stretched loop along local Z in Unity
        public const float NATIVE_TRUMPO_HEIGHT  = 0.155f; // grounded on forged steel nail tip at y = 0

        // Cached FBX prefabs
        private static GameObject _prefabKwakKnotOrb;
        private static GameObject _prefabGomaBand;
        private static GameObject _prefabTrumpo;
        private static GameObject _prefabTrumpoTansan;
        private static GameObject _prefabKwakTetherZone;
        private static GameObject _prefabSleepZzzHalo;
        private static GameObject _prefabTrumpoDizzyVortex;
        private static GameObject _prefabDizzyHeadSpiral;
        private static GameObject _prefabGroundPreviewRing;

        // Cached URP shaders (registered in BlendPlaytestSceneBuilder.EnsureAlwaysIncludedVfxShaders)
        private static Shader _shToonChar;
        private static Shader _shUrpLit;
        private static Shader _shChalkStroke;
        private static Shader _shMistAura;
        private static Shader _shCelVfx;
        private static Shader _shFluffyCloud;
        private static Shader _shParticlesUnlit;
        private static Shader _shSpritesDefault;
        private static Shader _shUnlitFallback;

        // Cached shared opaque hero-prop materials (ZERO grey fallback across all 14 slots!)
        private static Material _matTieDyeCloth;
        private static Material _matGomaBandAccent;
        private static Material _matGomaBandMain;
        private static Material _matTrumpoWood;
        private static Material _matTrumpoSteelNail;
        private static Material _matTrumpoCord;
        private static Material _matTansanSteel;

        private static bool _loaded;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStaticsOnPlay()
        {
            _loaded = false;
            _prefabKwakKnotOrb = null;
            _prefabGomaBand = null;
            _prefabTrumpo = null;
            _prefabTrumpoTansan = null;
            _prefabKwakTetherZone = null;
            _prefabSleepZzzHalo = null;
            _prefabTrumpoDizzyVortex = null;
            _prefabDizzyHeadSpiral = null;
            _prefabGroundPreviewRing = null;

            _matTieDyeCloth = null;
            _matGomaBandAccent = null;
            _matGomaBandMain = null;
            _matTrumpoWood = null;
            _matTrumpoSteelNail = null;
            _matTrumpoCord = null;
            _matTansanSteel = null;
        }

        public static void EnsureLoaded()
        {
            if (_loaded && _matTieDyeCloth != null) return;
            _loaded = true;

            _prefabKwakKnotOrb       = Resources.Load<GameObject>("TereVFX/SM_Prop_KwakKnotOrb");
            _prefabGomaBand          = Resources.Load<GameObject>("TereVFX/SM_Prop_GomaBand");
            _prefabTrumpo            = Resources.Load<GameObject>("TereVFX/SM_Prop_Trumpo");
            _prefabTrumpoTansan      = Resources.Load<GameObject>("TereVFX/SM_Prop_TrumpoTansan");
            _prefabKwakTetherZone    = Resources.Load<GameObject>("TereVFX/SM_FX_Tere_KwakTetherZone");
            _prefabSleepZzzHalo      = Resources.Load<GameObject>("TereVFX/SM_FX_Tere_SleepZzzHalo");
            _prefabTrumpoDizzyVortex = Resources.Load<GameObject>("TereVFX/SM_FX_Tere_TrumpoDizzyVortex");
            _prefabDizzyHeadSpiral   = Resources.Load<GameObject>("TereVFX/SM_FX_Tere_DizzyHeadSpiral");
            _prefabGroundPreviewRing = Resources.Load<GameObject>("TereVFX/SM_FX_Tere_GroundPreviewRing");

            _shToonChar       = Shader.Find("KALYEAH/ToonCharacterURP");
            _shUrpLit         = Shader.Find("Universal Render Pipeline/Lit");
            _shChalkStroke    = Shader.Find("KALYEAH/NardaChalkStrokeURP");
            _shMistAura       = Shader.Find("KALYEAH/JumongNaturalMistAuraURP");
            _shCelVfx         = Shader.Find("KALYEAH/NardaCelVFXURP");
            _shFluffyCloud    = Shader.Find("KALYEAH/NardaV5FluffyCloudURP");
            _shParticlesUnlit = Shader.Find("Universal Render Pipeline/Particles/Unlit");
            _shSpritesDefault = Shader.Find("Sprites/Default");
            _shUnlitFallback  = Shader.Find("Universal Render Pipeline/Unlit") ?? _shSpritesDefault;

            // --- Hero Prop 1: SM_Prop_KwakKnotOrb (TieDyeCloth, GomaBandAccent) ---
            // Swirling turquoise/lavender/magenta/marigold tie-dye cloth + bleached cinch creases baked in Blender `Col`!
            _matTieDyeCloth = CreateVertexColorPropMat(
                "MAT_Prop_Tere_TieDyeCloth",
                fallbackCol: ColTieDyeLav,
                coreTint: new Color(0.98f, 0.96f, 0.99f, 1f),
                midTint:  new Color(1.08f, 1.06f, 1.10f, 1f),
                rimTint:  new Color(1.24f, 1.20f, 1.28f, 1f),
                coreInt: 1.14f, midInt: 1.28f, rimInt: 1.54f);

            _matGomaBandAccent = CreateToonSolidMat(
                "MAT_Prop_Tere_GomaBandAccent",
                baseCol: ColGomaAccent,
                shadowTint: new Color(0.56f, 0.14f, 0.24f, 1f),
                rimCol: ColTieDyeCream,
                emissionCol: new Color(0.16f, 0.05f, 0.06f, 1f),
                metallic: 0.04f, smoothness: 0.48f, specStrength: 0.62f, rimStrength: 0.70f,
                outlineWidth: 0.0008f, outlineCol: new Color(0.32f, 0.08f, 0.14f, 1f));

            // --- Hero Prop 2: SM_Prop_GomaBand (GomaBandMain) ---
            _matGomaBandMain = CreateToonSolidMat(
                "MAT_Prop_Tere_GomaBandMain",
                baseCol: ColGomaCoral,
                shadowTint: new Color(0.52f, 0.10f, 0.36f, 1f),
                rimCol: ColGomaLav,
                emissionCol: new Color(0.22f, 0.06f, 0.14f, 1f),
                metallic: 0.02f, smoothness: 0.56f, specStrength: 0.78f, rimStrength: 0.82f,
                outlineWidth: 0.0009f, outlineCol: new Color(0.34f, 0.06f, 0.20f, 1f));

            // --- Hero Prop 3: SM_Prop_Trumpo (TrumpoWood, TrumpoSteelNail, TrumpoCord) ---
            // Lathe-turned honey-teak wood + hand-painted teal, plum & marigold spin stripes baked in Blender `Col`!
            _matTrumpoWood = CreateVertexColorPropMat(
                "MAT_Prop_Tere_TrumpoWood",
                fallbackCol: ColWoodHoney,
                coreTint: new Color(0.98f, 0.96f, 0.93f, 1f),
                midTint:  new Color(1.08f, 1.06f, 1.02f, 1f),
                rimTint:  new Color(1.24f, 1.18f, 1.06f, 1f),
                coreInt: 1.12f, midInt: 1.26f, rimInt: 1.52f);

            _matTrumpoSteelNail = CreateToonSolidMat(
                "MAT_Prop_Tere_TrumpoSteelNail",
                baseCol: ColSteelNail,
                shadowTint: new Color(0.36f, 0.42f, 0.52f, 1f),
                rimCol: Color.white,
                emissionCol: new Color(0.12f, 0.13f, 0.16f, 1f),
                metallic: 0.90f, smoothness: 0.86f, specStrength: 1.58f, rimStrength: 0.88f,
                outlineWidth: 0.0008f, outlineCol: new Color(0.16f, 0.18f, 0.24f, 1f));

            _matTrumpoCord = CreateToonSolidMat(
                "MAT_Prop_Tere_TrumpoCord",
                baseCol: ColCordHemp,
                shadowTint: new Color(0.54f, 0.42f, 0.26f, 1f),
                rimCol: new Color(1.00f, 0.97f, 0.88f, 1f),
                emissionCol: new Color(0.06f, 0.05f, 0.03f, 1f),
                metallic: 0.00f, smoothness: 0.26f, specStrength: 0.30f, rimStrength: 0.48f,
                outlineWidth: 0.0008f, outlineCol: new Color(0.34f, 0.25f, 0.14f, 1f));

            // --- Hero Prop 4: SM_Prop_TrumpoTansan (TansanSteel, TrumpoCord) ---
            // Retro crimson-red & white scalloped crown bottle cap + brushed tinplate underside baked in Blender `Col`!
            _matTansanSteel = CreateVertexColorPropMat(
                "MAT_Prop_Tere_TansanSteel",
                fallbackCol: ColTansanRed,
                coreTint: new Color(0.98f, 0.97f, 0.97f, 1f),
                midTint:  new Color(1.10f, 1.09f, 1.09f, 1f),
                rimTint:  new Color(1.30f, 1.28f, 1.24f, 1f),
                coreInt: 1.14f, midInt: 1.30f, rimInt: 1.62f);
        }

        // =====================================================================
        // IDENTITY-WRAPPER FBX INSTANTIATION & NAME-SAFE SUBMESH BINDER
        // =====================================================================

        public static GameObject InstantiateWrapped(string name, GameObject prefab, Transform parent)
        {
            var wrapper = new GameObject(name);
            wrapper.transform.SetParent(parent, false);
            wrapper.transform.localPosition = Vector3.zero;
            wrapper.transform.localRotation = Quaternion.identity;
            wrapper.transform.localScale = Vector3.one;
            if (prefab != null)
            {
                var inner = UnityEngine.Object.Instantiate(prefab, wrapper.transform);
                inner.name = prefab.name;
            }
            return wrapper;
        }

        private static void ApplyNamedSubmeshMaterials(
            GameObject root,
            (string key, Material mat)[] namedMats,
            bool castShadows = false)
        {
            if (root == null || namedMats == null || namedMats.Length == 0) return;
            foreach (var r in root.GetComponentsInChildren<Renderer>(true))
            {
                var srcMats = r.sharedMaterials;
                int count = Mathf.Max(1, srcMats != null ? srcMats.Length : 1);
                var assigned = new Material[count];
                for (int i = 0; i < count; i++)
                {
                    string srcName = (srcMats != null && i < srcMats.Length && srcMats[i] != null)
                        ? srcMats[i].name : string.Empty;
                    Material chosen = null;
                    if (!string.IsNullOrEmpty(srcName))
                    {
                        for (int k = 0; k < namedMats.Length; k++)
                        {
                            if (!string.IsNullOrEmpty(namedMats[k].key) &&
                                srcName.IndexOf(namedMats[k].key, StringComparison.OrdinalIgnoreCase) >= 0)
                            {
                                chosen = namedMats[k].mat;
                                break;
                            }
                        }
                    }
                    if (chosen == null)
                        chosen = namedMats[Mathf.Min(i, namedMats.Length - 1)].mat;
                    assigned[i] = chosen;
                }
                r.sharedMaterials = assigned;
                r.shadowCastingMode = castShadows ? ShadowCastingMode.On : ShadowCastingMode.Off;
                r.receiveShadows = castShadows;
            }
        }

        // =====================================================================
        // MATERIAL BUILDERS (ALL 14 TERE SLOTS — ZERO GREY FALLBACKS!)
        // =====================================================================

        private static Material CreateToonSolidMat(
            string matName, Color baseCol, Color shadowTint, Color rimCol, Color emissionCol,
            float metallic, float smoothness, float specStrength, float rimStrength, float outlineWidth, Color outlineCol)
        {
            Shader sh = _shToonChar ?? _shUrpLit ?? _shUnlitFallback;
            var m = new Material(sh) { name = matName };
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", baseCol);
            if (m.HasProperty("_Color")) m.SetColor("_Color", baseCol);
            if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", metallic);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", smoothness);
            if (m.HasProperty("_CelThreshold")) m.SetFloat("_CelThreshold", 0.04f);
            if (m.HasProperty("_CelSmoothness")) m.SetFloat("_CelSmoothness", 0.055f);
            if (m.HasProperty("_ShadowTint")) m.SetColor("_ShadowTint", shadowTint);
            if (m.HasProperty("_ShadowStrength")) m.SetFloat("_ShadowStrength", 0.42f);
            if (m.HasProperty("_SpecThreshold")) m.SetFloat("_SpecThreshold", 0.54f);
            if (m.HasProperty("_SpecStrength")) m.SetFloat("_SpecStrength", specStrength);
            if (m.HasProperty("_RimColor")) m.SetColor("_RimColor", rimCol);
            if (m.HasProperty("_RimStrength")) m.SetFloat("_RimStrength", rimStrength);
            if (m.HasProperty("_RimPower")) m.SetFloat("_RimPower", 3.0f);
            if (m.HasProperty("_OutlineWidth")) m.SetFloat("_OutlineWidth", outlineWidth);
            if (m.HasProperty("_OutlineColor")) m.SetColor("_OutlineColor", outlineCol);
            if (m.HasProperty("_EmissionColor")) m.SetColor("_EmissionColor", emissionCol);
            if (m.HasProperty("_Cull")) m.SetFloat("_Cull", 2f);
            return m;
        }

        /// <summary>
        /// Opaque (or alpha-fadeable) vertex-colored hero prop & luminous status glyph material via
        /// KALYEAH/NardaCelVFXURP Mode 0 (multiplies Blender `Col` vertex colors with a sunlit 3-stop Fresnel ramp!).
        /// </summary>
        private static Material CreateVertexColorPropMat(
            string matName, Color fallbackCol,
            Color coreTint, Color midTint, Color rimTint,
            float coreInt = 1.12f, float midInt = 1.26f, float rimInt = 1.52f,
            bool alphaFadeable = false)
        {
            if (_shCelVfx != null)
            {
                var m = new Material(_shCelVfx) { name = matName };
                m.SetFloat("_ShaderMode", 0f);
                m.SetColor("_Color", coreTint);
                m.SetColor("_MidColor", midTint);
                m.SetColor("_RimColor", rimTint);
                m.SetFloat("_Intensity", coreInt);
                m.SetFloat("_MidIntensity", midInt);
                m.SetFloat("_RimIntensity", rimInt);
                m.SetFloat("_MidPos", 0.50f);
                m.SetFloat("_FresnelPower", 1.10f);
                m.SetFloat("_Alpha", 1.0f);
                m.SetFloat("_Cull", 2f);
                m.SetFloat("_ZWrite", alphaFadeable ? 0f : 1f);
                if (alphaFadeable)
                {
                    m.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
                    m.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
                }
                else
                {
                    m.SetFloat("_SrcBlend", (float)BlendMode.One);
                    m.SetFloat("_DstBlend", (float)BlendMode.Zero);
                    m.renderQueue = (int)RenderQueue.Geometry + 5;
                }
                return m;
            }
            if (_shParticlesUnlit != null)
            {
                var p = new Material(_shParticlesUnlit) { name = matName };
                if (p.HasProperty("_Surface")) p.SetFloat("_Surface", alphaFadeable ? 1f : 0f);
                if (p.HasProperty("_ZWrite")) p.SetFloat("_ZWrite", alphaFadeable ? 0f : 1f);
                if (p.HasProperty("_Cull")) p.SetFloat("_Cull", 2f);
                if (p.HasProperty("_BaseColor")) p.SetColor("_BaseColor", Color.white);
                if (!alphaFadeable)
                {
                    p.DisableKeyword("_SURFACE_TYPE_TRANSPARENT");
                    p.renderQueue = (int)RenderQueue.Geometry;
                }
                return p;
            }
            return CreateToonSolidMat(
                matName, fallbackCol, fallbackCol * 0.55f, ColTieDyeCream, Color.black,
                0f, 0.35f, 0.42f, 0.44f, 0.0009f, fallbackCol * 0.28f);
        }

        public static Material CreateChalkTieDyeMat(string matName, Color chalkCore, Color edgeCol, float strength = 1.66f, float alpha = 0.96f)
        {
            EnsureLoaded();
            var m = new Material(_shChalkStroke ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_ChalkColor")) m.SetColor("_ChalkColor", chalkCore);
            if (m.HasProperty("_RiftColor"))  m.SetColor("_RiftColor", edgeCol);
            if (m.HasProperty("_Strength"))   m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))      m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_GritScale"))  m.SetFloat("_GritScale", 78f);
            if (m.HasProperty("_DustScale"))  m.SetFloat("_DustScale", 22f);
            if (m.HasProperty("_BaseColor"))  m.SetColor("_BaseColor", new Color(chalkCore.r, chalkCore.g, chalkCore.b, alpha));
            return m;
        }

        public static Material CreateTieDyeSwirlMistMat(string matName, Color innerCol, Color outerCol, float strength = 1.62f, float alpha = 0.84f, float driftSpeed = 1.45f)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 3f); // Silky tapered tie-dye / dizzy swirl ribbon
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", innerCol);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", outerCol);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 4.4f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", driftSpeed);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(innerCol.r, innerCol.g, innerCol.b, alpha));
            return m;
        }

        /// <summary>
        /// True 4-hue vertex-colored translucent tie-dye ribbon & pinwheel bloom material via NardaCelVFXURP Mode 0
        /// (reads ALL 4 baked Blender turquoise/lavender/magenta/marigold Col hues + 5-vert feathered alpha!).
        /// </summary>
        public static Material CreateTieDyeRibbonCoreMat(string matName, float strength = 1.44f, float alpha = 0.92f)
        {
            EnsureLoaded();
            if (_shCelVfx != null)
            {
                var m = new Material(_shCelVfx) { name = matName };
                m.SetFloat("_ShaderMode", 0f);
                m.SetColor("_Color",    new Color(1.00f, 1.00f, 1.02f, 1f));
                m.SetColor("_MidColor", new Color(1.08f, 1.06f, 1.12f, 1f));
                m.SetColor("_RimColor", new Color(1.24f, 1.18f, 1.32f, 1f));
                m.SetFloat("_Intensity",    strength);
                m.SetFloat("_MidIntensity", strength * 1.14f);
                m.SetFloat("_RimIntensity", strength * 1.38f);
                m.SetFloat("_MidPos", 0.48f);
                m.SetFloat("_FresnelPower", 1.15f);
                m.SetFloat("_Alpha", alpha);
                m.SetFloat("_Cull", 0f);   // double-sided silky tie-dye cloth ribbon
                m.SetFloat("_ZWrite", 0f);
                m.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
                m.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
                m.renderQueue = (int)RenderQueue.Transparent + 58;
                return m;
            }
            return CreateTieDyeSwirlMistMat(matName, ColTieDyeTurq, ColTieDyeMag, strength, alpha, 1.65f);
        }

        /// <summary>
        /// Crisp 3-beat AAA VFX timing curve helper (Anticipation/Impact Overshoot -> Lush Peak -> Silky Dissolve)
        /// preserving 100% of Tere's vibrant lush richness while adding unmistakable snappy punch!
        /// </summary>
        internal static float EvalThreeBeatEnvelope(
            float elapsed, float duration, float beat1In, float beat3Out,
            out float popOvershoot, out float impactFlash01)
        {
            float inT = Mathf.Clamp01(elapsed / Mathf.Max(0.04f, beat1In));
            // Beat 1: snappy EaseOutBack spring overshoot (0 -> 1.07 -> 1.00)
            const float backS = 1.45f;
            float inv = inT - 1f;
            popOvershoot = 1f + inv * inv * ((backS + 1f) * inv + backS);
            float popIn = 1f - Mathf.Pow(1f - inT, 3f);

            // Crisp impact emission surge peaking early in Beat 1 and settling cleanly into lush Beat 2!
            impactFlash01 = Mathf.Sin(Mathf.Clamp01(elapsed / Mathf.Max(0.05f, beat1In * 1.15f)) * Mathf.PI)
                          * Mathf.Exp(-elapsed * 5.2f);

            // Beat 3: smooth cubic Hermite dissolve over final `beat3Out` seconds
            float remaining = Mathf.Max(0f, duration - elapsed);
            float outT = Mathf.Clamp01(remaining / Mathf.Max(0.06f, beat3Out));
            float smoothOut = outT * outT * (3f - 2f * outT);

            return popIn * smoothOut;
        }

        public static Material CreateSleepCloudMistMat(string matName, float strength = 1.24f, float alpha = 0.88f, float pulseAmp = 0.005f)
        {
            EnsureLoaded();
            if (_shFluffyCloud != null)
            {
                var m = new Material(_shFluffyCloud) { name = matName };
                m.SetColor("_LeftMintColor",   ColSleepBot);
                m.SetColor("_MidSeafoamColor", ColSleepMid);
                m.SetColor("_CrownCreamColor", ColSleepTop);
                m.SetColor("_RightGoldColor",  new Color(0.86f, 0.82f, 1.00f, 1f));
                m.SetColor("_ShadowTint",      new Color(0.38f, 0.44f, 0.82f, 1f));
                m.SetFloat("_Strength",        strength);
                m.SetFloat("_Alpha",           alpha);
                m.SetFloat("_FeatherPow",      1.28f);
                m.SetFloat("_ScrollSpeed",     0.48f);
                m.SetFloat("_PulseAmp",        pulseAmp);
                m.SetFloat("_GradBias",        0.04f);
                m.SetFloat("_IsWindow",        0f);
                return m;
            }
            var fb = new Material(_shMistAura ?? _shParticlesUnlit ?? _shUnlitFallback) { name = matName };
            if (fb.HasProperty("_VfxMode"))    fb.SetFloat("_VfxMode", 4f);
            if (fb.HasProperty("_ColorA"))     fb.SetColor("_ColorA", ColSleepBot);
            if (fb.HasProperty("_ColorB"))     fb.SetColor("_ColorB", ColSleepTop);
            if (fb.HasProperty("_Strength"))   fb.SetFloat("_Strength", strength);
            if (fb.HasProperty("_Alpha"))      fb.SetFloat("_Alpha", alpha);
            if (fb.HasProperty("_NoiseScale")) fb.SetFloat("_NoiseScale", 4.2f);
            if (fb.HasProperty("_DriftSpeed")) fb.SetFloat("_DriftSpeed", 0.55f);
            if (fb.HasProperty("_BaseColor"))  fb.SetColor("_BaseColor", new Color(ColSleepTop.r, ColSleepTop.g, ColSleepTop.b, alpha));
            return fb;
        }

        public static Material CreateSleepZzzChalkMat(string matName, bool alphaFadeable = true)
        {
            EnsureLoaded();
            // Luminous pastel lavender-white core with bold twilight-periwinkle Fresnel rim so Z z z pops on sunlit BRANCH!
            return CreateVertexColorPropMat(
                matName,
                fallbackCol: ColZzzCore,
                coreTint: ColZzzCore,
                midTint:  new Color(0.88f, 0.90f, 1.00f, 1f),
                rimTint:  ColZzzRim,
                coreInt: 1.52f, midInt: 1.64f, rimInt: 1.44f,
                alphaFadeable: alphaFadeable);
        }

        public static Material CreateDizzyBeadGoldMat(string matName, bool alphaFadeable = true)
        {
            EnsureLoaded();
            return CreateVertexColorPropMat(
                matName,
                fallbackCol: ColDizzyGold,
                coreTint: new Color(1.04f, 0.98f, 0.90f, 1f),
                midTint:  new Color(1.18f, 1.12f, 0.98f, 1f),
                rimTint:  new Color(1.42f, 1.32f, 1.08f, 1f),
                coreInt: 1.36f, midInt: 1.54f, rimInt: 1.88f,
                alphaFadeable: alphaFadeable);
        }

        public static Material CreatePreviewWashMat(string matName, Color innerCol, Color outerCol, float strength = 1.24f, float alpha = 0.26f)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 1f); // Seamless filled radial ground wash (ZERO center hole!)
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", innerCol);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", outerCol);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 3.8f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", 0.65f);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(innerCol.r, innerCol.g, innerCol.b, alpha));
            return m;
        }

        public static Material CreateTerePreviewLineMat()
        {
            EnsureLoaded();
            var m = new Material(_shSpritesDefault ?? _shUnlitFallback) { name = "MAT_Tere_PreviewLine" };
            if (m.HasProperty("_Color")) m.SetColor("_Color", Color.white);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", Color.white);
            return m;
        }

        // =====================================================================
        // HERO PROPS: KWAK KNOT ORB, GOMA BAND, TRUMPO, TRUMPO TANSAN
        // =====================================================================

        /// <summary>
        /// Spawns Tere's hand-tied tie-dye cloth knot bundle (SM_Prop_KwakKnotOrb, ~0.140m dia) with
        /// TieDyeCloth + GomaBandAccent submeshes bound accurately.
        /// </summary>
        public static GameObject SpawnKwakKnotOrb(Transform parent, float scale = 1.0f)
        {
            EnsureLoaded();
            GameObject go;
            if (_prefabKwakKnotOrb != null)
            {
                go = InstantiateWrapped("PROP_Tere_KwakKnotOrb", _prefabKwakKnotOrb, parent);
                ApplyNamedSubmeshMaterials(go, new[]
                {
                    ("TieDyeCloth",    _matTieDyeCloth),
                    ("GomaBandAccent", _matGomaBandAccent),
                }, castShadows: true);
            }
            else
            {
                go = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                UnityEngine.Object.Destroy(go.GetComponent<Collider>());
                go.name = "PROP_Tere_KwakKnotOrb_Fallback";
                go.transform.SetParent(parent, false);
                go.transform.localScale = Vector3.one * 0.14f;
                go.GetComponent<Renderer>().sharedMaterial = _matTieDyeCloth;
            }
            go.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);
            return go;
        }

        /// <summary>
        /// Spawns Tere's stretched Filipino goma rubber band (SM_Prop_GomaBand, 0.140m stretched along local Z
        /// in Unity so LookRotation aligns the band cleanly along finger-gun aim & flight velocity!).
        /// </summary>
        public static GameObject SpawnGomaBand(Transform parent, float scale = 1.0f)
        {
            EnsureLoaded();
            GameObject go;
            if (_prefabGomaBand != null)
            {
                go = InstantiateWrapped("PROP_Tere_GomaBand", _prefabGomaBand, parent);
                ApplyNamedSubmeshMaterials(go, new[]
                {
                    ("GomaBandMain", _matGomaBandMain),
                }, castShadows: true);
            }
            else
            {
                go = GameObject.CreatePrimitive(PrimitiveType.Cube);
                UnityEngine.Object.Destroy(go.GetComponent<Collider>());
                go.name = "PROP_Tere_GomaBand_Fallback";
                go.transform.SetParent(parent, false);
                go.transform.localScale = new Vector3(0.042f, 0.012f, 0.140f);
                go.GetComponent<Renderer>().sharedMaterial = _matGomaBandMain;
            }
            go.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);
            return go;
        }

        /// <summary>
        /// Spawns Tere's traditional lathe-turned Filipino hardwood Trumpo (SM_Prop_Trumpo), grounded dead-true
        /// on its forged steel nail tip at y = 0 and upright along Unity +Y so Rotate(Vector3.up) spins matining!
        /// </summary>
        public static GameObject SpawnTrumpo(Transform parent, float scale = 1.0f)
        {
            EnsureLoaded();
            GameObject go;
            if (_prefabTrumpo != null)
            {
                go = InstantiateWrapped("PROP_Tere_Trumpo", _prefabTrumpo, parent);
                ApplyNamedSubmeshMaterials(go, new[]
                {
                    ("TrumpoWood",      _matTrumpoWood),
                    ("TrumpoSteelNail", _matTrumpoSteelNail),
                    ("TrumpoCord",      _matTrumpoCord),
                }, castShadows: true);
            }
            else
            {
                go = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                UnityEngine.Object.Destroy(go.GetComponent<Collider>());
                go.name = "PROP_Tere_Trumpo_Fallback";
                go.transform.SetParent(parent, false);
                go.transform.localPosition = new Vector3(0f, 0.078f, 0f);
                go.transform.localScale = new Vector3(0.11f, 0.078f, 0.11f);
                go.GetComponent<Renderer>().sharedMaterial = _matTrumpoWood;
            }
            go.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);
            return go;
        }

        /// <summary>
        /// Spawns Tere's flattened sari-sari soda bottle cap & abaca finger-whip loop (SM_Prop_TrumpoTansan).
        /// </summary>
        public static GameObject SpawnTrumpoTansan(Transform parent, float scale = 1.0f)
        {
            EnsureLoaded();
            GameObject go;
            if (_prefabTrumpoTansan != null)
            {
                go = InstantiateWrapped("PROP_Tere_TrumpoTansan", _prefabTrumpoTansan, parent);
                ApplyNamedSubmeshMaterials(go, new[]
                {
                    ("TansanSteel", _matTansanSteel),
                    ("TrumpoCord",  _matTrumpoCord),
                }, castShadows: true);
            }
            else
            {
                go = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                UnityEngine.Object.Destroy(go.GetComponent<Collider>());
                go.name = "PROP_Tere_TrumpoTansan_Fallback";
                go.transform.SetParent(parent, false);
                go.transform.localScale = new Vector3(0.048f, 0.009f, 0.048f);
                go.GetComponent<Renderer>().sharedMaterial = _matTansanSteel;
            }
            go.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);
            return go;
        }

        // =====================================================================
        // LIVE SKILL VFX & STATUS RUNNERS (KWAK TETHER, SLEEP ZZZ, TRUMPO DAZE!)
        // =====================================================================

        /// <summary>
        /// Skill 1 Dr. Kwak-Kwak Tether Zone: spawns scaled SM_FX_Tere_KwakTetherZone (radius / 2.0f -> 4.0m!),
        /// bobbing center SM_Prop_KwakKnotOrb (~1.5x), captures active BlendTargetBots inside radius calling
        /// TriggerKwakTether(pos, radius, remaining), AND renders dynamic live woven tie-dye tether cords!
        /// </summary>
        public static TereKwakTetherZoneRunner SpawnKwakTetherZone(Vector3 pos, float radius = 4.0f, float duration = 2.0f)
        {
            EnsureLoaded();
            float r = Mathf.Max(0.8f, radius);
            float dur = Mathf.Max(0.35f, duration);

            var root = new GameObject("FX_Tere_KwakTetherZone_Live");
            root.transform.position = pos + Vector3.up * 0.015f;
            root.transform.rotation = Quaternion.identity;

            var matChalk   = CreateChalkTieDyeMat("MAT_FX_Tere_KwakChalk_Live", ColChalkTeal, ColChalkViolet, strength: 1.78f, alpha: 0.96f);
            var matMist    = CreateTieDyeSwirlMistMat("MAT_FX_Tere_KwakSwirlMist_Live", ColMistTurq, ColMistLav, strength: 1.70f, alpha: 0.84f, driftSpeed: 1.60f);
            var matRibbon  = CreateTieDyeRibbonCoreMat("MAT_FX_Tere_KwakRibbonCore_Live", strength: 1.48f, alpha: 0.92f);
            var matCord    = CreateTerePreviewLineMat();

            GameObject zoneMeshGo = null;
            if (_prefabKwakTetherZone != null)
            {
                zoneMeshGo = InstantiateWrapped("SM_FX_Tere_KwakTetherZone_Mesh", _prefabKwakTetherZone, root.transform);
                ApplyNamedSubmeshMaterials(zoneMeshGo, new[]
                {
                    ("ChalkTieDyeRing",  matChalk),
                    ("TieDyeSwirlMist",  matMist),
                    ("TieDyeRibbonCore", matRibbon),
                }, castShadows: false);
            }

            // Center bobbing woven tie-dye knot anchor orb (~1.5x scale) with live elastic squeeze/untwist pulse!
            var orbGo = SpawnKwakKnotOrb(root.transform, scale: 1.50f);
            orbGo.name = "PROP_Tere_KwakZoneCenterOrb";
            orbGo.transform.localPosition = new Vector3(0f, 0.30f, 0f);
            var orbPulse = orbGo.AddComponent<TereKwakOrbPulseAnim>();
            orbPulse.Configure(TereKwakOrbPulseAnim.AnimMode.ZoneAnchor, baseScale: 1.52f);

            var lGo = new GameObject("LGT_Tere_KwakZone");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.65f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColTieDyeTurq;
            lgt.range = r * 1.48f;
            lgt.intensity = 3.6f;

            var runner = root.AddComponent<TereKwakTetherZoneRunner>();
            runner.Init(
                pos, r, dur,
                zoneMeshGo != null ? zoneMeshGo.transform : null,
                orbGo.transform,
                orbPulse,
                matChalk, matMist, matRibbon, matCord, lgt);
            return runner;
        }

        /// <summary>
        /// Skill 2 Goma Pitikan Sleep Halo: attaches floating camera-facing SM_FX_Tere_SleepZzzHalo above
        /// the sleeping bot's head (y ~ 1.38m); disappears instantly if the bot wakes early on damage!
        /// </summary>
        public static TereSleepHaloHandle ApplySleepZzzHalo(BlendTargetBot bot, float duration = 2.0f)
        {
            if (bot == null || !bot.IsAlive) return null;
            EnsureLoaded();
            var handle = bot.GetComponent<TereSleepHaloHandle>();
            if (handle != null)
            {
                handle.Refresh(duration);
                return handle;
            }
            handle = bot.gameObject.AddComponent<TereSleepHaloHandle>();
            handle.Initialize(bot, duration, _prefabSleepZzzHalo);
            return handle;
        }

        public static void ClearSleepZzzHalo(BlendTargetBot bot)
        {
            if (bot == null) return;
            var handle = bot.GetComponent<TereSleepHaloHandle>();
            if (handle != null) UnityEngine.Object.Destroy(handle);
        }

        internal static void ApplySleepHaloSubmeshMaterials(GameObject haloGo, Material matCloud, Material matZzz, Material matStar)
        {
            ApplyNamedSubmeshMaterials(haloGo, new[]
            {
                ("SleepCloudMist", matCloud),
                ("SleepZzzChalk",  matZzz),
                ("DizzyBeadGold",  matStar),
            }, castShadows: false);
        }

        /// <summary>
        /// Skill 3 Trumpo Dizzy Head Spiral: attaches orbiting SM_FX_Tere_DizzyHeadSpiral smoothly above
        /// the dizzied bot's head (y ~ 1.32m)!
        /// </summary>
        public static TereDizzyHaloHandle ApplyDizzyHeadSpiral(BlendTargetBot bot, float duration = 2.0f)
        {
            if (bot == null || !bot.IsAlive) return null;
            EnsureLoaded();
            var handle = bot.GetComponent<TereDizzyHaloHandle>();
            if (handle != null)
            {
                handle.Refresh(duration);
                return handle;
            }
            handle = bot.gameObject.AddComponent<TereDizzyHaloHandle>();
            handle.Initialize(bot, duration, _prefabDizzyHeadSpiral);
            return handle;
        }

        public static void ClearDizzyHeadSpiral(BlendTargetBot bot)
        {
            if (bot == null) return;
            var handle = bot.GetComponent<TereDizzyHaloHandle>();
            if (handle != null) UnityEngine.Object.Destroy(handle);
        }

        internal static void ApplyDizzyHaloSubmeshMaterials(GameObject haloGo, Material matChalk, Material matBead)
        {
            ApplyNamedSubmeshMaterials(haloGo, new[]
            {
                ("ChalkTieDyeRing", matChalk),
                ("DizzyBeadGold",   matBead),
            }, castShadows: false);
        }

        /// <summary>
        /// Skill 3 Trumpo Spinning Field: spawns upright SM_Prop_Trumpo (~1.65x scale) spinning furiously
        /// matining (1600 deg/s around Vector3.up, with playful kangkarot wobble in final 0.6s!) + scaled
        /// SM_FX_Tere_TrumpoDizzyVortex (radius / 2.0f -> 5.0m!), pulsing 2.0s dizzy every 0.35s!
        /// </summary>
        public static TereTrumpoFieldRunner SpawnTrumpoSpinningField(Vector3 pos, float radius = 5.0f, float spinDuration = 3.5f)
        {
            EnsureLoaded();
            float r = Mathf.Max(1.0f, radius);
            float dur = Mathf.Max(0.6f, spinDuration);

            var root = new GameObject("FX_Tere_TrumpoSpinningField_Live");
            root.transform.position = pos;
            root.transform.rotation = Quaternion.identity;

            // Upright lathe-turned Trumpo pivot (grounded cleanly on forged steel nail tip at y = 0!)
            var topPivot = new GameObject("TrumpoSpinPivot");
            topPivot.transform.SetParent(root.transform, false);
            topPivot.transform.localPosition = Vector3.zero;
            var trumpoGo = SpawnTrumpo(topPivot.transform, scale: 1.65f);

            var matChalk = CreateChalkTieDyeMat("MAT_FX_Tere_VortexChalk_Live", ColChalkTeal, ColChalkViolet, strength: 1.76f, alpha: 0.95f);
            var matMist  = CreateTieDyeSwirlMistMat("MAT_FX_Tere_VortexSpiral_Live", ColMistTurq, ColTieDyeMag, strength: 1.78f, alpha: 0.88f, driftSpeed: 2.50f);
            var matCloud = CreateSleepCloudMistMat("MAT_FX_Tere_VortexCloud_Live", strength: 1.22f, alpha: 0.82f, pulseAmp: 0.008f);
            var matBead  = CreateDizzyBeadGoldMat("MAT_FX_Tere_VortexStars_Live", alphaFadeable: true);

            GameObject vortexGo = null;
            if (_prefabTrumpoDizzyVortex != null)
            {
                vortexGo = InstantiateWrapped("SM_FX_Tere_TrumpoDizzyVortex_Mesh", _prefabTrumpoDizzyVortex, root.transform);
                vortexGo.transform.localPosition = new Vector3(0f, 0.015f, 0f);
                ApplyNamedSubmeshMaterials(vortexGo, new[]
                {
                    ("ChalkTieDyeRing", matChalk),
                    ("DizzyMistSpiral", matMist),
                    ("SleepCloudMist",  matCloud),
                    ("DizzyBeadGold",   matBead),
                }, castShadows: false);
            }

            var lGo = new GameObject("LGT_Tere_TrumpoVortex");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.72f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColTieDyeLav;
            lgt.range = r * 1.38f;
            lgt.intensity = 3.8f;

            // Subtle spatial spinning-top *matining* hum loop!
            var humAudio = root.AddComponent<AudioSource>();
            humAudio.clip = TereAudioSynth.GetTrumpoMatiningLoopClip();
            humAudio.loop = true;
            humAudio.spatialBlend = 0.75f;
            humAudio.minDistance = 2.0f;
            humAudio.maxDistance = 18.0f;
            humAudio.volume = 0.54f;
            humAudio.playOnAwake = false;
            humAudio.Play();

            // Authentic Filipino Trumpo live physics: catch-settle (0-0.22s) -> 1750 deg/s matining + rim-shine ->
            // widening 0->24 deg gyroscopic kangkarot precession cone @ 3.4 Hz over final 1.2s!
            var liveTrumpoAnim = topPivot.AddComponent<TereTrumpoLiveAnim>();
            liveTrumpoAnim.Initialize(topPivot.transform, trumpoGo.transform, dur, humAudio, propScale: 1.65f);

            var runner = root.AddComponent<TereTrumpoFieldRunner>();
            runner.Init(
                pos, r, dur,
                liveTrumpoAnim,
                vortexGo != null ? vortexGo.transform : null,
                new[] { matChalk, matMist, matCloud, matBead },
                matMist,
                lgt);
            return runner;
        }

        /// <summary>
        /// Compact dreamy pastel impact burst for Skill 2 Goma Pitikan hits (sleep hit or wall snap!).
        /// </summary>
        public static GameObject SpawnGomaImpactPop(Vector3 worldPos, bool isSleepHit)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Tere_GomaImpactPop_Live");
            root.transform.position = worldPos;
            root.transform.rotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);

            var matChalk = CreateChalkTieDyeMat(
                "MAT_FX_Tere_GomaPopChalk_Live",
                isSleepHit ? ColSleepTop : ColGomaCoral,
                isSleepHit ? ColChalkViolet : ColTieDyeTurq,
                strength: 1.90f, alpha: 0.94f);
            var matBead = CreateDizzyBeadGoldMat("MAT_FX_Tere_GomaPopBead_Live", alphaFadeable: true);

            GameObject popMesh = null;
            if (_prefabDizzyHeadSpiral != null)
            {
                popMesh = InstantiateWrapped("SM_FX_Tere_GomaPop_Mesh", _prefabDizzyHeadSpiral, root.transform);
                ApplyNamedSubmeshMaterials(popMesh, new[]
                {
                    ("ChalkTieDyeRing", matChalk),
                    ("DizzyBeadGold",   matBead),
                }, castShadows: false);
            }

            var lGo = new GameObject("LGT_Tere_GomaPop");
            lGo.transform.SetParent(root.transform, false);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = isSleepHit ? ColSleepMid : ColGomaCoral;
            lgt.range = isSleepHit ? 4.4f : 2.6f;
            lgt.intensity = isSleepHit ? 4.2f : 2.4f;

            var runner = root.AddComponent<TereGomaPopRunner>();
            runner.Init(
                popMesh != null ? popMesh.transform : null,
                new[] { matChalk, matBead },
                lgt,
                targetScale: isSleepHit ? 1.48f : 0.78f,
                duration: isSleepHit ? 0.52f : 0.34f);
            return root;
        }

        /// <summary>
        /// Grounded tie-dye teal/lavender chalk preview ring (SM_FX_Tere_GroundPreviewRing, native 2.0m radius)
        /// scaled cleanly to `radius` (e.g., 4.0m for Dr. Kwak-Kwak, 5.0m for Trumpo Daze, 0.55m for Goma reticle)!
        /// </summary>
        public static GameObject SpawnGroundPreviewRing(Transform parent, float radius)
        {
            EnsureLoaded();
            float r = Mathf.Max(0.25f, radius);
            var ring = InstantiateWrapped("FX_Tere_GroundPreviewRing", _prefabGroundPreviewRing, parent);
            float xzScale = r / NATIVE_PREVIEW_RADIUS;
            ring.transform.localScale = new Vector3(xzScale, 1.0f, xzScale);

            var matChalk = CreateChalkTieDyeMat("MAT_FX_Tere_PreviewChalk", ColChalkTeal, ColChalkViolet, strength: 1.64f, alpha: 0.95f);
            var matWash  = CreatePreviewWashMat("MAT_FX_Tere_PreviewWash", ColMistTurq, ColMistLav, strength: 1.24f, alpha: 0.25f);

            ApplyNamedSubmeshMaterials(ring, new[]
            {
                ("ChalkTieDyeRing", matChalk),
                ("PreviewWash",     matWash),
            }, castShadows: false);

            var handle = ring.AddComponent<TerePreviewRingHandle>();
            handle.Init(matChalk, matWash);
            return ring;
        }

        /// <summary>
        /// Clean Unity 6.6 active BlendTargetBot lookup (ZERO deprecated FindObjectsSortMode warnings!).
        /// </summary>
        internal static void CollectActiveBots(List<BlendTargetBot> buffer)
        {
            buffer.Clear();
            if (BlendTargetBot.AllActive.Count > 0)
            {
                for (int i = 0; i < BlendTargetBot.AllActive.Count; i++)
                {
                    var b = BlendTargetBot.AllActive[i];
                    if (b != null) buffer.Add(b);
                }
                return;
            }
            var found = UnityEngine.Object.FindObjectsByType<BlendTargetBot>(FindObjectsInactive.Exclude, FindObjectsSortMode.None);
            for (int i = 0; i < found.Length; i++)
                if (found[i] != null) buffer.Add(found[i]);
        }
    }

    // =========================================================================
    // LIVING FILIPINO HERO PROP ANIMATIONS (TRUMPO, GOMA ELASTIC, KWAK ORB!)
    // =========================================================================

    /// <summary>
    /// Authentic Filipino Trumpo live physics component!
    /// Drives 3 culturally faithful motion phases directly on SM_Prop_Trumpo:
    ///   1. Landing Catch-Settle (0.00..0.22s): steel pako nail bites Manila concrete from 16 deg whip-entry lean,
    ///      self-righting gyroscopically upright with an underdamped landing settle + subtle impact squish rebound!
    ///   2. Rock-Steady Humming *Matining* (0.22s .. duration-1.20s): dead-true 0 deg upright spin @ 1750 deg/s
    ///      around local Vector3.up + subtle sunlit rim-shine sparkle glint orbiting the painted shoulder stripes!
    ///   3. Widening Gyroscopic *Kangkarot* Precession Cone (final 1.20s): lean widens smoothly 0 -> 24 deg
    ///      orbiting at 3.4 Hz as spin decays 1750 -> 380 deg/s and nail tip skitters in a widening ground spiral!
    /// </summary>
    public class TereTrumpoLiveAnim : MonoBehaviour
    {
        public const float CATCH_SETTLE_SEC    = 0.22f;
        public const float KANGKAROT_TAIL_SEC  = 1.20f;
        public const float MATINING_SPIN_DEG_S = 1750f;
        public const float KANGKAROT_END_DEG_S = 380f;
        public const float KANGKAROT_MAX_TILT  = 24.0f;
        public const float KANGKAROT_PREC_HZ   = 3.4f;

        private Transform _topPivotTr;
        private Transform _trumpoSpinTr;
        private AudioSource _humAudio;
        private float _spinDuration = 3.5f;
        private float _propScale = 1.65f;
        private float _elapsed;
        private float _precAngleDeg;
        private float _entryYawDeg;

        // Subtle sunlit rim-shine sparkle glint orbiting the Trumpo shoulder during *matining*!
        private Transform _shineRingTr;
        private LineRenderer _shineRingLr;
        private Material _shineMat;
        private Gradient _shineGrad;
        private GradientColorKey[] _shineColorKeys;
        private GradientAlphaKey[] _shineAlphaKeys;

        public float Kangkarot01 { get; private set; }
        public float CurrentSpinNorm { get; private set; } = 1.0f;

        public void Initialize(Transform topPivotTr, Transform trumpoSpinTr, float spinDuration, AudioSource humAudio, float propScale = 1.65f)
        {
            _topPivotTr   = topPivotTr;
            _trumpoSpinTr = trumpoSpinTr;
            _spinDuration = Mathf.Max(0.8f, spinDuration);
            _humAudio     = humAudio;
            _propScale    = Mathf.Max(0.4f, propScale);
            _elapsed      = 0f;
            _precAngleDeg = UnityEngine.Random.Range(0f, 360f);
            _entryYawDeg  = UnityEngine.Random.Range(0f, 360f);
            Kangkarot01   = 0f;
            CurrentSpinNorm = 1f;

            BuildMatiningRimShine();
        }

        private void BuildMatiningRimShine()
        {
            if (_topPivotTr == null) return;
            var go = new GameObject("FX_Tere_TrumpoMatiningRimShine");
            go.transform.SetParent(_topPivotTr, false);
            // Positioned right at the widest painted teal-gold lathe shoulder (0.1155m * propScale)!
            go.transform.localPosition = new Vector3(0f, 0.1155f * _propScale, 0f);
            _shineRingTr = go.transform;

            _shineMat = TereVFXFactory.CreateTerePreviewLineMat();
            _shineRingLr = go.AddComponent<LineRenderer>();
            _shineRingLr.sharedMaterial = _shineMat;
            _shineRingLr.useWorldSpace = false;
            _shineRingLr.loop = false;
            _shineRingLr.startWidth = 0.014f * _propScale;
            _shineRingLr.endWidth   = 0.004f * _propScale;
            _shineRingLr.numCornerVertices = 3;
            _shineRingLr.numCapVertices = 2;
            _shineRingLr.shadowCastingMode = ShadowCastingMode.Off;
            _shineRingLr.receiveShadows = false;

            // Sleek luminous 140-deg specular sunlit glint arc kissing the Trumpo's spinning shoulder!
            const int arcPts = 14;
            _shineRingLr.positionCount = arcPts;
            float ringR = 0.062f * _propScale;
            for (int i = 0; i < arcPts; i++)
            {
                float u = i / (float)(arcPts - 1);
                float a = Mathf.Lerp(-0.38f * Mathf.PI, 0.38f * Mathf.PI, u);
                _shineRingLr.SetPosition(i, new Vector3(Mathf.Cos(a) * ringR, 0.003f * Mathf.Sin(u * Mathf.PI), Mathf.Sin(a) * ringR));
            }

            // Pre-allocate gradient & keys once -> ZERO per-frame GC allocations!
            _shineGrad = new Gradient();
            _shineColorKeys = new[]
            {
                new GradientColorKey(TereVFXFactory.ColTieDyeTurq, 0.00f),
                new GradientColorKey(Color.white,                  0.48f),
                new GradientColorKey(TereVFXFactory.ColWoodGold,   1.00f),
            };
            _shineAlphaKeys = new[]
            {
                new GradientAlphaKey(0.00f, 0.00f),
                new GradientAlphaKey(0.75f, 0.48f),
                new GradientAlphaKey(0.00f, 1.00f),
            };
            ApplyShineAlpha(0.75f);
        }

        private void ApplyShineAlpha(float alpha)
        {
            if (_shineRingLr == null || _shineGrad == null) return;
            float a = Mathf.Clamp01(alpha);
            _shineAlphaKeys[1].alpha = 0.92f * a;
            _shineGrad.SetKeys(_shineColorKeys, _shineAlphaKeys);
            _shineRingLr.colorGradient = _shineGrad;
        }

        public void TickLive(float dt, float elapsed, float remaining, float envAlpha)
        {
            _elapsed = elapsed;

            // Phase 3 (*kangkarot*): final 1.20s widening gyroscopic precession cone (0 -> 24 deg @ 3.4 Hz)!
            float tailDur = Mathf.Min(KANGKAROT_TAIL_SEC, _spinDuration * 0.55f);
            float w01 = Mathf.Clamp01((tailDur - remaining) / Mathf.Max(0.25f, tailDur));
            float wEase = w01 * w01;
            Kangkarot01 = w01;

            // Phase 1 (landing catch-settle 0..0.22s): spin ramps crisp 1420 -> 1750 deg/s as string unspools!
            float catchT = Mathf.Clamp01(_elapsed / CATCH_SETTLE_SEC);
            float spinRateDeg = _elapsed < CATCH_SETTLE_SEC
                ? Mathf.Lerp(1420f, MATINING_SPIN_DEG_S, 1f - Mathf.Pow(1f - catchT, 2f))
                : Mathf.Lerp(MATINING_SPIN_DEG_S, KANGKAROT_END_DEG_S, wEase);
            CurrentSpinNorm = Mathf.InverseLerp(KANGKAROT_END_DEG_S, MATINING_SPIN_DEG_S, spinRateDeg);

            if (_trumpoSpinTr != null)
                _trumpoSpinTr.Rotate(0f, spinRateDeg * dt, 0f, Space.Self);

            if (_topPivotTr != null)
            {
                float fadeOut = Mathf.Clamp01(remaining / 0.34f);
                float fadeSmooth = fadeOut * fadeOut * (3f - 2f * fadeOut);
                float baseTopSc = Mathf.Lerp(0.32f, 1.0f, fadeSmooth);

                if (_elapsed < CATCH_SETTLE_SEC)
                {
                    // BEAT 1 — Landing Catch-Settle (0..0.22s): whip touchdown 16 deg lean -> gyroscopic upright snap!
                    float damp = Mathf.Exp(-catchT * 5.2f);
                    float settleTilt = 16.0f * damp * Mathf.Cos(catchT * Mathf.PI * 2.1f);
                    float squish = -0.10f * Mathf.Sin(catchT * Mathf.PI * 1.5f) * damp;
                    float sxz = baseTopSc * (1f - squish * 0.55f);
                    float sy  = baseTopSc * (1f + squish);
                    _topPivotTr.localPosition = new Vector3(0f, Mathf.Max(0f, 0.018f * Mathf.Sin(catchT * Mathf.PI) * damp), 0f);
                    _topPivotTr.localRotation = Quaternion.AngleAxis(_entryYawDeg, Vector3.up) * Quaternion.AngleAxis(settleTilt, Vector3.right);
                    _topPivotTr.localScale    = new Vector3(sxz, sy, sxz);
                }
                else if (w01 <= 0.001f)
                {
                    // BEAT 2 — Rock-Steady Humming *Matining* (0 deg tilt, blazing 1750 deg/s serene balance!)
                    _topPivotTr.localPosition = Vector3.zero;
                    _topPivotTr.localRotation = Quaternion.identity;
                    _topPivotTr.localScale    = Vector3.one * baseTopSc;
                }
                else
                {
                    // BEAT 3 — Widening Gyroscopic *Kangkarot* Precession Cone (0 -> 24 deg @ 3.4 Hz)!
                    _precAngleDeg += (360f * KANGKAROT_PREC_HZ) * dt;
                    float tiltDeg  = Mathf.Lerp(0f, KANGKAROT_MAX_TILT, wEase);
                    float skitterR = 0.088f * wEase;
                    float precRad  = _precAngleDeg * Mathf.Deg2Rad;
                    _topPivotTr.localPosition = new Vector3(Mathf.Cos(precRad) * skitterR, 0f, Mathf.Sin(precRad) * skitterR);
                    // True gyroscopic cone rotation: precess lean axis around world Y without twisting spin!
                    _topPivotTr.localRotation = Quaternion.AngleAxis(_precAngleDeg, Vector3.up) * Quaternion.AngleAxis(tiltDeg, Vector3.right);
                    _topPivotTr.localScale    = Vector3.one * baseTopSc;
                }
            }

            // Subtle rim-shine sparkle glint peaks during serene *matining* and fades out during *kangkarot*!
            if (_shineRingTr != null && _shineRingLr != null)
            {
                float matiningPresence = Mathf.SmoothStep(0.08f, 0.24f, _elapsed) * (1f - Mathf.Clamp01(w01 * 1.45f));
                float shimmer = 0.68f + 0.32f * Mathf.Sin(_elapsed * 24f);
                _shineRingTr.Rotate(0f, 920f * dt, 0f, Space.Self);
                _shineRingTr.localScale = Vector3.one * (0.98f + 0.05f * Mathf.Sin(_elapsed * 18f));
                ApplyShineAlpha(matiningPresence * shimmer * envAlpha * 0.85f);
            }

            // Spatial *matining* wood-hum pitch & playful *kangkarot* rattle modulation!
            if (_humAudio != null)
            {
                float rattleMod = 1f - 0.24f * wEase * (0.5f + 0.5f * Mathf.Sin(_elapsed * 2f * Mathf.PI * KANGKAROT_PREC_HZ * 2f));
                _humAudio.pitch  = Mathf.Lerp(1.08f, 0.68f, wEase);
                _humAudio.volume = 0.54f * envAlpha * rattleMod;
            }
        }

        private void OnDestroy()
        {
            if (_shineMat != null) Destroy(_shineMat);
        }
    }

    /// <summary>
    /// Live elastic vertex-stretch tension & micro-tremor vibration on SM_Prop_GomaBand!
    ///   - Aim mode (in Tere's finger-gun): deforms cloned mesh vertices live with realistic Poisson waist-pinch,
    ///     taut strand bow, and crisp 32-42 Hz high-frequency elastic micro-tremor vibration!
    ///   - Flight mode (after "PTIK!" flick): vigorous damped 22 Hz elastic snap-wobble & twin-strand flutter
    ///     while tumbling end-over-end through the Manila air!
    /// </summary>
    public class TereGomaElasticAnim : MonoBehaviour
    {
        private MeshFilter _mf;
        private Mesh _dynMesh;
        private Vector3[] _baseVerts;
        private Vector3[] _workVerts;
        private int _longAxis = 2;
        private int _wideAxis = 0;
        private int _thickAxis = 1;
        private float _halfLong = 0.07f;

        private bool _isFlight;
        private float _flightElapsed;
        private float _aimStretch = 1.0f;
        private bool _aimAnticipation;
        private bool _aimLockedOnBot;

        private void Awake()
        {
            EnsureMeshCloned();
        }

        private void EnsureMeshCloned()
        {
            if (_dynMesh != null) return;
            _mf = GetComponentInChildren<MeshFilter>(true);
            if (_mf == null || _mf.sharedMesh == null) return;

            _dynMesh = Instantiate(_mf.sharedMesh);
            _dynMesh.name = _mf.sharedMesh.name + "_ElasticDyn";
            _dynMesh.MarkDynamic();
            _mf.sharedMesh = _dynMesh;

            _baseVerts = _dynMesh.vertices;
            _workVerts = new Vector3[_baseVerts.Length];

            // Auto-detect exact longitudinal, width & thickness axes from mesh bounds (100% axis-conversion safe!)
            Bounds b = _dynMesh.bounds;
            float[] ext = { b.extents.x, b.extents.y, b.extents.z };
            _longAxis  = (ext[0] >= ext[1] && ext[0] >= ext[2]) ? 0 : (ext[1] >= ext[2] ? 1 : 2);
            _thickAxis = (ext[0] <= ext[1] && ext[0] <= ext[2]) ? 0 : (ext[1] <= ext[2] ? 1 : 2);
            _wideAxis  = 3 - _longAxis - _thickAxis;
            _halfLong  = Mathf.Max(0.01f, ext[_longAxis]);
        }

        public void SetAimTension(float stretchRatio, bool isAnticipation, bool lockedOnBot)
        {
            EnsureMeshCloned();
            _isFlight = false;
            _aimStretch = Mathf.Clamp(stretchRatio, 0.85f, 2.80f);
            _aimAnticipation = isAnticipation;
            _aimLockedOnBot = lockedOnBot;
        }

        public void SetFlightMode()
        {
            EnsureMeshCloned();
            _isFlight = true;
            _flightElapsed = 0f;
        }

        private void LateUpdate()
        {
            if (_dynMesh == null || _baseVerts == null) return;
            float t = Time.time;

            if (!_isFlight)
            {
                // LIVE AIM TENSION: Poisson waist pinch + taut elastic micro-tremor vibration!
                float tension01 = Mathf.Clamp01((_aimStretch - 1.0f) / 1.45f);
                float waistPinch = Mathf.Lerp(0.04f, 0.28f, tension01) + (_aimAnticipation ? 0.08f : 0f);
                float tremorFreq = _aimAnticipation ? 44f : (_aimLockedOnBot ? 38f : 30f);
                float tremorAmp  = (0.0011f + 0.0014f * tension01) * (_aimAnticipation ? 1.85f : (_aimLockedOnBot ? 1.45f : 1.0f));
                float tPhase     = t * 2f * Mathf.PI * tremorFreq;

                for (int i = 0; i < _baseVerts.Length; i++)
                {
                    Vector3 v = _baseVerts[i];
                    float u = Mathf.Clamp(v[_longAxis] / _halfLong, -1f, 1f);
                    float midEnv = Mathf.Max(0f, 1f - u * u); // peaks at taut center span, 0 at finger hooks!
                    float sideSign = v[_wideAxis] >= 0f ? 1f : -1f;

                    // Authentic rubber Poisson pinch inward along center waist + slight finger-hook end flare
                    float wideScale  = 1f - waistPinch * midEnv + 0.08f * tension01 * (u * u);
                    float thickScale = 1f - waistPinch * 0.45f * midEnv;

                    // High-frequency opposing-strand elastic micro-tremor (like a plucked guitar/goma string!)
                    float vibWide  = Mathf.Sin(tPhase + u * 4.5f) * tremorAmp * midEnv * sideSign;
                    float vibThick = Mathf.Cos(tPhase * 1.17f - u * 3.8f) * tremorAmp * 0.72f * midEnv;

                    v[_wideAxis]  = v[_wideAxis]  * wideScale  + vibWide;
                    v[_thickAxis] = v[_thickAxis] * thickScale + vibThick;
                    _workVerts[i] = v;
                }
            }
            else
            {
                // IN-FLIGHT SNAP-WOBBLE: vigorous damped 22 Hz rubber-band recoil flutter!
                _flightElapsed += Time.deltaTime;
                float env  = Mathf.Exp(-_flightElapsed * 3.4f) + 0.18f;
                float w1   = Mathf.Sin(_flightElapsed * 2f * Mathf.PI * 22f);
                float w2   = Mathf.Cos(_flightElapsed * 2f * Mathf.PI * 16.5f);
                float lMod = 1f + 0.24f * env * w1;
                float wMod = 1f - 0.18f * env * w1;

                for (int i = 0; i < _baseVerts.Length; i++)
                {
                    Vector3 v = _baseVerts[i];
                    float u = Mathf.Clamp(v[_longAxis] / _halfLong, -1f, 1f);
                    float flutter = 0.0085f * env * Mathf.Sin(u * Mathf.PI * 2f + _flightElapsed * 52f);
                    v[_longAxis]  = v[_longAxis]  * lMod;
                    v[_wideAxis]  = v[_wideAxis]  * wMod + flutter * 0.6f;
                    v[_thickAxis] = v[_thickAxis] * (1f + 0.12f * env * w2) + flutter;
                    _workVerts[i] = v;
                }
            }

            _dynMesh.vertices = _workVerts;
        }

        private void OnDestroy()
        {
            if (_dynMesh != null) Destroy(_dynMesh);
        }
    }

    /// <summary>
    /// Playful elastic rubber-band knot squeeze & untwist burst animator for SM_Prop_KwakKnotOrb!
    /// Drives volume-preserving cloth-and-goma squish breathing in Tere's hand, wall-bounce squish in flight,
    /// AND dramatic cinch-squeeze -> untwist burst rebound whenever Dr. Kwak-Kwak's tether zone blooms or snares enemies!
    /// </summary>
    public class TereKwakOrbPulseAnim : MonoBehaviour
    {
        public enum AnimMode { Handheld, Flight, ZoneAnchor }

        private AnimMode _mode = AnimMode.Handheld;
        private float _baseScale = 1.0f;
        private float _burstTimer;
        private float _burstStrength;
        private bool _anticipationSqueeze;

        public void Configure(AnimMode mode, float baseScale)
        {
            _mode = mode;
            _baseScale = Mathf.Max(0.2f, baseScale);
        }

        public void SetAnticipation(bool squeezing)
        {
            _anticipationSqueeze = squeezing;
        }

        /// <summary>Triggers elastic rubber-band knot cinch-squeeze -> untwist pop burst!</summary>
        public void TriggerKnotBurst(float strength = 1.0f)
        {
            _burstTimer = 0.46f;
            _burstStrength = Mathf.Clamp(strength, 0.35f, 1.45f);
        }

        public void TriggerWallBounceSquish()
        {
            _burstTimer = 0.28f;
            _burstStrength = 0.95f;
        }

        public void TickZoneAnchor(float dt, float elapsed, float envScale)
        {
            float baseSc = Mathf.Lerp(0.38f, _baseScale, envScale);
            float sx = baseSc, sy = baseSc, sz = baseSc;
            float extraSpin = 0f;

            // Playful groovy idle cloth-knot breathing
            float breathe = 0.055f * Mathf.Sin(elapsed * 7.2f);
            sx *= 1f + breathe;
            sz *= 1f + breathe;
            sy *= 1f - breathe * 0.85f;

            if (_burstTimer > 0f)
            {
                float bDur = 0.46f;
                float u = 1f - Mathf.Clamp01(_burstTimer / bDur);
                _burstTimer = Mathf.Max(0f, _burstTimer - dt);

                if (u < 0.16f)
                {
                    // Tight rubber-band cinch squeeze before snap-bloom!
                    float sq = Mathf.Sin((u / 0.16f) * Mathf.PI * 0.5f) * 0.22f * _burstStrength;
                    sx *= (1f - sq);
                    sz *= (1f - sq);
                    sy *= (1f + sq * 1.35f);
                    extraSpin = -420f * _burstStrength;
                }
                else
                {
                    // Explosive elastic untwist burst + damped 7.5 Hz volume-preserving jelly rebound!
                    float bu = (u - 0.16f) / 0.84f;
                    float damp = Mathf.Exp(-bu * 4.2f);
                    float pop = 0.28f * _burstStrength * damp * Mathf.Cos(bu * Mathf.PI * 3.6f);
                    sx *= (1f + pop);
                    sz *= (1f + pop * 0.92f);
                    sy *= (1f - pop * 0.72f);
                    extraSpin = 680f * _burstStrength * damp;
                }
            }

            float bobY = 0.29f + 0.058f * Mathf.Sin(elapsed * 5.8f);
            transform.localPosition = new Vector3(0f, bobY, 0f);
            transform.localScale = new Vector3(Mathf.Max(0.1f, sx), Mathf.Max(0.1f, sy), Mathf.Max(0.1f, sz));
            transform.Rotate((46f + extraSpin * 0.22f) * dt, (195f + extraSpin) * dt, 26f * dt, Space.Self);
        }

        private void LateUpdate()
        {
            if (_mode == AnimMode.ZoneAnchor) return; // driven explicitly by TereKwakTetherZoneRunner
            float dt = Time.deltaTime;
            float t = Time.time;

            if (_mode == AnimMode.Handheld)
            {
                float squeeze = _anticipationSqueeze ? 0.11f : 0f;
                float wob = (0.048f + squeeze * 0.35f) * Mathf.Sin(t * (_anticipationSqueeze ? 16f : 6.4f));
                float sx = _baseScale * (1f + wob - squeeze * 0.65f);
                float sy = _baseScale * (1f - wob * 0.9f + squeeze * 0.95f);
                float sz = _baseScale * (1f + wob - squeeze * 0.65f);
                transform.localScale = new Vector3(sx, sy, sz);
            }
            else if (_mode == AnimMode.Flight)
            {
                float sx = _baseScale, sy = _baseScale, sz = _baseScale;
                if (_burstTimer > 0f)
                {
                    float u = 1f - Mathf.Clamp01(_burstTimer / 0.28f);
                    _burstTimer = Mathf.Max(0f, _burstTimer - dt);
                    float w = 0.24f * _burstStrength * Mathf.Exp(-u * 4.5f) * Mathf.Cos(u * Mathf.PI * 3.5f);
                    sx *= (1f + w);
                    sy *= (1f - w * 0.85f);
                    sz *= (1f + w);
                }
                else
                {
                    float wob = 0.06f * Mathf.Sin(t * 14f);
                    sx *= (1f + wob);
                    sy *= (1f - wob * 0.7f);
                    sz *= (1f + wob * 0.5f);
                }
                transform.localScale = new Vector3(sx, sy, sz);
            }
        }
    }

    // =========================================================================
    // LIVE FX RUNNERS (KWAK TETHER ZONE, SLEEP ZZZ HALO, DIZZY HALO, TRUMPO!)
    // =========================================================================

    /// <summary>
    /// Skill 1 Dr. Kwak-Kwak Tether Zone Runner (V2 AAA 3-Beat Lush Curves + Elastic Tether Snap!):
    /// expands SM_FX_Tere_KwakTetherZone to `radius` (4.0m) with true 4-hue swirling tie-dye ribbons,
    /// drives center SM_Prop_KwakKnotOrb via TereKwakOrbPulseAnim (knot squeeze & untwist burst on bloom & snare!),
    /// and renders live 14-point elastic tie-dye tether cords snapping dynamically onto every captured bot!
    /// </summary>
    public class TereKwakTetherZoneRunner : MonoBehaviour
    {
        private const int CORD_POINTS = 14;

        private struct TetherCordState
        {
            public LineRenderer line;
            public float snapElapsed;
        }

        private Vector3 _centerPos;
        private float _radius = 4.0f;
        private float _duration = 2.0f;
        private float _elapsed;

        private Transform _zoneMeshTr;
        private Transform _centerOrbTr;
        private TereKwakOrbPulseAnim _orbPulse;
        private Material _matChalk;
        private Material _matMist;
        private Material _matRibbon;
        private Material _matCord;
        private Light _light;
        private float _targetXzScale = 2.0f;

        private readonly Dictionary<BlendTargetBot, TetherCordState> _tetherCords = new Dictionary<BlendTargetBot, TetherCordState>(8);
        private readonly List<BlendTargetBot> _botBuf = new List<BlendTargetBot>(16);
        private readonly List<BlendTargetBot> _removeBuf = new List<BlendTargetBot>(8);
        private readonly List<BlendTargetBot> _keysBuf = new List<BlendTargetBot>(8);

        public int InitialCapturedCount { get; private set; }
        public int CurrentTetheredCount => _tetherCords.Count;

        public void Init(
            Vector3 centerPos, float radius, float duration,
            Transform zoneMeshTr, Transform centerOrbTr, TereKwakOrbPulseAnim orbPulse,
            Material matChalk, Material matMist, Material matRibbon, Material matCord, Light light)
        {
            _centerPos = centerPos;
            _radius = Mathf.Max(0.8f, radius);
            _duration = Mathf.Max(0.35f, duration);
            _elapsed = 0f;
            _zoneMeshTr = zoneMeshTr;
            _centerOrbTr = centerOrbTr;
            _orbPulse = orbPulse;
            _matChalk = matChalk;
            _matMist = matMist;
            _matRibbon = matRibbon;
            _matCord = matCord;
            _light = light;
            _targetXzScale = _radius / TereVFXFactory.NATIVE_TETHER_RADIUS;

            if (_zoneMeshTr != null)
                _zoneMeshTr.localScale = new Vector3(_targetXzScale * 0.24f, 0.5f, _targetXzScale * 0.24f);

            // Capture all active enemies inside radius immediately on activation!
            CaptureBotsInRadius(_duration);
            InitialCapturedCount = _tetherCords.Count;
            if (_orbPulse != null)
                _orbPulse.TriggerKnotBurst(InitialCapturedCount > 0 ? 1.25f : 1.00f);
            UpdateTetherCords(0f);
        }

        private void CaptureBotsInRadius(float remaining)
        {
            if (remaining <= 0.05f) return;
            TereVFXFactory.CollectActiveBots(_botBuf);
            float rSq = _radius * _radius;
            bool capturedNew = false;

            for (int i = 0; i < _botBuf.Count; i++)
            {
                var bot = _botBuf[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;

                Vector3 delta = bot.transform.position - _centerPos;
                if (Mathf.Abs(delta.y) > 2.4f) continue;

                float flatSq = delta.x * delta.x + delta.z * delta.z;
                if (flatSq > rSq) continue;

                if (!_tetherCords.ContainsKey(bot))
                {
                    bot.TriggerKwakTether(_centerPos, _radius, remaining);
                    _tetherCords[bot] = new TetherCordState
                    {
                        line = CreateTetherCordLine(bot.name),
                        snapElapsed = 0f,
                    };
                    capturedNew = true;
                }
            }

            if (capturedNew && _elapsed > 0.02f && _orbPulse != null)
                _orbPulse.TriggerKnotBurst(0.90f);
        }

        private LineRenderer CreateTetherCordLine(string botName)
        {
            var go = new GameObject($"FX_Tere_KwakTetherCord_{botName}");
            go.transform.SetParent(transform, false);
            var lr = go.AddComponent<LineRenderer>();
            lr.sharedMaterial = _matCord;
            lr.useWorldSpace = true;
            lr.positionCount = CORD_POINTS;
            lr.startWidth = 0.074f;
            lr.endWidth = 0.056f;
            lr.numCornerVertices = 4;
            lr.numCapVertices = 3;
            lr.shadowCastingMode = ShadowCastingMode.Off;
            lr.receiveShadows = false;

            var grad = new Gradient();
            grad.SetKeys(
                new[]
                {
                    new GradientColorKey(TereVFXFactory.ColTieDyeTurq, 0.00f),
                    new GradientColorKey(TereVFXFactory.ColTieDyeLav,  0.34f),
                    new GradientColorKey(TereVFXFactory.ColTieDyeMag,  0.68f),
                    new GradientColorKey(TereVFXFactory.ColTieDyeMari, 1.00f),
                },
                new[]
                {
                    new GradientAlphaKey(0.96f, 0.0f),
                    new GradientAlphaKey(0.99f, 0.5f),
                    new GradientAlphaKey(0.94f, 1.0f),
                });
            lr.colorGradient = grad;
            return lr;
        }

        private void Update()
        {
            float dt = Time.deltaTime;
            _elapsed += dt;
            float remaining = _duration - _elapsed;
            if (remaining <= 0f)
            {
                Destroy(gameObject);
                return;
            }

            // Crisp 3-Beat Lush Curve: Anticipation/Impact Overshoot -> Lush Tie-Dye Plateau -> Silky Dissolve!
            float env = TereVFXFactory.EvalThreeBeatEnvelope(_elapsed, _duration, 0.22f, 0.34f, out float popOver, out float flash01);
            float breath = 1f + 0.028f * Mathf.Sin(_elapsed * 6.8f);
            float strBoost = 1f + 0.34f * flash01 + 0.06f * Mathf.Sin(_elapsed * 5.6f);

            if (_zoneMeshTr != null)
            {
                float xz = Mathf.Lerp(0.24f, 1.0f, popOver) * _targetXzScale * breath;
                float y  = Mathf.Lerp(0.45f, Mathf.Lerp(1.0f, _targetXzScale, 0.32f), popOver);
                _zoneMeshTr.localScale = new Vector3(xz, y, xz);
                _zoneMeshTr.Rotate(0f, (42f + 55f * flash01) * dt, 0f, Space.Self);
            }

            if (_orbPulse != null)
            {
                _orbPulse.TickZoneAnchor(dt, _elapsed, env);
            }
            else if (_centerOrbTr != null)
            {
                float bobY = 0.28f + 0.055f * Mathf.Sin(_elapsed * 5.8f);
                float orbSc = Mathf.Lerp(0.40f, 1.52f, env) * (1f + 0.05f * Mathf.Cos(_elapsed * 7.2f));
                _centerOrbTr.localPosition = new Vector3(0f, bobY, 0f);
                _centerOrbTr.localScale = Vector3.one * orbSc;
                _centerOrbTr.Rotate(42f * dt, 185f * dt, 24f * dt, Space.Self);
            }

            if (_matChalk != null)
            {
                if (_matChalk.HasProperty("_Alpha"))    _matChalk.SetFloat("_Alpha", 0.96f * env);
                if (_matChalk.HasProperty("_Strength")) _matChalk.SetFloat("_Strength", 1.78f * strBoost);
            }
            if (_matMist != null)
            {
                if (_matMist.HasProperty("_Alpha"))    _matMist.SetFloat("_Alpha", 0.84f * env);
                if (_matMist.HasProperty("_Strength")) _matMist.SetFloat("_Strength", 1.70f * strBoost);
            }
            if (_matRibbon != null)
            {
                if (_matRibbon.HasProperty("_Alpha"))     _matRibbon.SetFloat("_Alpha", 0.92f * env);
                if (_matRibbon.HasProperty("_Intensity")) _matRibbon.SetFloat("_Intensity", 1.48f * strBoost);
            }
            if (_light != null)
                _light.intensity = (3.6f + 1.8f * flash01) * env * (0.90f + 0.10f * Mathf.Sin(_elapsed * 10f));

            // Capture any enemy stepping into the active knot field!
            CaptureBotsInRadius(remaining);
            UpdateTetherCords(dt);
        }

        private void UpdateTetherCords(float dt)
        {
            if (_tetherCords.Count == 0) return;

            Vector3 orbPos = _centerOrbTr != null
                ? _centerOrbTr.position
                : (_centerPos + Vector3.up * 0.30f);

            _keysBuf.Clear();
            foreach (var k in _tetherCords.Keys) _keysBuf.Add(k);

            _removeBuf.Clear();
            for (int idx = 0; idx < _keysBuf.Count; idx++)
            {
                var bot = _keysBuf[idx];
                var st = _tetherCords[bot];
                var lr = st.line;
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel || !bot.IsTethered)
                {
                    _removeBuf.Add(bot);
                    if (lr != null) Destroy(lr.gameObject);
                    continue;
                }
                if (lr == null)
                {
                    _removeBuf.Add(bot);
                    continue;
                }

                st.snapElapsed += dt;
                _tetherCords[bot] = st;

                // Snappy elastic shoot-out from orb -> enemy waist over first 0.14s with elastic overshoot twang!
                float shootT = Mathf.Clamp01(st.snapElapsed / 0.14f);
                float shootEase = 1f - Mathf.Pow(1f - shootT, 3f);
                float snapTwang = Mathf.Exp(-st.snapElapsed * 9.5f) * Mathf.Sin(st.snapElapsed * 42f);

                Vector3 waistTarget = bot.transform.position + Vector3.up * 0.56f;
                Vector3 endPt = Vector3.Lerp(orbPos, waistTarget, shootEase);
                Vector3 span = endPt - orbPos;
                float dist = span.magnitude;
                Vector3 dir = dist > 1e-4f ? (span / dist) : Vector3.forward;
                Vector3 side = Vector3.Cross(Vector3.up, dir);
                if (side.sqrMagnitude < 1e-4f) side = Vector3.right;
                else side.Normalize();

                float tension01 = Mathf.Clamp01(dist / Mathf.Max(0.5f, _radius));
                float waveAmp = Mathf.Lerp(0.115f, 0.048f, tension01) + Mathf.Abs(snapTwang) * 0.095f;
                float phase = Time.time * 11.0f + idx * 1.7f;

                lr.positionCount = CORD_POINTS;
                for (int p = 0; p < CORD_POINTS; p++)
                {
                    float u = p / (float)(CORD_POINTS - 1);
                    float env = Mathf.Sin(u * Mathf.PI);
                    Vector3 pt = Vector3.Lerp(orbPos, endPt, u);
                    float lateral = (Mathf.Sin(u * Mathf.PI * 3.0f - phase) * waveAmp + snapTwang * 0.075f * Mathf.Sin(u * Mathf.PI * 2.0f)) * env;
                    float sag = (Mathf.Cos(u * Mathf.PI * 2.0f + phase * 0.8f) * 0.045f - 0.085f * (1f - tension01 * 0.68f)) * env;
                    pt += side * lateral + Vector3.up * sag;
                    lr.SetPosition(p, pt);
                }

                // Subtle elastic thickness pulse when stretched taut!
                float wPulse = Mathf.Lerp(1.06f, 0.88f, tension01) + 0.18f * Mathf.Abs(snapTwang);
                lr.startWidth = 0.074f * wPulse;
                lr.endWidth   = 0.056f * wPulse;
            }

            for (int i = 0; i < _removeBuf.Count; i++)
                _tetherCords.Remove(_removeBuf[i]);
        }

        private void OnDestroy()
        {
            if (_matChalk  != null) Destroy(_matChalk);
            if (_matMist   != null) Destroy(_matMist);
            if (_matRibbon != null) Destroy(_matRibbon);
            if (_matCord   != null) Destroy(_matCord);
        }
    }

    /// <summary>
    /// Skill 2 Goma Pitikan Sleep Zzz Halo Handle (V2 3-Beat Lush Dreamy Float Polish!):
    /// floats camera-facing SM_FX_Tere_SleepZzzHalo (cloud puffs + chunky Z z z + moonlight twinkle stars!)
    /// at y ~ 1.38m with springy bloom -> dreamy multi-phase lullaby drift -> silky upward dissolve!
    /// Vanishes instantaneously if the bot wakes early on taking damage!
    /// </summary>
    public class TereSleepHaloHandle : MonoBehaviour
    {
        private BlendTargetBot _bot;
        private GameObject _haloGo;
        private Material _matCloud;
        private Material _matZzz;
        private Material _matStar;
        private float _elapsed;
        private float _duration = 2.0f;

        public void Initialize(BlendTargetBot bot, float duration, GameObject prefab)
        {
            _bot = bot;
            _duration = Mathf.Max(0.25f, duration);
            _elapsed = 0f;

            _matCloud = TereVFXFactory.CreateSleepCloudMistMat("MAT_FX_Tere_SleepCloud_Inst", strength: 1.30f, alpha: 0.92f, pulseAmp: 0.006f);
            _matZzz   = TereVFXFactory.CreateSleepZzzChalkMat("MAT_FX_Tere_SleepZzz_Inst", alphaFadeable: true);
            _matStar  = TereVFXFactory.CreateDizzyBeadGoldMat("MAT_FX_Tere_SleepStars_Inst", alphaFadeable: true);

            if (prefab != null)
            {
                _haloGo = TereVFXFactory.InstantiateWrapped("FX_Tere_SleepZzzHalo_Attached", prefab, bot.transform);
                TereVFXFactory.ApplySleepHaloSubmeshMaterials(_haloGo, _matCloud, _matZzz, _matStar);
            }
            else
            {
                _haloGo = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                Destroy(_haloGo.GetComponent<Collider>());
                _haloGo.name = "FX_Tere_SleepZzzHalo_Fallback";
                _haloGo.transform.SetParent(bot.transform, false);
                _haloGo.transform.localScale = Vector3.one * 0.25f;
                _haloGo.GetComponent<Renderer>().sharedMaterial = _matCloud;
            }

            _haloGo.transform.localPosition = new Vector3(0f, 1.38f, 0f);
            _haloGo.transform.localScale = Vector3.one * 0.35f;
        }

        public void Refresh(float duration)
        {
            _duration = Mathf.Max(_duration - _elapsed, Mathf.Max(0.25f, duration));
            _elapsed = 0f;
        }

        private void LateUpdate()
        {
            if (_bot == null || !_bot.IsAlive || !_bot.IsSleeping || _bot.IsInDuel)
            {
                Destroy(this);
                return;
            }

            _elapsed += Time.deltaTime;
            if (_elapsed >= _duration + 0.15f)
            {
                Destroy(this);
                return;
            }

            float env = TereVFXFactory.EvalThreeBeatEnvelope(_elapsed, _duration, 0.20f, 0.26f, out float popOver, out float flash01);
            float outT = Mathf.Clamp01((_elapsed - (_duration - 0.26f)) / 0.26f);

            if (_haloGo != null)
            {
                // Dreamy multi-frequency lullaby drift + gentle upward dissolve float!
                float bob   = Mathf.Sin(Time.time * 3.4f) * 0.062f + Mathf.Sin(Time.time * 1.7f) * 0.022f + outT * 0.14f;
                float swayX = Mathf.Cos(Time.time * 2.2f) * 0.032f;
                _haloGo.transform.localPosition = new Vector3(swayX, 1.38f + bob, 0f);

                float breath = 1f + 0.055f * Mathf.Sin(Time.time * 4.0f);
                float sc = Mathf.Lerp(0.32f, 1.10f, popOver) * breath;
                _haloGo.transform.localScale = new Vector3(sc, sc * (1f + 0.035f * Mathf.Cos(Time.time * 3.4f)), sc);

                // Orient local +Z toward active camera so 3D Z z z glyphs read cleanly left-to-right (un-mirrored!)
                Camera cam = Camera.main;
                if (cam != null)
                {
                    Vector3 toCam = cam.transform.position - _haloGo.transform.position;
                    toCam.y = 0f;
                    if (toCam.sqrMagnitude > 0.001f)
                    {
                        float swayRoll = Mathf.Sin(Time.time * 2.6f) * 7.2f;
                        _haloGo.transform.rotation = Quaternion.LookRotation(toCam.normalized, Vector3.up) * Quaternion.Euler(0f, 0f, swayRoll);
                    }
                }
            }

            if (_matCloud != null)
            {
                if (_matCloud.HasProperty("_Alpha"))    _matCloud.SetFloat("_Alpha", 0.92f * env);
                if (_matCloud.HasProperty("_Strength")) _matCloud.SetFloat("_Strength", 1.30f * (1f + 0.25f * flash01));
            }
            if (_matZzz != null)
            {
                if (_matZzz.HasProperty("_Alpha"))     _matZzz.SetFloat("_Alpha", 1.00f * env);
                if (_matZzz.HasProperty("_Intensity")) _matZzz.SetFloat("_Intensity", 1.52f * (1f + 0.28f * flash01));
            }
            if (_matStar != null)
            {
                if (_matStar.HasProperty("_Alpha"))     _matStar.SetFloat("_Alpha", 1.00f * env);
                if (_matStar.HasProperty("_Intensity")) _matStar.SetFloat("_Intensity", 1.44f * (0.88f + 0.22f * Mathf.Sin(Time.time * 9.5f)));
            }
        }

        private void OnDestroy()
        {
            if (_haloGo   != null) Destroy(_haloGo);
            if (_matCloud != null) Destroy(_matCloud);
            if (_matZzz   != null) Destroy(_matZzz);
            if (_matStar  != null) Destroy(_matStar);
        }
    }

    /// <summary>
    /// Skill 3 Trumpo Dizzy Head Spiral Handle (V2 3-Beat Lush Vertigo Orbit!):
    /// orbits SM_FX_Tere_DizzyHeadSpiral (double-helix corkscrew + 6 plump pastel stars!) smoothly above head!
    /// </summary>
    public class TereDizzyHaloHandle : MonoBehaviour
    {
        private BlendTargetBot _bot;
        private GameObject _haloGo;
        private Material _matChalk;
        private Material _matBead;
        private float _elapsed;
        private float _duration = 2.0f;
        private float _spinYaw;

        public void Initialize(BlendTargetBot bot, float duration, GameObject prefab)
        {
            _bot = bot;
            _duration = Mathf.Max(0.25f, duration);
            _elapsed = 0f;
            _spinYaw = UnityEngine.Random.Range(0f, 360f);

            _matChalk = TereVFXFactory.CreateChalkTieDyeMat("MAT_FX_Tere_DizzyChalk_Inst", TereVFXFactory.ColChalkTeal, TereVFXFactory.ColChalkViolet, strength: 1.76f, alpha: 0.96f);
            _matBead  = TereVFXFactory.CreateDizzyBeadGoldMat("MAT_FX_Tere_DizzyBead_Inst", alphaFadeable: true);

            if (prefab != null)
            {
                _haloGo = TereVFXFactory.InstantiateWrapped("FX_Tere_DizzyHeadSpiral_Attached", prefab, bot.transform);
                TereVFXFactory.ApplyDizzyHaloSubmeshMaterials(_haloGo, _matChalk, _matBead);
            }
            else
            {
                _haloGo = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                Destroy(_haloGo.GetComponent<Collider>());
                _haloGo.name = "FX_Tere_DizzyHeadSpiral_Fallback";
                _haloGo.transform.SetParent(bot.transform, false);
                _haloGo.transform.localScale = Vector3.one * 0.22f;
                _haloGo.GetComponent<Renderer>().sharedMaterial = _matBead;
            }

            _haloGo.transform.localPosition = new Vector3(0f, 1.32f, 0f);
            _haloGo.transform.localScale = Vector3.one * 0.35f;
        }

        public void Refresh(float duration)
        {
            _duration = Mathf.Max(_duration - _elapsed, Mathf.Max(0.25f, duration));
            _elapsed = 0f;
        }

        private void LateUpdate()
        {
            if (_bot == null || !_bot.IsAlive || !_bot.IsDizzy || _bot.IsInDuel)
            {
                Destroy(this);
                return;
            }

            float dt = Time.deltaTime;
            _elapsed += dt;
            if (_elapsed >= _duration + 0.15f)
            {
                Destroy(this);
                return;
            }

            float env = TereVFXFactory.EvalThreeBeatEnvelope(_elapsed, _duration, 0.18f, 0.28f, out float popOver, out float flash01);

            if (_haloGo != null)
            {
                _spinYaw += (290f + 120f * flash01) * dt;
                float bob = Mathf.Sin(Time.time * 6.4f) * 0.036f;
                float wobblePitch = Mathf.Sin(Time.time * 5.2f) * 9.5f;
                float wobbleRoll  = Mathf.Cos(Time.time * 4.5f) * 9.5f;
                _haloGo.transform.localPosition = new Vector3(0f, 1.33f + bob, 0f);
                _haloGo.transform.localRotation = Quaternion.Euler(wobblePitch, _spinYaw, wobbleRoll);
                _haloGo.transform.localScale = Vector3.one * Mathf.Lerp(0.34f, 1.08f, popOver);
            }

            if (_matChalk != null)
            {
                if (_matChalk.HasProperty("_Alpha"))    _matChalk.SetFloat("_Alpha", 0.96f * env);
                if (_matChalk.HasProperty("_Strength")) _matChalk.SetFloat("_Strength", 1.76f * (1f + 0.30f * flash01));
            }
            if (_matBead != null)
            {
                if (_matBead.HasProperty("_Alpha"))     _matBead.SetFloat("_Alpha", 1.00f * env);
                if (_matBead.HasProperty("_Intensity")) _matBead.SetFloat("_Intensity", 1.40f * (0.92f + 0.16f * Mathf.Sin(Time.time * 11f) + 0.35f * flash01));
            }
        }

        private void OnDestroy()
        {
            if (_haloGo   != null) Destroy(_haloGo);
            if (_matChalk != null) Destroy(_matChalk);
            if (_matBead  != null) Destroy(_matBead);
        }
    }

    /// <summary>
    /// Skill 3 Trumpo Spinning Field Runner (V2 Authentic Filipino Trumpo Physics + 3-Beat Lush Vortex!):
    /// delegates spinning-top motion to TereTrumpoLiveAnim (catch-settle -> 1750 deg/s matining + rim-shine ->
    /// 1.2s widening 0->24 deg @ 3.4 Hz kangkarot precession!) and couples the lush 4-ribbon + 10-puff + 4-star
    /// SM_FX_Tere_TrumpoDizzyVortex to the live Trumpo angular momentum!
    /// </summary>
    public class TereTrumpoFieldRunner : MonoBehaviour
    {
        private const float PULSE_INTERVAL = 0.35f;
        private const float DIZZY_DURATION = 2.0f;
        private const int WALL_CHECK_MASK = (1 << 0) | (1 << 8) | (1 << 10);

        private Vector3 _centerPos;
        private float _radius = 5.0f;
        private float _spinDuration = 3.5f;
        private float _elapsed;
        private float _pulseTimer;
        private float _chimeCooldown;
        private float _targetXzScale = 2.5f;

        private TereTrumpoLiveAnim _liveTrumpoAnim;
        private Transform _vortexTr;
        private Material[] _mats;
        private Material _mistMat;
        private float[] _baseAlphas;
        private Light _light;

        private readonly List<BlendTargetBot> _botBuf = new List<BlendTargetBot>(16);
        private readonly HashSet<BlendTargetBot> _hitOnce = new HashSet<BlendTargetBot>();

        public void Init(
            Vector3 centerPos, float radius, float spinDuration,
            TereTrumpoLiveAnim liveTrumpoAnim, Transform vortexTr,
            Material[] mats, Material mistMat, Light light)
        {
            _centerPos = centerPos;
            _radius = Mathf.Max(1.0f, radius);
            _spinDuration = Mathf.Max(0.6f, spinDuration);
            _elapsed = 0f;
            _pulseTimer = 0f;
            _chimeCooldown = 0f;
            _liveTrumpoAnim = liveTrumpoAnim;
            _vortexTr = vortexTr;
            _mats = mats;
            _mistMat = mistMat;
            _light = light;
            _targetXzScale = _radius / TereVFXFactory.NATIVE_VORTEX_RADIUS;

            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                    _baseAlphas[i] = (_mats[i] != null && _mats[i].HasProperty("_Alpha"))
                        ? _mats[i].GetFloat("_Alpha") : 0.88f;
            }
            if (_vortexTr != null)
                _vortexTr.localScale = new Vector3(_targetXzScale * 0.25f, 0.5f, _targetXzScale * 0.25f);

            // Immediate dizzy pulse on touchdown!
            PulseDizzyInRadius();
            _pulseTimer = PULSE_INTERVAL;
        }

        private void Update()
        {
            float dt = Time.deltaTime;
            _elapsed += dt;
            if (_chimeCooldown > 0f) _chimeCooldown -= dt;

            float remaining = _spinDuration - _elapsed;
            if (remaining <= 0f)
            {
                Destroy(gameObject);
                return;
            }

            // Crisp 3-Beat Lush Curve: Impact Touchdown Bloom -> Sustained Hypnotic Peak -> Smooth Kangkarot Dissolve!
            float env = TereVFXFactory.EvalThreeBeatEnvelope(_elapsed, _spinDuration, 0.24f, 0.36f, out float popOver, out float flash01);

            if (_liveTrumpoAnim != null)
                _liveTrumpoAnim.TickLive(dt, _elapsed, remaining, env);

            float wobble01 = _liveTrumpoAnim != null ? _liveTrumpoAnim.Kangkarot01 : 0f;
            float spinNorm = _liveTrumpoAnim != null ? _liveTrumpoAnim.CurrentSpinNorm : 1f;

            if (_vortexTr != null)
            {
                float xz = Mathf.Lerp(0.26f, 1.0f, popOver) * _targetXzScale * (1f + 0.032f * Mathf.Sin(_elapsed * 7.6f));
                float y  = Mathf.Lerp(0.42f, Mathf.Lerp(1.0f, _targetXzScale, 0.30f), popOver);
                _vortexTr.localScale = new Vector3(xz, y, xz);
                float vortexRotRate = Mathf.Lerp(78f, 178f, spinNorm) + 70f * flash01;
                _vortexTr.Rotate(0f, vortexRotRate * dt, 0f, Space.Self);
            }

            if (_mistMat != null && _mistMat.HasProperty("_DriftSpeed"))
                _mistMat.SetFloat("_DriftSpeed", Mathf.Lerp(1.15f, 2.65f, spinNorm));

            if (_mats != null)
            {
                for (int i = 0; i < _mats.Length; i++)
                {
                    var m = _mats[i];
                    if (m != null && m.HasProperty("_Alpha"))
                        m.SetFloat("_Alpha", _baseAlphas[i] * env);
                }
            }

            if (_light != null)
                _light.intensity = (3.8f + 1.8f * flash01) * env * (0.90f + 0.10f * Mathf.Sin(_elapsed * 14f)) * Mathf.Lerp(1.0f, 0.78f, wobble01);

            // Pulse dizzy every 0.35s across 5.0m radius!
            _pulseTimer -= dt;
            if (_pulseTimer <= 0f)
            {
                _pulseTimer = PULSE_INTERVAL;
                PulseDizzyInRadius();
            }
        }

        private void PulseDizzyInRadius()
        {
            TereVFXFactory.CollectActiveBots(_botBuf);
            float rSq = _radius * _radius;
            Vector3 probeFrom = _centerPos + Vector3.up * 0.58f; // clears low street curbs cleanly!
            bool hitAny = false;
            bool hitNew = false;

            for (int i = 0; i < _botBuf.Count; i++)
            {
                var bot = _botBuf[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;

                Vector3 delta = bot.transform.position - _centerPos;
                if (Mathf.Abs(delta.y) > 2.3f) continue;

                float flatSq = delta.x * delta.x + delta.z * delta.z;
                if (flatSq > rSq) continue;

                Vector3 probeTo = bot.transform.position + Vector3.up * 0.72f;
                if (flatSq > 0.36f && Physics.Linecast(probeFrom, probeTo, WALL_CHECK_MASK, QueryTriggerInteraction.Ignore))
                    continue;

                bot.TriggerTrumpoDizzy(DIZZY_DURATION);
                hitAny = true;
                if (_hitOnce.Add(bot))
                    hitNew = true;
            }

            if (hitNew)
                PlaytestHitmarker.Trigger(TereVFXFactory.ColDizzyGold, false);

            if (hitAny && _chimeCooldown <= 0f)
            {
                _chimeCooldown = 0.68f;
                TereAudioSynth.PlayTrumpoDizzyChime(_centerPos + Vector3.up * 0.5f);
            }
        }

        private void OnDestroy()
        {
            if (_mats == null) return;
            for (int i = 0; i < _mats.Length; i++)
                if (_mats[i] != null) Destroy(_mats[i]);
        }
    }

    /// <summary>
    /// Brief expanding dreamy pop burst for Goma Pitikan hits!
    /// </summary>
    public class TereGomaPopRunner : MonoBehaviour
    {
        private Transform _meshTr;
        private Material[] _mats;
        private float[] _baseAlphas;
        private Light _light;
        private float _targetScale = 1.2f;
        private float _duration = 0.45f;
        private float _elapsed;

        public void Init(Transform meshTr, Material[] mats, Light light, float targetScale, float duration)
        {
            _meshTr = meshTr;
            _mats = mats;
            _light = light;
            _targetScale = Mathf.Max(0.35f, targetScale);
            _duration = Mathf.Max(0.20f, duration);

            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                    _baseAlphas[i] = (_mats[i] != null && _mats[i].HasProperty("_Alpha"))
                        ? _mats[i].GetFloat("_Alpha") : 0.94f;
            }
            if (_meshTr != null) _meshTr.localScale = Vector3.one * (0.28f * _targetScale);
        }

        private void Update()
        {
            float dt = Time.deltaTime;
            _elapsed += dt;
            float u = Mathf.Clamp01(_elapsed / _duration);
            if (u >= 1f)
            {
                Destroy(gameObject);
                return;
            }

            float env = TereVFXFactory.EvalThreeBeatEnvelope(_elapsed, _duration, _duration * 0.28f, _duration * 0.42f, out float popOver, out float flash01);

            if (_meshTr != null)
            {
                float sc = Mathf.Lerp(0.26f, 1.18f, popOver) * _targetScale;
                _meshTr.localScale = Vector3.one * sc;
                _meshTr.Rotate(0f, (310f + 160f * flash01) * dt, 0f, Space.Self);
            }

            if (_mats != null)
            {
                for (int i = 0; i < _mats.Length; i++)
                {
                    var m = _mats[i];
                    if (m != null && m.HasProperty("_Alpha"))
                        m.SetFloat("_Alpha", _baseAlphas[i] * env);
                }
            }

            if (_light != null)
                _light.intensity = (4.6f + 1.4f * flash01) * Mathf.Exp(-u * 5.6f);
        }

        private void OnDestroy()
        {
            if (_mats == null) return;
            for (int i = 0; i < _mats.Length; i++)
                if (_mats[i] != null) Destroy(_mats[i]);
        }
    }

    public class TerePreviewRingHandle : MonoBehaviour
    {
        private Material _matChalk;
        private Material _matWash;

        public void Init(Material matChalk, Material matWash)
        {
            _matChalk = matChalk;
            _matWash = matWash;
        }

        private void Update()
        {
            transform.Rotate(0f, 26f * Time.deltaTime, 0f, Space.Self);
        }

        private void OnDestroy()
        {
            if (_matChalk != null) Destroy(_matChalk);
            if (_matWash != null) Destroy(_matWash);
        }
    }

    // =========================================================================
    // 100% PROCEDURAL FILIPINO DR. KWAK-KWAK, GOMA PITIKAN & TRUMPO AUDIO SYNTH
    // =========================================================================

    public static class TereAudioSynth
    {
        private const int SR = 22050;
        private static AudioClip _clipKwakEquip;
        private static AudioClip _clipKwakToss;
        private static AudioClip _clipKwakZoneBind;
        private static AudioClip _clipGomaEquip;
        private static AudioClip _clipGomaFlick;
        private static AudioClip _clipGomaSleepHit;
        private static AudioClip _clipGomaWakePop;
        private static AudioClip _clipTrumpoEquip;
        private static AudioClip _clipTrumpoWhipSnap;
        private static AudioClip _clipTrumpoMatiningLoop;
        private static AudioClip _clipTrumpoDizzyChime;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetClips()
        {
            _clipKwakEquip = _clipKwakToss = _clipKwakZoneBind = null;
            _clipGomaEquip = _clipGomaFlick = _clipGomaSleepHit = _clipGomaWakePop = null;
            _clipTrumpoEquip = _clipTrumpoWhipSnap = _clipTrumpoMatiningLoop = _clipTrumpoDizzyChime = null;
        }

        private static AudioClip MakeClip(string name, float dur, Func<float, float> fn)
        {
            int n = Mathf.Max(64, Mathf.RoundToInt(SR * dur));
            float[] samples = new float[n];
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)SR;
                samples[i] = Mathf.Clamp(fn(t), -0.96f, 0.96f);
            }
            var clip = AudioClip.Create(name, n, 1, SR, false);
            clip.SetData(samples, 0);
            return clip;
        }

        private static float PseudoNoise(float t)
        {
            float v = Mathf.Sin(t * 21479.7f) * 43758.5453f;
            return (v - Mathf.Floor(v)) * 2f - 1f;
        }

        /// <summary>
        /// Soft tie-dye cloth-knot rustle & playful elastic cinch-bind twang!
        /// </summary>
        public static void PlayKwakEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipKwakEquip == null)
            {
                _clipKwakEquip = MakeClip("TereKwakEquip", 0.42f, t =>
                {
                    // Soft folded-cotton rustle sweeps
                    float rEnv = Mathf.Sin(Mathf.Clamp01(t / 0.24f) * Mathf.PI) * (0.65f + 0.35f * Mathf.Sin(t * 2f * Mathf.PI * 16f));
                    float rustle = PseudoNoise(t) * rEnv * 0.24f;
                    // Snappy elastic cinch twang at 0.22s!
                    float tau = t - 0.22f;
                    float twang = tau >= 0f
                        ? (Mathf.Sin(tau * 2f * Mathf.PI * (340f + 120f * Mathf.Exp(-tau * 18f))) * 0.46f +
                           Mathf.Sin(tau * 2f * Mathf.PI * 690f) * 0.20f) * Mathf.Exp(-tau * 14f)
                        : 0f;
                    return rustle + twang;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipKwakEquip, 0.84f);
        }

        /// <summary>
        /// Buoyant cloth-orb toss swoosh + cheeky wrist flick!
        /// </summary>
        public static void PlayKwakToss(AudioSource src)
        {
            if (src == null) return;
            if (_clipKwakToss == null)
            {
                _clipKwakToss = MakeClip("TereKwakToss", 0.34f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.34f);
                    float env = Mathf.Sin(u * Mathf.PI) * Mathf.Exp(-u * 1.4f);
                    float f = Mathf.Lerp(260f, 680f, Mathf.Pow(u, 0.65f));
                    float whoosh = (Mathf.Sin(t * 2f * Mathf.PI * f) * 0.32f + PseudoNoise(t) * 0.28f) * env;
                    return whoosh;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipKwakToss, 0.86f);
        }

        /// <summary>
        /// Elastic woven tie-dye bind twang chord when Dr. Kwak-Kwak's knot zone blooms & tethers!
        /// </summary>
        public static void PlayKwakZoneBind(Vector3 pos)
        {
            if (_clipKwakZoneBind == null)
            {
                _clipKwakZoneBind = MakeClip("TereKwakZoneBind", 0.56f, t =>
                {
                    // Elastic rubber-cord knot cinch twang + warm woven triad bloom!
                    float fBase = 240f + 220f * Mathf.Exp(-t * 14f);
                    float twang = Mathf.Sin(t * 2f * Mathf.PI * fBase) * Mathf.Exp(-t * 7.5f) * 0.46f;
                    float clothPop = PseudoNoise(t) * Mathf.Exp(-t * 34f) * 0.34f;
                    float c1 = Mathf.Sin(t * 2f * Mathf.PI * 523.25f) * Mathf.Exp(-t * 6.5f) * 0.24f;
                    float c2 = t >= 0.05f ? Mathf.Sin((t - 0.05f) * 2f * Mathf.PI * 659.25f) * Mathf.Exp(-(t - 0.05f) * 6.0f) * 0.24f : 0f;
                    float c3 = t >= 0.10f ? Mathf.Sin((t - 0.10f) * 2f * Mathf.PI * 783.99f) * Mathf.Exp(-(t - 0.10f) * 5.8f) * 0.26f : 0f;
                    return twang + clothPop + c1 + c2 + c3;
                });
            }
            AudioSource.PlayClipAtPoint(_clipKwakZoneBind, pos, 0.94f);
        }

        /// <summary>
        /// Crisp Filipino goma rubber-band stretch creak & finger-gun tension hook!
        /// </summary>
        public static void PlayGomaEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipGomaEquip == null)
            {
                _clipGomaEquip = MakeClip("TereGomaEquip", 0.36f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.36f);
                    float env = Mathf.Sin(u * Mathf.PI);
                    // Rising taut rubber stretch pitch + micro-creak modulation
                    float f = Mathf.Lerp(210f, 540f, u * u);
                    float creak = 0.65f + 0.35f * Mathf.Sin(t * 2f * Mathf.PI * 38f);
                    float stretch = (Mathf.Sin(t * 2f * Mathf.PI * f) * 0.34f +
                                     Mathf.Sin(t * 2f * Mathf.PI * (f * 2.04f)) * 0.16f) * creak * env;
                    float hook = t >= 0.24f ? PseudoNoise(t) * Mathf.Exp(-(t - 0.24f) * 55f) * 0.28f : 0f;
                    return stretch + hook;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipGomaEquip, 0.84f);
        }

        /// <summary>
        /// Iconic snappy Filipino "PTIK-TWANG!" rubber-band finger-gun flick release!
        /// </summary>
        public static void PlayGomaFlick(AudioSource src)
        {
            if (src == null) return;
            if (_clipGomaFlick == null)
            {
                _clipGomaFlick = MakeClip("TereGomaFlick", 0.34f, t =>
                {
                    // Sharp "PTIK!" finger-snap transient!
                    float ptik = (PseudoNoise(t) * 0.56f + Mathf.Sin(t * 2f * Mathf.PI * 1680f) * 0.38f) * Mathf.Exp(-t * 68f);
                    // Snappy pitch-bent elastic "TWANG!" resonance!
                    float tau = Mathf.Max(0f, t - 0.014f);
                    float fTwang = 420f + 560f * Mathf.Exp(-tau * 24f) + 34f * Mathf.Sin(tau * 2f * Mathf.PI * 34f);
                    float twang = (Mathf.Sin(tau * 2f * Mathf.PI * fTwang) * 0.52f +
                                   Mathf.Sin(tau * 2f * Mathf.PI * (fTwang * 1.98f)) * 0.22f) * Mathf.Exp(-tau * 13.5f);
                    return ptik + twang;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipGomaFlick, 0.92f);
        }

        /// <summary>
        /// Dreamy descending xylophone lullaby chime (G5 -> E5 -> C5 -> G4) on Goma sleep hit!
        /// </summary>
        public static void PlayGomaSleepHit(Vector3 pos)
        {
            if (_clipGomaSleepHit == null)
            {
                float[] notes = { 783.99f, 659.25f, 523.25f, 392.00f }; // G5 -> E5 -> C5 -> G4 lullaby!
                float[] starts = { 0.00f, 0.11f, 0.22f, 0.34f };
                _clipGomaSleepHit = MakeClip("TereGomaSleepHit", 0.78f, t =>
                {
                    float acc = 0f;
                    for (int k = 0; k < notes.Length; k++)
                    {
                        float dt = t - starts[k];
                        if (dt >= 0f)
                        {
                            float f = notes[k];
                            float bell = (Mathf.Sin(dt * 2f * Mathf.PI * f) * 0.46f +
                                          Mathf.Sin(dt * 2f * Mathf.PI * (f * 2.0f)) * 0.16f * Mathf.Exp(-dt * 12f) +
                                          Mathf.Sin(dt * 2f * Mathf.PI * (f * 3.0f)) * 0.08f * Mathf.Exp(-dt * 22f))
                                         * Mathf.Exp(-dt * 6.2f) * Mathf.Clamp01(dt / 0.008f);
                            acc += bell * (k == 3 ? 0.92f : 0.78f);
                        }
                    }
                    // Tiny soft rubber bop at t=0
                    float bop = Mathf.Sin(t * 2f * Mathf.PI * 290f) * Mathf.Exp(-t * 36f) * 0.28f;
                    return acc + bop;
                });
            }
            AudioSource.PlayClipAtPoint(_clipGomaSleepHit, pos, 0.96f);
        }

        /// <summary>
        /// Crisp bubbly wake-up "POP!" chime when a sleeping enemy takes damage and wakes early!
        /// </summary>
        public static void PlayGomaWakePop(Vector3 pos)
        {
            if (_clipGomaWakePop == null)
            {
                _clipGomaWakePop = MakeClip("TereGomaWakePop", 0.24f, t =>
                {
                    float fPop = Mathf.Lerp(360f, 1180f, Mathf.Clamp01(t / 0.08f));
                    float pop = Mathf.Sin(t * 2f * Mathf.PI * fPop) * Mathf.Exp(-t * 26f) * 0.54f;
                    float tau = t - 0.055f;
                    float ping = tau >= 0f
                        ? Mathf.Sin(tau * 2f * Mathf.PI * 1318.5f) * Mathf.Exp(-tau * 16f) * 0.36f
                        : 0f;
                    return pop + ping;
                });
            }
            AudioSource.PlayClipAtPoint(_clipGomaWakePop, pos, 0.92f);
        }

        /// <summary>
        /// Wooden Trumpo abaca string wind-up whir + retro metallic tansan bottle-cap clink!
        /// </summary>
        public static void PlayTrumpoEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipTrumpoEquip == null)
            {
                _clipTrumpoEquip = MakeClip("TereTrumpoEquip", 0.48f, t =>
                {
                    // Tight circling hemp cord wind-up whir around lathe-turned wood
                    float wEnv = Mathf.Sin(Mathf.Clamp01(t / 0.34f) * Mathf.PI);
                    float pulse = 0.55f + 0.45f * Mathf.Sin(t * 2f * Mathf.PI * 19f);
                    float wind = (PseudoNoise(t) * 0.24f + Mathf.Sin(t * 2f * Mathf.PI * (340f + 140f * t)) * 0.24f) * pulse * wEnv;
                    // Metallic scalloped tansan cap slip-clink at 0.32s!
                    float tau = t - 0.32f;
                    float clink = tau >= 0f
                        ? (Mathf.Sin(tau * 2f * Mathf.PI * 2460f) * 0.36f +
                           Mathf.Sin(tau * 2f * Mathf.PI * 3890f) * 0.22f) * Mathf.Exp(-tau * 24f)
                        : 0f;
                    return wind + clink;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipTrumpoEquip, 0.86f);
        }

        /// <summary>
        /// Iconic Filipino Trumpo whip-throw crack + sharp string snap-back "ZING!" + wood-nail touchdown!
        /// </summary>
        public static void PlayTrumpoWhipSnap(AudioSource src)
        {
            if (src == null) return;
            if (_clipTrumpoWhipSnap == null)
            {
                _clipTrumpoWhipSnap = MakeClip("TereTrumpoWhipSnap", 0.56f, t =>
                {
                    // Diagonal whip swoosh (0.00..0.14s)
                    float whipEnv = Mathf.Sin(Mathf.Clamp01(t / 0.14f) * Mathf.PI);
                    float whip = (PseudoNoise(t) * 0.38f + Mathf.Sin(t * 2f * Mathf.PI * Mathf.Lerp(540f, 180f, t / 0.14f)) * 0.28f) * whipEnv;
                    // Sharp string snap-back ZING! at 0.12s!
                    float tSnap = t - 0.12f;
                    float snap = tSnap >= 0f
                        ? (PseudoNoise(t) * 0.52f * Mathf.Exp(-tSnap * 52f) +
                           Mathf.Sin(tSnap * 2f * Mathf.PI * Mathf.Lerp(520f, 1420f, Mathf.Clamp01(tSnap / 0.18f))) * Mathf.Exp(-tSnap * 11f) * 0.44f)
                        : 0f;
                    // Crisp wooden top & steel nail click hitting street at 0.10s!
                    float tHit = t - 0.10f;
                    float click = tHit >= 0f
                        ? (Mathf.Sin(tHit * 2f * Mathf.PI * 980f) * 0.38f + Mathf.Sin(tHit * 2f * Mathf.PI * 2240f) * 0.22f) * Mathf.Exp(-tHit * 38f)
                        : 0f;
                    return whip + snap + click;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipTrumpoWhipSnap, 0.94f);
        }

        /// <summary>
        /// Hypnotic seamless looping spinning-top *matining* wooden hum drone!
        /// </summary>
        public static AudioClip GetTrumpoMatiningLoopClip()
        {
            if (_clipTrumpoMatiningLoop == null)
            {
                // Exact integer cycle counts across 1.00s for 100% click-free seamless loop!
                _clipTrumpoMatiningLoop = MakeClip("TereTrumpoMatiningLoop", 1.0f, t =>
                {
                    float mod = 0.80f + 0.20f * Mathf.Sin(t * 2f * Mathf.PI * 6f);
                    float woodHum = Mathf.Sin(t * 2f * Mathf.PI * 196f) * 0.28f
                                  + Mathf.Sin(t * 2f * Mathf.PI * 392f) * 0.18f
                                  + Mathf.Sin(t * 2f * Mathf.PI * 588f) * 0.09f;
                    float airWhir = Mathf.Sin(t * 2f * Mathf.PI * 28f) * 0.06f + PseudoNoise(t) * 0.04f;
                    return (woodHum + airWhir) * mod;
                });
            }
            return _clipTrumpoMatiningLoop;
        }

        /// <summary>
        /// Playful wobbling cartoon dizzy swirl vibrato tone!
        /// </summary>
        public static void PlayTrumpoDizzyChime(Vector3 pos)
        {
            if (_clipTrumpoDizzyChime == null)
            {
                _clipTrumpoDizzyChime = MakeClip("TereTrumpoDizzyChime", 0.44f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.44f);
                    float env = Mathf.Clamp01(t / 0.02f) * Mathf.Exp(-u * 2.4f);
                    float wobFreq = 680f + 165f * Mathf.Sin(t * 2f * Mathf.PI * 13.5f) - 120f * u;
                    float tone = Mathf.Sin(t * 2f * Mathf.PI * wobFreq) * 0.40f
                               + Mathf.Sin(t * 2f * Mathf.PI * (wobFreq * 1.5f)) * 0.18f;
                    return tone * env;
                });
            }
            AudioSource.PlayClipAtPoint(_clipTrumpoDizzyChime, pos, 0.86f);
        }
    }
}
