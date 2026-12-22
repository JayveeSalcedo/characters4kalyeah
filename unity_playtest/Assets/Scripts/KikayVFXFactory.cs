using System;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kalyeah.Playtest
{
    /// <summary>
    /// 1:1 Blender-Faithful Authentic Filipino Street-Craft Props & Organic VFX Factory for Hero #5: C07_Kikay
    /// (Seeker — Pogs Flash, Eroplanong Papel Scout, Chinese Garter Tripwire)!
    /// Loads all 4 watertight hero props (SM_Prop_HoloPog, SM_Prop_KikayPaperPlane, SM_Prop_ChineseGarterLink,
    /// SM_Prop_GarterPeg) and all 4 organic VFX meshes (SM_FX_Kikay_PogFlashBurst, SM_FX_Kikay_PlaneScoutWave,
    /// SM_FX_Kikay_GarterSnapRing, SM_FX_Kikay_GroundPreviewRing) from Resources/KikayVFX/, mapping all 17
    /// Blender submesh material slots accurately by exact material name so ZERO grey fallback materials exist.
    /// Wraps every Blender FBX inside an identity Y-up pivot (InstantiateWrapped) preserving Blender's -90 deg X
    /// axis conversion cleanly.
    /// </summary>
    public static class KikayVFXFactory
    {
        // Authentic 1990s Filipino Street-Craft & Seeker Palette calibrated 1:1 to build_kikay_props_vfx.py for sunlit BRANCH!
        public static readonly Color ColPogCardboard  = new Color(0.745f, 0.575f, 0.385f, 1.00f); // warm tan laminated pog rim
        public static readonly Color ColPogGold       = new Color(0.990f, 0.790f, 0.240f, 1.00f); // gleaming embossed pog star gold
        public static readonly Color ColHoloCyan      = new Color(0.260f, 0.915f, 0.975f, 1.00f); // prismatic pastel cyan foil
        public static readonly Color ColHoloMagenta   = new Color(0.965f, 0.280f, 0.695f, 1.00f); // prismatic rose-magenta foil
        public static readonly Color ColHoloGold      = new Color(1.000f, 0.825f, 0.285f, 1.00f); // prismatic champagne-gold foil
        public static readonly Color ColHoloLilac     = new Color(0.680f, 0.440f, 0.985f, 1.00f); // prismatic lavender foil

        public static readonly Color ColPaperWhite    = new Color(0.975f, 0.968f, 0.948f, 1.00f); // crisp Filipino pad paper
        public static readonly Color ColRibbonMagenta = new Color(0.845f, 0.110f, 0.355f, 1.00f); // Kikay berry-crimson satin ribbon
        public static readonly Color ColRibbonPinkHi  = new Color(0.980f, 0.340f, 0.580f, 1.00f); // satin berry-rose highlight
        public static readonly Color ColRibbonGold    = new Color(0.970f, 0.685f, 0.145f, 1.00f); // warm golden-champagne satin streamer

        public static readonly Color ColPegWood       = new Color(0.835f, 0.615f, 0.380f, 1.00f); // sunlit honey-birch craft wood
        public static readonly Color ColTapePink      = new Color(0.975f, 0.540f, 0.730f, 1.00f); // pastel bubblegum-pink masking tape
        public static readonly Color ColBrassGold     = new Color(0.955f, 0.710f, 0.215f, 1.00f); // polished brass peg eyelet ring

        public static readonly Color ColFlashPearl    = new Color(1.000f, 0.980f, 0.945f, 1.00f); // luminous pearl-white core flash
        public static readonly Color ColFlashGold     = new Color(1.000f, 0.815f, 0.320f, 1.00f); // warm champagne-gold lens flare
        public static readonly Color ColChalkMagenta  = new Color(0.880f, 0.140f, 0.455f, 1.00f); // vivid rose-magenta Manila street chalk
        public static readonly Color ColChalkRoseGold = new Color(0.990f, 0.440f, 0.600f, 1.00f); // luminous rose-gold chalk core
        public static readonly Color ColChalkBlush    = new Color(1.000f, 0.765f, 0.845f, 1.00f); // sunlit pink-cream chalk edge
        public static readonly Color ColGossipPeach   = new Color(0.975f, 0.445f, 0.635f, 1.00f); // sunlit rose-peach gossip breeze
        public static readonly Color ColGossipGold    = new Color(1.000f, 0.810f, 0.380f, 1.00f); // champagne-gold breeze crest
        public static readonly Color ColPuffRose      = new Color(0.935f, 0.695f, 0.740f, 1.00f); // pastel rose-tan street dust underside
        public static readonly Color ColPuffCream     = new Color(0.996f, 0.935f, 0.895f, 1.00f); // sunlit blush-cream dust puff crown

        // Native Blender VFX outer radii & prop unit lengths (metres, matching build_kikay_props_vfx.py)
        public const float NATIVE_FLASH_RADIUS   = 1.50f;
        public const float NATIVE_SCOUT_RADIUS   = 2.00f;
        public const float NATIVE_SNAP_RADIUS    = 1.20f;
        public const float NATIVE_PREVIEW_RADIUS = 2.00f;
        public const float NATIVE_GARTER_LEN     = 1.00f;
        public const float GARTER_WIRE_HEIGHT    = 0.48f; // Authentic shin/knee tripwire height!

        // Cached FBX prefabs
        private static GameObject _prefabHoloPog;
        private static GameObject _prefabPaperPlane;
        private static GameObject _prefabGarterLink;
        private static GameObject _prefabGarterPeg;
        private static GameObject _prefabPogFlashBurst;
        private static GameObject _prefabPlaneScoutWave;
        private static GameObject _prefabGarterSnapRing;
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

        // Cached shared opaque hero-prop materials (zero grey fallback across all 17 slots!)
        private static Material _matPogCardboardEdge;
        private static Material _matPogHoloFoil;
        private static Material _matPogEmblemGold;
        private static Material _matPaperPadSheet;
        private static Material _matRibbonMagenta;
        private static Material _matRibbonGold;
        private static Material _matGarterRubberChain;
        private static Material _matPegWood;
        private static Material _matPegTapePink;
        private static Material _matPegRingGold;
        private static Material _matWingtipTrail;

        private static bool _loaded;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStaticsOnPlay()
        {
            _loaded = false;
            _prefabHoloPog = null;
            _prefabPaperPlane = null;
            _prefabGarterLink = null;
            _prefabGarterPeg = null;
            _prefabPogFlashBurst = null;
            _prefabPlaneScoutWave = null;
            _prefabGarterSnapRing = null;
            _prefabGroundPreviewRing = null;

            _matPogCardboardEdge = null;
            _matPogHoloFoil = null;
            _matPogEmblemGold = null;
            _matPaperPadSheet = null;
            _matRibbonMagenta = null;
            _matRibbonGold = null;
            _matGarterRubberChain = null;
            _matPegWood = null;
            _matPegTapePink = null;
            _matPegRingGold = null;
            _matWingtipTrail = null;
        }

        public static void EnsureLoaded()
        {
            if (_loaded && _matPogHoloFoil != null) return;
            _loaded = true;

            _prefabHoloPog           = Resources.Load<GameObject>("KikayVFX/SM_Prop_HoloPog");
            _prefabPaperPlane        = Resources.Load<GameObject>("KikayVFX/SM_Prop_KikayPaperPlane");
            _prefabGarterLink        = Resources.Load<GameObject>("KikayVFX/SM_Prop_ChineseGarterLink");
            _prefabGarterPeg         = Resources.Load<GameObject>("KikayVFX/SM_Prop_GarterPeg");
            _prefabPogFlashBurst     = Resources.Load<GameObject>("KikayVFX/SM_FX_Kikay_PogFlashBurst");
            _prefabPlaneScoutWave    = Resources.Load<GameObject>("KikayVFX/SM_FX_Kikay_PlaneScoutWave");
            _prefabGarterSnapRing    = Resources.Load<GameObject>("KikayVFX/SM_FX_Kikay_GarterSnapRing");
            _prefabGroundPreviewRing = Resources.Load<GameObject>("KikayVFX/SM_FX_Kikay_GroundPreviewRing");

            _shToonChar       = Shader.Find("KALYEAH/ToonCharacterURP");
            _shUrpLit         = Shader.Find("Universal Render Pipeline/Lit");
            _shChalkStroke    = Shader.Find("KALYEAH/NardaChalkStrokeURP");
            _shMistAura       = Shader.Find("KALYEAH/JumongNaturalMistAuraURP");
            _shCelVfx         = Shader.Find("KALYEAH/NardaCelVFXURP");
            _shFluffyCloud    = Shader.Find("KALYEAH/NardaV5FluffyCloudURP");
            _shParticlesUnlit = Shader.Find("Universal Render Pipeline/Particles/Unlit");
            _shSpritesDefault = Shader.Find("Sprites/Default");
            _shUnlitFallback  = Shader.Find("Universal Render Pipeline/Unlit") ?? _shSpritesDefault;

            // --- Hero Prop 1: SM_Prop_HoloPog (PogCardboardEdge, PogHoloFoil, PogEmblemGold) ---
            _matPogCardboardEdge = CreateToonSolidMat(
                "MAT_Prop_Kikay_PogCardboardEdge",
                baseCol: ColPogCardboard,
                shadowTint: new Color(0.46f, 0.32f, 0.18f, 1f),
                rimCol: ColFlashPearl,
                emissionCol: Color.black,
                metallic: 0f, smoothness: 0.24f, specStrength: 0.28f, rimStrength: 0.36f,
                outlineWidth: 0.0008f, outlineCol: new Color(0.28f, 0.18f, 0.09f, 1f));

            // Rainbow holographic foil baked into Blender `Col` vertex colors!
            _matPogHoloFoil = CreateVertexColorPropMat(
                "MAT_Prop_Kikay_PogHoloFoil",
                fallbackCol: ColHoloCyan,
                coreTint: new Color(0.96f, 0.96f, 1.00f, 1f),
                midTint:  new Color(1.12f, 1.08f, 1.15f, 1f),
                rimTint:  new Color(1.30f, 1.24f, 1.10f, 1f),
                coreInt: 1.18f, midInt: 1.42f, rimInt: 1.82f);

            _matPogEmblemGold = CreateToonSolidMat(
                "MAT_Prop_Kikay_PogEmblemGold",
                baseCol: ColPogGold,
                shadowTint: new Color(0.62f, 0.38f, 0.08f, 1f),
                rimCol: ColFlashPearl,
                emissionCol: new Color(0.24f, 0.15f, 0.02f, 1f),
                metallic: 0.82f, smoothness: 0.86f, specStrength: 1.48f, rimStrength: 0.84f,
                outlineWidth: 0.0007f, outlineCol: new Color(0.36f, 0.20f, 0.04f, 1f));

            // --- Hero Prop 2: SM_Prop_KikayPaperPlane (PaperPadSheet, RibbonMagenta, RibbonGold) ---
            // White Filipino pad paper + light-blue ruled lines + pink margin baked into `Col`!
            _matPaperPadSheet = CreateVertexColorPropMat(
                "MAT_Prop_Kikay_PaperPadSheet",
                fallbackCol: ColPaperWhite,
                coreTint: new Color(0.96f, 0.96f, 0.97f, 1f),
                midTint:  new Color(1.03f, 1.03f, 1.04f, 1f),
                rimTint:  new Color(1.12f, 1.10f, 1.06f, 1f),
                coreInt: 1.04f, midInt: 1.12f, rimInt: 1.26f);

            _matRibbonMagenta = CreateToonSolidMat(
                "MAT_Prop_Kikay_RibbonMagenta",
                baseCol: ColRibbonMagenta,
                shadowTint: new Color(0.45f, 0.04f, 0.18f, 1f),
                rimCol: ColRibbonPinkHi,
                emissionCol: new Color(0.10f, 0.01f, 0.04f, 1f),
                metallic: 0.05f, smoothness: 0.68f, specStrength: 0.92f, rimStrength: 0.72f,
                outlineWidth: 0.0009f, outlineCol: new Color(0.30f, 0.02f, 0.12f, 1f));

            _matRibbonGold = CreateToonSolidMat(
                "MAT_Prop_Kikay_RibbonGold",
                baseCol: ColRibbonGold,
                shadowTint: new Color(0.58f, 0.34f, 0.04f, 1f),
                rimCol: ColFlashPearl,
                emissionCol: new Color(0.16f, 0.09f, 0.01f, 1f),
                metallic: 0.45f, smoothness: 0.74f, specStrength: 1.12f, rimStrength: 0.76f,
                outlineWidth: 0.0009f, outlineCol: new Color(0.36f, 0.18f, 0.02f, 1f));

            // --- Hero Prop 3: SM_Prop_ChineseGarterLink (GarterRubberChain — vivid 6-color rainbow Col!) ---
            _matGarterRubberChain = CreateVertexColorPropMat(
                "MAT_Prop_Kikay_GarterRubberChain",
                fallbackCol: ColChalkMagenta,
                coreTint: new Color(0.96f, 0.95f, 0.95f, 1f),
                midTint:  new Color(1.08f, 1.06f, 1.05f, 1f),
                rimTint:  new Color(1.24f, 1.20f, 1.14f, 1f),
                coreInt: 1.12f, midInt: 1.26f, rimInt: 1.54f);

            // --- Hero Prop 4: SM_Prop_GarterPeg (PegWood, PegTapePink, RibbonMagenta, PegRingGold) ---
            _matPegWood = CreateVertexColorPropMat(
                "MAT_Prop_Kikay_PegWood",
                fallbackCol: ColPegWood,
                coreTint: new Color(0.96f, 0.93f, 0.90f, 1f),
                midTint:  new Color(1.06f, 1.03f, 0.98f, 1f),
                rimTint:  new Color(1.18f, 1.13f, 1.04f, 1f),
                coreInt: 1.08f, midInt: 1.18f, rimInt: 1.38f);

            _matPegTapePink = CreateVertexColorPropMat(
                "MAT_Prop_Kikay_PegTapePink",
                fallbackCol: ColTapePink,
                coreTint: new Color(0.98f, 0.94f, 0.96f, 1f),
                midTint:  new Color(1.06f, 1.02f, 1.04f, 1f),
                rimTint:  new Color(1.16f, 1.12f, 1.14f, 1f),
                coreInt: 1.08f, midInt: 1.18f, rimInt: 1.36f);

            _matPegRingGold = CreateToonSolidMat(
                "MAT_Prop_Kikay_PegRingGold",
                baseCol: ColBrassGold,
                shadowTint: new Color(0.54f, 0.34f, 0.06f, 1f),
                rimCol: ColFlashPearl,
                emissionCol: new Color(0.18f, 0.11f, 0.02f, 1f),
                metallic: 0.80f, smoothness: 0.84f, specStrength: 1.42f, rimStrength: 0.80f,
                outlineWidth: 0.0009f, outlineCol: new Color(0.30f, 0.18f, 0.04f, 1f));

            _matWingtipTrail = new Material(_shSpritesDefault ?? _shUnlitFallback) { name = "MAT_Kikay_PlaneWingtipTrail" };
            if (_matWingtipTrail.HasProperty("_Color")) _matWingtipTrail.SetColor("_Color", Color.white);
            if (_matWingtipTrail.HasProperty("_BaseColor")) _matWingtipTrail.SetColor("_BaseColor", Color.white);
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
        // MATERIAL BUILDERS (ALL 17 KIKAY SLOTS — ZERO GREY FALLBACKS!)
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
        /// Opaque vertex-colored hero prop material via NardaCelVFXURP Mode 0 (multiplies Blender `Col` vertex colors
        /// with a crisp sunlit 3-stop Fresnel ramp, ZWrite On, RenderQueue Geometry+5) with clean URP fallback!
        /// </summary>
        private static Material CreateVertexColorPropMat(
            string matName, Color fallbackCol,
            Color coreTint, Color midTint, Color rimTint,
            float coreInt = 1.10f, float midInt = 1.24f, float rimInt = 1.48f,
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
                m.SetFloat("_FresnelPower", 1.12f);
                m.SetFloat("_Alpha", 1.0f);
                m.SetFloat("_Cull", 2f);
                m.SetFloat("_ZWrite", 1f);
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
                if (p.HasProperty("_Surface")) p.SetFloat("_Surface", 0f);
                if (p.HasProperty("_ZWrite")) p.SetFloat("_ZWrite", 1f);
                if (p.HasProperty("_Cull")) p.SetFloat("_Cull", 2f);
                if (p.HasProperty("_BaseColor")) p.SetColor("_BaseColor", Color.white);
                p.DisableKeyword("_SURFACE_TYPE_TRANSPARENT");
                p.renderQueue = (int)RenderQueue.Geometry;
                return p;
            }
            return CreateToonSolidMat(
                matName, fallbackCol, fallbackCol * 0.55f, ColFlashPearl, Color.black,
                0f, 0.35f, 0.40f, 0.42f, 0.0010f, fallbackCol * 0.28f);
        }

        public static Material CreateChalkRoseMat(string matName, Color chalkCore, Color edgeCol, float strength = 1.56f, float alpha = 0.96f)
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

        public static Material CreateFlashCoreMistMat(string matName, float strength = 2.15f, float alpha = 0.92f)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 5f); // Soft Fresnel-feathered radiant orb (ZERO hard sphere edge!)
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", ColFlashPearl);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", ColFlashGold);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 4.0f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", 1.25f);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(ColFlashPearl.r, ColFlashPearl.g, ColFlashPearl.b, alpha));
            return m;
        }

        public static Material CreatePrismHaloRingMat(string matName, float strength = 1.95f, float alpha = 0.90f)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 3f); // Silky tapered lens-flare prism shimmer band
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", ColHoloMagenta);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", ColHoloCyan);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 4.4f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", 1.75f);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(ColHoloCyan.r, ColHoloCyan.g, ColHoloCyan.b, alpha));
            return m;
        }

        public static Material CreateSoftSparkleDiscMat(string matName, float strength = 2.05f, float alpha = 0.94f)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 1f); // Soft radial bokeh disc (centered UV 0.5 -> alpha 0 at perimeter!)
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", ColFlashPearl);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", ColHoloGold);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 3.2f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", 1.15f);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(ColFlashPearl.r, ColFlashPearl.g, ColFlashPearl.b, alpha));
            return m;
        }

        public static Material CreateGossipMistBandMat(string matName, float strength = 1.62f, float alpha = 0.88f)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 3f); // Breezy U/V tapered sunlit gossip mist wave
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", ColGossipPeach);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", ColGossipGold);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 4.6f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", 1.65f);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(ColGossipPeach.r, ColGossipPeach.g, ColGossipPeach.b, alpha));
            return m;
        }

        public static Material CreateSoftDustPuffMat(string matName, float strength = 1.22f, float alpha = 0.88f)
        {
            EnsureLoaded();
            if (_shFluffyCloud != null)
            {
                var m = new Material(_shFluffyCloud) { name = matName };
                m.SetColor("_LeftMintColor",   ColPuffRose);
                m.SetColor("_MidSeafoamColor", ColChalkBlush);
                m.SetColor("_CrownCreamColor", ColPuffCream);
                m.SetColor("_RightGoldColor",  ColGossipGold);
                m.SetColor("_ShadowTint",      new Color(0.84f, 0.54f, 0.62f, 1f));
                m.SetFloat("_Strength",        strength);
                m.SetFloat("_Alpha",           alpha);
                m.SetFloat("_FeatherPow",      1.38f);
                m.SetFloat("_ScrollSpeed",     0.82f);
                m.SetFloat("_PulseAmp",        0.022f);
                m.SetFloat("_GradBias",        0.04f);
                m.SetFloat("_IsWindow",        0f);
                return m;
            }
            var fb = new Material(_shMistAura ?? _shParticlesUnlit ?? _shUnlitFallback) { name = matName };
            if (fb.HasProperty("_VfxMode"))    fb.SetFloat("_VfxMode", 4f);
            if (fb.HasProperty("_ColorA"))     fb.SetColor("_ColorA", ColPuffRose);
            if (fb.HasProperty("_ColorB"))     fb.SetColor("_ColorB", ColPuffCream);
            if (fb.HasProperty("_Strength"))   fb.SetFloat("_Strength", strength);
            if (fb.HasProperty("_Alpha"))      fb.SetFloat("_Alpha", alpha);
            if (fb.HasProperty("_NoiseScale")) fb.SetFloat("_NoiseScale", 4.6f);
            if (fb.HasProperty("_DriftSpeed")) fb.SetFloat("_DriftSpeed", 0.90f);
            if (fb.HasProperty("_BaseColor"))  fb.SetColor("_BaseColor", new Color(ColPuffCream.r, ColPuffCream.g, ColPuffCream.b, alpha));
            return fb;
        }

        public static Material CreatePreviewWashMat(string matName, Color innerCol, Color outerCol, float strength = 1.26f, float alpha = 0.28f)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 1f); // Seamless filled radial sunlit rose-gold ground wash
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", innerCol);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", outerCol);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 3.6f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", 0.50f);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(innerCol.r, innerCol.g, innerCol.b, alpha));
            return m;
        }

        public static Material CreateGarterGhostMat(string matName, bool isAccent = false)
        {
            EnsureLoaded();
            var m = new Material(_shCelVfx ?? _shUnlitFallback) { name = matName };
            Color core = isAccent ? ColHoloGold : ColChalkRoseGold;
            Color mid  = isAccent ? ColFlashPearl : ColTapePink;
            Color rim  = ColFlashPearl;
            float alpha = isAccent ? 0.68f : 0.48f;
            if (m.HasProperty("_ShaderMode"))   m.SetFloat("_ShaderMode", 0f);
            if (m.HasProperty("_Color"))        m.SetColor("_Color", core);
            if (m.HasProperty("_MidColor"))     m.SetColor("_MidColor", mid);
            if (m.HasProperty("_RimColor"))     m.SetColor("_RimColor", rim);
            if (m.HasProperty("_Intensity"))    m.SetFloat("_Intensity", 1.15f);
            if (m.HasProperty("_MidIntensity")) m.SetFloat("_MidIntensity", 1.48f);
            if (m.HasProperty("_RimIntensity")) m.SetFloat("_RimIntensity", 2.15f);
            if (m.HasProperty("_MidPos"))       m.SetFloat("_MidPos", 0.48f);
            if (m.HasProperty("_FresnelPower")) m.SetFloat("_FresnelPower", 1.20f);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_Cull"))         m.SetFloat("_Cull", 0f);
            if (m.HasProperty("_ZWrite"))       m.SetFloat("_ZWrite", 0f);
            if (m.HasProperty("_SrcBlend"))     m.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
            if (m.HasProperty("_DstBlend"))     m.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(core.r, core.g, core.b, alpha));
            return m;
        }

        public static Material CreateArcPreviewLineMat()
        {
            EnsureLoaded();
            var m = new Material(_shSpritesDefault ?? _shUnlitFallback) { name = "MAT_Kikay_ArcPreviewLine" };
            if (m.HasProperty("_Color")) m.SetColor("_Color", Color.white);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", Color.white);
            return m;
        }

        // =====================================================================
        // HERO PROPS: HOLO POG, KIKAY PAPER PLANE, GARTER LINK, GARTER PEG
        // =====================================================================

        /// <summary>
        /// Spawns Kikay's rare 90s Filipino holographic pog disc (SM_Prop_HoloPog) with all 3 submesh slots mapped
        /// (PogCardboardEdge, PogHoloFoil vertex-colored rainbow sheen, PogEmblemGold embossed 5-point star)!
        /// </summary>
        public static GameObject SpawnHoloPog(Transform parent, float scale = 1.0f)
        {
            EnsureLoaded();
            GameObject go;
            if (_prefabHoloPog != null)
            {
                go = InstantiateWrapped("PROP_Kikay_HoloPog", _prefabHoloPog, parent);
                ApplyNamedSubmeshMaterials(go, new[]
                {
                    ("PogCardboardEdge", _matPogCardboardEdge),
                    ("PogHoloFoil",      _matPogHoloFoil),
                    ("PogEmblemGold",    _matPogEmblemGold),
                }, castShadows: true);
            }
            else
            {
                go = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                UnityEngine.Object.Destroy(go.GetComponent<Collider>());
                go.name = "PROP_Kikay_HoloPog_Fallback";
                go.transform.SetParent(parent, false);
                go.transform.localScale = new Vector3(0.075f, 0.004f, 0.075f);
                go.GetComponent<Renderer>().sharedMaterial = _matPogHoloFoil;
            }
            go.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);
            return go;
        }

        /// <summary>
        /// Spawns Kikay's ribbon-trimmed Filipino school-pad Eroplanong Papel (SM_Prop_KikayPaperPlane)
        /// oriented with pointed nose strictly along Unity +Z forward, wings along X, upright +Y, and
        /// live fluttering magenta/gold satin streamers (KikayPlaneRibbonWave) trailing behind along -Z!
        /// </summary>
        public static GameObject SpawnKikayPaperPlane(Transform parent, float scale = 1.0f, bool inFlight = false)
        {
            EnsureLoaded();
            var root = new GameObject("PROP_Kikay_PaperPlane");
            root.transform.SetParent(parent, false);
            root.transform.localPosition = Vector3.zero;
            root.transform.localRotation = Quaternion.identity;
            root.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);

            if (_prefabPaperPlane != null)
            {
                // Blender SM_Prop_KikayPaperPlane builds nose at +Y -> FBX maps +Y to Unity -Z; Y+180 deg aligns nose to +Z!
                var innerWrap = InstantiateWrapped("SM_Prop_KikayPaperPlane_Aligned", _prefabPaperPlane, root.transform);
                innerWrap.transform.localRotation = Quaternion.Euler(0f, 180f, 0f);
                ApplyNamedSubmeshMaterials(innerWrap, new[]
                {
                    ("PaperPadSheet", _matPaperPadSheet),
                    ("RibbonMagenta", _matRibbonMagenta),
                    ("RibbonGold",    _matRibbonGold),
                }, castShadows: true);

                var wave = root.AddComponent<KikayPlaneRibbonWave>();
                wave.Init(root.transform, inFlight);
            }
            else
            {
                var fb = GameObject.CreatePrimitive(PrimitiveType.Cube);
                UnityEngine.Object.Destroy(fb.GetComponent<Collider>());
                fb.name = "PROP_Kikay_PaperPlane_Fallback";
                fb.transform.SetParent(root.transform, false);
                fb.transform.localScale = new Vector3(0.21f, 0.045f, 0.28f);
                fb.GetComponent<Renderer>().sharedMaterial = _matPaperPadSheet;
            }
            return root;
        }

        /// <summary>
        /// Attaches twin airy rose-gold wingtip aerodynamic trails onto a flying Paper Plane Scout
        /// (Valorant negative-space clarity — slender 2.2cm tapered trails with crisp 0.22s dissolve!).
        /// </summary>
        public static void AttachPlaneWingtipTrails(Transform planeRoot)
        {
            if (planeRoot == null) return;
            EnsureLoaded();

            float[] sideX = { -0.098f, 0.098f };
            for (int i = 0; i < sideX.Length; i++)
            {
                var trGo = new GameObject(i == 0 ? "FX_PlaneWingtipTrail_L" : "FX_PlaneWingtipTrail_R");
                trGo.transform.SetParent(planeRoot, false);
                trGo.transform.localPosition = new Vector3(sideX[i], 0.028f, -0.092f);

                var tr = trGo.AddComponent<TrailRenderer>();
                tr.sharedMaterial = _matWingtipTrail;
                tr.time = 0.22f;
                tr.minVertexDistance = 0.08f;
                tr.startWidth = 0.022f;
                tr.endWidth = 0.0f;
                tr.numCapVertices = 2;
                tr.shadowCastingMode = ShadowCastingMode.Off;
                tr.receiveShadows = false;

                var grad = new Gradient();
                grad.SetKeys(
                    new[]
                    {
                        new GradientColorKey(i == 0 ? ColRibbonPinkHi : ColHoloGold, 0.0f),
                        new GradientColorKey(ColChalkBlush, 1.0f),
                    },
                    new[]
                    {
                        new GradientAlphaKey(0.54f, 0.0f),
                        new GradientAlphaKey(0.00f, 1.0f),
                    });
                tr.colorGradient = grad;
            }
        }

        /// <summary>
        /// Spawns a compact accelerating holographic spin-glint anticipation halo child on a launched Pog!
        /// Builds crisp Valorant Skye/Phoenix anticipation feedback right up to the exact 1.0s flash pop.
        /// </summary>
        public static KikayPogFlightGlint SpawnPogFlightGlint(Transform parent)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Kikay_PogFlightGlint");
            root.transform.SetParent(parent, false);
            root.transform.localPosition = Vector3.zero;
            root.transform.localRotation = Quaternion.identity;

            var matCore  = CreateFlashCoreMistMat("MAT_Kikay_PogGlintCore_Live", strength: 2.25f, alpha: 0.72f);
            var matPrism = CreatePrismHaloRingMat("MAT_Kikay_PogGlintPrism_Live", strength: 1.98f, alpha: 0.76f);
            var matSpark = CreateSoftSparkleDiscMat("MAT_Kikay_PogGlintSpark_Live", strength: 1.60f, alpha: 0.0f);

            GameObject glintGo = null;
            if (_prefabPogFlashBurst != null)
            {
                glintGo = InstantiateWrapped("SM_FX_Kikay_PogFlightGlint_Mesh", _prefabPogFlashBurst, root.transform);
                ApplyNamedSubmeshMaterials(glintGo, new[]
                {
                    ("FlashCoreMist",    matCore),
                    ("PrismHaloRing",    matPrism),
                    ("SoftSparkleDiscs", matSpark),
                }, castShadows: false);
            }

            var lGo = new GameObject("LGT_Kikay_PogGlint");
            lGo.transform.SetParent(root.transform, false);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColHoloCyan;
            lgt.range = 4.2f;
            lgt.intensity = 0.0f;

            var comp = root.AddComponent<KikayPogFlightGlint>();
            comp.Init(glintGo != null ? glintGo.transform : null, matCore, matPrism, matSpark, lgt);
            return comp;
        }

        /// <summary>
        /// Spawns a single exact 1.000m rainbow knotted rubber-band segment (SM_Prop_ChineseGarterLink along local X).
        /// </summary>
        public static GameObject SpawnChineseGarterSegment(Transform parent, Material overrideMat = null)
        {
            EnsureLoaded();
            Material mat = overrideMat != null ? overrideMat : _matGarterRubberChain;
            if (_prefabGarterLink != null)
            {
                var go = InstantiateWrapped("PROP_Kikay_GarterLink", _prefabGarterLink, parent);
                ApplyNamedSubmeshMaterials(go, new[]
                {
                    ("GarterRubberChain", mat),
                }, castShadows: true);
                return go;
            }
            var fb = GameObject.CreatePrimitive(PrimitiveType.Cube);
            UnityEngine.Object.Destroy(fb.GetComponent<Collider>());
            fb.name = "PROP_Kikay_GarterLink_Fallback";
            fb.transform.SetParent(parent, false);
            fb.transform.localScale = new Vector3(1.0f, 0.036f, 0.036f);
            fb.GetComponent<Renderer>().sharedMaterial = mat;
            return fb;
        }

        /// <summary>
        /// Spawns Kikay's craft wooden clothespin/chalk-peg anchor (SM_Prop_GarterPeg) with all 4 slots mapped
        /// (PegWood, PegTapePink, RibbonMagenta, PegRingGold)!
        /// </summary>
        public static GameObject SpawnGarterPegProp(Transform parent, float scale = 1.0f)
        {
            EnsureLoaded();
            GameObject go;
            if (_prefabGarterPeg != null)
            {
                go = InstantiateWrapped("PROP_Kikay_GarterPeg", _prefabGarterPeg, parent);
                ApplyNamedSubmeshMaterials(go, new[]
                {
                    ("PegWood",       _matPegWood),
                    ("PegTapePink",   _matPegTapePink),
                    ("RibbonMagenta", _matRibbonMagenta),
                    ("PegRingGold",   _matPegRingGold),
                }, castShadows: true);
            }
            else
            {
                go = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                UnityEngine.Object.Destroy(go.GetComponent<Collider>());
                go.name = "PROP_Kikay_GarterPeg_Fallback";
                go.transform.SetParent(parent, false);
                go.transform.localScale = new Vector3(0.09f, 0.055f, 0.09f);
                go.GetComponent<Renderer>().sharedMaterial = _matPegTapePink;
            }
            go.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);
            return go;
        }

        // =====================================================================
        // LIVE SKILL VFX & DEPLOYABLE BREAKABLE GARTER TRAP RUNNER
        // =====================================================================

        /// <summary>
        /// Skill 1 Pog Flash Burst: spawns lush holographic SM_FX_Kikay_PogFlashBurst with crossed
        /// anamorphic optical glint & 3 rainbow prism halos on an AAA 3-beat timing curve!
        /// </summary>
        public static GameObject SpawnPogFlashBurst(Vector3 pos)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Kikay_PogFlashBurst_Live");
            root.transform.position = pos;
            root.transform.rotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);

            var matCore   = CreateFlashCoreMistMat("MAT_FX_Kikay_FlashCoreMist_Live", strength: 2.48f, alpha: 0.94f);
            var matPrism  = CreatePrismHaloRingMat("MAT_FX_Kikay_PrismHaloRing_Live", strength: 2.15f, alpha: 0.93f);
            var matSpark  = CreateSoftSparkleDiscMat("MAT_FX_Kikay_SoftSparkleDiscs_Live", strength: 2.22f, alpha: 0.95f);

            GameObject burstGo = null;
            if (_prefabPogFlashBurst != null)
            {
                burstGo = InstantiateWrapped("SM_FX_Kikay_PogFlashBurst_Mesh", _prefabPogFlashBurst, root.transform);
                ApplyNamedSubmeshMaterials(burstGo, new[]
                {
                    ("FlashCoreMist",    matCore),
                    ("PrismHaloRing",    matPrism),
                    ("SoftSparkleDiscs", matSpark),
                }, castShadows: false);
            }

            var lGo = new GameObject("LGT_Kikay_PogFlash");
            lGo.transform.SetParent(root.transform, false);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColFlashGold;
            lgt.range = 13.0f;
            lgt.intensity = 12.2f;

            var runner = root.AddComponent<KikayPogFlashBurstRunner>();
            runner.Init(burstGo != null ? burstGo.transform : null, new[] { matCore, matPrism, matSpark }, lgt, duration: 0.86f);
            return root;
        }

        /// <summary>
        /// Skill 2 Paper Plane Scout Scan Pulse: expands lush rose-gold SM_FX_Kikay_PlaneScoutWave
        /// (native 2.0m radius) smoothly out to `radius` (8.0m default -> 4.0x XZ scale!) with vivid sunlit contrast!
        /// </summary>
        public static GameObject SpawnPlaneScoutPulse(Vector3 pos, float radius = 8.0f)
        {
            EnsureLoaded();
            float clampedR = Mathf.Max(1.0f, radius);
            var root = new GameObject("FX_Kikay_PlaneScoutWave_Live");
            root.transform.position = pos + Vector3.up * 0.025f;
            root.transform.rotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);

            var matChalk = CreateChalkRoseMat("MAT_FX_Kikay_ScoutChalk_Live", ColChalkRoseGold, ColChalkMagenta, strength: 1.66f, alpha: 0.95f);
            var matMist  = CreateGossipMistBandMat("MAT_FX_Kikay_ScoutGossipMist_Live", strength: 1.72f, alpha: 0.90f);

            GameObject waveGo = null;
            if (_prefabPlaneScoutWave != null)
            {
                waveGo = InstantiateWrapped("SM_FX_Kikay_PlaneScoutWave_Mesh", _prefabPlaneScoutWave, root.transform);
                ApplyNamedSubmeshMaterials(waveGo, new[]
                {
                    ("ChalkRoseRing",  matChalk),
                    ("GossipMistBand", matMist),
                }, castShadows: false);
            }

            var lGo = new GameObject("LGT_Kikay_PlaneScout");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.75f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColChalkRoseGold;
            lgt.range = clampedR * 1.15f;
            lgt.intensity = 2.85f;

            float xzScale = clampedR / NATIVE_SCOUT_RADIUS; // 8.0 / 2.0 = 4.0x!
            var runner = root.AddComponent<KikayPlaneScoutWaveRunner>();
            runner.Init(waveGo != null ? waveGo.transform : null, new[] { matChalk, matMist }, lgt, xzScale, duration: 0.78f);
            return root;
        }

        /// <summary>
        /// Spawns Kikay's Breakable Chinese Garter Tripwire Trap between pointA and pointB (40 HP, IKalyeahBreakableGadget!).
        /// </summary>
        public static KikayChineseGarterTrapRunner SpawnChineseGarterTrap(
            Vector3 pointA, Vector3 pointB, KikaySkillController ownerController)
        {
            return SpawnChineseGarterTrap(
                pointA, pointB,
                Vector3.up, Vector3.up, false, false,
                ownerController, 40f, null, null);
        }

        /// <summary>
        /// Full-detail Chinese Garter Tripwire spawner supporting wall-pinned pegs OR grounded open-street pegs!
        /// </summary>
        public static KikayChineseGarterTrapRunner SpawnChineseGarterTrap(
            Vector3 pointA, Vector3 pointB,
            Vector3 normalA, Vector3 normalB,
            bool wallPinnedA, bool wallPinnedB,
            KikaySkillController ownerController,
            float maxHp,
            Action onBroken, Action<BlendTargetBot> onTripped)
        {
            EnsureLoaded();
            Vector3 mid = (pointA + pointB) * 0.5f;
            Vector3 delta = pointB - pointA;
            float span = Mathf.Clamp(delta.magnitude, 0.5f, 10.0f);
            Vector3 dirAB = delta.sqrMagnitude > 1e-5f ? delta.normalized : Vector3.right;

            var root = new GameObject("GADGET_Kikay_ChineseGarterTrap");
            root.layer = 11; // PropCollider — shootable by Tirador marble projectiles!
            root.transform.position = mid;

            // Orient root so local +X runs strictly from pointA (-span/2) to pointB (+span/2)
            Vector3 flatFwd = Vector3.Cross(dirAB, Vector3.up);
            if (flatFwd.sqrMagnitude < 1e-4f) flatFwd = Vector3.forward;
            else flatFwd.Normalize();
            Vector3 wireUp = Vector3.Cross(flatFwd, dirAB).normalized;
            root.transform.rotation = Quaternion.LookRotation(flatFwd, wireUp);

            // Dedicated shootable collider spanning both pegs & stretched rubber band!
            var hitCol = root.AddComponent<BoxCollider>();
            hitCol.center = Vector3.zero;
            hitCol.size = new Vector3(span + 0.28f, 0.34f, 0.24f);

            // Ignore physical CharacterController push on Kikay / friendly player CCs so you never snag walking over your own wire,
            // while Physics.Raycast (Tirador shots!) STILL hits hitCol 100%!
            if (ownerController != null)
            {
                var ownerCc = ownerController.GetComponent<CharacterController>();
                if (ownerCc != null) Physics.IgnoreCollision(hitCol, ownerCc, true);
            }
            var allTps = UnityEngine.Object.FindObjectsByType<BlendYoungstarTPSController>(FindObjectsInactive.Exclude, FindObjectsSortMode.None);
            for (int i = 0; i < allTps.Length; i++)
            {
                if (allTps[i] == null) continue;
                var cc = allTps[i].GetComponent<CharacterController>();
                if (cc != null) Physics.IgnoreCollision(hitCol, cc, true);
            }

            // Per-instance garter material so damage hit-flash affects ONLY this trap!
            var matGarterInst = CreateVertexColorPropMat(
                "MAT_Kikay_GarterTrap_Inst",
                fallbackCol: ColChalkMagenta,
                coreTint: new Color(0.96f, 0.95f, 0.95f, 1f),
                midTint:  new Color(1.08f, 1.06f, 1.05f, 1f),
                rimTint:  new Color(1.24f, 1.20f, 1.14f, 1f),
                coreInt: 1.12f, midInt: 1.28f, rimInt: 1.56f);

            // Mount twin SM_Prop_GarterPeg anchors cleanly (wall-pinned OR grounded cleanly on street!)
            BuildPegAnchorVisual("PegAnchor_A", root.transform, pointA, normalA, wallPinnedA, dirAB);
            BuildPegAnchorVisual("PegAnchor_B", root.transform, pointB, normalB, wallPinnedB, -dirAB);

            // Tile SM_Prop_ChineseGarterLink (exact 1.000m along X!) seamlessly from -span/2 to +span/2!
            var wireHolder = new GameObject("GarterWireSegments");
            wireHolder.transform.SetParent(root.transform, false);
            wireHolder.transform.localPosition = Vector3.zero;
            wireHolder.transform.localRotation = Quaternion.identity;

            int segCount = Mathf.Max(1, Mathf.RoundToInt(span));
            float segLen = span / segCount;
            var segTransforms = new Transform[segCount];
            for (int i = 0; i < segCount; i++)
            {
                float lx = -span * 0.5f + (i + 0.5f) * segLen;
                var seg = SpawnChineseGarterSegment(wireHolder.transform, matGarterInst);
                seg.name = $"GarterLink_{i:00}";
                seg.transform.localPosition = new Vector3(lx, 0f, 0f);
                seg.transform.localRotation = Quaternion.identity;
                seg.transform.localScale = new Vector3(segLen, 1.38f, 1.38f);
                segTransforms[i] = seg.transform;
            }

            // Continuous zero-GC guitar-string elastic wave across ALL segments (ZERO stair-step cracks!)
            var elasticWave = wireHolder.AddComponent<KikayGarterElasticWave>();
            elasticWave.InitMultiSegment(wireHolder.transform, segTransforms);

            // Keep child visual objects collider-free on Layer 11
            foreach (var tr in root.GetComponentsInChildren<Transform>(true))
            {
                if (tr == root.transform) continue;
                tr.gameObject.layer = 11;
            }

            var runner = root.AddComponent<KikayChineseGarterTrapRunner>();
            runner.Init(pointA, pointB, segTransforms, elasticWave, matGarterInst, hitCol, ownerController, maxHp, onBroken, onTripped);
            return runner;
        }

        private static void BuildPegAnchorVisual(
            string name, Transform trapRoot, Vector3 wireEndpointWorld, Vector3 surfaceNormal, bool wallPinned, Vector3 inwardDir)
        {
            var anchorGo = new GameObject(name);
            anchorGo.transform.SetParent(trapRoot, true);
            anchorGo.transform.position = wireEndpointWorld;

            if (wallPinned && surfaceNormal.sqrMagnitude > 0.01f)
            {
                // Pin peg flat base cleanly flush against the wall so the brass eyelet meets the garter wire!
                Vector3 nrm = surfaceNormal.normalized;
                float pegScale = 1.65f;
                float eyeletOffset = 0.0987f * pegScale; // PEG_EYELET_Z * scale
                anchorGo.transform.position = wireEndpointWorld - nrm * eyeletOffset;
                anchorGo.transform.rotation = Quaternion.FromToRotation(Vector3.up, nrm);
                SpawnGarterPegProp(anchorGo.transform, pegScale);
            }
            else
            {
                // Ground peg cleanly on the street directly beneath the shin-height wire endpoint + craft wooden stake riser!
                Vector3 groundPt = wireEndpointWorld - Vector3.up * GARTER_WIRE_HEIGHT;
                int floorMask = (1 << 0) | (1 << 8) | (1 << 10);
                if (Physics.Raycast(wireEndpointWorld + Vector3.up * 0.45f, Vector3.down, out RaycastHit gHit, 2.2f, floorMask, QueryTriggerInteraction.Ignore))
                    groundPt = gHit.point;

                float postHeight = Mathf.Clamp(wireEndpointWorld.y - groundPt.y, 0.16f, 0.85f);
                anchorGo.transform.position = groundPt;
                Vector3 faceDir = new Vector3(inwardDir.x, 0f, inwardDir.z);
                anchorGo.transform.rotation = faceDir.sqrMagnitude > 1e-4f
                    ? Quaternion.LookRotation(faceDir.normalized, Vector3.up)
                    : Quaternion.identity;

                // Grounded base craft peg
                SpawnGarterPegProp(anchorGo.transform, scale: 1.75f);

                // Slender honey-birch craft dowel stake rising cleanly to the top pin peg holding the garter at shin height!
                if (postHeight > 0.20f)
                {
                    var stake = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                    UnityEngine.Object.Destroy(stake.GetComponent<Collider>());
                    stake.name = "CraftStakeRiser";
                    stake.transform.SetParent(anchorGo.transform, false);
                    stake.transform.localPosition = new Vector3(0f, postHeight * 0.5f, 0f);
                    stake.transform.localScale = new Vector3(0.024f, postHeight * 0.5f, 0.024f);
                    var sr = stake.GetComponent<Renderer>();
                    if (sr != null)
                    {
                        sr.sharedMaterial = _matPegWood;
                        sr.shadowCastingMode = ShadowCastingMode.On;
                    }

                    // Top brass-eyelet pin cap right at wire height!
                    var topPeg = SpawnGarterPegProp(anchorGo.transform, scale: 1.15f);
                    topPeg.name = "TopWirePegCap";
                    topPeg.transform.localPosition = new Vector3(0f, Mathf.Max(0.05f, postHeight - 0.112f), 0f);
                }
            }
        }

        /// <summary>
        /// Spawns a snappy one-shot Garter Snap burst at the tripwire trigger point!
        /// </summary>
        public static GameObject SpawnGarterSnapBurst(Vector3 pos)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Kikay_GarterSnapBurst_Live");
            root.transform.position = pos + Vector3.up * 0.02f;

            var matGarter = CreateVertexColorPropMat(
                "MAT_FX_Kikay_SnapGarter_Live", ColChalkMagenta,
                new Color(0.96f, 0.95f, 0.95f, 1f), new Color(1.08f, 1.06f, 1.05f, 1f), new Color(1.24f, 1.20f, 1.14f, 1f),
                1.14f, 1.28f, 1.56f, alphaFadeable: true);
            var matChalk = CreateChalkRoseMat("MAT_FX_Kikay_SnapChalk_Live", ColChalkRoseGold, ColChalkMagenta, strength: 1.68f, alpha: 0.96f);
            var matPuff  = CreateSoftDustPuffMat("MAT_FX_Kikay_SnapDust_Live", strength: 1.28f, alpha: 0.90f);

            GameObject ringGo = null;
            if (_prefabGarterSnapRing != null)
            {
                ringGo = InstantiateWrapped("SM_FX_Kikay_GarterSnapRing_Burst", _prefabGarterSnapRing, root.transform);
                ApplyNamedSubmeshMaterials(ringGo, new[]
                {
                    ("GarterRubberChain", matGarter),
                    ("ChalkRoseRing",     matChalk),
                    ("SoftDustPuff",      matPuff),
                }, castShadows: false);
            }

            var runner = root.AddComponent<KikayGarterSnapBurstRunner>();
            runner.Init(ringGo != null ? ringGo.transform : null, new[] { matGarter, matChalk, matPuff }, duration: 0.74f);
            return root;
        }

        /// <summary>
        /// Attaches or refreshes orbiting rainbow-band SM_FX_Kikay_GarterSnapRing around a tripped BlendTargetBot's ankles!
        /// </summary>
        public static KikayGarterSnapHandle ApplyGarterSnapFX(BlendTargetBot bot, float duration = 2.0f)
        {
            if (bot == null || !bot.IsAlive) return null;
            EnsureLoaded();
            var handle = bot.GetComponent<KikayGarterSnapHandle>();
            if (handle != null)
            {
                handle.Refresh(duration);
                return handle;
            }
            handle = bot.gameObject.AddComponent<KikayGarterSnapHandle>();
            handle.Initialize(bot, duration, _prefabGarterSnapRing);
            return handle;
        }

        public static void ClearGarterSnapFX(BlendTargetBot bot)
        {
            if (bot == null) return;
            var handle = bot.GetComponent<KikayGarterSnapHandle>();
            if (handle != null) UnityEngine.Object.Destroy(handle);
        }

        internal static void ApplyGarterSnapSubmeshMaterials(GameObject ringGo, Material matGarter, Material matChalk, Material matPuff)
        {
            ApplyNamedSubmeshMaterials(ringGo, new[]
            {
                ("GarterRubberChain", matGarter),
                ("ChalkRoseRing",     matChalk),
                ("SoftDustPuff",      matPuff),
            }, castShadows: false);
        }

        internal static Material CreateGarterSnapFadeMat(string matName)
        {
            EnsureLoaded();
            return CreateVertexColorPropMat(
                matName, ColChalkMagenta,
                new Color(0.96f, 0.95f, 0.95f, 1f),
                new Color(1.08f, 1.06f, 1.05f, 1f),
                new Color(1.24f, 1.20f, 1.14f, 1f),
                1.14f, 1.28f, 1.56f, alphaFadeable: true);
        }

        /// <summary>
        /// Live translucent placement preview for Skill 3 Chinese Garter:
        /// two translucent craft pegs + stretched glowing rose-gold/rainbow preview band between pointA and pointB!
        /// </summary>
        public static KikayGarterGhostPreview SpawnGarterGhostPreview(Transform parent)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Kikay_GarterGhostPreview");
            root.transform.SetParent(parent, false);

            var matGhostMain   = CreateGarterGhostMat("MAT_Kikay_GarterGhostMain", isAccent: false);
            var matGhostAccent = CreateGarterGhostMat("MAT_Kikay_GarterGhostAccent", isAccent: true);
            var matLine        = CreateArcPreviewLineMat();

            GameObject pegA = BuildGhostPeg("GhostPeg_A", root.transform, matGhostMain, matGhostAccent);
            GameObject pegB = BuildGhostPeg("GhostPeg_B", root.transform, matGhostMain, matGhostAccent);

            // Translucent stretched SM_Prop_ChineseGarterLink ribbon between pegs!
            GameObject bandGhost = null;
            if (_prefabGarterLink != null)
            {
                bandGhost = InstantiateWrapped("GhostGarterBand", _prefabGarterLink, root.transform);
                foreach (var c in bandGhost.GetComponentsInChildren<Collider>(true))
                    UnityEngine.Object.Destroy(c);
                ApplyNamedSubmeshMaterials(bandGhost, new[]
                {
                    ("GarterRubberChain", matGhostAccent),
                }, castShadows: false);
            }

            // Crisp chalk-rose sightline connecting A -> B (plus ground shadow projection line!)
            var lineGo = new GameObject("GhostWireLine");
            lineGo.transform.SetParent(root.transform, false);
            var lr = lineGo.AddComponent<LineRenderer>();
            lr.sharedMaterial = matLine;
            lr.useWorldSpace = true;
            lr.startWidth = 0.048f;
            lr.endWidth = 0.048f;
            lr.positionCount = 2;
            lr.numCapVertices = 3;
            lr.shadowCastingMode = ShadowCastingMode.Off;
            lr.receiveShadows = false;
            var grad = new Gradient();
            grad.SetKeys(
                new[]
                {
                    new GradientColorKey(ColChalkMagenta, 0f),
                    new GradientColorKey(ColHoloGold, 0.5f),
                    new GradientColorKey(ColChalkMagenta, 1f),
                },
                new[]
                {
                    new GradientAlphaKey(0.88f, 0f),
                    new GradientAlphaKey(0.94f, 0.5f),
                    new GradientAlphaKey(0.88f, 1f),
                });
            lr.colorGradient = grad;

            var handle = root.AddComponent<KikayGarterGhostPreview>();
            handle.Init(pegA.transform, pegB.transform, bandGhost != null ? bandGhost.transform : null, lr, matGhostMain, matGhostAccent, matLine);
            return handle;
        }

        private static GameObject BuildGhostPeg(string name, Transform parent, Material matMain, Material matAccent)
        {
            GameObject peg;
            if (_prefabGarterPeg != null)
            {
                peg = InstantiateWrapped(name, _prefabGarterPeg, parent);
                foreach (var c in peg.GetComponentsInChildren<Collider>(true))
                    UnityEngine.Object.Destroy(c);
                ApplyNamedSubmeshMaterials(peg, new[]
                {
                    ("PegWood",       matMain),
                    ("PegTapePink",   matMain),
                    ("RibbonMagenta", matAccent),
                    ("PegRingGold",   matAccent),
                }, castShadows: false);
            }
            else
            {
                peg = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                UnityEngine.Object.Destroy(peg.GetComponent<Collider>());
                peg.name = name;
                peg.transform.SetParent(parent, false);
                peg.transform.localScale = new Vector3(0.11f, 0.07f, 0.11f);
                peg.GetComponent<Renderer>().sharedMaterial = matMain;
            }
            peg.transform.localScale = Vector3.one * 1.65f;
            return peg;
        }

        /// <summary>
        /// Grounded rose-gold/magenta chalk preview ring (SM_FX_Kikay_GroundPreviewRing, native 2.0m radius)
        /// scaled cleanly to `radius` (e.g. 2.5m for Pog Flash pop zone, 8.0m for Paper Plane Scout scan radius!).
        /// </summary>
        public static GameObject SpawnGroundPreviewRing(Transform parent, float radius)
        {
            EnsureLoaded();
            float r = Mathf.Max(0.4f, radius);
            var ring = InstantiateWrapped("FX_Kikay_GroundPreviewRing", _prefabGroundPreviewRing, parent);
            float xzScale = r / NATIVE_PREVIEW_RADIUS;
            ring.transform.localScale = new Vector3(xzScale, 1.0f, xzScale);

            var matChalk = CreateChalkRoseMat("MAT_FX_Kikay_PreviewChalk", ColChalkRoseGold, ColChalkMagenta, strength: 1.60f, alpha: 0.96f);
            var matWash  = CreatePreviewWashMat("MAT_FX_Kikay_PreviewWash", ColChalkBlush, ColGossipPeach, strength: 1.26f, alpha: 0.25f);

            ApplyNamedSubmeshMaterials(ring, new[]
            {
                ("ChalkRoseRing", matChalk),
                ("PreviewWash",   matWash),
            }, castShadows: false);

            var handle = ring.AddComponent<KikayPreviewRingHandle>();
            handle.Init(matChalk, matWash);
            return ring;
        }

        /// <summary>
        /// Glowing 1.0s Pog Flash air pop marker orb shown at the exact detonation point of the arc preview!
        /// </summary>
        public static GameObject SpawnPogPopMarker(Transform parent)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Kikay_PogPopMarker");
            root.transform.SetParent(parent, false);

            var sphere = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            UnityEngine.Object.Destroy(sphere.GetComponent<Collider>());
            sphere.name = "PopCoreOrb";
            sphere.transform.SetParent(root.transform, false);
            sphere.transform.localScale = Vector3.one * 0.34f;

            var matOrb = CreateFlashCoreMistMat("MAT_Kikay_PogPopMarkerOrb", strength: 2.15f, alpha: 0.88f);
            var r = sphere.GetComponent<Renderer>();
            if (r != null)
            {
                r.sharedMaterial = matOrb;
                r.shadowCastingMode = ShadowCastingMode.Off;
                r.receiveShadows = false;
            }

            var pogMini = SpawnHoloPog(root.transform, scale: 1.75f);
            pogMini.name = "PopMarkerHoloPog";

            var handle = root.AddComponent<KikayPopMarkerHandle>();
            handle.Init(pogMini.transform, sphere.transform, matOrb);
            return root;
        }
    }

    // =========================================================================
    // LIVE ZERO-GC PROP ANIMATION & PHYSICS COMPONENTS (RIBBON, GARTER, POG!)
    // =========================================================================

    /// <summary>
    /// Zero-GC live progressive traveling flutter wave for SM_Prop_KikayPaperPlane's twin curling craft ribbons!
    /// Deforms ONLY the trailing ribbon streamer vertices (submesh 1 RibbonMagenta & submesh 2 RibbonGold past bow root),
    /// keeping the folded school-pad paper dart & sculpted bow 100% crisp and rigid.
    /// </summary>
    public class KikayPlaneRibbonWave : MonoBehaviour
    {
        private Mesh _runtimeMesh;
        private Vector3[] _baseVerts;
        private Vector3[] _workVerts;
        private int[] _ribIndices;
        private float[] _ribT;
        private float[] _ribSideSign;
        private Vector3 _localUpDir;
        private Vector3 _localRightDir;
        private float _flightIntensity = 0.20f;
        private float _phase;
        private bool _ready;

        public void Init(Transform planeRoot, bool inFlight)
        {
            _flightIntensity = inFlight ? 1.0f : 0.22f;
            if (planeRoot == null) return;

            var mf = planeRoot.GetComponentInChildren<MeshFilter>(true);
            if (mf == null || mf.sharedMesh == null || !mf.sharedMesh.isReadable)
                return;

            _runtimeMesh = UnityEngine.Object.Instantiate(mf.sharedMesh);
            _runtimeMesh.name = mf.sharedMesh.name + "_RibbonWaveInst";
            _runtimeMesh.MarkDynamic();
            mf.sharedMesh = _runtimeMesh;

            _baseVerts = _runtimeMesh.vertices;
            _workVerts = new Vector3[_baseVerts.Length];
            Array.Copy(_baseVerts, _workVerts, _baseVerts.Length);

            // Axis-agnostic projection from planeRoot (+Z nose, -Z ribbon tail, +X right, +Y up) into MeshFilter local space!
            Matrix4x4 rootToMf = mf.transform.worldToLocalMatrix * planeRoot.localToWorldMatrix;
            Vector3 localTailDir = rootToMf.MultiplyVector(Vector3.back);
            Vector3 localRight   = rootToMf.MultiplyVector(Vector3.right);
            Vector3 localUp      = rootToMf.MultiplyVector(Vector3.up);
            if (localTailDir.sqrMagnitude < 1e-6f || localRight.sqrMagnitude < 1e-6f || localUp.sqrMagnitude < 1e-6f)
                return;

            localTailDir.Normalize();
            _localRightDir = localRight.normalized;
            _localUpDir    = localUp.normalized;

            // Collect ONLY ribbon submesh vertices (submesh 1 = RibbonMagenta, submesh 2 = RibbonGold) past bow root (>0.0825m)
            bool[] isRibbonSub = new bool[_baseVerts.Length];
            int subCount = _runtimeMesh.subMeshCount;
            if (subCount > 1)
            {
                for (int s = 1; s < subCount; s++)
                {
                    int[] tris = _runtimeMesh.GetTriangles(s);
                    for (int k = 0; k < tris.Length; k++)
                    {
                        int vi = tris[k];
                        if (vi >= 0 && vi < isRibbonSub.Length)
                            isRibbonSub[vi] = true;
                    }
                }
            }
            else
            {
                for (int vi = 0; vi < isRibbonSub.Length; vi++)
                    isRibbonSub[vi] = true;
            }

            const float rootTailCut = 0.0825f;
            int count = 0;
            float maxTail = rootTailCut + 0.06f;
            for (int vi = 0; vi < _baseVerts.Length; vi++)
            {
                if (!isRibbonSub[vi]) continue;
                float tp = Vector3.Dot(_baseVerts[vi], localTailDir);
                if (tp >= rootTailCut)
                {
                    count++;
                    if (tp > maxTail) maxTail = tp;
                }
            }
            if (count == 0) return;

            _ribIndices  = new int[count];
            _ribT        = new float[count];
            _ribSideSign = new float[count];
            float invSpan = 1f / Mathf.Max(0.04f, maxTail - rootTailCut);
            int write = 0;
            for (int vi = 0; vi < _baseVerts.Length; vi++)
            {
                if (!isRibbonSub[vi]) continue;
                float tp = Vector3.Dot(_baseVerts[vi], localTailDir);
                if (tp >= rootTailCut)
                {
                    _ribIndices[write]  = vi;
                    _ribT[write]        = Mathf.Clamp01((tp - rootTailCut) * invSpan);
                    _ribSideSign[write] = Vector3.Dot(_baseVerts[vi], _localRightDir) >= 0f ? 1f : -1f;
                    write++;
                }
            }

            _phase = UnityEngine.Random.Range(0f, 6.28318f);
            _ready = true;
        }

        public void SetFlightIntensity(float intensity01)
        {
            _flightIntensity = Mathf.Clamp01(intensity01);
        }

        private void Update()
        {
            if (!_ready || _runtimeMesh == null) return;

            float dt = Time.deltaTime;
            float freq = Mathf.Lerp(5.8f, 19.5f, _flightIntensity);
            float amp  = Mathf.Lerp(0.0075f, 0.0255f, _flightIntensity);
            const float waveK = 7.2f;
            _phase += dt * freq;

            for (int i = 0; i < _ribIndices.Length; i++)
            {
                int vi = _ribIndices[i];
                float t = _ribT[i];
                // Pinned rigidly at 0 near bow knot, billowing progressively like real satin tape toward tip!
                float env = t * (0.25f + 0.75f * t);
                float sidePhase = _ribSideSign[i] > 0f ? 1.72f : 0f;
                float ph = _phase - t * waveK + sidePhase;

                float waveUp  = Mathf.Sin(ph) * amp * env;
                float waveLat = Mathf.Cos(ph * 0.78f + 0.55f) * (amp * 0.70f) * env;

                Vector3 bv = _baseVerts[vi];
                _workVerts[vi] = new Vector3(
                    bv.x + _localUpDir.x * waveUp + _localRightDir.x * waveLat,
                    bv.y + _localUpDir.y * waveUp + _localRightDir.y * waveLat,
                    bv.z + _localUpDir.z * waveUp + _localRightDir.z * waveLat);
            }

            _runtimeMesh.vertices = _workVerts;
        }

        private void OnDestroy()
        {
            if (_runtimeMesh != null)
            {
                UnityEngine.Object.Destroy(_runtimeMesh);
                _runtimeMesh = null;
            }
        }
    }

    /// <summary>
    /// Zero-GC continuous guitar-string elastic wave deformation for SM_Prop_ChineseGarterLink!
    /// Drives BOTH single-segment handheld elastic bowing/sag in Kikay's hands AND multi-segment deployed
    /// Chinese Garter tripwires with seamless C0 continuity across segment joints (ZERO stair-step cracks!),
    /// damped harmonic TWANG! plucks on plant/hit, and juicy bow-and-whip recoil when tripped!
    /// </summary>
    public class KikayGarterElasticWave : MonoBehaviour
    {
        private struct SegmentSlot
        {
            public Mesh runtimeMesh;
            public Vector3[] baseVerts;
            public Vector3[] workVerts;
            public float[] globalS;
            public Vector3 localUpPerM;
            public Vector3 localFwdPerM;
        }

        private SegmentSlot[] _slots;
        private bool _isHandheld;
        private bool _ready;

        // Handheld catenary sag + stretch tug bow state
        private float _handSag;
        private float _handBowFwd;

        // Plucked guitar-string damped harmonic state (3 modes!)
        private float _pluckS = 0.5f;
        private float _pluckAmpFwd;
        private float _pluckAmpUp;
        private float _pluckFreq = 52f;
        private float _pluckDamp = 6.8f;
        private float _pluckAge = 10f;

        // Tripwire elastic snap-recoil state (bow toward tripped ankle -> snappy whip-back TWANG!)
        private bool _recoilActive;
        private float _recoilS = 0.5f;
        private float _recoilSign = 1f;
        private float _recoilAge;
        private float _recoilDur = 0.24f;

        public void InitSingle(Transform garterRoot, float yzScale = 1.05f)
        {
            _isHandheld = true;
            if (garterRoot == null) return;
            Vector3 savedScale = garterRoot.localScale;
            garterRoot.localScale = new Vector3(1.0f, yzScale, yzScale);
            InitSegmentsInternal(garterRoot, new[] { garterRoot });
            garterRoot.localScale = savedScale;
        }

        public void InitMultiSegment(Transform wireRoot, Transform[] segTransforms)
        {
            _isHandheld = false;
            if (wireRoot == null || segTransforms == null || segTransforms.Length == 0) return;
            InitSegmentsInternal(wireRoot, segTransforms);
        }

        private void InitSegmentsInternal(Transform wireRoot, Transform[] segTransforms)
        {
            int n = segTransforms.Length;
            var list = new System.Collections.Generic.List<SegmentSlot>(n);

            for (int i = 0; i < n; i++)
            {
                var st = segTransforms[i];
                if (st == null) continue;
                var mf = st.GetComponentInChildren<MeshFilter>(true);
                if (mf == null || mf.sharedMesh == null || !mf.sharedMesh.isReadable) continue;

                var instMesh = UnityEngine.Object.Instantiate(mf.sharedMesh);
                instMesh.name = mf.sharedMesh.name + $"_ElasticInst_{i}";
                instMesh.MarkDynamic();
                mf.sharedMesh = instMesh;

                var baseV = instMesh.vertices;
                var workV = new Vector3[baseV.Length];
                Array.Copy(baseV, workV, baseV.Length);

                // Transform wireRoot unit Up & Forward (metres) directly into MeshFilter local space (auto-compensates Y/Z scale!)
                Matrix4x4 wireToMf = mf.transform.worldToLocalMatrix * wireRoot.localToWorldMatrix;
                Vector3 localSpanDir = wireToMf.MultiplyVector(Vector3.right).normalized;
                Vector3 localUpPerM  = wireToMf.MultiplyVector(Vector3.up);
                Vector3 localFwdPerM = wireToMf.MultiplyVector(Vector3.forward);

                float minP = float.MaxValue, maxP = float.MinValue;
                for (int v = 0; v < baseV.Length; v++)
                {
                    float p = Vector3.Dot(baseV[v], localSpanDir);
                    if (p < minP) minP = p;
                    if (p > maxP) maxP = p;
                }
                float invSpan = 1f / Mathf.Max(1e-4f, maxP - minP);
                var gS = new float[baseV.Length];
                for (int v = 0; v < baseV.Length; v++)
                {
                    float uSeg = Mathf.Clamp01((Vector3.Dot(baseV[v], localSpanDir) - minP) * invSpan);
                    gS[v] = (i + uSeg) / n;
                }

                list.Add(new SegmentSlot
                {
                    runtimeMesh  = instMesh,
                    baseVerts    = baseV,
                    workVerts    = workV,
                    globalS      = gS,
                    localUpPerM  = localUpPerM,
                    localFwdPerM = localFwdPerM,
                });
            }

            if (list.Count == 0) return;
            _slots = list.ToArray();
            _ready = true;
        }

        public void TriggerPluck(float sPluck, float ampFwd, float ampUp, float freq = 52f, float damping = 6.8f)
        {
            _pluckS      = Mathf.Clamp(sPluck, 0.08f, 0.92f);
            _pluckAmpFwd = ampFwd;
            _pluckAmpUp  = ampUp;
            _pluckFreq   = Mathf.Max(12f, freq);
            _pluckDamp   = Mathf.Max(1.5f, damping);
            _pluckAge    = 0f;
        }

        public void SetHandheldTension(float slackSag, float tugBowFwd)
        {
            _handSag    = slackSag;
            _handBowFwd = tugBowFwd;
        }

        public void StartTripRecoil(float sTrip, float pushDirSign, float duration = 0.24f)
        {
            _recoilActive = true;
            _recoilS      = Mathf.Clamp(sTrip, 0.08f, 0.92f);
            _recoilSign   = pushDirSign >= 0f ? 1f : -1f;
            _recoilAge    = 0f;
            _recoilDur    = Mathf.Max(0.12f, duration);
            TriggerPluck(_recoilS, _recoilSign * 0.16f, 0.085f, freq: 64f, damping: 5.5f);
        }

        private void Update()
        {
            if (!_ready || _slots == null) return;
            float dt = Time.deltaTime;
            float now = Time.time;

            if (_pluckAge < 4.0f) _pluckAge += dt;
            if (_recoilActive)    _recoilAge += dt;

            // Precompute damped guitar-string mode weights once per frame (zero trig per vertex for time!)
            float pluckDecay = _pluckAge < 2.2f ? Mathf.Exp(-_pluckAge * _pluckDamp) : 0f;
            float m1T = 0f, m2T = 0f, m3T = 0f;
            if (pluckDecay > 0.002f)
            {
                m1T = Mathf.Sin(Mathf.PI * _pluckS)        * Mathf.Cos(_pluckFreq * _pluckAge)        * pluckDecay;
                m2T = Mathf.Sin(2f * Mathf.PI * _pluckS)   * Mathf.Cos(_pluckFreq * 1.96f * _pluckAge) * pluckDecay * 0.36f;
                m3T = Mathf.Sin(3f * Mathf.PI * _pluckS)   * Mathf.Cos(_pluckFreq * 2.94f * _pluckAge) * pluckDecay * 0.14f;
            }

            float recoilBow = 0f;
            if (_recoilActive)
            {
                float ru = Mathf.Clamp01(_recoilAge / _recoilDur);
                if (ru < 0.30f)
                {
                    // Elastic stretch forward hugging tripped shins!
                    float p = ru / 0.30f;
                    recoilBow = _recoilSign * 0.32f * (1f - (1f - p) * (1f - p));
                }
                else
                {
                    // Snappy rubber-band whip-back & damped bounce!
                    float p = (ru - 0.30f) / 0.70f;
                    recoilBow = _recoilSign * 0.32f * Mathf.Cos(p * Mathf.PI * 2.5f) * Mathf.Exp(-p * 3.8f);
                }
            }

            for (int k = 0; k < _slots.Length; k++)
            {
                var slot = _slots[k];
                var bVerts = slot.baseVerts;
                var wVerts = slot.workVerts;
                var gS     = slot.globalS;
                Vector3 upM  = slot.localUpPerM;
                Vector3 fwdM = slot.localFwdPerM;

                for (int v = 0; v < bVerts.Length; v++)
                {
                    float s = gS[v];
                    float sin1 = Mathf.Sin(Mathf.PI * s);
                    float sin2 = Mathf.Sin(2f * Mathf.PI * s);
                    float sin3 = Mathf.Sin(3f * Mathf.PI * s);

                    float dispUp  = 0f;
                    float dispFwd = 0f;

                    if (_isHandheld)
                    {
                        // Gentle gravity sag when relaxed + expressive elastic bow when stretched in hands!
                        dispUp  -= _handSag * sin1;
                        dispFwd += _handBowFwd * sin1;
                        dispUp  += Mathf.Sin(now * 6.5f + s * 3.1f) * 0.0025f * sin1;
                    }
                    else
                    {
                        // Subtle living Manila afternoon breeze hum on deployed tripwire (zero at both pinned pegs!)
                        dispUp  += Mathf.Sin(now * 4.3f + s * 2.8f) * 0.0075f * sin1;
                        dispFwd += Mathf.Cos(now * 3.1f + s * 2.1f) * 0.0105f * sin1;
                    }

                    if (pluckDecay > 0.002f)
                    {
                        float modeSum = sin1 * m1T + sin2 * m2T + sin3 * m3T;
                        dispFwd += _pluckAmpFwd * modeSum;
                        dispUp  += _pluckAmpUp  * modeSum;
                    }

                    if (_recoilActive)
                    {
                        // Asymmetric triangle-softened elastic peak right at tripped ankle contact point _recoilS!
                        float tent = s < _recoilS
                            ? (s / Mathf.Max(0.05f, _recoilS))
                            : ((1f - s) / Mathf.Max(0.05f, 1f - _recoilS));
                        float bowEnv = Mathf.Pow(Mathf.Clamp01(tent), 0.72f) * sin1;
                        dispFwd += recoilBow * bowEnv;
                        dispUp  -= Mathf.Abs(recoilBow) * 0.22f * bowEnv;
                    }

                    Vector3 bv = bVerts[v];
                    wVerts[v] = new Vector3(
                        bv.x + upM.x * dispUp + fwdM.x * dispFwd,
                        bv.y + upM.y * dispUp + fwdM.y * dispFwd,
                        bv.z + upM.z * dispUp + fwdM.z * dispFwd);
                }

                slot.runtimeMesh.vertices = wVerts;
            }
        }

        private void OnDestroy()
        {
            if (_slots == null) return;
            for (int i = 0; i < _slots.Length; i++)
            {
                if (_slots[i].runtimeMesh != null)
                    UnityEngine.Object.Destroy(_slots[i].runtimeMesh);
            }
            _slots = null;
        }
    }

    /// <summary>
    /// Live accelerating holographic spin-glint anticipation cue attached to a launched Pog!
    /// Builds smoothly across 0..0.85s -> crisp pinch-flare 0.85..1.00s right into the 1.0s flash detonation.
    /// </summary>
    public class KikayPogFlightGlint : MonoBehaviour
    {
        private Transform _glintTr;
        private Material _matCore;
        private Material _matPrism;
        private Material _matSpark;
        private Light _light;

        public void Init(Transform glintTr, Material matCore, Material matPrism, Material matSpark, Light light)
        {
            _glintTr  = glintTr;
            _matCore  = matCore;
            _matPrism = matPrism;
            _matSpark = matSpark;
            _light    = light;
            if (_glintTr != null)
                _glintTr.localScale = Vector3.one * 0.055f;
        }

        public void UpdateProgress(float u01, float dt)
        {
            float u = Mathf.Clamp01(u01);
            // Beat 1 (0..0.72): steady shimmering prism build
            // Beat 2 (0.72..0.88): crisp anticipation pinch tightening energy
            // Beat 3 (0.88..1.00): snappy pre-pop flash flare crest!
            float sc;
            float coreA;
            float prismA;
            float lightI;

            if (u < 0.72f)
            {
                float p = u / 0.72f;
                sc     = Mathf.Lerp(0.055f, 0.140f, p);
                coreA  = Mathf.Lerp(0.10f, 0.34f, p);
                prismA = Mathf.Lerp(0.14f, 0.50f, p);
                lightI = Mathf.Lerp(0.25f, 1.35f, p * p);
            }
            else if (u < 0.88f)
            {
                float p = (u - 0.72f) / 0.16f;
                sc     = Mathf.Lerp(0.140f, 0.105f, Mathf.Sin(p * Mathf.PI * 0.5f));
                coreA  = Mathf.Lerp(0.34f, 0.68f, p);
                prismA = Mathf.Lerp(0.50f, 0.78f, p);
                lightI = Mathf.Lerp(1.35f, 2.40f, p);
            }
            else
            {
                float p = (u - 0.88f) / 0.12f;
                sc     = Mathf.Lerp(0.105f, 0.275f, p * p);
                coreA  = Mathf.Lerp(0.68f, 0.94f, p);
                prismA = Mathf.Lerp(0.78f, 0.92f, p);
                lightI = Mathf.Lerp(2.40f, 4.60f, p);
            }

            if (_glintTr != null)
            {
                _glintTr.localScale = Vector3.one * sc;
                float spinMul = Mathf.Lerp(1.0f, 3.2f, u * u);
                _glintTr.Rotate(140f * spinMul * dt, 380f * spinMul * dt, -110f * spinMul * dt, Space.Self);
            }

            if (_matCore != null && _matCore.HasProperty("_Alpha"))   _matCore.SetFloat("_Alpha", coreA);
            if (_matPrism != null && _matPrism.HasProperty("_Alpha")) _matPrism.SetFloat("_Alpha", prismA);
            if (_matSpark != null && _matSpark.HasProperty("_Alpha")) _matSpark.SetFloat("_Alpha", u > 0.78f ? (u - 0.78f) * 2.4f : 0f);
            if (_light != null)
            {
                _light.intensity = lightI;
                _light.color = Color.Lerp(KikayVFXFactory.ColHoloCyan, KikayVFXFactory.ColFlashGold, u * u);
            }
        }

        private void OnDestroy()
        {
            if (_matCore != null)  Destroy(_matCore);
            if (_matPrism != null) Destroy(_matPrism);
            if (_matSpark != null) Destroy(_matSpark);
        }
    }

    // =========================================================================
    // LIVE FX & BREAKABLE CHINESE GARTER TRAP COMPONENTS
    // =========================================================================

    /// <summary>
    /// Skill 1 Pog Flash Burst Runner: AAA 3-beat Valorant/Deadlock curve!
    /// Snappy 0.08s flash crest -> fast center-core clear (0.08..0.28s) protecting sightlines ->
    /// graceful fast-in/slow-out hollow rainbow prism dissolve over 0.72s!
    /// </summary>
    public class KikayPogFlashBurstRunner : MonoBehaviour
    {
        private Transform _burstTr;
        private Material[] _mats;
        private float[] _baseAlphas;
        private Light _light;
        private float _elapsed;
        private float _duration = 0.72f;

        public void Init(Transform burstTr, Material[] mats, Light light, float duration)
        {
            _burstTr = burstTr;
            _mats = mats;
            _light = light;
            _duration = Mathf.Max(0.35f, duration);
            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                    _baseAlphas[i] = (_mats[i] != null && _mats[i].HasProperty("_Alpha"))
                        ? _mats[i].GetFloat("_Alpha") : 0.88f;
            }
            if (_burstTr != null)
                _burstTr.localScale = Vector3.one * 0.18f;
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

            // Beat 1 (0..0.11s): snappy quartic ease-out holographic prism flash bloom!
            float crestT = Mathf.Clamp01(_elapsed / 0.11f);
            float popEase = 1f - Mathf.Pow(1f - crestT, 4.0f);

            // Beat 2: luminous core holds punchy flash peak -> smooth rich fade!
            float coreFade = 1f - Mathf.SmoothStep(0.20f, 0.72f, u);

            // Beat 3: lush rainbow prism refraction rings & festive bokeh glide outward fast-in / slow-out!
            float prismFade = 1f - Mathf.SmoothStep(0.30f, 1.0f, u);
            prismFade = Mathf.Pow(prismFade, 1.25f);

            if (_burstTr != null)
            {
                float sc = Mathf.Lerp(0.22f, 1.48f, popEase) * (1f + 0.24f * u);
                _burstTr.localScale = Vector3.one * sc;
                _burstTr.Rotate(40f * dt, Mathf.Lerp(260f, 65f, u) * dt, -32f * dt, Space.Self);
            }

            if (_mats != null)
            {
                for (int i = 0; i < _mats.Length; i++)
                {
                    var m = _mats[i];
                    if (m != null && m.HasProperty("_Alpha"))
                    {
                        float env = (i == 0) ? coreFade : prismFade;
                        m.SetFloat("_Alpha", _baseAlphas[i] * env);
                    }
                }
            }

            if (_light != null)
                _light.intensity = 12.2f * Mathf.Exp(-u * 6.4f);
        }

        private void OnDestroy()
        {
            if (_mats == null) return;
            for (int i = 0; i < _mats.Length; i++)
                if (_mats[i] != null) Destroy(_mats[i]);
        }
    }

    /// <summary>
    /// Skill 2 Paper Plane Scout Pulse Runner: fast-in / slow-out clean negative-space 8.0m sonar sweep!
    /// </summary>
    public class KikayPlaneScoutWaveRunner : MonoBehaviour
    {
        private Transform _waveTr;
        private Material[] _mats;
        private float[] _baseAlphas;
        private Light _light;
        private float _targetXZ = 4.0f;
        private float _elapsed;
        private float _duration = 0.64f;

        public void Init(Transform waveTr, Material[] mats, Light light, float targetXZ, float duration)
        {
            _waveTr = waveTr;
            _mats = mats;
            _light = light;
            _targetXZ = Mathf.Max(0.5f, targetXZ);
            _duration = Mathf.Max(0.30f, duration);

            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                    _baseAlphas[i] = (_mats[i] != null && _mats[i].HasProperty("_Alpha"))
                        ? _mats[i].GetFloat("_Alpha") : 0.84f;
            }
            if (_waveTr != null)
                _waveTr.localScale = new Vector3(_targetXZ * 0.16f, 0.82f, _targetXZ * 0.16f);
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

            // Snappy fast-in sunlit gossip sonar sweep reaching full 8.0m with lush readability!
            float expandEase = 1f - Mathf.Pow(1f - u, 2.55f);
            float fadeIn = Mathf.Clamp01(u / 0.09f);
            float fadeOut = 1f - Mathf.SmoothStep(0.38f, 1.0f, u);
            float alphaMul = fadeIn * fadeOut;

            if (_waveTr != null)
            {
                float xz = Mathf.Lerp(_targetXZ * 0.14f, _targetXZ * 1.05f, expandEase);
                float y  = Mathf.Lerp(0.82f, 1.35f, expandEase);
                _waveTr.localScale = new Vector3(xz, y, xz);
                _waveTr.Rotate(0f, Mathf.Lerp(94f, 24f, u) * dt, 0f, Space.Self);
            }

            if (_mats != null)
            {
                for (int i = 0; i < _mats.Length; i++)
                {
                    var m = _mats[i];
                    if (m != null && m.HasProperty("_Alpha"))
                        m.SetFloat("_Alpha", _baseAlphas[i] * alphaMul);
                }
            }

            if (_light != null)
                _light.intensity = 2.85f * alphaMul;
        }

        private void OnDestroy()
        {
            if (_mats == null) return;
            for (int i = 0; i < _mats.Length; i++)
                if (_mats[i] != null) Destroy(_mats[i]);
        }
    }

    /// <summary>
    /// Skill 3 Deployed Breakable Chinese Garter Tripwire Trap (40 HP, IKalyeahBreakableGadget!).
    /// Spans two ribbon pegs up to 10.0m with continuous elastic guitar-string physics (KikayGarterElasticWave:
    /// zero segment cracks, juicy TWANG! plucks on plant/hit, and elastic snap-recoil when tripped!).
    /// Trips any enemy BlendTargetBot crossing within 0.65m of [pointA, pointB] -> 40% slow + looping Target_Garter_Tripped
    /// + 2.0s through-wall reveal + tidy elastic ankle tangle ring!
    /// </summary>
    public class KikayChineseGarterTrapRunner : MonoBehaviour, IKalyeahBreakableGadget
    {
        public float MaxHp { get; private set; } = 40f;
        public float CurrentHp { get; private set; } = 40f;
        public bool IsActiveTrap => !_ended;
        public Vector3 PointA => _pointA;
        public Vector3 PointB => _pointB;

        private const float TRIP_RADIUS = 0.65f;

        private Vector3 _pointA;
        private Vector3 _pointB;
        private Transform[] _segTransforms;
        private KikayGarterElasticWave _elasticWave;
        private Material _matGarter;
        private BoxCollider _hitCol;
        private KikaySkillController _owner;
        private Action _onBroken;
        private Action<BlendTargetBot> _onTripped;
        private float _armedAt;
        private float _flashTimer;
        private bool _ended;
        private bool _inTripRecoil;
        private float _recoilTimer;
        private float _recoilTotal = 0.24f;
        private GUIStyle _hpStyle;

        public void Init(
            Vector3 pointA, Vector3 pointB,
            Transform[] segTransforms,
            KikayGarterElasticWave elasticWave,
            Material matGarter, BoxCollider hitCol,
            KikaySkillController owner, float maxHp,
            Action onBroken, Action<BlendTargetBot> onTripped)
        {
            _pointA = pointA;
            _pointB = pointB;
            _segTransforms = segTransforms;
            _elasticWave = elasticWave;
            _matGarter = matGarter;
            _hitCol = hitCol;
            _owner = owner;
            MaxHp = Mathf.Max(10f, maxHp);
            CurrentHp = MaxHp;
            _onBroken = onBroken;
            _onTripped = onTripped;
            _armedAt = Time.time + 0.35f; // Brief arming beat right after twin-peg snap!

            // Playful initial elastic TWANG! settling right after Kikay pins both pegs!
            if (_elasticWave != null)
                _elasticWave.TriggerPluck(0.50f, ampFwd: 0.072f, ampUp: 0.056f, freq: 54f, damping: 6.4f);
        }

        public void TakeGadgetDamage(float damage, Vector3 hitPoint)
        {
            if (_ended) return;
            CurrentHp = Mathf.Max(0f, CurrentHp - Mathf.Max(1f, damage));
            _flashTimer = 0.14f;

            if (_elasticWave != null)
            {
                Vector3 ab = _pointB - _pointA;
                float lenSq = Mathf.Max(1e-4f, ab.sqrMagnitude);
                float sHit = Mathf.Clamp01(Vector3.Dot(hitPoint - _pointA, ab) / lenSq);
                _elasticWave.TriggerPluck(sHit, ampFwd: 0.088f, ampUp: 0.052f, freq: 58f, damping: 6.8f);
            }

            bool broken = CurrentHp <= 0.01f;
            PlaytestHitmarker.Trigger(broken ? new Color(1.0f, 0.28f, 0.46f, 1f) : KikayVFXFactory.ColFlashGold, broken);

            if (broken)
            {
                KikayAudioSynth.PlayGarterBreak(hitPoint);
                BreakCleanly(silent: false);
            }
            else
            {
                KikayAudioSynth.PlayGarterHit(hitPoint);
            }
        }

        public void BreakCleanly(bool silent)
        {
            if (_ended) return;
            _ended = true;
            if (_hitCol != null) _hitCol.enabled = false;
            if (!silent)
            {
                SlingshotProjectile.SpawnPavementDustBurst((_pointA + _pointB) * 0.5f, 0.20f);
                if (KalyeahVisualStyleSwitcher.Instance != null)
                    KalyeahVisualStyleSwitcher.Instance.ShowToast("CHINESE GARTER TRAP BROKEN!", 1.8f);
                _onBroken?.Invoke();
            }
            Destroy(gameObject);
        }

        private void Update()
        {
            float dt = Time.deltaTime;

            if (_inTripRecoil)
            {
                _recoilTimer -= dt;
                float u = 1f - Mathf.Clamp01(_recoilTimer / Mathf.Max(0.05f, _recoilTotal));
                if (_segTransforms != null && u > 0.35f)
                {
                    float shrink = Mathf.Lerp(1.38f, 0.12f, Mathf.SmoothStep(0.35f, 1.0f, u));
                    for (int i = 0; i < _segTransforms.Length; i++)
                    {
                        var st = _segTransforms[i];
                        if (st == null) continue;
                        Vector3 sc = st.localScale;
                        st.localScale = new Vector3(sc.x, shrink, shrink);
                    }
                }
                if (_recoilTimer <= 0f)
                    Destroy(gameObject);
                return;
            }

            if (_ended) return;

            if (_matGarter != null)
            {
                if (_flashTimer > 0f)
                {
                    _flashTimer = Mathf.Max(0f, _flashTimer - dt);
                    float f = _flashTimer / 0.14f;
                    if (_matGarter.HasProperty("_Intensity")) _matGarter.SetFloat("_Intensity", Mathf.Lerp(1.12f, 2.25f, f));
                }
                else if (_matGarter.HasProperty("_Intensity"))
                {
                    _matGarter.SetFloat("_Intensity", 1.12f);
                }
            }

            if (Time.time < _armedAt) return;

            // Scan all active BlendTargetBots crossing within 0.65m of segment [pointA, pointB]!
            Vector2 aXZ = new Vector2(_pointA.x, _pointA.z);
            Vector2 bXZ = new Vector2(_pointB.x, _pointB.z);
            Vector2 abXZ = bXZ - aXZ;
            float abLenSq = Mathf.Max(1e-5f, abXZ.sqrMagnitude);
            float tripRadSq = TRIP_RADIUS * TRIP_RADIUS;

            BlendTargetBot trippedBot = null;
            float bestDistSq = tripRadSq;
            Vector3 bestClosest = (_pointA + _pointB) * 0.5f;

            for (int i = 0; i < BlendTargetBot.AllActive.Count; i++)
            {
                var bot = BlendTargetBot.AllActive[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;

                Vector3 bp = bot.transform.position;
                Vector2 pXZ = new Vector2(bp.x, bp.z);
                float t = Mathf.Clamp01(Vector2.Dot(pXZ - aXZ, abXZ) / abLenSq);
                Vector3 closest = Vector3.Lerp(_pointA, _pointB, t);

                // Floor-elevation guard so upper/lower floor bots on BRANCH don't cross-trigger!
                float dy = Mathf.Abs((bp.y + 0.45f) - closest.y);
                if (dy > 1.45f) continue;

                Vector2 cXZ = new Vector2(closest.x, closest.z);
                float dSq = (pXZ - cXZ).sqrMagnitude;
                if (dSq <= bestDistSq)
                {
                    bestDistSq = dSq;
                    trippedBot = bot;
                    bestClosest = closest;
                }
            }

            if (trippedBot != null)
            {
                TriggerGarterSnap(trippedBot, bestClosest);
            }
        }

        private void TriggerGarterSnap(BlendTargetBot bot, Vector3 snapPos)
        {
            _ended = true;
            if (_hitCol != null) _hitCol.enabled = false;

            // Elastic BOING-TWANG! burst + 40% slow + Target_Garter_Tripped + 2.0s through-wall reveal + tidy ankle tangle!
            KikayAudioSynth.PlayGarterSnapTwang(snapPos);
            KikayVFXFactory.SpawnGarterSnapBurst(new Vector3(bot.transform.position.x, bot.transform.position.y, bot.transform.position.z));

            bot.TriggerGarterTrip(2.0f, 0.60f);
            KikayVFXFactory.ApplyGarterSnapFX(bot, 2.0f);

            PlaytestHitmarker.Trigger(KikayVFXFactory.ColChalkRoseGold, false);
            if (KalyeahVisualStyleSwitcher.Instance != null)
                KalyeahVisualStyleSwitcher.Instance.ShowToast("CHINESE GARTER TRIPPED (40% SLOW · 2s REVEAL)!", 2.5f);

            _onTripped?.Invoke(bot);
            if (_owner != null)
                _owner.NotifyTrapCleared(this);

            // Launch crisp 0.24s elastic bow-forward & whip-back TWANG! visual recoil before removing tripwire!
            if (_elasticWave != null)
            {
                Vector3 ab = _pointB - _pointA;
                float sTrip = Mathf.Clamp01(Vector3.Dot(snapPos - _pointA, ab) / Mathf.Max(1e-4f, ab.sqrMagnitude));
                float pushSign = Vector3.Dot(bot.transform.position - snapPos, transform.forward) >= 0f ? 1f : -1f;
                _recoilTotal = 0.24f;
                _recoilTimer = _recoilTotal;
                _inTripRecoil = true;
                _elasticWave.StartTripRecoil(sTrip, pushSign, _recoilTotal);
            }
            else
            {
                Destroy(gameObject);
            }
        }

        private void OnGUI()
        {
            if (_ended || CurrentHp >= MaxHp - 0.5f) return;
            Camera cam = Camera.main;
            if (cam == null) return;

            Vector3 worldPos = (_pointA + _pointB) * 0.5f + Vector3.up * 0.34f;
            if (Vector3.Distance(cam.transform.position, worldPos) > 22f) return;
            Vector3 sp = cam.WorldToScreenPoint(worldPos);
            if (sp.z <= 0.1f) return;

            float gx = sp.x;
            float gy = Screen.height - sp.y;
            float uiScale = Mathf.Clamp(Screen.height / 760f, 0.85f, 1.35f);
            float barW = 78f * uiScale;
            float barH = 6.5f * uiScale;
            float bx = gx - barW * 0.5f;
            float by = gy - barH * 0.5f;

            if (_hpStyle == null)
            {
                _hpStyle = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, fontStyle = FontStyle.Bold };
            }
            _hpStyle.fontSize = Mathf.RoundToInt(10.5f * uiScale);

            Color prev = GUI.color;
            GUI.color = new Color(0.08f, 0.04f, 0.08f, 0.84f);
            GUI.DrawTexture(new Rect(bx - 1.5f, by - 1.5f, barW + 3f, barH + 3f), Texture2D.whiteTexture);

            float hp01 = Mathf.Clamp01(CurrentHp / Mathf.Max(1f, MaxHp));
            GUI.color = Color.Lerp(new Color(1.0f, 0.28f, 0.42f, 0.96f), KikayVFXFactory.ColChalkRoseGold, hp01);
            GUI.DrawTexture(new Rect(bx, by, barW * hp01, barH), Texture2D.whiteTexture);

            GUI.color = Color.white;
            _hpStyle.normal.textColor = KikayVFXFactory.ColChalkBlush;
            GUI.Label(new Rect(gx - 72f * uiScale, by - 15f * uiScale, 144f * uiScale, 15f * uiScale),
                $"GARTER {Mathf.CeilToInt(CurrentHp)}/{Mathf.RoundToInt(MaxHp)}", _hpStyle);
            GUI.color = prev;
        }

        private void OnDestroy()
        {
            if (_matGarter != null) Destroy(_matGarter);
        }
    }

    /// <summary>
    /// One-shot playful snap-coil burst when a Chinese Garter tripwire springs!
    /// </summary>
    public class KikayGarterSnapBurstRunner : MonoBehaviour
    {
        private Transform _ringTr;
        private Material[] _mats;
        private float[] _baseAlphas;
        private float _elapsed;
        private float _duration = 0.72f;

        public void Init(Transform ringTr, Material[] mats, float duration)
        {
            _ringTr = ringTr;
            _mats = mats;
            _duration = Mathf.Max(0.3f, duration);
            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                    _baseAlphas[i] = (_mats[i] != null && _mats[i].HasProperty("_Alpha"))
                        ? _mats[i].GetFloat("_Alpha") : 0.92f;
            }
            if (_ringTr != null)
                _ringTr.localScale = Vector3.one * 0.35f;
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
            // Snappy elastic TWANG! pop with brief 1.09x rebound -> fast-in/slow-out dissolve!
            float popT = Mathf.Clamp01(u / 0.18f);
            float popEase = 1f - Mathf.Pow(1f - popT, 3.4f);
            float elasticBounce = 1f + 0.085f * Mathf.Sin(u * Mathf.PI * 3.5f) * Mathf.Exp(-u * 4.5f);
            float fadeOut = Mathf.Pow(1f - Mathf.SmoothStep(0.28f, 1.0f, u), 1.35f);

            if (_ringTr != null)
            {
                float sc = Mathf.Lerp(0.32f, 1.00f, popEase) * elasticBounce;
                _ringTr.localScale = new Vector3(sc, Mathf.Lerp(0.45f, 1.08f, popEase), sc);
                _ringTr.Rotate(0f, Mathf.Lerp(190f, 35f, u) * dt, 0f, Space.Self);
            }
            if (_mats != null)
            {
                for (int i = 0; i < _mats.Length; i++)
                {
                    var m = _mats[i];
                    if (m != null && m.HasProperty("_Alpha"))
                        m.SetFloat("_Alpha", _baseAlphas[i] * fadeOut);
                }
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
    /// Orbiting rainbow-band ankle tangle handle (SM_FX_Kikay_GarterSnapRing) attached to a garter-tripped BlendTargetBot!
    /// </summary>
    public class KikayGarterSnapHandle : MonoBehaviour
    {
        private BlendTargetBot _bot;
        private GameObject _ringGo;
        private Material _matGarter;
        private Material _matChalk;
        private Material _matPuff;
        private float _elapsed;
        private float _duration;

        public void Initialize(BlendTargetBot bot, float duration, GameObject ringPrefab)
        {
            _bot = bot;
            _duration = Mathf.Max(0.35f, duration);
            _elapsed = 0f;

            _matGarter = KikayVFXFactory.CreateGarterSnapFadeMat("MAT_Kikay_BotSnapGarter_Live");
            _matChalk  = KikayVFXFactory.CreateChalkRoseMat("MAT_Kikay_BotSnapChalk_Live", KikayVFXFactory.ColChalkRoseGold, KikayVFXFactory.ColChalkMagenta, 1.58f, 0.94f);
            _matPuff   = KikayVFXFactory.CreateSoftDustPuffMat("MAT_Kikay_BotSnapPuff_Live", 1.24f, 0.86f);

            if (ringPrefab != null)
            {
                _ringGo = KikayVFXFactory.InstantiateWrapped("FX_Kikay_GarterSnapRing_Bot", ringPrefab, bot.transform);
                _ringGo.transform.localPosition = new Vector3(0f, 0.02f, 0f);
                _ringGo.transform.localScale = Vector3.one * 0.42f;
                KikayVFXFactory.ApplyGarterSnapSubmeshMaterials(_ringGo, _matGarter, _matChalk, _matPuff);
            }
        }

        public void Refresh(float duration)
        {
            _duration = Mathf.Max(0.35f, duration);
            _elapsed = 0f;
        }

        private void Update()
        {
            if (_bot == null || !_bot.IsAlive || !_bot.IsGarterTripped)
            {
                Destroy(this);
                return;
            }
            float dt = Time.deltaTime;
            _elapsed += dt;
            if (_elapsed >= _duration)
            {
                Destroy(this);
                return;
            }

            float fadeIn = Mathf.Clamp01(_elapsed / 0.12f);
            float fadeOut = 1f - Mathf.Clamp01((_elapsed - (_duration - 0.28f)) / 0.28f);
            float env = fadeIn * fadeOut;

            if (_ringGo != null)
            {
                // Vibrant rainbow ankle tangle with lively elastic rubber-band cinch-bounce & shudder!
                _ringGo.transform.Rotate(0f, 76f * dt, 0f, Space.Self);
                float cinchSnap = 1f + 0.14f * Mathf.Exp(-_elapsed * 9.0f) * Mathf.Sin(_elapsed * 42f);
                float shudderX = 1f + 0.070f * Mathf.Sin(Time.time * 24f) * Mathf.Cos(Time.time * 7.5f);
                float shudderZ = 1f - 0.060f * Mathf.Sin(Time.time * 24f) * Mathf.Cos(Time.time * 7.5f);
                float sc = Mathf.Lerp(0.42f, 0.68f, Mathf.SmoothStep(0f, 1f, fadeIn)) * cinchSnap;
                _ringGo.transform.localPosition = new Vector3(0f, 0.02f + 0.02f * Mathf.Abs(Mathf.Sin(Time.time * 10.5f)), 0f);
                _ringGo.transform.localScale = new Vector3(sc * shudderX, sc * 1.15f, sc * shudderZ);
            }

            if (_matGarter != null && _matGarter.HasProperty("_Alpha")) _matGarter.SetFloat("_Alpha", 1.00f * env);
            if (_matChalk != null && _matChalk.HasProperty("_Alpha"))   _matChalk.SetFloat("_Alpha", 0.94f * env);
            if (_matPuff != null && _matPuff.HasProperty("_Alpha"))     _matPuff.SetFloat("_Alpha", 0.86f * env);
        }

        private void OnDestroy()
        {
            if (_ringGo != null) Destroy(_ringGo);
            if (_matGarter != null) Destroy(_matGarter);
            if (_matChalk != null) Destroy(_matChalk);
            if (_matPuff != null) Destroy(_matPuff);
        }
    }

    /// <summary>
    /// Live preview component for Skill 3 Chinese Garter showing twin translucent pegs + stretched colorful band!
    /// </summary>
    public class KikayGarterGhostPreview : MonoBehaviour
    {
        private Transform _pegA;
        private Transform _pegB;
        private Transform _bandTr;
        private LineRenderer _line;
        private Material _matMain;
        private Material _matAccent;
        private Material _matLine;

        public void Init(
            Transform pegA, Transform pegB, Transform bandTr, LineRenderer line,
            Material matMain, Material matAccent, Material matLine)
        {
            _pegA = pegA;
            _pegB = pegB;
            _bandTr = bandTr;
            _line = line;
            _matMain = matMain;
            _matAccent = matAccent;
            _matLine = matLine;
        }

        public void UpdateEndpoints(Vector3 pointA, Vector3 pointB, Vector3 normalA, Vector3 normalB, bool wallA, bool wallB)
        {
            Vector3 delta = pointB - pointA;
            float span = Mathf.Max(0.25f, delta.magnitude);
            Vector3 dirAB = delta / span;

            if (_pegA != null)
            {
                if (wallA && normalA.sqrMagnitude > 0.01f)
                {
                    _pegA.position = pointA - normalA.normalized * 0.14f;
                    _pegA.rotation = Quaternion.FromToRotation(Vector3.up, normalA.normalized);
                }
                else
                {
                    _pegA.position = pointA - Vector3.up * 0.14f;
                    _pegA.rotation = Quaternion.identity;
                }
            }
            if (_pegB != null)
            {
                if (wallB && normalB.sqrMagnitude > 0.01f)
                {
                    _pegB.position = pointB - normalB.normalized * 0.14f;
                    _pegB.rotation = Quaternion.FromToRotation(Vector3.up, normalB.normalized);
                }
                else
                {
                    _pegB.position = pointB - Vector3.up * 0.14f;
                    _pegB.rotation = Quaternion.identity;
                }
            }

            if (_bandTr != null)
            {
                _bandTr.position = (pointA + pointB) * 0.5f;
                Vector3 fwd = Vector3.Cross(dirAB, Vector3.up);
                if (fwd.sqrMagnitude < 1e-4f) fwd = Vector3.forward;
                else fwd.Normalize();
                _bandTr.rotation = Quaternion.LookRotation(fwd, Vector3.Cross(fwd, dirAB).normalized);
                _bandTr.localScale = new Vector3(span, 1.45f, 1.45f);
            }

            if (_line != null)
            {
                _line.positionCount = 2;
                _line.SetPosition(0, pointA);
                _line.SetPosition(1, pointB);
            }
        }

        private void Update()
        {
            float pulse = 0.84f + 0.16f * Mathf.Sin(Time.time * 5.2f);
            if (_matMain != null && _matMain.HasProperty("_Alpha"))
                _matMain.SetFloat("_Alpha", 0.48f * pulse);
            if (_matAccent != null && _matAccent.HasProperty("_Alpha"))
                _matAccent.SetFloat("_Alpha", 0.68f * pulse);
        }

        private void OnDestroy()
        {
            if (_matMain != null) Destroy(_matMain);
            if (_matAccent != null) Destroy(_matAccent);
            if (_matLine != null) Destroy(_matLine);
        }
    }

    public class KikayPreviewRingHandle : MonoBehaviour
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
            transform.Rotate(0f, 24f * Time.deltaTime, 0f, Space.Self);
        }

        private void OnDestroy()
        {
            if (_matChalk != null) Destroy(_matChalk);
            if (_matWash != null) Destroy(_matWash);
        }
    }

    public class KikayPopMarkerHandle : MonoBehaviour
    {
        private Transform _pogTr;
        private Transform _orbTr;
        private Material _matOrb;

        public void Init(Transform pogTr, Transform orbTr, Material matOrb)
        {
            _pogTr = pogTr;
            _orbTr = orbTr;
            _matOrb = matOrb;
        }

        private void Update()
        {
            float dt = Time.deltaTime;
            if (_pogTr != null)
                _pogTr.Rotate(240f * dt, 360f * dt, 0f, Space.Self);
            if (_orbTr != null)
            {
                float s = 0.34f + 0.06f * Mathf.Sin(Time.time * 7.5f);
                _orbTr.localScale = Vector3.one * s;
            }
        }

        private void OnDestroy()
        {
            if (_matOrb != null) Destroy(_matOrb);
        }
    }

    // =========================================================================
    // PROCEDURAL FILIPINO STREET-GAME AUDIO SYNTHESIZER (POGS, PAPER PLANE, GARTER!)
    // =========================================================================

    public static class KikayAudioSynth
    {
        private const int SR = 22050;
        private static AudioClip _clipPogEquip;
        private static AudioClip _clipPogFlip;
        private static AudioClip _clipPogBounce;
        private static AudioClip _clipPogFlashPop;
        private static AudioClip _clipPlaneEquip;
        private static AudioClip _clipPlaneLaunch;
        private static AudioClip _clipPlaneScoutPing;
        private static AudioClip _clipGarterEquip;
        private static AudioClip _clipGarterRotate;
        private static AudioClip _clipGarterPlant;
        private static AudioClip _clipGarterSnapTwang;
        private static AudioClip _clipGarterHit;
        private static AudioClip _clipGarterBreak;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetClips()
        {
            _clipPogEquip = _clipPogFlip = _clipPogBounce = _clipPogFlashPop = null;
            _clipPlaneEquip = _clipPlaneLaunch = _clipPlaneScoutPing = null;
            _clipGarterEquip = _clipGarterRotate = _clipGarterPlant = _clipGarterSnapTwang = _clipGarterHit = _clipGarterBreak = null;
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

        public static void PlayPogEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipPogEquip == null)
            {
                // Crisp laminated cardboard pog tap + tiny holographic sparkle!
                _clipPogEquip = MakeClip("KikayPogEquip", 0.20f, t =>
                {
                    float tap = (Mathf.Sin(t * 2f * Mathf.PI * 1420f) * 0.42f + PseudoNoise(t) * 0.28f) * Mathf.Exp(-t * 58f);
                    float shimmer = Mathf.Sin(t * 2f * Mathf.PI * 2640f) * Mathf.Exp(-t * 22f) * 0.22f;
                    return tap + shimmer;
                });
            }
            src.PlayOneShot(_clipPogEquip, 0.78f);
        }

        public static void PlayPogFlip(AudioSource src)
        {
            if (src == null) return;
            if (_clipPogFlip == null)
            {
                // Crisp thumb coin-flick "TINK-WHIRR!"
                _clipPogFlip = MakeClip("KikayPogFlip", 0.34f, t =>
                {
                    float tink = (Mathf.Sin(t * 2f * Mathf.PI * 2420f) * 0.44f +
                                  Mathf.Sin(t * 2f * Mathf.PI * 3680f) * 0.28f +
                                  PseudoNoise(t) * 0.26f) * Mathf.Exp(-t * 42f);
                    float whirrEnv = Mathf.Clamp01(t / 0.04f) * Mathf.Exp(-t * 6.5f);
                    float spin = 0.55f + 0.45f * Mathf.Sin(t * 2f * Mathf.PI * 34f);
                    float whirr = (Mathf.Sin(t * 2f * Mathf.PI * (780f + t * 520f)) * 0.24f + PseudoNoise(t) * 0.22f) * spin * whirrEnv;
                    return tink + whirr;
                });
            }
            src.PlayOneShot(_clipPogFlip, 0.88f);
        }

        public static void PlayPogBounce(Vector3 pos)
        {
            if (_clipPogBounce == null)
            {
                _clipPogBounce = MakeClip("KikayPogBounce", 0.14f, t =>
                    (Mathf.Sin(t * 2f * Mathf.PI * 1680f) * 0.48f +
                     Mathf.Sin(t * 2f * Mathf.PI * 2890f) * 0.24f +
                     PseudoNoise(t) * 0.28f) * Mathf.Exp(-t * 54f));
            }
            AudioSource.PlayClipAtPoint(_clipPogBounce, pos, 0.72f);
        }

        public static void PlayPogFlashPop(Vector3 pos)
        {
            if (_clipPogFlashPop == null)
            {
                // Shimmering holographic prism chime burst pop!
                _clipPogFlashPop = MakeClip("KikayPogFlashPop", 0.68f, t =>
                {
                    float pop = (Mathf.Sin(t * 2f * Mathf.PI * (520f * Mathf.Exp(-t * 22f) + 180f)) * 0.52f +
                                 PseudoNoise(t) * 0.44f) * Mathf.Exp(-t * 24f);
                    // Bright major-9th prism bell shimmer chord (C6, E6, G6, D7)!
                    float bellEnv = Mathf.Exp(-t * 5.6f);
                    float c1 = Mathf.Sin(t * 2f * Mathf.PI * 1046.5f) * 0.28f;
                    float c2 = Mathf.Sin(t * 2f * Mathf.PI * 1318.5f) * 0.24f;
                    float c3 = Mathf.Sin(t * 2f * Mathf.PI * 1568.0f) * 0.22f;
                    float c4 = Mathf.Sin(t * 2f * Mathf.PI * 2349.3f) * 0.16f * (0.6f + 0.4f * Mathf.Sin(t * 2f * Mathf.PI * 16f));
                    return pop + (c1 + c2 + c3 + c4) * bellEnv;
                });
            }
            AudioSource.PlayClipAtPoint(_clipPogFlashPop, pos, 0.96f);
        }

        public static void PlayPlaneEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipPlaneEquip == null)
            {
                // Crisp folded school-pad paper crease!
                _clipPlaneEquip = MakeClip("KikayPlaneEquip", 0.22f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.22f);
                    float env = Mathf.Sin(u * Mathf.PI);
                    float crease = PseudoNoise(t) * (0.65f + 0.35f * Mathf.Sin(t * 2f * Mathf.PI * 52f)) * env * 0.36f;
                    float flick = t >= 0.08f ? Mathf.Sin((t - 0.08f) * 2f * Mathf.PI * 840f) * Mathf.Exp(-(t - 0.08f) * 44f) * 0.24f : 0f;
                    return crease + flick;
                });
            }
            src.PlayOneShot(_clipPlaneEquip, 0.78f);
        }

        public static void PlayPlaneLaunch(AudioSource src)
        {
            if (src == null) return;
            if (_clipPlaneLaunch == null)
            {
                // Breezy paper-plane glide whistle + silky ribbon flutter!
                _clipPlaneLaunch = MakeClip("KikayPlaneLaunch", 0.40f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.40f);
                    float env = Mathf.Sin(u * Mathf.PI) * Mathf.Exp(-u * 1.15f);
                    float breeze = PseudoNoise(t) * env * 0.38f;
                    float whistle = Mathf.Sin(t * 2f * Mathf.PI * Mathf.Lerp(920f, 1480f, u)) * env * 0.34f;
                    float overtone = Mathf.Sin(t * 2f * Mathf.PI * Mathf.Lerp(1840f, 2220f, u)) * env * 0.14f;
                    return breeze + whistle + overtone;
                });
            }
            src.PlayOneShot(_clipPlaneLaunch, 0.86f);
        }

        public static void PlayPlaneScoutPing(Vector3 pos, bool spottedEnemy = false)
        {
            if (_clipPlaneScoutPing == null)
            {
                // Playful crystalline gossip sonar chime ping!
                _clipPlaneScoutPing = MakeClip("KikayPlaneScoutPing", 0.36f, t =>
                {
                    float p1 = Mathf.Sin(t * 2f * Mathf.PI * 1396.9f) * Mathf.Exp(-t * 11f) * 0.38f;
                    float tau = t - 0.075f;
                    float p2 = tau >= 0f ? Mathf.Sin(tau * 2f * Mathf.PI * 1760.0f) * Mathf.Exp(-tau * 9.5f) * 0.36f : 0f;
                    float airy = PseudoNoise(t) * Mathf.Exp(-t * 26f) * 0.14f;
                    return p1 + p2 + airy;
                });
            }
            AudioSource.PlayClipAtPoint(_clipPlaneScoutPing, pos, spottedEnemy ? 0.92f : 0.60f);
        }

        public static void PlayGarterEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipGarterEquip == null)
            {
                // Elastic rubber-band taut stretch creak!
                _clipGarterEquip = MakeClip("KikayGarterEquip", 0.28f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.28f);
                    float env = Mathf.Sin(u * Mathf.PI);
                    float f = Mathf.Lerp(210f, 440f, u) + 32f * Mathf.Sin(t * 2f * Mathf.PI * 26f);
                    float stretch = Mathf.Sin(t * 2f * Mathf.PI * f) * env * 0.38f;
                    float rub = PseudoNoise(t) * env * 0.14f;
                    return stretch + rub;
                });
            }
            src.PlayOneShot(_clipGarterEquip, 0.80f);
        }

        public static void PlayGarterRotateTick(AudioSource src)
        {
            if (src == null) return;
            if (_clipGarterRotate == null)
            {
                _clipGarterRotate = MakeClip("KikayGarterRotateTick", 0.09f, t =>
                    (Mathf.Sin(t * 2f * Mathf.PI * 920f) * 0.44f + PseudoNoise(t) * 0.18f) * Mathf.Exp(-t * 56f));
            }
            src.PlayOneShot(_clipGarterRotate, 0.68f);
        }

        public static void PlayGarterPlant(AudioSource src)
        {
            if (src == null) return;
            if (_clipGarterPlant == null)
            {
                // Twin wooden pegs pinning + taut elastic rubber hum!
                _clipGarterPlant = MakeClip("KikayGarterPlant", 0.34f, t =>
                {
                    float peg1 = (Mathf.Sin(t * 2f * Mathf.PI * 360f) * 0.48f + PseudoNoise(t) * 0.32f) * Mathf.Exp(-t * 36f);
                    float tau = t - 0.08f;
                    float twang = tau >= 0f
                        ? (Mathf.Sin(tau * 2f * Mathf.PI * (240f + 95f * Mathf.Exp(-tau * 10f))) * 0.46f +
                           Mathf.Sin(tau * 2f * Mathf.PI * 520f) * 0.22f) * Mathf.Exp(-tau * 11f)
                        : 0f;
                    return peg1 + twang;
                });
            }
            src.PlayOneShot(_clipGarterPlant, 0.88f);
        }

        public static void PlayGarterSnapTwang(Vector3 pos)
        {
            if (_clipGarterSnapTwang == null)
            {
                // Juicy iconic elastic "BOING-TWANG!" rubber-band tripwire snap!
                _clipGarterSnapTwang = MakeClip("KikayGarterSnapTwang", 0.58f, t =>
                {
                    float snap = PseudoNoise(t) * Mathf.Exp(-t * 62f) * 0.54f;
                    // Rising-then-wobbling rubber-band pitch bend!
                    float baseF = 185f + 220f * Mathf.Exp(-t * 7.5f) + 55f * Mathf.Sin(t * 2f * Mathf.PI * 22f) * Mathf.Exp(-t * 4.5f);
                    float boing1 = Mathf.Sin(t * 2f * Mathf.PI * baseF) * Mathf.Exp(-t * 5.2f) * 0.62f;
                    float boing2 = Mathf.Sin(t * 2f * Mathf.PI * (baseF * 2.02f)) * Mathf.Exp(-t * 7.8f) * 0.28f;
                    return snap + boing1 + boing2;
                });
            }
            AudioSource.PlayClipAtPoint(_clipGarterSnapTwang, pos, 0.96f);
        }

        public static void PlayGarterHit(Vector3 pos)
        {
            if (_clipGarterHit == null)
            {
                _clipGarterHit = MakeClip("KikayGarterHit", 0.20f, t =>
                    (Mathf.Sin(t * 2f * Mathf.PI * (340f + 120f * Mathf.Exp(-t * 14f))) * 0.52f +
                     PseudoNoise(t) * 0.24f) * Mathf.Exp(-t * 16f));
            }
            AudioSource.PlayClipAtPoint(_clipGarterHit, pos, 0.82f);
        }

        public static void PlayGarterBreak(Vector3 pos)
        {
            if (_clipGarterBreak == null)
            {
                _clipGarterBreak = MakeClip("KikayGarterBreak", 0.26f, t =>
                    (PseudoNoise(t) * 0.52f +
                     Mathf.Sin(t * 2f * Mathf.PI * Mathf.Lerp(540f, 120f, Mathf.Clamp01(t / 0.26f))) * 0.48f) * Mathf.Exp(-t * 14f));
            }
            AudioSource.PlayClipAtPoint(_clipGarterBreak, pos, 0.88f);
        }
    }
}
