using System;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kalyeah.Playtest
{
    /// <summary>
    /// 1:1 Blender-Faithful Authentic Filipino Sili-Tubig Props & Natural Water/Sili VFX Factory for Hero #2: C04_Jopay!
    /// Loads both watertight hero props (SM_Prop_Tabo, SM_Prop_SiliLabuyo) and all 6 organic VFX meshes from
    /// Resources/JopayVFX/, mapping every submesh material slot accurately by name + index fallback so zero grey/monochrome
    /// materials ever appear. Wraps every single-mesh Blender FBX in an identity Y-up pivot (InstantiateWrapped) so
    /// caller rotations never overwrite the FBX's -90 deg X Blender-to-Unity axis conversion.
    /// </summary>
    public static class JopayVFXFactory
    {
        // Authentic Filipino Sili-Tubig sRGB Palette (calibrated 1:1 to build_jopay_props_vfx.py for sunlit Escolta/BRANCH!)
        public static readonly Color ColTaboAqua       = new Color(0.078f, 0.769f, 0.745f, 1.00f); // #14C4BE iconic Filipino plastic tabo
        public static readonly Color ColWaterDeep      = new Color(0.025f, 0.445f, 0.625f, 1.00f); // rich cool tropical tubig teal
        public static readonly Color ColWaterTurquoise = new Color(0.085f, 0.725f, 0.785f, 1.00f); // vivid translucent aqua-turquoise body
        public static readonly Color ColWaterMint      = new Color(0.320f, 0.925f, 0.905f, 1.00f); // refreshing sunlit aqua-mint highlight
        public static readonly Color ColSeafoamPearl   = new Color(0.900f, 0.990f, 0.985f, 1.00f); // aerated bubbly seafoam crest

        public static readonly Color ColSiliPodCrimson = new Color(0.930f, 0.115f, 0.075f, 1.00f); // glossy fiery crimson-scarlet sili labuyo pod
        public static readonly Color ColSiliCalyxGreen = new Color(0.245f, 0.655f, 0.155f, 1.00f); // fresh bright leafy-green 5-petal calyx & stem

        public static readonly Color ColSpiceCrimson   = new Color(0.860f, 0.095f, 0.065f, 1.00f); // unmistakable fiery chili-red rim
        public static readonly Color ColSpiceCoral     = new Color(0.975f, 0.305f, 0.110f, 1.00f); // vivid fiery chili-coral body
        public static readonly Color ColSpiceMarigold  = new Color(1.000f, 0.700f, 0.140f, 1.00f); // rich warm marigold spice glow
        public static readonly Color ColChalkCream     = new Color(0.992f, 0.955f, 0.875f, 1.00f); // crisp powdery Filipino street-chalk (tisa) cream

        // Native Blender VFX outer radii (metres, matching build_jopay_props_vfx.py)
        public const float NATIVE_WAVE_RADIUS    = 2.40f;
        public const float NATIVE_DROPLET_RADIUS = 2.00f;
        public const float NATIVE_POOL_RADIUS    = 1.35f;

        // Exact Blender -> Unity local prop sub-pivot coordinates (matches build_jopay_props_vfx.py V2!)
        public static readonly Vector3 TABO_WATER_LOCAL_POS = new Vector3(0f, -0.019f, 0.123f);
        public static readonly Vector3 TABO_SPOUT_LOCAL_POS = new Vector3(0f,  0.0135f, 0.204f);
        public static readonly Vector3 SILI_TIP_LOCAL_POS   = new Vector3(0f,  0.022f, 0.122f);

        // Cached FBX prefabs
        private static GameObject _prefabTabo;
        private static GameObject _prefabTaboWater;
        private static GameObject _prefabTaboPourArc;
        private static GameObject _prefabSili;
        private static GameObject _prefabSiliCalyxStem;
        private static GameObject _prefabWaterSplashWave;
        private static GameObject _prefabWaterDropletArc;
        private static GameObject _prefabRescueRipplePool;
        private static GameObject _prefabCleanseAuraRing;
        private static GameObject _prefabSiliTagBurst;
        private static GameObject _prefabFreezeLockRing;

        // Cached URP shaders (all registered in BlendPlaytestSceneBuilder.EnsureAlwaysIncludedVfxShaders!)
        private static Shader _shToonChar;
        private static Shader _shUrpLit;
        private static Shader _shStylizedWater;
        private static Shader _shWispyMist;
        private static Shader _shMistAura;
        private static Shader _shChalkStroke;
        private static Shader _shCelVfx;
        private static Shader _shSoapBubble;
        private static Shader _shFluffyCloud;
        private static Shader _shUnlitFallback;

        // Cached shared opaque/prop materials
        private static Material _matTaboPlastic;
        private static Material _matTaboWater;
        private static Material _matSiliPod;
        private static Material _matSiliCalyx;

        private static bool _loaded;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStaticsOnPlay()
        {
            _loaded = false;
            _prefabTabo = null;
            _prefabTaboWater = null;
            _prefabTaboPourArc = null;
            _prefabSili = null;
            _prefabSiliCalyxStem = null;
            _prefabWaterSplashWave = null;
            _prefabWaterDropletArc = null;
            _prefabRescueRipplePool = null;
            _prefabCleanseAuraRing = null;
            _prefabSiliTagBurst = null;
            _prefabFreezeLockRing = null;
            _matTaboPlastic = null;
            _matTaboWater = null;
            _matSiliPod = null;
            _matSiliCalyx = null;
        }

        public static void EnsureLoaded()
        {
            if (_loaded && _matTaboPlastic != null) return;
            _loaded = true;

            _prefabTabo             = Resources.Load<GameObject>("JopayVFX/SM_Prop_Tabo");
            _prefabTaboWater        = Resources.Load<GameObject>("JopayVFX/SM_Prop_TaboWater");
            _prefabTaboPourArc      = Resources.Load<GameObject>("JopayVFX/SM_FX_Jopay_TaboPourArc");
            _prefabSili             = Resources.Load<GameObject>("JopayVFX/SM_Prop_SiliLabuyo");
            _prefabSiliCalyxStem    = Resources.Load<GameObject>("JopayVFX/SM_Prop_SiliCalyxStem");
            _prefabWaterSplashWave  = Resources.Load<GameObject>("JopayVFX/SM_FX_Jopay_WaterSplashWave");
            _prefabWaterDropletArc  = Resources.Load<GameObject>("JopayVFX/SM_FX_Jopay_WaterDropletArc");
            _prefabRescueRipplePool = Resources.Load<GameObject>("JopayVFX/SM_FX_Jopay_RescueRipplePool");
            _prefabCleanseAuraRing  = Resources.Load<GameObject>("JopayVFX/SM_FX_Jopay_CleanseAuraRing");
            _prefabSiliTagBurst     = Resources.Load<GameObject>("JopayVFX/SM_FX_Jopay_SiliTagBurst");
            _prefabFreezeLockRing   = Resources.Load<GameObject>("JopayVFX/SM_FX_Jopay_FreezeLockRing");

            _shToonChar      = Shader.Find("KALYEAH/ToonCharacterURP");
            _shUrpLit        = Shader.Find("Universal Render Pipeline/Lit");
            _shStylizedWater = Shader.Find("KALYEAH/BLEND Stylized Water URP");
            _shWispyMist     = Shader.Find("KALYEAH/NardaWispyMistURP");
            _shMistAura      = Shader.Find("KALYEAH/JumongNaturalMistAuraURP");
            _shChalkStroke   = Shader.Find("KALYEAH/NardaChalkStrokeURP");
            _shCelVfx        = Shader.Find("KALYEAH/NardaCelVFXURP");
            _shSoapBubble    = Shader.Find("KALYEAH/NardaV5SoapBubbleURP");
            _shFluffyCloud   = Shader.Find("KALYEAH/NardaV5FluffyCloudURP");
            _shUnlitFallback = Shader.Find("Universal Render Pipeline/Unlit") ?? Shader.Find("Sprites/Default");

            _matTaboPlastic = CreateToonSolidMat(
                "MAT_Prop_TaboPlastic_Live",
                baseCol: ColTaboAqua,
                shadowTint: new Color(0.22f, 0.56f, 0.72f, 1f),
                rimCol: ColSeafoamPearl,
                emissionCol: new Color(0.02f, 0.14f, 0.14f, 1f),
                smoothness: 0.78f,
                specStrength: 0.95f,
                rimStrength: 0.65f,
                outlineWidth: 0.0014f,
                outlineCol: new Color(0.04f, 0.24f, 0.28f, 1f));

            _matTaboWater = CreateTaboWaterMeniscusMat("MAT_Prop_TaboWater_Live");

            _matSiliPod = CreateToonSolidMat(
                "MAT_Prop_SiliPod_Live",
                baseCol: ColSiliPodCrimson,
                shadowTint: new Color(0.56f, 0.12f, 0.15f, 1f),
                rimCol: ColSpiceMarigold,
                emissionCol: new Color(0.42f, 0.05f, 0.01f, 1f),
                smoothness: 0.86f,
                specStrength: 1.25f,
                rimStrength: 0.78f,
                outlineWidth: 0.0012f,
                outlineCol: new Color(0.28f, 0.04f, 0.04f, 1f));

            _matSiliCalyx = CreateToonSolidMat(
                "MAT_Prop_SiliCalyxStem_Live",
                baseCol: ColSiliCalyxGreen,
                shadowTint: new Color(0.18f, 0.36f, 0.16f, 1f),
                rimCol: new Color(0.76f, 0.96f, 0.46f, 1f),
                emissionCol: Color.black,
                smoothness: 0.42f,
                specStrength: 0.45f,
                rimStrength: 0.45f,
                outlineWidth: 0.0011f,
                outlineCol: new Color(0.08f, 0.22f, 0.06f, 1f));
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
        /// Maps every submesh material slot accurately using original Blender material-name substrings first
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
        // MATERIAL BUILDERS (1:1 SILI-TUBIG PALETTE & ORGANIC URP SHADERS)
        // =====================================================================

        private static Material CreateToonSolidMat(
            string matName, Color baseCol, Color shadowTint, Color rimCol, Color emissionCol,
            float smoothness, float specStrength, float rimStrength, float outlineWidth, Color outlineCol)
        {
            Shader sh = _shToonChar ?? _shUrpLit ?? _shUnlitFallback;
            var m = new Material(sh) { name = matName };
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", baseCol);
            if (m.HasProperty("_Color")) m.SetColor("_Color", baseCol);
            if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", 0f);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", smoothness);
            if (m.HasProperty("_CelThreshold")) m.SetFloat("_CelThreshold", 0.04f);
            if (m.HasProperty("_CelSmoothness")) m.SetFloat("_CelSmoothness", 0.055f);
            if (m.HasProperty("_ShadowTint")) m.SetColor("_ShadowTint", shadowTint);
            if (m.HasProperty("_ShadowStrength")) m.SetFloat("_ShadowStrength", 0.44f);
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

        private static Material CreateTaboWaterMeniscusMat(string matName)
        {
            if (_shStylizedWater != null)
            {
                var m = new Material(_shStylizedWater) { name = matName };
                m.SetColor("_ShallowColor", new Color(0.24f, 0.92f, 0.92f, 0.80f));
                m.SetColor("_DeepColor", new Color(0.03f, 0.46f, 0.62f, 0.92f));
                m.SetColor("_FoamColor", new Color(0.92f, 0.99f, 1.00f, 0.96f));
                m.SetColor("_SpecColor", new Color(1.00f, 0.97f, 0.88f, 1.00f));
                m.SetVector("_FlowDir", new Vector4(0.45f, 0.85f, 0f, 0f));
                m.SetFloat("_WaveSpeed", 1.85f);
                m.SetFloat("_WaveAmp", 0.0014f);
                m.SetFloat("_WaveFreq", 16.0f);
                m.SetFloat("_CausticScale", 11.5f);
                m.SetFloat("_FoamStrength", 0.68f);
                m.SetFloat("_SpecPower", 72f);
                m.SetFloat("_SpecIntensity", 1.45f);
                m.SetFloat("_FresnelPower", 2.2f);
                return m;
            }

            var fb = new Material(_shUrpLit ?? _shUnlitFallback) { name = matName };
            if (fb.HasProperty("_BaseColor")) fb.SetColor("_BaseColor", new Color(0.16f, 0.86f, 0.90f, 0.78f));
            if (fb.HasProperty("_Smoothness")) fb.SetFloat("_Smoothness", 0.94f);
            if (fb.HasProperty("_Surface")) fb.SetFloat("_Surface", 1f);
            if (fb.HasProperty("_SrcBlend")) fb.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
            if (fb.HasProperty("_DstBlend")) fb.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
            if (fb.HasProperty("_ZWrite")) fb.SetFloat("_ZWrite", 0f);
            fb.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            fb.renderQueue = (int)RenderQueue.Transparent;
            return fb;
        }

        /// <summary>
        /// 360-degree seamless curling water wave / seafoam material (UV.y feathered, 3D FBM — ZERO UV.x wrap seam!).
        /// </summary>
        public static Material CreateWaterWaveSheetMat(
            string matName, Color deepCol, Color brightCol, float strength, float alpha,
            float noiseScale, float erosionLo, float erosionHi, float driftSpeed)
        {
            EnsureLoaded();
            var m = new Material(_shWispyMist ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_ColorA"))        m.SetColor("_ColorA", deepCol);
            if (m.HasProperty("_ColorB"))        m.SetColor("_ColorB", brightCol);
            if (m.HasProperty("_Strength"))      m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))         m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_MaxAlpha"))      m.SetFloat("_MaxAlpha", 0.94f);
            if (m.HasProperty("_NoiseScale"))    m.SetFloat("_NoiseScale", noiseScale);
            if (m.HasProperty("_Distortion"))    m.SetFloat("_Distortion", 1.05f);
            if (m.HasProperty("_ErosionLo"))     m.SetFloat("_ErosionLo", erosionLo);
            if (m.HasProperty("_ErosionHi"))     m.SetFloat("_ErosionHi", erosionHi);
            if (m.HasProperty("_EdgePow"))       m.SetFloat("_EdgePow", 0.52f);
            if (m.HasProperty("_DriftSpeed"))    m.SetFloat("_DriftSpeed", driftSpeed);
            if (m.HasProperty("_RadialFade"))    m.SetFloat("_RadialFade", 0f);
            if (m.HasProperty("_ZFadeHeight"))   m.SetFloat("_ZFadeHeight", 0f);
            if (m.HasProperty("_TrailEdgeFade")) m.SetFloat("_TrailEdgeFade", 1f);
            if (m.HasProperty("_Cull"))          m.SetFloat("_Cull", 0f);
            if (m.HasProperty("_BaseColor"))     m.SetColor("_BaseColor", new Color(brightCol.r, brightCol.g, brightCol.b, alpha));
            return m;
        }

        /// <summary>
        /// Glossy 3-stop LayerWeight.Facing water droplet or chili-spice bead material (1:1 with Blender Facing ramp!).
        /// </summary>
        public static Material CreateDropletBeadMat(
            string matName, Color coreCol, Color midCol, Color rimCol,
            float coreInt, float midInt, float rimInt, float alpha)
        {
            EnsureLoaded();
            var m = new Material(_shCelVfx ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_ShaderMode"))   m.SetFloat("_ShaderMode", 0f);
            if (m.HasProperty("_Color"))        m.SetColor("_Color", coreCol);
            if (m.HasProperty("_MidColor"))     m.SetColor("_MidColor", midCol);
            if (m.HasProperty("_RimColor"))     m.SetColor("_RimColor", rimCol);
            if (m.HasProperty("_Intensity"))    m.SetFloat("_Intensity", coreInt);
            if (m.HasProperty("_MidIntensity")) m.SetFloat("_MidIntensity", midInt);
            if (m.HasProperty("_RimIntensity")) m.SetFloat("_RimIntensity", rimInt);
            if (m.HasProperty("_MidPos"))       m.SetFloat("_MidPos", 0.48f);
            if (m.HasProperty("_FresnelPower")) m.SetFloat("_FresnelPower", 1.25f);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_Cull"))         m.SetFloat("_Cull", 2f);
            if (m.HasProperty("_ZWrite"))       m.SetFloat("_ZWrite", 0f);
            if (m.HasProperty("_SrcBlend"))     m.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
            if (m.HasProperty("_DstBlend"))     m.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
            return m;
        }

        public static Material CreateMistBubbleMat(string matName, float alpha)
        {
            EnsureLoaded();
            var m = new Material(_shSoapBubble ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_CyanTint"))   m.SetColor("_CyanTint", ColWaterMint);
            if (m.HasProperty("_PinkTint"))   m.SetColor("_PinkTint", new Color(0.54f, 0.94f, 1.00f, 1f));
            if (m.HasProperty("_GoldTint"))   m.SetColor("_GoldTint", ColSeafoamPearl);
            if (m.HasProperty("_GlintColor")) m.SetColor("_GlintColor", Color.white);
            if (m.HasProperty("_Strength"))   m.SetFloat("_Strength", 1.78f);
            if (m.HasProperty("_Alpha"))      m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_SwirlSpeed")) m.SetFloat("_SwirlSpeed", 1.15f);
            return m;
        }

        public static Material CreateFlowRibbonMat(string matName, Color edgeCol, Color coreCol, float strength, float alpha, float driftSpeed = 1.45f)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 3f); // Mode 3: Silky U/V tapered flowing ribbon!
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", edgeCol);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", coreCol);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 4.2f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", driftSpeed);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(coreCol.r, coreCol.g, coreCol.b, alpha));
            return m;
        }

        public static Material CreatePoolSheenMat(string matName, Color innerCol, Color outerCol, float strength, float alpha)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 1f); // Mode 1: Swirling radial ground water-sheen pool!
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", innerCol);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", outerCol);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 4.6f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", 0.95f);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 1f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(innerCol.r, innerCol.g, innerCol.b, alpha));
            return m;
        }

        public static Material CreatePowderyChalkMat(string matName, Color chalkCore, Color edgeCol, float strength, float alpha)
        {
            EnsureLoaded();
            var m = new Material(_shChalkStroke ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_ChalkColor")) m.SetColor("_ChalkColor", chalkCore);
            if (m.HasProperty("_RiftColor"))  m.SetColor("_RiftColor", edgeCol);
            if (m.HasProperty("_Strength"))   m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))      m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_GritScale"))  m.SetFloat("_GritScale", 76f);
            if (m.HasProperty("_DustScale"))  m.SetFloat("_DustScale", 20f);
            if (m.HasProperty("_BaseColor"))  m.SetColor("_BaseColor", new Color(chalkCore.r, chalkCore.g, chalkCore.b, alpha));
            return m;
        }

        public static Material CreateSiliSteamCloudMat(string matName, float strength, float alpha)
        {
            EnsureLoaded();
            var m = new Material(_shFluffyCloud ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_LeftMintColor"))   m.SetColor("_LeftMintColor", ColSpiceCrimson);
            if (m.HasProperty("_MidSeafoamColor")) m.SetColor("_MidSeafoamColor", ColSpiceCoral);
            if (m.HasProperty("_CrownCreamColor")) m.SetColor("_CrownCreamColor", ColSpiceMarigold);
            if (m.HasProperty("_RightGoldColor"))  m.SetColor("_RightGoldColor", ColChalkCream);
            if (m.HasProperty("_ShadowTint"))      m.SetColor("_ShadowTint", new Color(0.56f, 0.08f, 0.06f, 1f));
            if (m.HasProperty("_Strength"))        m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))           m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_FeatherPow"))      m.SetFloat("_FeatherPow", 1.32f);
            if (m.HasProperty("_ScrollSpeed"))     m.SetFloat("_ScrollSpeed", 1.25f);
            if (m.HasProperty("_PulseAmp"))        m.SetFloat("_PulseAmp", 0.026f);
            if (m.HasProperty("_GradBias"))        m.SetFloat("_GradBias", 0.0f);
            if (m.HasProperty("_IsWindow"))        m.SetFloat("_IsWindow", 0f);
            if (m.HasProperty("_BaseColor"))       m.SetColor("_BaseColor", new Color(ColSpiceCoral.r, ColSpiceCoral.g, ColSpiceCoral.b, alpha));
            return m;
        }

        // =====================================================================
        // HERO PROPS: SM_Prop_Tabo (+ Live Slosh Water + Spout Pour Arc)
        //             & SM_Prop_SiliLabuyo (+ Live Wiggling Calyx/Stem)
        // =====================================================================

        /// <summary>
        /// Spawns authentic Filipino plastic Tabo (SM_Prop_Tabo.fbx w/ molded V-spout, embossed rim band & ribbed handle)
        /// PLUS independent live-sloshing water surface (SM_Prop_TaboWater.fbx) inside the cup
        /// PLUS live arched pouring water-sheet ribbon (SM_FX_Jopay_TaboPourArc.fbx) anchored right at the V-spout lip!
        /// Automatically attaches JopayTaboLiveAnim so water tilts with Jopay's arm & pours on Rescue/Splash!
        /// </summary>
        public static GameObject SpawnTabo(Transform parent)
        {
            EnsureLoaded();
            GameObject tabo;
            if (_prefabTabo != null)
            {
                tabo = InstantiateWrapped("PROP_Jopay_Tabo", _prefabTabo, parent);
                ApplyNamedSubmeshMaterials(tabo, new[]
                {
                    ("TaboPlastic", _matTaboPlastic),
                    ("TaboWater",   _matTaboWater),
                }, castShadows: true);
            }
            else
            {
                tabo = new GameObject("PROP_Jopay_Tabo");
                tabo.transform.SetParent(parent, false);
                var fb = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                UnityEngine.Object.Destroy(fb.GetComponent<Collider>());
                fb.name = "PROP_Jopay_Tabo_Fallback";
                fb.transform.SetParent(tabo.transform, false);
                fb.transform.localPosition = new Vector3(0f, -0.04f, 0.123f);
                fb.transform.localScale = new Vector3(0.13f, 0.055f, 0.13f);
                fb.GetComponent<Renderer>().sharedMaterial = _matTaboPlastic;
            }

            // 1. Live Sloshing Water Meniscus Child Pivot (centered at cup water center!)
            Transform waterPivot = null;
            Material liveWaterMat = null;
            if (_prefabTaboWater != null)
            {
                var wpGo = new GameObject("TaboWater_SloshPivot");
                wpGo.transform.SetParent(tabo.transform, false);
                wpGo.transform.localPosition = TABO_WATER_LOCAL_POS;
                wpGo.transform.localRotation = Quaternion.identity;
                waterPivot = wpGo.transform;

                liveWaterMat = CreateTaboWaterMeniscusMat("MAT_Prop_TaboWater_Instance");
                var waterMeshGo = InstantiateWrapped("SM_Prop_TaboWater_Live", _prefabTaboWater, waterPivot);
                ApplyNamedSubmeshMaterials(waterMeshGo, new[]
                {
                    ("TaboWater", liveWaterMat),
                }, castShadows: false);
            }

            // 2. Live Arched Pouring Water-Sheet Ribbon Child Pivot (anchored directly at the V-spout lip!)
            Transform pourPivot = null;
            Material pourWaveMat = null;
            Material pourFoamMat = null;
            if (_prefabTaboPourArc != null)
            {
                var ppGo = new GameObject("TaboPourArc_SpoutPivot");
                ppGo.transform.SetParent(tabo.transform, false);
                ppGo.transform.localPosition = TABO_SPOUT_LOCAL_POS;
                ppGo.transform.localRotation = Quaternion.identity;
                pourPivot = ppGo.transform;

                pourWaveMat = CreateWaterWaveSheetMat(
                    "MAT_FX_TaboPourWave_Instance", ColWaterDeep, ColWaterTurquoise,
                    strength: 1.52f, alpha: 0.84f, noiseScale: 2.20f, erosionLo: 0.12f, erosionHi: 0.62f, driftSpeed: 3.10f);
                pourFoamMat = CreateWaterWaveSheetMat(
                    "MAT_FX_TaboPourFoam_Instance", ColWaterMint, ColSeafoamPearl,
                    strength: 1.78f, alpha: 0.90f, noiseScale: 3.40f, erosionLo: 0.20f, erosionHi: 0.72f, driftSpeed: 3.80f);

                var pourGo = InstantiateWrapped("SM_FX_Jopay_TaboPourArc_Live", _prefabTaboPourArc, pourPivot);
                ApplyNamedSubmeshMaterials(pourGo, new[]
                {
                    ("WaterWave", pourWaveMat),
                    ("Seafoam",   pourFoamMat),
                }, castShadows: false);
                pourPivot.gameObject.SetActive(false);
            }

            var liveAnim = tabo.AddComponent<JopayTaboLiveAnim>();
            liveAnim.Init(waterPivot, liveWaterMat, pourPivot, pourWaveMat, pourFoamMat);
            return tabo;
        }

        /// <summary>
        /// Spawns authentic Filipino Sili Labuyo (SM_Prop_SiliLabuyo.fbx glossy upturned crimson pod)
        /// PLUS independent live-wiggling 5-petal green calyx & curved stem (SM_Prop_SiliCalyxStem.fbx)
        /// PLUS restrained sizzling tip gleam! Automatically attaches JopaySiliLiveAnim!
        /// </summary>
        public static GameObject SpawnSiliLabuyo(Transform parent)
        {
            EnsureLoaded();
            var root = new GameObject("PROP_Jopay_SiliLabuyo");
            root.transform.SetParent(parent, false);
            root.transform.localPosition = Vector3.zero;
            root.transform.localRotation = Quaternion.identity;
            root.transform.localScale = Vector3.one;

            var podPivotGo = new GameObject("SiliPod_SizzlePivot");
            podPivotGo.transform.SetParent(root.transform, false);
            podPivotGo.transform.localPosition = Vector3.zero;
            podPivotGo.transform.localRotation = Quaternion.identity;

            Material livePodMat = new Material(_matSiliPod) { name = "MAT_Prop_SiliPod_Instance" };

            if (_prefabSili != null)
            {
                var podGo = InstantiateWrapped("SM_Prop_SiliLabuyo_Live", _prefabSili, podPivotGo.transform);
                ApplyNamedSubmeshMaterials(podGo, new[]
                {
                    ("SiliPod",   livePodMat),
                    ("SiliCalyx", _matSiliCalyx),
                }, castShadows: true);
            }
            else
            {
                var fb = GameObject.CreatePrimitive(PrimitiveType.Capsule);
                UnityEngine.Object.Destroy(fb.GetComponent<Collider>());
                fb.name = "PROP_Jopay_SiliLabuyo_Fallback";
                fb.transform.SetParent(podPivotGo.transform, false);
                fb.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
                fb.transform.localScale = new Vector3(0.036f, 0.07f, 0.036f);
                fb.GetComponent<Renderer>().sharedMaterial = livePodMat;
            }

            // Independent wiggling 5-petal green calyx & curved upright stem child pivot
            Transform calyxPivot = null;
            if (_prefabSiliCalyxStem != null)
            {
                var cpGo = new GameObject("SiliCalyxStem_WigglePivot");
                cpGo.transform.SetParent(podPivotGo.transform, false);
                cpGo.transform.localPosition = Vector3.zero;
                cpGo.transform.localRotation = Quaternion.identity;
                calyxPivot = cpGo.transform;

                var calyxGo = InstantiateWrapped("SM_Prop_SiliCalyxStem_Live", _prefabSiliCalyxStem, calyxPivot);
                ApplyNamedSubmeshMaterials(calyxGo, new[]
                {
                    ("SiliCalyx", _matSiliCalyx),
                }, castShadows: true);
            }

            // Subtle compact fiery sizzle spark right at the upturned chili tip (zero screen clutter!)
            var tipGo = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            UnityEngine.Object.Destroy(tipGo.GetComponent<Collider>());
            tipGo.name = "FX_SiliTip_SizzleGleam";
            tipGo.transform.SetParent(podPivotGo.transform, false);
            tipGo.transform.localPosition = SILI_TIP_LOCAL_POS;
            tipGo.transform.localScale = Vector3.one * 0.018f;
            var tipMat = CreateDropletBeadMat(
                "MAT_FX_SiliTipGleam_Instance", ColSpiceCoral, ColSpiceMarigold, ColChalkCream,
                coreInt: 1.45f, midInt: 1.90f, rimInt: 2.40f, alpha: 0.72f);
            var tipR = tipGo.GetComponent<Renderer>();
            tipR.sharedMaterial = tipMat;
            tipR.shadowCastingMode = ShadowCastingMode.Off;
            tipR.receiveShadows = false;

            var liveAnim = root.AddComponent<JopaySiliLiveAnim>();
            liveAnim.Init(podPivotGo.transform, calyxPivot, tipGo.transform, livePodMat, tipMat);
            return root;
        }

        // =====================================================================
        // ORGANIC WATER & SILI VFX SPAWNERS (AAA VALORANT-CLARITY TIMING!)
        // =====================================================================

        /// <summary>
        /// Skill 2 Water Splash & Water Rescue Completion Burst:
        /// De-noised 360-deg SM_FX_Jopay_WaterSplashWave (>65% open center floor!) expanding cleanly to exact target radius
        /// with snappy 3-beat timing: anticipation gather -> punchy crest -> fast-in/slow-out foamy erosion fade!
        /// </summary>
        public static GameObject SpawnWaterSplashBurst(Vector3 pos, float radius = 5.0f)
        {
            EnsureLoaded();
            float clampedRadius = Mathf.Max(0.8f, radius);
            var root = new GameObject("FX_Jopay_WaterSplashBurst");
            root.transform.position = pos;
            root.transform.rotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);

            var matWave = CreateWaterWaveSheetMat(
                "MAT_FX_Jopay_WaterWave_Live", ColWaterDeep, ColWaterTurquoise,
                strength: 1.48f, alpha: 0.78f, noiseScale: 2.15f, erosionLo: 0.14f, erosionHi: 0.60f, driftSpeed: 2.05f);
            var matFoam = CreateWaterWaveSheetMat(
                "MAT_FX_Jopay_Seafoam_Live", ColWaterMint, ColSeafoamPearl,
                strength: 1.76f, alpha: 0.88f, noiseScale: 3.40f, erosionLo: 0.22f, erosionHi: 0.68f, driftSpeed: 2.55f);
            var matDrop = CreateDropletBeadMat(
                "MAT_FX_Jopay_WaterDroplet_Live", ColWaterDeep, ColWaterTurquoise, ColSeafoamPearl,
                coreInt: 1.20f, midInt: 1.54f, rimInt: 2.10f, alpha: 0.90f);
            var matBubble = CreateMistBubbleMat("MAT_FX_Jopay_MistBubble_Live", alpha: 0.82f);

            GameObject waveGo = null;
            if (_prefabWaterSplashWave != null)
            {
                waveGo = InstantiateWrapped("FX_WaterSplashWave", _prefabWaterSplashWave, root.transform);
                ApplyNamedSubmeshMaterials(waveGo, new[]
                {
                    ("WaterWave", matWave),
                    ("Seafoam",   matFoam),
                }, castShadows: false);
            }

            GameObject dropsGo = null;
            if (_prefabWaterDropletArc != null)
            {
                dropsGo = InstantiateWrapped("FX_WaterDropletArc", _prefabWaterDropletArc, root.transform);
                dropsGo.transform.localPosition = new Vector3(0f, 0.10f, 0f);
                ApplyNamedSubmeshMaterials(dropsGo, new[]
                {
                    ("WaterDroplet", matDrop),
                    ("MistBubble",   matBubble),
                }, castShadows: false);
            }

            var lGo = new GameObject("LGT_Jopay_WaterSplash");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.90f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColWaterMint;
            lgt.range = clampedRadius * 1.55f;
            lgt.intensity = 3.2f;

            float waveTargetXZ = clampedRadius / NATIVE_WAVE_RADIUS;
            float dropTargetXZ = (clampedRadius / NATIVE_DROPLET_RADIUS) * 0.92f;
            float waveTargetY  = Mathf.Clamp(clampedRadius / 3.75f, 0.72f, 1.38f);

            var runner = root.AddComponent<JopayWaterSplashRunner>();
            runner.Init(
                waveGo != null ? waveGo.transform : null,
                dropsGo != null ? dropsGo.transform : null,
                matWave, matFoam,
                new[] { matWave, matFoam, matDrop, matBubble },
                lgt,
                duration: 0.82f,
                waveTargetXZ: waveTargetXZ,
                waveTargetY: waveTargetY,
                dropTargetXZ: dropTargetXZ,
                peakLight: 3.2f);

            return root;
        }

        /// <summary>
        /// Skill 1 Water Rescue Channel FX:
        /// De-noised 2-ring aqua chalk ripples + sheer wet pool sheen + 2 delicate vapor wisps!
        /// </summary>
        public static GameObject SpawnRescueRipplePool(Transform parent)
        {
            EnsureLoaded();
            var pool = InstantiateWrapped("FX_Jopay_RescueRipplePool_Live", _prefabRescueRipplePool, parent);

            var matRipple = CreatePowderyChalkMat("MAT_FX_Jopay_RescueRipple_Live", ColSeafoamPearl, ColTaboAqua, strength: 1.44f, alpha: 0.90f);
            var matSheen  = CreatePoolSheenMat("MAT_FX_Jopay_RescueSheen_Live", ColWaterMint, ColWaterDeep, strength: 1.26f, alpha: 0.42f);
            var matVapor  = CreateFlowRibbonMat("MAT_FX_Jopay_RescueVapor_Live", ColWaterTurquoise, ColSeafoamPearl, strength: 1.38f, alpha: 0.58f, driftSpeed: 1.35f);

            ApplyNamedSubmeshMaterials(pool, new[]
            {
                ("RippleChalk",    matRipple),
                ("WaterPoolSheen", matSheen),
                ("VaporVeil",      matVapor),
            }, castShadows: false);

            var lGo = new GameObject("LGT_Jopay_RescuePool");
            lGo.transform.SetParent(pool.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.52f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColTaboAqua;
            lgt.range = 3.8f;
            lgt.intensity = 2.0f;

            var handle = pool.AddComponent<JopayRescuePoolHandle>();
            handle.Init(new[] { matRipple, matSheen, matVapor }, lgt, 2.0f);
            return pool;
        }

        /// <summary>
        /// Attaches or refreshes JopayCleanseAuraHandle orbiting SM_FX_Jopay_CleanseAuraRing
        /// around Jopay or any cleansed teammate/bot during the 2.5s "COOL TUBIG!" buff!
        /// </summary>
        public static JopayCleanseAuraHandle ApplyCleanseAura(Transform target, float duration = 2.5f)
        {
            if (target == null) return null;
            EnsureLoaded();
            var handle = target.GetComponent<JopayCleanseAuraHandle>();
            if (handle != null)
            {
                handle.Refresh(duration);
                return handle;
            }
            handle = target.gameObject.AddComponent<JopayCleanseAuraHandle>();
            handle.Initialize(target, duration, _prefabCleanseAuraRing);
            return handle;
        }

        /// <summary>
        /// Skill 3 Pepper Tag Impact Burst:
        /// De-noised hollow-center fiery chili-steam ring + 3 razor-clean spice crescents + 5 glowing spice sparks!
        /// Snappy 0.52s Valorant pop keeping enemy head & mouth-fanning silhouette 100% readable!
        /// </summary>
        public static GameObject SpawnSiliTagBurst(Vector3 pos, float scale = 1.0f)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Jopay_SiliTagBurst_Live");
            root.transform.position = pos;
            root.transform.rotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);

            var matCloud = CreateSiliSteamCloudMat("MAT_FX_Jopay_SiliCloud_Live", strength: 1.32f, alpha: 0.72f);
            var matWisp  = CreateFlowRibbonMat("MAT_FX_Jopay_SpiceWisp_Live", ColSpiceCrimson, ColSpiceMarigold, strength: 1.62f, alpha: 0.86f, driftSpeed: 2.20f);
            var matBead  = CreateDropletBeadMat(
                "MAT_FX_Jopay_SpiceBead_Live", ColSpiceCrimson, ColSpiceCoral, ColSpiceMarigold,
                coreInt: 1.50f, midInt: 1.85f, rimInt: 2.35f, alpha: 0.94f);

            GameObject burstGo = null;
            if (_prefabSiliTagBurst != null)
            {
                burstGo = InstantiateWrapped("FX_SiliTagBurstMesh", _prefabSiliTagBurst, root.transform);
                ApplyNamedSubmeshMaterials(burstGo, new[]
                {
                    ("SiliSteamCloud", matCloud),
                    ("SpiceWisp",      matWisp),
                    ("SpiceBead",      matBead),
                }, castShadows: false);
            }

            var lGo = new GameObject("LGT_Jopay_SiliBurst");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.22f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColSpiceCoral;
            lgt.range = 4.2f * scale;
            lgt.intensity = 2.8f;

            var runner = root.AddComponent<JopaySiliBurstRunner>();
            runner.Init(burstGo != null ? burstGo.transform : null, new[] { matCloud, matWisp, matBead }, lgt, duration: 0.52f, targetScale: scale, peakLight: 2.8f);
            return root;
        }

        /// <summary>
        /// Skill 3 Pepper Tag Freeze FX:
        /// Attaches or refreshes JopaySiliFreezeHandle on a frozen BlendTargetBot:
        /// crisp ankle-height SM_FX_Jopay_FreezeLockRing snapping shut around their feet + balanced chili-red silhouette!
        /// </summary>
        public static JopaySiliFreezeHandle ApplySiliFreezeFX(BlendTargetBot bot, float duration = 1.5f)
        {
            if (bot == null || !bot.IsAlive) return null;
            EnsureLoaded();
            var handle = bot.GetComponent<JopaySiliFreezeHandle>();
            if (handle != null)
            {
                handle.Refresh(duration);
                return handle;
            }
            handle = bot.gameObject.AddComponent<JopaySiliFreezeHandle>();
            handle.Initialize(bot, duration, _prefabFreezeLockRing);
            return handle;
        }

        public static void ClearSiliFreezeFX(BlendTargetBot bot)
        {
            if (bot == null) return;
            var handle = bot.GetComponent<JopaySiliFreezeHandle>();
            if (handle != null) UnityEngine.Object.Destroy(handle);
        }

        /// <summary>
        /// Crisp grounded range preview ring using SM_FX_Jopay_RescueRipplePool scaled cleanly to exact `radius` metres
        /// (high negative space interior so enemies remain razor-clear inside the preview!).
        /// </summary>
        public static GameObject SpawnRangePreviewRing(Transform parent, float radius, Color coreCol, Color edgeCol)
        {
            EnsureLoaded();
            float r = Mathf.Max(0.4f, radius);
            var ring = InstantiateWrapped("FX_Jopay_RangePreviewRing", _prefabRescueRipplePool, parent);
            float xzScale = r / NATIVE_POOL_RADIUS;
            ring.transform.localScale = new Vector3(xzScale, 0.20f, xzScale);

            var matRing  = CreatePowderyChalkMat("MAT_FX_Jopay_PreviewChalk", coreCol, edgeCol, strength: 1.42f, alpha: 0.88f);
            var matSheen = CreatePoolSheenMat("MAT_FX_Jopay_PreviewSheen", coreCol, edgeCol, strength: 1.18f, alpha: 0.18f);
            var matVeil  = CreateFlowRibbonMat("MAT_FX_Jopay_PreviewVeil", edgeCol, coreCol, strength: 1.12f, alpha: 0.09f, driftSpeed: 1.05f);

            ApplyNamedSubmeshMaterials(ring, new[]
            {
                ("RippleChalk",    matRing),
                ("WaterPoolSheen", matSheen),
                ("VaporVeil",      matVeil),
            }, castShadows: false);

            var handle = ring.AddComponent<JopayPreviewRingHandle>();
            handle.Init(matRing, matSheen, matVeil, coreCol, edgeCol);
            return ring;
        }

        internal static void ApplyCleanseAuraSubmeshMaterials(GameObject auraGo, Material matWater, Material matMint, Material matDrop)
        {
            ApplyNamedSubmeshMaterials(auraGo, new[]
            {
                ("WaterRibbon",  matWater),
                ("MintRibbon",   matMint),
                ("WaterDroplet", matDrop),
            }, castShadows: false);
        }

        internal static void ApplyFreezeRingSubmeshMaterials(
            GameObject ringGo, Material matChalkSili, Material matChalkCream, Material matLockBand, Material matSpiceWisp)
        {
            ApplyNamedSubmeshMaterials(ringGo, new[]
            {
                ("ChalkSiliRed",   matChalkSili),
                ("ChalkCreamGold", matChalkCream),
                ("SiliLockBand",   matLockBand),
                ("SpiceWisp",      matSpiceWisp),
            }, castShadows: false);
        }
    }

    // =========================================================================
    // LIVE PROP ANIMATORS (TABO SLOSH + POUR ARC & SILI SIZZLE + STEM WIGGLE!)
    // =========================================================================

    /// <summary>
    /// Live prop animator attached to SM_Prop_Tabo:
    /// - Damped spring-pendulum water slosh inside the cup reacting dynamically to Jopay's arm tilt & motion!
    /// - Modulates BlendStylizedWaterURP wave speed, amplitude & flow direction with live slosh energy.
    /// - Animates SM_FX_Jopay_TaboPourArc spilling straight out of the molded V-spout during Rescue & Splash!
    /// </summary>
    public class JopayTaboLiveAnim : MonoBehaviour
    {
        private Transform _waterPivot;
        private Material _waterMat;
        private Transform _pourPivot;
        private Material _pourWaveMat;
        private Material _pourFoamMat;

        private Vector3 _prevWorldPos;
        private Vector3 _prevWorldVel;
        private bool _hasPrevSample;

        // 2-axis damped harmonic spring for liquid slosh pitch (x) and roll (z) in degrees
        private Vector2 _sloshDeg;
        private Vector2 _sloshVel;
        private float _sloshEnergy;

        // Pour / Splash ribbon state (driven deterministically by JopaySkillController!)
        private float _targetPour01;
        private float _targetSplash01;
        private float _curPour01;
        private float _curSplash01;
        private int _lastExternalTickFrame = -1;

        public void Init(Transform waterPivot, Material waterMat, Transform pourPivot, Material pourWaveMat, Material pourFoamMat)
        {
            _waterPivot = waterPivot;
            _waterMat = waterMat;
            _pourPivot = pourPivot;
            _pourWaveMat = pourWaveMat;
            _pourFoamMat = pourFoamMat;
        }

        private void OnEnable()
        {
            _hasPrevSample = false;
            _sloshDeg = Vector2.zero;
            _sloshVel = Vector2.zero;
            _sloshEnergy = 0.25f;
            _curPour01 = 0f;
            _curSplash01 = 0f;
            _targetPour01 = 0f;
            _targetSplash01 = 0f;
            _lastExternalTickFrame = -1;
            if (_pourPivot != null) _pourPivot.gameObject.SetActive(false);
        }

        /// <summary>
        /// Deterministic same-frame update called right after JopaySkillController anchors Tabo to hand_r
        /// (eliminates any Unity LateUpdate execution-order jitter or 1-frame lag!).
        /// </summary>
        public void DriveAndTick(float pour01, float splash01, float dt)
        {
            _targetPour01 = Mathf.Clamp01(pour01);
            _targetSplash01 = Mathf.Clamp01(splash01);
            _lastExternalTickFrame = Time.frameCount;
            StepAnim(Mathf.Clamp(dt, 0.0001f, 0.05f));
        }

        public void TriggerScoopImpulse(float kick = 1.0f)
        {
            _sloshVel += new Vector2(UnityEngine.Random.Range(-115f, 115f), UnityEngine.Random.Range(-115f, 115f)) * kick;
            _sloshEnergy = Mathf.Clamp01(_sloshEnergy + 0.55f * kick);
        }

        private void LateUpdate()
        {
            if (_lastExternalTickFrame == Time.frameCount) return;
            _targetPour01 = 0f;
            _targetSplash01 = 0f;
            StepAnim(Mathf.Clamp(Time.deltaTime, 0.0001f, 0.05f));
        }

        private void StepAnim(float dt)
        {

            // 1. Sample hand/tabo world acceleration for realistic slosh inertia
            Vector3 worldPos = transform.position;
            Vector3 accelLocal = Vector3.zero;
            if (_hasPrevSample)
            {
                Vector3 vel = (worldPos - _prevWorldPos) / dt;
                Vector3 acc = Vector3.ClampMagnitude((vel - _prevWorldVel) / dt, 24f);
                accelLocal = transform.InverseTransformDirection(acc);
                _prevWorldVel = Vector3.Lerp(_prevWorldVel, vel, dt * 16f);
            }
            else
            {
                _prevWorldVel = Vector3.zero;
                _hasPrevSample = true;
            }
            _prevWorldPos = worldPos;

            // 2. Compute desired liquid equilibrium tilt (water stays roughly level with gravity inside tilted cup!)
            Vector3 localUpOfGravity = transform.InverseTransformDirection(Vector3.up);
            float eqPitchDeg = Mathf.Clamp(Mathf.Asin(Mathf.Clamp(-localUpOfGravity.z, -0.95f, 0.95f)) * Mathf.Rad2Deg * 0.58f, -11.5f, 11.5f);
            float eqRollDeg  = Mathf.Clamp(Mathf.Asin(Mathf.Clamp( localUpOfGravity.x, -0.95f, 0.95f)) * Mathf.Rad2Deg * 0.58f, -11.5f, 11.5f);

            // Add inertial slosh kick opposite horizontal acceleration + playful walking ripple
            float idleRipple = Mathf.Sin(Time.time * 5.8f) * 1.6f;
            Vector2 targetDeg = new Vector2(
                Mathf.Clamp(eqPitchDeg + accelLocal.z * 0.65f + idleRipple, -13.5f, 13.5f),
                Mathf.Clamp(eqRollDeg  - accelLocal.x * 0.65f + Mathf.Cos(Time.time * 4.7f) * 1.4f, -13.5f, 13.5f)
            );

            // Damped harmonic spring (omega = 12.5 rad/s, damping = 4.6)
            const float omega = 12.5f;
            const float damp  = 4.6f;
            Vector2 springAcc = (targetDeg - _sloshDeg) * (omega * omega) - _sloshVel * damp;
            _sloshVel += springAcc * dt;
            _sloshDeg += _sloshVel * dt;
            _sloshDeg.x = Mathf.Clamp(_sloshDeg.x, -14.0f, 14.0f);
            _sloshDeg.y = Mathf.Clamp(_sloshDeg.y, -14.0f, 14.0f);

            float instantEnergy = Mathf.Clamp01((_sloshVel.magnitude / 130f) + _targetPour01 * 0.65f + _targetSplash01 * 0.95f);
            _sloshEnergy = Mathf.Lerp(_sloshEnergy, instantEnergy, dt * 8f);

            // Smoothly step pour & splash envelopes
            _curPour01   = Mathf.MoveTowards(_curPour01,   _targetPour01,   dt * (_targetPour01 > _curPour01 ? 7.5f : 5.5f));
            _curSplash01 = Mathf.MoveTowards(_curSplash01, _targetSplash01, dt * (_targetSplash01 > _curSplash01 ? 12.0f : 7.0f));

            // 3. Apply live slosh tilt & breathing water level inside SM_Prop_Tabo (ZERO wall clipping!)
            if (_waterPivot != null)
            {
                float levelDrop = -0.0065f * Mathf.Clamp01(_curPour01 * 0.85f + _curSplash01);
                float bob = 0.0018f * Mathf.Sin(Time.time * (6.2f + _sloshEnergy * 5.0f));
                _waterPivot.localPosition = JopayVFXFactory.TABO_WATER_LOCAL_POS + new Vector3(0f, levelDrop + bob, 0f);
                _waterPivot.localRotation = Quaternion.Euler(_sloshDeg.x, 0f, _sloshDeg.y);
            }

            if (_waterMat != null)
            {
                if (_waterMat.HasProperty("_WaveSpeed"))    _waterMat.SetFloat("_WaveSpeed", Mathf.Lerp(1.65f, 3.85f, _sloshEnergy));
                if (_waterMat.HasProperty("_WaveAmp"))      _waterMat.SetFloat("_WaveAmp", Mathf.Lerp(0.0010f, 0.0026f, _sloshEnergy));
                if (_waterMat.HasProperty("_FoamStrength")) _waterMat.SetFloat("_FoamStrength", Mathf.Lerp(0.58f, 1.15f, _sloshEnergy));
                if (_waterMat.HasProperty("_FlowDir"))
                {
                    float fx = Mathf.Clamp(_sloshDeg.y / 14f, -1f, 1f);
                    float fz = Mathf.Clamp(0.45f + (_curPour01 + _curSplash01) * 0.9f + _sloshDeg.x / 14f, -1f, 1.4f);
                    _waterMat.SetVector("_FlowDir", new Vector4(fx, fz, 0f, 0f));
                }
            }

            // 4. Animate arched pouring water-sheet ribbon spilling straight out of the molded V-spout lip!
            if (_pourPivot != null)
            {
                float activeEnv = Mathf.Max(_curPour01, _curSplash01);
                bool showPour = activeEnv > 0.02f;
                if (_pourPivot.gameObject.activeSelf != showPour)
                    _pourPivot.gameObject.SetActive(showPour);

                if (showPour)
                {
                    // Stretch gracefully along Z/Y as water flows out; whip wider during Water Splash cast!
                    float splashBoost = _curSplash01;
                    float lenZ = Mathf.Lerp(0.24f, 0.96f, _curPour01) + splashBoost * 0.62f;
                    float dropY = Mathf.Lerp(0.32f, 1.00f, _curPour01) + splashBoost * 0.24f;
                    float widthX = Mathf.Lerp(0.42f, 0.92f, _curPour01) + splashBoost * 0.58f;
                    float flutter = 1f + 0.07f * Mathf.Sin(Time.time * 24f);
                    _pourPivot.localScale = new Vector3(widthX * flutter, dropY, lenZ);

                    // Gently counter-tilt spout stream slightly downward toward gravity so it arches naturally!
                    float pitchDown = Mathf.Lerp(4f, 16f, _curPour01) - splashBoost * 18f;
                    float sway = Mathf.Sin(Time.time * 16f) * (3.5f + splashBoost * 5.0f);
                    _pourPivot.localRotation = Quaternion.Euler(pitchDown, sway, 0f);

                    float alphaEnv = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(activeEnv * 1.25f));
                    if (_pourWaveMat != null)
                    {
                        if (_pourWaveMat.HasProperty("_Alpha"))      _pourWaveMat.SetFloat("_Alpha", 0.84f * alphaEnv);
                        if (_pourWaveMat.HasProperty("_DriftSpeed")) _pourWaveMat.SetFloat("_DriftSpeed", 3.0f + splashBoost * 2.8f);
                    }
                    if (_pourFoamMat != null)
                    {
                        if (_pourFoamMat.HasProperty("_Alpha"))      _pourFoamMat.SetFloat("_Alpha", 0.90f * alphaEnv);
                        if (_pourFoamMat.HasProperty("_DriftSpeed")) _pourFoamMat.SetFloat("_DriftSpeed", 3.6f + splashBoost * 3.2f);
                    }
                }
            }
        }

        private void OnDestroy()
        {
            if (_waterMat != null) Destroy(_waterMat);
            if (_pourWaveMat != null) Destroy(_pourWaveMat);
            if (_pourFoamMat != null) Destroy(_pourFoamMat);
        }
    }

    /// <summary>
    /// Live prop animator attached to SM_Prop_SiliLabuyo:
    /// - Energetic sizzling micro-bob & playful squash/stretch on the glossy crimson chili pod!
    /// - Independent spring-lag wiggle on the green 5-petal calyx & curved pedicel stem!
    /// - Subtle compact fiery tip gleam intensifying when locked onto an enemy or mid-lunge!
    /// </summary>
    public class JopaySiliLiveAnim : MonoBehaviour
    {
        private Transform _podPivot;
        private Transform _calyxPivot;
        private Transform _tipSparkTr;
        private Material _podMat;
        private Material _tipMat;

        private Vector3 _prevWorldPos;
        private bool _hasPrev;
        private Vector2 _stemDeg;
        private Vector2 _stemVel;

        private bool _isHotLock;
        private float _lungeIntensity;
        private int _lastExternalTickFrame = -1;

        public void Init(Transform podPivot, Transform calyxPivot, Transform tipSparkTr, Material podMat, Material tipMat)
        {
            _podPivot = podPivot;
            _calyxPivot = calyxPivot;
            _tipSparkTr = tipSparkTr;
            _podMat = podMat;
            _tipMat = tipMat;
        }

        private void OnEnable()
        {
            _hasPrev = false;
            _stemDeg = Vector2.zero;
            _stemVel = Vector2.zero;
            _isHotLock = false;
            _lungeIntensity = 0f;
            _lastExternalTickFrame = -1;
        }

        public void DriveAndTick(bool hotLock, float lungeIntensity, float dt)
        {
            _isHotLock = hotLock;
            _lungeIntensity = Mathf.Clamp01(lungeIntensity);
            _lastExternalTickFrame = Time.frameCount;
            StepAnim(Mathf.Clamp(dt, 0.0001f, 0.05f));
        }

        private void LateUpdate()
        {
            if (_lastExternalTickFrame == Time.frameCount) return;
            _isHotLock = false;
            _lungeIntensity = 0f;
            StepAnim(Mathf.Clamp(Time.deltaTime, 0.0001f, 0.05f));
        }

        private void StepAnim(float dt)
        {
            float t = Time.time;

            Vector3 velLocal = Vector3.zero;
            if (_hasPrev)
            {
                Vector3 velW = Vector3.ClampMagnitude((transform.position - _prevWorldPos) / dt, 16f);
                velLocal = transform.InverseTransformDirection(velW);
            }
            else
            {
                _hasPrev = true;
            }
            _prevWorldPos = transform.position;

            // 1. Sizzling energetic micro-bob & playful squash-stretch on chili pod!
            float sizzleFreq = _lungeIntensity > 0.05f ? 28f : (_isHotLock ? 21f : 11f);
            float sizzleAmp  = _lungeIntensity > 0.05f ? 1.0f : (_isHotLock ? 0.65f : 0.25f);
            float bobY = Mathf.Sin(t * sizzleFreq) * (0.0045f * sizzleAmp);
            float waggleYaw = Mathf.Sin(t * (sizzleFreq * 0.68f)) * (4.5f + 5.5f * sizzleAmp);
            float wagglePitch = Mathf.Cos(t * (sizzleFreq * 0.85f)) * (3.0f + 4.0f * sizzleAmp);

            if (_podPivot != null)
            {
                _podPivot.localPosition = new Vector3(0f, bobY, 0.008f * _lungeIntensity);
                _podPivot.localRotation = Quaternion.Euler(wagglePitch, waggleYaw, 0f);
                float stretchZ = 1.0f + 0.14f * _lungeIntensity + 0.035f * sizzleAmp * Mathf.Sin(t * sizzleFreq);
                float squashXY = 1.0f / Mathf.Sqrt(Mathf.Max(0.75f, stretchZ));
                _podPivot.localScale = new Vector3(squashXY, squashXY, stretchZ);
            }

            // 2. Independent lively spring-lag wiggle on the green curved stem & 5-petal calyx!
            Vector2 stemTarget = new Vector2(
                Mathf.Clamp(-velLocal.y * 2.4f + Mathf.Sin(t * 14.5f) * (5.5f + 5.5f * sizzleAmp), -15f, 15f),
                Mathf.Clamp( velLocal.x * 2.4f + Mathf.Cos(t * 17.8f) * (5.0f + 6.0f * sizzleAmp), -15f, 15f)
            );
            const float omega = 17.5f;
            const float damp  = 5.0f;
            Vector2 acc = (stemTarget - _stemDeg) * (omega * omega) - _stemVel * damp;
            _stemVel += acc * dt;
            _stemDeg += _stemVel * dt;
            _stemDeg.x = Mathf.Clamp(_stemDeg.x, -16f, 16f);
            _stemDeg.y = Mathf.Clamp(_stemDeg.y, -16f, 16f);

            if (_calyxPivot != null)
                _calyxPivot.localRotation = Quaternion.Euler(_stemDeg.x, _stemDeg.y, _stemDeg.y * 0.45f);

            // 3. Subtle fiery emission pulse on chili pod + crisp compact tip sizzle gleam
            float glowPulse = 0.5f + 0.5f * Mathf.Sin(t * (sizzleFreq * 0.9f));
            if (_podMat != null && _podMat.HasProperty("_EmissionColor"))
            {
                float em = Mathf.Lerp(0.32f, 0.85f, sizzleAmp * (0.45f + 0.55f * glowPulse));
                _podMat.SetColor("_EmissionColor", new Color(em, em * 0.14f, em * 0.02f, 1f));
            }
            if (_tipSparkTr != null)
            {
                float tipScale = Mathf.Lerp(0.012f, 0.028f, sizzleAmp * (0.45f + 0.55f * glowPulse));
                _tipSparkTr.localScale = Vector3.one * tipScale;
                _tipSparkTr.localPosition = JopayVFXFactory.SILI_TIP_LOCAL_POS + new Vector3(
                    Mathf.Sin(t * 23f) * 0.0025f * sizzleAmp,
                    Mathf.Cos(t * 27f) * 0.0030f * sizzleAmp,
                    0f);
                if (_tipMat != null && _tipMat.HasProperty("_Alpha"))
                    _tipMat.SetFloat("_Alpha", Mathf.Lerp(0.28f, 0.86f, sizzleAmp));
            }
        }

        private void OnDestroy()
        {
            if (_podMat != null) Destroy(_podMat);
            if (_tipMat != null) Destroy(_tipMat);
        }
    }

    // =========================================================================
    // LIVE FX COMPONENTS (AAA 3-BEAT TIMING: ANTICIPATION -> CREST -> FAST-IN/SLOW-OUT)
    // =========================================================================

    public class JopayWaterSplashRunner : MonoBehaviour
    {
        private Transform _waveTr;
        private Transform _dropsTr;
        private Material _matWave;
        private Material _matFoam;
        private Material[] _mats;
        private float[] _baseAlphas;
        private Light _light;
        private float _elapsed;
        private float _duration;
        private float _waveTargetXZ;
        private float _waveTargetY;
        private float _dropTargetXZ;
        private float _peakLight;

        public void Init(
            Transform waveTr, Transform dropsTr, Material matWave, Material matFoam, Material[] mats, Light light,
            float duration, float waveTargetXZ, float waveTargetY, float dropTargetXZ, float peakLight)
        {
            _waveTr = waveTr;
            _dropsTr = dropsTr;
            _matWave = matWave;
            _matFoam = matFoam;
            _mats = mats;
            _light = light;
            _duration = Mathf.Max(0.25f, duration);
            _waveTargetXZ = waveTargetXZ;
            _waveTargetY = waveTargetY;
            _dropTargetXZ = dropTargetXZ;
            _peakLight = peakLight;

            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                    _baseAlphas[i] = (_mats[i] != null && _mats[i].HasProperty("_Alpha"))
                        ? _mats[i].GetFloat("_Alpha") : 0.84f;
            }
            if (_waveTr != null) _waveTr.localScale = new Vector3(_waveTargetXZ * 0.16f, 0.18f, _waveTargetXZ * 0.16f);
            if (_dropsTr != null) _dropsTr.localScale = Vector3.one * 0.22f;
        }

        private void Update()
        {
            float dt = Time.deltaTime;
            _elapsed += dt;
            if (_elapsed >= _duration)
            {
                Destroy(gameObject);
                return;
            }

            float u = Mathf.Clamp01(_elapsed / _duration);

            // AAA 3-Beat Valorant Curve:
            // Beat 1 (0.00..0.10): snappy anticipation coil & instant pop-in
            // Beat 2 (0.10..0.38): explosive ease-out crest expansion to exact 5.0m radius
            // Beat 3 (0.38..1.00): smooth fast-in/slow-out dissipation + lacy foam erosion!
            float antic = Mathf.Clamp01(u / 0.10f);
            float burstU = Mathf.Clamp01((u - 0.08f) / 0.92f);
            float expand = 0.16f + 0.84f * (1f - Mathf.Pow(1f - burstU, 3.1f));

            float fadeIn = Mathf.SmoothStep(0f, 1f, antic);
            float fadeOutU = Mathf.Clamp01((u - 0.34f) / 0.66f);
            float fadeOut = Mathf.Pow(1f - fadeOutU, 1.65f); // crisp fast-in / smooth airy slow-out!
            float env = fadeIn * fadeOut;

            if (_waveTr != null)
            {
                float xz = _waveTargetXZ * expand;
                // Crisp vertical wave crest peaking around u=0.22 then settling flat toward sunlit concrete
                float crestRise = Mathf.Sin(Mathf.Clamp01(u / 0.48f) * Mathf.PI * 0.82f);
                float settle = Mathf.Lerp(1.06f, 0.22f, fadeOutU * fadeOutU);
                float y = _waveTargetY * Mathf.Lerp(0.24f, settle, Mathf.Clamp01(antic * 1.1f)) * (0.58f + 0.52f * crestRise);
                _waveTr.localScale = new Vector3(xz, Mathf.Max(0.14f, y), xz);
                _waveTr.Rotate(0f, Mathf.Lerp(78f, 22f, u) * dt, 0f, Space.Self);
            }

            // Progressively erode water wave sheet into delicate sunlit seafoam wisps during fade-out!
            if (_matWave != null && _matWave.HasProperty("_ErosionLo"))
                _matWave.SetFloat("_ErosionLo", Mathf.Lerp(0.12f, 0.56f, fadeOutU));
            if (_matFoam != null && _matFoam.HasProperty("_ErosionLo"))
                _matFoam.SetFloat("_ErosionLo", Mathf.Lerp(0.18f, 0.64f, fadeOutU));

            if (_dropsTr != null)
            {
                float dropExpand = 1f - Mathf.Pow(1f - u, 2.35f);
                float dxz = Mathf.Lerp(_dropTargetXZ * 0.20f, _dropTargetXZ, dropExpand);
                float dy  = Mathf.Lerp(0.42f, 1.14f, Mathf.Sin(Mathf.Clamp01(u * 1.05f) * Mathf.PI * 0.72f));
                _dropsTr.localScale = new Vector3(dxz, dy, dxz);
                float dropLift = 0.08f + 0.58f * Mathf.Sin(u * Mathf.PI * 0.84f) - 0.40f * u * u;
                _dropsTr.localPosition = new Vector3(0f, Mathf.Max(0.01f, dropLift), 0f);
                _dropsTr.Rotate(0f, -56f * dt, 0f, Space.Self);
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
                _light.intensity = _peakLight * fadeIn * fadeOut * fadeOut;
        }

        private void OnDestroy()
        {
            if (_mats == null) return;
            for (int i = 0; i < _mats.Length; i++)
                if (_mats[i] != null) Destroy(_mats[i]);
        }
    }

    public class JopayRescuePoolHandle : MonoBehaviour
    {
        private Material[] _mats;
        private float[] _baseAlphas;
        private Light _light;
        private float _baseLight;
        private float _elapsed;
        private float _pourPulse;

        public void Init(Material[] mats, Light light, float baseLight)
        {
            _mats = mats;
            _light = light;
            _baseLight = baseLight;
            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                    _baseAlphas[i] = (_mats[i] != null && _mats[i].HasProperty("_Alpha"))
                        ? _mats[i].GetFloat("_Alpha") : 0.82f;
            }
            transform.localScale = Vector3.one * 0.32f;
        }

        public void SetPourPulse(float pour01)
        {
            _pourPulse = Mathf.Clamp01(pour01);
        }

        private void Update()
        {
            float dt = Time.deltaTime;
            _elapsed += dt;
            float popIn = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(_elapsed / 0.24f));
            float breath = 1f + 0.032f * Mathf.Sin(_elapsed * 5.2f) + 0.048f * _pourPulse;
            transform.localScale = new Vector3(popIn * 1.08f * breath, popIn * (0.96f + 0.14f * _pourPulse), popIn * 1.08f * breath);
            transform.Rotate(0f, (32f + 24f * _pourPulse) * dt, 0f, Space.Self);

            if (_mats != null)
            {
                for (int i = 0; i < _mats.Length; i++)
                {
                    var m = _mats[i];
                    if (m != null && m.HasProperty("_Alpha"))
                        m.SetFloat("_Alpha", _baseAlphas[i] * popIn * (0.90f + 0.14f * _pourPulse));
                }
            }
            if (_light != null)
                _light.intensity = _baseLight * popIn * (0.82f + 0.28f * _pourPulse);
        }

        private void OnDestroy()
        {
            if (_mats == null) return;
            for (int i = 0; i < _mats.Length; i++)
                if (_mats[i] != null) Destroy(_mats[i]);
        }
    }

    /// <summary>
    /// Orbiting "COOL TUBIG!" Cleanse Aura handle (SM_FX_Jopay_CleanseAuraRing) attached to Jopay or cleansed targets!
    /// Sleek crosshair-safe opacity with fast-in / slow-out dissipation!
    /// </summary>
    public class JopayCleanseAuraHandle : MonoBehaviour
    {
        private GameObject _auraGo;
        private Material _matWater;
        private Material _matMint;
        private Material _matDrop;
        private float _elapsed;
        private float _duration;

        public void Initialize(Transform target, float duration, GameObject auraPrefab)
        {
            _duration = Mathf.Max(0.4f, duration);
            _elapsed = 0f;

            _matWater = JopayVFXFactory.CreateFlowRibbonMat("MAT_Jopay_CleanseWater_Live", JopayVFXFactory.ColWaterDeep, JopayVFXFactory.ColWaterMint, 1.44f, 0.72f, 1.75f);
            _matMint  = JopayVFXFactory.CreateFlowRibbonMat("MAT_Jopay_CleanseMint_Live", JopayVFXFactory.ColTaboAqua, JopayVFXFactory.ColSeafoamPearl, 1.50f, 0.68f, 2.05f);
            _matDrop  = JopayVFXFactory.CreateDropletBeadMat(
                "MAT_Jopay_CleanseDrop_Live", JopayVFXFactory.ColWaterDeep, JopayVFXFactory.ColWaterTurquoise, JopayVFXFactory.ColSeafoamPearl,
                1.24f, 1.58f, 2.15f, 0.88f);

            if (auraPrefab != null)
            {
                _auraGo = JopayVFXFactory.InstantiateWrapped("FX_Jopay_CleanseAura_Live", auraPrefab, target);
                _auraGo.transform.localPosition = Vector3.zero;
                _auraGo.transform.localScale = Vector3.one * 0.42f;
                JopayVFXFactory.ApplyCleanseAuraSubmeshMaterials(_auraGo, _matWater, _matMint, _matDrop);
            }
        }

        public void Refresh(float duration)
        {
            _duration = Mathf.Max(0.4f, duration);
            _elapsed = 0f;
        }

        private void Update()
        {
            float dt = Time.deltaTime;
            _elapsed += dt;
            if (_elapsed >= _duration)
            {
                Destroy(this);
                return;
            }

            float fadeIn = Mathf.Clamp01(_elapsed / 0.12f);
            float fadeOutU = Mathf.Clamp01((_elapsed - (_duration - 0.44f)) / 0.44f);
            float fadeOut = Mathf.Pow(1f - fadeOutU, 1.5f);
            float env = fadeIn * fadeOut;

            if (_auraGo != null)
            {
                _auraGo.transform.Rotate(0f, 122f * dt, 0f, Space.Self);
                float bob = 0.028f * Mathf.Sin(Time.time * 5.0f);
                float sc = Mathf.Lerp(0.42f, 1.00f, Mathf.SmoothStep(0f, 1f, fadeIn)) * (0.98f + 0.025f * Mathf.Sin(Time.time * 6.2f));
                _auraGo.transform.localPosition = new Vector3(0f, bob, 0f);
                _auraGo.transform.localScale = Vector3.one * sc;
            }

            if (_matWater != null && _matWater.HasProperty("_Alpha")) _matWater.SetFloat("_Alpha", 0.72f * env);
            if (_matMint  != null && _matMint.HasProperty("_Alpha"))  _matMint.SetFloat("_Alpha",  0.68f * env);
            if (_matDrop  != null && _matDrop.HasProperty("_Alpha"))  _matDrop.SetFloat("_Alpha",  0.88f * env);
        }

        private void OnDestroy()
        {
            if (_auraGo != null) Destroy(_auraGo);
            if (_matWater != null) Destroy(_matWater);
            if (_matMint != null) Destroy(_matMint);
            if (_matDrop != null) Destroy(_matDrop);
        }
    }

    public class JopaySiliBurstRunner : MonoBehaviour
    {
        private Transform _burstTr;
        private Material[] _mats;
        private float[] _baseAlphas;
        private Light _light;
        private float _elapsed;
        private float _duration;
        private float _targetScale;
        private float _peakLight;

        public void Init(Transform burstTr, Material[] mats, Light light, float duration, float targetScale, float peakLight)
        {
            _burstTr = burstTr;
            _mats = mats;
            _light = light;
            _duration = Mathf.Max(0.20f, duration);
            _targetScale = Mathf.Max(0.3f, targetScale);
            _peakLight = peakLight;
            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                    _baseAlphas[i] = (_mats[i] != null && _mats[i].HasProperty("_Alpha"))
                        ? _mats[i].GetFloat("_Alpha") : 0.82f;
            }
            if (_burstTr != null) _burstTr.localScale = Vector3.one * (0.34f * _targetScale);
        }

        private void Update()
        {
            float dt = Time.deltaTime;
            _elapsed += dt;
            if (_elapsed >= _duration)
            {
                Destroy(gameObject);
                return;
            }

            float u = Mathf.Clamp01(_elapsed / _duration);
            // Snappy Valorant impact pop: instant flare (0..0.10) -> hollow ring peak (0.10..0.30) -> clean fast-in/slow-out fade!
            float easeOut = 1f - Mathf.Pow(1f - u, 3.0f);
            float fadeIn = Mathf.Clamp01(u / 0.08f);
            float fadeOutU = Mathf.Clamp01((u - 0.28f) / 0.72f);
            float fadeOut = Mathf.Pow(1f - fadeOutU, 1.75f);
            float env = fadeIn * fadeOut;

            transform.position += Vector3.up * (0.56f * (1f - 0.45f * u) * dt);

            if (_burstTr != null)
            {
                float s = Mathf.Lerp(0.36f, 1.14f, easeOut) * _targetScale;
                _burstTr.localScale = Vector3.one * s;
                _burstTr.Rotate(0f, Mathf.Lerp(135f, 45f, u) * dt, 0f, Space.Self);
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
                _light.intensity = _peakLight * fadeIn * fadeOut * fadeOut;
        }

        private void OnDestroy()
        {
            if (_mats == null) return;
            for (int i = 0; i < _mats.Length; i++)
                if (_mats[i] != null) Destroy(_mats[i]);
        }
    }

    /// <summary>
    /// Skill 3 Pepper Tag Freeze Handle on a BlendTargetBot:
    /// - Snappy inward lock-clamp arrival (1.28x -> 1.00x) on ankle-height SM_FX_Jopay_FreezeLockRing
    /// - Balanced chili-red through-wall reveal silhouette (0.62 alpha protects crisp mouth-fanning pose & headshot clarity!)
    /// </summary>
    public class JopaySiliFreezeHandle : MonoBehaviour
    {
        private BlendTargetBot _bot;
        private GameObject _root;
        private GameObject _ringGo;
        private Material _silMat;
        private Material _matChalkSili;
        private Material _matChalkCream;
        private Material _matLockBand;
        private Material _matSpiceWisp;
        private float _elapsed;
        private float _duration;

        public void Initialize(BlendTargetBot bot, float duration, GameObject ringPrefab)
        {
            _bot = bot;
            _duration = Mathf.Max(0.35f, duration);
            _elapsed = 0f;

            _root = new GameObject("Jopay_SiliFreeze_Root");
            _root.transform.SetParent(bot.transform, false);

            // Balanced warm chili-red through-wall reveal silhouette (readable through cover without washing out mouth-fan pose!)
            _silMat = KardingVFXFactory.CreateWallRevealMat(
                new Color(0.92f, 0.14f, 0.08f),
                new Color(1.00f, 0.72f, 0.18f),
                2.15f, 0.62f, 0f, scanlineAmt: 0.0f);

            var srcSmrs = _bot.GetComponentsInChildren<SkinnedMeshRenderer>(false);
            foreach (var src in srcSmrs)
            {
                if (src == null || src.sharedMesh == null) continue;
                if (src.transform.IsChildOf(_root.transform)) continue;
                if (src.name.Contains("LOD1") || src.name.Contains("LOD2")) continue;

                var cloneGo = new GameObject("JopayFreezeSil_" + src.name);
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

            if (ringPrefab != null)
            {
                _ringGo = JopayVFXFactory.InstantiateWrapped("FX_Jopay_FreezeLockRing_Live", ringPrefab, _root.transform);
                _ringGo.transform.localPosition = new Vector3(0f, 0.02f, 0f);
                _ringGo.transform.localScale = Vector3.one * 1.28f;

                _matChalkSili  = JopayVFXFactory.CreatePowderyChalkMat("MAT_Jopay_FreezeChalkRed", JopayVFXFactory.ColSpiceCoral, JopayVFXFactory.ColSpiceCrimson, 1.54f, 0.94f);
                _matChalkCream = JopayVFXFactory.CreatePowderyChalkMat("MAT_Jopay_FreezeChalkCream", JopayVFXFactory.ColChalkCream, JopayVFXFactory.ColSpiceMarigold, 1.48f, 0.90f);
                _matLockBand   = JopayVFXFactory.CreateFlowRibbonMat("MAT_Jopay_FreezeLockBand", JopayVFXFactory.ColSpiceCrimson, JopayVFXFactory.ColSpiceCoral, 1.48f, 0.80f, 1.65f);
                _matSpiceWisp  = JopayVFXFactory.CreateFlowRibbonMat("MAT_Jopay_FreezeSpiceWisp", JopayVFXFactory.ColSpiceCoral, JopayVFXFactory.ColSpiceMarigold, 1.52f, 0.74f, 1.90f);

                JopayVFXFactory.ApplyFreezeRingSubmeshMaterials(_ringGo, _matChalkSili, _matChalkCream, _matLockBand, _matSpiceWisp);
            }
        }

        public void Refresh(float duration)
        {
            _duration = Mathf.Max(0.35f, duration);
            _elapsed = 0f;
        }

        private void Update()
        {
            if (_bot == null || !_bot.IsAlive || !_bot.IsFrozen)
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

            float fadeIn = Mathf.Clamp01(_elapsed / 0.08f);
            float clampSnap = Mathf.Clamp01(_elapsed / 0.14f);
            float snapCurve = 1f - Mathf.Pow(1f - clampSnap, 3.0f);
            float fadeOutU = Mathf.Clamp01((_elapsed - (_duration - 0.32f)) / 0.32f);
            float fadeOut = Mathf.Pow(1f - fadeOutU, 1.5f);
            float env = fadeIn * fadeOut;
            float pulse = 0.90f + 0.10f * Mathf.Sin(Time.time * 15f);

            if (_silMat != null && _silMat.HasProperty("_Alpha"))
                _silMat.SetFloat("_Alpha", 0.62f * env * pulse);

            if (_ringGo != null)
            {
                _ringGo.transform.Rotate(0f, Mathf.Lerp(180f, 96f, snapCurve) * Time.deltaTime, 0f, Space.Self);
                // Crisp Deadlock-style inward lock-clamp snap (1.28x -> 1.00x) grounding feet unmistakably!
                float sc = Mathf.Lerp(1.28f, 1.00f, snapCurve) * (0.985f + 0.015f * pulse);
                _ringGo.transform.localScale = Vector3.one * sc;
            }

            if (_matChalkSili  != null && _matChalkSili.HasProperty("_Alpha"))  _matChalkSili.SetFloat("_Alpha",  0.94f * env);
            if (_matChalkCream != null && _matChalkCream.HasProperty("_Alpha")) _matChalkCream.SetFloat("_Alpha", 0.90f * env);
            if (_matLockBand   != null && _matLockBand.HasProperty("_Alpha"))   _matLockBand.SetFloat("_Alpha",   0.80f * env);
            if (_matSpiceWisp  != null && _matSpiceWisp.HasProperty("_Alpha"))  _matSpiceWisp.SetFloat("_Alpha",  0.74f * env);
        }

        private void OnDestroy()
        {
            if (_root != null) Destroy(_root);
            if (_silMat != null) Destroy(_silMat);
            if (_matChalkSili != null) Destroy(_matChalkSili);
            if (_matChalkCream != null) Destroy(_matChalkCream);
            if (_matLockBand != null) Destroy(_matLockBand);
            if (_matSpiceWisp != null) Destroy(_matSpiceWisp);
        }
    }

    public class JopayPreviewRingHandle : MonoBehaviour
    {
        private Material _matRing;
        private Material _matSheen;
        private Material _matVeil;
        private bool _isHotLock;
        private Vector3 _baseScale;
        private bool _capturedBase;

        public void Init(Material matRing, Material matSheen, Material matVeil, Color coreCol, Color edgeCol)
        {
            _matRing = matRing;
            _matSheen = matSheen;
            _matVeil = matVeil;
            _baseScale = transform.localScale;
            _capturedBase = true;
            SetColors(coreCol, edgeCol, false);
        }

        public void SetColors(Color coreCol, Color edgeCol, bool hotLock)
        {
            _isHotLock = hotLock;
            if (_matRing != null)
            {
                if (_matRing.HasProperty("_ChalkColor")) _matRing.SetColor("_ChalkColor", coreCol);
                if (_matRing.HasProperty("_RiftColor"))  _matRing.SetColor("_RiftColor", edgeCol);
                if (_matRing.HasProperty("_Strength"))   _matRing.SetFloat("_Strength", hotLock ? 1.66f : 1.38f);
            }
            if (_matSheen != null)
            {
                if (_matSheen.HasProperty("_ColorA")) _matSheen.SetColor("_ColorA", coreCol);
                if (_matSheen.HasProperty("_ColorB")) _matSheen.SetColor("_ColorB", edgeCol);
                if (_matSheen.HasProperty("_Alpha"))  _matSheen.SetFloat("_Alpha", hotLock ? 0.30f : 0.18f);
            }
            if (_matVeil != null)
            {
                if (_matVeil.HasProperty("_ColorA")) _matVeil.SetColor("_ColorA", edgeCol);
                if (_matVeil.HasProperty("_ColorB")) _matVeil.SetColor("_ColorB", coreCol);
                if (_matVeil.HasProperty("_Alpha"))  _matVeil.SetFloat("_Alpha", hotLock ? 0.18f : 0.09f);
            }
        }

        private void Update()
        {
            transform.Rotate(0f, (_isHotLock ? 56f : 26f) * Time.deltaTime, 0f, Space.Self);
            if (_capturedBase)
            {
                float breath = _isHotLock
                    ? (1f + 0.032f * Mathf.Sin(Time.time * 11f))
                    : (1f + 0.012f * Mathf.Sin(Time.time * 3.6f));
                transform.localScale = new Vector3(_baseScale.x * breath, _baseScale.y, _baseScale.z * breath);
            }
        }

        private void OnDestroy()
        {
            if (_matRing != null) Destroy(_matRing);
            if (_matSheen != null) Destroy(_matSheen);
            if (_matVeil != null) Destroy(_matVeil);
        }
    }

    // =========================================================================
    // PROCEDURAL SILI-TUBIG AUDIO SYNTHESIZER (SCOOP, SPLASH, CHILI POP, REVIVE!)
    // =========================================================================

    public static class JopayAudioSynth
    {
        private const int SR = 22050;
        private static AudioClip _clipWaterScoop;
        private static AudioClip _clipWaterPourTick;
        private static AudioClip _clipWaterSplash;
        private static AudioClip _clipSiliEquip;
        private static AudioClip _clipSiliTagPop;
        private static AudioClip _clipReviveChime;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetClips()
        {
            _clipWaterScoop = _clipWaterPourTick = _clipWaterSplash = null;
            _clipSiliEquip = _clipSiliTagPop = _clipReviveChime = null;
        }

        private static AudioClip MakeClip(string name, float dur, Func<float, float> fn)
        {
            int n = Mathf.Max(64, Mathf.RoundToInt(SR * dur));
            float[] samples = new float[n];
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)SR;
                samples[i] = Mathf.Clamp(fn(t), -0.95f, 0.95f);
            }
            var clip = AudioClip.Create(name, n, 1, SR, false);
            clip.SetData(samples, 0);
            return clip;
        }

        private static float PseudoNoise(float t)
        {
            float v = Mathf.Sin(t * 15731.3f) * 43758.5453f;
            return (v - Mathf.Floor(v)) * 2f - 1f;
        }

        public static void PlayWaterScoop(AudioSource src)
        {
            if (src == null) return;
            if (_clipWaterScoop == null)
            {
                _clipWaterScoop = MakeClip("JopayWaterScoop", 0.24f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.24f);
                    float env = Mathf.Sin(u * Mathf.PI) * Mathf.Exp(-t * 5.0f);
                    // Playful bubbly bloop rising in pitch + soft water slosh!
                    float bloop1 = Mathf.Sin(t * 2f * Mathf.PI * (340f + u * 620f)) * 0.44f;
                    float t2 = Mathf.Max(0f, t - 0.075f);
                    float bloop2 = t >= 0.075f ? Mathf.Sin(t2 * 2f * Mathf.PI * (520f + t2 * 980f)) * Mathf.Exp(-t2 * 18f) * 0.42f : 0f;
                    float slosh = PseudoNoise(t) * 0.22f * env;
                    return bloop1 * env + bloop2 + slosh;
                });
            }
            src.PlayOneShot(_clipWaterScoop, 0.72f);
        }

        public static void PlayWaterPourTick(AudioSource src)
        {
            if (src == null) return;
            if (_clipWaterPourTick == null)
            {
                _clipWaterPourTick = MakeClip("JopayWaterPourTick", 0.36f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.36f);
                    float env = Mathf.Sin(u * Mathf.PI);
                    float trickle = PseudoNoise(t) * (0.20f + 0.14f * Mathf.Sin(t * 28f)) * env;
                    float drop = Mathf.Sin(t * 2f * Mathf.PI * (640f + 220f * Mathf.Sin(t * 18f))) * env * 0.24f;
                    return trickle + drop;
                });
            }
            src.PlayOneShot(_clipWaterPourTick, 0.52f);
        }

        public static void PlayWaterSplash(AudioSource src)
        {
            if (src == null) return;
            if (_clipWaterSplash == null)
            {
                _clipWaterSplash = MakeClip("JopayWaterSplash360", 0.58f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.58f);
                    float rushEnv = Mathf.Pow(Mathf.Sin(Mathf.Clamp01(u * 1.15f) * Mathf.PI * 0.85f), 0.7f) * Mathf.Exp(-t * 3.2f);
                    float spray = PseudoNoise(t) * 0.56f * rushEnv;
                    float waveBody = Mathf.Sin(t * 2f * Mathf.PI * (190f + 160f * Mathf.Exp(-t * 6f))) * Mathf.Exp(-t * 8f) * 0.45f;
                    float sparkle = Mathf.Sin(t * 2f * Mathf.PI * (960f + u * 540f)) * Mathf.Exp(-t * 9f) * 0.22f;
                    return spray + waveBody + sparkle;
                });
            }
            src.PlayOneShot(_clipWaterSplash, 0.86f);
        }

        public static void PlaySiliEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipSiliEquip == null)
            {
                _clipSiliEquip = MakeClip("JopaySiliEquip", 0.16f, t =>
                {
                    float env = Mathf.Exp(-t * 20f);
                    float pluck = Mathf.Sin(t * 2f * Mathf.PI * (520f + t * 1800f)) * 0.45f;
                    float sizz = PseudoNoise(t) * 0.25f;
                    return (pluck + sizz) * env;
                });
            }
            src.PlayOneShot(_clipSiliEquip, 0.68f);
        }

        public static void PlaySiliTagPop(AudioSource src)
        {
            if (src == null) return;
            if (_clipSiliTagPop == null)
            {
                _clipSiliTagPop = MakeClip("JopaySiliTagPop", 0.34f, t =>
                {
                    // Playful crisp chili sizzle-pop + spicy ding!
                    float pop = Mathf.Sin(t * 2f * Mathf.PI * (760f * Mathf.Exp(-t * 14f) + 180f)) * Mathf.Exp(-t * 18f) * 0.62f;
                    float sizzle = PseudoNoise(t) * Mathf.Exp(-t * 9.5f) * 0.44f;
                    float ding = Mathf.Sin(t * 2f * Mathf.PI * 1396.9f) * Mathf.Exp(-t * 11f) * 0.30f;
                    return pop + sizzle + ding;
                });
            }
            src.PlayOneShot(_clipSiliTagPop, 0.84f);
        }

        public static void PlayReviveChime(AudioSource src)
        {
            if (src == null) return;
            if (_clipReviveChime == null)
            {
                _clipReviveChime = MakeClip("JopayReviveChime", 0.66f, t =>
                {
                    // Uplifting 3-note sunlit major triad arpeggio (C6 -> E6 -> G6) + refreshing splash mist!
                    float n1 = Mathf.Sin(t * 2f * Mathf.PI * 1046.5f) * Mathf.Exp(-t * 9f) * 0.36f;
                    float t2 = Mathf.Max(0f, t - 0.11f);
                    float n2 = t >= 0.11f ? Mathf.Sin(t2 * 2f * Mathf.PI * 1318.5f) * Mathf.Exp(-t2 * 8f) * 0.38f : 0f;
                    float t3 = Mathf.Max(0f, t - 0.22f);
                    float n3 = t >= 0.22f ? (Mathf.Sin(t3 * 2f * Mathf.PI * 1568.0f) + 0.45f * Mathf.Sin(t3 * 2f * Mathf.PI * 2093.0f)) * Mathf.Exp(-t3 * 6.5f) * 0.40f : 0f;
                    float mist = PseudoNoise(t) * Mathf.Exp(-t * 7f) * 0.16f;
                    return n1 + n2 + n3 + mist;
                });
            }
            src.PlayOneShot(_clipReviveChime, 0.88f);
        }
    }
}
