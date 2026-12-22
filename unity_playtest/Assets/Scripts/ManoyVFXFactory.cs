using System;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kalyeah.Playtest
{
    /// <summary>
    /// 1:1 Blender-Faithful Authentic Filipino Street-Racer Props & Natural VFX Factory for Hero #6: C09_Manoy
    /// (Seeker — Tag Runner Wind-Up Racer / You're It! Buff / Kariling Tire Roll Crash)!
    /// Loads all 3 watertight hero props (SM_Prop_WindupRacer, SM_Prop_KarilingTire, SM_Prop_KarilingStick)
    /// and all 5 organic sunlit-BRANCH VFX meshes (SM_FX_Manoy_TayaBuffOrbit, SM_FX_Manoy_TayaTagPip,
    /// SM_FX_Manoy_RacerDustTrail, SM_FX_Manoy_KarilingCrash, SM_FX_Manoy_GroundPreviewRing) from
    /// Resources/ManoyVFX/, mapping ALL 16 Blender submesh material slots accurately by exact material name
    /// so ZERO grey fallback materials exist.
    /// Wraps every Blender FBX inside an identity Y-up pivot (InstantiateWrapped) preserving Blender's -90 deg X
    /// axis conversion cleanly.
    /// </summary>
    public static class ManoyVFXFactory
    {
        // Authentic 1990s Filipino Street-Racer & Taya Palette calibrated 1:1 to build_manoy_props_vfx.py for sunlit BRANCH!
        public static readonly Color ColRacerRed        = new Color(0.885f, 0.145f, 0.140f, 1.00f); // nostalgic crimson-scarlet tin racer
        public static readonly Color ColRacerYellow     = new Color(0.995f, 0.830f, 0.140f, 1.00f); // sunshine-yellow double racing stripe
        public static readonly Color ColRacerChrome     = new Color(0.915f, 0.935f, 0.960f, 1.00f); // polished retro jeepney chrome
        public static readonly Color ColRacerWindshield = new Color(0.240f, 0.695f, 0.915f, 1.00f); // glossy tinted aqua cockpit glass
        public static readonly Color ColRacerWheels     = new Color(0.180f, 0.180f, 0.195f, 1.00f); // dark rubber fallback (Col vertex-colored!)
        public static readonly Color ColKeyGold         = new Color(0.985f, 0.775f, 0.215f, 1.00f); // gleaming brass clockwork wind-up key

        public static readonly Color ColTireRubber      = new Color(0.165f, 0.160f, 0.168f, 1.00f); // weathered charcoal street tire
        public static readonly Color ColTireChalkWhite  = new Color(0.975f, 0.960f, 0.925f, 1.00f); // hand-painted matte chalk-white dash
        public static readonly Color ColRacerOrange     = new Color(0.985f, 0.445f, 0.110f, 1.00f); // vivid street-racer tangerine dash

        public static readonly Color ColBambooStraw     = new Color(0.845f, 0.745f, 0.440f, 1.00f); // sun-cured Filipino bamboo culm
        public static readonly Color ColGripTapeRed     = new Color(0.845f, 0.155f, 0.160f, 1.00f); // Filipino athletic crimson cloth grip tape

        public static readonly Color ColTayaOrange      = new Color(0.990f, 0.395f, 0.095f, 1.00f); // fiery tangerine street-chalk edge
        public static readonly Color ColTayaGold        = new Color(1.000f, 0.765f, 0.215f, 1.00f); // luminous sunlit tangerine-gold core
        public static readonly Color ColTayaCream       = new Color(1.000f, 0.945f, 0.680f, 1.00f); // bright sunlit golden-cream center spark
        public static readonly Color ColWindAmber       = new Color(1.000f, 0.655f, 0.230f, 1.00f); // warm sunlit tangerine breeze ribbon
        public static readonly Color ColWindSun         = new Color(1.000f, 0.890f, 0.520f, 1.00f); // sun-caught golden-apricot wind sheen

        public static readonly Color ColPipCore         = new Color(1.000f, 0.800f, 0.240f, 1.00f); // plump glowing amber-gold TAYA pip core
        public static readonly Color ColPipRim          = new Color(0.945f, 0.275f, 0.095f, 1.00f); // bold fiery tangerine-crimson pip rim

        public static readonly Color ColDustWarm        = new Color(0.845f, 0.750f, 0.635f, 1.00f); // warm Manila concrete-sandstone underside
        public static readonly Color ColDustMid         = new Color(0.935f, 0.855f, 0.745f, 1.00f); // dusty sunlit ochre sidewalk haze
        public static readonly Color ColDustCream       = new Color(0.996f, 0.960f, 0.885f, 1.00f); // sunlit cream-apricot dust puff crown
        public static readonly Color ColStreakEdge      = new Color(0.885f, 0.485f, 0.220f, 1.00f); // burnt-orange tire scuff streak edge
        public static readonly Color ColStreakCore      = new Color(0.985f, 0.775f, 0.460f, 1.00f); // sunlit dusty golden-ochre skid core

        // Native Blender dimensions & VFX outer radii (metres, matching build_manoy_props_vfx.py V2)
        public const float NATIVE_PREVIEW_RADIUS    = 2.00f;
        public const float NATIVE_CRASH_RADIUS      = 1.80f;
        public const float NATIVE_BUFF_ORBIT_RADIUS = 0.55f; // Lush vibrant sunlit You're It buff orbit!
        public const float RACER_WHEEL_RADIUS       = 0.028f; // 28.0mm native wheel radius on RacerAxleFront/Rear!
        public const float KARILING_TIRE_RADIUS     = 0.280f; // 0.560m outer diameter in Y-Z plane!
        public const float KARILING_STICK_TIP_LEN   = 0.720f; // grip (0,0,0) -> forked Y-cradle tip at +0.720m!

        // Cached FBX prefabs
        private static GameObject _prefabWindupRacer;
        private static GameObject _prefabKarilingTire;
        private static GameObject _prefabKarilingStick;
        private static GameObject _prefabTayaBuffOrbit;
        private static GameObject _prefabTayaTagPip;
        private static GameObject _prefabRacerDustTrail;
        private static GameObject _prefabKarilingCrash;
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

        // Cached shared opaque hero-prop & medallion materials (ZERO grey fallback across all 16 slots!)
        private static Material _matRacerBody;
        private static Material _matRacerChrome;
        private static Material _matRacerWindshield;
        private static Material _matRacerWheels;
        private static Material _matWindupKeyGold;
        private static Material _matTireRubber;
        private static Material _matTireChalkStripe;
        private static Material _matBambooPole;
        private static Material _matGripTapeRed;
        private static Material _matTayaPipCore;
        private static Material _matTayaPipRim;

        private static bool _loaded;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStaticsOnPlay()
        {
            _loaded = false;
            _prefabWindupRacer = null;
            _prefabKarilingTire = null;
            _prefabKarilingStick = null;
            _prefabTayaBuffOrbit = null;
            _prefabTayaTagPip = null;
            _prefabRacerDustTrail = null;
            _prefabKarilingCrash = null;
            _prefabGroundPreviewRing = null;

            _matRacerBody = null;
            _matRacerChrome = null;
            _matRacerWindshield = null;
            _matRacerWheels = null;
            _matWindupKeyGold = null;
            _matTireRubber = null;
            _matTireChalkStripe = null;
            _matBambooPole = null;
            _matGripTapeRed = null;
            _matTayaPipCore = null;
            _matTayaPipRim = null;
        }

        public static void EnsureLoaded()
        {
            if (_loaded && _matRacerBody != null) return;
            _loaded = true;

            _prefabWindupRacer       = Resources.Load<GameObject>("ManoyVFX/SM_Prop_WindupRacer");
            _prefabKarilingTire      = Resources.Load<GameObject>("ManoyVFX/SM_Prop_KarilingTire");
            _prefabKarilingStick     = Resources.Load<GameObject>("ManoyVFX/SM_Prop_KarilingStick");
            _prefabTayaBuffOrbit     = Resources.Load<GameObject>("ManoyVFX/SM_FX_Manoy_TayaBuffOrbit");
            _prefabTayaTagPip        = Resources.Load<GameObject>("ManoyVFX/SM_FX_Manoy_TayaTagPip");
            _prefabRacerDustTrail    = Resources.Load<GameObject>("ManoyVFX/SM_FX_Manoy_RacerDustTrail");
            _prefabKarilingCrash     = Resources.Load<GameObject>("ManoyVFX/SM_FX_Manoy_KarilingCrash");
            _prefabGroundPreviewRing = Resources.Load<GameObject>("ManoyVFX/SM_FX_Manoy_GroundPreviewRing");

            _shToonChar       = Shader.Find("KALYEAH/ToonCharacterURP");
            _shUrpLit         = Shader.Find("Universal Render Pipeline/Lit");
            _shChalkStroke    = Shader.Find("KALYEAH/NardaChalkStrokeURP");
            _shMistAura       = Shader.Find("KALYEAH/JumongNaturalMistAuraURP");
            _shCelVfx         = Shader.Find("KALYEAH/NardaCelVFXURP");
            _shFluffyCloud    = Shader.Find("KALYEAH/NardaV5FluffyCloudURP");
            _shParticlesUnlit = Shader.Find("Universal Render Pipeline/Particles/Unlit");
            _shSpritesDefault = Shader.Find("Sprites/Default");
            _shUnlitFallback  = Shader.Find("Universal Render Pipeline/Unlit") ?? _shSpritesDefault;

            // --- Hero Prop 1: SM_Prop_WindupRacer (RacerBody, RacerChrome, RacerWindshield, RacerWheels, WindupKeyGold) ---
            // Crimson-scarlet chassis + sunshine-yellow double racing stripes + cream side flashes baked in Blender `Col`!
            _matRacerBody = CreateVertexColorPropMat(
                "MAT_Prop_Manoy_RacerBody",
                fallbackCol: ColRacerRed,
                coreTint: new Color(0.98f, 0.96f, 0.94f, 1f),
                midTint:  new Color(1.08f, 1.05f, 1.02f, 1f),
                rimTint:  new Color(1.24f, 1.18f, 1.06f, 1f),
                coreInt: 1.12f, midInt: 1.26f, rimInt: 1.54f);

            _matRacerChrome = CreateToonSolidMat(
                "MAT_Prop_Manoy_RacerChrome",
                baseCol: ColRacerChrome,
                shadowTint: new Color(0.42f, 0.48f, 0.60f, 1f),
                rimCol: Color.white,
                emissionCol: new Color(0.14f, 0.14f, 0.12f, 1f),
                metallic: 0.88f, smoothness: 0.88f, specStrength: 1.56f, rimStrength: 0.88f,
                outlineWidth: 0.0008f, outlineCol: new Color(0.18f, 0.20f, 0.26f, 1f));

            _matRacerWindshield = CreateToonSolidMat(
                "MAT_Prop_Manoy_RacerWindshield",
                baseCol: ColRacerWindshield,
                shadowTint: new Color(0.08f, 0.28f, 0.56f, 1f),
                rimCol: new Color(0.84f, 0.96f, 1.00f, 1f),
                emissionCol: new Color(0.06f, 0.16f, 0.24f, 1f),
                metallic: 0.12f, smoothness: 0.92f, specStrength: 1.48f, rimStrength: 0.90f,
                outlineWidth: 0.0008f, outlineCol: new Color(0.06f, 0.18f, 0.34f, 1f));

            // Chunky dark rubber tires + bright sunshine-yellow hubcaps + chrome center lug baked in Blender `Col`!
            _matRacerWheels = CreateVertexColorPropMat(
                "MAT_Prop_Manoy_RacerWheels",
                fallbackCol: ColRacerWheels,
                coreTint: new Color(0.96f, 0.95f, 0.94f, 1f),
                midTint:  new Color(1.06f, 1.05f, 1.03f, 1f),
                rimTint:  new Color(1.20f, 1.16f, 1.08f, 1f),
                coreInt: 1.10f, midInt: 1.24f, rimInt: 1.46f);

            _matWindupKeyGold = CreateToonSolidMat(
                "MAT_Prop_Manoy_WindupKeyGold",
                baseCol: ColKeyGold,
                shadowTint: new Color(0.58f, 0.34f, 0.04f, 1f),
                rimCol: ColTayaCream,
                emissionCol: new Color(0.24f, 0.14f, 0.02f, 1f),
                metallic: 0.90f, smoothness: 0.86f, specStrength: 1.54f, rimStrength: 0.86f,
                outlineWidth: 0.0009f, outlineCol: new Color(0.32f, 0.18f, 0.03f, 1f));

            // --- Hero Prop 2: SM_Prop_KarilingTire (TireRubber, TireChalkStripe) ---
            // Weathered charcoal tire + warm Manila street-dust scuffs on tread lugs baked in Blender `Col`!
            _matTireRubber = CreateVertexColorPropMat(
                "MAT_Prop_Manoy_TireRubber",
                fallbackCol: ColTireRubber,
                coreTint: new Color(0.94f, 0.92f, 0.90f, 1f),
                midTint:  new Color(1.06f, 1.03f, 0.99f, 1f),
                rimTint:  new Color(1.24f, 1.16f, 1.04f, 1f),
                coreInt: 1.14f, midInt: 1.28f, rimInt: 1.56f);

            // Alternating hand-painted chalk-white & vivid street-racer orange sidewall racing dashes baked in `Col`!
            _matTireChalkStripe = CreateVertexColorPropMat(
                "MAT_Prop_Manoy_TireChalkStripe",
                fallbackCol: ColRacerOrange,
                coreTint: new Color(1.00f, 0.98f, 0.96f, 1f),
                midTint:  new Color(1.10f, 1.08f, 1.04f, 1f),
                rimTint:  new Color(1.24f, 1.20f, 1.12f, 1f),
                coreInt: 1.18f, midInt: 1.32f, rimInt: 1.56f);

            // --- Hero Prop 3: SM_Prop_KarilingStick (BambooPole, GripTapeRed) ---
            // Sun-cured olive-tan & golden-straw bamboo culm + 4 dark nodes + carved hardwood Y-cradle baked in `Col`!
            _matBambooPole = CreateVertexColorPropMat(
                "MAT_Prop_Manoy_BambooPole",
                fallbackCol: ColBambooStraw,
                coreTint: new Color(0.96f, 0.94f, 0.90f, 1f),
                midTint:  new Color(1.06f, 1.04f, 0.98f, 1f),
                rimTint:  new Color(1.20f, 1.15f, 1.04f, 1f),
                coreInt: 1.10f, midInt: 1.22f, rimInt: 1.44f);

            _matGripTapeRed = CreateToonSolidMat(
                "MAT_Prop_Manoy_GripTapeRed",
                baseCol: ColGripTapeRed,
                shadowTint: new Color(0.42f, 0.04f, 0.05f, 1f),
                rimCol: ColTayaCream,
                emissionCol: new Color(0.08f, 0.01f, 0.01f, 1f),
                metallic: 0.04f, smoothness: 0.34f, specStrength: 0.42f, rimStrength: 0.56f,
                outlineWidth: 0.0009f, outlineCol: new Color(0.28f, 0.03f, 0.04f, 1f));

            // --- Watertight Medallion VFX: SM_FX_Manoy_TayaTagPip (TayaPipCore, TayaPipRim) ---
            _matTayaPipCore = CreateVertexColorPropMat(
                "MAT_FX_Manoy_TayaPipCore",
                fallbackCol: ColPipCore,
                coreTint: new Color(1.02f, 0.98f, 0.90f, 1f),
                midTint:  new Color(1.18f, 1.12f, 0.98f, 1f),
                rimTint:  new Color(1.42f, 1.30f, 1.06f, 1f),
                coreInt: 1.42f, midInt: 1.66f, rimInt: 2.04f);

            _matTayaPipRim = CreateToonSolidMat(
                "MAT_FX_Manoy_TayaPipRim",
                baseCol: ColPipRim,
                shadowTint: new Color(0.52f, 0.08f, 0.02f, 1f),
                rimCol: ColTayaCream,
                emissionCol: new Color(0.46f, 0.14f, 0.02f, 1f),
                metallic: 0.20f, smoothness: 0.78f, specStrength: 1.32f, rimStrength: 0.92f,
                outlineWidth: 0.0009f, outlineCol: new Color(0.36f, 0.05f, 0.01f, 1f));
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
        // MATERIAL BUILDERS (ALL 16 MANOY SLOTS — ZERO GREY FALLBACKS!)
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
        /// Opaque (or alpha-fadeable) vertex-colored hero prop material via NardaCelVFXURP Mode 0
        /// (multiplies Blender `Col` vertex colors with a crisp sunlit 3-stop Fresnel ramp!).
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
                m.SetFloat("_FresnelPower", 1.12f);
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
                matName, fallbackCol, fallbackCol * 0.55f, ColTayaCream, Color.black,
                0f, 0.35f, 0.42f, 0.44f, 0.0009f, fallbackCol * 0.28f);
        }

        public static Material CreateChalkTangerineMat(string matName, Color chalkCore, Color edgeCol, float strength = 1.62f, float alpha = 0.96f)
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

        public static Material CreateWarmWindRibbonMat(string matName, float strength = 1.68f, float alpha = 0.86f)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 3f); // Silky tapered sunlit breeze ribbon
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", ColWindAmber);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", ColWindSun);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 4.5f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", 1.85f);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(ColWindAmber.r, ColWindAmber.g, ColWindAmber.b, alpha));
            return m;
        }

        public static Material CreateDustCloudMat(string matName, float strength = 1.18f, float alpha = 0.86f)
        {
            EnsureLoaded();
            if (_shFluffyCloud != null)
            {
                var m = new Material(_shFluffyCloud) { name = matName };
                m.SetColor("_LeftMintColor",   ColDustWarm);
                m.SetColor("_MidSeafoamColor", ColDustMid);
                m.SetColor("_CrownCreamColor", ColDustCream);
                m.SetColor("_RightGoldColor",  ColWindSun);
                m.SetColor("_ShadowTint",      new Color(0.68f, 0.56f, 0.44f, 1f));
                m.SetFloat("_Strength",        strength);
                m.SetFloat("_Alpha",           alpha);
                m.SetFloat("_FeatherPow",      1.42f);
                m.SetFloat("_ScrollSpeed",     0.85f);
                m.SetFloat("_PulseAmp",        0.024f);
                m.SetFloat("_GradBias",        0.05f);
                m.SetFloat("_IsWindow",        0f);
                return m;
            }
            var fb = new Material(_shMistAura ?? _shParticlesUnlit ?? _shUnlitFallback) { name = matName };
            if (fb.HasProperty("_VfxMode"))    fb.SetFloat("_VfxMode", 4f);
            if (fb.HasProperty("_ColorA"))     fb.SetColor("_ColorA", ColDustWarm);
            if (fb.HasProperty("_ColorB"))     fb.SetColor("_ColorB", ColDustCream);
            if (fb.HasProperty("_Strength"))   fb.SetFloat("_Strength", strength);
            if (fb.HasProperty("_Alpha"))      fb.SetFloat("_Alpha", alpha);
            if (fb.HasProperty("_NoiseScale")) fb.SetFloat("_NoiseScale", 4.6f);
            if (fb.HasProperty("_DriftSpeed")) fb.SetFloat("_DriftSpeed", 0.90f);
            if (fb.HasProperty("_BaseColor"))  fb.SetColor("_BaseColor", new Color(ColDustCream.r, ColDustCream.g, ColDustCream.b, alpha));
            return fb;
        }

        public static Material CreatePreviewWashMat(string matName, Color innerCol, Color outerCol, float strength = 1.24f, float alpha = 0.28f)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 1f); // Seamless filled radial ground wash (ZERO center hole!)
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", innerCol);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", outerCol);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 3.6f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", 0.55f);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(innerCol.r, innerCol.g, innerCol.b, alpha));
            return m;
        }

        public static Material CreateLanePreviewLineMat()
        {
            EnsureLoaded();
            var m = new Material(_shSpritesDefault ?? _shUnlitFallback) { name = "MAT_Manoy_LanePreviewLine" };
            if (m.HasProperty("_Color")) m.SetColor("_Color", Color.white);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", Color.white);
            return m;
        }

        // =====================================================================
        // HERO PROPS: WIND-UP RACER, KARILING TIRE, KARILING BAMBOO STICK
        // =====================================================================

        /// <summary>
        /// AAA Valorant/Deadlock 3-Beat VFX Alpha Envelope:
        ///   Beat 1 [0..inEnd]     : Snappy anticipation pop-in (fast ease-out)
        ///   Beat 2 [inEnd..hold]  : Punchy peak clarity hold (full 1.0 opacity)
        ///   Beat 3 [hold..1]      : Fast-in / exponential slow-out fade (zero lingering clutter!)
        /// </summary>
        public static float EvaluateThreeBeatAlpha(float u, float inEnd = 0.12f, float holdEnd = 0.28f, float decayPow = 1.85f)
        {
            u = Mathf.Clamp01(u);
            if (u < inEnd)
            {
                float t = u / Mathf.Max(0.001f, inEnd);
                return 1f - Mathf.Pow(1f - t, 3f);
            }
            if (u <= holdEnd)
                return 1f;
            float f = Mathf.Clamp01((u - holdEnd) / Mathf.Max(0.001f, 1f - holdEnd));
            return Mathf.Pow(1f - f, decayPow);
        }

        /// <summary>
        /// AAA 3-Beat VFX Scale Envelope: snappy anticipation overshoot -> clean peak lock -> gentle outward settle.
        /// </summary>
        public static float EvaluateThreeBeatScale(
            float u, float startScale, float peakScale, float settleScale, float endScale,
            float inEnd = 0.14f, float holdEnd = 0.30f)
        {
            u = Mathf.Clamp01(u);
            if (u < inEnd)
            {
                float t = u / Mathf.Max(0.001f, inEnd);
                return Mathf.Lerp(startScale, peakScale, 1f - Mathf.Pow(1f - t, 3f));
            }
            if (u < holdEnd)
            {
                float t = (u - inEnd) / Mathf.Max(0.001f, holdEnd - inEnd);
                return Mathf.Lerp(peakScale, settleScale, Mathf.SmoothStep(0f, 1f, t));
            }
            float f = (u - holdEnd) / Mathf.Max(0.001f, 1f - holdEnd);
            return Mathf.Lerp(settleScale, endScale, 1f - Mathf.Pow(1f - f, 1.8f));
        }

        /// <summary>
        /// Spawns Manoy's multi-part animatable 90s Filipino Wind-Up Toy Jeepney-Racer (SM_Prop_WindupRacer:
        /// RacerChassis + RacerKeySpinner + RacerAxleFront + RacerAxleRear) with all 5 submesh slots mapped
        /// and ManoyWindupRacerLiveAnim attached for live key cranking/unwinding, circumference-matched 4-wheel spin,
        /// and playful springy chassis rattle! Nose points Unity +Z forward and bottom wheels sit cleanly at y = 0.
        /// </summary>
        public static GameObject SpawnWindupRacer(Transform parent, float scale = 1.0f)
        {
            EnsureLoaded();
            var root = new GameObject("PROP_Manoy_WindupRacer");
            root.transform.SetParent(parent, false);
            root.transform.localPosition = Vector3.zero;
            root.transform.localRotation = Quaternion.identity;
            root.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);

            if (_prefabWindupRacer != null)
            {
                // Blender SM_Prop_WindupRacer builds nose along +Y -> FBX maps +Y to Unity -Z; Y+180 aligns nose to +Z!
                var innerWrap = InstantiateWrapped("SM_Prop_WindupRacer_Aligned", _prefabWindupRacer, root.transform);
                innerWrap.transform.localRotation = Quaternion.Euler(0f, 180f, 0f);
                ApplyNamedSubmeshMaterials(innerWrap, new[]
                {
                    ("RacerBody",       _matRacerBody),
                    ("RacerChrome",     _matRacerChrome),
                    ("RacerWindshield", _matRacerWindshield),
                    ("RacerWheels",     _matRacerWheels),
                    ("WindupKeyGold",   _matWindupKeyGold),
                }, castShadows: true);
            }
            else
            {
                var fb = GameObject.CreatePrimitive(PrimitiveType.Cube);
                UnityEngine.Object.Destroy(fb.GetComponent<Collider>());
                fb.name = "PROP_Manoy_WindupRacer_Fallback";
                fb.transform.SetParent(root.transform, false);
                fb.transform.localPosition = new Vector3(0f, 0.055f, 0f);
                fb.transform.localScale = new Vector3(0.145f, 0.110f, 0.240f);
                fb.GetComponent<Renderer>().sharedMaterial = _matRacerBody;
            }

            var liveAnim = root.AddComponent<ManoyWindupRacerLiveAnim>();
            liveAnim.Init(root.transform);
            return root;
        }

        /// <summary>
        /// Spawns Manoy's repurposed Filipino rubber Kariling tire (SM_Prop_KarilingTire) centered at (0,0,0)
        /// in the vertical rolling plane so `transform.Rotate(Vector3.right, rollDeg, Space.Self)` rolls cleanly
        /// forward along Unity +Z with flashing chalk-white & racer-orange sidewall stripes!
        /// </summary>
        public static GameObject SpawnKarilingTire(Transform parent, float scale = 1.0f)
        {
            EnsureLoaded();
            GameObject go;
            if (_prefabKarilingTire != null)
            {
                go = InstantiateWrapped("PROP_Manoy_KarilingTire", _prefabKarilingTire, parent);
                ApplyNamedSubmeshMaterials(go, new[]
                {
                    ("TireRubber",      _matTireRubber),
                    ("TireChalkStripe", _matTireChalkStripe),
                }, castShadows: true);
            }
            else
            {
                go = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                UnityEngine.Object.Destroy(go.GetComponent<Collider>());
                go.name = "PROP_Manoy_KarilingTire_Fallback";
                go.transform.SetParent(parent, false);
                go.transform.localRotation = Quaternion.Euler(0f, 0f, 90f);
                go.transform.localScale = new Vector3(0.56f, 0.045f, 0.56f);
                go.GetComponent<Renderer>().sharedMaterial = _matTireRubber;
            }
            go.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);
            return go;
        }

        /// <summary>
        /// Spawns Manoy's Filipino Kariling bamboo pusher stick (SM_Prop_KarilingStick) with red athletic grip tape
        /// at origin (0,0,0) and forked Y-cradle tip reaching strictly forward along Unity +Z!
        /// </summary>
        public static GameObject SpawnKarilingStick(Transform parent, float scale = 1.0f)
        {
            EnsureLoaded();
            var root = new GameObject("PROP_Manoy_KarilingStick");
            root.transform.SetParent(parent, false);
            root.transform.localPosition = Vector3.zero;
            root.transform.localRotation = Quaternion.identity;
            root.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);

            if (_prefabKarilingStick != null)
            {
                // Blender SM_Prop_KarilingStick builds shaft from grip (0,0,0) along +Y -> Y+180 aligns Y-cradle along +Z!
                var innerWrap = InstantiateWrapped("SM_Prop_KarilingStick_Aligned", _prefabKarilingStick, root.transform);
                innerWrap.transform.localRotation = Quaternion.Euler(0f, 180f, 0f);
                ApplyNamedSubmeshMaterials(innerWrap, new[]
                {
                    ("BambooPole",  _matBambooPole),
                    ("GripTapeRed", _matGripTapeRed),
                }, castShadows: true);
            }
            else
            {
                var fb = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                UnityEngine.Object.Destroy(fb.GetComponent<Collider>());
                fb.name = "PROP_Manoy_KarilingStick_Fallback";
                fb.transform.SetParent(root.transform, false);
                fb.transform.localPosition = new Vector3(0f, 0f, 0.34f);
                fb.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
                fb.transform.localScale = new Vector3(0.026f, 0.38f, 0.026f);
                fb.GetComponent<Renderer>().sharedMaterial = _matBambooPole;
            }
            return root;
        }

        /// <summary>
        /// Spawns a single plump glowing amber-tangerine TAYA tag medallion (SM_FX_Manoy_TayaTagPip).
        /// </summary>
        public static GameObject SpawnTayaTagPip(Transform parent, float scale = 1.0f, Material overrideCore = null, Material overrideRim = null)
        {
            EnsureLoaded();
            Material mCore = overrideCore != null ? overrideCore : _matTayaPipCore;
            Material mRim  = overrideRim  != null ? overrideRim  : _matTayaPipRim;
            GameObject go;
            if (_prefabTayaTagPip != null)
            {
                go = InstantiateWrapped("FX_Manoy_TayaTagPip", _prefabTayaTagPip, parent);
                ApplyNamedSubmeshMaterials(go, new[]
                {
                    ("TayaPipCore", mCore),
                    ("TayaPipRim",  mRim),
                }, castShadows: false);
            }
            else
            {
                go = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                UnityEngine.Object.Destroy(go.GetComponent<Collider>());
                go.name = "FX_Manoy_TayaTagPip_Fallback";
                go.transform.SetParent(parent, false);
                go.transform.localScale = Vector3.one * 0.11f;
                go.GetComponent<Renderer>().sharedMaterial = mCore;
            }
            go.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);
            return go;
        }

        // =====================================================================
        // LIVE SKILL VFX RUNNERS (YOU'RE IT BUFF, TAG POP, DUST TRAIL, CRASH!)
        // =====================================================================

        /// <summary>
        /// Skill 2 You're It! Buff Visual: attaches lush vibrant SM_FX_Manoy_TayaBuffOrbit around Manoy's torso
        /// (y = 0.56 m) PLUS 3 plump glowing orbiting SM_FX_Manoy_TayaTagPip medallions spaced 120 deg apart at 0.54 m!
        /// </summary>
        public static ManoyTayaBuffVisual SpawnTayaBuffVisual(Transform manoyRoot)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Manoy_YoureItBuff_Live");
            root.transform.SetParent(manoyRoot, false);
            root.transform.localPosition = new Vector3(0f, 0.56f, 0f);
            root.transform.localRotation = Quaternion.identity;
            root.transform.localScale = Vector3.one;

            var matChalk = CreateChalkTangerineMat("MAT_FX_Manoy_BuffChalk_Live", ColTayaGold, ColTayaOrange, strength: 1.78f, alpha: 0.94f);
            var matWind  = CreateWarmWindRibbonMat("MAT_FX_Manoy_BuffWind_Live", strength: 1.82f, alpha: 0.86f);

            GameObject orbitGo = null;
            if (_prefabTayaBuffOrbit != null)
            {
                orbitGo = InstantiateWrapped("SM_FX_Manoy_TayaBuffOrbit_Mesh", _prefabTayaBuffOrbit, root.transform);
                ApplyNamedSubmeshMaterials(orbitGo, new[]
                {
                    ("ChalkTangerineRing", matChalk),
                    ("WarmWindRibbon",     matWind),
                }, castShadows: false);
            }

            var pips = new Transform[3];
            for (int i = 0; i < 3; i++)
            {
                var pip = SpawnTayaTagPip(root.transform, scale: 1.12f);
                pip.name = $"TayaTagPip_{i + 1}";
                pips[i] = pip.transform;
            }

            var lGo = new GameObject("LGT_Manoy_YoureItBuff");
            lGo.transform.SetParent(root.transform, false);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColTayaGold;
            lgt.range = 3.4f;
            lgt.intensity = 1.75f;

            var vis = root.AddComponent<ManoyTayaBuffVisual>();
            vis.Init(orbitGo != null ? orbitGo.transform : null, pips, matChalk, matWind, lgt);
            return vis;
        }

        /// <summary>
        /// Bright golden-tangerine TAYA tag pop burst spawned on consumed pips, tagged Tirador hits, and Tag Runner finds!
        /// </summary>
        public static GameObject SpawnTagHitPop(Vector3 worldPos, float scale = 1.0f)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Manoy_TagHitPop_Live");
            root.transform.position = worldPos;
            root.transform.rotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);

            var matChalk = CreateChalkTangerineMat("MAT_FX_Manoy_TagPopChalk_Live", ColTayaCream, ColTayaOrange, strength: 2.05f, alpha: 0.96f);
            var matWind  = CreateWarmWindRibbonMat("MAT_FX_Manoy_TagPopWind_Live", strength: 2.00f, alpha: 0.90f);
            var matPipCore = CreateVertexColorPropMat(
                "MAT_FX_Manoy_TagPopPipCore_Live", ColPipCore,
                new Color(1.05f, 1.00f, 0.92f, 1f), new Color(1.24f, 1.16f, 1.00f, 1f), new Color(1.48f, 1.34f, 1.08f, 1f),
                1.52f, 1.78f, 2.25f, alphaFadeable: true);
            var matPipRim = CreateVertexColorPropMat(
                "MAT_FX_Manoy_TagPopPipRim_Live", ColPipRim,
                new Color(1.05f, 0.96f, 0.90f, 1f), new Color(1.22f, 1.08f, 0.94f, 1f), new Color(1.42f, 1.24f, 1.02f, 1f),
                1.38f, 1.62f, 2.02f, alphaFadeable: true);

            GameObject ringGo = null;
            if (_prefabTayaBuffOrbit != null)
            {
                ringGo = InstantiateWrapped("SM_FX_Manoy_TagPopRing_Mesh", _prefabTayaBuffOrbit, root.transform);
                ApplyNamedSubmeshMaterials(ringGo, new[]
                {
                    ("ChalkTangerineRing", matChalk),
                    ("WarmWindRibbon",     matWind),
                }, castShadows: false);
            }

            var pipGo = SpawnTayaTagPip(root.transform, scale: 1.45f, overrideCore: matPipCore, overrideRim: matPipRim);

            var lGo = new GameObject("LGT_Manoy_TagPop");
            lGo.transform.SetParent(root.transform, false);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColTayaGold;
            lgt.range = 4.6f;
            lgt.intensity = 4.8f;

            var runner = root.AddComponent<ManoyTagHitPopRunner>();
            runner.Init(
                ringGo != null ? ringGo.transform : null,
                pipGo != null ? pipGo.transform : null,
                new[] { matChalk, matWind, matPipCore, matPipRim },
                lgt,
                Mathf.Max(0.35f, scale),
                duration: 0.54f);
            return root;
        }

        /// <summary>
        /// Spawns a lush, vibrant backlit SM_FX_Manoy_RacerDustTrail billowing Manila sidewalk dust & tire-scuff plume
        /// with snappy 3-beat timing behind Manoy's zooming wind-up racer and rolling Kariling tire!
        /// </summary>
        public static GameObject SpawnRacerDustTrail(Vector3 pos, Quaternion rot, float scale = 0.65f)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Manoy_RacerDustTrail_Live");
            root.transform.position = pos + Vector3.up * 0.015f;
            root.transform.rotation = rot;

            var matDust   = CreateDustCloudMat("MAT_FX_Manoy_DustCloud_Live", strength: 1.24f, alpha: 0.86f);
            var matStreak = CreateChalkTangerineMat("MAT_FX_Manoy_ChalkDustStreak_Live", ColStreakCore, ColStreakEdge, strength: 1.34f, alpha: 0.88f);

            GameObject dustGo = null;
            if (_prefabRacerDustTrail != null)
            {
                // Rotate inner wrapper Y+180 deg so compact leading puffs align with travel +Z and billowing tail trails behind -Z!
                dustGo = InstantiateWrapped("SM_FX_Manoy_RacerDustTrail_Mesh", _prefabRacerDustTrail, root.transform);
                dustGo.transform.localRotation = Quaternion.Euler(0f, 180f, 0f);
                ApplyNamedSubmeshMaterials(dustGo, new[]
                {
                    ("DustCloud",       matDust),
                    ("ChalkDustStreak", matStreak),
                }, castShadows: false);
            }

            var runner = root.AddComponent<ManoyDustTrailRunner>();
            runner.Init(dustGo != null ? dustGo.transform : null, new[] { matDust, matStreak }, Mathf.Max(0.25f, scale), duration: 0.54f);
            return root;
        }

        /// <summary>
        /// Skill 3 Kariling Crash Burst: lush explosive 3-beat comic impact expanding SM_FX_Manoy_KarilingCrash
        /// over 0.86s with sunlit backlit street dust + bold tangerine skid chalk rings + sweeping tumble gusts!
        /// </summary>
        public static GameObject SpawnKarilingCrashBurst(Vector3 pos, float scale = 1.0f)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Manoy_KarilingCrash_Live");
            root.transform.position = pos + Vector3.up * 0.02f;
            root.transform.rotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);

            var matDust  = CreateDustCloudMat("MAT_FX_Manoy_CrashDust_Live", strength: 1.28f, alpha: 0.92f);
            var matChalk = CreateChalkTangerineMat("MAT_FX_Manoy_CrashChalk_Live", ColTayaGold, ColTayaOrange, strength: 1.84f, alpha: 0.96f);
            var matWind  = CreateWarmWindRibbonMat("MAT_FX_Manoy_CrashWind_Live", strength: 1.88f, alpha: 0.90f);

            GameObject crashGo = null;
            if (_prefabKarilingCrash != null)
            {
                crashGo = InstantiateWrapped("SM_FX_Manoy_KarilingCrash_Mesh", _prefabKarilingCrash, root.transform);
                ApplyNamedSubmeshMaterials(crashGo, new[]
                {
                    ("DustCloud",          matDust),
                    ("ChalkTangerineRing", matChalk),
                    ("WarmWindRibbon",     matWind),
                }, castShadows: false);
            }

            var lGo = new GameObject("LGT_Manoy_KarilingCrash");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.55f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColTayaOrange;
            lgt.range = 6.4f * Mathf.Max(0.5f, scale);
            lgt.intensity = 6.6f;

            var runner = root.AddComponent<ManoyKarilingCrashRunner>();
            runner.Init(crashGo != null ? crashGo.transform : null, new[] { matDust, matChalk, matWind }, lgt, Mathf.Max(0.4f, scale), duration: 0.86f);
            return root;
        }

        /// <summary>
        /// Grounded tangerine-gold hand-drawn chalk preview ring (SM_FX_Manoy_GroundPreviewRing, native 2.0m radius)
        /// scaled cleanly to `radius`!
        /// </summary>
        public static GameObject SpawnGroundPreviewRing(Transform parent, float radius)
        {
            EnsureLoaded();
            float r = Mathf.Max(0.4f, radius);
            var ring = InstantiateWrapped("FX_Manoy_GroundPreviewRing", _prefabGroundPreviewRing, parent);
            float xzScale = r / NATIVE_PREVIEW_RADIUS;
            ring.transform.localScale = new Vector3(xzScale, 1.0f, xzScale);

            var matChalk = CreateChalkTangerineMat("MAT_FX_Manoy_PreviewChalk", ColTayaGold, ColTayaOrange, strength: 1.66f, alpha: 0.95f);
            var matWash  = CreatePreviewWashMat("MAT_FX_Manoy_PreviewWash", ColTayaCream, ColTayaOrange, strength: 1.28f, alpha: 0.26f);

            ApplyNamedSubmeshMaterials(ring, new[]
            {
                ("ChalkTangerineRing", matChalk),
                ("PreviewWash",        matWash),
            }, castShadows: false);

            var handle = ring.AddComponent<ManoyPreviewRingHandle>();
            handle.Init(matChalk, matWash);
            return ring;
        }
    }

    // =========================================================================
    // LIVE PROP ANIMATOR: MULTI-PART 90s WIND-UP RACER (KEY + 4 WHEELS + RATTLE!)
    // =========================================================================

    /// <summary>
    /// Live multi-part animator for SM_Prop_WindupRacer (RacerChassis + RacerKeySpinner + RacerAxleFront + RacerAxleRear):
    ///   - EquipCranking : 2 crisp ratcheting brass-key crank turns synced to Manoy's right fingers & ratchet clicks!
    ///   - HoldBuzzing   : Eager mainspring escapement jitter on brass key, subtle wheel twitches, springy chassis buzz!
    ///   - LaunchCrouch  : Planted flat on concrete with high-tension key hum ready to launch!
    ///   - Zooming       : Brass key unwinds rapidly along exact tilted shaft axis, all 4 wheels spin 1:1 with exact
    ///                     circumference (ZERO tire slide!), and tin-racer chassis rattles/banks/tilts independently!
    /// </summary>
    public class ManoyWindupRacerLiveAnim : MonoBehaviour
    {
        private Transform _chassisTr;
        private Transform _keyTr;
        private Transform _axleFrontTr;
        private Transform _axleRearTr;

        private Vector3 _chassisBasePos;
        private Quaternion _chassisBaseRot = Quaternion.identity;
        private Vector3 _chassisUpAxis = Vector3.forward;
        private Vector3 _chassisFwdAxis = Vector3.up;
        private Vector3 _chassisRightAxis = Vector3.left;

        private Quaternion _keyBaseRot = Quaternion.identity;
        private Quaternion _frontBaseRot = Quaternion.identity;
        private Quaternion _rearBaseRot = Quaternion.identity;
        private float _frontAxleSign = 1f;
        private float _rearAxleSign = 1f;

        private float _keySpinDeg;
        private float _wheelRollDeg;
        private float _zoomElapsed;
        private float _smoothBank;
        private float _smoothPitch;

        public void Init(Transform racerRoot)
        {
            foreach (var tr in GetComponentsInChildren<Transform>(true))
            {
                if (tr.name == "RacerChassis") _chassisTr = tr;
                else if (tr.name == "RacerKeySpinner") _keyTr = tr;
                else if (tr.name == "RacerAxleFront") _axleFrontTr = tr;
                else if (tr.name == "RacerAxleRear") _axleRearTr = tr;
            }

            if (_chassisTr != null)
            {
                _chassisBasePos = _chassisTr.localPosition;
                _chassisBaseRot = _chassisTr.localRotation;
                Transform cParent = _chassisTr.parent != null ? _chassisTr.parent : racerRoot;
                _chassisUpAxis    = cParent.InverseTransformDirection(racerRoot.up).normalized;
                _chassisFwdAxis   = cParent.InverseTransformDirection(racerRoot.forward).normalized;
                _chassisRightAxis = cParent.InverseTransformDirection(racerRoot.right).normalized;
            }

            if (_keyTr != null)
                _keyBaseRot = _keyTr.localRotation;

            if (_axleFrontTr != null)
            {
                _frontBaseRot = _axleFrontTr.localRotation;
                _frontAxleSign = Vector3.Dot(_axleFrontTr.right, racerRoot.right) >= 0f ? 1f : -1f;
            }

            if (_axleRearTr != null)
            {
                _rearBaseRot = _axleRearTr.localRotation;
                _rearAxleSign = Vector3.Dot(_axleRearTr.right, racerRoot.right) >= 0f ? 1f : -1f;
            }

            ResetPose();
        }

        public void ResetPose()
        {
            _keySpinDeg = 0f;
            _wheelRollDeg = 0f;
            _zoomElapsed = 0f;
            _smoothBank = 0f;
            _smoothPitch = 0f;
            ApplyTransforms(0f, 0f, 0f);
        }

        /// <summary>
        /// Drives 2 crisp ratcheting brass-key crank bursts during Racer_Equip (synced to audio click bursts!).
        /// </summary>
        public void SetEquipCranking(float equipElapsed)
        {
            // Burst 1 (0.04..0.22s): +180 deg in 3 tactile ratchet clicks; Burst 2 (0.25..0.46s): +180 deg!
            float b1 = EvaluateRatchetBurst(equipElapsed, 0.04f, 0.22f);
            float b2 = EvaluateRatchetBurst(equipElapsed, 0.25f, 0.46f);
            float totalCrankDeg = (b1 + b2) * 185f;
            float settleJitter = equipElapsed > 0.46f ? Mathf.Sin(equipElapsed * 38f) * 3.5f : 0f;
            _keySpinDeg = totalCrankDeg + settleJitter;

            // Sympathetic tiny wheel twitch & tin-chassis recoil on each crank!
            float crankPulse = (equipElapsed >= 0.04f && equipElapsed <= 0.22f) || (equipElapsed >= 0.25f && equipElapsed <= 0.46f)
                ? Mathf.Sin(equipElapsed * 62f) : 0f;
            _wheelRollDeg = crankPulse * 9f;
            ApplyTransforms(Mathf.Abs(crankPulse) * 0.0020f, crankPulse * 2.2f, -crankPulse * 1.4f);
        }

        /// <summary>
        /// Drives eager mainspring escapement buzz while Manoy cradles the wound racer in Racer_HoldLoop!
        /// </summary>
        public void SetHoldBuzzing(float t)
        {
            // Pent-up clockwork key ticks & trembles eagerly wanting to unwind!
            float escapement = Mathf.Sin(t * 36f) * 5.8f + Mathf.Sin(t * 68f) * 2.2f;
            _keySpinDeg = 370f + escapement;

            // Wheels do tiny eager rolling micro-twitches!
            _wheelRollDeg = Mathf.Sin(t * 28f) * 7.5f;

            // Playful tin-toy suspension hum!
            float buzzY = Mathf.Abs(Mathf.Sin(t * 34f)) * 0.0026f;
            float buzzRoll = Mathf.Sin(t * 31f) * 2.6f;
            float buzzPitch = Mathf.Cos(t * 24f) * 1.3f;
            ApplyTransforms(buzzY, buzzRoll, buzzPitch);
        }

        /// <summary>
        /// High-tension planted crouch right before Manoy flicks the racer down the Manila street!
        /// </summary>
        public void SetLaunchCrouch(float castElapsed)
        {
            float hum = Mathf.Sin(castElapsed * 48f);
            _keySpinDeg = 370f + hum * 4.5f;
            _wheelRollDeg = hum * 6.0f;
            ApplyTransforms(Mathf.Abs(hum) * 0.0018f, hum * 1.8f, -1.8f);
        }

        /// <summary>
        /// Drives live grounded street-sprint mechanics: rapid key unwind, 1:1 circumference wheel roll,
        /// and playful springy 90s tin-toy chassis rattle + banking lean + lock-on turbo tilt!
        /// </summary>
        public void StepZooming(float dt, float stepDist, float worldScale, float bankSign, bool isLockedOn, float progress01)
        {
            _zoomElapsed += dt;

            // 1. Exact circumference-matched 4-wheel spin (ZERO sliding!)
            float wheelRad = Mathf.Max(0.01f, ManoyVFXFactory.RACER_WHEEL_RADIUS * Mathf.Max(0.1f, worldScale));
            _wheelRollDeg += (stepDist / wheelRad) * Mathf.Rad2Deg;

            // 2. Brass wind-up key unwinding briskly (surging extra fast on Prowler lock-on chase!)
            float unwindDegPerSec = isLockedOn
                ? -980f
                : Mathf.Lerp(-760f, -400f, Mathf.Clamp01(progress01));
            _keySpinDeg += unwindDegPerSec * dt;

            // 3. Springy tin-racer chassis rattle, sharp corner lean & lock-on turbo nose-lift (wheels stay grounded!)
            float targetBank = -bankSign * (isLockedOn ? 12.5f : 9.5f);
            float targetPitch = isLockedOn ? -4.8f : -1.4f;
            float lerpK = 1f - Mathf.Exp(-dt * 14f);
            _smoothBank = Mathf.Lerp(_smoothBank, targetBank, lerpK);
            _smoothPitch = Mathf.Lerp(_smoothPitch, targetPitch, lerpK);

            float rattleY = Mathf.Abs(Mathf.Sin(_zoomElapsed * 34f)) * (isLockedOn ? 0.0095f : 0.0062f);
            float rattleRoll = Mathf.Sin(_zoomElapsed * 29f) * (isLockedOn ? 4.4f : 2.9f);
            float rattlePitch = Mathf.Sin(_zoomElapsed * 21f) * (isLockedOn ? 1.4f : 0.8f);

            ApplyTransforms(rattleY, _smoothBank + rattleRoll, _smoothPitch + rattlePitch);
        }

        private static float EvaluateRatchetBurst(float t, float tStart, float tEnd)
        {
            if (t <= tStart) return 0f;
            if (t >= tEnd) return 1f;
            float u = Mathf.Clamp01((t - tStart) / Mathf.Max(0.01f, tEnd - tStart));
            // 3 crisp mechanical ratchet clicks per crank burst!
            float scaled = u * 3f;
            int step = Mathf.FloorToInt(scaled);
            float frac = scaled - step;
            float snap = 1f - Mathf.Pow(1f - frac, 3f);
            return Mathf.Clamp01((step + snap) / 3f);
        }

        private void ApplyTransforms(float bounceY, float rollDeg, float pitchDeg)
        {
            if (_chassisTr != null)
            {
                _chassisTr.localPosition = _chassisBasePos + _chassisUpAxis * bounceY;
                Quaternion qPitch = Quaternion.AngleAxis(pitchDeg, _chassisRightAxis);
                Quaternion qRoll  = Quaternion.AngleAxis(rollDeg, _chassisFwdAxis);
                _chassisTr.localRotation = qPitch * qRoll * _chassisBaseRot;
            }

            if (_keyTr != null)
            {
                // Local Z is strictly the exact tilted brass clockwork shaft axis!
                _keyTr.localRotation = _keyBaseRot * Quaternion.Euler(0f, 0f, _keySpinDeg);
            }

            if (_axleFrontTr != null)
            {
                _axleFrontTr.localRotation = _frontBaseRot * Quaternion.Euler(_frontAxleSign * _wheelRollDeg, 0f, 0f);
            }

            if (_axleRearTr != null)
            {
                _axleRearTr.localRotation = _rearBaseRot * Quaternion.Euler(_rearAxleSign * _wheelRollDeg, 0f, 0f);
            }
        }
    }

    // =========================================================================
    // LIVE FX COMPONENTS (TAYA BUFF ORBIT + 3 PIPS, TAG POP, DUST, CRASH!)
    // =========================================================================

    /// <summary>
    /// Skill 2 You're It! live orbiting buff aura attached cleanly at waist/lower-torso height (y = 0.45 m,
    /// strictly below Manoy's shoulders & TPS crosshair!):
    /// spins sleek SM_FX_Manoy_TayaBuffOrbit + 3 evenly spaced (120 deg) SM_FX_Manoy_TayaTagPip tokens at 0.45 m radius!
    /// Calling SetRemainingPips(3 -> 2 -> 1 -> 0) pops consumed pips off with a bright golden burst!
    /// </summary>
    public class ManoyTayaBuffVisual : MonoBehaviour
    {
        private const float PIP_ORBIT_RADIUS = 0.54f;

        private Transform _orbitTr;
        private Transform[] _pips;
        private Material _matChalk;
        private Material _matWind;
        private Light _light;

        private int _remainingPips = 3;
        private float _orbitAngle;
        private float _elapsed;
        private bool _fadingOut;
        private float _fadeTimer;

        public void Init(Transform orbitTr, Transform[] pips, Material matChalk, Material matWind, Light light)
        {
            _orbitTr = orbitTr;
            _pips = pips;
            _matChalk = matChalk;
            _matWind = matWind;
            _light = light;
            _remainingPips = 3;
            _orbitAngle = 0f;
            _elapsed = 0f;
            _fadingOut = false;
            _fadeTimer = 0f;

            if (_orbitTr != null)
                _orbitTr.localScale = Vector3.one * 0.25f;
            UpdatePipPositions(0f);
        }

        public void SetRemainingPips(int count)
        {
            int clamped = Mathf.Clamp(count, 0, 3);
            if (_pips != null)
            {
                for (int i = clamped; i < _remainingPips && i < _pips.Length; i++)
                {
                    if (_pips[i] != null && _pips[i].gameObject.activeSelf)
                    {
                        ManoyVFXFactory.SpawnTagHitPop(_pips[i].position, scale: 0.56f);
                        _pips[i].gameObject.SetActive(false);
                    }
                }
                for (int i = 0; i < clamped && i < _pips.Length; i++)
                {
                    if (_pips[i] != null && !_pips[i].gameObject.activeSelf)
                        _pips[i].gameObject.SetActive(true);
                }
            }
            _remainingPips = clamped;
        }

        public void FadeOutAndDestroy()
        {
            if (_fadingOut) return;
            _fadingOut = true;
            _fadeTimer = 0.24f;
        }

        private void Update()
        {
            float dt = Time.deltaTime;
            _elapsed += dt;

            // Snappy 3-beat pop-in overshoot (0 -> 0.18s) settling cleanly to 1.0!
            float popIn = _elapsed < 0.18f
                ? ManoyVFXFactory.EvaluateThreeBeatScale(_elapsed / 0.18f, 0.25f, 1.07f, 1.00f, 1.00f, 0.55f, 1.0f)
                : 1.0f;
            float alphaEnv = Mathf.Clamp01(1f - Mathf.Pow(1f - Mathf.Clamp01(_elapsed / 0.14f), 3f));

            if (_fadingOut)
            {
                _fadeTimer -= dt;
                if (_fadeTimer <= 0f)
                {
                    Destroy(gameObject);
                    return;
                }
                float f = Mathf.Clamp01(_fadeTimer / 0.24f);
                float expFade = Mathf.Pow(f, 1.85f);
                popIn *= Mathf.Lerp(0.45f, 1.0f, f);
                alphaEnv *= expFade;
            }

            // Energetic spin rate ramps cleanly as remaining tag shots count down (3 -> 2 -> 1)!
            float spinSpeed = _remainingPips <= 1 ? 185f : (_remainingPips == 2 ? 150f : 122f);
            _orbitAngle += spinSpeed * dt;

            if (_orbitTr != null)
            {
                float sc = popIn * (1f + 0.025f * Mathf.Sin(_elapsed * 7.0f));
                _orbitTr.localScale = Vector3.one * sc;
                _orbitTr.localRotation = Quaternion.Euler(
                    Mathf.Sin(_elapsed * 3.0f) * 5.5f,
                    _orbitAngle * 1.12f,
                    Mathf.Cos(_elapsed * 2.5f) * 5.0f);
            }

            UpdatePipPositions(popIn);

            if (_matChalk != null && _matChalk.HasProperty("_Alpha")) _matChalk.SetFloat("_Alpha", 0.94f * alphaEnv);
            if (_matWind  != null && _matWind.HasProperty("_Alpha"))  _matWind.SetFloat("_Alpha", 0.86f * alphaEnv);
            if (_light != null)
                _light.intensity = (1.20f + 0.36f * _remainingPips) * alphaEnv;
        }

        private void UpdatePipPositions(float scaleEnv)
        {
            if (_pips == null) return;
            float sc = Mathf.Lerp(0.20f, 1.14f, Mathf.Clamp01(scaleEnv));
            for (int i = 0; i < _pips.Length; i++)
            {
                var p = _pips[i];
                if (p == null || !p.gameObject.activeSelf) continue;
                float deg = _orbitAngle + i * 120f;
                float rad = deg * Mathf.Deg2Rad;
                float bobY = Mathf.Sin(_elapsed * 5.2f + i * 2.094f) * 0.062f;
                float r = PIP_ORBIT_RADIUS * (0.94f + 0.06f * Mathf.Cos(_elapsed * 4.0f + i));
                p.localPosition = new Vector3(Mathf.Cos(rad) * r, bobY, Mathf.Sin(rad) * r);
                p.localRotation = Quaternion.Euler(10f * Mathf.Sin(_elapsed * 4.5f + i), -deg + _elapsed * 110f, 0f);
                p.localScale = Vector3.one * sc;
            }
        }

        private void OnDestroy()
        {
            if (_matChalk != null) Destroy(_matChalk);
            if (_matWind != null) Destroy(_matWind);
        }
    }

    /// <summary>
    /// Punchy 3-beat golden-tangerine star-medallion pop for tagged Tirador hits, consumed pips, and Tag Runner finds!
    /// </summary>
    public class ManoyTagHitPopRunner : MonoBehaviour
    {
        private Transform _ringTr;
        private Transform _pipTr;
        private Material[] _mats;
        private float[] _baseAlphas;
        private Light _light;
        private float _scaleMul = 1.0f;
        private float _elapsed;
        private float _duration = 0.48f;

        public void Init(Transform ringTr, Transform pipTr, Material[] mats, Light light, float scaleMul, float duration)
        {
            _ringTr = ringTr;
            _pipTr = pipTr;
            _mats = mats;
            _light = light;
            _scaleMul = Mathf.Max(0.35f, scaleMul);
            _duration = Mathf.Max(0.25f, duration);

            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                    _baseAlphas[i] = (_mats[i] != null && _mats[i].HasProperty("_Alpha"))
                        ? _mats[i].GetFloat("_Alpha") : 0.92f;
            }
            if (_ringTr != null) _ringTr.localScale = Vector3.one * (0.22f * _scaleMul);
            if (_pipTr != null) _pipTr.localScale = Vector3.one * (0.32f * _scaleMul);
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

            // AAA 3-beat timing: snappy anticipation -> punchy peak -> exponential slow-out fade!
            float alphaEnv = ManoyVFXFactory.EvaluateThreeBeatAlpha(u, inEnd: 0.10f, holdEnd: 0.26f, decayPow: 1.95f);

            if (_ringTr != null)
            {
                float rSc = ManoyVFXFactory.EvaluateThreeBeatScale(u, 0.24f, 1.32f, 1.24f, 1.48f, 0.14f, 0.28f) * _scaleMul;
                _ringTr.localScale = Vector3.one * rSc;
                _ringTr.Rotate(20f * dt, Mathf.Lerp(320f, 80f, u) * dt, 0f, Space.Self);
            }

            if (_pipTr != null)
            {
                float pSc = ManoyVFXFactory.EvaluateThreeBeatScale(u, 0.34f, 1.72f, 1.48f, 0.55f, 0.14f, 0.30f) * _scaleMul;
                _pipTr.localScale = Vector3.one * pSc;
                _pipTr.localPosition = new Vector3(0f, Mathf.Sin(u * Mathf.PI) * 0.22f * _scaleMul, 0f);
                _pipTr.Rotate(0f, 420f * dt, 0f, Space.Self);
            }

            if (_mats != null)
            {
                for (int i = 0; i < _mats.Length; i++)
                {
                    var m = _mats[i];
                    if (m != null && m.HasProperty("_Alpha"))
                        m.SetFloat("_Alpha", _baseAlphas[i] * alphaEnv);
                }
            }

            if (_light != null)
                _light.intensity = 4.4f * Mathf.Exp(-u * 6.2f);
        }

        private void OnDestroy()
        {
            if (_mats == null) return;
            for (int i = 0; i < _mats.Length; i++)
                if (_mats[i] != null) Destroy(_mats[i]);
        }
    }

    /// <summary>
    /// Crisp 3-beat fading curved sidewalk skid-dust crescent behind Manoy's zooming wind-up racer & Kariling tire!
    /// </summary>
    public class ManoyDustTrailRunner : MonoBehaviour
    {
        private Transform _dustTr;
        private Material[] _mats;
        private float[] _baseAlphas;
        private float _scaleMul = 0.56f;
        private float _elapsed;
        private float _duration = 0.44f;

        public void Init(Transform dustTr, Material[] mats, float scaleMul, float duration)
        {
            _dustTr = dustTr;
            _mats = mats;
            _scaleMul = Mathf.Max(0.25f, scaleMul);
            _duration = Mathf.Max(0.22f, duration);

            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                    _baseAlphas[i] = (_mats[i] != null && _mats[i].HasProperty("_Alpha"))
                        ? _mats[i].GetFloat("_Alpha") : 0.65f;
            }
            if (_dustTr != null)
                _dustTr.localScale = Vector3.one * (0.48f * _scaleMul);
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

            float alphaEnv = ManoyVFXFactory.EvaluateThreeBeatAlpha(u, inEnd: 0.12f, holdEnd: 0.24f, decayPow: 1.90f);
            float puffSc   = ManoyVFXFactory.EvaluateThreeBeatScale(u, 0.52f, 1.04f, 1.00f, 1.18f, 0.15f, 0.28f);

            if (_dustTr != null)
            {
                float xz = puffSc * _scaleMul;
                float y  = Mathf.Lerp(0.68f, 1.06f, 1f - Mathf.Pow(1f - u, 2f)) * _scaleMul;
                _dustTr.localScale = new Vector3(xz, y, xz);
                _dustTr.localPosition = new Vector3(0f, u * 0.055f * _scaleMul, 0f);
            }

            if (_mats != null)
            {
                for (int i = 0; i < _mats.Length; i++)
                {
                    var m = _mats[i];
                    if (m != null && m.HasProperty("_Alpha"))
                        m.SetFloat("_Alpha", _baseAlphas[i] * alphaEnv);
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
    /// Skill 3 Kariling Crash Burst Runner: AAA 3-beat hollow-center expansion (snappy anticipation -> punchy peak
    /// -> fast-in/exponential slow-out fade over 0.74s) with zero center clutter!
    /// </summary>
    public class ManoyKarilingCrashRunner : MonoBehaviour
    {
        private Transform _crashTr;
        private Material[] _mats;
        private float[] _baseAlphas;
        private Light _light;
        private float _scaleMul = 1.0f;
        private float _elapsed;
        private float _duration = 0.74f;

        public void Init(Transform crashTr, Material[] mats, Light light, float scaleMul, float duration)
        {
            _crashTr = crashTr;
            _mats = mats;
            _light = light;
            _scaleMul = Mathf.Max(0.4f, scaleMul);
            _duration = Mathf.Max(0.32f, duration);

            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                    _baseAlphas[i] = (_mats[i] != null && _mats[i].HasProperty("_Alpha"))
                        ? _mats[i].GetFloat("_Alpha") : 0.76f;
            }
            if (_crashTr != null)
                _crashTr.localScale = Vector3.one * (0.28f * _scaleMul);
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

            float alphaEnv = ManoyVFXFactory.EvaluateThreeBeatAlpha(u, inEnd: 0.10f, holdEnd: 0.28f, decayPow: 2.05f);
            float xzSc     = ManoyVFXFactory.EvaluateThreeBeatScale(u, 0.30f, 1.08f, 1.02f, 1.18f, 0.14f, 0.30f);
            float ySc      = ManoyVFXFactory.EvaluateThreeBeatScale(u, 0.42f, 1.12f, 1.00f, 1.06f, 0.14f, 0.30f);

            if (_crashTr != null)
            {
                _crashTr.localScale = new Vector3(xzSc * _scaleMul, ySc * _scaleMul, xzSc * _scaleMul);
                _crashTr.Rotate(0f, Mathf.Lerp(130f, 22f, u) * dt, 0f, Space.Self);
            }

            if (_mats != null)
            {
                for (int i = 0; i < _mats.Length; i++)
                {
                    var m = _mats[i];
                    if (m != null && m.HasProperty("_Alpha"))
                        m.SetFloat("_Alpha", _baseAlphas[i] * alphaEnv);
                }
            }

            if (_light != null)
                _light.intensity = 6.6f * Mathf.Exp(-u * 5.2f);
        }

        private void OnDestroy()
        {
            if (_mats == null) return;
            for (int i = 0; i < _mats.Length; i++)
                if (_mats[i] != null) Destroy(_mats[i]);
        }
    }

    public class ManoyPreviewRingHandle : MonoBehaviour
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
            transform.Rotate(0f, 28f * Time.deltaTime, 0f, Space.Self);
        }

        private void OnDestroy()
        {
            if (_matChalk != null) Destroy(_matChalk);
            if (_matWash != null) Destroy(_matWash);
        }
    }

    // =========================================================================
    // PROCEDURAL FILIPINO STREET-RACER & KARILING AUDIO SYNTHESIZER
    // =========================================================================

    public static class ManoyAudioSynth
    {
        private const int SR = 22050;
        private static AudioClip _clipRacerWindup;
        private static AudioClip _clipRacerLaunch;
        private static AudioClip _clipRacerLockChirp;
        private static AudioClip _clipRacerTagHorn;
        private static AudioClip _clipTayaBuffCast;
        private static AudioClip _clipTayaTagPop;
        private static AudioClip _clipKarilingEquip;
        private static AudioClip _clipKarilingPush;
        private static AudioClip _clipKarilingCrash;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetClips()
        {
            _clipRacerWindup = _clipRacerLaunch = _clipRacerLockChirp = _clipRacerTagHorn = null;
            _clipTayaBuffCast = _clipTayaTagPop = null;
            _clipKarilingEquip = _clipKarilingPush = _clipKarilingCrash = null;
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
        /// Crisp plastic/brass clockwork wind-up ratcheting "CLICK-CLICK-CLICK!" (2 energetic crank bursts!).
        /// </summary>
        public static void PlayRacerWindupEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipRacerWindup == null)
            {
                float[] clickTimes = { 0.04f, 0.095f, 0.15f, 0.25f, 0.305f, 0.36f };
                _clipRacerWindup = MakeClip("ManoyRacerWindup", 0.46f, t =>
                {
                    float acc = 0f;
                    for (int k = 0; k < clickTimes.Length; k++)
                    {
                        float dt = t - clickTimes[k];
                        if (dt >= 0f && dt < 0.055f)
                        {
                            float freq = 1480f + k * 145f;
                            float click = (Mathf.Sin(dt * 2f * Mathf.PI * freq) * 0.44f +
                                           Mathf.Sin(dt * 2f * Mathf.PI * (freq * 1.62f)) * 0.26f +
                                           PseudoNoise(t) * 0.26f) * Mathf.Exp(-dt * 95f);
                            acc += click;
                        }
                    }
                    // Tiny metallic spring tension hum after cranking
                    float hum = t > 0.34f ? Mathf.Sin(t * 2f * Mathf.PI * 420f) * Mathf.Exp(-(t - 0.34f) * 16f) * 0.16f : 0f;
                    return acc + hum;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipRacerWindup, 0.84f);
        }

        /// <summary>
        /// Speedy clockwork toy-racer whirring spring zoom + playful tire zip!
        /// </summary>
        public static void PlayRacerLaunchZoom(AudioSource src)
        {
            if (src == null) return;
            if (_clipRacerLaunch == null)
            {
                _clipRacerLaunch = MakeClip("ManoyRacerLaunch", 0.56f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.56f);
                    float env = Mathf.Clamp01(t / 0.03f) * Mathf.Exp(-u * 2.1f);
                    // Rising gear-box toy motor whirr + plastic ratchet buzz!
                    float motorF = Mathf.Lerp(260f, 640f, Mathf.Pow(u, 0.55f));
                    float gearPulse = 0.62f + 0.38f * Mathf.Sin(t * 2f * Mathf.PI * Mathf.Lerp(32f, 58f, u));
                    float whirr = (Mathf.Sin(t * 2f * Mathf.PI * motorF) * 0.38f +
                                   Mathf.Sin(t * 2f * Mathf.PI * (motorF * 2.02f)) * 0.24f) * gearPulse * env;
                    float zip = PseudoNoise(t) * Mathf.Exp(-t * 14f) * 0.26f;
                    return whirr + zip;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipRacerLaunch, 0.88f);
        }

        /// <summary>
        /// Quick alert toy-car lock-on rev-chirp when Tag Runner spots an enemy in its forward cone!
        /// </summary>
        public static void PlayRacerLockChirp(Vector3 pos)
        {
            if (_clipRacerLockChirp == null)
            {
                _clipRacerLockChirp = MakeClip("ManoyRacerLockChirp", 0.24f, t =>
                {
                    float f = Mathf.Lerp(680f, 1280f, Mathf.Clamp01(t / 0.18f));
                    float env = Mathf.Sin(Mathf.Clamp01(t / 0.24f) * Mathf.PI) * Mathf.Exp(-t * 4.5f);
                    return (Mathf.Sin(t * 2f * Mathf.PI * f) * 0.48f +
                            Mathf.Sin(t * 2f * Mathf.PI * (f * 1.5f)) * 0.22f) * env;
                });
            }
            AudioSource.PlayClipAtPoint(_clipRacerLockChirp, pos, 0.84f);
        }

        /// <summary>
        /// Cheeky double-beep toy jeepney horn-chirp ("BEEP-BEEP!") + bright tag pop when Tag Runner tags an enemy!
        /// </summary>
        public static void PlayRacerHornChirpTag(Vector3 pos)
        {
            if (_clipRacerTagHorn == null)
            {
                _clipRacerTagHorn = MakeClip("ManoyRacerTagHorn", 0.48f, t =>
                {
                    float b1 = (t >= 0.00f && t < 0.13f)
                        ? (Mathf.Sin(t * 2f * Mathf.PI * 880f) * 0.40f +
                           Mathf.Sin(t * 2f * Mathf.PI * 1108.7f) * 0.28f +
                           Mathf.Sin(t * 2f * Mathf.PI * 1760f) * 0.16f) * Mathf.Sin((t / 0.13f) * Mathf.PI)
                        : 0f;
                    float t2 = t - 0.16f;
                    float b2 = (t2 >= 0.00f && t2 < 0.19f)
                        ? (Mathf.Sin(t2 * 2f * Mathf.PI * 1046.5f) * 0.44f +
                           Mathf.Sin(t2 * 2f * Mathf.PI * 1318.5f) * 0.30f +
                           Mathf.Sin(t2 * 2f * Mathf.PI * 2093.0f) * 0.18f) * Mathf.Sin((t2 / 0.19f) * Mathf.PI)
                        : 0f;
                    float pop = PseudoNoise(t) * Mathf.Exp(-t * 45f) * 0.34f;
                    return b1 + b2 + pop;
                });
            }
            AudioSource.PlayClipAtPoint(_clipRacerTagHorn, pos, 0.96f);
        }

        /// <summary>
        /// Punchy "TAG!" palm-slap onto slingshot fork + bright 3-pip golden chime charge!
        /// </summary>
        public static void PlayTayaBuffCast(AudioSource src)
        {
            if (src == null) return;
            if (_clipTayaBuffCast == null)
            {
                _clipTayaBuffCast = MakeClip("ManoyTayaBuffCast", 0.46f, t =>
                {
                    // Crisp open-palm slap onto wooden Tirador fork!
                    float slap = (PseudoNoise(t) * 0.56f + Mathf.Sin(t * 2f * Mathf.PI * 310f) * 0.42f) * Mathf.Exp(-t * 42f);
                    // Rising 3-pip sunlit chime triad (F5 -> A5 -> C6) representing 3 tag shots!
                    float c1 = t >= 0.04f ? Mathf.Sin((t - 0.04f) * 2f * Mathf.PI * 698.5f)  * Mathf.Exp(-(t - 0.04f) * 11f) * 0.28f : 0f;
                    float c2 = t >= 0.11f ? Mathf.Sin((t - 0.11f) * 2f * Mathf.PI * 880.0f)  * Mathf.Exp(-(t - 0.11f) * 10f) * 0.30f : 0f;
                    float c3 = t >= 0.18f ? Mathf.Sin((t - 0.18f) * 2f * Mathf.PI * 1046.5f) * Mathf.Exp(-(t - 0.18f) * 8.5f) * 0.34f : 0f;
                    return slap + c1 + c2 + c3;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipTayaBuffCast, 0.90f);
        }

        /// <summary>
        /// Crisp golden pip-pop ding on marked You're It! Tirador hits (pitches up cleanly on 2 -> 1 -> 0 remaining!).
        /// </summary>
        public static void PlayTayaTagPopDing(Vector3 pos, int remainingPips)
        {
            if (_clipTayaTagPop == null)
            {
                _clipTayaTagPop = MakeClip("ManoyTayaTagPop", 0.32f, t =>
                {
                    float pop = PseudoNoise(t) * Mathf.Exp(-t * 58f) * 0.32f;
                    float d1 = Mathf.Sin(t * 2f * Mathf.PI * 1174.7f) * Mathf.Exp(-t * 12f) * 0.42f;
                    float tau = t - 0.055f;
                    float d2 = tau >= 0f ? Mathf.Sin(tau * 2f * Mathf.PI * 1760.0f) * Mathf.Exp(-tau * 10f) * 0.40f : 0f;
                    return pop + d1 + d2;
                });
            }
            AudioSource.PlayClipAtPoint(_clipTayaTagPop, pos, remainingPips == 0 ? 0.98f : 0.88f);
        }

        /// <summary>
        /// Hollow rubber bicycle tire bounce/whump + crisp bamboo pusher stick tap!
        /// </summary>
        public static void PlayKarilingEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipKarilingEquip == null)
            {
                _clipKarilingEquip = MakeClip("ManoyKarilingEquip", 0.34f, t =>
                {
                    // Hollow rubber tire thump on concrete!
                    float fRub = 148f * Mathf.Exp(-t * 14f) + 64f;
                    float whump = Mathf.Sin(t * 2f * Mathf.PI * fRub) * Mathf.Exp(-t * 16f) * 0.62f;
                    // Crisp bamboo culm test-tap against rear tread at 0.16s!
                    float tau = t - 0.16f;
                    float clack = tau >= 0f
                        ? (Mathf.Sin(tau * 2f * Mathf.PI * 820f) * 0.44f +
                           Mathf.Sin(tau * 2f * Mathf.PI * 1340f) * 0.24f +
                           PseudoNoise(t) * 0.22f) * Mathf.Exp(-tau * 46f)
                        : 0f;
                    return whump + clack;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipKarilingEquip, 0.88f);
        }

        /// <summary>
        /// Energetic bamboo stick slap launch + rolling rubber tire street hum!
        /// </summary>
        public static void PlayKarilingPushLaunch(AudioSource src)
        {
            if (src == null) return;
            if (_clipKarilingPush == null)
            {
                _clipKarilingPush = MakeClip("ManoyKarilingPush", 0.58f, t =>
                {
                    // Sharp bamboo whack launching the tire!
                    float whack = (Mathf.Sin(t * 2f * Mathf.PI * 620f) * 0.46f +
                                   Mathf.Sin(t * 2f * Mathf.PI * 1120f) * 0.24f +
                                   PseudoNoise(t) * 0.44f) * Mathf.Exp(-t * 36f);
                    // Hollow rubber tire push-bounce & rolling tread street rumble!
                    float rubThump = Mathf.Sin(t * 2f * Mathf.PI * (128f * Mathf.Exp(-t * 10f) + 58f)) * Mathf.Exp(-t * 12f) * 0.48f;
                    float rollEnv = Mathf.Clamp01(t / 0.08f) * Mathf.Exp(-t * 3.2f);
                    float treadMod = 0.65f + 0.35f * Mathf.Sin(t * 2f * Mathf.PI * 24f);
                    float rollHum = (Mathf.Sin(t * 2f * Mathf.PI * 96f) * 0.24f + PseudoNoise(t) * 0.22f) * treadMod * rollEnv;
                    return whack + rubThump + rollHum;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipKarilingPush, 0.92f);
        }

        /// <summary>
        /// Comedic heavy rubber "THWACK-CRASH!" knockdown thump + bouncing hollow rubber wobble!
        /// </summary>
        public static void PlayKarilingCrashKnockdown(Vector3 pos)
        {
            if (_clipKarilingCrash == null)
            {
                _clipKarilingCrash = MakeClip("ManoyKarilingCrash", 0.64f, t =>
                {
                    // Heavy rubber impact thump!
                    float fHit = 195f * Mathf.Exp(-t * 16f) + 52f;
                    float thwack = Mathf.Sin(t * 2f * Mathf.PI * fHit) * Mathf.Exp(-t * 9.5f) * 0.68f;
                    float crunch = PseudoNoise(t) * Mathf.Exp(-t * 26f) * 0.46f;
                    // Playful hollow rubber bounce-wobble overtone!
                    float tau = t - 0.14f;
                    float boing = tau >= 0f
                        ? Mathf.Sin(tau * 2f * Mathf.PI * (155f + 42f * Mathf.Sin(tau * 2f * Mathf.PI * 18f))) * Mathf.Exp(-tau * 7.2f) * 0.34f
                        : 0f;
                    return thwack + crunch + boing;
                });
            }
            AudioSource.PlayClipAtPoint(_clipKarilingCrash, pos, 0.98f);
        }
    }
}
