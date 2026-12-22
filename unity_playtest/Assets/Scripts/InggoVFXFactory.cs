using UnityEngine;
using UnityEngine.Rendering;

namespace Kalyeah.Playtest
{
    /// <summary>
    /// 1:1 Blender-Faithful VFX, Textured Saranggola Props & Organic Manila Afternoon Breeze Factory for C03_Inggo!
    /// Loads all 7 exported Blender 5.3 VFX FBXs + 3 hero props (SM_Prop_Kite, SM_Prop_KiteReel, SM_Prop_PaperPlane)
    /// and 2K PBR textures from Resources/InggoVFX/.
    /// All single-mesh Blender FBXs are wrapped inside identity Y-up pivots (InstantiateWrapped) so caller yaw/pitch
    /// never overwrites the FBX's -90° X Blender-to-Unity axis conversion.
    /// </summary>
    public static class InggoVFXFactory
    {
        // Sunlit Manila Sky-Cerulean + Cream-Gold + Papel de Hapon Palette (matching build_inggo_vfx.py 1:1)
        public static readonly Color ColSkyCerulean = new Color(0.24f, 0.80f, 0.98f, 1.00f);
        public static readonly Color ColSkyBright   = new Color(0.76f, 0.96f, 1.00f, 1.00f);
        public static readonly Color ColSunGold     = new Color(1.00f, 0.80f, 0.26f, 1.00f);
        public static readonly Color ColCreamGold   = new Color(1.00f, 0.95f, 0.74f, 1.00f);
        public static readonly Color ColPaperCoral  = new Color(0.96f, 0.36f, 0.28f, 1.00f);

        // Calibrated 1:1 scales matching build_inggo_animations.py (hands locked to bamboo cross-spar!)
        public const float KITE_SCALE  = 1.58f;
        public const float REEL_SCALE  = 0.76f;
        public const float PLANE_SCALE = 1.15f;

        // Cached FBX prefabs
        private static GameObject _prefabKite;
        private static GameObject _prefabKiteReel;
        private static GameObject _prefabPaperPlane;
        private static GameObject _prefabRecoilGustRing;
        private static GameObject _prefabWindSlipstream;
        private static GameObject _prefabPaperScraps;
        private static GameObject _prefabThermalUpdraft;
        private static GameObject _prefabGroundPreviewRing;
        private static GameObject _prefabTargetMarkHalo;
        private static GameObject _prefabKiteBuntotTail;

        // Cached 2K PBR prop textures
        private static Texture2D _texKiteBC, _texKiteN, _texKiteR, _texKiteAO;
        private static Texture2D _texReelBC, _texReelN, _texReelR, _texReelAO;
        private static Texture2D _texPlaneBC, _texPlaneN, _texPlaneR, _texPlaneAO;

        // Cached shaders
        private static Shader _shToonChar;
        private static Shader _shUrpLit;
        private static Shader _shMistAura;
        private static Shader _shChalkStroke;
        private static Shader _shParticlesUnlit;
        private static Shader _shSpritesDefault;
        private static Shader _shUnlitFallback;

        // Cached shared opaque prop materials
        private static Material _matKiteShared;
        private static Material _matReelShared;
        private static Material _matPlaneShared;
        private static Material _matBuntotVertexOpaque;
        private static Material _matTrailShared;

        private static bool _loaded;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStaticsOnPlay()
        {
            _loaded = false;
            _prefabKite = null;
            _prefabKiteReel = null;
            _prefabPaperPlane = null;
            _prefabRecoilGustRing = null;
            _prefabWindSlipstream = null;
            _prefabPaperScraps = null;
            _prefabThermalUpdraft = null;
            _prefabGroundPreviewRing = null;
            _prefabTargetMarkHalo = null;
            _prefabKiteBuntotTail = null;
            _texKiteBC = _texKiteN = _texKiteR = _texKiteAO = null;
            _texReelBC = _texReelN = _texReelR = _texReelAO = null;
            _texPlaneBC = _texPlaneN = _texPlaneR = _texPlaneAO = null;
            _matKiteShared = null;
            _matReelShared = null;
            _matPlaneShared = null;
            _matBuntotVertexOpaque = null;
            _matTrailShared = null;
        }

        public static void EnsureLoaded()
        {
            if (_loaded && _matKiteShared != null) return;
            _loaded = true;

            _prefabKite              = Resources.Load<GameObject>("InggoVFX/SM_Prop_Kite");
            _prefabKiteReel          = Resources.Load<GameObject>("InggoVFX/SM_Prop_KiteReel");
            _prefabPaperPlane        = Resources.Load<GameObject>("InggoVFX/SM_Prop_PaperPlane");
            _prefabRecoilGustRing    = Resources.Load<GameObject>("InggoVFX/SM_FX_Inggo_RecoilGustRing");
            _prefabWindSlipstream    = Resources.Load<GameObject>("InggoVFX/SM_FX_Inggo_WindSlipstreamRibbon");
            _prefabPaperScraps       = Resources.Load<GameObject>("InggoVFX/SM_FX_Inggo_PaperScrapsCluster");
            _prefabThermalUpdraft    = Resources.Load<GameObject>("InggoVFX/SM_FX_Inggo_ThermalUpdraftSwirl");
            _prefabGroundPreviewRing = Resources.Load<GameObject>("InggoVFX/SM_FX_Inggo_GroundPreviewRing");
            _prefabTargetMarkHalo    = Resources.Load<GameObject>("InggoVFX/SM_FX_Inggo_TargetMarkHalo");
            _prefabKiteBuntotTail    = Resources.Load<GameObject>("InggoVFX/SM_FX_Inggo_KiteBuntotTail");

            _texKiteBC  = Resources.Load<Texture2D>("InggoVFX/Textures/T_Kite_BC");
            _texKiteN   = Resources.Load<Texture2D>("InggoVFX/Textures/T_Kite_N");
            _texKiteR   = Resources.Load<Texture2D>("InggoVFX/Textures/T_Kite_R");
            _texKiteAO  = Resources.Load<Texture2D>("InggoVFX/Textures/T_Kite_AO");

            _texReelBC  = Resources.Load<Texture2D>("InggoVFX/Textures/T_KiteReel_BC");
            _texReelN   = Resources.Load<Texture2D>("InggoVFX/Textures/T_KiteReel_N");
            _texReelR   = Resources.Load<Texture2D>("InggoVFX/Textures/T_KiteReel_R");
            _texReelAO  = Resources.Load<Texture2D>("InggoVFX/Textures/T_KiteReel_AO");

            _texPlaneBC = Resources.Load<Texture2D>("InggoVFX/Textures/T_PaperPlane_BC");
            _texPlaneN  = Resources.Load<Texture2D>("InggoVFX/Textures/T_PaperPlane_N");
            _texPlaneR  = Resources.Load<Texture2D>("InggoVFX/Textures/T_PaperPlane_R");
            _texPlaneAO = Resources.Load<Texture2D>("InggoVFX/Textures/T_PaperPlane_AO");

            _shToonChar       = Shader.Find("KALYEAH/ToonCharacterURP");
            _shUrpLit         = Shader.Find("Universal Render Pipeline/Lit");
            _shMistAura       = Shader.Find("KALYEAH/JumongNaturalMistAuraURP");
            _shChalkStroke    = Shader.Find("KALYEAH/NardaChalkStrokeURP");
            _shParticlesUnlit = Shader.Find("Universal Render Pipeline/Particles/Unlit");
            _shSpritesDefault = Shader.Find("Sprites/Default");
            _shUnlitFallback  = Shader.Find("Universal Render Pipeline/Unlit") ?? _shSpritesDefault;

            _matKiteShared = CreateTexturedPropMat(
                "MAT_Inggo_Kite_Live", _texKiteBC, _texKiteN, _texKiteAO,
                new Color(0.95f, 0.42f, 0.24f, 1f), smoothness: 0.26f, doubleSided: true, outlineWidth: 0.0020f);
            _matReelShared = CreateTexturedPropMat(
                "MAT_Inggo_KiteReel_Live", _texReelBC, _texReelN, _texReelAO,
                new Color(0.76f, 0.56f, 0.34f, 1f), smoothness: 0.32f, doubleSided: false, outlineWidth: 0.0018f);
            _matPlaneShared = CreateTexturedPropMat(
                "MAT_Inggo_PaperPlane_Live", _texPlaneBC, _texPlaneN, _texPlaneAO,
                new Color(0.98f, 0.96f, 0.90f, 1f), smoothness: 0.22f, doubleSided: true, outlineWidth: 0.0014f);

            _matBuntotVertexOpaque = CreateVertexColorMat(opaque: true, Color.white);
            _matTrailShared = new Material(_shSpritesDefault ?? _shUnlitFallback) { name = "MAT_Inggo_PlaneTrail" };
            if (_matTrailShared.HasProperty("_Color")) _matTrailShared.SetColor("_Color", Color.white);
            if (_matTrailShared.HasProperty("_BaseColor")) _matTrailShared.SetColor("_BaseColor", Color.white);
        }

        // =====================================================================
        // IDENTITY-WRAPPER FBX INSTANTIATION & MATERIAL BINDERS
        // =====================================================================

