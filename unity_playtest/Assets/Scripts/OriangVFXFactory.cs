using System;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kalyeah.Playtest
{
    /// <summary>
    /// 1:1 Blender-Faithful Authentic Filipino Yard-Game Props & Organic VFX Factory for Hero #3: C05_Oriang
    /// (Defender — Jackstone, Kadang-Kadang, Langit-Lupa)!
    /// Loads all 3 watertight hero props (SM_Prop_JackStar, SM_Prop_JackBall, SM_Prop_KadangShell) and all 5
    /// organic VFX meshes from Resources/OriangVFX/, mapping every submesh material slot accurately by name +
    /// index fallback so zero grey/monochrome materials ever appear. Wraps every single-mesh Blender FBX in an
    /// identity Y-up pivot (InstantiateWrapped) preserving Blender's -90 deg X axis conversion cleanly.
    /// </summary>
    public static class OriangVFXFactory
    {
        // Authentic Filipino Yard-Game Amethyst / Gold / Coconut / Chalk sRGB Palette
        // Calibrated 1:1 to build_oriang_props_vfx.py for sunlit Escolta / BRANCH!
        public static readonly Color ColAmethystDeep = new Color(0.440f, 0.165f, 0.710f, 1.00f); // deep royal amethyst-violet
        public static readonly Color ColAmethystMid  = new Color(0.655f, 0.305f, 0.885f, 1.00f); // vivid warm amethyst-orchid
        public static readonly Color ColLavenderSoft = new Color(0.840f, 0.615f, 0.965f, 1.00f); // sunlit warm lavender-lilac
        public static readonly Color ColLavenderMist = new Color(0.940f, 0.835f, 0.995f, 1.00f); // luminous heavenly lavender highlight

        public static readonly Color ColGoldBrass    = new Color(0.935f, 0.755f, 0.355f, 1.00f); // shimmering warm Filipino brass-gold
        public static readonly Color ColGoldAmber    = new Color(0.980f, 0.675f, 0.160f, 1.00f); // rich sunlit golden-amber
        public static readonly Color ColGoldCream    = new Color(1.000f, 0.915f, 0.635f, 1.00f); // sunlit golden-cream cloud & dust highlight
        public static readonly Color ColChalkCream   = new Color(0.992f, 0.965f, 0.890f, 1.00f); // crisp powdery Filipino street-chalk (tisa)

        public static readonly Color ColBaoOuter     = new Color(0.280f, 0.162f, 0.092f, 1.00f); // warm dark roasted espresso-brown coconut husk
        public static readonly Color ColBaoInner     = new Color(0.825f, 0.715f, 0.545f, 1.00f); // warm creamy-tan sanded inner coconut rim/wall
        public static readonly Color ColAbacaRope    = new Color(0.790f, 0.675f, 0.455f, 1.00f); // natural braided abaca hemp toe-rope

        public static readonly Color ColLupaTerra    = new Color(0.775f, 0.405f, 0.195f, 1.00f); // rich earthy Filipino Lupa terracotta
        public static readonly Color ColAmberOchre   = new Color(0.905f, 0.595f, 0.215f, 1.00f); // warm sunlit amber-ochre acoustic ripple
        public static readonly Color ColDustWarm     = new Color(0.935f, 0.835f, 0.665f, 1.00f); // natural sunlit courtyard step-dust puff
        public static readonly Color ColBallCoral    = new Color(0.890f, 0.165f, 0.305f, 1.00f); // authentic sari-sari cherry-coral jackstone rubber
        public static readonly Color ColJackSilver   = new Color(0.840f, 0.870f, 0.920f, 1.00f); // classic gleaming Filipino electroplated silver jack
        public static readonly Color ColJackPink     = new Color(0.935f, 0.285f, 0.525f, 1.00f); // classic sari-sari painted rose-pink metallic jack

        // Native Blender VFX outer radii (metres, matching build_oriang_props_vfx.py)
        public const float NATIVE_FIELD_RADIUS   = 2.00f;
        public const float NATIVE_ECHO_RADIUS    = 1.45f;
        public const float NATIVE_LANGIT_RADIUS  = 1.35f;
        public const float NATIVE_SLOW_RADIUS    = 0.68f;
        public const float NATIVE_PREVIEW_RADIUS = 1.00f;

        // Cached FBX prefabs
        private static GameObject _prefabJackStar;
        private static GameObject _prefabJackBall;
        private static GameObject _prefabKadangShell;
        private static GameObject _prefabJackstoneField;
        private static GameObject _prefabKadangClopEcho;
        private static GameObject _prefabLangitCloudPillar;
        private static GameObject _prefabJackSlowRing;
        private static GameObject _prefabGroundPreviewRing;

        // Cached URP shaders (all registered in BlendPlaytestSceneBuilder.EnsureAlwaysIncludedVfxShaders!)
        private static Shader _shToonChar;
        private static Shader _shUrpLit;
        private static Shader _shChalkStroke;
        private static Shader _shMistAura;
        private static Shader _shCelVfx;
        private static Shader _shFluffyCloud;
        private static Shader _shParticlesUnlit;
        private static Shader _shSpritesDefault;
        private static Shader _shUnlitFallback;

        // Cached shared opaque hero-prop materials
        private static Material _matJackStar;
        private static Material _matJackStarSilver;
        private static Material _matJackStarPink;
        private static Material _matJackStarAmethyst;
        private static Material _matJackBall;
        private static Material _matBaoOuter;
        private static Material _matBaoInner;
        private static Material _matAbacaRope;
        private static Mesh _cachedDustRingMesh;

        private static bool _loaded;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStaticsOnPlay()
        {
            _loaded = false;
            _prefabJackStar = null;
            _prefabJackBall = null;
            _prefabKadangShell = null;
            _prefabJackstoneField = null;
            _prefabKadangClopEcho = null;
            _prefabLangitCloudPillar = null;
            _prefabJackSlowRing = null;
            _prefabGroundPreviewRing = null;
            _matJackStar = null;
            _matJackStarSilver = null;
            _matJackStarPink = null;
            _matJackStarAmethyst = null;
            _matJackBall = null;
            _matBaoOuter = null;
            _matBaoInner = null;
            _matAbacaRope = null;
            _cachedDustRingMesh = null;
        }

        public static void EnsureLoaded()
        {
            if (_loaded && _matJackStar != null) return;
            _loaded = true;

            _prefabJackStar          = Resources.Load<GameObject>("OriangVFX/SM_Prop_JackStar");
            _prefabJackBall          = Resources.Load<GameObject>("OriangVFX/SM_Prop_JackBall");
            _prefabKadangShell       = Resources.Load<GameObject>("OriangVFX/SM_Prop_KadangShell");
            _prefabJackstoneField    = Resources.Load<GameObject>("OriangVFX/SM_FX_Oriang_JackstoneField");
            _prefabKadangClopEcho    = Resources.Load<GameObject>("OriangVFX/SM_FX_Oriang_KadangClopEcho");
            _prefabLangitCloudPillar = Resources.Load<GameObject>("OriangVFX/SM_FX_Oriang_LangitCloudPillar");
            _prefabJackSlowRing      = Resources.Load<GameObject>("OriangVFX/SM_FX_Oriang_JackSlowRing");
            _prefabGroundPreviewRing = Resources.Load<GameObject>("OriangVFX/SM_FX_Oriang_GroundPreviewRing");

            _shToonChar       = Shader.Find("KALYEAH/ToonCharacterURP");
            _shUrpLit         = Shader.Find("Universal Render Pipeline/Lit");
            _shChalkStroke    = Shader.Find("KALYEAH/NardaChalkStrokeURP");
            _shMistAura       = Shader.Find("KALYEAH/JumongNaturalMistAuraURP");
            _shCelVfx         = Shader.Find("KALYEAH/NardaCelVFXURP");
            _shFluffyCloud    = Shader.Find("KALYEAH/NardaV5FluffyCloudURP");
            _shParticlesUnlit = Shader.Find("Universal Render Pipeline/Particles/Unlit");
            _shSpritesDefault = Shader.Find("Sprites/Default");
            _shUnlitFallback  = Shader.Find("Universal Render Pipeline/Unlit") ?? _shSpritesDefault;

            _matJackStar = CreateToonSolidMat(
                "MAT_Prop_JackStar_Live",
                baseCol: ColGoldBrass,
                shadowTint: new Color(0.56f, 0.36f, 0.14f, 1f),
                rimCol: ColGoldCream,
                emissionCol: new Color(0.20f, 0.12f, 0.02f, 1f),
                metallic: 0.80f,
                smoothness: 0.84f,
                specStrength: 1.40f,
                rimStrength: 0.82f,
                outlineWidth: 0.0011f,
                outlineCol: new Color(0.28f, 0.16f, 0.04f, 1f));

            _matJackStarSilver = CreateToonSolidMat(
                "MAT_Prop_JackStarSilver_Live",
                baseCol: ColJackSilver,
                shadowTint: new Color(0.42f, 0.46f, 0.54f, 1f),
                rimCol: Color.white,
                emissionCol: new Color(0.10f, 0.11f, 0.14f, 1f),
                metallic: 0.86f,
                smoothness: 0.88f,
                specStrength: 1.50f,
                rimStrength: 0.88f,
                outlineWidth: 0.0011f,
                outlineCol: new Color(0.20f, 0.22f, 0.28f, 1f));

            _matJackStarPink = CreateToonSolidMat(
                "MAT_Prop_JackStarPink_Live",
                baseCol: ColJackPink,
                shadowTint: new Color(0.50f, 0.10f, 0.24f, 1f),
                rimCol: ColGoldCream,
                emissionCol: new Color(0.18f, 0.04f, 0.09f, 1f),
                metallic: 0.52f,
                smoothness: 0.82f,
                specStrength: 1.32f,
                rimStrength: 0.78f,
                outlineWidth: 0.0011f,
                outlineCol: new Color(0.30f, 0.06f, 0.16f, 1f));

            _matJackStarAmethyst = CreateToonSolidMat(
                "MAT_Prop_JackStarAmethyst_Live",
                baseCol: ColAmethystMid,
                shadowTint: new Color(0.28f, 0.10f, 0.46f, 1f),
                rimCol: ColLavenderMist,
                emissionCol: new Color(0.14f, 0.05f, 0.22f, 1f),
                metallic: 0.58f,
                smoothness: 0.82f,
                specStrength: 1.32f,
                rimStrength: 0.80f,
                outlineWidth: 0.0011f,
                outlineCol: new Color(0.20f, 0.06f, 0.34f, 1f));

            // SM_Prop_JackBall carries baked marbled coral-magenta & sunlit-gold swirl in vertex colors (Col)!
            _matJackBall = CreateJackBallSwirlMat("MAT_Prop_JackBall_Live");

            _matBaoOuter = CreateToonSolidMat(
                "MAT_Prop_BaoOuter_Live",
                baseCol: ColBaoOuter,
                shadowTint: new Color(0.14f, 0.08f, 0.05f, 1f),
                rimCol: new Color(0.68f, 0.45f, 0.24f, 1f),
                emissionCol: Color.black,
                metallic: 0f,
                smoothness: 0.36f,
                specStrength: 0.42f,
                rimStrength: 0.46f,
                outlineWidth: 0.0013f,
                outlineCol: new Color(0.10f, 0.05f, 0.03f, 1f));

            _matBaoInner = CreateToonSolidMat(
                "MAT_Prop_BaoInner_Live",
                baseCol: ColBaoInner,
                shadowTint: new Color(0.54f, 0.40f, 0.25f, 1f),
                rimCol: ColChalkCream,
                emissionCol: Color.black,
                metallic: 0f,
                smoothness: 0.44f,
                specStrength: 0.48f,
                rimStrength: 0.38f,
                outlineWidth: 0.0011f,
                outlineCol: new Color(0.28f, 0.18f, 0.09f, 1f));

            _matAbacaRope = CreateToonSolidMat(
                "MAT_Prop_AbacaRope_Live",
                baseCol: ColAbacaRope,
                shadowTint: new Color(0.46f, 0.34f, 0.19f, 1f),
                rimCol: ColGoldCream,
                emissionCol: Color.black,
                metallic: 0f,
                smoothness: 0.18f,
                specStrength: 0.22f,
                rimStrength: 0.36f,
                outlineWidth: 0.0010f,
                outlineCol: new Color(0.26f, 0.18f, 0.09f, 1f));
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
        // MATERIAL BUILDERS (1:1 ORIANG PALETTE & ORGANIC URP SHADERS)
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
            if (m.HasProperty("_ShadowStrength")) m.SetFloat("_ShadowStrength", 0.44f);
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

        private static Material CreateJackBallSwirlMat(string matName)
        {
            if (_shCelVfx != null)
            {
                // Multiplies baked coral-magenta & sunlit-gold marbled swirl vertex colors (Col) with glossy 3-stop rubber Fresnel!
                var m = new Material(_shCelVfx) { name = matName };
                m.SetFloat("_ShaderMode", 0f);
                m.SetColor("_Color", new Color(0.95f, 0.92f, 0.94f, 1f));
                m.SetColor("_MidColor", new Color(1.06f, 1.04f, 1.02f, 1f));
                m.SetColor("_RimColor", new Color(1.18f, 1.14f, 1.05f, 1f));
                m.SetFloat("_Intensity", 1.12f);
                m.SetFloat("_MidIntensity", 1.24f);
                m.SetFloat("_RimIntensity", 1.55f);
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
                matName, ColBallCoral, new Color(0.55f, 0.14f, 0.28f, 1f), ColGoldCream,
                new Color(0.18f, 0.04f, 0.08f, 1f), 0f, 0.86f, 1.15f, 0.72f, 0.0010f, new Color(0.32f, 0.06f, 0.14f, 1f));
        }

        /// <summary>
        /// Colorful vertex-colored metallic jackstone material (brass gold, amethyst-violet, coral-rose, silver!).
        /// Uses NardaCelVFXURP Mode 0 (reads vertex Color `Col`, ZWrite On, glossy metallic Fresnel rim + smooth _Alpha fade!)
        /// with fallback to URP Particles/Unlit & Sprites/Default so vertex colors always pop vividly on sunlit concrete.
        /// </summary>
        public static Material CreateVertexColorJackMat(string matName, float alpha = 1.0f)
        {
            EnsureLoaded();
            if (_shCelVfx != null)
            {
                var m = new Material(_shCelVfx) { name = matName };
                m.SetFloat("_ShaderMode", 0f);
                m.SetColor("_Color", new Color(0.95f, 0.93f, 0.92f, 1f));
                m.SetColor("_MidColor", new Color(1.06f, 1.04f, 1.02f, 1f));
                m.SetColor("_RimColor", new Color(1.18f, 1.15f, 1.06f, 1f));
                m.SetFloat("_Intensity", 1.15f);
                m.SetFloat("_MidIntensity", 1.32f);
                m.SetFloat("_RimIntensity", 1.72f);
                m.SetFloat("_MidPos", 0.48f);
                m.SetFloat("_FresnelPower", 1.10f);
                m.SetFloat("_Alpha", alpha);
                m.SetFloat("_Cull", 2f);
                m.SetFloat("_ZWrite", 1f);
                m.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
                m.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
                return m;
            }
            if (_shParticlesUnlit != null)
            {
                var p = new Material(_shParticlesUnlit) { name = matName };
                if (p.HasProperty("_Surface")) p.SetFloat("_Surface", 0f);
                if (p.HasProperty("_Blend")) p.SetFloat("_Blend", 0f);
                if (p.HasProperty("_SrcBlend")) p.SetFloat("_SrcBlend", (float)BlendMode.One);
                if (p.HasProperty("_DstBlend")) p.SetFloat("_DstBlend", (float)BlendMode.Zero);
                if (p.HasProperty("_ZWrite")) p.SetFloat("_ZWrite", 1f);
                if (p.HasProperty("_Cull")) p.SetFloat("_Cull", 2f);
                if (p.HasProperty("_BaseColor")) p.SetColor("_BaseColor", new Color(1f, 1f, 1f, alpha));
                if (p.HasProperty("_Color")) p.SetColor("_Color", new Color(1f, 1f, 1f, alpha));
                p.DisableKeyword("_SURFACE_TYPE_TRANSPARENT");
                p.renderQueue = (int)RenderQueue.Geometry;
                return p;
            }
            var sp = new Material(_shSpritesDefault ?? _shUnlitFallback) { name = matName };
            if (sp.HasProperty("_Color")) sp.SetColor("_Color", new Color(1f, 1f, 1f, alpha));
            if (sp.HasProperty("_BaseColor")) sp.SetColor("_BaseColor", new Color(1f, 1f, 1f, alpha));
            return sp;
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
            if (m.HasProperty("_DustScale"))  m.SetFloat("_DustScale", 20f);
            if (m.HasProperty("_BaseColor"))  m.SetColor("_BaseColor", new Color(chalkCore.r, chalkCore.g, chalkCore.b, alpha));
            return m;
        }

        public static Material CreateDustMistVeilMat(
            string matName, Color innerCol, Color outerCol, float strength, float alpha, bool hollowCenter = false)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 1f); // Mode 1: Swirling radial ground dust mist
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", innerCol);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", outerCol);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 4.2f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", 0.55f);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", hollowCenter ? 1f : 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(innerCol.r, innerCol.g, innerCol.b, alpha));
            return m;
        }

        /// <summary>
        /// Per-instance metallic jackstone material supporting smooth glint pulsing & clean _Alpha dissolve
        /// for the 8 dynamic animated tumbling/bouncing SM_Prop_JackStar pieces on scatter impact!
        /// </summary>
        public static Material CreateDynamicJackStarMat(string matName, Color baseTint, Color rimTint, float alpha = 1.0f)
        {
            EnsureLoaded();
            if (_shCelVfx != null)
            {
                var m = new Material(_shCelVfx) { name = matName };
                m.SetFloat("_ShaderMode", 0f);
                m.SetColor("_Color", baseTint * 0.86f);
                m.SetColor("_MidColor", baseTint * 1.08f);
                m.SetColor("_RimColor", rimTint);
                m.SetFloat("_Intensity", 1.10f);
                m.SetFloat("_MidIntensity", 1.26f);
                m.SetFloat("_RimIntensity", 1.55f);
                m.SetFloat("_MidPos", 0.46f);
                m.SetFloat("_FresnelPower", 1.12f);
                m.SetFloat("_Alpha", alpha);
                m.SetFloat("_Cull", 2f);
                m.SetFloat("_ZWrite", 1f);
                m.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
                m.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
                return m;
            }
            return CreateVertexColorJackMat(matName, alpha);
        }

        /// <summary>
        /// Cached lightweight unit radial disc mesh (16 segments, UV [0..1]) used by Kadang-Kadang's
        /// per-"TOK!" dust ring puffs (zero per-step mesh allocations!).
        /// </summary>
        internal static Mesh GetOrCreateDustRingMesh()
        {
            if (_cachedDustRingMesh != null) return _cachedDustRingMesh;
            const int seg = 16;
            var mesh = new Mesh { name = "ME_Oriang_KadangStepDustDisc" };
            var verts = new Vector3[seg + 1];
            var norms = new Vector3[seg + 1];
            var uvs   = new Vector2[seg + 1];
            var tris  = new int[seg * 3];

            verts[0] = Vector3.zero;
            norms[0] = Vector3.up;
            uvs[0]   = new Vector2(0.5f, 0.5f);
            for (int i = 0; i < seg; i++)
            {
                float a = (i / (float)seg) * Mathf.PI * 2f;
                float c = Mathf.Cos(a);
                float s = Mathf.Sin(a);
                verts[i + 1] = new Vector3(c * 0.5f, 0f, s * 0.5f);
                norms[i + 1] = Vector3.up;
                uvs[i + 1]   = new Vector2(0.5f + c * 0.49f, 0.5f + s * 0.49f);
                tris[i * 3 + 0] = 0;
                tris[i * 3 + 1] = ((i + 1) % seg) + 1;
                tris[i * 3 + 2] = i + 1;
            }
            mesh.vertices = verts;
            mesh.normals  = norms;
            mesh.uv       = uvs;
            mesh.triangles = tris;
            mesh.RecalculateBounds();
            _cachedDustRingMesh = mesh;
            return mesh;
        }

        public static Material CreateStepDustPuffMat(string matName, Color lowCol, Color topCol, float strength, float alpha)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 4f); // Mode 4: Wispy 3D-noise-eroded Manila dust puff
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", lowCol);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", topCol);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 4.8f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", 0.95f);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(topCol.r, topCol.g, topCol.b, alpha));
            return m;
        }

        public static Material CreateFlowRibbonMat(string matName, Color edgeCol, Color coreCol, float strength, float alpha, float driftSpeed = 1.40f)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 3f); // Mode 3: Silky U/V tapered flowing wind ribbon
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

        public static Material CreateGhostBaoMat(string matName, float alpha = 0.78f)
        {
            EnsureLoaded();
            var m = new Material(_shCelVfx ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_ShaderMode"))   m.SetFloat("_ShaderMode", 0f);
            if (m.HasProperty("_Color"))        m.SetColor("_Color", ColLupaTerra);
            if (m.HasProperty("_MidColor"))     m.SetColor("_MidColor", ColAmberOchre);
            if (m.HasProperty("_RimColor"))     m.SetColor("_RimColor", ColGoldCream);
            if (m.HasProperty("_Intensity"))    m.SetFloat("_Intensity", 1.18f);
            if (m.HasProperty("_MidIntensity")) m.SetFloat("_MidIntensity", 1.48f);
            if (m.HasProperty("_RimIntensity")) m.SetFloat("_RimIntensity", 2.05f);
            if (m.HasProperty("_MidPos"))       m.SetFloat("_MidPos", 0.46f);
            if (m.HasProperty("_FresnelPower")) m.SetFloat("_FresnelPower", 1.15f);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_Cull"))         m.SetFloat("_Cull", 0f);
            if (m.HasProperty("_ZWrite"))       m.SetFloat("_ZWrite", 0f);
            if (m.HasProperty("_SrcBlend"))     m.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
            if (m.HasProperty("_DstBlend"))     m.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(ColAmberOchre.r, ColAmberOchre.g, ColAmberOchre.b, alpha));
            return m;
        }

        public static Material CreateLangitCloudCushionMat(string matName, float strength = 1.08f, float alpha = 0.84f)
        {
            EnsureLoaded();
            var m = new Material(_shFluffyCloud ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_LeftMintColor"))   m.SetColor("_LeftMintColor", ColAmethystMid);
            if (m.HasProperty("_MidSeafoamColor")) m.SetColor("_MidSeafoamColor", ColLavenderSoft);
            if (m.HasProperty("_CrownCreamColor")) m.SetColor("_CrownCreamColor", ColGoldCream);
            if (m.HasProperty("_RightGoldColor"))  m.SetColor("_RightGoldColor", ColChalkCream);
            if (m.HasProperty("_ShadowTint"))      m.SetColor("_ShadowTint", ColAmethystDeep);
            if (m.HasProperty("_Strength"))        m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))           m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_FeatherPow"))      m.SetFloat("_FeatherPow", 1.44f);
            if (m.HasProperty("_ScrollSpeed"))     m.SetFloat("_ScrollSpeed", 0.58f);
            if (m.HasProperty("_PulseAmp"))        m.SetFloat("_PulseAmp", 0.016f);
            if (m.HasProperty("_GradBias"))        m.SetFloat("_GradBias", 0.05f);
            if (m.HasProperty("_IsWindow"))        m.SetFloat("_IsWindow", 0f);
            if (m.HasProperty("_BaseColor"))       m.SetColor("_BaseColor", new Color(ColLavenderSoft.r, ColLavenderSoft.g, ColLavenderSoft.b, alpha));
            return m;
        }

        public static Material CreateArcPreviewLineMat()
        {
            EnsureLoaded();
            var m = new Material(_shSpritesDefault ?? _shUnlitFallback) { name = "MAT_Oriang_ArcPreviewLine" };
            if (m.HasProperty("_Color")) m.SetColor("_Color", Color.white);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", Color.white);
            return m;
        }

        // =====================================================================
        // HERO PROPS: SM_Prop_JackStar, SM_Prop_JackBall, SM_Prop_KadangShell
        // =====================================================================

        /// <summary>
        /// Spawns authentic Filipino 6-pronged metallic jackstone star (SM_Prop_JackStar.fbx, ~8.5cm span).
        /// colorVariant: 0 = Brass Gold (default), 1 = Gleaming Silver, 2 = Painted Cherry-Pink, 3 = Amethyst.
        /// </summary>
        public static GameObject SpawnJackStar(Transform parent, int colorVariant = 0)
        {
            EnsureLoaded();
            Material chosenMat = _matJackStar;
            int v = ((colorVariant % 4) + 4) % 4;
            if (v == 1 && _matJackStarSilver != null) chosenMat = _matJackStarSilver;
            else if (v == 2 && _matJackStarPink != null) chosenMat = _matJackStarPink;
            else if (v == 3 && _matJackStarAmethyst != null) chosenMat = _matJackStarAmethyst;

            if (_prefabJackStar != null)
            {
                var star = InstantiateWrapped("PROP_Oriang_JackStar", _prefabJackStar, parent);
                ApplyNamedSubmeshMaterials(star, new[]
                {
                    ("JackStar", chosenMat),
                }, castShadows: true);
                return star;
            }
            var fb = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            UnityEngine.Object.Destroy(fb.GetComponent<Collider>());
            fb.name = "PROP_Oriang_JackStar_Fallback";
            fb.transform.SetParent(parent, false);
            fb.transform.localScale = Vector3.one * 0.06f;
            fb.GetComponent<Renderer>().sharedMaterial = chosenMat;
            return fb;
        }

        /// <summary>
        /// Spawns bouncy Filipino marbled rubber jackstone ball (SM_Prop_JackBall.fbx, ~6.8cm diameter).
        /// </summary>
        public static GameObject SpawnJackBall(Transform parent)
        {
            EnsureLoaded();
            if (_prefabJackBall != null)
            {
                var ball = InstantiateWrapped("PROP_Oriang_JackBall", _prefabJackBall, parent);
                ApplyNamedSubmeshMaterials(ball, new[]
                {
                    ("JackBall", _matJackBall),
                }, castShadows: false);
                return ball;
            }
            var fb = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            UnityEngine.Object.Destroy(fb.GetComponent<Collider>());
            fb.name = "PROP_Oriang_JackBall_Fallback";
            fb.transform.SetParent(parent, false);
            fb.transform.localScale = Vector3.one * 0.068f;
            fb.GetComponent<Renderer>().sharedMaterial = _matJackBall;
            return fb;
        }

        /// <summary>
        /// Spawns authentic Filipino Kadang-Kadang halved coconut shell stilt (SM_Prop_KadangShell.fbx):
        ///   - BaoOuter  = warm dark roasted espresso-brown outer coconut husk
        ///   - BaoInner  = warm creamy-tan smooth sanded inner wall & rim
        ///   - AbacaRope = braided 3-ply abaca hemp toe-rope loop & collar
        /// Local origin (0,0,0) = shell rim center; dome & rope rise +Y; hollow cup opens -Y.
        /// </summary>
        public static GameObject SpawnKadangShell(Transform parent)
        {
            EnsureLoaded();
            if (_prefabKadangShell != null)
            {
                var shell = InstantiateWrapped("PROP_Oriang_KadangShell", _prefabKadangShell, parent);
                ApplyNamedSubmeshMaterials(shell, new[]
                {
                    ("BaoOuter",  _matBaoOuter),
                    ("BaoInner",  _matBaoInner),
                    ("AbacaRope", _matAbacaRope),
                }, castShadows: true);
                return shell;
            }
            var fb = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            UnityEngine.Object.Destroy(fb.GetComponent<Collider>());
            fb.name = "PROP_Oriang_KadangShell_Fallback";
            fb.transform.SetParent(parent, false);
            fb.transform.localScale = new Vector3(0.135f, 0.07f, 0.135f);
            fb.GetComponent<Renderer>().sharedMaterial = _matBaoOuter;
            return fb;
        }

        // =====================================================================
        // ORGANIC YARD-GAME & LANGIT-LUPA VFX SPAWNERS
        // =====================================================================

        /// <summary>
        /// Skill 1 Jackstone Scatter Field (AAA Balanced Clarity + Live Dynamic Prop Scatter!):
        /// Scales clean negative-space SM_FX_Oriang_JackstoneField to `radius` (default 4.0m) AND spawns
        /// 8 live animated tumbling/bouncing SM_Prop_JackStar pieces (silver, brass gold, cherry-pink, amethyst)
        /// + a double-bouncing SM_Prop_JackBall that physically arc outward and clatter-settle onto concrete!
        /// </summary>
        public static GameObject SpawnJackstoneField(Vector3 pos, float radius = 4.0f, float duration = 6.0f)
        {
            EnsureLoaded();
            float clampedRadius = Mathf.Max(1.0f, radius);
            float dur = Mathf.Max(1.0f, duration);

            var root = new GameObject("FX_Oriang_JackstoneField_Live");
            root.transform.position = pos + Vector3.up * 0.015f;
            root.transform.rotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);

            var matJacks      = CreateVertexColorJackMat("MAT_FX_Oriang_FieldJacks_Live", alpha: 1.0f);
            var matChalkOuter = CreatePowderyChalkMat("MAT_FX_Oriang_FieldChalkOuter_Live", ColAmethystMid, ColAmethystDeep, strength: 1.38f, alpha: 0.90f);
            // Hollow-center low-alpha perimeter mist -> preserves 60%+ crystal-clear concrete negative space!
            var matDustMist   = CreateDustMistVeilMat("MAT_FX_Oriang_FieldDustMist_Live", ColGoldAmber, ColAmethystMid, strength: 1.08f, alpha: 0.20f, hollowCenter: true);
            var matChalkInner = CreatePowderyChalkMat("MAT_FX_Oriang_FieldChalkInner_Live", ColGoldCream, ColGoldAmber, strength: 1.38f, alpha: 0.86f);

            GameObject fieldGo = null;
            if (_prefabJackstoneField != null)
            {
                fieldGo = InstantiateWrapped("FX_JackstoneFieldMesh", _prefabJackstoneField, root.transform);
                ApplyNamedSubmeshMaterials(fieldGo, new[]
                {
                    ("JackStarVCol",       matJacks),
                    ("ChalkLavenderGold",  matChalkOuter),
                    ("GoldenDustMist",     matDustMist),
                    ("ChalkCreamLavender", matChalkInner),
                }, castShadows: false);
            }

            // 8 live dynamic animated tumbling/bouncing SM_Prop_JackStar hero pieces in authentic Filipino sari-sari colors!
            var dynMatSilver   = CreateDynamicJackStarMat("MAT_FX_DynJack_Silver",   ColJackSilver,  Color.white,     1.0f);
            var dynMatGold     = CreateDynamicJackStarMat("MAT_FX_DynJack_Gold",     ColGoldBrass,   ColGoldCream,    1.0f);
            var dynMatPink     = CreateDynamicJackStarMat("MAT_FX_DynJack_Pink",     ColJackPink,    ColGoldCream,    1.0f);
            var dynMatAmethyst = CreateDynamicJackStarMat("MAT_FX_DynJack_Amethyst", ColAmethystMid, ColLavenderMist, 1.0f);
            var dynMats = new[] { dynMatSilver, dynMatGold, dynMatPink, dynMatAmethyst };

            const int dynCount = 8;
            var dynStars = new Transform[dynCount];
            if (_prefabJackStar != null)
            {
                for (int i = 0; i < dynCount; i++)
                {
                    var st = InstantiateWrapped($"FX_DynJackStar_{i:00}", _prefabJackStar, root.transform);
                    ApplyNamedSubmeshMaterials(st, new[] { ("JackStar", dynMats[i % dynMats.Length]) }, castShadows: false);
                    dynStars[i] = st.transform;
                }
            }

            // Rebounding impact SM_Prop_JackBall that pops twice on concrete then cleanly dissolves!
            Transform bounceBallTr = null;
            Material bounceBallMat = null;
            if (_prefabJackBall != null)
            {
                bounceBallMat = CreateJackBallSwirlMat("MAT_FX_ImpactJackBall_Live");
                if (bounceBallMat.HasProperty("_SrcBlend")) bounceBallMat.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
                if (bounceBallMat.HasProperty("_DstBlend")) bounceBallMat.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
                var bGo = InstantiateWrapped("FX_ImpactJackBall", _prefabJackBall, root.transform);
                ApplyNamedSubmeshMaterials(bGo, new[] { ("JackBall", bounceBallMat) }, castShadows: false);
                bounceBallTr = bGo.transform;
            }

            var lGo = new GameObject("LGT_Oriang_JackstoneField");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.72f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = Color.Lerp(ColLavenderSoft, ColGoldAmber, 0.45f);
            lgt.range = clampedRadius * 1.25f;
            lgt.intensity = 1.15f;

            float xzScale = clampedRadius / NATIVE_FIELD_RADIUS; // 4.0 / 2.0 = 2.0x!
            float yScale  = Mathf.Lerp(1.0f, xzScale, 0.55f);    // Keeps 3D jacks chunky & TPS-readable!

            var runner = root.AddComponent<OriangJackstoneFieldRunner>();
            runner.Init(
                fieldGo != null ? fieldGo.transform : null,
                new[] { matJacks, matChalkOuter, matDustMist, matChalkInner },
                dynStars,
                dynMats,
                bounceBallTr,
                bounceBallMat,
                lgt,
                clampedRadius,
                dur,
                xzScale,
                yScale,
                peakLight: 1.15f);
            return root;
        }

        /// <summary>
        /// Skill 2 Coconut Stilt Echo (Kadang-Kadang — Authentic Heel-to-Toe Bao Rocking Walk!):
        /// Spawns clean ground footprint stamps + 2 live ghostly SM_Prop_KadangShell stilts visibly rocking
        /// heel-to-toe (+/-14 deg pitch rock + crisp 0.09m step-lift + subtle expanding dust-ring puff synced
        /// to every hollow wooden 3D "TOK-TOK!" beat!).
        /// </summary>
        public static GameObject SpawnKadangClopEcho(Vector3 pos, Vector3 forward, float duration = 4.0f)
        {
            EnsureLoaded();
            float dur = Mathf.Max(0.8f, duration);

            Vector3 flatFwd = new Vector3(forward.x, 0f, forward.z);
            if (flatFwd.sqrMagnitude < 1e-4f) flatFwd = Vector3.forward;
            flatFwd.Normalize();

            var root = new GameObject("FX_Oriang_KadangClopEcho_Live");
            root.transform.position = pos + Vector3.up * 0.015f;
            root.transform.rotation = Quaternion.LookRotation(flatFwd, Vector3.up);

            var matGhostBao   = CreateGhostBaoMat("MAT_FX_Oriang_GhostBao_Live", alpha: 0.80f);
            var matChalkAmber = CreatePowderyChalkMat("MAT_FX_Oriang_EchoAmber_Live", ColGoldAmber, ColLupaTerra, strength: 1.40f, alpha: 0.90f);
            var matChalkCream = CreatePowderyChalkMat("MAT_FX_Oriang_EchoCream_Live", ColChalkCream, ColAmberOchre, strength: 1.38f, alpha: 0.88f);
            var matStepDust   = CreateStepDustPuffMat("MAT_FX_Oriang_EchoDust_Live", ColAmberOchre, ColChalkCream, strength: 1.16f, alpha: 0.38f);

            GameObject echoGo = null;
            if (_prefabKadangClopEcho != null)
            {
                echoGo = InstantiateWrapped("FX_KadangClopEchoMesh", _prefabKadangClopEcho, root.transform);
                ApplyNamedSubmeshMaterials(echoGo, new[]
                {
                    ("GhostBaoPrint",   matGhostBao),
                    ("ChalkAmberOchre", matChalkAmber),
                    ("ChalkCreamOchre", matChalkCream),
                    ("StepDustPuff",    matStepDust),
                }, castShadows: false);
            }

            // Two alternating animated ghostly coconut shells rocking heel-to-toe in stride!
            GameObject ghostL = null;
            GameObject ghostR = null;
            if (_prefabKadangShell != null)
            {
                ghostL = InstantiateWrapped("FX_KadangGhostShell_L", _prefabKadangShell, root.transform);
                ghostL.transform.localPosition = new Vector3(-0.24f, 0.015f, -0.06f);
                ghostL.transform.localRotation = Quaternion.Euler(0f, 10f, 0f);
                ghostL.transform.localScale = Vector3.one * 1.18f;
                ApplyNamedSubmeshMaterials(ghostL, new[] { ("", matGhostBao) }, castShadows: false);

                ghostR = InstantiateWrapped("FX_KadangGhostShell_R", _prefabKadangShell, root.transform);
                ghostR.transform.localPosition = new Vector3(0.24f, 0.015f, 0.12f);
                ghostR.transform.localRotation = Quaternion.Euler(0f, -8f, 0f);
                ghostR.transform.localScale = Vector3.one * 1.18f;
                ApplyNamedSubmeshMaterials(ghostR, new[] { ("", matGhostBao) }, castShadows: false);
            }

            // 2-slot pooled subtle courtyard dust-ring puffs triggered cleanly at each left/right "TOK!" impact!
            Mesh dustRingMesh = GetOrCreateDustRingMesh();
            var stepRingTrs = new Transform[2];
            var stepRingMats = new Material[2];
            for (int i = 0; i < 2; i++)
            {
                var rGo = new GameObject($"FX_KadangTokDustRing_{i}");
                rGo.transform.SetParent(root.transform, false);
                rGo.transform.localPosition = new Vector3(i == 0 ? -0.24f : 0.24f, 0.018f, 0.08f);
                rGo.transform.localScale = Vector3.one * 0.20f;
                var mf = rGo.AddComponent<MeshFilter>();
                mf.sharedMesh = dustRingMesh;
                var mr = rGo.AddComponent<MeshRenderer>();
                var dMat = CreateDustMistVeilMat($"MAT_FX_KadangTokDust_{i}", ColDustWarm, ColAmberOchre, strength: 1.24f, alpha: 0.48f, hollowCenter: true);
                mr.sharedMaterial = dMat;
                mr.shadowCastingMode = ShadowCastingMode.Off;
                mr.receiveShadows = false;
                stepRingTrs[i] = rGo.transform;
                stepRingMats[i] = dMat;
            }

            var lGo = new GameObject("LGT_Oriang_KadangEcho");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.55f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColAmberOchre;
            lgt.range = 4.2f;
            lgt.intensity = 1.65f;

            // 3D spatial AudioSource so hollow wooden "TOK-TOK!" clop footsteps radiate organically in world space!
            var src3D = root.AddComponent<AudioSource>();
            src3D.spatialBlend = 1.0f;
            src3D.rolloffMode = AudioRolloffMode.Linear;
            src3D.minDistance = 2.5f;
            src3D.maxDistance = 30.0f;
            src3D.playOnAwake = false;
            src3D.volume = 0.92f;

            var runner = root.AddComponent<OriangKadangEchoRunner>();
            runner.Init(
                echoGo != null ? echoGo.transform : null,
                ghostL != null ? ghostL.transform : null,
                ghostR != null ? ghostR.transform : null,
                stepRingTrs,
                stepRingMats,
                new[] { matGhostBao, matChalkAmber, matChalkCream, matStepDust },
                matChalkAmber,
                matChalkCream,
                lgt,
                src3D,
                flatFwd,
                dur,
                peakLight: 1.65f);
            return root;
        }

        /// <summary>
        /// Ultimate Langit-Lupa Cloud Pillar (AAA 3-Phase Clarity — Anticipation -> Buoyant Lift -> Ribbon Dissolve!):
        /// Crisp golden-lavender anticipation ring -> unified sculpted buoyant Langit cloud cushion ->
        /// 3 calligraphic breeze ribbons dissolving fast-in / slow-out without blowing out sunlit concrete!
        /// </summary>
        public static GameObject SpawnLangitCloudPillar(Vector3 pos, float duration = 2.6f)
        {
            EnsureLoaded();
            float dur = Mathf.Max(0.8f, duration);

            var root = new GameObject("FX_Oriang_LangitCloudPillar_Live");
            root.transform.position = pos + Vector3.up * 0.015f;

            var matLupa    = CreatePowderyChalkMat("MAT_FX_Oriang_LupaRing_Live", ColGoldAmber, ColLupaTerra, strength: 1.38f, alpha: 0.94f);
            var matCloud   = CreateLangitCloudCushionMat("MAT_FX_Oriang_LangitCloud_Live", strength: 1.08f, alpha: 0.84f);
            var matRibLav  = CreateFlowRibbonMat("MAT_FX_Oriang_LangitRibLav_Live", ColAmethystDeep, ColLavenderSoft, strength: 1.36f, alpha: 0.82f, driftSpeed: 1.25f);
            var matRibGold = CreateFlowRibbonMat("MAT_FX_Oriang_LangitRibGold_Live", ColAmberOchre, ColGoldCream, strength: 1.42f, alpha: 0.84f, driftSpeed: 1.42f);

            GameObject pillarGo = null;
            if (_prefabLangitCloudPillar != null)
            {
                pillarGo = InstantiateWrapped("FX_LangitCloudPillarMesh", _prefabLangitCloudPillar, root.transform);
                ApplyNamedSubmeshMaterials(pillarGo, new[]
                {
                    ("ChalkLupa",      matLupa),
                    ("LangitCloud",    matCloud),
                    ("RibbonLavender", matRibLav),
                    ("RibbonGold",     matRibGold),
                }, castShadows: false);
            }

            // Crisp golden-lavender anticipation telegraph ring (snaps fast 0.00..0.38s before cloud peaks!)
            Transform antiRingTr = null;
            Material antiMatOuter = null;
            Material antiMatInner = null;
            if (_prefabGroundPreviewRing != null)
            {
                var antiGo = InstantiateWrapped("FX_LangitAnticipationRing", _prefabGroundPreviewRing, root.transform);
                antiGo.transform.localPosition = new Vector3(0f, 0.010f, 0f);
                antiMatOuter = CreatePowderyChalkMat("MAT_FX_Oriang_LangitAntiOuter", ColGoldCream, ColGoldAmber, strength: 1.50f, alpha: 0.90f);
                antiMatInner = CreatePowderyChalkMat("MAT_FX_Oriang_LangitAntiInner", ColLavenderMist, ColAmethystMid, strength: 1.46f, alpha: 0.84f);
                ApplyNamedSubmeshMaterials(antiGo, new[]
                {
                    ("ChalkLavenderGold",  antiMatOuter),
                    ("ChalkCreamLavender", antiMatInner),
                }, castShadows: false);
                antiRingTr = antiGo.transform;
            }

            var lGo = new GameObject("LGT_Oriang_LangitSunlight");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 1.15f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColGoldCream;
            lgt.range = 6.2f;
            lgt.intensity = 2.10f;

            var runner = root.AddComponent<OriangLangitPillarRunner>();
            runner.Init(
                pillarGo != null ? pillarGo.transform : null,
                antiRingTr,
                matLupa,
                matCloud,
                matRibLav,
                matRibGold,
                antiMatOuter,
                antiMatInner,
                lgt,
                dur,
                peakLight: 2.10f);
            return root;
        }

        /// <summary>
        /// Attaches or refreshes OriangJackSlowHandle orbiting SM_FX_Oriang_JackSlowRing around a slowed enemy's ankles!
        /// </summary>
        public static OriangJackSlowHandle ApplyJackSlowFX(BlendTargetBot bot, float duration = 1.0f)
        {
            if (bot == null || !bot.IsAlive) return null;
            EnsureLoaded();
            var handle = bot.GetComponent<OriangJackSlowHandle>();
            if (handle != null)
            {
                handle.Refresh(duration);
                return handle;
            }
            handle = bot.gameObject.AddComponent<OriangJackSlowHandle>();
            handle.Initialize(bot, duration, _prefabJackSlowRing);
            return handle;
        }

        public static void ClearJackSlowFX(BlendTargetBot bot)
        {
            if (bot == null) return;
            var handle = bot.GetComponent<OriangJackSlowHandle>();
            if (handle != null) UnityEngine.Object.Destroy(handle);
        }

        /// <summary>
        /// Clean grounded yard-game chalk placement reticle using SM_FX_Oriang_GroundPreviewRing (native 1.0m radius)
        /// scaled directly to `radius` metres (4.0m amethyst-gold for Jackstone Scatter; 1.45m amber-ochre for Kadang Echo!).
        /// </summary>
        public static GameObject SpawnGroundPreviewRing(Transform parent, float radius, bool isAmber)
        {
            EnsureLoaded();
            float r = Mathf.Max(0.4f, radius);
            var ring = InstantiateWrapped(
                isAmber ? "FX_Oriang_PreviewRing_Amber" : "FX_Oriang_PreviewRing_Amethyst",
                _prefabGroundPreviewRing,
                parent);
            float xzScale = r / NATIVE_PREVIEW_RADIUS;
            ring.transform.localScale = new Vector3(xzScale, 1.0f, xzScale);

            Color outerCore = isAmber ? ColGoldAmber : ColAmethystMid;
            Color outerEdge = isAmber ? ColLupaTerra : ColAmethystDeep;
            Color innerCore = isAmber ? ColChalkCream : ColGoldCream;
            Color innerEdge = isAmber ? ColAmberOchre : ColGoldAmber;

            var matOuter = CreatePowderyChalkMat("MAT_FX_Oriang_PreviewOuter", outerCore, outerEdge, strength: 1.54f, alpha: 0.94f);
            var matInner = CreatePowderyChalkMat("MAT_FX_Oriang_PreviewInner", innerCore, innerEdge, strength: 1.58f, alpha: 0.92f);

            ApplyNamedSubmeshMaterials(ring, new[]
            {
                ("ChalkLavenderGold",  matOuter),
                ("ChalkCreamLavender", matInner),
            }, castShadows: false);

            var handle = ring.AddComponent<OriangPreviewRingHandle>();
            handle.Init(matOuter, matInner, isAmber);
            return ring;
        }

        internal static void ApplyJackSlowSubmeshMaterials(GameObject ringGo, Material matChalk, Material matTrail, Material matJacks)
        {
            ApplyNamedSubmeshMaterials(ringGo, new[]
            {
                ("ChalkLavenderGold", matChalk),
                ("RibbonGold",        matTrail),
                ("JackStarVCol",      matJacks),
            }, castShadows: false);
        }
    }

    // =========================================================================
    // LIVE FX COMPONENTS (JACKSTONE FIELD, KADANG ECHO, LANGIT PILLAR, SLOW RING, PREVIEW)
    // =========================================================================

    public class OriangJackstoneFieldRunner : MonoBehaviour
    {
        private struct DynStarState
        {
            public Transform tr;
            public Vector3 startXZ;
            public Vector3 targetXZ;
            public float scatterDur;
            public float peakH1;
            public float peakH2;
            public float baseScale;
            public float restY;
            public Vector3 spinVel;
            public Quaternion restRot;
            public bool settled;
        }

        private Transform _fieldTr;
        private Material[] _mats;
        private float[] _baseAlphas;
        private DynStarState[] _dynStars;
        private Material[] _dynMats;
        private Transform _bounceBallTr;
        private Material _bounceBallMat;
        private Light _light;
        private float _elapsed;
        private float _duration;
        private float _targetXZ;
        private float _targetY;
        private float _peakLight;

        public void Init(
            Transform fieldTr, Material[] mats,
            Transform[] dynStars, Material[] dynMats,
            Transform bounceBallTr, Material bounceBallMat,
            Light light, float fieldRadius, float duration, float targetXZ, float targetY, float peakLight)
        {
            _fieldTr = fieldTr;
            _mats = mats;
            _dynMats = dynMats;
            _bounceBallTr = bounceBallTr;
            _bounceBallMat = bounceBallMat;
            _light = light;
            _duration = Mathf.Max(0.8f, duration);
            _targetXZ = targetXZ;
            _targetY = targetY;
            _peakLight = peakLight;

            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                {
                    var m = _mats[i];
                    if (m != null && m.HasProperty("_Alpha")) _baseAlphas[i] = m.GetFloat("_Alpha");
                    else _baseAlphas[i] = 1.0f;
                }
            }
            if (_fieldTr != null)
                _fieldTr.localScale = new Vector3(_targetXZ * 0.34f, _targetY * 0.25f, _targetXZ * 0.34f);

            // Configure 8 physically tumbling/bouncing SM_Prop_JackStar scatter trajectories across the 4.0m field!
            if (dynStars != null && dynStars.Length > 0)
            {
                _dynStars = new DynStarState[dynStars.Length];
                const float goldenAngle = 2.39996323f;
                Quaternion tripodBase = Quaternion.Euler(45f, 35.264f, 0f);

                for (int i = 0; i < dynStars.Length; i++)
                {
                    float frac = (i + 0.45f) / dynStars.Length;
                    float ang = i * goldenAngle + UnityEngine.Random.Range(-0.24f, 0.24f);
                    float dist = Mathf.Lerp(0.62f, fieldRadius * 0.84f, Mathf.Sqrt(frac));
                    Vector3 dir = new Vector3(Mathf.Cos(ang), 0f, Mathf.Sin(ang));

                    float sc = Mathf.Lerp(2.15f, 2.65f, (i % 3) * 0.5f); // TPS-crisp ~18-22cm metallic jacks!
                    float restY = 0.028f * sc;
                    float yaw = UnityEngine.Random.Range(0f, 360f);
                    Quaternion restRot = Quaternion.Euler(
                        UnityEngine.Random.Range(-6f, 6f),
                        yaw,
                        UnityEngine.Random.Range(-6f, 6f)) * tripodBase;

                    _dynStars[i] = new DynStarState
                    {
                        tr = dynStars[i],
                        startXZ = dir * 0.14f,
                        targetXZ = dir * dist,
                        scatterDur = 0.38f + 0.032f * i,
                        peakH1 = 0.32f + 0.055f * (i % 4),
                        peakH2 = 0.095f + 0.022f * ((i + 1) % 3),
                        baseScale = sc,
                        restY = restY,
                        spinVel = new Vector3(
                            (i % 2 == 0 ? 1f : -1f) * (540f + i * 35f),
                            410f + i * 28f,
                            (i % 3 == 0 ? -1f : 1f) * (460f + i * 22f)),
                        restRot = restRot,
                        settled = false
                    };
                    if (dynStars[i] != null)
                    {
                        dynStars[i].localPosition = new Vector3(_dynStars[i].startXZ.x, 0.24f, _dynStars[i].startXZ.z);
                        dynStars[i].localScale = Vector3.one * (sc * 0.72f);
                    }
                }
            }
            if (_bounceBallTr != null)
            {
                _bounceBallTr.localPosition = new Vector3(0f, 0.18f, 0f);
                _bounceBallTr.localScale = Vector3.one * 1.45f;
            }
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

            // AAA 3-phase clarity: crisp 0.16s chalk-ring snap -> calm active zone -> smooth 0.62s fast-in/slow-out fade!
            float popT = Mathf.Clamp01(_elapsed / 0.16f);
            float popEase = 1f - Mathf.Pow(1f - popT, 3.0f);
            float overshoot = 1f + Mathf.Sin(popT * Mathf.PI) * 0.06f;

            float fadeWindow = Mathf.Min(0.62f, _duration * 0.35f);
            float fadeU = Mathf.Clamp01((_elapsed - (_duration - fadeWindow)) / Mathf.Max(0.05f, fadeWindow));
            float fadeOut = Mathf.Pow(1f - fadeU, 1.85f);
            float env = Mathf.Clamp01(popT / 0.38f) * fadeOut;

            if (_fieldTr != null)
            {
                float xz = Mathf.Lerp(_targetXZ * 0.34f, _targetXZ, popEase) * overshoot;
                float y  = Mathf.Lerp(_targetY * 0.25f, _targetY, popEase) * (0.35f + 0.65f * fadeOut);
                _fieldTr.localScale = new Vector3(xz, Mathf.Max(0.05f, y), xz);
            }

            // Animate 8 individual tumbling/bouncing SM_Prop_JackStar pieces arcing outward & settling onto concrete!
            if (_dynStars != null)
            {
                for (int i = 0; i < _dynStars.Length; i++)
                {
                    ref DynStarState st = ref _dynStars[i];
                    if (st.tr == null) continue;

                    float u = Mathf.Clamp01(_elapsed / st.scatterDur);
                    if (u < 1f)
                    {
                        float xzFrac;
                        float yPos;
                        if (u < 0.58f)
                        {
                            // Primary outward arc off impact!
                            float t1 = u / 0.58f;
                            xzFrac = Mathf.Lerp(0f, 0.74f, t1);
                            yPos = Mathf.Lerp(0.24f, st.restY, t1) + 4f * t1 * (1f - t1) * st.peakH1;
                        }
                        else if (u < 0.84f)
                        {
                            // Crisp secondary concrete clatter bounce!
                            float t2 = (u - 0.58f) / 0.26f;
                            xzFrac = Mathf.Lerp(0.74f, 0.94f, t2);
                            yPos = st.restY + 4f * t2 * (1f - t2) * st.peakH2;
                        }
                        else
                        {
                            // Micro-hop settle onto 3 tripod prongs!
                            float t3 = (u - 0.84f) / 0.16f;
                            xzFrac = Mathf.Lerp(0.94f, 1.0f, t3);
                            yPos = st.restY + 4f * t3 * (1f - t3) * 0.032f;
                        }

                        Vector3 xzPos = Vector3.Lerp(st.startXZ, st.targetXZ, xzFrac);
                        st.tr.localPosition = new Vector3(xzPos.x, yPos, xzPos.z);

                        // Fast mid-air tumble decelerating smoothly into grounded tripod rest pose!
                        float spinDamp = Mathf.Clamp01(1f - u * 0.85f);
                        st.tr.Rotate(st.spinVel * (dt * spinDamp), Space.Self);
                        if (u > 0.78f)
                        {
                            float settleT = (u - 0.78f) / 0.22f;
                            st.tr.localRotation = Quaternion.Slerp(st.tr.localRotation, st.restRot, settleT * 0.35f);
                        }
                        float scIn = Mathf.Lerp(0.72f, 1.0f, Mathf.Clamp01(u / 0.25f));
                        st.tr.localScale = Vector3.one * (st.baseScale * scIn);
                    }
                    else
                    {
                        if (!st.settled)
                        {
                            st.settled = true;
                            st.tr.localPosition = new Vector3(st.targetXZ.x, st.restY, st.targetXZ.z);
                            st.tr.localRotation = st.restRot;
                        }
                        float shrink = 0.25f + 0.75f * fadeOut;
                        st.tr.localScale = Vector3.one * (st.baseScale * shrink);
                    }
                }
            }

            // Rebounding impact SM_Prop_JackBall double-bounce -> crisp early dissolve (zero field clutter!)
            if (_bounceBallTr != null)
            {
                const float ballLife = 0.74f;
                if (_elapsed < ballLife)
                {
                    float bu = _elapsed / ballLife;
                    float by;
                    float sy = 1f;
                    if (bu < 0.45f)
                    {
                        float t1 = bu / 0.45f;
                        by = 0.048f + 4f * t1 * (1f - t1) * 0.62f;
                        sy = 1f + 0.16f * Mathf.Sin(t1 * Mathf.PI);
                    }
                    else if (bu < 0.78f)
                    {
                        float t2 = (bu - 0.45f) / 0.33f;
                        by = 0.048f + 4f * t2 * (1f - t2) * 0.24f;
                        sy = 1f - 0.16f * Mathf.Exp(-t2 * 9f);
                    }
                    else
                    {
                        float t3 = (bu - 0.78f) / 0.22f;
                        by = 0.048f + 4f * t3 * (1f - t3) * 0.07f;
                    }
                    float bAlpha = 1f - Mathf.SmoothStep(0.62f, 1.0f, bu);
                    float sBase = 1.45f * (0.40f + 0.60f * bAlpha);
                    float sXZ = sBase / Mathf.Sqrt(Mathf.Max(0.75f, sy));
                    _bounceBallTr.localPosition = new Vector3(0.22f * bu, by, -0.18f * bu);
                    _bounceBallTr.localScale = new Vector3(sXZ, sBase * sy, sXZ);
                    _bounceBallTr.Rotate(440f * dt, 310f * dt, 0f, Space.Self);
                    if (_bounceBallMat != null && _bounceBallMat.HasProperty("_Alpha"))
                        _bounceBallMat.SetFloat("_Alpha", bAlpha);
                }
                else if (_bounceBallTr.gameObject.activeSelf)
                {
                    _bounceBallTr.gameObject.SetActive(false);
                }
            }

            // Clean subtle sunlit metallic glint wave on settled dynamic jackstones (zero noisy flicker!)
            if (_dynMats != null)
            {
                for (int i = 0; i < _dynMats.Length; i++)
                {
                    var dm = _dynMats[i];
                    if (dm == null) continue;
                    float glint = 0.5f + 0.5f * Mathf.Sin(_elapsed * 2.1f + i * 1.57f);
                    float glintPow = glint * glint * glint;
                    if (dm.HasProperty("_RimIntensity")) dm.SetFloat("_RimIntensity", 1.42f + 0.68f * glintPow);
                    if (dm.HasProperty("_Alpha")) dm.SetFloat("_Alpha", fadeOut);
                }
            }

            if (_mats != null)
            {
                for (int i = 0; i < _mats.Length; i++)
                {
                    var m = _mats[i];
                    if (m == null) continue;
                    float a = _baseAlphas[i] * env;
                    if (m.HasProperty("_Alpha"))
                        m.SetFloat("_Alpha", a);
                    else if (m.HasProperty("_BaseColor"))
                    {
                        Color c = m.GetColor("_BaseColor"); c.a = a; m.SetColor("_BaseColor", c);
                    }
                    else if (m.HasProperty("_Color"))
                    {
                        Color c = m.GetColor("_Color"); c.a = a; m.SetColor("_Color", c);
                    }
                }
            }

            if (_light != null)
            {
                float twinkle = 0.90f + 0.10f * Mathf.Sin(_elapsed * 3.6f);
                _light.intensity = _peakLight * env * twinkle;
            }
        }

        private void OnDestroy()
        {
            if (_mats != null)
                for (int i = 0; i < _mats.Length; i++)
                    if (_mats[i] != null) Destroy(_mats[i]);
            if (_dynMats != null)
                for (int i = 0; i < _dynMats.Length; i++)
                    if (_dynMats[i] != null) Destroy(_dynMats[i]);
            if (_bounceBallMat != null) Destroy(_bounceBallMat);
        }
    }

    /// <summary>
    /// Live animated Kadang-Kadang Coconut Stilt Echo (Authentic Filipino Bao Heel-to-Toe Rocking Walk!):
    /// Every 0.42s advances ghostly left/right coconut shells with +/-14 deg heel-to-toe pitch rock, crisp 0.09m
    /// step-lift, subtle expanding dust-ring puff synced to each foot's impact, and hollow wooden 3D "TOK-TOK!" audio!
    /// </summary>
    public class OriangKadangEchoRunner : MonoBehaviour
    {
        private const float STEP_INTERVAL = 0.42f;
        private const float DUST_RING_DUR = 0.36f;

        private Transform _echoTr;
        private Transform _ghostL;
        private Transform _ghostR;
        private Transform[] _stepRingTrs;
        private Material[] _stepRingMats;
        private float[] _stepRingAges;
        private Material[] _mats;
        private float[] _baseAlphas;
        private Material _matAmber;
        private Material _matCream;
        private Light _light;
        private AudioSource _audio3D;
        private Vector3 _walkDir;
        private float _walkOffset;
        private float _elapsed;
        private float _duration;
        private float _peakLight;
        private float _stepTimer;
        private float _pulseAge;
        private int _stepIndex;

        public void Init(
            Transform echoTr, Transform ghostL, Transform ghostR,
            Transform[] stepRingTrs, Material[] stepRingMats,
            Material[] mats, Material matAmber, Material matCream,
            Light light, AudioSource audio3D, Vector3 walkDir, float duration, float peakLight)
        {
            _echoTr = echoTr;
            _ghostL = ghostL;
            _ghostR = ghostR;
            _stepRingTrs = stepRingTrs;
            _stepRingMats = stepRingMats;
            _stepRingAges = new float[] { 99f, 99f };
            _mats = mats;
            _matAmber = matAmber;
            _matCream = matCream;
            _light = light;
            _audio3D = audio3D;
            _walkDir = walkDir.sqrMagnitude > 1e-4f ? walkDir.normalized : Vector3.forward;
            _duration = Mathf.Max(0.8f, duration);
            _peakLight = peakLight;

            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                    _baseAlphas[i] = (_mats[i] != null && _mats[i].HasProperty("_Alpha"))
                        ? _mats[i].GetFloat("_Alpha") : 0.88f;
            }

            // Fire the first unmistakable "TOK!" step + dust ring puff immediately on landing!
            TriggerClopBeat();
        }

        private void TriggerClopBeat()
        {
            _stepIndex++;
            _pulseAge = 0f;
            bool isRightFoot = (_stepIndex % 2) == 0;

            // Gently step forward along the alley (~0.16m per beat, pacing smoothly within ~1.4m & wall-safe!)
            if (_stepIndex > 1)
            {
                float stepDist = 0.16f;
                int wallMask = (1 << 8) | (1 << 10);
                if (Physics.Raycast(transform.position + Vector3.up * 0.45f, _walkDir, 0.48f, wallMask, QueryTriggerInteraction.Ignore) ||
                    _walkOffset >= 1.25f)
                {
                    _walkDir = -_walkDir;
                    _walkOffset = 0f;
                    transform.rotation = Quaternion.LookRotation(_walkDir, Vector3.up);
                }
                else
                {
                    Vector3 nextPos = transform.position + _walkDir * stepDist;
                    if (Physics.Raycast(nextPos + Vector3.up * 2.5f, Vector3.down, out RaycastHit gHit, 6f, wallMask | (1 << 11), QueryTriggerInteraction.Ignore))
                        nextPos.y = gHit.point.y + 0.015f;
                    transform.position = nextPos;
                    _walkOffset += stepDist;
                }
            }

            // Trigger subtle courtyard dust-ring puff cleanly under the striking coconut shell!
            int slot = isRightFoot ? 1 : 0;
            if (_stepRingAges != null && slot < _stepRingAges.Length)
            {
                _stepRingAges[slot] = 0f;
                if (_stepRingTrs != null && slot < _stepRingTrs.Length && _stepRingTrs[slot] != null)
                {
                    _stepRingTrs[slot].localPosition = new Vector3(isRightFoot ? 0.24f : -0.24f, 0.018f, 0.11f);
                    _stepRingTrs[slot].localRotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);
                }
            }

            OriangAudioSynth.PlayKadangClopStep3D(_audio3D, isRightFoot);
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

            _stepTimer += dt;
            _pulseAge += dt;
            if (_stepTimer >= STEP_INTERVAL)
            {
                _stepTimer -= STEP_INTERVAL;
                TriggerClopBeat();
            }

            float fadeIn = Mathf.Clamp01(_elapsed / 0.14f);
            float fadeU = Mathf.Clamp01((_elapsed - (_duration - 0.50f)) / 0.50f);
            float fadeOut = Mathf.Pow(1f - fadeU, 1.8f);
            float env = fadeIn * fadeOut;

            float beatU = Mathf.Clamp01(_pulseAge / STEP_INTERVAL);
            float rippleKick = 1f - Mathf.Pow(1f - beatU, 2.4f);
            float flashBoost = Mathf.Exp(-beatU * 5.2f);

            // Keep footprint stamps aligned to walk direction (zero dizzy spin!) pulsing outward crisply per beat!
            if (_echoTr != null)
            {
                float sXZ = Mathf.Lerp(0.88f, 1.09f, rippleKick);
                _echoTr.localScale = new Vector3(sXZ, 1f + 0.12f * flashBoost, sXZ);
            }

            // Authentic Kadang-Kadang Heel-to-Toe Bao Rocking Walk (+/-14 deg pitch rock + crisp 0.09m step-lift!)
            bool rightActive = (_stepIndex % 2) == 0;
            float liftArc = Mathf.Sin(beatU * Mathf.PI);
            float activeSquash = 1f + 0.13f * flashBoost;
            float swingLiftY = 0.015f + 0.090f * liftArc; // Crisp 0.09m bao step-lift!

            // Swing foot pitch: lifts toe-up (-14 deg) at mid-swing -> transitions cleanly to heel-catch (+8 deg) before impact!
            float swingPitch = beatU < 0.55f
                ? Mathf.Lerp(10f, -14f, Mathf.SmoothStep(0f, 1f, beatU / 0.55f))
                : Mathf.Lerp(-14f, 8f, Mathf.SmoothStep(0f, 1f, (beatU - 0.55f) / 0.45f));
            // Stance foot pitch: flat 0 deg impact -> rolls smoothly forward into +14 deg toe-off push!
            float stancePitch = Mathf.Lerp(0f, 14f, Mathf.SmoothStep(0.18f, 1.0f, beatU));

            if (_ghostL != null)
            {
                bool lStomped = !rightActive;
                float zOff = lStomped
                    ? Mathf.Lerp(0.12f, -0.06f, beatU)
                    : Mathf.Lerp(-0.14f, 0.12f, Mathf.SmoothStep(0f, 1f, beatU));
                float yOff = lStomped ? 0.015f : swingLiftY;
                float pitchX = lStomped ? stancePitch : swingPitch;
                float rollZ = lStomped ? 2.5f * beatU : -3.5f * liftArc;
                float sc = lStomped ? (1.18f * activeSquash) : 1.12f;
                _ghostL.localPosition = new Vector3(-0.24f, yOff, zOff);
                _ghostL.localScale = new Vector3(sc, lStomped ? (1.18f / activeSquash) : 1.16f, sc);
                _ghostL.localRotation = Quaternion.Euler(pitchX, 10f, rollZ);
            }
            if (_ghostR != null)
            {
                bool rStomped = rightActive;
                float zOff = rStomped
                    ? Mathf.Lerp(0.12f, -0.06f, beatU)
                    : Mathf.Lerp(-0.14f, 0.12f, Mathf.SmoothStep(0f, 1f, beatU));
                float yOff = rStomped ? 0.015f : swingLiftY;
                float pitchX = rStomped ? stancePitch : swingPitch;
                float rollZ = rStomped ? -2.5f * beatU : 3.5f * liftArc;
                float sc = rStomped ? (1.18f * activeSquash) : 1.12f;
                _ghostR.localPosition = new Vector3(0.24f, yOff, zOff);
                _ghostR.localScale = new Vector3(sc, rStomped ? (1.18f / activeSquash) : 1.16f, sc);
                _ghostR.localRotation = Quaternion.Euler(pitchX, -8f, rollZ);
            }

            // Update pooled subtle courtyard dust-ring puffs synced to every "TOK!" footstep!
            if (_stepRingTrs != null && _stepRingMats != null && _stepRingAges != null)
            {
                for (int i = 0; i < _stepRingAges.Length; i++)
                {
                    _stepRingAges[i] += dt;
                    float ru = Mathf.Clamp01(_stepRingAges[i] / DUST_RING_DUR);
                    bool visible = ru < 0.999f;
                    if (_stepRingTrs[i] != null)
                    {
                        float rScale = Mathf.Lerp(0.22f, 0.62f, 1f - Mathf.Pow(1f - ru, 2.2f));
                        _stepRingTrs[i].localScale = new Vector3(rScale, 1f, rScale);
                    }
                    if (_stepRingMats[i] != null && _stepRingMats[i].HasProperty("_Alpha"))
                    {
                        // Fast-in / slow-out subtle dust puff fade (zero harsh pop!)
                        float puffA = visible ? (Mathf.Clamp01(ru / 0.12f) * Mathf.Pow(1f - ru, 2.0f) * 0.50f * env) : 0f;
                        _stepRingMats[i].SetFloat("_Alpha", puffA);
                    }
                }
            }

            if (_matAmber != null && _matAmber.HasProperty("_Strength"))
                _matAmber.SetFloat("_Strength", 1.34f + 0.56f * flashBoost);
            if (_matCream != null && _matCream.HasProperty("_Strength"))
                _matCream.SetFloat("_Strength", 1.32f + 0.50f * flashBoost);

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
                _light.intensity = _peakLight * env * (0.42f + 0.72f * flashBoost);
        }

        private void OnDestroy()
        {
            if (_mats != null)
                for (int i = 0; i < _mats.Length; i++)
                    if (_mats[i] != null) Destroy(_mats[i]);
            if (_stepRingMats != null)
                for (int i = 0; i < _stepRingMats.Length; i++)
                    if (_stepRingMats[i] != null) Destroy(_stepRingMats[i]);
        }
    }

    /// <summary>
    /// AAA Balanced Langit-Lupa Pillar Runner:
    /// Phase 1 (0.00-0.30s): Crisp golden-lavender Lupa anticipation ring telegraph ->
    /// Phase 2 (0.22-0.65s): Buoyant sculpted Langit cloud cushion lift + 3 calligraphic breeze ribbons ->
    /// Phase 3 (final 0.78s): Fast-in / slow-out silky ribbon & cloud dissolve without blowing out the screen!
    /// </summary>
    public class OriangLangitPillarRunner : MonoBehaviour
    {
        private Transform _pillarTr;
        private Transform _antiRingTr;
        private Material _matLupa;
        private Material _matCloud;
        private Material _matRibLav;
        private Material _matRibGold;
        private Material _antiMatOuter;
        private Material _antiMatInner;
        private float _baseLupaA;
        private float _baseCloudA;
        private float _baseRibLavA;
        private float _baseRibGoldA;
        private Light _light;
        private float _elapsed;
        private float _duration;
        private float _peakLight;

        public void Init(
            Transform pillarTr, Transform antiRingTr,
            Material matLupa, Material matCloud, Material matRibLav, Material matRibGold,
            Material antiMatOuter, Material antiMatInner,
            Light light, float duration, float peakLight)
        {
            _pillarTr = pillarTr;
            _antiRingTr = antiRingTr;
            _matLupa = matLupa;
            _matCloud = matCloud;
            _matRibLav = matRibLav;
            _matRibGold = matRibGold;
            _antiMatOuter = antiMatOuter;
            _antiMatInner = antiMatInner;
            _light = light;
            _duration = Mathf.Max(0.8f, duration);
            _peakLight = peakLight;

            _baseLupaA    = GetAlpha(_matLupa, 0.94f);
            _baseCloudA   = GetAlpha(_matCloud, 0.84f);
            _baseRibLavA  = GetAlpha(_matRibLav, 0.82f);
            _baseRibGoldA = GetAlpha(_matRibGold, 0.84f);

            if (_pillarTr != null)
                _pillarTr.localScale = new Vector3(0.45f, 0.18f, 0.45f);
            if (_antiRingTr != null)
                _antiRingTr.localScale = new Vector3(0.42f, 1f, 0.42f);
        }

        private static float GetAlpha(Material m, float fallback)
        {
            return (m != null && m.HasProperty("_Alpha")) ? m.GetFloat("_Alpha") : fallback;
        }

        private static void SetAlpha(Material m, float a)
        {
            if (m != null && m.HasProperty("_Alpha")) m.SetFloat("_Alpha", Mathf.Clamp01(a));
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

            // Phase 1: Crisp golden-lavender anticipation telegraph ring (0.00 -> 0.40s)
            if (_antiRingTr != null)
            {
                const float antiDur = 0.40f;
                if (_elapsed < antiDur)
                {
                    float au = _elapsed / antiDur;
                    float ae = 1f - Mathf.Pow(1f - au, 2.8f);
                    float ringR = Mathf.Lerp(0.48f, OriangVFXFactory.NATIVE_LANGIT_RADIUS * 1.12f, ae);
                    _antiRingTr.localScale = new Vector3(ringR, 1f, ringR);
                    _antiRingTr.Rotate(0f, 52f * dt, 0f, Space.Self);
                    // Snappy peak -> clean dissolve right as cloud blooms!
                    float antiEnv = Mathf.Clamp01(au / 0.18f) * Mathf.Pow(1f - au, 2.0f);
                    SetAlpha(_antiMatOuter, 0.90f * antiEnv);
                    SetAlpha(_antiMatInner, 0.84f * antiEnv);
                }
                else if (_antiRingTr.gameObject.activeSelf)
                {
                    _antiRingTr.gameObject.SetActive(false);
                }
            }

            // Independent staggered AAA rise curves: Lupa ring first -> Buoyant Cloud -> Calligraphic Ribbons!
            float lupaIn  = 1f - Mathf.Pow(1f - Mathf.Clamp01(_elapsed / 0.18f), 2.8f);
            float cloudIn = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((_elapsed - 0.14f) / 0.36f));
            float ribIn   = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((_elapsed - 0.24f) / 0.38f));

            // Phase 3: Fast-in / slow-out silky dissolve over final 0.78s!
            float fadeWin = Mathf.Min(0.78f, _duration * 0.40f);
            float fadeU = Mathf.Clamp01((_elapsed - (_duration - fadeWin)) / Mathf.Max(0.05f, fadeWin));
            float lupaOut  = Mathf.Pow(1f - fadeU, 1.6f);
            float cloudOut = Mathf.Pow(1f - fadeU, 1.9f);
            float ribOut   = Mathf.Pow(1f - fadeU, 2.4f); // True fast-in / slow-out concave ribbon dissolve!

            if (_pillarTr != null)
            {
                float breath = 1f + 0.032f * Mathf.Sin(_elapsed * 3.2f);
                float xz = Mathf.Lerp(0.50f, 1.02f, lupaIn) * breath * (1f + 0.08f * fadeU);
                float y  = Mathf.Lerp(0.18f, 1.02f, cloudIn) * (0.97f + 0.03f * Mathf.Cos(_elapsed * 2.5f));
                _pillarTr.localPosition = new Vector3(0f, 0.14f * fadeU * fadeU, 0f);
                _pillarTr.localScale = new Vector3(xz, y, xz);
                _pillarTr.Rotate(0f, 24f * dt, 0f, Space.Self);
            }

            SetAlpha(_matLupa,    _baseLupaA    * lupaIn  * lupaOut);
            SetAlpha(_matCloud,   _baseCloudA   * cloudIn * cloudOut);
            SetAlpha(_matRibLav,  _baseRibLavA  * ribIn   * ribOut);
            SetAlpha(_matRibGold, _baseRibGoldA * ribIn   * ribOut);

            if (_light != null)
            {
                float glow = 0.88f + 0.12f * Mathf.Sin(_elapsed * 3.8f);
                _light.intensity = _peakLight * cloudIn * cloudOut * glow;
            }
        }

        private void OnDestroy()
        {
            if (_matLupa != null) Destroy(_matLupa);
            if (_matCloud != null) Destroy(_matCloud);
            if (_matRibLav != null) Destroy(_matRibLav);
            if (_matRibGold != null) Destroy(_matRibGold);
            if (_antiMatOuter != null) Destroy(_antiMatOuter);
            if (_antiMatInner != null) Destroy(_antiMatInner);
        }
    }

    /// <summary>
    /// Orbiting underfoot Jackstone Slow FX handle (SM_FX_Oriang_JackSlowRing) attached to slowed BlendTargetBots!
    /// </summary>
    public class OriangJackSlowHandle : MonoBehaviour
    {
        private BlendTargetBot _bot;
        private GameObject _ringGo;
        private Material _matChalk;
        private Material _matTrail;
        private Material _matJacks;
        private float _elapsed;
        private float _duration;

        public void Initialize(BlendTargetBot bot, float duration, GameObject ringPrefab)
        {
            _bot = bot;
            _duration = Mathf.Max(0.35f, duration);
            _elapsed = 0f;

            _matChalk = OriangVFXFactory.CreatePowderyChalkMat("MAT_Oriang_SlowChalk_Live", OriangVFXFactory.ColAmethystMid, OriangVFXFactory.ColAmethystDeep, 1.50f, 0.94f);
            _matTrail = OriangVFXFactory.CreateFlowRibbonMat("MAT_Oriang_SlowTrail_Live", OriangVFXFactory.ColGoldAmber, OriangVFXFactory.ColGoldCream, 1.56f, 0.86f, 1.85f);
            _matJacks = OriangVFXFactory.CreateVertexColorJackMat("MAT_Oriang_SlowJacks_Live", alpha: 1.0f);

            if (ringPrefab != null)
            {
                _ringGo = OriangVFXFactory.InstantiateWrapped("FX_Oriang_JackSlowRing_Live", ringPrefab, bot.transform);
                _ringGo.transform.localPosition = new Vector3(0f, 0.02f, 0f);
                _ringGo.transform.localScale = Vector3.one * 0.55f;
                OriangVFXFactory.ApplyJackSlowSubmeshMaterials(_ringGo, _matChalk, _matTrail, _matJacks);
            }
        }

        public void Refresh(float duration)
        {
            _duration = Mathf.Max(0.35f, duration);
            _elapsed = 0f;
        }

        private void Update()
        {
            if (_bot == null || !_bot.IsAlive || !_bot.IsJackstoneSlowed)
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

            float fadeIn = Mathf.Clamp01(_elapsed / 0.14f);
            float fadeOut = 1f - Mathf.Clamp01((_elapsed - (_duration - 0.24f)) / 0.24f);
            float env = fadeIn * fadeOut;

            if (_ringGo != null)
            {
                _ringGo.transform.Rotate(0f, 152f * dt, 0f, Space.Self);
                float bob = 0.02f + 0.025f * Mathf.Abs(Mathf.Sin(Time.time * 8.5f));
                float sc = Mathf.Lerp(0.55f, 1.04f, Mathf.SmoothStep(0f, 1f, fadeIn));
                _ringGo.transform.localPosition = new Vector3(0f, bob, 0f);
                _ringGo.transform.localScale = Vector3.one * sc;
            }

            if (_matChalk != null && _matChalk.HasProperty("_Alpha")) _matChalk.SetFloat("_Alpha", 0.94f * env);
            if (_matTrail != null && _matTrail.HasProperty("_Alpha")) _matTrail.SetFloat("_Alpha", 0.86f * env);
            if (_matJacks != null && _matJacks.HasProperty("_Alpha")) _matJacks.SetFloat("_Alpha", 1.00f * env);
        }

        private void OnDestroy()
        {
            if (_ringGo != null) Destroy(_ringGo);
            if (_matChalk != null) Destroy(_matChalk);
            if (_matTrail != null) Destroy(_matTrail);
            if (_matJacks != null) Destroy(_matJacks);
        }
    }

    public class OriangPreviewRingHandle : MonoBehaviour
    {
        private Material _matOuter;
        private Material _matInner;
        private bool _isAmber;
        private bool _isHot;

        public void Init(Material matOuter, Material matInner, bool isAmber)
        {
            _matOuter = matOuter;
            _matInner = matInner;
            SetStyle(isAmber, false);
        }

        public void SetStyle(bool isAmber, bool isHot)
        {
            _isAmber = isAmber;
            _isHot = isHot;

            Color outerCore = isAmber ? OriangVFXFactory.ColGoldAmber : OriangVFXFactory.ColAmethystMid;
            Color outerEdge = isAmber ? OriangVFXFactory.ColLupaTerra : OriangVFXFactory.ColAmethystDeep;
            Color innerCore = isAmber ? OriangVFXFactory.ColChalkCream : OriangVFXFactory.ColGoldCream;
            Color innerEdge = isAmber ? OriangVFXFactory.ColAmberOchre : OriangVFXFactory.ColGoldAmber;

            if (_matOuter != null)
            {
                if (_matOuter.HasProperty("_ChalkColor")) _matOuter.SetColor("_ChalkColor", outerCore);
                if (_matOuter.HasProperty("_RiftColor"))  _matOuter.SetColor("_RiftColor", outerEdge);
                if (_matOuter.HasProperty("_Strength"))   _matOuter.SetFloat("_Strength", isHot ? 1.82f : 1.52f);
            }
            if (_matInner != null)
            {
                if (_matInner.HasProperty("_ChalkColor")) _matInner.SetColor("_ChalkColor", innerCore);
                if (_matInner.HasProperty("_RiftColor"))  _matInner.SetColor("_RiftColor", innerEdge);
                if (_matInner.HasProperty("_Strength"))   _matInner.SetFloat("_Strength", isHot ? 1.86f : 1.56f);
            }
        }

        private void Update()
        {
            float spd = _isHot ? 46f : (_isAmber ? 34f : 24f);
            transform.Rotate(0f, spd * Time.deltaTime, 0f, Space.Self);
        }

        private void OnDestroy()
        {
            if (_matOuter != null) Destroy(_matOuter);
            if (_matInner != null) Destroy(_matInner);
        }
    }

    // =========================================================================
    // PROCEDURAL YARD-GAME AUDIO SYNTHESIZER (JACKS, BAO "TOK-TOK!", LANGIT HARP!)
    // =========================================================================

    public static class OriangAudioSynth
    {
        private const int SR = 22050;
        private static AudioClip _clipJackEquip;
        private static AudioClip _clipJackScatter;
        private static AudioClip _clipKadangEquip;
        private static AudioClip _clipKadangClap1;
        private static AudioClip _clipKadangClap2;
        private static AudioClip _clipKadangDoubleClap;
        private static AudioClip _clipKadangStepL;
        private static AudioClip _clipKadangStepR;
        private static AudioClip _clipLangitStart;
        private static AudioClip _clipLangitReviveChime;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetClips()
        {
            _clipJackEquip = _clipJackScatter = null;
            _clipKadangEquip = _clipKadangClap1 = _clipKadangClap2 = _clipKadangDoubleClap = null;
            _clipKadangStepL = _clipKadangStepR = null;
            _clipLangitStart = _clipLangitReviveChime = null;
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
            float v = Mathf.Sin(t * 17923.7f) * 43758.5453f;
            return (v - Mathf.Floor(v)) * 2f - 1f;
        }

        // Authentic hollow wooden coconut shell ("bao") impulse at local time tau >= 0!
        private static float EvalBaoClop(float tau, float baseFreq)
        {
            if (tau < 0f) return 0f;
            float envBody = Mathf.Exp(-tau * 46f);
            float envClick = Mathf.Exp(-tau * 180f);
            float fSweep = baseFreq * (1f + 0.14f * Mathf.Exp(-tau * 90f));
            float hollow1 = Mathf.Sin(tau * 2f * Mathf.PI * fSweep) * 0.54f;
            float hollow2 = Mathf.Sin(tau * 2f * Mathf.PI * (fSweep * 1.94f)) * 0.30f;
            float hollow3 = Mathf.Sin(tau * 2f * Mathf.PI * (fSweep * 2.86f)) * 0.14f;
            float rimCrack = PseudoNoise(tau) * 0.36f * envClick;
            return (hollow1 + hollow2 + hollow3) * envBody + rimCrack;
        }

        private static float EvalJackClink(float tau, float freq, float decay)
        {
            if (tau < 0f) return 0f;
            float env = Mathf.Exp(-tau * decay);
            return (Mathf.Sin(tau * 2f * Mathf.PI * freq) * 0.55f +
                    Mathf.Sin(tau * 2f * Mathf.PI * (freq * 1.63f)) * 0.30f +
                    Mathf.Sin(tau * 2f * Mathf.PI * (freq * 2.71f)) * 0.15f) * env;
        }

        public static void PlayJackstoneEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipJackEquip == null)
            {
                _clipJackEquip = MakeClip("OriangJackEquip", 0.24f, t =>
                {
                    float c1 = EvalJackClink(t, 2240f, 34f) * 0.34f;
                    float c2 = EvalJackClink(t - 0.055f, 2860f, 32f) * 0.36f;
                    float c3 = EvalJackClink(t - 0.115f, 3380f, 30f) * 0.30f;
                    float boing = Mathf.Sin(t * 2f * Mathf.PI * (240f + t * 520f)) * Mathf.Exp(-t * 18f) * 0.22f;
                    return c1 + c2 + c3 + boing;
                });
            }
            src.PlayOneShot(_clipJackEquip, 0.72f);
        }

        public static void PlayJackstoneScatter(AudioSource src)
        {
            if (src == null) return;
            if (_clipJackScatter == null)
            {
                // Sparkling multi-bounce metallic jackstone clatter on sunlit concrete + rubber ball pop!
                float[] offsets = { 0.000f, 0.035f, 0.068f, 0.102f, 0.140f, 0.185f, 0.235f, 0.295f, 0.365f };
                float[] freqs   = { 2150f,  2980f,  2480f,  3520f,  2740f,  3890f,  2320f,  3190f,  3640f };
                float[] amps    = { 0.32f,  0.34f,  0.30f,  0.28f,  0.26f,  0.22f,  0.19f,  0.16f,  0.12f };

                _clipJackScatter = MakeClip("OriangJackScatter", 0.54f, t =>
                {
                    float sum = 0f;
                    for (int i = 0; i < offsets.Length; i++)
                        sum += EvalJackClink(t - offsets[i], freqs[i], 30f + i * 2.5f) * amps[i];
                    // Playful rubber ball double-bounce thump
                    float b1 = Mathf.Sin(t * 2f * Mathf.PI * (210f * Mathf.Exp(-t * 14f) + 120f)) * Mathf.Exp(-t * 22f) * 0.32f;
                    float tb2 = t - 0.16f;
                    float b2 = tb2 >= 0f ? Mathf.Sin(tb2 * 2f * Mathf.PI * (240f * Mathf.Exp(-tb2 * 16f) + 135f)) * Mathf.Exp(-tb2 * 26f) * 0.20f : 0f;
                    return sum + b1 + b2;
                });
            }
            src.PlayOneShot(_clipJackScatter, 0.86f);
        }

        public static void PlayKadangEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipKadangEquip == null)
            {
                _clipKadangEquip = MakeClip("OriangKadangEquip", 0.16f, t => EvalBaoClop(t, 560f) * 0.72f);
            }
            src.PlayOneShot(_clipKadangEquip, 0.72f);
        }

        public static void PlayKadangClapSingle(AudioSource src, bool highPitch = false)
        {
            if (src == null) return;
            if (highPitch)
            {
                if (_clipKadangClap2 == null)
                    _clipKadangClap2 = MakeClip("OriangKadangClap2", 0.18f, t => EvalBaoClop(t, 640f) * 0.96f);
                src.PlayOneShot(_clipKadangClap2, 0.90f);
            }
            else
            {
                if (_clipKadangClap1 == null)
                    _clipKadangClap1 = MakeClip("OriangKadangClap1", 0.18f, t => EvalBaoClop(t, 545f) * 0.88f);
                src.PlayOneShot(_clipKadangClap1, 0.86f);
            }
        }

        public static void PlayKadangDoubleClap(AudioSource src)
        {
            if (src == null) return;
            if (_clipKadangDoubleClap == null)
            {
                _clipKadangDoubleClap = MakeClip("OriangKadangDoubleClap", 0.38f, t =>
                    EvalBaoClop(t, 545f) * 0.85f + EvalBaoClop(t - 0.17f, 640f) * 0.95f);
            }
            src.PlayOneShot(_clipKadangDoubleClap, 0.90f);
        }

        public static void PlayKadangClopStep3D(AudioSource src3D, bool rightFoot)
        {
            if (src3D == null) return;
            if (_clipKadangStepL == null)
                _clipKadangStepL = MakeClip("OriangKadangStepL", 0.16f, t => EvalBaoClop(t, 535f) * 0.92f);
            if (_clipKadangStepR == null)
                _clipKadangStepR = MakeClip("OriangKadangStepR", 0.16f, t => EvalBaoClop(t, 615f) * 0.92f);

            src3D.PlayOneShot(rightFoot ? _clipKadangStepR : _clipKadangStepL, 0.90f);
        }

        public static void PlayLangitStart(AudioSource src)
        {
            if (src == null) return;
            if (_clipLangitStart == null)
            {
                _clipLangitStart = MakeClip("OriangLangitStart", 0.72f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.72f);
                    float env = Mathf.Sin(u * Mathf.PI) * (0.45f + 0.55f * u);
                    // Warm earthy Lupa hum lifting cleanly into airy heavenly shimmer!
                    float lupa = Mathf.Sin(t * 2f * Mathf.PI * (196f + u * 98f)) * 0.28f;
                    float chime1 = Mathf.Sin(t * 2f * Mathf.PI * 523.25f) * Mathf.Exp(-t * 4.5f) * 0.28f;
                    float t2 = Mathf.Max(0f, t - 0.16f);
                    float chime2 = t >= 0.16f ? Mathf.Sin(t2 * 2f * Mathf.PI * 783.99f) * Mathf.Exp(-t2 * 4.2f) * 0.30f : 0f;
                    float breeze = PseudoNoise(t) * 0.12f * env;
                    return lupa * env + chime1 + chime2 + breeze;
                });
            }
            src.PlayOneShot(_clipLangitStart, 0.84f);
        }

        public static void PlayLangitReviveChime(AudioSource src)
        {
            if (src == null) return;
            if (_clipLangitReviveChime == null)
            {
                // Radiant airy Langit-Lupa pentatonic harp-chime arpeggio (C5 -> E5 -> G5 -> B5 -> D6 -> G6)!
                float[] notes = { 523.25f, 659.25f, 783.99f, 987.77f, 1174.66f, 1567.98f };
                _clipLangitReviveChime = MakeClip("OriangLangitReviveChime", 0.95f, t =>
                {
                    float sum = 0f;
                    for (int i = 0; i < notes.Length; i++)
                    {
                        float tau = t - i * 0.085f;
                        if (tau < 0f) continue;
                        float env = Mathf.Exp(-tau * 4.8f) * Mathf.Clamp01(tau / 0.012f);
                        float f = notes[i];
                        sum += (Mathf.Sin(tau * 2f * Mathf.PI * f) * 0.34f +
                                Mathf.Sin(tau * 2f * Mathf.PI * (f * 2f)) * 0.12f) * env;
                    }
                    float air = PseudoNoise(t) * Mathf.Sin(Mathf.Clamp01(t / 0.95f) * Mathf.PI) * 0.10f;
                    return sum + air;
                });
            }
            src.PlayOneShot(_clipLangitReviveChime, 0.90f);
        }
    }
}
