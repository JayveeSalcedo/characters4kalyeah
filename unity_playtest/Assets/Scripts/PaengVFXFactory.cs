using System;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kalyeah.Playtest
{
    /// <summary>
    /// 1:1 Blender-Faithful Authentic Filipino Street-Game Props & Natural VFX Factory for Hero #4: C06_Paeng
    /// (Defender — Gagamba Spider Watch, Tumbang Preso Can Knockdown, Bahay-Bahayan Playhouse Wall)!
    /// Loads all 4 watertight hero props (SM_Prop_GagambaMatchbox, SM_Prop_Tsinelas, SM_Prop_LataCan,
    /// SM_Prop_BahayCardboardWall) and all 4 organic VFX meshes from Resources/PaengVFX/, mapping every
    /// submesh material slot accurately by exact Blender material name so ZERO grey fallback materials exist.
    /// Wraps every Blender FBX inside an identity Y-up pivot (InstantiateWrapped) preserving Blender's -90 deg X
    /// axis conversion cleanly.
    /// </summary>
    public static class PaengVFXFactory
    {
        // Authentic Filipino Street-Craft Palette calibrated 1:1 to build_paeng_props_vfx.py for sunlit BRANCH!
        public static readonly Color ColPosporoRed    = new Color(0.820f, 0.185f, 0.155f, 1.00f); // Filipino posporo crimson
        public static readonly Color ColPosporoGold   = new Color(0.985f, 0.755f, 0.185f, 1.00f); // warm matchbox gold
        public static readonly Color ColTrayCream     = new Color(0.915f, 0.855f, 0.725f, 1.00f); // uncoated inner matchbox tray
        public static readonly Color ColTingtingStraw = new Color(0.875f, 0.730f, 0.365f, 1.00f); // sun-dried coconut palm midrib
        public static readonly Color ColLeafGreen     = new Color(0.245f, 0.560f, 0.215f, 1.00f); // tropical gumamela leaf pad
        public static readonly Color ColGagambaRusset = new Color(0.605f, 0.315f, 0.135f, 1.00f); // Neoscona punctigera orb-weaver
        public static readonly Color ColGagambaLegs   = new Color(0.285f, 0.165f, 0.085f, 1.00f); // dark espresso-amber legs

        public static readonly Color ColTsinelasWhite = new Color(0.965f, 0.965f, 0.945f, 1.00f); // Spartan crisp white top deck
        public static readonly Color ColTsinelasSole  = new Color(0.110f, 0.315f, 0.745f, 1.00f); // deep cobalt rubber grip sole
        public static readonly Color ColTsinelasStrap = new Color(0.165f, 0.455f, 0.905f, 1.00f); // vibrant Spartan royal-blue Y-strap

        public static readonly Color ColLataSteel     = new Color(0.865f, 0.885f, 0.915f, 1.00f); // satin tinplate milk-can steel
        public static readonly Color ColLataRed       = new Color(0.840f, 0.175f, 0.145f, 1.00f); // vintage milk-can crimson label

        public static readonly Color ColKraftTan      = new Color(0.815f, 0.655f, 0.445f, 1.00f); // sunlit corrugated kraft tan
        public static readonly Color ColCardboardDark = new Color(0.165f, 0.105f, 0.068f, 1.00f); // deep warm cutout backing shadow
        public static readonly Color ColMaskingTape   = new Color(0.965f, 0.925f, 0.785f, 1.00f); // pale cream masking tape strips
        public static readonly Color ColCrayonRed     = new Color(0.925f, 0.215f, 0.185f, 1.00f); // kid-drawn crimson gumamela crayon
        public static readonly Color ColCrayonYellow  = new Color(1.000f, 0.835f, 0.165f, 1.00f); // kid-drawn sunlit-yellow sun crayon
        public static readonly Color ColCrayonBlue    = new Color(0.180f, 0.485f, 0.935f, 1.00f); // kid-drawn cobalt capiz crayon

        public static readonly Color ColSilkIvory     = new Color(1.000f, 0.945f, 0.740f, 1.00f); // warm golden-ivory spider silk
        public static readonly Color ColAmberDew      = new Color(1.000f, 0.735f, 0.145f, 1.00f); // glistening amber dewdrop
        public static readonly Color ColChalkAmber    = new Color(0.985f, 0.695f, 0.165f, 1.00f); // warm amber chalk ring
        public static readonly Color ColChalkOrange   = new Color(0.985f, 0.455f, 0.125f, 1.00f); // vibrant orange-ochre Tumbang Preso chalk
        public static readonly Color ColChalkCream    = new Color(0.992f, 0.960f, 0.865f, 1.00f); // powdery Manila cream chalk
        public static readonly Color ColDustTerra     = new Color(0.805f, 0.545f, 0.325f, 1.00f); // warm Manila terracotta dust
        public static readonly Color ColDustCream     = new Color(0.985f, 0.925f, 0.805f, 1.00f); // sunlit cream street-dust crown
        public static readonly Color ColAirSweep      = new Color(1.000f, 0.745f, 0.285f, 1.00f); // warm sunlit kinetic gust

        // Native Blender VFX outer radii (metres, matching build_paeng_props_vfx.py)
        public const float NATIVE_UNIT_RADIUS = 2.00f;
        public const float BAHAY_WALL_WIDTH   = 6.00f;
        public const float BAHAY_WALL_HEIGHT  = 3.00f;
        public const float BAHAY_WALL_DEPTH   = 0.45f;

        // Cached FBX prefabs (monolithic + V2 articulated Gagamba & hinged Bahay modules!)
        private static GameObject _prefabMatchbox;
        private static GameObject _prefabGagambaDrawer;
        private static GameObject _prefabGagambaStick;
        private static GameObject _prefabGagambaSpider;
        private static GameObject _prefabGagambaFrontLegs;
        private static GameObject _prefabTsinelas;
        private static GameObject _prefabLataCan;
        private static GameObject _prefabBahayWall;
        private static GameObject _prefabBahayCenter;
        private static GameObject _prefabBahayWingL;
        private static GameObject _prefabBahayWingR;
        private static GameObject _prefabBahayShutter;
        private static GameObject _prefabWebWatch;
        private static GameObject _prefabTumbangBurst;
        private static GameObject _prefabDustRise;
        private static GameObject _prefabPreviewRing;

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

        // Cached shared opaque prop materials
        private static Material _matMatchboxCover;
        private static Material _matMatchboxTray;
        private static Material _matTingtingStick;
        private static Material _matGagambaBody;
        private static Material _matGagambaLegs;
        private static Material _matLeafPad;

        private static Material _matTsinelasTop;
        private static Material _matTsinelasSole;
        private static Material _matTsinelasStrap;

        private static Material _matLataSteel;
        private static Material _matLataLabel;

        private static bool _loaded;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStaticsOnPlay()
        {
            _loaded = false;
            _prefabMatchbox = null;
            _prefabGagambaDrawer = null;
            _prefabGagambaStick = null;
            _prefabGagambaSpider = null;
            _prefabGagambaFrontLegs = null;
            _prefabTsinelas = null;
            _prefabLataCan = null;
            _prefabBahayWall = null;
            _prefabBahayCenter = null;
            _prefabBahayWingL = null;
            _prefabBahayWingR = null;
            _prefabBahayShutter = null;
            _prefabWebWatch = null;
            _prefabTumbangBurst = null;
            _prefabDustRise = null;
            _prefabPreviewRing = null;

            _matMatchboxCover = null;
            _matMatchboxTray = null;
            _matTingtingStick = null;
            _matGagambaBody = null;
            _matGagambaLegs = null;
            _matLeafPad = null;
            _matTsinelasTop = null;
            _matTsinelasSole = null;
            _matTsinelasStrap = null;
            _matLataSteel = null;
            _matLataLabel = null;
        }

        public static void EnsureLoaded()
        {
            if (_loaded && _matTsinelasTop != null) return;
            _loaded = true;

            _prefabMatchbox         = Resources.Load<GameObject>("PaengVFX/SM_Prop_GagambaMatchbox");
            _prefabGagambaDrawer    = Resources.Load<GameObject>("PaengVFX/SM_Prop_GagambaDrawer");
            _prefabGagambaStick     = Resources.Load<GameObject>("PaengVFX/SM_Prop_GagambaStick");
            _prefabGagambaSpider    = Resources.Load<GameObject>("PaengVFX/SM_Prop_GagambaSpider");
            _prefabGagambaFrontLegs = Resources.Load<GameObject>("PaengVFX/SM_Prop_GagambaFrontLegs");
            _prefabTsinelas         = Resources.Load<GameObject>("PaengVFX/SM_Prop_Tsinelas");
            _prefabLataCan          = Resources.Load<GameObject>("PaengVFX/SM_Prop_LataCan");
            _prefabBahayWall        = Resources.Load<GameObject>("PaengVFX/SM_Prop_BahayCardboardWall");
            _prefabBahayCenter      = Resources.Load<GameObject>("PaengVFX/SM_Prop_BahayCenter");
            _prefabBahayWingL       = Resources.Load<GameObject>("PaengVFX/SM_Prop_BahayWingL");
            _prefabBahayWingR       = Resources.Load<GameObject>("PaengVFX/SM_Prop_BahayWingR");
            _prefabBahayShutter     = Resources.Load<GameObject>("PaengVFX/SM_Prop_BahayShutter");
            _prefabWebWatch         = Resources.Load<GameObject>("PaengVFX/SM_FX_Paeng_GagambaWebWatch");
            _prefabTumbangBurst     = Resources.Load<GameObject>("PaengVFX/SM_FX_Paeng_TumbangBurst");
            _prefabDustRise         = Resources.Load<GameObject>("PaengVFX/SM_FX_Paeng_CardboardDustRise");
            _prefabPreviewRing      = Resources.Load<GameObject>("PaengVFX/SM_FX_Paeng_GroundPreviewRing");

            _shToonChar       = Shader.Find("KALYEAH/ToonCharacterURP");
            _shUrpLit         = Shader.Find("Universal Render Pipeline/Lit");
            _shChalkStroke    = Shader.Find("KALYEAH/NardaChalkStrokeURP");
            _shMistAura       = Shader.Find("KALYEAH/JumongNaturalMistAuraURP");
            _shCelVfx         = Shader.Find("KALYEAH/NardaCelVFXURP");
            _shFluffyCloud    = Shader.Find("KALYEAH/NardaV5FluffyCloudURP");
            _shParticlesUnlit = Shader.Find("Universal Render Pipeline/Particles/Unlit");
            _shSpritesDefault = Shader.Find("Sprites/Default");
            _shUnlitFallback  = Shader.Find("Universal Render Pipeline/Unlit") ?? _shSpritesDefault;

            // --- Hero Prop 1: Gagamba Matchbox (6 slots) ---
            // MatchboxCover, GagambaBody, GagambaLegs & LeafPad carry rich baked Col vertex colors from Blender!
            _matMatchboxCover = CreateVertexColorPropMat(
                "MAT_Prop_Paeng_MatchboxCover",
                fallbackCol: ColPosporoRed,
                coreTint: new Color(0.95f, 0.92f, 0.89f, 1f),
                midTint:  new Color(1.06f, 1.03f, 0.99f, 1f),
                rimTint:  new Color(1.18f, 1.13f, 1.02f, 1f),
                coreInt: 1.08f, midInt: 1.20f, rimInt: 1.40f);

            _matMatchboxTray = CreateToonSolidMat(
                "MAT_Prop_Paeng_MatchboxTray",
                baseCol: ColTrayCream,
                shadowTint: new Color(0.62f, 0.50f, 0.34f, 1f),
                rimCol: ColChalkCream,
                emissionCol: Color.black,
                metallic: 0f, smoothness: 0.22f, specStrength: 0.25f, rimStrength: 0.36f,
                outlineWidth: 0.0010f, outlineCol: new Color(0.30f, 0.21f, 0.11f, 1f));

            _matTingtingStick = CreateToonSolidMat(
                "MAT_Prop_Paeng_TingtingStick",
                baseCol: ColTingtingStraw,
                shadowTint: new Color(0.50f, 0.35f, 0.14f, 1f),
                rimCol: ColSilkIvory,
                emissionCol: Color.black,
                metallic: 0f, smoothness: 0.32f, specStrength: 0.36f, rimStrength: 0.42f,
                outlineWidth: 0.0009f, outlineCol: new Color(0.28f, 0.18f, 0.06f, 1f));

            _matGagambaBody = CreateVertexColorPropMat(
                "MAT_Prop_Paeng_GagambaBody",
                fallbackCol: ColGagambaRusset,
                coreTint: new Color(0.94f, 0.90f, 0.86f, 1f),
                midTint:  new Color(1.08f, 1.04f, 0.98f, 1f),
                rimTint:  new Color(1.28f, 1.16f, 0.94f, 1f),
                coreInt: 1.10f, midInt: 1.26f, rimInt: 1.58f);

            _matGagambaLegs = CreateVertexColorPropMat(
                "MAT_Prop_Paeng_GagambaLegs",
                fallbackCol: ColGagambaLegs,
                coreTint: new Color(0.95f, 0.90f, 0.85f, 1f),
                midTint:  new Color(1.08f, 1.02f, 0.94f, 1f),
                rimTint:  new Color(1.26f, 1.12f, 0.90f, 1f),
                coreInt: 1.12f, midInt: 1.24f, rimInt: 1.52f);

            _matLeafPad = CreateVertexColorPropMat(
                "MAT_Prop_Paeng_LeafPad",
                fallbackCol: ColLeafGreen,
                coreTint: new Color(0.92f, 0.98f, 0.90f, 1f),
                midTint:  new Color(1.06f, 1.14f, 1.00f, 1f),
                rimTint:  new Color(1.22f, 1.28f, 1.05f, 1f),
                coreInt: 1.08f, midInt: 1.20f, rimInt: 1.44f);

            // --- Hero Prop 2: Spartan Tsinelas (3 slots) ---
            _matTsinelasTop = CreateToonSolidMat(
                "MAT_Prop_Paeng_TsinelasTop",
                baseCol: ColTsinelasWhite,
                shadowTint: new Color(0.72f, 0.76f, 0.86f, 1f),
                rimCol: Color.white,
                emissionCol: new Color(0.05f, 0.05f, 0.05f, 1f),
                metallic: 0f, smoothness: 0.42f, specStrength: 0.48f, rimStrength: 0.42f,
                outlineWidth: 0.0011f, outlineCol: new Color(0.10f, 0.16f, 0.34f, 1f));

            _matTsinelasSole = CreateToonSolidMat(
                "MAT_Prop_Paeng_TsinelasSole",
                baseCol: ColTsinelasSole,
                shadowTint: new Color(0.04f, 0.12f, 0.36f, 1f),
                rimCol: new Color(0.45f, 0.72f, 1.00f, 1f),
                emissionCol: Color.black,
                metallic: 0f, smoothness: 0.38f, specStrength: 0.44f, rimStrength: 0.48f,
                outlineWidth: 0.0011f, outlineCol: new Color(0.03f, 0.08f, 0.24f, 1f));

            _matTsinelasStrap = CreateToonSolidMat(
                "MAT_Prop_Paeng_TsinelasStrap",
                baseCol: ColTsinelasStrap,
                shadowTint: new Color(0.06f, 0.18f, 0.48f, 1f),
                rimCol: new Color(0.62f, 0.84f, 1.00f, 1f),
                emissionCol: new Color(0.02f, 0.06f, 0.16f, 1f),
                metallic: 0f, smoothness: 0.62f, specStrength: 0.78f, rimStrength: 0.62f,
                outlineWidth: 0.0011f, outlineCol: new Color(0.04f, 0.10f, 0.28f, 1f));

            // --- Hero Prop 3: Evaporated Milk Lata Can (2 slots) ---
            _matLataSteel = CreateToonSolidMat(
                "MAT_Prop_Paeng_LataSteel",
                baseCol: ColLataSteel,
                shadowTint: new Color(0.44f, 0.48f, 0.56f, 1f),
                rimCol: Color.white,
                emissionCol: new Color(0.06f, 0.06f, 0.07f, 1f),
                metallic: 0.82f, smoothness: 0.84f, specStrength: 1.45f, rimStrength: 0.82f,
                outlineWidth: 0.0011f, outlineCol: new Color(0.18f, 0.20f, 0.26f, 1f));

            _matLataLabel = CreateVertexColorPropMat(
                "MAT_Prop_Paeng_LataLabel",
                fallbackCol: ColLataRed,
                coreTint: new Color(0.95f, 0.93f, 0.90f, 1f),
                midTint:  new Color(1.06f, 1.04f, 1.00f, 1f),
                rimTint:  new Color(1.18f, 1.15f, 1.06f, 1f),
                coreInt: 1.10f, midInt: 1.22f, rimInt: 1.44f);
        }

        // =====================================================================
        // IDENTITY-WRAPPER FBX INSTANTIATION & NAME-SAFE SUBMESH BINDER
        // =====================================================================

        /// <summary>
        /// Wraps a Blender FBX prefab inside a clean identity Y-up pivot so setting localRotation/rotation
        /// on the returned GameObject never overwrites the FBX's -90 deg X Blender-to-Unity axis conversion.
        /// </summary>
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

        /// <summary>
        /// Maps every submesh material slot accurately using exact Blender material-name substrings first
        /// (immune to FBX slot reordering!), falling back cleanly to positional slot indices.
        /// </summary>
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
        // MATERIAL BUILDERS (1:1 PAENG STREET-CRAFT PALETTE & NATURAL URP SHADERS)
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
            if (m.HasProperty("_SpecThreshold")) m.SetFloat("_SpecThreshold", 0.56f);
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
        /// Opaque vertex-colored prop material via NardaCelVFXURP Mode 0 (multiplies Blender `Col` vertex colors
        /// with a sunlit 3-stop Fresnel ramp, ZWrite On, RenderQueue Geometry+5) with crisp URP fallback!
        /// </summary>
        private static Material CreateVertexColorPropMat(
            string matName, Color fallbackCol,
            Color coreTint, Color midTint, Color rimTint,
            float coreInt = 1.08f, float midInt = 1.20f, float rimInt = 1.40f)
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
                m.SetFloat("_FresnelPower", 1.15f);
                m.SetFloat("_Alpha", 1.0f);
                m.SetFloat("_Cull", 2f);
                m.SetFloat("_ZWrite", 1f);
                m.SetFloat("_SrcBlend", (float)BlendMode.One);
                m.SetFloat("_DstBlend", (float)BlendMode.Zero);
                m.renderQueue = (int)RenderQueue.Geometry + 5;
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
                matName, fallbackCol, fallbackCol * 0.55f, ColChalkCream, Color.black,
                0f, 0.30f, 0.35f, 0.38f, 0.0012f, fallbackCol * 0.25f);
        }

        public static Material CreatePowderyChalkMat(string matName, Color chalkCore, Color edgeCol, float strength, float alpha)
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

        /// <summary>
        /// Soft sunlit terracotta-to-cream Manila street-dust billows via NardaV5FluffyCloudURP
        /// (Fresnel-feathered edges, ZERO opaque boxy shapes!).
        /// </summary>
        public static Material CreateDustCloudMat(string matName, float strength = 1.18f, float alpha = 0.84f)
        {
            EnsureLoaded();
            if (_shFluffyCloud != null)
            {
                var m = new Material(_shFluffyCloud) { name = matName };
                m.SetColor("_LeftMintColor",   new Color(0.86f, 0.65f, 0.44f, 1f));
                m.SetColor("_MidSeafoamColor", new Color(0.93f, 0.80f, 0.62f, 1f));
                m.SetColor("_CrownCreamColor", ColDustCream);
                m.SetColor("_RightGoldColor",  new Color(0.99f, 0.88f, 0.66f, 1f));
                m.SetColor("_ShadowTint",      ColDustTerra);
                m.SetFloat("_Strength",        strength);
                m.SetFloat("_Alpha",           alpha);
                m.SetFloat("_FeatherPow",      1.42f);
                m.SetFloat("_ScrollSpeed",     0.85f);
                m.SetFloat("_PulseAmp",        0.024f);
                m.SetFloat("_GradBias",        0.04f);
                m.SetFloat("_IsWindow",        0f);
                return m;
            }
            var fb = new Material(_shMistAura ?? _shParticlesUnlit ?? _shUnlitFallback) { name = matName };
            if (fb.HasProperty("_VfxMode"))    fb.SetFloat("_VfxMode", 4f);
            if (fb.HasProperty("_ColorA"))     fb.SetColor("_ColorA", ColDustTerra);
            if (fb.HasProperty("_ColorB"))     fb.SetColor("_ColorB", ColDustCream);
            if (fb.HasProperty("_Strength"))   fb.SetFloat("_Strength", strength);
            if (fb.HasProperty("_Alpha"))      fb.SetFloat("_Alpha", alpha);
            if (fb.HasProperty("_NoiseScale")) fb.SetFloat("_NoiseScale", 4.6f);
            if (fb.HasProperty("_DriftSpeed")) fb.SetFloat("_DriftSpeed", 0.90f);
            if (fb.HasProperty("_BaseColor"))  fb.SetColor("_BaseColor", new Color(ColDustCream.r, ColDustCream.g, ColDustCream.b, alpha));
            return fb;
        }

        public static Material CreateSilkThreadMat(string matName, float strength = 1.48f, float alpha = 0.84f)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 3f); // Silky tapered flowing strand shimmer
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", ColChalkAmber);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", ColSilkIvory);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 5.2f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", 0.42f);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(ColSilkIvory.r, ColSilkIvory.g, ColSilkIvory.b, alpha));
            return m;
        }

        public static Material CreateAmberDewMat(string matName, float alpha = 0.95f)
        {
            EnsureLoaded();
            var m = new Material(_shCelVfx ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_ShaderMode"))   m.SetFloat("_ShaderMode", 0f);
            if (m.HasProperty("_Color"))        m.SetColor("_Color", ColAmberDew);
            if (m.HasProperty("_MidColor"))     m.SetColor("_MidColor", ColPosporoGold);
            if (m.HasProperty("_RimColor"))     m.SetColor("_RimColor", ColSilkIvory);
            if (m.HasProperty("_Intensity"))    m.SetFloat("_Intensity", 1.38f);
            if (m.HasProperty("_MidIntensity")) m.SetFloat("_MidIntensity", 1.72f);
            if (m.HasProperty("_RimIntensity")) m.SetFloat("_RimIntensity", 2.25f);
            if (m.HasProperty("_MidPos"))       m.SetFloat("_MidPos", 0.45f);
            if (m.HasProperty("_FresnelPower")) m.SetFloat("_FresnelPower", 1.05f);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_Cull"))         m.SetFloat("_Cull", 2f);
            if (m.HasProperty("_ZWrite"))       m.SetFloat("_ZWrite", 0f);
            if (m.HasProperty("_SrcBlend"))     m.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
            if (m.HasProperty("_DstBlend"))     m.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(ColAmberDew.r, ColAmberDew.g, ColAmberDew.b, alpha));
            return m;
        }

        public static Material CreateAirSweepMat(string matName, float strength = 1.56f, float alpha = 0.88f)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 3f);
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", ColChalkOrange);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", ColChalkCream);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 4.5f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", 1.95f);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(ColAirSweep.r, ColAirSweep.g, ColAirSweep.b, alpha));
            return m;
        }

        public static Material CreatePreviewWashMat(string matName, Color innerCol, Color outerCol, float strength, float alpha)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 1f); // Seamless filled radial ground wash!
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", innerCol);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", outerCol);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 3.6f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", 0.45f);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(innerCol.r, innerCol.g, innerCol.b, alpha));
            return m;
        }

        public static Material CreateBahayGhostMat(string matName, bool isTrimAccent = false)
        {
            EnsureLoaded();
            var m = new Material(_shCelVfx ?? _shUnlitFallback) { name = matName };
            Color core = isTrimAccent ? new Color(1.00f, 0.86f, 0.34f, 1f) : new Color(0.95f, 0.68f, 0.24f, 1f);
            Color mid  = isTrimAccent ? new Color(1.00f, 0.94f, 0.62f, 1f) : new Color(1.00f, 0.84f, 0.42f, 1f);
            Color rim  = new Color(1.00f, 0.98f, 0.84f, 1f);
            float alpha = isTrimAccent ? 0.56f : 0.38f;
            if (m.HasProperty("_ShaderMode"))   m.SetFloat("_ShaderMode", 0f);
            if (m.HasProperty("_Color"))        m.SetColor("_Color", core);
            if (m.HasProperty("_MidColor"))     m.SetColor("_MidColor", mid);
            if (m.HasProperty("_RimColor"))     m.SetColor("_RimColor", rim);
            if (m.HasProperty("_Intensity"))    m.SetFloat("_Intensity", 1.05f);
            if (m.HasProperty("_MidIntensity")) m.SetFloat("_MidIntensity", 1.38f);
            if (m.HasProperty("_RimIntensity")) m.SetFloat("_RimIntensity", 2.15f);
            if (m.HasProperty("_MidPos"))       m.SetFloat("_MidPos", 0.48f);
            if (m.HasProperty("_FresnelPower")) m.SetFloat("_FresnelPower", 1.25f);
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
            var m = new Material(_shSpritesDefault ?? _shUnlitFallback) { name = "MAT_Paeng_ArcPreviewLine" };
            if (m.HasProperty("_Color")) m.SetColor("_Color", Color.white);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", Color.white);
            return m;
        }

        // =====================================================================
        // HERO PROPS: GAGAMBA MATCHBOX, TSINELAS, LATA CAN, BAHAY WALL
        // =====================================================================

        /// <summary>
        /// Spawns authentic articulated Filipino posporo matchbox + sliding drawer + coconut tingting +
        /// live fighting Neoscona orb-weaver spider with independently rearing Pair I & II front legs!
        /// Keeps the matchbox solidly planted on the street while the spider scuttles & threatens along the stick!
        /// </summary>
        public static GameObject SpawnGagambaProp(Transform parent, bool isDeployed)
        {
            EnsureLoaded();
            GameObject root = new GameObject(isDeployed ? "PROP_Paeng_GagambaDeployed" : "PROP_Paeng_GagambaHand");
            root.transform.SetParent(parent, false);
            root.transform.localPosition = Vector3.zero;
            root.transform.localRotation = Quaternion.identity;
            root.transform.localScale = isDeployed ? (Vector3.one * 1.75f) : Vector3.one;

            bool hasModular = _prefabMatchbox != null && _prefabGagambaDrawer != null &&
                              _prefabGagambaStick != null && _prefabGagambaSpider != null;

            if (hasModular)
            {
                var sleeve = InstantiateWrapped("SM_Prop_GagambaMatchbox", _prefabMatchbox, root.transform);
                ApplyNamedSubmeshMaterials(sleeve, new[]
                {
                    ("MatchboxCover", _matMatchboxCover),
                    ("MatchboxTray",  _matMatchboxTray),
                    ("TingtingStick", _matTingtingStick),
                    ("GagambaBody",   _matGagambaBody),
                    ("GagambaLegs",   _matGagambaLegs),
                    ("LeafPad",       _matLeafPad),
                }, castShadows: true);

                var drawerPivot = new GameObject("DrawerPivot").transform;
                drawerPivot.SetParent(root.transform, false);
                var drawer = InstantiateWrapped("SM_Prop_GagambaDrawer", _prefabGagambaDrawer, drawerPivot);
                ApplyNamedSubmeshMaterials(drawer, new[]
                {
                    ("MatchboxTray", _matMatchboxTray),
                    ("LeafPad",      _matLeafPad),
                }, castShadows: true);

                // Exact Blender -> Unity mapping (-bx, bz, -by) of TINGTING_BASE = (36mm, -3mm, 19mm)
                var stickPivot = new GameObject("StickPivot").transform;
                stickPivot.SetParent(root.transform, false);
                stickPivot.localPosition = new Vector3(-0.036f, 0.019f, 0.003f);
                stickPivot.localRotation = Quaternion.Euler(3.5f, 0f, 13.0f);
                var stick = InstantiateWrapped("SM_Prop_GagambaStick", _prefabGagambaStick, stickPivot);
                ApplyNamedSubmeshMaterials(stick, new[]
                {
                    ("TingtingStick", _matTingtingStick),
                }, castShadows: true);

                // SpiderPivot is a child of StickPivot so scuttling localPosition.y stays 100% locked to the stick!
                var spiderPivot = new GameObject("SpiderPivot").transform;
                spiderPivot.SetParent(stickPivot, false);
                spiderPivot.localPosition = new Vector3(0f, 0.094f, 0.0116f);
                spiderPivot.localRotation = Quaternion.Euler(14.0f, 0f, 0f);
                var spider = InstantiateWrapped("SM_Prop_GagambaSpider", _prefabGagambaSpider, spiderPivot);
                ApplyNamedSubmeshMaterials(spider, new[]
                {
                    ("GagambaBody", _matGagambaBody),
                    ("GagambaLegs", _matGagambaLegs),
                }, castShadows: true);

                Transform frontLegsPivot = null;
                if (_prefabGagambaFrontLegs != null)
                {
                    frontLegsPivot = new GameObject("FrontLegsPivot").transform;
                    frontLegsPivot.SetParent(spiderPivot, false);
                    frontLegsPivot.localPosition = new Vector3(0f, 0.0074f, 0f);
                    frontLegsPivot.localRotation = Quaternion.Euler(12.0f, 0f, 0f);
                    var frontLegs = InstantiateWrapped("SM_Prop_GagambaFrontLegs", _prefabGagambaFrontLegs, frontLegsPivot);
                    ApplyNamedSubmeshMaterials(frontLegs, new[]
                    {
                        ("GagambaLegs", _matGagambaLegs),
                    }, castShadows: true);
                }

                var rig = root.AddComponent<PaengGagambaPropRig>();
                rig.Init(drawerPivot, stickPivot, spiderPivot, frontLegsPivot, isDeployed);
                return root;
            }

            if (_prefabMatchbox != null)
            {
                var mono = InstantiateWrapped("SM_Prop_GagambaMatchbox_Fallback", _prefabMatchbox, root.transform);
                ApplyNamedSubmeshMaterials(mono, new[]
                {
                    ("MatchboxCover", _matMatchboxCover),
                    ("MatchboxTray",  _matMatchboxTray),
                    ("TingtingStick", _matTingtingStick),
                    ("GagambaBody",   _matGagambaBody),
                    ("GagambaLegs",   _matGagambaLegs),
                    ("LeafPad",       _matLeafPad),
                }, castShadows: true);
            }
            else
            {
                var fb = GameObject.CreatePrimitive(PrimitiveType.Cube);
                UnityEngine.Object.Destroy(fb.GetComponent<Collider>());
                fb.name = "PROP_Paeng_Gagamba_Fallback";
                fb.transform.SetParent(root.transform, false);
                fb.transform.localScale = new Vector3(0.13f, 0.05f, 0.09f);
                fb.GetComponent<Renderer>().sharedMaterial = _matMatchboxCover;
            }
            return root;
        }

        /// <summary>
        /// Spawns authentic Spartan/Rambo rubber flip-flop slipper (SM_Prop_Tsinelas).
        /// Origin is centered at (0,0,0) for crisp throwing spin!
        /// </summary>
        public static GameObject SpawnTsinelasProp(Transform parent)
        {
            EnsureLoaded();
            if (_prefabTsinelas != null)
            {
                var go = InstantiateWrapped("PROP_Paeng_Tsinelas", _prefabTsinelas, parent);
                ApplyNamedSubmeshMaterials(go, new[]
                {
                    ("TsinelasTop",   _matTsinelasTop),
                    ("TsinelasSole",  _matTsinelasSole),
                    ("TsinelasStrap", _matTsinelasStrap),
                }, castShadows: true);
                return go;
            }
            var fb = GameObject.CreatePrimitive(PrimitiveType.Cube);
            UnityEngine.Object.Destroy(fb.GetComponent<Collider>());
            fb.name = "PROP_Paeng_Tsinelas_Fallback";
            fb.transform.SetParent(parent, false);
            fb.transform.localScale = new Vector3(0.105f, 0.032f, 0.240f);
            fb.GetComponent<Renderer>().sharedMaterial = _matTsinelasStrap;
            return fb;
        }

        /// <summary>
        /// Spawns dented vintage Filipino evaporated milk tin can (SM_Prop_LataCan).
        /// </summary>
        public static GameObject SpawnLataCanProp(Transform parent)
        {
            EnsureLoaded();
            if (_prefabLataCan != null)
            {
                var go = InstantiateWrapped("PROP_Paeng_LataCan", _prefabLataCan, parent);
                ApplyNamedSubmeshMaterials(go, new[]
                {
                    ("LataSteel", _matLataSteel),
                    ("LataLabel", _matLataLabel),
                }, castShadows: true);
                return go;
            }
            var fb = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            UnityEngine.Object.Destroy(fb.GetComponent<Collider>());
            fb.name = "PROP_Paeng_LataCan_Fallback";
            fb.transform.SetParent(parent, false);
            fb.transform.localScale = new Vector3(0.095f, 0.060f, 0.095f);
            fb.GetComponent<Renderer>().sharedMaterial = _matLataSteel;
            return fb;
        }

        // =====================================================================
        // LIVE SKILL VFX & DEPLOYABLE GADGET RUNNERS
        // =====================================================================

        /// <summary>
        /// Skill 1 Spider Watch Web Zone (SM_FX_Paeng_GagambaWebWatch, scaled cleanly from 2.0m unit radius to `radius` = 6.0m!).
        /// Breathes gently while watching, then flashes golden-amber & dissipates when triggered!
        /// </summary>
        public static PaengGagambaWebRunner SpawnGagambaWebWatch(Vector3 pos, float radius = 6.0f)
        {
            EnsureLoaded();
            float clampedR = Mathf.Max(1.0f, radius);
            var root = new GameObject("FX_Paeng_GagambaWebWatch_Live");
            root.transform.position = pos + Vector3.up * 0.015f;

            var matSilk  = CreateSilkThreadMat("MAT_FX_Paeng_SilkThread_Live", strength: 1.50f, alpha: 0.86f);
            var matDew   = CreateAmberDewMat("MAT_FX_Paeng_AmberDew_Live", alpha: 0.96f);
            var matChalk = CreatePowderyChalkMat("MAT_FX_Paeng_WebChalk_Live", ColChalkAmber, ColDustTerra, strength: 1.48f, alpha: 0.90f);

            GameObject webGo = null;
            if (_prefabWebWatch != null)
            {
                webGo = InstantiateWrapped("FX_GagambaWebWatchMesh", _prefabWebWatch, root.transform);
                ApplyNamedSubmeshMaterials(webGo, new[]
                {
                    ("SilkThread",     matSilk),
                    ("AmberDew",       matDew),
                    ("ChalkAmberRing", matChalk),
                }, castShadows: false);
            }

            var lGo = new GameObject("LGT_Paeng_GagambaWeb");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.55f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColAmberDew;
            lgt.range = clampedR * 1.15f;
            lgt.intensity = 1.10f;

            float xzScale = clampedR / NATIVE_UNIT_RADIUS; // 6.0 / 2.0 = 3.0x!
            var runner = root.AddComponent<PaengGagambaWebRunner>();
            runner.Init(webGo != null ? webGo.transform : null, new[] { matSilk, matDew, matChalk }, lgt, xzScale);
            return runner;
        }

        /// <summary>
        /// Deploys Paeng's complete breakable Gagamba Spider Watch (matchbox prop + 6.0m silk web + enemy scanner + 50 HP!).
        /// </summary>
        public static PaengGagambaWatchRunner SpawnDeployedGagambaWatch(
            Vector3 pos, float yawDeg, float detectRadius, float maxHp,
            Action onBroken, Action<BlendTargetBot> onSpotted)
        {
            EnsureLoaded();
            var root = new GameObject("GADGET_Paeng_GagambaSpiderWatch");
            root.layer = 11; // PropCollider (hit by Tirador shots, easy to step over!)
            root.transform.position = pos;
            root.transform.rotation = Quaternion.Euler(0f, yawDeg, 0f);

            var col = root.AddComponent<BoxCollider>();
            col.center = new Vector3(0f, 0.14f, 0f);
            col.size = new Vector3(0.32f, 0.28f, 0.32f);

            var propGo = SpawnGagambaProp(root.transform, isDeployed: true);
            var webRunner = SpawnGagambaWebWatch(pos, detectRadius);

            var runner = root.AddComponent<PaengGagambaWatchRunner>();
            runner.Init(propGo, webRunner, detectRadius, maxHp, onBroken, onSpotted);
            return runner;
        }

        /// <summary>
        /// Skill 2 Can Knockdown (Tumbang Preso) Impact Burst:
        /// Spawns SM_FX_Paeng_TumbangBurst scaled to `radius / 2.0f` (3.0m default) + a live tumbling,
        /// spinning, bouncing SM_Prop_LataCan launching ~2.4m away with iconic metallic "CLANG-KLANK-CLATTER!" audio!
        /// </summary>
        public static GameObject SpawnLataTumbleBurst(Vector3 pos, float radius = 3.0f, Vector3 awayDir = default, LayerMask envMask = default)
        {
            EnsureLoaded();
            float clampedR = Mathf.Max(1.0f, radius);
            int mask = envMask.value != 0 ? envMask.value : ((1 << 0) | (1 << 8) | (1 << 10));

            var root = new GameObject("FX_Paeng_TumbangBurst_Live");
            root.transform.position = pos + Vector3.up * 0.015f;
            root.transform.rotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);

            var matDust  = CreateDustCloudMat("MAT_FX_Paeng_TumbangDust_Live", strength: 1.28f, alpha: 0.90f);
            var matChalk = CreatePowderyChalkMat("MAT_FX_Paeng_TumbangChalk_Live", ColChalkOrange, ColPosporoRed, strength: 1.68f, alpha: 0.98f);
            var matSweep = CreateAirSweepMat("MAT_FX_Paeng_TumbangSweep_Live", strength: 1.74f, alpha: 0.94f);

            GameObject burstGo = null;
            if (_prefabTumbangBurst != null)
            {
                burstGo = InstantiateWrapped("FX_TumbangBurstMesh", _prefabTumbangBurst, root.transform);
                ApplyNamedSubmeshMaterials(burstGo, new[]
                {
                    ("DustCloud",       matDust),
                    ("ChalkOrangeRing", matChalk),
                    ("KineticAirSweep", matSweep),
                }, castShadows: false);
            }

            var lGo = new GameObject("LGT_Paeng_TumbangBurst");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.72f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColChalkOrange;
            lgt.range = clampedR * 2.2f;
            lgt.intensity = 4.6f;

            float xzScale = clampedR / NATIVE_UNIT_RADIUS; // 3.0 / 2.0 = 1.5x!
            var burstRunner = root.AddComponent<PaengTumbangBurstRunner>();
            burstRunner.Init(burstGo != null ? burstGo.transform : null, new[] { matDust, matChalk, matSweep }, lgt, xzScale, duration: 0.96f);

            // Spawn playful tumbling flying SM_Prop_LataCan bouncing ~2.5m away!
            Vector3 launchDir = new Vector3(awayDir.x, 0f, awayDir.z);
            if (launchDir.sqrMagnitude < 1e-4f)
            {
                float a = UnityEngine.Random.Range(0f, Mathf.PI * 2f);
                launchDir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
            }
            else
            {
                launchDir = Quaternion.Euler(0f, UnityEngine.Random.Range(-22f, 22f), 0f) * launchDir.normalized;
            }

            var canRoot = new GameObject("FX_Paeng_LataCanTumble_Live");
            canRoot.transform.position = pos + Vector3.up * 0.08f;
            var canMesh = SpawnLataCanProp(canRoot.transform);
            canMesh.transform.localScale = Vector3.one * 1.52f; // Chunky TPS-readable spinning milk can!
            var canRunner = canRoot.AddComponent<PaengLataTumbleRunner>();
            canRunner.Init(canMesh.transform, launchDir, mask);

            // Spawn authentic rebounding/skidding Spartan Tsinelas bouncing back off the milk can!
            SpawnTsinelasRebound(pos + Vector3.up * 0.06f, launchDir, mask);

            PaengAudioSynth.PlayLataClangExplosion(pos);
            return root;
        }

        /// <summary>
        /// Authentic Tumbang Preso slipper rebound: the Spartan tsinelas pops backward-sideways off
        /// the dented lata can, flips flat-spin through the air, skids on the asphalt, and clears out!
        /// </summary>
        public static GameObject SpawnTsinelasRebound(Vector3 pos, Vector3 throwDir, int envMask)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Paeng_TsinelasRebound_Live");
            root.transform.position = pos;
            var slipper = SpawnTsinelasProp(root.transform);
            slipper.transform.localScale = Vector3.one * 1.38f;
            var runner = root.AddComponent<PaengTsinelasReboundRunner>();
            runner.Init(slipper.transform, throwDir, envMask);
            return root;
        }

        /// <summary>
        /// Skill 3 Playhouse Wall Base Dust Rise (SM_FX_Paeng_CardboardDustRise, 6.0m wide x 0.65m tall).
        /// </summary>
        public static GameObject SpawnCardboardDustRise(Vector3 pos, float yawDeg, float duration = 0.95f)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Paeng_CardboardDustRise_Live");
            root.transform.position = pos + Vector3.up * 0.015f;
            root.transform.rotation = Quaternion.Euler(0f, yawDeg, 0f);

            var matDust  = CreateDustCloudMat("MAT_FX_Paeng_WallDust_Live", strength: 1.20f, alpha: 0.86f);
            var matChalk = CreatePowderyChalkMat("MAT_FX_Paeng_WallChalk_Live", ColChalkCream, ColKraftTan, strength: 1.48f, alpha: 0.94f);

            GameObject dustGo = null;
            if (_prefabDustRise != null)
            {
                dustGo = InstantiateWrapped("FX_CardboardDustRiseMesh", _prefabDustRise, root.transform);
                ApplyNamedSubmeshMaterials(dustGo, new[]
                {
                    ("DustCloud",      matDust),
                    ("ChalkCreamLine", matChalk),
                }, castShadows: false);
            }

            var runner = root.AddComponent<PaengCardboardDustRunner>();
            runner.Init(dustGo != null ? dustGo.transform : null, new[] { matDust, matChalk }, duration);
            return root;
        }

        /// <summary>
        /// Skill 3 Playhouse Wall (Bahay-Bahayan):
        /// Spawns physical breakable 6.0m x 3.0m x 0.45m SM_Prop_BahayCardboardWall on Layer 8 (Environment)
        /// with exact BoxCollider blocking movement, camera, LoS & Tirador shots, 300 HP, 20s duration,
        /// springy 0.28s rise animation + 6.0m CardboardDustRise billow, and cardboard hit-wobble/crumble!
        /// </summary>
        public static PaengBahayWallRunner SpawnBahayCardboardWall(Vector3 pos, float yawDeg, float duration = 20f, float maxHp = 300f)
        {
            EnsureLoaded();
            var root = new GameObject("GADGET_Paeng_BahayCardboardWall");
            root.layer = 8; // Environment — physically blocks player CC, TPS camera, bots & Tirador shots!
            root.transform.position = pos;
            root.transform.rotation = Quaternion.Euler(0f, yawDeg, 0f);

            var boxCol = root.AddComponent<BoxCollider>();
            boxCol.center = new Vector3(0f, BAHAY_WALL_HEIGHT * 0.5f, 0f); // (0, 1.5, 0)
            boxCol.size   = new Vector3(BAHAY_WALL_WIDTH, BAHAY_WALL_HEIGHT, BAHAY_WALL_DEPTH); // (6.0, 3.0, 0.45)

            // Per-instance owned materials so Tirador hit-flash & damage tint affect ONLY this wall!
            var matKraft = CreateVertexColorPropMat(
                "MAT_Paeng_BahayKraft_Inst",
                fallbackCol: ColKraftTan,
                coreTint: new Color(0.96f, 0.92f, 0.86f, 1f),
                midTint:  new Color(1.07f, 1.03f, 0.96f, 1f),
                rimTint:  new Color(1.22f, 1.15f, 1.02f, 1f),
                coreInt: 1.06f, midInt: 1.17f, rimInt: 1.36f);
            var matDark = CreateToonSolidMat(
                "MAT_Paeng_BahayDark_Inst", ColCardboardDark, new Color(0.08f, 0.05f, 0.03f, 1f),
                new Color(0.32f, 0.22f, 0.14f, 1f), Color.black, 0f, 0.14f, 0.15f, 0.18f, 0.0014f, new Color(0.05f, 0.03f, 0.02f, 1f));
            var matTape = CreateToonSolidMat(
                "MAT_Paeng_BahayTape_Inst", ColMaskingTape, new Color(0.68f, 0.60f, 0.44f, 1f),
                ColChalkCream, Color.black, 0f, 0.24f, 0.22f, 0.30f, 0.0012f, new Color(0.38f, 0.30f, 0.18f, 1f));
            var matRed = CreateToonSolidMat(
                "MAT_Paeng_BahayCrayonRed_Inst", ColCrayonRed, new Color(0.54f, 0.08f, 0.08f, 1f),
                new Color(1.00f, 0.56f, 0.46f, 1f), Color.black, 0f, 0.32f, 0.32f, 0.34f, 0.0010f, new Color(0.36f, 0.06f, 0.06f, 1f));
            var matYel = CreateToonSolidMat(
                "MAT_Paeng_BahayCrayonYel_Inst", ColCrayonYellow, new Color(0.68f, 0.46f, 0.06f, 1f),
                ColSilkIvory, Color.black, 0f, 0.34f, 0.36f, 0.38f, 0.0010f, new Color(0.42f, 0.28f, 0.04f, 1f));
            var matBlu = CreateToonSolidMat(
                "MAT_Paeng_BahayCrayonBlu_Inst", ColCrayonBlue, new Color(0.08f, 0.20f, 0.54f, 1f),
                new Color(0.55f, 0.80f, 1.00f, 1f), Color.black, 0f, 0.32f, 0.34f, 0.36f, 0.0010f, new Color(0.06f, 0.14f, 0.36f, 1f));

            var bahayNamedMats = new[]
            {
                ("CardboardKraft", matKraft),
                ("CardboardDark",  matDark),
                ("MaskingTape",    matTape),
                ("CrayonRed",      matRed),
                ("CrayonYellow",   matYel),
                ("CrayonBlue",     matBlu),
            };
            var shutterNamedMats = new[]
            {
                ("CardboardKraft", matKraft),
                ("MaskingTape",    matTape),
            };

            GameObject wallGo;
            Transform wingLPivot = null;
            Transform wingRPivot = null;
            Transform[] shutterPivots = null;
            float[] shutterBaseYaws = null;
            float[] shutterOpenSigns = null;

            bool hasModularBahay = _prefabBahayCenter != null && _prefabBahayWingL != null &&
                                   _prefabBahayWingR != null && _prefabBahayShutter != null;
            if (hasModularBahay)
            {
                wallGo = new GameObject("SM_Prop_BahayCardboardWall_Modular");
                wallGo.transform.SetParent(root.transform, false);

                var centerGo = InstantiateWrapped("SM_Prop_BahayCenter_Live", _prefabBahayCenter, wallGo.transform);
                ApplyNamedSubmeshMaterials(centerGo, bahayNamedMats, castShadows: true);

                // Exact Blender -> Unity hinge positions: Blender bx=-1.000 -> Unity +1.000; bx=+1.000 -> Unity -1.000!
                wingLPivot = new GameObject("WingLPivot").transform;
                wingLPivot.SetParent(wallGo.transform, false);
                wingLPivot.localPosition = new Vector3(1.000f, 0f, 0f);
                var wingLGo = InstantiateWrapped("SM_Prop_BahayWingL_Live", _prefabBahayWingL, wingLPivot);
                ApplyNamedSubmeshMaterials(wingLGo, bahayNamedMats, castShadows: true);

                wingRPivot = new GameObject("WingRPivot").transform;
                wingRPivot.SetParent(wallGo.transform, false);
                wingRPivot.localPosition = new Vector3(-1.000f, 0f, 0f);
                var wingRGo = InstantiateWrapped("SM_Prop_BahayWingR_Live", _prefabBahayWingR, wingRPivot);
                ApplyNamedSubmeshMaterials(wingRGo, bahayNamedMats, castShadows: true);

                // Mount 8 hinged corrugated window shutters (front & back, left & right of each capiz window!)
                shutterPivots    = new Transform[8];
                shutterBaseYaws  = new float[8];
                shutterOpenSigns = new float[8];
                int sIdx = 0;

                // Each wing has window center at x=±1.00m (Unity), y=1.52m, front/back z=±0.159m
                // Shutter extends along Unity -X by default (baseYaw=0) or Unity +X (baseYaw=180)!
                var wingSpecs = new[] { (wingLPivot, 1.000f), (wingRPivot, -1.000f) };
                for (int wi = 0; wi < wingSpecs.Length; wi++)
                {
                    Transform wp = wingSpecs[wi].Item1;
                    float winCx = wingSpecs[wi].Item2;
                    for (int side = 0; side < 2; side++)
                    {
                        float faceZ = side == 0 ? 0.159f : -0.159f; // +Z front, -Z back
                        for (int lr = 0; lr < 2; lr++)
                        {
                            // lr=0: +X side of window (extends +X away from window -> baseYaw=180)
                            // lr=1: -X side of window (extends -X away from window -> baseYaw=0)
                            float hx = winCx + (lr == 0 ? 0.435f : -0.435f);
                            float baseYaw = lr == 0 ? 180f : 0f;
                            // Sign to swing shutter outward away from the cardboard wall (towards faceZ):
                            // For +X shutter (baseYaw=180), +yaw rotates +X toward -Z -> so toward +Z needs -1!
                            // For -X shutter (baseYaw=0),   +yaw rotates -X toward +Z -> so toward +Z needs +1!
                            float openSign = (lr == 0 ? -1f : 1f) * (faceZ > 0f ? 1f : -1f);

                            var sp = new GameObject($"ShutterPivot_{sIdx}").transform;
                            sp.SetParent(wp, false);
                            sp.localPosition = new Vector3(hx, 1.52f, faceZ);
                            sp.localRotation = Quaternion.Euler(0f, baseYaw + openSign * 11f, 0f);
                            var shGo = InstantiateWrapped($"SM_Prop_BahayShutter_{sIdx}", _prefabBahayShutter, sp);
                            ApplyNamedSubmeshMaterials(shGo, shutterNamedMats, castShadows: true);

                            shutterPivots[sIdx]    = sp;
                            shutterBaseYaws[sIdx]  = baseYaw;
                            shutterOpenSigns[sIdx] = openSign;
                            sIdx++;
                        }
                    }
                }
            }
            else if (_prefabBahayWall != null)
            {
                wallGo = InstantiateWrapped("SM_Prop_BahayCardboardWall_Live", _prefabBahayWall, root.transform);
                ApplyNamedSubmeshMaterials(wallGo, bahayNamedMats, castShadows: true);
            }
            else
            {
                wallGo = GameObject.CreatePrimitive(PrimitiveType.Cube);
                UnityEngine.Object.Destroy(wallGo.GetComponent<Collider>());
                wallGo.name = "SM_Prop_BahayCardboardWall_Fallback";
                wallGo.transform.SetParent(root.transform, false);
                wallGo.transform.localPosition = new Vector3(0f, BAHAY_WALL_HEIGHT * 0.5f, 0f);
                wallGo.transform.localScale = new Vector3(BAHAY_WALL_WIDTH, BAHAY_WALL_HEIGHT, 0.42f);
                wallGo.GetComponent<Renderer>().sharedMaterial = matKraft;
            }

            // Ensure child visual objects carry Layer 8 too (no extra colliders on visual children)
            foreach (var tr in wallGo.GetComponentsInChildren<Transform>(true))
                tr.gameObject.layer = 8;

            SpawnCardboardDustRise(pos, yawDeg, 0.98f);

            var runner = root.AddComponent<PaengBahayWallRunner>();
            runner.Init(
                wallGo.transform,
                wingLPivot,
                wingRPivot,
                shutterPivots,
                shutterBaseYaws,
                shutterOpenSigns,
                boxCol,
                new[] { matKraft, matDark, matTape, matRed, matYel, matBlu },
                matKraft,
                duration,
                maxHp);
            return runner;
        }

        /// <summary>
        /// Skill 3 Translucent Ghost Preview of SM_Prop_BahayCardboardWall (ZERO colliders!)
        /// showing the exact 6.0m x 3.0m rotatable cardboard fort silhouette before building!
        /// </summary>
        public static GameObject SpawnBahayGhostPreview(Transform parent)
        {
            EnsureLoaded();
            var matMain = CreateBahayGhostMat("MAT_Paeng_BahayGhostMain", isTrimAccent: false);
            var matTrim = CreateBahayGhostMat("MAT_Paeng_BahayGhostTrim", isTrimAccent: true);

            GameObject ghost;
            if (_prefabBahayWall != null)
            {
                ghost = InstantiateWrapped("FX_Paeng_BahayGhostPreview", _prefabBahayWall, parent);
                foreach (var c in ghost.GetComponentsInChildren<Collider>(true))
                    UnityEngine.Object.Destroy(c);
                ApplyNamedSubmeshMaterials(ghost, new[]
                {
                    ("CardboardKraft", matMain),
                    ("CardboardDark",  matMain),
                    ("MaskingTape",    matTrim),
                    ("CrayonRed",      matTrim),
                    ("CrayonYellow",   matTrim),
                    ("CrayonBlue",     matTrim),
                }, castShadows: false);
            }
            else
            {
                ghost = GameObject.CreatePrimitive(PrimitiveType.Cube);
                UnityEngine.Object.Destroy(ghost.GetComponent<Collider>());
                ghost.name = "FX_Paeng_BahayGhostPreview_Fallback";
                ghost.transform.SetParent(parent, false);
                ghost.transform.localPosition = new Vector3(0f, BAHAY_WALL_HEIGHT * 0.5f, 0f);
                ghost.transform.localScale = new Vector3(BAHAY_WALL_WIDTH, BAHAY_WALL_HEIGHT, 0.42f);
                ghost.GetComponent<Renderer>().sharedMaterial = matMain;
            }

            var cleanup = ghost.AddComponent<PaengBahayGhostHandle>();
            cleanup.Init(matMain, matTrim);
            return ghost;
        }

        /// <summary>
        /// Grounded chalk placement & blast preview ring (SM_FX_Paeng_GroundPreviewRing, native 2.0m radius)
        /// scaled cleanly to `radius` (6.0m amber for Spider Watch; 3.0m orange-ochre for Can Knockdown!).
        /// </summary>
        public static GameObject SpawnGroundPreviewRing(Transform parent, float radius, bool isOrange)
        {
            EnsureLoaded();
            float r = Mathf.Max(0.5f, radius);
            var ring = InstantiateWrapped(
                isOrange ? "FX_Paeng_PreviewRing_Orange" : "FX_Paeng_PreviewRing_Amber",
                _prefabPreviewRing,
                parent);
            float xzScale = r / NATIVE_UNIT_RADIUS;
            ring.transform.localScale = new Vector3(xzScale, 1.0f, xzScale);

            Color chalkCore = isOrange ? ColChalkOrange : ColChalkAmber;
            Color chalkEdge = isOrange ? ColPosporoRed  : ColDustTerra;
            Color washInner = isOrange ? new Color(0.98f, 0.52f, 0.16f, 1f) : new Color(0.98f, 0.78f, 0.24f, 1f);
            Color washOuter = isOrange ? new Color(0.88f, 0.28f, 0.10f, 1f) : new Color(0.90f, 0.54f, 0.12f, 1f);

            var matChalk = CreatePowderyChalkMat("MAT_FX_Paeng_PreviewChalk", chalkCore, chalkEdge, strength: 1.56f, alpha: 0.96f);
            var matWash  = CreatePreviewWashMat("MAT_FX_Paeng_PreviewWash", washInner, washOuter, strength: 1.24f, alpha: isOrange ? 0.28f : 0.22f);

            ApplyNamedSubmeshMaterials(ring, new[]
            {
                ("ChalkAmberRing", matChalk),
                ("PreviewWash",    matWash),
            }, castShadows: false);

            var handle = ring.AddComponent<PaengPreviewRingHandle>();
            handle.Init(matChalk, matWash, isOrange);
            return ring;
        }

        /// <summary>
        /// Attaches or refreshes Paeng's warm amber-gold through-wall Gagamba Spider Watch reveal silhouette (3.0s!).
        /// </summary>
        public static PaengGagambaRevealHandle ApplyGagambaReveal(BlendTargetBot bot, float duration = 3.0f)
        {
            if (bot == null || !bot.IsAlive) return null;
            EnsureLoaded();
            var handle = bot.GetComponent<PaengGagambaRevealHandle>();
            if (handle != null)
            {
                handle.Refresh(duration);
                return handle;
            }
            handle = bot.gameObject.AddComponent<PaengGagambaRevealHandle>();
            handle.Initialize(bot, duration);
            return handle;
        }

        public static void ClearGagambaReveal(BlendTargetBot bot)
        {
            if (bot == null) return;
            var handle = bot.GetComponent<PaengGagambaRevealHandle>();
            if (handle != null) UnityEngine.Object.Destroy(handle);
        }
    }

    // =========================================================================
    // LIVE FX & BREAKABLE GADGET COMPONENTS
    // =========================================================================

    /// <summary>
    /// Authentic articulated Filipino Sabong ng Gagamba prop controller:
    /// - Keeps the posporo matchbox sleeve solidly planted on the street (zero goofy box rocking!)
    /// - Slides the inner cardboard tray + green gumamela leaf pad open cleanly on equip/plant
    /// - Flexes & bounces the coconut-palm midrib tingting stick in the Manila breeze and on taps
    /// - Drives the Neoscona orb-weaver spider scuttling in quick arachnid bursts along the tingting stick
    ///   and independently rearing/fluttering its Pair I & II front fighting legs in threat posture!
    /// </summary>
    public class PaengGagambaPropRig : MonoBehaviour
    {
        private Transform _drawerPivot;
        private Transform _stickPivot;
        private Transform _spiderPivot;
        private Transform _frontLegsPivot;
        private bool _isDeployed;
        private float _seed;

        private float _drawerOpen01 = 1f;
        private float _equipAnimTimer = -1f;
        private float _tapImpulse;
        private float _alertIntensity;
        private bool _alertMode;

        // Arachnid burst-scuttle state along stick local +Y (0.045..0.122m)
        private float _spiderY = 0.094f;
        private float _targetSpiderY = 0.094f;
        private float _nextPatrolTime;
        private float _rearPose01;
        private float _targetRear01;

        private static readonly Quaternion StickBaseRot = Quaternion.Euler(3.5f, 0f, 13.0f);

        public void Init(
            Transform drawerPivot, Transform stickPivot,
            Transform spiderPivot, Transform frontLegsPivot, bool isDeployed)
        {
            _drawerPivot = drawerPivot;
            _stickPivot = stickPivot;
            _spiderPivot = spiderPivot;
            _frontLegsPivot = frontLegsPivot;
            _isDeployed = isDeployed;
            _seed = UnityEngine.Random.Range(0f, 6.28f);
            _spiderY = isDeployed ? 0.068f : 0.092f;
            _targetSpiderY = 0.096f;
            _nextPatrolTime = Time.time + (isDeployed ? 0.45f : 0.75f);
            _drawerOpen01 = isDeployed ? 0.35f : 1f;
            if (isDeployed)
                PlayEquipOpen();
        }

        public void PlayEquipOpen()
        {
            _alertMode = false;
            _alertIntensity = 0f;
            _equipAnimTimer = 0f;
            _drawerOpen01 = 0f;
            _spiderY = 0.044f;
            _targetSpiderY = 0.096f;
            _tapImpulse = 0.55f;
        }

        public void TriggerStickTap()
        {
            _tapImpulse = Mathf.Min(1.35f, _tapImpulse + 0.95f);
            _targetRear01 = 0.85f;
            _nextPatrolTime = Time.time + 0.65f;
        }

        public void TriggerAlertRearUp()
        {
            _alertMode = true;
            _tapImpulse = 1.25f;
            _targetSpiderY = 0.122f;
            _targetRear01 = 1.0f;
        }

        private void Update()
        {
            float dt = Time.deltaTime;
            float t = Time.time + _seed;

            // 1. Sliding posporo matchbox drawer (open = 0f, closed inside sleeve = +0.038f Unity X)
            if (_equipAnimTimer >= 0f)
            {
                _equipAnimTimer += dt;
                float u = Mathf.Clamp01(_equipAnimTimer / 0.36f);
                // Smooth cubic-out drawer slide with crisp tactile stop
                _drawerOpen01 = 1f - Mathf.Pow(1f - u, 3f);
                if (u >= 1f) _equipAnimTimer = -1f;
            }
            else
            {
                _drawerOpen01 = Mathf.MoveTowards(_drawerOpen01, 1f, dt * 3.5f);
            }

            if (_drawerPivot != null)
                _drawerPivot.localPosition = new Vector3(Mathf.Lerp(0.038f, 0f, _drawerOpen01), 0f, 0f);

            // 2. Coconut tingting stick breeze sway + springy coax-tap / lunge flex!
            _tapImpulse = Mathf.MoveTowards(_tapImpulse, 0f, dt * 2.8f);
            if (_alertMode)
                _alertIntensity = Mathf.MoveTowards(_alertIntensity, 1f, dt * 7.5f);

            if (_stickPivot != null)
            {
                float unfurlPitch = Mathf.Lerp(-26f, 0f, _drawerOpen01);
                float breezeX = Mathf.Sin(t * 2.4f) * 1.9f + Mathf.Cos(t * 4.1f) * 0.8f;
                float breezeZ = Mathf.Cos(t * 1.9f) * 1.6f;
                float tapSpring = Mathf.Sin(Time.time * 34f) * _tapImpulse * 8.5f;
                float alertBend = _alertIntensity * -6.5f;
                _stickPivot.localRotation = StickBaseRot * Quaternion.Euler(unfurlPitch + breezeX + tapSpring + alertBend, 0f, breezeZ + tapSpring * 0.45f);
            }

            // 3. Fighting Neoscona spider burst-scuttling along the tingting stick + threat rear-up!
            if (!_alertMode && Time.time >= _nextPatrolTime)
            {
                // Alternate between quick arachnid scuttle bursts & vigilant reared pauses!
                bool doRearPause = UnityEngine.Random.value < 0.48f;
                if (doRearPause)
                {
                    _targetRear01 = UnityEngine.Random.Range(0.55f, 0.92f);
                    _nextPatrolTime = Time.time + UnityEngine.Random.Range(0.75f, 1.35f);
                }
                else
                {
                    _targetSpiderY = _isDeployed
                        ? UnityEngine.Random.Range(0.064f, 0.116f)
                        : UnityEngine.Random.Range(0.074f, 0.106f);
                    _targetRear01 = UnityEngine.Random.Range(0.12f, 0.34f);
                    _nextPatrolTime = Time.time + UnityEngine.Random.Range(0.55f, 1.10f);
                }
            }

            float scuttleSpeed = _alertMode ? 0.38f : 0.19f;
            float prevY = _spiderY;
            _spiderY = Mathf.MoveTowards(_spiderY, _targetSpiderY, scuttleSpeed * dt);
            float moveVel = Mathf.Abs(_spiderY - prevY) / Mathf.Max(0.001f, dt);
            bool isScuttling = moveVel > 0.015f;

            _rearPose01 = Mathf.MoveTowards(_rearPose01, _alertMode ? 1.0f : _targetRear01, dt * (_alertMode ? 8.5f : 3.2f));

            if (_spiderPivot != null)
            {
                // Crisp arachnid stride jitter ONLY while scuttling along the tingting!
                float strideLat = isScuttling ? Mathf.Sin(t * 42f) * 0.0014f : 0f;
                float strideYaw = isScuttling ? Mathf.Cos(t * 42f) * 7.5f : Mathf.Sin(t * 1.7f) * 3.5f;
                float rearLiftZ = _rearPose01 * 0.0038f; // lifts cephalothorax subtly outward off stick!
                _spiderPivot.localPosition = new Vector3(strideLat, _spiderY, 0.0116f + rearLiftZ);

                // Positive Unity local X pitch rears the spider's front cephalothorax outward away from stick!
                float bodyPitch = Mathf.Lerp(10f, 36f, _rearPose01) + (_alertMode ? Mathf.Sin(t * 36f) * 4.5f : 0f);
                _spiderPivot.localRotation = Quaternion.Euler(bodyPitch, strideYaw, 0f);
            }

            // 4. Independent Pair I & II Fighting Front Legs rearing & sparring flutter!
            if (_frontLegsPivot != null)
            {
                float flutterFreq = _alertMode ? 44f : (isScuttling ? 34f : 18f);
                float flutterAmp  = _alertMode ? 14f : (_rearPose01 > 0.45f ? 7.5f : 2.5f);
                float legPitch = Mathf.Lerp(4f, 40f, _rearPose01) + Mathf.Sin(t * flutterFreq) * flutterAmp;
                float legSparRoll = Mathf.Cos(t * (flutterFreq * 0.82f)) * (flutterAmp * 0.72f);
                _frontLegsPivot.localRotation = Quaternion.Euler(legPitch, 0f, legSparRoll);
            }
        }
    }

    /// <summary>
    /// Animates SM_FX_Paeng_GagambaWebWatch breathing softly on the ground, then flashing golden-amber on trigger!
    /// </summary>
    public class PaengGagambaWebRunner : MonoBehaviour
    {
        private Transform _webTr;
        private Material[] _mats;
        private float[] _baseAlphas;
        private Light _light;
        private float _targetXZ;
        private float _elapsed;
        private bool _dissipating;
        private bool _alertFlash;
        private float _dissipateElapsed;
        private float _dissipateDur = 0.32f;

        public void Init(Transform webTr, Material[] mats, Light light, float targetXZ)
        {
            _webTr = webTr;
            _mats = mats;
            _light = light;
            _targetXZ = targetXZ;

            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                    _baseAlphas[i] = (_mats[i] != null && _mats[i].HasProperty("_Alpha"))
                        ? _mats[i].GetFloat("_Alpha") : 0.88f;
            }
            if (_webTr != null)
                _webTr.localScale = new Vector3(_targetXZ * 0.18f, 1f, _targetXZ * 0.18f);
        }

        public void TriggerAlertAndDissipate()
        {
            if (_dissipating) return;
            _dissipating = true;
            _alertFlash = true;
            _dissipateElapsed = 0f;
            _dissipateDur = 0.56f;
        }

        public void DissipateQuietly()
        {
            if (_dissipating) return;
            _dissipating = true;
            _alertFlash = false;
            _dissipateElapsed = 0f;
            _dissipateDur = 0.28f;
        }

        private void Update()
        {
            float dt = Time.deltaTime;
            _elapsed += dt;

            float popT = Mathf.Clamp01(_elapsed / 0.26f);
            float popEase = 1f - Mathf.Pow(1f - popT, 2.6f);

            float alphaMul = popT;
            float scaleMul = Mathf.Lerp(0.18f, 1.0f, popEase);
            float strBoost = 1.0f;

            if (_dissipating)
            {
                _dissipateElapsed += dt;
                float u = Mathf.Clamp01(_dissipateElapsed / Mathf.Max(0.05f, _dissipateDur));
                if (u >= 1f)
                {
                    Destroy(gameObject);
                    return;
                }
                if (_alertFlash)
                {
                    // Bright golden-amber silk sonar expansion pulse!
                    scaleMul = Mathf.Lerp(1.0f, 1.24f, 1f - (1f - u) * (1f - u));
                    alphaMul = 1f - Mathf.Pow(u, 1.4f);
                    strBoost = Mathf.Lerp(2.6f, 0.8f, u);
                }
                else
                {
                    scaleMul = Mathf.Lerp(1.0f, 0.72f, u);
                    alphaMul = 1f - u;
                }
            }
            else
            {
                float breath = 1f + 0.018f * Mathf.Sin(_elapsed * 2.4f);
                scaleMul *= breath;
            }

            if (_webTr != null)
            {
                float xz = _targetXZ * scaleMul;
                _webTr.localScale = new Vector3(xz, _alertFlash ? Mathf.Lerp(1.0f, 2.2f, Mathf.Clamp01(_dissipateElapsed / 0.35f)) : 1.0f, xz);
                _webTr.Rotate(0f, (_alertFlash ? 64f : 5.5f) * dt, 0f, Space.Self);
            }

            if (_mats != null)
            {
                for (int i = 0; i < _mats.Length; i++)
                {
                    var m = _mats[i];
                    if (m == null) continue;
                    if (m.HasProperty("_Alpha"))
                        m.SetFloat("_Alpha", _baseAlphas[i] * alphaMul);
                    if (_alertFlash && m.HasProperty("_Strength"))
                        m.SetFloat("_Strength", 1.50f * strBoost);
                }
            }

            if (_light != null)
            {
                float pulse = _alertFlash
                    ? 4.5f * (1f - Mathf.Clamp01(_dissipateElapsed / Mathf.Max(0.05f, _dissipateDur)))
                    : (1.05f + 0.25f * Mathf.Sin(_elapsed * 3.1f)) * alphaMul;
                _light.intensity = pulse;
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
    /// Deployed breakable Gagamba Spider Watch gadget (implements IKalyeahBreakableGadget, 50 HP, 6.0m watch radius!).
    /// Scans all active BlendTargetBots indefinitely until an enemy enters 6.0m -> leaps/chirps, reveals enemy 3.0s, & breaks!
    /// </summary>
    public class PaengGagambaWatchRunner : MonoBehaviour, IKalyeahBreakableGadget
    {
        public float MaxHp { get; private set; } = 50f;
        public float CurrentHp { get; private set; } = 50f;
        public bool IsActiveWatch => !_ended;

        private GameObject _propGo;
        private PaengGagambaPropRig _propRig;
        private PaengGagambaWebRunner _webRunner;
        private float _detectRadius = 6.0f;
        private float _armedAt;
        private bool _ended;
        private bool _leapingOut;
        private float _leapElapsed;
        private Action _onBroken;
        private Action<BlendTargetBot> _onSpotted;

        public void Init(
            GameObject propGo, PaengGagambaWebRunner webRunner,
            float detectRadius, float maxHp,
            Action onBroken, Action<BlendTargetBot> onSpotted)
        {
            _propGo = propGo;
            _propRig = propGo != null ? propGo.GetComponent<PaengGagambaPropRig>() : null;
            _webRunner = webRunner;
            _detectRadius = Mathf.Max(1.0f, detectRadius);
            MaxHp = Mathf.Max(10f, maxHp);
            CurrentHp = MaxHp;
            _onBroken = onBroken;
            _onSpotted = onSpotted;
            _armedAt = Time.time + 0.45f; // Crisp arming beat right after squat placement!
        }

        public void TakeGadgetDamage(float damage, Vector3 hitPoint)
        {
            if (_ended) return;
            CurrentHp = Mathf.Max(0f, CurrentHp - Mathf.Max(1f, damage));
            bool broken = CurrentHp <= 0.01f;
            PlaytestHitmarker.Trigger(broken ? new Color(1.0f, 0.34f, 0.22f, 1f) : new Color(1.0f, 0.84f, 0.34f, 1f), broken);
            if (broken)
            {
                PaengAudioSynth.PlayGagambaBreak(transform.position);
                BreakCleanly(silent: false);
            }
            else
            {
                PaengAudioSynth.PlayCardboardHit(hitPoint);
            }
        }

        public void BreakCleanly(bool silent)
        {
            if (_ended) return;
            _ended = true;
            if (_webRunner != null)
            {
                _webRunner.DissipateQuietly();
                _webRunner = null;
            }
            if (!silent)
            {
                SlingshotProjectile.SpawnPavementDustBurst(transform.position + Vector3.up * 0.12f, 0.20f);
                _onBroken?.Invoke();
            }
            Destroy(gameObject);
        }

        private void Update()
        {
            if (_leapingOut)
            {
                _leapElapsed += Time.deltaTime;
                // Beat 1 (0..0.24s): Aggressive front-leg threat rear-up & fierce sparring flutter on tingting!
                // Beat 2 (0.24..0.60s): Playful spring leap & smooth vanish!
                if (_leapElapsed < 0.24f)
                    return;

                float u = Mathf.Clamp01((_leapElapsed - 0.24f) / 0.36f);
                if (_propGo != null)
                {
                    _propGo.transform.localPosition = new Vector3(0f, Mathf.Sin(u * Mathf.PI) * 0.58f, 0f);
                    _propGo.transform.Rotate(0f, 480f * Time.deltaTime, 0f, Space.Self);
                    float s = Mathf.Lerp(1.75f, 0.04f, u * u);
                    _propGo.transform.localScale = Vector3.one * s;
                }
                if (u >= 1f)
                    Destroy(gameObject);
                return;
            }

            if (_ended || Time.time < _armedAt) return;

            float rSq = _detectRadius * _detectRadius;
            Vector3 myPos = transform.position;
            BlendTargetBot spotted = null;
            float bestSq = rSq;

            for (int i = 0; i < BlendTargetBot.AllActive.Count; i++)
            {
                var bot = BlendTargetBot.AllActive[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;
                Vector3 d = bot.transform.position - myPos;
                if (Mathf.Abs(d.y) > 2.6f) continue;
                float sq = d.x * d.x + d.z * d.z;
                if (sq <= bestSq)
                {
                    bestSq = sq;
                    spotted = bot;
                }
            }

            if (spotted != null)
            {
                TriggerSpiderAlert(spotted);
            }
        }

        private void TriggerSpiderAlert(BlendTargetBot bot)
        {
            _ended = true;
            _leapingOut = true;
            _leapElapsed = 0f;

            var col = GetComponent<Collider>();
            if (col != null) col.enabled = false;

            if (_propRig != null)
                _propRig.TriggerAlertRearUp();

            if (_webRunner != null)
            {
                _webRunner.TriggerAlertAndDissipate();
                _webRunner = null;
            }

            bot.TriggerReveal(3.0f);
            PaengAudioSynth.PlaySpiderSonarAlert(transform.position);
            _onSpotted?.Invoke(bot);
        }

        private void OnDestroy()
        {
            if (_webRunner != null)
            {
                _webRunner.DissipateQuietly();
                _webRunner = null;
            }
        }
    }

    /// <summary>
    /// Explosive organic Tumbang Preso impact burst runner (SM_FX_Paeng_TumbangBurst scaled to 3.0m!).
    /// </summary>
    public class PaengTumbangBurstRunner : MonoBehaviour
    {
        private Transform _burstTr;
        private Material[] _mats;
        private float[] _baseAlphas;
        private Light _light;
        private float _targetXZ;
        private float _elapsed;
        private float _duration = 0.96f;

        public void Init(Transform burstTr, Material[] mats, Light light, float targetXZ, float duration)
        {
            _burstTr = burstTr;
            _mats = mats;
            _light = light;
            _targetXZ = targetXZ;
            _duration = Mathf.Max(0.4f, duration);

            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                    _baseAlphas[i] = (_mats[i] != null && _mats[i].HasProperty("_Alpha"))
                        ? _mats[i].GetFloat("_Alpha") : 0.90f;
            }
            if (_burstTr != null)
                _burstTr.localScale = new Vector3(_targetXZ * 0.22f, 0.25f, _targetXZ * 0.22f);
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

            // 3-Beat Lush AAA Envelope:
            // Beat 1 (0.00..0.13s): Snappy cubic-out radial impact expansion + warm sunlit energy flash!
            // Beat 2 (0.13..0.38s): Full lush swirling 3.0m peak hold so the street-dust & sweeps sing!
            // Beat 3 (0.38..1.00s): Silky fast-in / exponential slow-out dissolve!
            float popT = Mathf.Clamp01(_elapsed / 0.13f);
            float popEase = 1f - Mathf.Pow(1f - popT, 3.2f);
            float overshoot = popT < 1f ? Mathf.Sin(popT * Mathf.PI) * 0.06f : 0f;
            float decayT = Mathf.Clamp01((u - 0.36f) / 0.64f);
            float fadeOut = 1f - (1f - Mathf.Exp(-decayT * 3.8f)) / (1f - Mathf.Exp(-3.8f));
            float flashBoost = 1f + 0.42f * Mathf.Exp(-_elapsed * 14f);

            if (_burstTr != null)
            {
                float xz = Mathf.Lerp(_targetXZ * 0.24f, _targetXZ * 1.08f, popEase) * (1f + overshoot + 0.07f * u);
                float y  = Mathf.Lerp(0.28f, 1.16f, popEase) * (1f + overshoot * 1.4f + 0.20f * u);
                _burstTr.localScale = new Vector3(xz, y, xz);
                _burstTr.Rotate(0f, Mathf.Lerp(195f, 22f, u) * dt, 0f, Space.Self);
            }

            if (_mats != null)
            {
                for (int i = 0; i < _mats.Length; i++)
                {
                    var m = _mats[i];
                    if (m == null) continue;
                    // Chalk ring lingers slightly longer than dust/sweeps for crisp ground punctuation!
                    float matFade = (i == 1) ? Mathf.Pow(fadeOut, 0.72f) : fadeOut;
                    if (m.HasProperty("_Alpha"))
                        m.SetFloat("_Alpha", _baseAlphas[i] * matFade);
                    if (m.HasProperty("_Strength"))
                        m.SetFloat("_Strength", (i == 0 ? 1.28f : (i == 1 ? 1.68f : 1.74f)) * flashBoost);
                }
            }

            if (_light != null)
                _light.intensity = 4.6f * Mathf.Exp(-u * 4.8f);
        }

        private void OnDestroy()
        {
            if (_mats == null) return;
            for (int i = 0; i < _mats.Length; i++)
                if (_mats[i] != null) Destroy(_mats[i]);
        }
    }

    /// <summary>
    /// Playful tumbling, spinning, bouncing evaporated milk can (SM_Prop_LataCan) launched ~2.4m on Tumbang Preso impact!
    /// </summary>
    public class PaengLataTumbleRunner : MonoBehaviour
    {
        private Transform _canTr;
        private Vector3 _vel;
        private Vector3 _spinDeg;
        private int _envMask;
        private int _bounces;
        private float _elapsed;
        private const float LIFETIME = 2.65f;

        public void Init(Transform canTr, Vector3 horizontalDir, int envMask)
        {
            _canTr = canTr;
            _envMask = envMask;
            Vector3 d = new Vector3(horizontalDir.x, 0f, horizontalDir.z);
            if (d.sqrMagnitude < 1e-4f) d = Vector3.forward;
            d.Normalize();

            // Arc flies ~2.4m away with 2-3 playful metallic bounces!
            _vel = d * 3.55f + Vector3.up * 3.85f;
            _spinDeg = new Vector3(
                UnityEngine.Random.Range(480f, 760f),
                UnityEngine.Random.Range(-420f, 420f),
                UnityEngine.Random.Range(520f, 840f));
        }

        private void Update()
        {
            float dt = Time.deltaTime;
            _elapsed += dt;
            if (_elapsed >= LIFETIME)
            {
                Destroy(gameObject);
                return;
            }

            _vel.y -= 14.5f * dt;
            Vector3 step = _vel * dt;
            float dist = step.magnitude;

            if (dist > 0.0005f)
            {
                if (Physics.Raycast(transform.position + Vector3.up * 0.04f, step / dist, out RaycastHit hit, dist + 0.08f, _envMask, QueryTriggerInteraction.Ignore))
                {
                    transform.position = hit.point + hit.normal * 0.06f;
                    Vector3 refl = Vector3.Reflect(_vel, hit.normal);
                    _vel = new Vector3(refl.x * 0.56f, Mathf.Abs(refl.y) * 0.48f, refl.z * 0.56f);
                    _spinDeg *= 0.68f;
                    if (_bounces < 3 && _vel.magnitude > 0.75f)
                    {
                        _bounces++;
                        PaengAudioSynth.PlayLataBounce(transform.position, Mathf.Lerp(0.75f, 0.28f, _bounces / 3.0f));
                        SlingshotProjectile.SpawnPavementDustBurst(hit.point, 0.10f);
                    }
                    else if (_vel.y < 0.45f)
                    {
                        _vel.y = 0f;
                        _vel.x *= 0.45f;
                        _vel.z *= 0.45f;
                    }
                }
                else
                {
                    transform.position += step;
                }
            }

            if (_canTr != null)
            {
                _canTr.Rotate(_spinDeg * dt, Space.Self);
                if (_elapsed > LIFETIME - 0.45f)
                {
                    float shrink = 1f - Mathf.Clamp01((_elapsed - (LIFETIME - 0.45f)) / 0.45f);
                    _canTr.localScale = Vector3.one * (1.52f * shrink);
                }
            }
        }
    }

    /// <summary>
    /// Authentic Tumbang Preso rubber tsinelas rebound & asphalt skid after striking the milk lata can!
    /// </summary>
    public class PaengTsinelasReboundRunner : MonoBehaviour
    {
        private Transform _slipperTr;
        private Vector3 _vel;
        private Vector3 _spinDeg;
        private int _envMask;
        private int _bounces;
        private float _elapsed;
        private const float LIFETIME = 1.60f;

        public void Init(Transform slipperTr, Vector3 throwDir, int envMask)
        {
            _slipperTr = slipperTr;
            _envMask = envMask;
            Vector3 fwd = new Vector3(throwDir.x, 0f, throwDir.z);
            if (fwd.sqrMagnitude < 1e-4f) fwd = Vector3.forward;
            fwd.Normalize();
            Vector3 side = Vector3.Cross(Vector3.up, fwd) * (UnityEngine.Random.value > 0.5f ? 1f : -1f);

            // Rebounds crisply back-sideways off the tin can just like real Tumbang Preso!
            _vel = (-fwd * 1.45f + side * 1.70f) + Vector3.up * 2.65f;
            _spinDeg = new Vector3(
                UnityEngine.Random.Range(320f, 520f),
                UnityEngine.Random.Range(720f, 1080f),
                UnityEngine.Random.Range(-280f, 280f));
        }

        private void Update()
        {
            float dt = Time.deltaTime;
            _elapsed += dt;
            if (_elapsed >= LIFETIME)
            {
                Destroy(gameObject);
                return;
            }

            _vel.y -= 13.8f * dt;
            Vector3 step = _vel * dt;
            float dist = step.magnitude;

            if (dist > 0.0004f)
            {
                if (Physics.Raycast(transform.position + Vector3.up * 0.03f, step / dist, out RaycastHit hit, dist + 0.06f, _envMask, QueryTriggerInteraction.Ignore))
                {
                    transform.position = hit.point + hit.normal * 0.025f;
                    Vector3 refl = Vector3.Reflect(_vel, hit.normal);
                    _vel = new Vector3(refl.x * 0.46f, Mathf.Abs(refl.y) * 0.34f, refl.z * 0.46f);
                    _spinDeg *= 0.42f;
                    if (_bounces < 2 && _vel.magnitude > 0.55f)
                    {
                        _bounces++;
                        PaengAudioSynth.PlayTsinelasRebound(transform.position);
                        SlingshotProjectile.SpawnPavementDustBurst(hit.point, 0.08f);
                    }
                    else
                    {
                        _vel.y = 0f;
                        _vel.x *= 0.72f;
                        _vel.z *= 0.72f;
                        _spinDeg *= 0.55f;
                    }
                }
                else
                {
                    transform.position += step;
                }
            }

            if (_slipperTr != null)
            {
                _slipperTr.Rotate(_spinDeg * dt, Space.Self);
                if (_elapsed > LIFETIME - 0.34f)
                {
                    float shrink = 1f - Mathf.Clamp01((_elapsed - (LIFETIME - 0.34f)) / 0.34f);
                    _slipperTr.localScale = Vector3.one * (1.38f * shrink);
                }
            }
        }
    }

    /// <summary>
    /// Base street-dust billow along the 6.0m Bahay-Bahayan Cardboard Fort footprint (SM_FX_Paeng_CardboardDustRise).
    /// </summary>
    public class PaengCardboardDustRunner : MonoBehaviour
    {
        private Transform _dustTr;
        private Material[] _mats;
        private float[] _baseAlphas;
        private float _elapsed;
        private float _duration = 0.95f;

        public void Init(Transform dustTr, Material[] mats, float duration)
        {
            _dustTr = dustTr;
            _mats = mats;
            _duration = Mathf.Max(0.4f, duration);
            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                    _baseAlphas[i] = (_mats[i] != null && _mats[i].HasProperty("_Alpha"))
                        ? _mats[i].GetFloat("_Alpha") : 0.88f;
            }
            if (_dustTr != null)
                _dustTr.localScale = new Vector3(0.75f, 0.25f, 0.45f);
        }

        private void Update()
        {
            _elapsed += Time.deltaTime;
            float u = Mathf.Clamp01(_elapsed / _duration);
            if (u >= 1f)
            {
                Destroy(gameObject);
                return;
            }
            // 3-Beat Lush Wing-Unfold Dust Envelope:
            // Beat 1 (0..0.18s): Snappy outward wing-slam billow expansion!
            // Beat 2 (0.18..0.42s): Lush sunlit Manila street-dust crown hang!
            // Beat 3 (0.42..1.00s): Smooth exponential slow-out settle!
            float pop = 1f - Mathf.Pow(1f - Mathf.Clamp01(_elapsed / 0.18f), 2.8f);
            float decayT = Mathf.Clamp01((u - 0.38f) / 0.62f);
            float fade = 1f - (1f - Mathf.Exp(-decayT * 3.6f)) / (1f - Mathf.Exp(-3.6f));
            if (_dustTr != null)
            {
                float x = Mathf.Lerp(0.72f, 1.08f, pop);
                float y = Mathf.Lerp(0.24f, 1.24f, pop) * (1f + 0.16f * u);
                float z = Mathf.Lerp(0.42f, 1.32f, pop);
                _dustTr.localScale = new Vector3(x, y, z);
            }
            if (_mats != null)
            {
                for (int i = 0; i < _mats.Length; i++)
                {
                    var m = _mats[i];
                    if (m != null && m.HasProperty("_Alpha"))
                        m.SetFloat("_Alpha", _baseAlphas[i] * fade);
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
    /// Physical Breakable Bahay-Bahayan Cardboard Fort Wall (6.0m x 3.0m x 0.45m, 300 HP, 20s duration!):
    /// Features hinged unfolding corrugated appliance-box wings, 8 fluttering/rattling cardboard window
    /// shutters, directional Tirador hit recoil on the struck panel, and independent wing collapse!
    /// </summary>
    public class PaengBahayWallRunner : MonoBehaviour, IKalyeahBreakableGadget
    {
        public float MaxHp { get; private set; } = 300f;
        public float CurrentHp { get; private set; } = 300f;
        public float RemainingDuration => Mathf.Max(0f, _duration - _elapsed);
        public bool IsStanding => !_collapsing;

        private Transform _wallTr;
        private Transform _wingL;
        private Transform _wingR;
        private Transform[] _shutters;
        private float[] _shutterBaseYaws;
        private float[] _shutterOpenSigns;
        private BoxCollider _boxCol;
        private Material[] _ownedMats;
        private Material _kraftMat;
        private float _duration = 20f;
        private float _elapsed;
        private float _shakeTimer;
        private float _flashTimer;
        private float _wingLRecoil;
        private float _wingRRecoil;
        private float _shutterRattle;
        private bool _collapsing;
        private float _collapseElapsed;
        private float _collapseTiltSign = 1f;
        private GUIStyle _barLabelStyle;

        public void Init(
            Transform wallTr,
            Transform wingL,
            Transform wingR,
            Transform[] shutters,
            float[] shutterBaseYaws,
            float[] shutterOpenSigns,
            BoxCollider boxCol,
            Material[] ownedMats,
            Material kraftMat,
            float duration,
            float maxHp)
        {
            _wallTr = wallTr;
            _wingL = wingL;
            _wingR = wingR;
            _shutters = shutters;
            _shutterBaseYaws = shutterBaseYaws;
            _shutterOpenSigns = shutterOpenSigns;
            _boxCol = boxCol;
            _ownedMats = ownedMats;
            _kraftMat = kraftMat;
            _duration = Mathf.Max(2.0f, duration);
            MaxHp = Mathf.Max(50f, maxHp);
            CurrentHp = MaxHp;
            _collapseTiltSign = UnityEngine.Random.value > 0.5f ? 1f : -1f;

            if (_wallTr != null)
            {
                if (_wingL != null && _wingR != null)
                {
                    _wallTr.localScale = new Vector3(0.96f, 0.20f, 0.96f);
                    _wallTr.localRotation = Quaternion.Euler(74f, 0f, 0f);
                    _wingL.localRotation = Quaternion.Euler(0f, 74f, 0f);
                    _wingR.localRotation = Quaternion.Euler(0f, -74f, 0f);
                }
                else
                {
                    _wallTr.localScale = new Vector3(0.92f, 0.08f, 0.92f);
                    _wallTr.localPosition = new Vector3(0f, -0.22f, 0f);
                }
            }
        }

        public void TakeGadgetDamage(float damage, Vector3 hitPoint)
        {
            if (_collapsing) return;
            CurrentHp = Mathf.Max(0f, CurrentHp - Mathf.Max(1f, damage));
            _shakeTimer = 0.26f;
            _flashTimer = 0.14f;
            _shutterRattle = 1.0f;

            // Directional hinge recoil on whichever cardboard wing was hit!
            Vector3 localHit = transform.InverseTransformPoint(hitPoint);
            float hitSideSign = localHit.z >= 0f ? 1f : -1f;
            if (localHit.x > 0.75f)
                _wingLRecoil = 9.5f * hitSideSign;
            else if (localHit.x < -0.75f)
                _wingRRecoil = -9.5f * hitSideSign;
            else
            {
                _wingLRecoil = 5.0f * hitSideSign;
                _wingRRecoil = -5.0f * hitSideSign;
            }

            SlingshotProjectile.SpawnPavementDustBurst(hitPoint, 0.12f);

            bool broken = CurrentHp <= 0.01f;
            PlaytestHitmarker.Trigger(broken ? new Color(1.0f, 0.32f, 0.20f, 1f) : new Color(1.0f, 0.84f, 0.36f, 1f), broken);

            if (broken)
            {
                BeginCollapse(brokenByDamage: true);
            }
            else
            {
                PaengAudioSynth.PlayCardboardHit(hitPoint);
            }
        }

        public void ForceCollapseNow()
        {
            BeginCollapse(brokenByDamage: false);
        }

        private void BeginCollapse(bool brokenByDamage)
        {
            if (_collapsing) return;
            _collapsing = true;
            _collapseElapsed = 0f;

            if (_boxCol != null) _boxCol.enabled = false;
            PaengVFXFactory.SpawnCardboardDustRise(transform.position, transform.eulerAngles.y, 0.88f);
            PaengAudioSynth.PlayCardboardCrumble(transform.position + Vector3.up * 1.1f);

            if (brokenByDamage && KalyeahVisualStyleSwitcher.Instance != null)
                KalyeahVisualStyleSwitcher.Instance.ShowToast("BAHAY-BAHAYAN FORT BROKEN!", 1.8f);
        }

        private void Update()
        {
            float dt = Time.deltaTime;

            if (_collapsing)
            {
                _collapseElapsed += dt;
                float u = Mathf.Clamp01(_collapseElapsed / 0.42f);
                if (u >= 1f)
                {
                    Destroy(gameObject);
                    return;
                }
                float ease = u * u;
                if (_wallTr != null)
                {
                    _wallTr.localRotation = Quaternion.Euler(ease * 80f * _collapseTiltSign, 0f, 0f);
                    _wallTr.localPosition = new Vector3(0f, -ease * 0.55f, 0f);
                    _wallTr.localScale = new Vector3(Mathf.Lerp(1f, 0.90f, ease), Mathf.Lerp(1f, 0.22f, ease), 1f);
                }
                if (_wingL != null) _wingL.localRotation = Quaternion.Euler(0f, ease * 62f * _collapseTiltSign, 0f);
                if (_wingR != null) _wingR.localRotation = Quaternion.Euler(0f, -ease * 54f * _collapseTiltSign, 0f);
                return;
            }

            _elapsed += dt;
            if (_elapsed >= _duration)
            {
                BeginCollapse(brokenByDamage: false);
                return;
            }

            // Springy 0.36s Bahay-Bahayan unfolding pop-up animation (center pops upright, wings unfold open!)
            float riseT = Mathf.Clamp01(_elapsed / 0.32f);
            float riseEase = 1f - Mathf.Pow(1f - riseT, 3.0f);
            float popBounce = riseT < 1f ? Mathf.Sin(riseT * Mathf.PI) * 0.068f : 0f;

            float wingT = Mathf.Clamp01((_elapsed - 0.04f) / 0.34f);
            float wingEase = 1f - Mathf.Pow(1f - wingT, 3.0f);
            // Crisp elastic overshoot (-6.5 deg -> 0 deg) as corrugated flaps snap fully open!
            float wingOver = wingT < 1f ? Mathf.Sin(wingT * Mathf.PI * 1.45f) * (1f - wingT) * 11.5f : 0f;

            float shakeX = 0f;
            float shakeRoll = 0f;
            if (_shakeTimer > 0f)
            {
                _shakeTimer = Mathf.Max(0f, _shakeTimer - dt);
                float amp = _shakeTimer / 0.26f;
                shakeX = Mathf.Sin(Time.time * 68f) * 0.058f * amp;
                shakeRoll = Mathf.Cos(Time.time * 54f) * 2.6f * amp;
            }
            _wingLRecoil = Mathf.Lerp(_wingLRecoil, 0f, dt * 11f);
            _wingRRecoil = Mathf.Lerp(_wingRRecoil, 0f, dt * 11f);
            _shutterRattle = Mathf.MoveTowards(_shutterRattle, 0f, dt * 2.4f);

            if (_wallTr != null)
            {
                if (_wingL != null && _wingR != null)
                {
                    float centerPitch = Mathf.Lerp(74f, 0f, riseEase) - Mathf.Sin(riseT * Mathf.PI) * (1f - riseT) * 9.5f;
                    float sx = Mathf.Lerp(0.96f, 1.00f, riseEase) + popBounce * 0.25f;
                    float sy = Mathf.Lerp(0.24f, 1.00f, riseEase) + popBounce;
                    _wallTr.localScale = new Vector3(sx, sy, 1.0f);
                    _wallTr.localPosition = new Vector3(shakeX, 0f, 0f);
                    _wallTr.localRotation = Quaternion.Euler(centerPitch + shakeRoll * 0.65f, 0f, shakeRoll);

                    float foldL = Mathf.Lerp(74f, 0f, wingEase) - wingOver + _wingLRecoil * Mathf.Cos(Time.time * 42f);
                    float foldR = Mathf.Lerp(-74f, 0f, wingEase) + wingOver + _wingRRecoil * Mathf.Cos(Time.time * 42f);
                    _wingL.localRotation = Quaternion.Euler(0f, foldL, 0f);
                    _wingR.localRotation = Quaternion.Euler(0f, foldR, 0f);
                }
                else
                {
                    float sx = Mathf.Lerp(0.92f, 1.00f, riseEase) + popBounce * 0.35f;
                    float sy = Mathf.Lerp(0.08f, 1.00f, riseEase) + popBounce;
                    _wallTr.localScale = new Vector3(sx, sy, 1.0f);
                    _wallTr.localPosition = new Vector3(shakeX, Mathf.Lerp(-0.22f, 0f, riseEase), 0f);
                    _wallTr.localRotation = Quaternion.Euler(shakeRoll * 0.7f, 0f, shakeRoll);
                }
            }

            // Living corrugated cardboard window shutters: staggered pop-open + gentle Manila breeze + hit rattle!
            if (_shutters != null)
            {
                for (int i = 0; i < _shutters.Length; i++)
                {
                    var sh = _shutters[i];
                    if (sh == null) continue;
                    float stDelay = 0.10f + (i % 4) * 0.035f;
                    float st = Mathf.Clamp01((_elapsed - stDelay) / 0.30f);
                    float stEase = 1f - Mathf.Pow(1f - st, 3f);
                    float stOver = st < 1f ? Mathf.Sin(st * Mathf.PI * 1.5f) * (1f - st) * 14f : 0f;
                    float breeze = Mathf.Sin(Time.time * (2.3f + (i % 3) * 0.45f) + i * 1.37f) * 2.8f;
                    float rattle = _shutterRattle > 0.001f
                        ? Mathf.Sin(Time.time * (48f + i * 3.5f)) * _shutterRattle * 16.5f : 0f;
                    // Swings from folded flat over window (~168 deg inward) -> propped open at +12 deg outward!
                    float openAngle = Mathf.Lerp(152f, 12f, stEase) - stOver + breeze + rattle;
                    sh.localRotation = Quaternion.Euler(0f, _shutterBaseYaws[i] + _shutterOpenSigns[i] * openAngle, 0f);
                }
            }

            // Tactile hit flash + progressive cardboard wear darkening as HP drops!
            if (_kraftMat != null)
            {
                if (_flashTimer > 0f)
                {
                    _flashTimer = Mathf.Max(0f, _flashTimer - dt);
                    float f = _flashTimer / 0.14f;
                    if (_kraftMat.HasProperty("_Intensity")) _kraftMat.SetFloat("_Intensity", Mathf.Lerp(1.06f, 1.65f, f));
                    if (_kraftMat.HasProperty("_MidIntensity")) _kraftMat.SetFloat("_MidIntensity", Mathf.Lerp(1.17f, 1.85f, f));
                }
                else
                {
                    float hpFrac = Mathf.Clamp01(CurrentHp / Mathf.Max(1f, MaxHp));
                    float wear = Mathf.Lerp(0.80f, 1.00f, hpFrac);
                    if (_kraftMat.HasProperty("_Intensity")) _kraftMat.SetFloat("_Intensity", 1.06f * wear);
                    if (_kraftMat.HasProperty("_MidIntensity")) _kraftMat.SetFloat("_MidIntensity", 1.17f * wear);
                }
            }
        }

        private void OnGUI()
        {
            if (_collapsing) return;
            Camera cam = Camera.main;
            if (cam == null) return;

            Vector3 worldTop = transform.position + Vector3.up * (PaengVFXFactory.BAHAY_WALL_HEIGHT + 0.26f);
            float dist = Vector3.Distance(cam.transform.position, worldTop);
            bool damaged = CurrentHp < MaxHp - 0.5f;
            if (dist > (damaged ? 30f : 18f)) return;

            Vector3 sp = cam.WorldToScreenPoint(worldTop);
            if (sp.z <= 0.1f) return;

            float gx = sp.x;
            float gy = Screen.height - sp.y;
            float uiScale = Mathf.Clamp(Screen.height / 760f, 0.85f, 1.35f);
            float barW = 112f * uiScale;
            float barH = 8f * uiScale;
            float bx = gx - barW * 0.5f;
            float by = gy - barH * 0.5f;

            if (_barLabelStyle == null)
            {
                _barLabelStyle = new GUIStyle(GUI.skin.label)
                {
                    alignment = TextAnchor.MiddleCenter,
                    fontStyle = FontStyle.Bold
                };
            }
            _barLabelStyle.fontSize = Mathf.RoundToInt(11f * uiScale);

            Color prev = GUI.color;
            GUI.color = new Color(0.08f, 0.05f, 0.04f, 0.82f);
            GUI.DrawTexture(new Rect(bx - 2f, by - 2f, barW + 4f, barH + 4f), Texture2D.whiteTexture);

            float hp01 = Mathf.Clamp01(CurrentHp / Mathf.Max(1f, MaxHp));
            GUI.color = Color.Lerp(new Color(0.96f, 0.34f, 0.16f, 0.96f), new Color(0.98f, 0.76f, 0.28f, 0.96f), hp01);
            GUI.DrawTexture(new Rect(bx, by, barW * hp01, barH), Texture2D.whiteTexture);

            GUI.color = Color.white;
            _barLabelStyle.normal.textColor = new Color(1.0f, 0.94f, 0.78f, 0.96f);
            GUI.Label(new Rect(gx - 95f * uiScale, by - 16f * uiScale, 190f * uiScale, 16f * uiScale),
                $"BAHAY FORT  {Mathf.CeilToInt(CurrentHp)}/{Mathf.RoundToInt(MaxHp)} · {RemainingDuration:0}s",
                _barLabelStyle);
            GUI.color = prev;
        }

        private void OnDestroy()
        {
            if (_ownedMats == null) return;
            for (int i = 0; i < _ownedMats.Length; i++)
                if (_ownedMats[i] != null) Destroy(_ownedMats[i]);
        }
    }

    public class PaengBahayGhostHandle : MonoBehaviour
    {
        private Material _matMain;
        private Material _matTrim;

        public void Init(Material matMain, Material matTrim)
        {
            _matMain = matMain;
            _matTrim = matTrim;
        }

        private void Update()
        {
            float pulse = 0.88f + 0.12f * Mathf.Sin(Time.time * 4.5f);
            if (_matMain != null && _matMain.HasProperty("_Alpha"))
                _matMain.SetFloat("_Alpha", 0.36f * pulse);
            if (_matTrim != null && _matTrim.HasProperty("_Alpha"))
                _matTrim.SetFloat("_Alpha", 0.56f * pulse);
        }

        private void OnDestroy()
        {
            if (_matMain != null) Destroy(_matMain);
            if (_matTrim != null) Destroy(_matTrim);
        }
    }

    public class PaengPreviewRingHandle : MonoBehaviour
    {
        private Material _matChalk;
        private Material _matWash;
        private bool _isOrange;

        public void Init(Material matChalk, Material matWash, bool isOrange)
        {
            _matChalk = matChalk;
            _matWash = matWash;
            _isOrange = isOrange;
        }

        private void Update()
        {
            transform.Rotate(0f, (_isOrange ? 36f : 18f) * Time.deltaTime, 0f, Space.Self);
        }

        private void OnDestroy()
        {
            if (_matChalk != null) Destroy(_matChalk);
            if (_matWash != null) Destroy(_matWash);
        }
    }

    /// <summary>
    /// Warm amber-gold through-wall Gagamba Spider Watch reveal silhouette cloned onto active BlendTargetBot SMRs (3.0s!).
    /// </summary>
    public class PaengGagambaRevealHandle : MonoBehaviour
    {
        private BlendTargetBot _bot;
        private GameObject _root;
        private Material _silMat;
        private Material _crestMat;
        private GameObject _crestGo;
        private float _elapsed;
        private float _duration;

        public void Initialize(BlendTargetBot bot, float duration)
        {
            _bot = bot;
            _duration = Mathf.Max(0.4f, duration);
            _elapsed = 0f;

            _root = new GameObject("FX_Paeng_GagambaReveal_Root");
            _root.transform.SetParent(bot.transform, false);

            // Warm amber-gold through-wall silhouette (ZTest Always via KardingWallRevealURP!)
            _silMat = KardingVFXFactory.CreateWallRevealMat(
                new Color(1.00f, 0.56f, 0.08f, 1f),
                new Color(1.00f, 0.90f, 0.36f, 1f),
                strength: 2.55f,
                alpha: 0.90f,
                beamMode: 0f,
                scanlineAmt: 0f);

            var srcSmrs = _bot.GetComponentsInChildren<SkinnedMeshRenderer>(false);
            foreach (var src in srcSmrs)
            {
                if (src == null || src.sharedMesh == null) continue;
                if (src.transform.IsChildOf(_root.transform)) continue;
                if (src.name.Contains("LOD1") || src.name.Contains("LOD2")) continue;

                var cloneGo = new GameObject("PaengRevealSil_" + src.name);
                cloneGo.transform.SetParent(_root.transform, false);
                var smr = cloneGo.AddComponent<SkinnedMeshRenderer>();
                smr.sharedMesh = src.sharedMesh;
                smr.bones = src.bones;
                smr.rootBone = src.rootBone;
                smr.updateWhenOffscreen = true;
                smr.shadowCastingMode = ShadowCastingMode.Off;
                smr.receiveShadows = false;
                var mats = new Material[src.sharedMaterials.Length];
                for (int i = 0; i < mats.Length; i++) mats[i] = _silMat;
                smr.sharedMaterials = mats;
            }

            // Small glowing golden spider-alert diamond pip floating above spotted bot's head (through-wall!)
            _crestMat = KardingVFXFactory.CreateWallRevealMat(
                new Color(1.00f, 0.80f, 0.16f, 1f),
                new Color(1.00f, 0.96f, 0.72f, 1f),
                strength: 2.80f,
                alpha: 0.94f,
                beamMode: 1f,
                scanlineAmt: 0f);
            _crestGo = GameObject.CreatePrimitive(PrimitiveType.Cube);
            Destroy(_crestGo.GetComponent<Collider>());
            _crestGo.name = "FX_Paeng_SpottedCrest";
            _crestGo.transform.SetParent(_root.transform, false);
            _crestGo.transform.localPosition = new Vector3(0f, 1.38f, 0f);
            _crestGo.transform.localScale = new Vector3(0.11f, 0.11f, 0.11f);
            _crestGo.transform.localRotation = Quaternion.Euler(45f, 45f, 0f);
            var r = _crestGo.GetComponent<Renderer>();
            r.sharedMaterial = _crestMat;
            r.shadowCastingMode = ShadowCastingMode.Off;
            r.receiveShadows = false;
        }

        public void Refresh(float duration)
        {
            _duration = Mathf.Max(0.4f, duration);
            _elapsed = 0f;
        }

        private void Update()
        {
            if (_bot == null || !_bot.IsAlive)
            {
                Destroy(this);
                return;
            }
            _elapsed += Time.deltaTime;
            if (_elapsed >= _duration)
            {
                Destroy(this);
                return;
            }

            float fadeIn = Mathf.Clamp01(_elapsed / 0.12f);
            float fadeOut = 1f - Mathf.Clamp01((_elapsed - (_duration - 0.35f)) / 0.35f);
            float pulse = 0.86f + 0.14f * Mathf.Sin(Time.time * 8.0f);
            float env = fadeIn * fadeOut;

            if (_silMat != null && _silMat.HasProperty("_Alpha"))
                _silMat.SetFloat("_Alpha", 0.90f * env * pulse);
            if (_crestMat != null && _crestMat.HasProperty("_Alpha"))
                _crestMat.SetFloat("_Alpha", 0.94f * env * pulse);

            if (_crestGo != null)
            {
                _crestGo.transform.localPosition = new Vector3(0f, 1.38f + Mathf.Sin(Time.time * 6.0f) * 0.055f, 0f);
                _crestGo.transform.Rotate(0f, 150f * Time.deltaTime, 0f, Space.World);
            }
        }

        private void OnDestroy()
        {
            if (_root != null) Destroy(_root);
            if (_silMat != null) Destroy(_silMat);
            if (_crestMat != null) Destroy(_crestMat);
        }
    }

    // =========================================================================
    // PROCEDURAL FILIPINO STREET-GAME AUDIO SYNTHESIZER (MATCHBOX, TSINELAS, LATA, CARDBOARD!)
    // =========================================================================

    public static class PaengAudioSynth
    {
        private const int SR = 22050;
        private static AudioClip _clipMatchboxEquip;
        private static AudioClip _clipGagambaPlant;
        private static AudioClip _clipSpiderSonar;
        private static AudioClip _clipGagambaBreak;
        private static AudioClip _clipTsinelasEquip;
        private static AudioClip _clipTsinelasThrow;
        private static AudioClip _clipTsinelasRebound;
        private static AudioClip _clipLataClang;
        private static AudioClip _clipLataBounce;
        private static AudioClip _clipBahayEquip;
        private static AudioClip _clipBahayRotate;
        private static AudioClip _clipBahayBuild;
        private static AudioClip _clipCardboardHit;
        private static AudioClip _clipCardboardCrumble;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetClips()
        {
            _clipMatchboxEquip = _clipGagambaPlant = _clipSpiderSonar = _clipGagambaBreak = null;
            _clipTsinelasEquip = _clipTsinelasThrow = _clipTsinelasRebound = _clipLataClang = _clipLataBounce = null;
            _clipBahayEquip = _clipBahayRotate = _clipBahayBuild = _clipCardboardHit = _clipCardboardCrumble = null;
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
            float v = Mathf.Sin(t * 19381.3f) * 43758.5453f;
            return (v - Mathf.Floor(v)) * 2f - 1f;
        }

        private static float EvalTinHarmonic(float tau, float baseFreq, float decay)
        {
            if (tau < 0f) return 0f;
            float env = Mathf.Exp(-tau * decay);
            // Authentic hollow cylindrical tinplate modal ratios (inharmonic ring!)
            float h1 = Mathf.Sin(tau * 2f * Mathf.PI * baseFreq) * 0.44f;
            float h2 = Mathf.Sin(tau * 2f * Mathf.PI * (baseFreq * 1.59f)) * 0.30f;
            float h3 = Mathf.Sin(tau * 2f * Mathf.PI * (baseFreq * 2.34f)) * 0.18f;
            float h4 = Mathf.Sin(tau * 2f * Mathf.PI * (baseFreq * 3.17f)) * 0.10f;
            float slap = PseudoNoise(tau) * Mathf.Exp(-tau * 110f) * 0.36f;
            return (h1 + h2 + h3 + h4) * env + slap;
        }

        public static void PlayMatchboxEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipMatchboxEquip == null)
            {
                // Crisp cardboard tray slide + subtle dry wooden matchbox rattle!
                _clipMatchboxEquip = MakeClip("PaengMatchboxEquip", 0.26f, t =>
                {
                    float slide = PseudoNoise(t) * Mathf.Sin(Mathf.Clamp01(t / 0.18f) * Mathf.PI) * 0.24f;
                    float tick1 = t >= 0.05f ? Mathf.Sin((t - 0.05f) * 2f * Mathf.PI * 1180f) * Mathf.Exp(-(t - 0.05f) * 65f) * 0.32f : 0f;
                    float tick2 = t >= 0.12f ? Mathf.Sin((t - 0.12f) * 2f * Mathf.PI * 1460f) * Mathf.Exp(-(t - 0.12f) * 72f) * 0.28f : 0f;
                    return slide + tick1 + tick2;
                });
            }
            src.PlayOneShot(_clipMatchboxEquip, 0.76f);
        }

        public static void PlayGagambaPlant(AudioSource src)
        {
            if (src == null) return;
            if (_clipGagambaPlant == null)
            {
                // Crisp cardboard set-down tap + cheeky index tap!
                _clipGagambaPlant = MakeClip("PaengGagambaPlant", 0.32f, t =>
                {
                    float setDown = (Mathf.Sin(t * 2f * Mathf.PI * 240f) * 0.45f + PseudoNoise(t) * 0.30f) * Mathf.Exp(-t * 36f);
                    float tau = t - 0.14f;
                    float tap = tau >= 0f ? (Mathf.Sin(tau * 2f * Mathf.PI * 960f) * 0.42f + Mathf.Sin(tau * 2f * Mathf.PI * 1620f) * 0.24f) * Mathf.Exp(-tau * 48f) : 0f;
                    return setDown + tap;
                });
            }
            src.PlayOneShot(_clipGagambaPlant, 0.82f);
        }

        public static void PlaySpiderSonarAlert(Vector3 pos)
        {
            if (_clipSpiderSonar == null)
            {
                // Unmistakable bright golden spider-silk sonar ping + playful double chirp!
                _clipSpiderSonar = MakeClip("PaengSpiderSonarAlert", 0.56f, t =>
                {
                    float p1 = (Mathf.Sin(t * 2f * Mathf.PI * (1280f + t * 880f)) * 0.42f +
                                Mathf.Sin(t * 2f * Mathf.PI * 1920f) * 0.26f) * Mathf.Exp(-t * 14f);
                    float tau = t - 0.14f;
                    float p2 = tau >= 0f
                        ? (Mathf.Sin(tau * 2f * Mathf.PI * 1568f) * 0.44f +
                           Mathf.Sin(tau * 2f * Mathf.PI * 2349f) * 0.30f) * Mathf.Exp(-tau * 7.5f)
                        : 0f;
                    return p1 + p2;
                });
            }
            AudioSource.PlayClipAtPoint(_clipSpiderSonar, pos, 0.92f);
        }

        public static void PlayGagambaBreak(Vector3 pos)
        {
            if (_clipGagambaBreak == null)
            {
                _clipGagambaBreak = MakeClip("PaengGagambaBreak", 0.18f, t =>
                    (PseudoNoise(t) * 0.58f + Mathf.Sin(t * 2f * Mathf.PI * 310f) * 0.36f) * Mathf.Exp(-t * 28f));
            }
            AudioSource.PlayClipAtPoint(_clipGagambaBreak, pos, 0.78f);
        }

        public static void PlayTsinelasEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipTsinelasEquip == null)
            {
                // Iconic cocky rubber tsinelas palm slap ("PAK!")
                _clipTsinelasEquip = MakeClip("PaengTsinelasEquip", 0.16f, t =>
                {
                    float f = 220f * Mathf.Exp(-t * 24f) + 95f;
                    float thwack = Mathf.Sin(t * 2f * Mathf.PI * f) * Mathf.Exp(-t * 32f) * 0.62f;
                    float snap = PseudoNoise(t) * Mathf.Exp(-t * 58f) * 0.54f;
                    return thwack + snap;
                });
            }
            src.PlayOneShot(_clipTsinelasEquip, 0.84f);
        }

        public static void PlayTsinelasThrow(AudioSource src)
        {
            if (src == null) return;
            if (_clipTsinelasThrow == null)
            {
                // Whipping spinning slipper air-whoosh flutter!
                _clipTsinelasThrow = MakeClip("PaengTsinelasThrow", 0.28f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.28f);
                    float env = Mathf.Sin(u * Mathf.PI) * Mathf.Exp(-u * 1.4f);
                    float flutter = 0.65f + 0.35f * Mathf.Sin(t * 2f * Mathf.PI * 28f);
                    float whoosh = PseudoNoise(t) * env * flutter * 0.55f;
                    float whip = Mathf.Sin(t * 2f * Mathf.PI * Mathf.Lerp(540f, 180f, u)) * env * 0.32f;
                    return whoosh + whip;
                });
            }
            src.PlayOneShot(_clipTsinelasThrow, 0.84f);
        }

        public static void PlayLataClangExplosion(Vector3 pos)
        {
            if (_clipLataClang == null)
            {
                // Iconic hollow metallic Tumbang Preso tin-can "CLANG-KLANK-CLATTER!" explosion!
                _clipLataClang = MakeClip("PaengLataClangExplosion", 0.72f, t =>
                {
                    float punch = Mathf.Sin(t * 2f * Mathf.PI * (145f * Mathf.Exp(-t * 18f) + 65f)) * Mathf.Exp(-t * 16f) * 0.52f;
                    float c1 = EvalTinHarmonic(t,          680f, 11.5f) * 0.72f;
                    float c2 = EvalTinHarmonic(t - 0.055f, 895f, 15.0f) * 0.44f;
                    float c3 = EvalTinHarmonic(t - 0.145f, 760f, 17.5f) * 0.32f;
                    float c4 = EvalTinHarmonic(t - 0.270f, 940f, 20.0f) * 0.22f;
                    return punch + c1 + c2 + c3 + c4;
                });
            }
            AudioSource.PlayClipAtPoint(_clipLataClang, pos, 0.96f);
        }

        public static void PlayLataBounce(Vector3 pos, float vol = 0.55f)
        {
            if (_clipLataBounce == null)
            {
                _clipLataBounce = MakeClip("PaengLataBounce", 0.22f, t => EvalTinHarmonic(t, 825f, 22f) * 0.82f);
            }
            AudioSource.PlayClipAtPoint(_clipLataBounce, pos, Mathf.Clamp01(vol));
        }

        public static void PlayTsinelasRebound(Vector3 pos)
        {
            if (_clipTsinelasRebound == null)
            {
                // Snappy rubber Spartan flip-flop "PLAK-SKID!" bounce on concrete
                _clipTsinelasRebound = MakeClip("PaengTsinelasRebound", 0.14f, t =>
                {
                    float f = 195f * Mathf.Exp(-t * 28f) + 88f;
                    float rubber = Mathf.Sin(t * 2f * Mathf.PI * f) * Mathf.Exp(-t * 36f) * 0.54f;
                    float skid = PseudoNoise(t) * Mathf.Exp(-t * 32f) * 0.34f;
                    return rubber + skid;
                });
            }
            AudioSource.PlayClipAtPoint(_clipTsinelasRebound, pos, 0.56f);
        }

        public static void PlayBahayEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipBahayEquip == null)
            {
                // Crisp folded cardboard sheet rustle
                _clipBahayEquip = MakeClip("PaengBahayEquip", 0.22f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.22f);
                    float env = Mathf.Sin(u * Mathf.PI);
                    float rustle = PseudoNoise(t) * env * 0.34f;
                    float thump = Mathf.Sin(t * 2f * Mathf.PI * 165f) * Mathf.Exp(-t * 26f) * 0.38f;
                    return rustle + thump;
                });
            }
            src.PlayOneShot(_clipBahayEquip, 0.74f);
        }

        public static void PlayBahayRotateTick(AudioSource src)
        {
            if (src == null) return;
            if (_clipBahayRotate == null)
            {
                _clipBahayRotate = MakeClip("PaengBahayRotateTick", 0.09f, t =>
                    (Mathf.Sin(t * 2f * Mathf.PI * 760f) * 0.46f + PseudoNoise(t) * 0.22f) * Mathf.Exp(-t * 58f));
            }
            src.PlayOneShot(_clipBahayRotate, 0.68f);
        }

        public static void PlayBahayBuildRise(AudioSource src)
        {
            if (src == null) return;
            if (_clipBahayBuild == null)
            {
                // Joyful cardboard fort "THUMP-TAPE-POP!" rise!
                _clipBahayBuild = MakeClip("PaengBahayBuildRise", 0.46f, t =>
                {
                    float thump = Mathf.Sin(t * 2f * Mathf.PI * (125f * Mathf.Exp(-t * 14f) + 58f)) * Mathf.Exp(-t * 12f) * 0.64f;
                    // Masking tape rip zip at 0.08..0.24s
                    float tapeEnv = (t >= 0.07f && t <= 0.26f) ? Mathf.Sin(((t - 0.07f) / 0.19f) * Mathf.PI) : 0f;
                    float tape = PseudoNoise(t) * (0.7f + 0.3f * Mathf.Sin(t * 2f * Mathf.PI * 140f)) * tapeEnv * 0.38f;
                    // Crisp pop-open cardboard brace at 0.22s!
                    float tp = t - 0.22f;
                    float pop = tp >= 0f ? (Mathf.Sin(tp * 2f * Mathf.PI * 295f) * 0.48f + PseudoNoise(tp) * 0.25f) * Mathf.Exp(-tp * 28f) : 0f;
                    return thump + tape + pop;
                });
            }
            src.PlayOneShot(_clipBahayBuild, 0.90f);
        }

        public static void PlayCardboardHit(Vector3 pos)
        {
            if (_clipCardboardHit == null)
            {
                _clipCardboardHit = MakeClip("PaengCardboardHit", 0.16f, t =>
                    (Mathf.Sin(t * 2f * Mathf.PI * (185f * Mathf.Exp(-t * 22f) + 95f)) * 0.56f +
                     PseudoNoise(t) * 0.32f) * Mathf.Exp(-t * 26f));
            }
            AudioSource.PlayClipAtPoint(_clipCardboardHit, pos, 0.78f);
        }

        public static void PlayCardboardCrumble(Vector3 pos)
        {
            if (_clipCardboardCrumble == null)
            {
                _clipCardboardCrumble = MakeClip("PaengCardboardCrumble", 0.44f, t =>
                {
                    float env = Mathf.Exp(-t * 6.5f);
                    float crunch = PseudoNoise(t) * (0.55f + 0.45f * Mathf.Sin(t * 2f * Mathf.PI * 26f)) * env * 0.52f;
                    float thud = Mathf.Sin(t * 2f * Mathf.PI * 105f) * Mathf.Exp(-t * 14f) * 0.44f;
                    return crunch + thud;
                });
            }
            AudioSource.PlayClipAtPoint(_clipCardboardCrumble, pos, 0.88f);
        }
    }
}