        /// <summary>
        /// Wraps a Blender FBX prefab inside a clean identity Y-up pivot so setting localRotation/rotation
        /// on the returned GameObject never destroys the FBX's -90° X Z-up->Y-up conversion.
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
                var inner = Object.Instantiate(prefab, wrapper.transform);
                inner.name = prefab.name;
            }
            return wrapper;
        }

        private static Material CreateTexturedPropMat(
            string matName, Texture2D bc, Texture2D n, Texture2D ao,
            Color fallbackTint, float smoothness, bool doubleSided, float outlineWidth)
        {
            Shader sh = _shToonChar ?? _shUrpLit ?? _shUnlitFallback;
            var m = new Material(sh) { name = matName };
            if (bc != null && m.HasProperty("_BaseMap"))
            {
                m.SetTexture("_BaseMap", bc);
                if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", Color.white);
                if (m.HasProperty("_Color")) m.SetColor("_Color", Color.white);
            }
            else
            {
                if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", fallbackTint);
                if (m.HasProperty("_Color")) m.SetColor("_Color", fallbackTint);
            }

            if (n != null && m.HasProperty("_BumpMap"))
            {
                m.SetTexture("_BumpMap", n);
                if (m.HasProperty("_UseNormalMap")) m.SetFloat("_UseNormalMap", 1f);
                if (m.HasProperty("_BumpScale")) m.SetFloat("_BumpScale", 0.72f);
                m.EnableKeyword("_NORMALMAP");
            }

            if (ao != null && m.HasProperty("_OcclusionMap"))
            {
                m.SetTexture("_OcclusionMap", ao);
                if (m.HasProperty("_UseOcclusionMap")) m.SetFloat("_UseOcclusionMap", 1f);
                if (m.HasProperty("_OcclusionStrength")) m.SetFloat("_OcclusionStrength", 0.65f);
                m.EnableKeyword("_OCCLUSIONMAP");
            }

            if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", 0f);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", smoothness);
            if (m.HasProperty("_Cull")) m.SetFloat("_Cull", doubleSided ? 0f : 2f);
            if (m.HasProperty("_OutlineWidth")) m.SetFloat("_OutlineWidth", outlineWidth);
            if (m.HasProperty("_RimStrength")) m.SetFloat("_RimStrength", 0.55f);
            if (m.HasProperty("_RimColor")) m.SetColor("_RimColor", ColCreamGold);
            return m;
        }

        /// <summary>
        /// Vertex-color-multiplying shader material for colorful papel de hapon meshes
        /// (SM_FX_Inggo_KiteBuntotTail, SM_FX_Inggo_PaperScrapsCluster, and TargetMarkHalo paper tags).
        /// </summary>
        public static Material CreateVertexColorMat(bool opaque, Color tint)
        {
            EnsureLoaded();
            if (opaque && _shParticlesUnlit != null)
            {
                var m = new Material(_shParticlesUnlit) { name = "MAT_Inggo_PapelDeHapon_Opaque" };
                if (m.HasProperty("_Surface")) m.SetFloat("_Surface", 0f);
                if (m.HasProperty("_Blend")) m.SetFloat("_Blend", 0f);
                if (m.HasProperty("_SrcBlend")) m.SetFloat("_SrcBlend", (float)BlendMode.One);
                if (m.HasProperty("_DstBlend")) m.SetFloat("_DstBlend", (float)BlendMode.Zero);
                if (m.HasProperty("_ZWrite")) m.SetFloat("_ZWrite", 1f);
                if (m.HasProperty("_Cull")) m.SetFloat("_Cull", 0f);
                if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", tint);
                if (m.HasProperty("_Color")) m.SetColor("_Color", tint);
                m.DisableKeyword("_SURFACE_TYPE_TRANSPARENT");
                m.renderQueue = (int)RenderQueue.Geometry;
                return m;
            }

            // Sprites/Default natively multiplies vertex color `Col`, is double-sided (Cull Off),
            // and supports smooth `_Color.a` fade in URP without keyword edge cases!
            var sp = new Material(_shSpritesDefault ?? _shUnlitFallback) { name = "MAT_Inggo_PapelDeHapon_Fade" };
            if (sp.HasProperty("_Color")) sp.SetColor("_Color", tint);
            if (sp.HasProperty("_BaseColor")) sp.SetColor("_BaseColor", tint);
            return sp;
        }

        public static Material CreateBreezeRibbonMat(Color edgeCol, Color coreCol, float strength, float alpha, float driftSpeed = 1.15f)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = "MAT_Inggo_BreezeRibbon" };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 3f); // Mode 3: Silky sunlit breeze ribbon!
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", edgeCol);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", coreCol);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 4.2f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", driftSpeed);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(edgeCol.r, edgeCol.g, edgeCol.b, alpha));
            return m;
        }

        public static Material CreateThermalMistMat(Color innerCol, Color outerCol, float strength, float alpha)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = "MAT_Inggo_ThermalMist" };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 1f); // Mode 1: Swirling hollow-center ground mist!
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", innerCol);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", outerCol);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 4.5f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", 0.90f);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 1f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(innerCol.r, innerCol.g, innerCol.b, alpha));
            return m;
        }

        public static Material CreateChalkPreviewMat(Color chalkCore, Color edgeGlow, float strength, float alpha)
        {
            EnsureLoaded();
            var m = new Material(_shChalkStroke ?? _shUnlitFallback) { name = "MAT_Inggo_ChalkPreview" };
            if (m.HasProperty("_ChalkColor")) m.SetColor("_ChalkColor", chalkCore);
            if (m.HasProperty("_RiftColor"))  m.SetColor("_RiftColor", edgeGlow);
            if (m.HasProperty("_Strength"))   m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))      m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_GritScale"))  m.SetFloat("_GritScale", 78f);
            if (m.HasProperty("_DustScale"))  m.SetFloat("_DustScale", 20f);
            if (m.HasProperty("_BaseColor"))  m.SetColor("_BaseColor", new Color(edgeGlow.r, edgeGlow.g, edgeGlow.b, alpha));
            return m;
        }

        public static Material CreateTrajectoryLineMat()
        {
            EnsureLoaded();
            var m = new Material(_shSpritesDefault ?? _shUnlitFallback) { name = "MAT_Inggo_TrajectoryLine" };
            if (m.HasProperty("_Color")) m.SetColor("_Color", Color.white);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", Color.white);
            return m;
        }

        private static void ApplySubmeshMaterials(GameObject root, Material[] slotMats, bool castShadows = false)
        {
            if (root == null || slotMats == null || slotMats.Length == 0) return;
            foreach (var r in root.GetComponentsInChildren<Renderer>(true))
            {
                int count = Mathf.Max(1, r.sharedMaterials.Length);
                var assigned = new Material[count];
                for (int i = 0; i < count; i++)
                    assigned[i] = slotMats[Mathf.Min(i, slotMats.Length - 1)];
                r.sharedMaterials = assigned;
                r.shadowCastingMode = castShadows ? ShadowCastingMode.On : ShadowCastingMode.Off;
                r.receiveShadows = castShadows;
            }
        }

        // =====================================================================
        // HERO PROPS: SARANGGOLA KITE + BUNTOT TAIL, KITE REEL & PAPER PLANE
        // =====================================================================

        /// <summary>
        /// Returns an overhead Saranggola kite assembly whose local origin (0,0,0) is the bamboo cross-spar grip center,
        /// with red nose pointing +Z forward, bamboo cross-spar horizontal along X, sail top facing +Y,
        /// a KiteVisualRig driven by InggoKiteAeroFlex (live bamboo flex + banking roll + hele-hele tug beats),
        /// a KiteBridleAnchor for the taut cream-twine tali string, and SM_FX_Inggo_KiteBuntotTail driven by
        /// true progressive multi-bow traveling vertex waves (InggoKiteBuntotWave)!
        /// </summary>
        public static GameObject SpawnKiteWithBuntot(Transform parent)
        {
            EnsureLoaded();
            var root = new GameObject("PROP_Inggo_KiteAssembly");
            root.transform.SetParent(parent, false);
            root.transform.localPosition = Vector3.zero;
            root.transform.localRotation = Quaternion.identity;
            root.transform.localScale = Vector3.one;

            // Inner flex pivot so InggoSkillController can anchor root cleanly to palms while
            // InggoKiteAeroFlex layers bamboo camber flex, gust lift pitch & banking roll cleanly on top!
            var visualRig = new GameObject("KiteVisualRig");
            visualRig.transform.SetParent(root.transform, false);
            visualRig.transform.localPosition = Vector3.zero;
            visualRig.transform.localRotation = Quaternion.identity;
            visualRig.transform.localScale = Vector3.one;

            // Exact Blender->Unity raw vertices verified on SM_Prop_Kite.fbx:
            //   uFwd    (tail->nose) = (0.7542, 0.6567, 0.0)
            //   uUp     (sail top)   = (0.0, 0.0, -1.0)
            //   uSpar   (grip mid)   = (0.4070, 0.4490, 0.0150)
            //   uKnot   (tail bow)   = (-0.4421, 0.2110, 0.0052)
            //   uBridle (bridle ring)= (0.3785, 0.3191, 0.0421)
            Vector3 uFwd    = new Vector3(0.7542f, 0.6567f, 0.0f).normalized;
            Vector3 uUp     = new Vector3(0.0f, 0.0f, -1.0f);
            Vector3 uSpar   = new Vector3(0.4070f, 0.4490f, 0.0150f);
            Vector3 uKnot   = new Vector3(-0.4421f, 0.2110f, 0.0052f);
            Vector3 uBridle = new Vector3(0.3785f, 0.3191f, 0.0421f);
            Quaternion qAlign = Quaternion.Inverse(Quaternion.LookRotation(uFwd, uUp));

            if (_prefabKite != null)
            {
                var kiteWrap = InstantiateWrapped("SM_Prop_Kite_Aligned", _prefabKite, visualRig.transform);
                kiteWrap.transform.localRotation = qAlign;
                kiteWrap.transform.localScale = Vector3.one * KITE_SCALE;
                kiteWrap.transform.localPosition = -(qAlign * uSpar) * KITE_SCALE;
                ApplySubmeshMaterials(kiteWrap, new[] { _matKiteShared }, castShadows: true);
            }
            else
            {
                var fb = GameObject.CreatePrimitive(PrimitiveType.Cube);
                Object.Destroy(fb.GetComponent<Collider>());
                fb.name = "SM_Prop_Kite_Fallback";
                fb.transform.SetParent(visualRig.transform, false);
                fb.transform.localScale = new Vector3(0.92f, 0.03f, 1.25f);
                fb.GetComponent<Renderer>().sharedMaterial = _matKiteShared;
            }

            // Bridle ring anchor underneath the Saranggola sail for live taut tali kite string!
            var bridleAnchor = new GameObject("KiteBridleAnchor");
            bridleAnchor.transform.SetParent(visualRig.transform, false);
            bridleAnchor.transform.localPosition = qAlign * (uBridle - uSpar) * KITE_SCALE;
            bridleAnchor.transform.localRotation = Quaternion.identity;

            // Attach fluttering 6-bow papel de hapon Buntot tail cleanly at the rear tail knot!
            Vector3 tailMountLocal = qAlign * (uKnot - uSpar) * KITE_SCALE;
            InggoKiteBuntotWave buntotWave = null;
            if (_prefabKiteBuntotTail != null)
            {
                var buntot = InstantiateWrapped("FX_Inggo_KiteBuntotTail_Live", _prefabKiteBuntotTail, visualRig.transform);
                buntot.transform.localPosition = tailMountLocal;
                buntot.transform.localRotation = Quaternion.Euler(3f, 0f, 0f);
                buntot.transform.localScale = Vector3.one * 0.96f;
                ApplySubmeshMaterials(buntot, new[] { _matBuntotVertexOpaque }, castShadows: false);
                buntotWave = buntot.AddComponent<InggoKiteBuntotWave>();
                buntotWave.baseLocalEuler = new Vector3(3f, 0f, 0f);
            }

            var aero = root.AddComponent<InggoKiteAeroFlex>();
            aero.Initialize(visualRig.transform, bridleAnchor.transform, buntotWave);
            return root;
        }

        /// <summary>
        /// Spawns Inggo's 2-part spinning Filipino wooden Karete wrist reel (SM_Prop_KiteReel_Static + child SM_Prop_KiteReel_Spinner)
        /// complete with InggoKiteReelAnimator for live axle spin, hele-hele pull-tug bursts & taut tali kite string!
        /// </summary>
        public static GameObject SpawnKiteReel(Transform parent)
        {
            EnsureLoaded();
            GameObject root;
            if (_prefabKiteReel != null)
            {
                root = InstantiateWrapped("PROP_Inggo_KiteReel", _prefabKiteReel, parent);
                ApplySubmeshMaterials(root, new[] { _matReelShared }, castShadows: true);
            }
            else
            {
                root = new GameObject("PROP_Inggo_KiteReel_Fallback");
                root.transform.SetParent(parent, false);
                var fb = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                Object.Destroy(fb.GetComponent<Collider>());
                fb.name = "SM_Prop_KiteReel_Spinner";
                fb.transform.SetParent(root.transform, false);
                fb.transform.localScale = new Vector3(0.08f, 0.06f, 0.08f);
                fb.GetComponent<Renderer>().sharedMaterial = _matReelShared;
            }

            var reelAnim = root.AddComponent<InggoKiteReelAnimator>();
            reelAnim.Initialize();
            return root;
        }

        /// <summary>
        /// Returns a textured SM_Prop_PaperPlane with its pointed nose cleanly along +Z forward,
        /// wings horizontal along X, upright +Y, and keel grip centered at local (0,0,0)!
        /// </summary>
        public static GameObject SpawnPaperPlane(Transform parent)
        {
            EnsureLoaded();
            var root = new GameObject("PROP_Inggo_PaperPlane");
            root.transform.SetParent(parent, false);
            root.transform.localPosition = Vector3.zero;
            root.transform.localRotation = Quaternion.identity;
            root.transform.localScale = Vector3.one;

            if (_prefabPaperPlane != null)
            {
                var planeWrap = InstantiateWrapped("SM_Prop_PaperPlane_Aligned", _prefabPaperPlane, root.transform);
                // Keel grip offset matching build_inggo_animations.py: Blender (0, 0.015, 0.010) -> Unity (0, 0.010, -0.015)
                planeWrap.transform.localPosition = new Vector3(0f, -0.010f, 0.015f) * PLANE_SCALE;
                planeWrap.transform.localRotation = Quaternion.identity;
                planeWrap.transform.localScale = Vector3.one * PLANE_SCALE;
                ApplySubmeshMaterials(planeWrap, new[] { _matPlaneShared }, castShadows: true);
            }
            else
            {
                var fb = GameObject.CreatePrimitive(PrimitiveType.Cube);
                Object.Destroy(fb.GetComponent<Collider>());
                fb.name = "SM_Prop_PaperPlane_Fallback";
                fb.transform.SetParent(root.transform, false);
                fb.transform.localScale = new Vector3(0.20f, 0.04f, 0.28f);
                fb.GetComponent<Renderer>().sharedMaterial = _matPlaneShared;
            }
            return root;
        }

        // =====================================================================
        // ORGANIC WIND, PAPER SCRAPS, THERMAL UPDRAFT & PREVIEW VFX SPAWNERS
        // =====================================================================

        /// <summary>
        /// Skill 1 Recoil Gust Burst: Valorant/Deadlock-grade de-noised SM_FX_Inggo_RecoilGustRing
        /// + hollow-center SM_FX_Inggo_PaperScrapsCluster over 0.42s (snappy snap-in -> peak -> slow-out fade!).
        /// Keeps crosshair center 100% clear on sunlit BRANCH!
        /// </summary>
        public static GameObject SpawnRecoilGustBurst(Vector3 pos, Vector3 recoilDir)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Inggo_RecoilGustBurst");
            root.transform.position = pos;

            // RecoilGustRing cups forward along +Z (opposite the backward recoilDir!).
            Vector3 flatFwd = Vector3.ProjectOnPlane(-recoilDir, Vector3.up);
            if (flatFwd.sqrMagnitude < 1e-4f) flatFwd = Vector3.forward;
            root.transform.rotation = Quaternion.LookRotation(flatFwd.normalized, Vector3.up);

            var matSky    = CreateBreezeRibbonMat(ColSkyCerulean, ColSkyBright, 1.25f, 0.68f, 1.75f);
            var matGold   = CreateBreezeRibbonMat(ColSunGold, ColCreamGold, 1.30f, 0.62f, 2.00f);
            var matScraps = CreateVertexColorMat(opaque: false, Color.white);

            GameObject ringGo = null;
            if (_prefabRecoilGustRing != null)
            {
                ringGo = InstantiateWrapped("FX_RecoilGustRing", _prefabRecoilGustRing, root.transform);
                ApplySubmeshMaterials(ringGo, new[] { matSky, matGold }, castShadows: false);
            }

            GameObject scrapsGo = null;
            if (_prefabPaperScraps != null)
            {
                scrapsGo = InstantiateWrapped("FX_PaperScraps", _prefabPaperScraps, root.transform);
                ApplySubmeshMaterials(scrapsGo, new[] { matScraps }, castShadows: false);
            }

            var lGo = new GameObject("LGT_Inggo_RecoilWind");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.22f, 0.25f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = Color.Lerp(ColSkyCerulean, ColCreamGold, 0.45f);
            lgt.range = 4.5f;
            lgt.intensity = 1.85f;

            var runner = root.AddComponent<InggoBurstFXRunner>();
            runner.Init(
                ringGo != null ? ringGo.transform : null,
                scrapsGo != null ? scrapsGo.transform : null,
                new[] { matSky, matGold },
                matScraps,
                lgt,
                duration: 0.42f,
                ringScaleStart: 0.36f,
                ringScaleEnd: 1.24f,
                scrapsScaleStart: 0.56f,
                scrapsScaleEnd: 1.38f,
                peakLight: 1.85f,
                driftVelocity: flatFwd.normalized * 0.95f + Vector3.up * 0.22f,
                spinSpeedY: 85f);

            return root;
        }

        /// <summary>
        /// Skill 2 / Ult Thermal Updraft: airy 65%+ negative-space rising SM_FX_Inggo_ThermalUpdraftSwirl
        /// with snappy 0.10s vertical snap-in, clean sightlines, and smooth slow-out fade!
        /// </summary>
        public static GameObject SpawnThermalUpdraft(Vector3 pos, float duration)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Inggo_ThermalUpdraft_Live");
            root.transform.position = pos;

            var matSky  = CreateBreezeRibbonMat(ColSkyCerulean, ColSkyBright, 1.25f, 0.58f, 1.55f);
            var matGold = CreateBreezeRibbonMat(ColSunGold, ColCreamGold, 1.30f, 0.50f, 1.80f);
            var matMist = CreateThermalMistMat(ColCreamGold, ColSkyCerulean, 1.15f, 0.36f);

            GameObject swirlGo = null;
            if (_prefabThermalUpdraft != null)
            {
                swirlGo = InstantiateWrapped("FX_ThermalSwirl", _prefabThermalUpdraft, root.transform);
                ApplySubmeshMaterials(swirlGo, new[] { matSky, matGold, matMist }, castShadows: false);
            }

            var lGo = new GameObject("LGT_Inggo_ThermalUpdraft");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 1.15f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = Color.Lerp(ColSkyCerulean, ColSunGold, 0.40f);
            lgt.range = 6.2f;
            lgt.intensity = 1.95f;

            var runner = root.AddComponent<InggoThermalUpdraftRunner>();
            runner.Init(swirlGo != null ? swirlGo.transform : null, new[] { matSky, matGold, matMist }, lgt, Mathf.Max(0.45f, duration), 1.95f);
            return root;
        }

        /// <summary>
        /// Grounded hand-drawn breezy chalk reticle (SM_FX_Inggo_GroundPreviewRing) with
        /// KALYEAH/NardaChalkStrokeURP in sunlit sky-cyan or warm sun-gold!
        /// </summary>
        public static GameObject SpawnGroundPreviewRing(Transform parent, bool isGold)
        {
            EnsureLoaded();
            var ring = InstantiateWrapped(isGold ? "FX_Inggo_PreviewRing_Gold" : "FX_Inggo_PreviewRing_Sky", _prefabGroundPreviewRing, parent);
            var mOuter = CreateChalkPreviewMat(
                isGold ? ColCreamGold : ColSkyBright,
                isGold ? ColSunGold : ColSkyCerulean,
                isGold ? 1.48f : 1.32f,
                0.90f);
            var mInner = CreateChalkPreviewMat(
                isGold ? Color.white : ColCreamGold,
                isGold ? ColPaperCoral : ColSunGold,
                isGold ? 1.55f : 1.36f,
                0.88f);
            ApplySubmeshMaterials(ring, new[] { mOuter, mInner }, castShadows: false);

            var handle = ring.AddComponent<InggoPreviewRingHandle>();
            handle.matOuter = mOuter;
            handle.matInner = mInner;
            handle.SetGold(isGold);
            return ring;
        }

        public static void SetGroundPreviewRingGold(GameObject ring, bool isGold)
        {
            if (ring == null) return;
            var handle = ring.GetComponent<InggoPreviewRingHandle>();
            if (handle != null) handle.SetGold(isGold);
        }

        /// <summary>
        /// Attaches a sleek Valorant-clean sky-cyan & cream-gold TrailRenderer plus a restrained
        /// aerodynamic SM_FX_Inggo_WindSlipstreamRibbon wake behind any flying Paper Plane projectile!
        /// </summary>
        public static TrailRenderer AddPaperPlaneSlipstreamTrail(GameObject host)
        {
            EnsureLoaded();
            if (host == null) return null;

            var tr = host.GetComponent<TrailRenderer>();
            if (tr == null) tr = host.AddComponent<TrailRenderer>();
            tr.sharedMaterial = _matTrailShared;
            tr.time = 0.22f;
            tr.minVertexDistance = 0.04f;
            tr.startWidth = 0.082f;
            tr.endWidth = 0.004f;
            tr.numCornerVertices = 4;
            tr.numCapVertices = 3;
            tr.shadowCastingMode = ShadowCastingMode.Off;
            tr.receiveShadows = false;

            var grad = new Gradient();
            grad.SetKeys(
                new[]
                {
                    new GradientColorKey(ColCreamGold, 0.0f),
                    new GradientColorKey(ColSkyCerulean, 0.36f),
                    new GradientColorKey(ColSkyBright, 1.0f),
                },
                new[]
                {
                    new GradientAlphaKey(0.78f, 0.0f),
                    new GradientAlphaKey(0.42f, 0.42f),
                    new GradientAlphaKey(0.00f, 1.0f),
                });
            tr.colorGradient = grad;

            if (_prefabWindSlipstream != null)
            {
                var slip = InstantiateWrapped("FX_Inggo_SlipstreamWake", _prefabWindSlipstream, host.transform);
                slip.transform.localPosition = new Vector3(0f, 0f, -0.48f);
                slip.transform.localRotation = Quaternion.identity;
                slip.transform.localScale = new Vector3(0.34f, 0.34f, 0.42f);
                var mSky  = CreateBreezeRibbonMat(ColSkyCerulean, ColSkyBright, 1.22f, 0.48f, 2.40f);
                var mGold = CreateBreezeRibbonMat(ColSunGold, ColCreamGold, 1.28f, 0.42f, 2.75f);
                ApplySubmeshMaterials(slip, new[] { mSky, mGold }, castShadows: false);
                var spin = slip.AddComponent<InggoSlipstreamWakeSpin>();
                spin.Init(new[] { mSky, mGold }, 165f);
            }

            return tr;
        }

        /// <summary>
        /// Paper Plane Impact Burst: snappy hollow-center SM_FX_Inggo_PaperScrapsCluster + SM_FX_Inggo_RecoilGustRing (0.62x)!
        /// </summary>
        public static GameObject SpawnPaperBurstImpact(Vector3 pos)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Inggo_PaperBurstImpact");
            root.transform.position = pos;
            root.transform.rotation = Quaternion.Euler(0f, Random.Range(0f, 360f), 0f);

            var matSky    = CreateBreezeRibbonMat(ColSkyCerulean, ColSkyBright, 1.32f, 0.72f, 2.10f);
            var matGold   = CreateBreezeRibbonMat(ColSunGold, ColCreamGold, 1.38f, 0.66f, 2.35f);
            var matScraps = CreateVertexColorMat(opaque: false, Color.white);

            GameObject ringGo = null;
            if (_prefabRecoilGustRing != null)
            {
                ringGo = InstantiateWrapped("FX_ImpactGustRing", _prefabRecoilGustRing, root.transform);
                ApplySubmeshMaterials(ringGo, new[] { matSky, matGold }, castShadows: false);
            }

            GameObject scrapsGo = null;
            if (_prefabPaperScraps != null)
            {
                scrapsGo = InstantiateWrapped("FX_ImpactPaperScraps", _prefabPaperScraps, root.transform);
                ApplySubmeshMaterials(scrapsGo, new[] { matScraps }, castShadows: false);
            }

            var lGo = new GameObject("LGT_Inggo_PaperBurst");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.16f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColSunGold;
            lgt.range = 4.0f;
            lgt.intensity = 1.75f;

            var runner = root.AddComponent<InggoBurstFXRunner>();
            runner.Init(
                ringGo != null ? ringGo.transform : null,
                scrapsGo != null ? scrapsGo.transform : null,
                new[] { matSky, matGold },
                matScraps,
                lgt,
                duration: 0.38f,
                ringScaleStart: 0.24f,
                ringScaleEnd: 0.62f * 1.28f,
                scrapsScaleStart: 0.44f,
                scrapsScaleEnd: 1.24f,
                peakLight: 1.75f,
                driftVelocity: Vector3.up * 0.42f,
                spinSpeedY: 140f);

            return root;
        }

        /// <summary>
        /// Attaches or refreshes InggoTargetMarkHandle on a BlendTargetBot:
        /// rotating SM_FX_Inggo_TargetMarkHalo above shoulders + warm sky-gold through-wall reveal silhouette!
        /// </summary>
        public static InggoTargetMarkHandle ApplyInggoTargetMark(BlendTargetBot bot, float duration)
        {
            if (bot == null || !bot.IsAlive) return null;
            EnsureLoaded();
            var handle = bot.GetComponent<InggoTargetMarkHandle>();
            if (handle != null)
            {
                handle.Refresh(duration);
                return handle;
            }
            handle = bot.gameObject.AddComponent<InggoTargetMarkHandle>();
            handle.Initialize(bot, duration, _prefabTargetMarkHalo);
            return handle;
        }

        public static void ClearInggoTargetMark(BlendTargetBot bot)
        {
            if (bot == null) return;
            var handle = bot.GetComponent<InggoTargetMarkHandle>();
            if (handle != null) Object.Destroy(handle);
        }
    }

    // =========================================================================
    // LIVE PROP ANIMATORS (MULTI-BOW BUNTOT WAVE, KITE AERO FLEX, KARETE REEL!)
    // =========================================================================

    /// <summary>
    /// True progressive multi-bow traveling aerodynamic vertex wave on SM_FX_Inggo_KiteBuntotTail!
    /// Clones the lightweight (~240-vert) tail mesh once on Awake, pins the root tie-knot at u=0 (zero gap!),
    /// and drives silky traveling Amihan wind waves + bow flutter harmonics + live bank drag & tug whip!
    /// </summary>
    public class InggoKiteBuntotWave : MonoBehaviour
    {
        public Vector3 baseLocalEuler = new Vector3(3f, 0f, 0f);
        public float waveSpeed = 8.4f;
        public float lateralAmp = 0.165f;
        public float verticalAmp = 0.085f;
        public float bowFlutterAmp = 0.026f;

        private float _phase;
        private float _steerBank;
        private float _airspeedNorm = 1.0f;
        private float _tugPulse;

        private MeshFilter _mf;
        private Mesh _runtimeMesh;
        private Vector3[] _baseVerts;
        private Vector3[] _workVerts;
        private int _spineAxis = 1;  // auto-detected longest mesh axis (1=Y for Blender-raw FBX, 2=Z if baked)
        private int _latAxis = 0;    // lateral sway axis (X)
        private int _vertAxis = 2;   // vertical ripple axis (Z or Y)
        private float _spineMin;
        private float _spineSpan = 1.65f;
        private bool _vertexWaveReady;

        private void Awake()
        {
            _phase = Random.Range(0f, Mathf.PI * 2f);
            InitVertexWave();
        }

        private void InitVertexWave()
        {
            _mf = GetComponentInChildren<MeshFilter>(true);
            if (_mf == null || _mf.sharedMesh == null || !_mf.sharedMesh.isReadable) return;

            _runtimeMesh = Object.Instantiate(_mf.sharedMesh);
            _runtimeMesh.name = _mf.sharedMesh.name + "_LiveWave";
            _runtimeMesh.MarkDynamic();
            _baseVerts = _runtimeMesh.vertices;
            if (_baseVerts == null || _baseVerts.Length < 8) return;

            _workVerts = new Vector3[_baseVerts.Length];

            // Auto-detect longitudinal spine axis (longest extent ~1.65m) so it works identically regardless of FBX bakeAxis!
            Bounds b = _runtimeMesh.bounds;
            Vector3 sz = b.size;
            if (sz.y >= sz.x && sz.y >= sz.z)
            {
                _spineAxis = 1; _latAxis = 0; _vertAxis = 2;
                _spineMin = b.min.y; _spineSpan = Mathf.Max(0.25f, sz.y);
            }
            else if (sz.z >= sz.x && sz.z >= sz.y)
            {
                _spineAxis = 2; _latAxis = 0; _vertAxis = 1;
                _spineMin = b.min.z; _spineSpan = Mathf.Max(0.25f, sz.z);
            }
            else
            {
                _spineAxis = 0; _latAxis = 2; _vertAxis = 1;
                _spineMin = b.min.x; _spineSpan = Mathf.Max(0.25f, sz.x);
            }

            // Expand mesh bounds generously once so live wave never frustum-culls!
            b.Expand(new Vector3(0.85f, 0.85f, 0.85f));
            _runtimeMesh.bounds = b;
            _mf.sharedMesh = _runtimeMesh;
            _vertexWaveReady = true;
        }

        public void SetFlightInputs(float steerBank, float airspeedNorm)
        {
            _steerBank = Mathf.Clamp(steerBank, -1.5f, 1.5f);
            _airspeedNorm = Mathf.Clamp(airspeedNorm, 0.45f, 2.2f);
        }

        public void PulseTugWhip(float strength = 1.0f)
        {
            _tugPulse = Mathf.Clamp(_tugPulse + strength, 0f, 1.6f);
        }

        private void LateUpdate()
        {
            float dt = Time.deltaTime;
            _tugPulse = Mathf.Max(0f, _tugPulse - dt * 2.4f);
            float spd = waveSpeed * Mathf.Lerp(0.78f, 1.38f, Mathf.Clamp01(_airspeedNorm * 0.65f)) + _tugPulse * 4.5f;
            _phase += dt * spd;

            // Gentle root pivot reaction to bank drag + vertical breeze lift
            float rootYaw   = -_steerBank * 14.5f + Mathf.Sin(_phase * 0.62f) * 4.5f;
            float rootPitch = Mathf.Sin(_phase * 0.85f + 0.6f) * 3.8f + _tugPulse * 6.0f;
            float rootRoll  = _steerBank * 11.0f + Mathf.Cos(_phase * 0.70f) * 5.0f;
            transform.localRotation = Quaternion.Euler(
                baseLocalEuler.x + rootPitch,
                baseLocalEuler.y + rootYaw,
                baseLocalEuler.z + rootRoll);

            if (!_vertexWaveReady) return;

            float latGain  = lateralAmp * (0.85f + 0.35f * _airspeedNorm + 0.45f * _tugPulse);
            float vertGain = verticalAmp * (0.85f + 0.28f * _airspeedNorm + 0.42f * _tugPulse);
            float flutGain = bowFlutterAmp * (1.0f + 0.75f * _tugPulse);
            float bankDrag = -_steerBank * 0.28f;

            for (int i = 0; i < _baseVerts.Length; i++)
            {
                Vector3 v = _baseVerts[i];
                float along = _spineAxis == 1 ? v.y : (_spineAxis == 2 ? v.z : v.x);
                float u = Mathf.Clamp01((along - _spineMin) / _spineSpan);

                // Pinned strictly at u = 0.0 (tail tie knot) -> full progressive traveling wave toward trailing bows!
                float env = u * Mathf.Sqrt(u); // u^1.5 smooth zero-slope root anchor
                float kPhase = u * 6.8f - _phase;
                float latOff = (Mathf.Sin(kPhase) * latGain
                              + Mathf.Sin(u * 14.2f - _phase * 1.85f) * flutGain
                              + bankDrag) * env;
                float vertOff = (Mathf.Cos(u * 5.4f - _phase * 1.22f + 0.7f) * vertGain
                               + Mathf.Sin(u * 12.6f - _phase * 2.05f) * (flutGain * 0.65f)) * env;

                // Subtle lateral bow-wing twist shimmer proportional to distance from center spine
                float latCoord = _latAxis == 0 ? v.x : v.z;
                float bowWingShimmer = Mathf.Sin(u * 16.5f - _phase * 2.2f) * (latCoord * 0.24f) * (0.35f + 0.65f * u);
                vertOff += bowWingShimmer;

                if (_latAxis == 0) v.x += latOff; else v.z += latOff;
                if (_vertAxis == 2) v.z += vertOff; else v.y += vertOff;
                _workVerts[i] = v;
            }

            _runtimeMesh.vertices = _workVerts;
        }

        private void OnDestroy()
        {
            if (_runtimeMesh != null) Destroy(_runtimeMesh);
        }
    }

    /// <summary>
    /// Live aerodynamic bamboo-spar flex, banking roll lead, gust pitch breathing & Filipino 'hele-hele'
    /// pull-tug response on the overhead Saranggola kite assembly!
    /// </summary>
    public class InggoKiteAeroFlex : MonoBehaviour
    {
        public Transform VisualRig { get; private set; }
        public Transform BridleAnchor { get; private set; }
        public InggoKiteBuntotWave BuntotWave { get; private set; }

        private float _targetSteer;
        private float _smoothSteer;
        private float _targetClimb;
        private float _smoothClimb;
        private float _tugKick;
        private float _airspeed = 1.0f;

        public void Initialize(Transform visualRig, Transform bridleAnchor, InggoKiteBuntotWave buntotWave)
        {
            VisualRig = visualRig;
            BridleAnchor = bridleAnchor;
            BuntotWave = buntotWave;
        }

        public void SetFlightTelemetry(float steerBank, float climbNorm, float airspeedNorm)
        {
            _targetSteer = Mathf.Clamp(steerBank, -1.2f, 1.2f);
            _targetClimb = Mathf.Clamp(climbNorm, -1.0f, 1.0f);
            _airspeed = Mathf.Clamp(airspeedNorm, 0.5f, 2.0f);
            if (BuntotWave != null) BuntotWave.SetFlightInputs(_smoothSteer, _airspeed);
        }

        public void TriggerHeleHeleTug(float strength = 1.0f)
        {
            _tugKick = Mathf.Clamp(_tugKick + strength, 0f, 1.5f);
            if (BuntotWave != null) BuntotWave.PulseTugWhip(strength);
        }

        private void LateUpdate()
        {
            if (VisualRig == null) return;
            float dt = Time.deltaTime;
            _smoothSteer = Mathf.Lerp(_smoothSteer, _targetSteer, 1f - Mathf.Exp(-dt * 9.5f));
            _smoothClimb = Mathf.Lerp(_smoothClimb, _targetClimb, 1f - Mathf.Exp(-dt * 8.0f));
            _tugKick = Mathf.Max(0f, _tugKick - dt * 3.8f);

            float t = Time.time;
            // Responsive aerodynamic banking roll + gust lift pitch + crisp hele-hele tug nose-up!
            float pitchGust = -_smoothClimb * 7.5f - _tugKick * 8.5f + Mathf.Sin(t * 6.2f) * (1.8f + 1.2f * _airspeed);
            float rollBank  = -_smoothSteer * 11.5f + Mathf.Cos(t * 4.8f) * 1.9f;
            float yawLead   = _smoothSteer * 5.0f;
            VisualRig.localRotation = Quaternion.Euler(pitchGust, yawLead, rollBank);

            // Subtle elastic bamboo pakpak cross-spar camber flex under Manila wind load (zero hand/hair clipping!)
            float sailPulse = Mathf.Sin(t * 17.5f) * (0.008f + 0.012f * _tugKick);
            float bowFlexX  = 1.0f - 0.016f * _tugKick - sailPulse * 0.5f;
            float bowFlexY  = 1.0f + 0.028f * _tugKick + sailPulse;
            VisualRig.localScale = new Vector3(bowFlexX, bowFlexY, 1.0f);

            if (BuntotWave != null) BuntotWave.SetFlightInputs(_smoothSteer, _airspeed);
        }
    }

    /// <summary>
    /// Live Filipino wooden Karete wrist-reel controller:
    /// - Spins child SM_Prop_KiteReel_Spinner (wooden spool + coiled twine + side crank) around its exact metal axle!
    /// - Supports hele-hele pull-tug spin bursts, glide payout, and snappy landing rewind!
    /// - Draws a clean taut cream-twine 'tali' kite string from the reel guide eyelet up to the Saranggola bridle!
    /// </summary>
    public class InggoKiteReelAnimator : MonoBehaviour
    {
        private Transform _spinnerTr;
        private Transform _eyeletAnchor;
        private LineRenderer _taliLine;
        private Material _taliMat;
        private readonly Vector3[] _taliPts = new Vector3[10];

        private float _targetSpinDegPerSec;
        private float _currentSpinDegPerSec;
        private float _burstSpinDegPerSec;
        private float _burstTimer;
        private Transform _activeBridleTarget;
        private bool _showTali;
        private bool _drivenExternally;

        public void Initialize()
        {
            // Locate exact child spinner exported from Blender 5.3 (SM_Prop_KiteReel_Spinner)!
            foreach (var tr in GetComponentsInChildren<Transform>(true))
            {
                if (tr.name.Contains("Spinner"))
                {
                    _spinnerTr = tr;
                    break;
                }
            }

            // Guide eyelet anchor positioned right at the bottom eyelet of the turquoise frame
            var eyeletGo = new GameObject("ReelEyeletAnchor");
            eyeletGo.transform.SetParent(transform, false);
            eyeletGo.transform.localPosition = new Vector3(0f, -0.024f, 0.044f);
            _eyeletAnchor = eyeletGo.transform;

            // Taut natural Filipino cotton kite-twine ('tali') connecting Karete eyelet -> Saranggola bridle!
            var taliGo = new GameObject("FX_Inggo_KiteTaliString");
            taliGo.transform.SetParent(transform, false);
            _taliLine = taliGo.AddComponent<LineRenderer>();
            _taliLine.useWorldSpace = true;
            _taliLine.positionCount = _taliPts.Length;
            _taliLine.startWidth = 0.0085f;
            _taliLine.endWidth = 0.0065f;
            _taliLine.numCapVertices = 2;
            _taliLine.numCornerVertices = 2;
            _taliLine.shadowCastingMode = ShadowCastingMode.Off;
            _taliLine.receiveShadows = false;
            _taliMat = InggoVFXFactory.CreateTrajectoryLineMat();
            _taliLine.sharedMaterial = _taliMat;

            var grad = new Gradient();
            grad.SetKeys(
                new[]
                {
                    new GradientColorKey(new Color(0.95f, 0.90f, 0.76f, 1f), 0f),
                    new GradientColorKey(new Color(0.99f, 0.96f, 0.86f, 1f), 1f),
                },
                new[]
                {
                    new GradientAlphaKey(0.92f, 0f),
                    new GradientAlphaKey(0.84f, 1f),
                });
            _taliLine.colorGradient = grad;
            _taliLine.enabled = false;
        }

        public void SetReelState(float spinDegPerSec, Transform bridleTarget, bool showTali, bool drivenExternally = false)
        {
            _targetSpinDegPerSec = spinDegPerSec;
            _activeBridleTarget = bridleTarget;
            _showTali = showTali && bridleTarget != null;
            _drivenExternally = drivenExternally;
            if (_taliLine != null && !_showTali) _taliLine.enabled = false;
        }

        public void PulseTugBurst(float burstSpinDegPerSec, float duration = 0.24f)
        {
            _burstSpinDegPerSec = burstSpinDegPerSec;
            _burstTimer = Mathf.Max(_burstTimer, duration);
        }

        private void LateUpdate()
        {
            if (!_drivenExternally)
                TickVisuals(Time.deltaTime);
        }

        public void TickVisuals(float dt)
        {
            float wantSpin = _targetSpinDegPerSec;
            if (_burstTimer > 0f)
            {
                _burstTimer = Mathf.Max(0f, _burstTimer - dt);
                wantSpin += _burstSpinDegPerSec;
            }
            _currentSpinDegPerSec = Mathf.Lerp(_currentSpinDegPerSec, wantSpin, 1f - Mathf.Exp(-dt * 14f));

            if (_spinnerTr != null && Mathf.Abs(_currentSpinDegPerSec) > 0.5f)
            {
                // Local X axis is the exact coaxial spool/crank metal axle verified in SM_Prop_KiteReel.fbx!
                _spinnerTr.Rotate(_currentSpinDegPerSec * dt, 0f, 0f, Space.Self);
            }

            if (_taliLine != null)
            {
                bool active = _showTali && _activeBridleTarget != null && _activeBridleTarget.gameObject.activeInHierarchy;
                _taliLine.enabled = active;
                if (active)
                {
                    Vector3 p0 = _eyeletAnchor != null ? _eyeletAnchor.position : transform.position;
                    Vector3 p1 = _activeBridleTarget.position;
                    float tautness = _burstTimer > 0f ? 0.006f : 0.022f; // snaps razor-taut on tug beats!
                    float vib = Mathf.Sin(Time.time * 28f) * (_burstTimer > 0f ? 0.005f : 0.0015f);
                    Vector3 side = Vector3.Cross((p1 - p0).normalized, Vector3.up);
                    if (side.sqrMagnitude < 1e-4f) side = Vector3.right;
                    side.Normalize();

                    for (int i = 0; i < _taliPts.Length; i++)
                    {
                        float u = i / (float)(_taliPts.Length - 1);
                        float arch = Mathf.Sin(u * Mathf.PI);
                        Vector3 pt = Vector3.Lerp(p0, p1, u);
                        pt += Vector3.down * (tautness * arch) + side * (vib * arch);
                        _taliPts[i] = pt;
                    }
                    _taliLine.SetPositions(_taliPts);
                }
            }
        }

        private void OnDestroy()
        {
            if (_taliMat != null) Destroy(_taliMat);
        }
    }

    public class InggoPreviewRingHandle : MonoBehaviour
    {
        public Material matOuter;
        public Material matInner;
        private bool _isGold;
        private Vector3 _baseScale;
        private bool _hasBaseScale;

        public void SetGold(bool isGold)
        {
            _isGold = isGold;
            if (matOuter != null)
            {
                if (matOuter.HasProperty("_ChalkColor"))
                    matOuter.SetColor("_ChalkColor", isGold ? InggoVFXFactory.ColCreamGold : InggoVFXFactory.ColSkyBright);
                if (matOuter.HasProperty("_RiftColor"))
                    matOuter.SetColor("_RiftColor", isGold ? InggoVFXFactory.ColSunGold : InggoVFXFactory.ColSkyCerulean);
                if (matOuter.HasProperty("_Strength"))
                    matOuter.SetFloat("_Strength", isGold ? 1.44f : 1.28f);
            }
            if (matInner != null)
            {
                if (matInner.HasProperty("_ChalkColor"))
                    matInner.SetColor("_ChalkColor", isGold ? Color.white : InggoVFXFactory.ColCreamGold);
                if (matInner.HasProperty("_RiftColor"))
                    matInner.SetColor("_RiftColor", isGold ? InggoVFXFactory.ColPaperCoral : InggoVFXFactory.ColSunGold);
                if (matInner.HasProperty("_Strength"))
                    matInner.SetFloat("_Strength", isGold ? 1.50f : 1.32f);
            }
        }

        private void Update()
        {
            if (!_hasBaseScale)
            {
                _baseScale = transform.localScale;
                _hasBaseScale = true;
            }
            transform.Rotate(0f, (_isGold ? 54f : 30f) * Time.deltaTime, 0f, Space.Self);
            float pulse = 1.0f + (_isGold ? 0.032f : 0.018f) * Mathf.Sin(Time.time * (_isGold ? 6.2f : 3.8f));
            transform.localScale = _baseScale * pulse;
        }

        private void OnDestroy()
        {
            if (matOuter != null) Destroy(matOuter);
            if (matInner != null) Destroy(matInner);
        }
    }

    public class InggoSlipstreamWakeSpin : MonoBehaviour
    {
        private Material[] _ownedMats;
        private float _spinDegPerSec = 180f;

        public void Init(Material[] mats, float spinDegPerSec)
        {
            _ownedMats = mats;
            _spinDegPerSec = spinDegPerSec;
        }

        private void Update()
        {
            transform.Rotate(0f, 0f, _spinDegPerSec * Time.deltaTime, Space.Self);
        }

        private void OnDestroy()
        {
            if (_ownedMats == null) return;
            for (int i = 0; i < _ownedMats.Length; i++)
                if (_ownedMats[i] != null) Destroy(_ownedMats[i]);
        }
    }

    public class InggoBurstFXRunner : MonoBehaviour
    {
        private Transform _ringTr;
        private Transform _scrapsTr;
        private Material[] _ribbonMats;
        private float[] _ribbonBaseAlphas;
        private Material _scrapsMat;
        private Light _light;
        private float _elapsed;
        private float _duration;
        private float _ringS0, _ringS1;
        private float _scrapsS0, _scrapsS1;
        private float _peakLight;
        private Vector3 _driftVel;
        private float _spinY;

        public void Init(
            Transform ringTr, Transform scrapsTr, Material[] ribbonMats, Material scrapsMat, Light light,
            float duration, float ringScaleStart, float ringScaleEnd,
            float scrapsScaleStart, float scrapsScaleEnd, float peakLight,
            Vector3 driftVelocity, float spinSpeedY)
        {
            _ringTr = ringTr;
            _scrapsTr = scrapsTr;
            _ribbonMats = ribbonMats;
            _scrapsMat = scrapsMat;
            _light = light;
            _duration = Mathf.Max(0.15f, duration);
            _ringS0 = ringScaleStart;
            _ringS1 = ringScaleEnd;
            _scrapsS0 = scrapsScaleStart;
            _scrapsS1 = scrapsScaleEnd;
            _peakLight = peakLight;
            _driftVel = driftVelocity;
            _spinY = spinSpeedY;

            if (_ribbonMats != null)
            {
                _ribbonBaseAlphas = new float[_ribbonMats.Length];
                for (int i = 0; i < _ribbonMats.Length; i++)
                    _ribbonBaseAlphas[i] = (_ribbonMats[i] != null && _ribbonMats[i].HasProperty("_Alpha"))
                        ? _ribbonMats[i].GetFloat("_Alpha") : 0.8f;
            }
            if (_ringTr != null) _ringTr.localScale = Vector3.one * _ringS0;
            if (_scrapsTr != null) _scrapsTr.localScale = Vector3.one * _scrapsS0;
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

            // Valorant/Deadlock 3-stage timing curve:
            //   0%..10% : Explosive fast-in snap pop
            //  10%..26% : Clean punchy peak silhouette hold
            //  26%..100%: Exponential slow-out fade clearing sightlines fast!
            float u = Mathf.Clamp01(_elapsed / _duration);
            float easeOut = 1f - Mathf.Pow(1f - u, 3.0f);
            float env;
            if (u < 0.10f)
                env = Mathf.Pow(u / 0.10f, 0.55f);
            else if (u < 0.26f)
                env = 1.0f;
            else
                env = Mathf.Pow(1f - Mathf.Clamp01((u - 0.26f) / 0.74f), 1.85f);

            transform.position += _driftVel * ((1f - 0.65f * u) * dt);

            if (_ringTr != null)
            {
                float rs = Mathf.Lerp(_ringS0, _ringS1, easeOut);
                _ringTr.localScale = new Vector3(rs, rs * Mathf.Lerp(0.88f, 1.06f, easeOut), rs);
            }
            if (_scrapsTr != null)
            {
                float ss = Mathf.Lerp(_scrapsS0, _scrapsS1, easeOut);
                _scrapsTr.localScale = Vector3.one * ss;
                _scrapsTr.Rotate(38f * dt, _spinY * dt, -28f * dt, Space.Self);
            }
            if (_ribbonMats != null)
            {
                for (int i = 0; i < _ribbonMats.Length; i++)
                {
                    var m = _ribbonMats[i];
                    if (m == null) continue;
                    float a = _ribbonBaseAlphas[i] * env;
                    if (m.HasProperty("_Alpha")) m.SetFloat("_Alpha", a);
                }
            }
            if (_scrapsMat != null)
            {
                float scrapEnv = u < 0.12f
                    ? Mathf.Pow(u / 0.12f, 0.6f)
                    : Mathf.Pow(1f - Mathf.Clamp01((u - 0.34f) / 0.66f), 1.6f);
                Color c = new Color(1f, 1f, 1f, Mathf.Clamp01(scrapEnv));
                if (_scrapsMat.HasProperty("_Color")) _scrapsMat.SetColor("_Color", c);
                if (_scrapsMat.HasProperty("_BaseColor")) _scrapsMat.SetColor("_BaseColor", c);
            }
            if (_light != null)
                _light.intensity = _peakLight * env * env;
        }

        private void OnDestroy()
        {
            if (_ribbonMats != null)
            {
                for (int i = 0; i < _ribbonMats.Length; i++)
                    if (_ribbonMats[i] != null) Destroy(_ribbonMats[i]);
            }
            if (_scrapsMat != null) Destroy(_scrapsMat);
        }
    }

    public class InggoThermalUpdraftRunner : MonoBehaviour
    {
        private Transform _swirlTr;
        private Material[] _mats;
        private float[] _baseAlphas;
        private Light _light;
        private float _elapsed;
        private float _duration;
        private float _peakLight;

        public void Init(Transform swirlTr, Material[] mats, Light light, float duration, float peakLight)
        {
            _swirlTr = swirlTr;
            _mats = mats;
            _light = light;
            _duration = Mathf.Max(0.45f, duration);
            _peakLight = peakLight;
            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                    _baseAlphas[i] = (_mats[i] != null && _mats[i].HasProperty("_Alpha"))
                        ? _mats[i].GetFloat("_Alpha") : 0.72f;
            }
            if (_swirlTr != null) _swirlTr.localScale = new Vector3(0.62f, 0.35f, 0.62f);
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

            // Snappy 0.10s vertical pop-in -> airy readable peak -> exponential slow-out upward dissipation!
            float u = Mathf.Clamp01(_elapsed / _duration);
            float popIn = Mathf.Pow(Mathf.Clamp01(_elapsed / 0.10f), 0.55f);
            float fadeOutT = Mathf.Clamp01((_elapsed - (_duration - 0.34f)) / 0.34f);
            float fadeOut = Mathf.Pow(1f - fadeOutT, 1.85f);
            float env = popIn * fadeOut;

            if (_swirlTr != null)
            {
                _swirlTr.Rotate(0f, 138f * dt, 0f, Space.Self);
                float xz = Mathf.Lerp(0.64f, 1.08f, 1f - Mathf.Pow(1f - popIn, 2.2f)) * (1f + 0.035f * Mathf.Sin(Time.time * 6.5f));
                float ySnap = u < 0.18f
                    ? Mathf.Lerp(0.32f, 1.14f, Mathf.SmoothStep(0f, 1f, u / 0.18f))
                    : Mathf.Lerp(1.14f, 1.05f, Mathf.Clamp01((u - 0.18f) / 0.82f));
                _swirlTr.localScale = new Vector3(xz, ySnap, xz);
                _swirlTr.localPosition = new Vector3(0f, 0.28f * u, 0f);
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
                _light.intensity = _peakLight * env;
        }

        private void OnDestroy()
        {
            if (_mats == null) return;
            for (int i = 0; i < _mats.Length; i++)
                if (_mats[i] != null) Destroy(_mats[i]);
        }
    }

    /// <summary>
    /// C03_Inggo Saranggola Mark Handle:
    /// - Rotating SM_FX_Inggo_TargetMarkHalo (sky-gold breeze arcs + 3 colorful folded-paper chevron tags) above shoulders
    /// - Warm sky-gold through-wall reveal silhouette cloned onto the bot's active SkinnedMeshRenderers!
    /// </summary>
    public class InggoTargetMarkHandle : MonoBehaviour
    {
        private BlendTargetBot _bot;
        private GameObject _root;
        private GameObject _haloGo;
        private Material _silMat;
        private Material _haloGoldMat;
        private Material _haloSkyMat;
        private Material _haloTagMat;
        private float _elapsed;
        private float _duration;

        public void Initialize(BlendTargetBot bot, float duration, GameObject haloPrefab)
        {
            _bot = bot;
            _duration = Mathf.Max(0.4f, duration);
            _elapsed = 0f;

            _root = new GameObject("Inggo_TargetMark_Root");
            _root.transform.SetParent(bot.transform, false);

            // Through-wall sky-gold reveal silhouette (balanced 0.72 alpha so enemy hitbox stays crisp!)
            _silMat = KardingVFXFactory.CreateWallRevealMat(
                new Color(0.22f, 0.80f, 1.00f),
                new Color(1.00f, 0.84f, 0.28f),
                2.25f, 0.72f, 0f, scanlineAmt: 0.0f);

            var srcSmrs = _bot.GetComponentsInChildren<SkinnedMeshRenderer>(false);
            foreach (var src in srcSmrs)
            {
                if (src == null || src.sharedMesh == null) continue;
                if (src.transform.IsChildOf(_root.transform)) continue;
                if (src.name.Contains("LOD1") || src.name.Contains("LOD2")) continue;

                var cloneGo = new GameObject("InggoMarkSil_" + src.name);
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

            // Rotating Target Mark Halo cleanly elevated above head (y=1.12m -> zero headshot occlusion!)
            if (haloPrefab != null)
            {
                _haloGo = InggoVFXFactory.InstantiateWrapped("FX_Inggo_TargetMarkHalo_Live", haloPrefab, _root.transform);
                _haloGo.transform.localPosition = new Vector3(0f, 1.12f, 0f);
                _haloGo.transform.localScale = Vector3.one * 0.90f;

                _haloGoldMat = InggoVFXFactory.CreateBreezeRibbonMat(InggoVFXFactory.ColSunGold, InggoVFXFactory.ColCreamGold, 1.38f, 0.76f, 1.55f);
                _haloSkyMat  = InggoVFXFactory.CreateBreezeRibbonMat(InggoVFXFactory.ColSkyCerulean, InggoVFXFactory.ColSkyBright, 1.32f, 0.70f, 1.65f);
                _haloTagMat  = InggoVFXFactory.CreateVertexColorMat(opaque: true, Color.white);

                foreach (var r in _haloGo.GetComponentsInChildren<Renderer>(true))
                {
                    int cnt = Mathf.Max(1, r.sharedMaterials.Length);
                    var assigned = new Material[cnt];
                    for (int i = 0; i < cnt; i++)
                        assigned[i] = i == 0 ? _haloGoldMat : (i == 1 ? _haloSkyMat : _haloTagMat);
                    r.sharedMaterials = assigned;
                    r.shadowCastingMode = ShadowCastingMode.Off;
                    r.receiveShadows = false;
                }
            }
        }

        public void Refresh(float duration)
        {
            _duration = Mathf.Max(0.4f, duration);
            _elapsed = 0f;
        }

        private void Update()
        {
            if (_bot == null || !_bot.IsAlive || !_bot.IsMarkedByInggo)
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

            float fadeIn = Mathf.Clamp01(_elapsed / 0.11f);
            float rem = _duration - _elapsed;
            float fadeOut = Mathf.Pow(1f - Mathf.Clamp01((_elapsed - (_duration - 0.30f)) / 0.30f), 1.65f);
            float env = fadeIn * fadeOut;
            // Subtle urgent expiry flicker during final 0.85s so player knows when homing window closes!
            float pulseFreq = rem < 0.85f ? 14.5f : 5.5f;
            float pulseAmp  = rem < 0.85f ? 0.16f : 0.08f;
            float pulse = (1.0f - pulseAmp) + pulseAmp * Mathf.Sin(Time.time * pulseFreq);

            if (_silMat != null && _silMat.HasProperty("_Alpha"))
                _silMat.SetFloat("_Alpha", 0.72f * env * pulse);

            if (_haloGo != null)
            {
                _haloGo.transform.Rotate(0f, (rem < 0.85f ? 155f : 102f) * Time.deltaTime, 0f, Space.Self);
                _haloGo.transform.localPosition = new Vector3(0f, 1.12f + 0.036f * Mathf.Sin(Time.time * 4.2f), 0f);
                // Crisp lock-on overshoot pop (0.42 -> 1.16 -> 0.90) on first 0.18s!
                float popScale;
                if (_elapsed < 0.09f)
                    popScale = Mathf.Lerp(0.42f, 1.16f, Mathf.SmoothStep(0f, 1f, _elapsed / 0.09f));
                else if (_elapsed < 0.20f)
                    popScale = Mathf.Lerp(1.16f, 0.90f, Mathf.SmoothStep(0f, 1f, (_elapsed - 0.09f) / 0.11f));
                else
                    popScale = 0.90f * (0.96f + 0.04f * pulse);
                _haloGo.transform.localScale = Vector3.one * popScale;
            }

            if (_haloGoldMat != null && _haloGoldMat.HasProperty("_Alpha"))
                _haloGoldMat.SetFloat("_Alpha", 0.76f * env);
            if (_haloSkyMat != null && _haloSkyMat.HasProperty("_Alpha"))
                _haloSkyMat.SetFloat("_Alpha", 0.70f * env);
        }

        private void OnDestroy()
        {
            if (_root != null) Destroy(_root);
            if (_silMat != null) Destroy(_silMat);
            if (_haloGoldMat != null) Destroy(_haloGoldMat);
            if (_haloSkyMat != null) Destroy(_haloSkyMat);
            if (_haloTagMat != null) Destroy(_haloTagMat);
        }
    }

    // =========================================================================
    // PROCEDURAL AUDIO SYNTHESIZER (PAPER FLICK, KITE WHOOSH, UPDRAFT, CHIMES!)
    // =========================================================================

    public static class InggoAudioSynth
    {
        private const int SR = 22050;
        private static AudioClip _clipPaperEquip;
        private static AudioClip _clipPaperThrow;
        private static AudioClip _clipKiteLaunch;
        private static AudioClip _clipKiteLand;
        private static AudioClip _clipUpdraft;
        private static AudioClip _clipMarkChime;
        private static AudioClip _clipPaperPop;
        private static AudioClip _clipHomingPop;
        private static AudioClip _clipReelRatchet;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetClips()
        {
            _clipPaperEquip = _clipPaperThrow = _clipKiteLaunch = _clipKiteLand = null;
            _clipUpdraft = _clipMarkChime = _clipPaperPop = _clipHomingPop = _clipReelRatchet = null;
        }

        private static AudioClip MakeClip(string name, float dur, System.Func<float, float> fn)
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
            float v = Mathf.Sin(t * 14923.7f) * 43758.5453f;
            return (v - Mathf.Floor(v)) * 2f - 1f;
        }

        public static void PlayPaperEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipPaperEquip == null)
            {
                _clipPaperEquip = MakeClip("InggoPaperEquip", 0.14f, t =>
                {
                    float env = Mathf.Exp(-t * 24f);
                    float crisp = PseudoNoise(t) * 0.42f * Mathf.Sin(t * 2f * Mathf.PI * 36f);
                    float flick = Mathf.Sin(t * 2f * Mathf.PI * (680f + t * 1400f)) * 0.36f;
                    return (crisp + flick) * env;
                });
            }
            src.PlayOneShot(_clipPaperEquip, 0.65f);
        }

        public static void PlayPaperThrow(AudioSource src)
        {
            if (src == null) return;
            if (_clipPaperThrow == null)
            {
                _clipPaperThrow = MakeClip("InggoPaperThrow", 0.34f, t =>
                {
                    float gustEnv = Mathf.Sin(Mathf.Clamp01(t / 0.34f) * Mathf.PI) * Mathf.Exp(-t * 4.5f);
                    float snap = Mathf.Sin(t * 2f * Mathf.PI * (920f - t * 1650f)) * Mathf.Exp(-t * 22f) * 0.50f;
                    float breeze = (PseudoNoise(t) * 0.34f + Mathf.Sin(t * 2f * Mathf.PI * (240f + t * 480f)) * 0.32f) * gustEnv;
                    return snap + breeze;
                });
            }
            src.PlayOneShot(_clipPaperThrow, 0.80f);
        }

        public static void PlayKiteLaunch(AudioSource src)
        {
            if (src == null) return;
            if (_clipKiteLaunch == null)
            {
                _clipKiteLaunch = MakeClip("InggoKiteLaunch", 0.46f, t =>
                {
                    float bamboo = Mathf.Sin(t * 2f * Mathf.PI * (420f + t * 280f)) * Mathf.Exp(-t * 16f) * 0.48f;
                    float whooshEnv = Mathf.Sin(Mathf.Clamp01(t / 0.46f) * Mathf.PI);
                    float wind = (PseudoNoise(t) * 0.28f + Mathf.Sin(t * 2f * Mathf.PI * (180f + t * 520f)) * 0.30f) * whooshEnv * 0.85f;
                    return bamboo + wind;
                });
            }
            src.PlayOneShot(_clipKiteLaunch, 0.82f);
        }

        public static void PlayKiteLand(AudioSource src)
        {
            if (src == null) return;
            if (_clipKiteLand == null)
            {
                _clipKiteLand = MakeClip("InggoKiteLand", 0.24f, t =>
                {
                    float thump = Mathf.Sin(t * 2f * Mathf.PI * (155f * Mathf.Exp(-t * 8f))) * Mathf.Exp(-t * 15f) * 0.55f;
                    float furl  = PseudoNoise(t) * 0.24f * Mathf.Exp(-t * 14f);
                    return thump + furl;
                });
            }
            src.PlayOneShot(_clipKiteLand, 0.72f);
        }

        public static void PlayThermalUpdraft(AudioSource src)
        {
            if (src == null) return;
            if (_clipUpdraft == null)
            {
                _clipUpdraft = MakeClip("InggoThermalUpdraft", 0.68f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.68f);
                    float env = Mathf.Sin(u * Mathf.PI);
                    float swell = Mathf.Sin(t * 2f * Mathf.PI * (220f + u * 560f)) * 0.34f
                                + Mathf.Sin(t * 2f * Mathf.PI * (330f + u * 840f)) * 0.22f;
                    float air = PseudoNoise(t) * 0.22f * env;
                    return (swell * env + air) * 0.88f;
                });
            }
            src.PlayOneShot(_clipUpdraft, 0.85f);
        }

        public static void PlayTargetMarkChime(AudioSource src)
        {
            if (src == null) return;
            if (_clipMarkChime == null)
            {
                _clipMarkChime = MakeClip("InggoMarkChime", 0.36f, t =>
                {
                    float note1 = Mathf.Sin(t * 2f * Mathf.PI * 1046.5f) * Mathf.Exp(-t * 14f) * 0.48f;
                    float t2 = Mathf.Max(0f, t - 0.075f);
                    float note2 = (t >= 0.075f ? Mathf.Sin(t2 * 2f * Mathf.PI * 1568.0f) * Mathf.Exp(-t2 * 11f) * 0.54f : 0f);
                    return note1 + note2;
                });
            }
            src.PlayOneShot(_clipMarkChime, 0.82f);
        }

        public static void PlayPaperImpactPop(AudioSource src)
        {
            if (src == null) return;
            if (_clipPaperPop == null)
            {
                _clipPaperPop = MakeClip("InggoPaperPop", 0.20f, t =>
                {
                    float pop = Mathf.Sin(t * 2f * Mathf.PI * (520f * Mathf.Exp(-t * 14f))) * Mathf.Exp(-t * 20f) * 0.65f;
                    float flutter = PseudoNoise(t) * 0.26f * Mathf.Exp(-t * 16f);
                    return pop + flutter;
                });
            }
            src.PlayOneShot(_clipPaperPop, 0.78f);
        }

        public static void PlayHomingLockPop(AudioSource src)
        {
            if (src == null) return;
            if (_clipHomingPop == null)
            {
                _clipHomingPop = MakeClip("InggoHomingPop", 0.30f, t =>
                {
                    float chime = (Mathf.Sin(t * 2f * Mathf.PI * 1318.5f) + 0.6f * Mathf.Sin(t * 2f * Mathf.PI * 1975.5f)) * Mathf.Exp(-t * 12f) * 0.42f;
                    float pop   = Mathf.Sin(t * 2f * Mathf.PI * (380f * Mathf.Exp(-t * 10f))) * Mathf.Exp(-t * 18f) * 0.45f;
                    return chime + pop;
                });
            }
            src.PlayOneShot(_clipHomingPop, 0.85f);
        }

        public static void PlayKareteReelRatchet(AudioSource src, float volume = 0.42f)
        {
            if (src == null) return;
            if (_clipReelRatchet == null)
            {
                _clipReelRatchet = MakeClip("InggoKareteReelRatchet", 0.22f, t =>
                {
                    // Rapid crisp wooden Filipino karete spool clicks + light twine whirr!
                    float env = Mathf.Sin(Mathf.Clamp01(t / 0.22f) * Mathf.PI) * Mathf.Exp(-t * 3.5f);
                    float clickTrain = Mathf.Pow(Mathf.Max(0f, Mathf.Sin(t * 2f * Mathf.PI * 46f)), 6f);
                    float woodTap = Mathf.Sin(t * 2f * Mathf.PI * 1120f) * clickTrain * 0.58f;
                    float twineWhirr = PseudoNoise(t) * 0.14f;
                    return (woodTap + twineWhirr) * env;
                });
            }
            src.PlayOneShot(_clipReelRatchet, volume);
        }
    }
}
