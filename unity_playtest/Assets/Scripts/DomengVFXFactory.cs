using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kalyeah.Playtest
{
    /// <summary>
    /// 1:1 Blender-Faithful Authentic Filipino Street-Craft Props, Reused 2K PBR Inflatable Playhorse &
    /// Upgraded Pulbos Smoke Ultimate VFX Factory for Hero #9 (Grand Finale): C12_Domeng
    /// (Controller — Hilahang Lubid Tug Hook / Kabayo-Kabayuhan Hobby Horse Charge / Baby Powder Ult)!
    ///
    /// Loads and binds:
    /// - Reused 2K PBR Inflatable Playhorse (SK_Prop_InflatableHorse + T_InflatableHorse_BC/N/ORM) at exact
    ///   Blender-verified HORSE_MOUNT_OFFSET = (0, 0, +0.056m) facing Unity +Z natively (0.0mm BVH penetration!)
    /// - Reused legacy Pulbos smoke stack (KALYEAH/PulboToonSmokeURP + T_PulboMistPuff_v2) upgraded to a towering
    ///   26-lobe 8.0m radius (16m wide) 12.0s Viper's-Pit-scale Powder Puff dome with inside-cloud vision block +
    ///   5 dmg/sec + shared Target_Pulbos_Cough!
    /// - All 8 new Blender FBX meshes (SM_Prop_LubidRopeCoil, SM_Prop_LubidHookEnd, SM_Prop_DomengPulbosBottle,
    ///   SM_FX_Domeng_PulbosCloudLobe, SM_FX_Domeng_PulbosPerimeter, SM_FX_Domeng_LubidYankBurst,
    ///   SM_FX_Domeng_KabayoSlamBurst, SM_FX_Domeng_GroundPreviewRing) with ALL 12 Blender submesh slots accurately
    ///   matched by exact name (AbacaRope, LubidRedCloth, PulbosBottleWhite, PulbosCapBlue, PulbosLabel,
    ///   PulbosCloudMat, ChalkTalcumRing, TalcumMistVeil, ChalkCrimsonRing, KineticBreezeArc, DustCloud, PreviewWash)
    ///   so ZERO grey fallback materials exist!
    /// </summary>
    public static class DomengVFXFactory
    {
        // Authentic Sunlit Manila Street-Craft, Inflatable Playhorse & Baby-Powder Palette for C12_Domeng!
        public static readonly Color ColAbacaHemp       = new Color(0.680f, 0.485f, 0.235f, 1.00f); // warm braided Manila abaca hemp
        public static readonly Color ColAbacaGold       = new Color(0.945f, 0.745f, 0.340f, 1.00f); // sunlit braided hemp highlight
        public static readonly Color ColLubidCrimson    = new Color(0.920f, 0.145f, 0.165f, 1.00f); // fiesta tug-of-war crimson cloth tie
        public static readonly Color ColLubidCrimsonDk  = new Color(0.480f, 0.045f, 0.065f, 1.00f); // shaded crimson cotton fold

        public static readonly Color ColHorseKellyGreen = new Color(0.240f, 0.840f, 0.340f, 1.00f); // glossy Kelly-green inflatable playhorse
        public static readonly Color ColHorseCherryRed  = new Color(0.945f, 0.210f, 0.200f, 1.00f); // cherry-red floral saddle accent
        public static readonly Color ColSunGold         = new Color(1.000f, 0.805f, 0.240f, 1.00f); // sunlit marigold / gold shock highlight

        public static readonly Color ColPulbosWhite     = new Color(0.985f, 0.992f, 1.000f, 1.00f); // crisp milk-white baby-powder bottle & chalk
        public static readonly Color ColPulbosSkyBlue   = new Color(0.320f, 0.740f, 0.980f, 1.00f); // classic pastel baby-powder sky blue
        public static readonly Color ColPulbosMid       = new Color(0.910f, 0.955f, 0.995f, 1.00f); // soft talcum midtone
        public static readonly Color ColPulbosShadow    = new Color(0.580f, 0.720f, 0.900f, 1.00f); // soft periwinkle talcum underside
        public static readonly Color ColPulbosRim       = new Color(1.000f, 0.975f, 0.885f, 1.00f); // sunlit talcum mist halo

        public static readonly Color ColDustCream       = new Color(0.985f, 0.935f, 0.820f, 1.00f); // sunlit street concrete dust crest
        public static readonly Color ColDustWarm        = new Color(0.680f, 0.545f, 0.390f, 1.00f); // warm concrete dust underside

        // Native Blender Asset Dimensions & Exact Verified Mount Constants (metres)
        public const float NATIVE_UNIT_RADIUS    = 2.00f; // PulbosPerimeter & GroundPreviewRing native radius
        public const float NATIVE_CLOUD_DIAMETER = 2.00f; // PulbosCloudLobe native diameter
        public static readonly Vector3 HORSE_MOUNT_OFFSET = new Vector3(0.000f, 0.000f, 0.056f);

        // Cached FBX Prefabs
        private static GameObject _prefabInflatableHorse;
        private static GameObject _prefabLubidRopeCoil;
        private static GameObject _prefabLubidHookEnd;
        private static GameObject _prefabPulbosBottle;
        private static GameObject _prefabPulbosCloudLobe;
        private static GameObject _prefabPulbosPerimeter;
        private static GameObject _prefabLubidYankBurst;
        private static GameObject _prefabKabayoSlamBurst;
        private static GameObject _prefabGroundPreviewRing;

        // Cached Textures
        private static Texture2D _texHorseBC;
        private static Texture2D _texHorseN;
        private static Texture2D _texHorseORM;
        private static Texture2D _texPulboMistPuff;
        private static Texture2D _texBraidedRope;

        public static Texture2D InflatableHorseOrmTexture
        {
            get { EnsureLoaded(); return _texHorseORM; }
        }

        // Cached URP Shaders (all registered in BlendPlaytestSceneBuilder.EnsureAlwaysIncludedVfxShaders)
        private static Shader _shPulboSmoke;
        private static Shader _shToonChar;
        private static Shader _shUrpLit;
        private static Shader _shCelVfx;
        private static Shader _shFluffyCloud;
        private static Shader _shChalkStroke;
        private static Shader _shMistAura;
        private static Shader _shParticlesUnlit;
        private static Shader _shSpritesDefault;
        private static Shader _shUnlitFallback;

        // Cached Shared Hero-Prop Materials (ZERO grey fallbacks!)
        private static Material _matInflatableHorse;
        private static Material _matAbacaRope;
        private static Material _matLubidRedCloth;
        private static Material _matPulbosBottleWhite;
        private static Material _matPulbosCapBlue;
        private static Material _matPulbosLabel;

        private static bool _loaded;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStaticsOnPlay()
        {
            _loaded = false;
            _prefabInflatableHorse = null;
            _prefabLubidRopeCoil = null;
            _prefabLubidHookEnd = null;
            _prefabPulbosBottle = null;
            _prefabPulbosCloudLobe = null;
            _prefabPulbosPerimeter = null;
            _prefabLubidYankBurst = null;
            _prefabKabayoSlamBurst = null;
            _prefabGroundPreviewRing = null;

            _texHorseBC = null;
            _texHorseN = null;
            _texHorseORM = null;
            _texPulboMistPuff = null;
            _texBraidedRope = null;

            _matInflatableHorse = null;
            _matAbacaRope = null;
            _matLubidRedCloth = null;
            _matPulbosBottleWhite = null;
            _matPulbosCapBlue = null;
            _matPulbosLabel = null;
        }

        public static void EnsureLoaded()
        {
            if (_loaded && _matAbacaRope != null) return;
            _loaded = true;

            // Load Reused Inflatable Playhorse + All 8 Domeng FBXs
            _prefabInflatableHorse   = Resources.Load<GameObject>("DomengVFX/SK_Prop_InflatableHorse");
            _prefabLubidRopeCoil     = Resources.Load<GameObject>("DomengVFX/SM_Prop_LubidRopeCoil");
            _prefabLubidHookEnd      = Resources.Load<GameObject>("DomengVFX/SM_Prop_LubidHookEnd");
            _prefabPulbosBottle      = Resources.Load<GameObject>("DomengVFX/SM_Prop_DomengPulbosBottle");
            _prefabPulbosCloudLobe   = Resources.Load<GameObject>("DomengVFX/SM_FX_Domeng_PulbosCloudLobe");
            _prefabPulbosPerimeter   = Resources.Load<GameObject>("DomengVFX/SM_FX_Domeng_PulbosPerimeter");
            _prefabLubidYankBurst    = Resources.Load<GameObject>("DomengVFX/SM_FX_Domeng_LubidYankBurst");
            _prefabKabayoSlamBurst   = Resources.Load<GameObject>("DomengVFX/SM_FX_Domeng_KabayoSlamBurst");
            _prefabGroundPreviewRing = Resources.Load<GameObject>("DomengVFX/SM_FX_Domeng_GroundPreviewRing");

            // Load Reused 2K PBR Inflatable Horse Maps & Legacy Pulbo Mist Puff Sprite
            _texHorseBC       = Resources.Load<Texture2D>("DomengVFX/Textures/T_InflatableHorse_BC");
            _texHorseN        = Resources.Load<Texture2D>("DomengVFX/Textures/T_InflatableHorse_N");
            _texHorseORM      = Resources.Load<Texture2D>("DomengVFX/Textures/T_InflatableHorse_ORM");
            _texPulboMistPuff = Resources.Load<Texture2D>("DomengVFX/Textures/T_PulboMistPuff_v2")
                             ?? CreateSoftBlobTexture(128);

            // Cache URP Shaders
            _shPulboSmoke     = Shader.Find("KALYEAH/PulboToonSmokeURP");
            _shToonChar       = Shader.Find("KALYEAH/ToonCharacterURP");
            _shUrpLit         = Shader.Find("Universal Render Pipeline/Lit");
            _shCelVfx         = Shader.Find("KALYEAH/NardaCelVFXURP");
            _shFluffyCloud    = Shader.Find("KALYEAH/NardaV5FluffyCloudURP");
            _shChalkStroke    = Shader.Find("KALYEAH/NardaChalkStrokeURP");
            _shMistAura       = Shader.Find("KALYEAH/JumongNaturalMistAuraURP");
            _shParticlesUnlit = Shader.Find("Universal Render Pipeline/Particles/Unlit");
            _shSpritesDefault = Shader.Find("Sprites/Default");
            _shUnlitFallback  = Shader.Find("Universal Render Pipeline/Unlit") ?? _shSpritesDefault;

            // --- Reused 2K PBR Inflatable Playhorse Material (Glossy Kelly-Green Vinyl + Cherry-Red Floral Saddle!) ---
            _matInflatableHorse = CreateInflatableHorseMaterial();

            // --- Slot 1: AbacaRope (SM_Prop_LubidRopeCoil & SM_Prop_LubidHookEnd) — NardaCelVFXURP Mode 0 Opaque ---
            _matAbacaRope = CreateVertexColorPropMat(
                "MAT_Prop_Domeng_AbacaRope",
                fallbackCol: ColAbacaHemp,
                coreTint: new Color(0.98f, 0.96f, 0.92f, 1f),
                midTint:  new Color(1.08f, 1.05f, 0.98f, 1f),
                rimTint:  new Color(1.24f, 1.18f, 1.04f, 1f),
                coreInt: 1.12f, midInt: 1.24f, rimInt: 1.44f,
                fresnelPow: 1.12f);

            // --- Slot 2: LubidRedCloth (SM_Prop_LubidRopeCoil & SM_Prop_LubidHookEnd) — ToonCharacterURP ---
            _matLubidRedCloth = CreateToonSolidMat(
                "MAT_Prop_Domeng_LubidRedCloth",
                baseCol: ColLubidCrimson,
                shadowTint: ColLubidCrimsonDk,
                rimCol: new Color(1.00f, 0.78f, 0.68f, 1f),
                emissionCol: new Color(0.10f, 0.02f, 0.02f, 1f),
                metallic: 0.00f, smoothness: 0.28f, specStrength: 0.42f, rimStrength: 0.74f,
                outlineWidth: 0.0010f, outlineCol: new Color(0.28f, 0.02f, 0.03f, 1f));

            // --- Slot 3: PulbosBottleWhite (SM_Prop_DomengPulbosBottle) — NardaCelVFXURP Mode 0 Opaque ---
            _matPulbosBottleWhite = CreateVertexColorPropMat(
                "MAT_Prop_Domeng_PulbosBottleWhite",
                fallbackCol: ColPulbosWhite,
                coreTint: new Color(0.98f, 0.99f, 1.00f, 1f),
                midTint:  new Color(1.06f, 1.08f, 1.10f, 1f),
                rimTint:  new Color(1.22f, 1.28f, 1.36f, 1f),
                coreInt: 1.14f, midInt: 1.26f, rimInt: 1.48f,
                fresnelPow: 1.18f);

            // --- Slot 4: PulbosCapBlue (SM_Prop_DomengPulbosBottle) — ToonCharacterURP ---
            _matPulbosCapBlue = CreateToonSolidMat(
                "MAT_Prop_Domeng_PulbosCapBlue",
                baseCol: ColPulbosSkyBlue,
                shadowTint: new Color(0.14f, 0.40f, 0.74f, 1f),
                rimCol: ColPulbosWhite,
                emissionCol: new Color(0.04f, 0.10f, 0.16f, 1f),
                metallic: 0.02f, smoothness: 0.68f, specStrength: 0.95f, rimStrength: 0.80f,
                outlineWidth: 0.0010f, outlineCol: new Color(0.08f, 0.22f, 0.42f, 1f));

            // --- Slot 5: PulbosLabel (SM_Prop_DomengPulbosBottle) — NardaCelVFXURP Mode 0 Opaque ---
            _matPulbosLabel = CreateVertexColorPropMat(
                "MAT_Prop_Domeng_PulbosLabel",
                fallbackCol: ColPulbosSkyBlue,
                coreTint: new Color(0.99f, 0.99f, 1.00f, 1f),
                midTint:  new Color(1.06f, 1.08f, 1.10f, 1f),
                rimTint:  new Color(1.18f, 1.24f, 1.30f, 1f),
                coreInt: 1.14f, midInt: 1.24f, rimInt: 1.42f,
                fresnelPow: 1.08f);

            EnsureBraidedRopeTexture();
        }

        private static Material CreateInflatableHorseMaterial()
        {
            // Vibrant Pixar x Overwatch glossy vinyl look on sunlit BRANCH using KALYEAH/ToonCharacterURP
            // (fallback to Universal Render Pipeline/Lit) with 2K BC + 2K Normal map & glossy vinyl smoothness 0.78!
            Shader sh = _shToonChar ?? _shUrpLit ?? _shUnlitFallback;
            var m = new Material(sh) { name = "MAT_Prop_Domeng_InflatableHorse_2K" };
            if (_texHorseBC != null && m.HasProperty("_BaseMap"))
                m.SetTexture("_BaseMap", _texHorseBC);
            if (m.HasProperty("_BaseColor"))
                m.SetColor("_BaseColor", _texHorseBC != null ? Color.white : ColHorseKellyGreen);
            if (m.HasProperty("_Color"))
                m.SetColor("_Color", _texHorseBC != null ? Color.white : ColHorseKellyGreen);

            if (_texHorseN != null && m.HasProperty("_BumpMap"))
            {
                m.SetTexture("_BumpMap", _texHorseN);
                if (m.HasProperty("_UseNormalMap")) m.SetFloat("_UseNormalMap", 1f);
                if (m.HasProperty("_BumpScale")) m.SetFloat("_BumpScale", 0.78f);
                m.EnableKeyword("_NORMALMAP");
            }

            // Note: T_InflatableHorse_ORM packs R=AO, G=Roughness, B=Metallic; avoid binding raw ORM directly into
            // URP _OcclusionMap (which reads .g) so glossy vinyl stays crisp & vibrant instead of darkened!
            if (m.HasProperty("_Metallic"))   m.SetFloat("_Metallic", 0.04f);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 0.78f);
            if (m.HasProperty("_CelThreshold"))   m.SetFloat("_CelThreshold", 0.04f);
            if (m.HasProperty("_CelSmoothness"))  m.SetFloat("_CelSmoothness", 0.055f);
            if (m.HasProperty("_ShadowTint"))     m.SetColor("_ShadowTint", new Color(0.28f, 0.56f, 0.54f, 1f));
            if (m.HasProperty("_ShadowStrength")) m.SetFloat("_ShadowStrength", 0.44f);
            if (m.HasProperty("_SpecThreshold"))  m.SetFloat("_SpecThreshold", 0.44f);
            if (m.HasProperty("_SpecSmoothness")) m.SetFloat("_SpecSmoothness", 0.08f);
            if (m.HasProperty("_SpecStrength"))   m.SetFloat("_SpecStrength", 1.25f);
            if (m.HasProperty("_RimColor"))       m.SetColor("_RimColor", new Color(1.00f, 0.96f, 0.84f, 1f));
            if (m.HasProperty("_RimStrength"))    m.SetFloat("_RimStrength", 0.72f);
            if (m.HasProperty("_RimPower"))       m.SetFloat("_RimPower", 2.6f);
            if (m.HasProperty("_OutlineWidth"))   m.SetFloat("_OutlineWidth", 0.0016f);
            if (m.HasProperty("_OutlineColor"))   m.SetColor("_OutlineColor", new Color(0.06f, 0.22f, 0.10f, 1f));
            if (m.HasProperty("_Cull"))           m.SetFloat("_Cull", 2f);
            return m;
        }

        private static void EnsureBraidedRopeTexture()
        {
            if (_texBraidedRope != null) return;
            const int w = 128;
            const int h = 32;
            _texBraidedRope = new Texture2D(w, h, TextureFormat.RGBA32, true)
            {
                name = "TEX_Domeng_AbacaBraidedRope",
                wrapMode = TextureWrapMode.Repeat,
                filterMode = FilterMode.Bilinear
            };

            Color darkGroove = new Color(0.36f, 0.23f, 0.09f, 1f);
            Color midHemp    = new Color(0.74f, 0.54f, 0.26f, 1f);
            Color sunlitGold = new Color(0.96f, 0.79f, 0.44f, 1f);

            for (int y = 0; y < h; y++)
            {
                float v = y / (float)(h - 1);
                float edgeCyl = Mathf.Sin(v * Mathf.PI); // cylindrical shading across rope thickness
                for (int x = 0; x < w; x++)
                {
                    float u = x / (float)w;
                    // Diagonal 3-strand abaca twist pattern!
                    float twist = 0.5f + 0.5f * Mathf.Sin((u * 6f + v * 1.4f) * Mathf.PI * 2f);
                    float fine  = 0.5f + 0.5f * Mathf.Sin((u * 18f - v * 2.5f) * Mathf.PI * 2f);
                    float ridge = Mathf.Clamp01(twist * 0.76f + fine * 0.24f);
                    Color c = Color.Lerp(darkGroove, midHemp, Mathf.SmoothStep(0.10f, 0.65f, ridge));
                    c = Color.Lerp(c, sunlitGold, Mathf.SmoothStep(0.62f, 0.98f, ridge) * edgeCyl);
                    c *= Mathf.Lerp(0.62f, 1.06f, edgeCyl);
                    c.a = 1f;
                    _texBraidedRope.SetPixel(x, y, c);
                }
            }
            _texBraidedRope.Apply(true);
        }

        public static Texture2D CreateSoftBlobTexture(int size)
        {
            var tex = new Texture2D(size, size, TextureFormat.RGBA32, false)
            {
                name = "TEX_Domeng_SoftMistBlob",
                wrapMode = TextureWrapMode.Clamp,
                filterMode = FilterMode.Bilinear
            };
            float half = (size - 1) * 0.5f;
            var cols = new Color[size * size];
            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    float dx = (x - half) / half;
                    float dy = (y - half) / half;
                    float r = Mathf.Sqrt(dx * dx + dy * dy);
                    float ang = Mathf.Atan2(dy, dx);
                    float wisp = 0.08f * Mathf.Sin(ang * 3f + 0.6f) + 0.05f * Mathf.Cos(ang * 5f - 0.9f);
                    float a = Mathf.Clamp01(1f - Mathf.SmoothStep(0.18f, 0.96f + wisp, r));
                    a = a * a * (3f - 2f * a);
                    cols[y * size + x] = new Color(1f, 1f, 1f, a);
                }
            }
            tex.SetPixels(cols);
            tex.Apply(false, true);
            return tex;
        }

        // =====================================================================
        // IDENTITY-WRAPPER FBX INSTANTIATION & NAME-SAFE SUBMESH BINDER
        // =====================================================================

        /// <summary>
        /// Wraps a Blender FBX inside an identity Y-up pivot. When `innerYawDeg` is non-zero (e.g., 180 deg for
        /// Blender +Y-facing SM_Prop_LubidHookEnd), inserts an intermediate Y-up OrientPivot so the wrapper's local
        /// +Z aligns strictly forward regardless of FBX root -90 X axis conversion!
        /// </summary>
        public static GameObject InstantiateWrapped(string name, GameObject prefab, Transform parent, float innerYawDeg = 0f)
        {
            var wrapper = new GameObject(name);
            wrapper.transform.SetParent(parent, false);
            wrapper.transform.localPosition = Vector3.zero;
            wrapper.transform.localRotation = Quaternion.identity;
            wrapper.transform.localScale = Vector3.one;

            if (prefab != null)
            {
                Transform targetParent = wrapper.transform;
                if (Mathf.Abs(innerYawDeg) > 0.01f)
                {
                    var orientPivot = new GameObject("OrientPivot");
                    orientPivot.transform.SetParent(wrapper.transform, false);
                    orientPivot.transform.localPosition = Vector3.zero;
                    orientPivot.transform.localRotation = Quaternion.Euler(0f, innerYawDeg, 0f);
                    orientPivot.transform.localScale = Vector3.one;
                    targetParent = orientPivot.transform;
                }
                var inner = UnityEngine.Object.Instantiate(prefab, targetParent);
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
        // MATERIAL BUILDERS (ALL 12 DOMENG SLOTS + 2K PLAYHORSE — ZERO FALLBACKS!)
        // =====================================================================

        private static Material CreateToonSolidMat(
            string matName, Color baseCol, Color shadowTint, Color rimCol, Color emissionCol,
            float metallic, float smoothness, float specStrength, float rimStrength, float outlineWidth, Color outlineCol)
        {
            Shader sh = _shToonChar ?? _shUrpLit ?? _shUnlitFallback;
            var m = new Material(sh) { name = matName };
            if (m.HasProperty("_BaseColor"))     m.SetColor("_BaseColor", baseCol);
            if (m.HasProperty("_Color"))         m.SetColor("_Color", baseCol);
            if (m.HasProperty("_Metallic"))      m.SetFloat("_Metallic", metallic);
            if (m.HasProperty("_Smoothness"))    m.SetFloat("_Smoothness", smoothness);
            if (m.HasProperty("_CelThreshold"))  m.SetFloat("_CelThreshold", 0.04f);
            if (m.HasProperty("_CelSmoothness")) m.SetFloat("_CelSmoothness", 0.055f);
            if (m.HasProperty("_ShadowTint"))    m.SetColor("_ShadowTint", shadowTint);
            if (m.HasProperty("_ShadowStrength"))m.SetFloat("_ShadowStrength", 0.44f);
            if (m.HasProperty("_SpecThreshold")) m.SetFloat("_SpecThreshold", 0.52f);
            if (m.HasProperty("_SpecStrength"))  m.SetFloat("_SpecStrength", specStrength);
            if (m.HasProperty("_RimColor"))      m.SetColor("_RimColor", rimCol);
            if (m.HasProperty("_RimStrength"))   m.SetFloat("_RimStrength", rimStrength);
            if (m.HasProperty("_RimPower"))      m.SetFloat("_RimPower", 2.8f);
            if (m.HasProperty("_OutlineWidth"))  m.SetFloat("_OutlineWidth", outlineWidth);
            if (m.HasProperty("_OutlineColor"))  m.SetColor("_OutlineColor", outlineCol);
            if (m.HasProperty("_EmissionColor")) m.SetColor("_EmissionColor", emissionCol);
            if (m.HasProperty("_Cull"))          m.SetFloat("_Cull", 2f);
            return m;
        }

        private static Material CreateVertexColorPropMat(
            string matName, Color fallbackCol,
            Color coreTint, Color midTint, Color rimTint,
            float coreInt = 1.12f, float midInt = 1.24f, float rimInt = 1.46f,
            float fresnelPow = 1.10f)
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
                m.SetFloat("_FresnelPower", fresnelPow);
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
                if (p.HasProperty("_BaseColor")) p.SetColor("_BaseColor", Color.white);
                p.DisableKeyword("_SURFACE_TYPE_TRANSPARENT");
                p.renderQueue = (int)RenderQueue.Geometry;
                return p;
            }
            return CreateToonSolidMat(
                matName, fallbackCol, fallbackCol * 0.55f, ColPulbosWhite, Color.black,
                0f, 0.36f, 0.45f, 0.48f, 0.0010f, fallbackCol * 0.28f);
        }

        /// <summary>
        /// Slot 6: PulbosCloudMat — reused KALYEAH/PulboToonSmokeURP 3-tone billowing talcum cloud shader!
        /// </summary>
        public static Material CreatePulbosCloudMat(
            string matName, float phaseOffset, bool isOuterAiry, float alpha = 0.86f)
        {
            EnsureLoaded();
            if (_shPulboSmoke != null)
            {
                var m = new Material(_shPulboSmoke) { name = matName };
                m.SetColor("_LitColor",     isOuterAiry ? new Color(1.00f, 0.990f, 0.960f, 1f) : new Color(1.00f, 0.985f, 0.945f, 1f));
                m.SetColor("_MidColor",     isOuterAiry ? new Color(0.94f, 0.975f, 1.000f, 1f) : new Color(0.92f, 0.960f, 0.995f, 1f));
                m.SetColor("_ShadowColor",  isOuterAiry ? new Color(0.70f, 0.820f, 0.940f, 1f) : new Color(0.62f, 0.745f, 0.900f, 1f));
                m.SetColor("_RimGlowColor", ColPulbosRim);
                m.SetFloat("_Alpha",        alpha);
                m.SetFloat("_EdgeFeather",  isOuterAiry ? 1.85f : 1.45f);
                m.SetFloat("_BillowAmp",    isOuterAiry ? 0.19f : 0.14f);
                m.SetFloat("_BillowFreq",   isOuterAiry ? 2.95f : 2.35f);
                m.SetFloat("_BillowSpeed",  isOuterAiry ? 1.25f : 0.95f);
                m.SetFloat("_PhaseOffset",  phaseOffset);
                return m;
            }
            var fb = new Material(_shSpritesDefault ?? _shUnlitFallback)
            {
                name = matName,
                color = new Color(0.95f, 0.98f, 1.00f, alpha * 0.85f)
            };
            return fb;
        }

        /// <summary>
        /// Slots 7 & 9: ChalkTalcumRing / ChalkCrimsonRing — powdery Manila sidewalk chalk stroke via NardaChalkStrokeURP!
        /// </summary>
        public static Material CreateChalkMat(string matName, Color coreCol, Color edgeCol, float strength = 1.62f, float alpha = 0.95f)
        {
            EnsureLoaded();
            var m = new Material(_shChalkStroke ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_ChalkColor")) m.SetColor("_ChalkColor", coreCol);
            if (m.HasProperty("_RiftColor"))  m.SetColor("_RiftColor", edgeCol);
            if (m.HasProperty("_Strength"))   m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))      m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_GritScale"))  m.SetFloat("_GritScale", 84f);
            if (m.HasProperty("_DustScale"))  m.SetFloat("_DustScale", 22f);
            if (m.HasProperty("_BaseColor"))  m.SetColor("_BaseColor", new Color(coreCol.r, coreCol.g, coreCol.b, alpha));
            return m;
        }

        /// <summary>
        /// Slots 8, 10 & 12: TalcumMistVeil / KineticBreezeArc / PreviewWash — via JumongNaturalMistAuraURP!
        /// </summary>
        public static Material CreateMistAuraMat(
            string matName, Color colA, Color colB,
            float vfxMode = 1f, float strength = 1.44f, float alpha = 0.68f, float driftSpeed = 1.10f, float hollowCenter = 0f)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", vfxMode);
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", colA);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", colB);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 4.4f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", driftSpeed);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", hollowCenter);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(colA.r, colA.g, colA.b, alpha));
            return m;
        }

        /// <summary>
        /// Slot 11: DustCloud — plush warm sunlit concrete dust billows via KALYEAH/NardaV5FluffyCloudURP!
        /// </summary>
        public static Material CreateDustCloudMat(string matName, float alpha = 0.88f, float strength = 1.12f)
        {
            EnsureLoaded();
            if (_shFluffyCloud != null)
            {
                var m = new Material(_shFluffyCloud) { name = matName };
                m.SetColor("_LeftMintColor",   new Color(0.95f, 0.88f, 0.74f, 1f));
                m.SetColor("_MidSeafoamColor", new Color(0.98f, 0.92f, 0.80f, 1f));
                m.SetColor("_CrownCreamColor", ColDustCream);
                m.SetColor("_RightGoldColor",  new Color(0.98f, 0.86f, 0.64f, 1f));
                m.SetColor("_ShadowTint",      ColDustWarm);
                m.SetFloat("_Strength",        strength);
                m.SetFloat("_Alpha",           alpha);
                m.SetFloat("_FeatherPow",      1.28f);
                m.SetFloat("_ScrollSpeed",     0.85f);
                m.SetFloat("_PulseAmp",        0.036f);
                m.SetFloat("_IsWindow",        0f);
                return m;
            }
            return CreateMistAuraMat(matName, ColDustCream, ColDustWarm, vfxMode: 4f, strength: 1.32f, alpha: alpha, driftSpeed: 1.25f);
        }

        public static Material CreateDomengPreviewLineMat()
        {
            EnsureLoaded();
            var m = new Material(_shSpritesDefault ?? _shUnlitFallback) { name = "MAT_Domeng_PreviewLine" };
            if (m.HasProperty("_Color"))     m.SetColor("_Color", Color.white);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", Color.white);
            return m;
        }

        public static Material CreateBraidedRopeLineMat()
        {
            EnsureLoaded();
            var m = new Material(_shSpritesDefault ?? _shUnlitFallback)
            {
                name = "MAT_Domeng_BraidedAbacaRopeLine",
                mainTexture = _texBraidedRope
            };
            if (m.HasProperty("_Color"))     m.SetColor("_Color", Color.white);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", Color.white);
            return m;
        }

        // =====================================================================
        // HERO PROPS: REUSED 2K INFLATABLE PLAYHORSE, LUBID COIL/HOOK, PULBOS BOTTLE
        // =====================================================================

        /// <summary>
        /// Instantiates Domeng's REUSED 2K PBR Inflatable Playhorse (Resources/DomengVFX/SK_Prop_InflatableHorse),
        /// binds T_InflatableHorse_BC + T_InflatableHorse_N cleanly across every SkinnedMeshRenderer/MeshRenderer
        /// (ZERO grey fallback!), strips colliders/LODGroups, aligns at exact Blender-verified
        /// localPosition = (0, 0, +0.056m), facing Unity +Z natively!
        /// </summary>
        public static GameObject SpawnInflatableHorse(Transform parent)
        {
            EnsureLoaded();
            GameObject go;
            if (_prefabInflatableHorse != null)
            {
                // Built facing -Y in Blender (same forward axis as all 12 Youngstars!) -> Unity +Z natively!
                go = InstantiateWrapped("PROP_Domeng_InflatableHorse", _prefabInflatableHorse, parent, innerYawDeg: 0f);

                foreach (var c in go.GetComponentsInChildren<Collider>(true))
                    UnityEngine.Object.Destroy(c);
                foreach (var lg in go.GetComponentsInChildren<LODGroup>(true))
                    UnityEngine.Object.Destroy(lg);

                // Keep horse cleanly in rest bind pose (millimeter-locked to Domeng's Blender mount & bounce arc!)
                foreach (var a in go.GetComponentsInChildren<Animator>(true))
                {
                    if (a != null && a.runtimeAnimatorController == null)
                        a.enabled = false;
                }

                foreach (var r in go.GetComponentsInChildren<Renderer>(true))
                {
                    // Hide any LOD1/LOD2 submeshes if present so only crisp LOD0 renders!
                    if (r.name.EndsWith("_LOD1", StringComparison.OrdinalIgnoreCase) ||
                        r.name.EndsWith("_LOD2", StringComparison.OrdinalIgnoreCase))
                    {
                        r.gameObject.SetActive(false);
                        continue;
                    }
                    r.gameObject.SetActive(true);
                    r.enabled = true;
                    if (r is SkinnedMeshRenderer smr)
                        smr.updateWhenOffscreen = true;

                    int matCount = Mathf.Max(1, r.sharedMaterials != null ? r.sharedMaterials.Length : 1);
                    var mats = new Material[matCount];
                    for (int i = 0; i < matCount; i++) mats[i] = _matInflatableHorse;
                    r.sharedMaterials = mats;
                    r.shadowCastingMode = ShadowCastingMode.On;
                    r.receiveShadows = true;
                }
            }
            else
            {
                go = GameObject.CreatePrimitive(PrimitiveType.Capsule);
                UnityEngine.Object.Destroy(go.GetComponent<Collider>());
                go.name = "PROP_Domeng_InflatableHorse_Fallback";
                go.transform.SetParent(parent, false);
                go.transform.localScale = new Vector3(0.30f, 0.28f, 0.56f);
                go.GetComponent<Renderer>().sharedMaterial = _matInflatableHorse;
            }

            go.transform.localPosition = HORSE_MOUNT_OFFSET;
            go.transform.localRotation = Quaternion.identity;
            go.transform.localScale = Vector3.one;

            // Attach live 10-bone skeleton animator (drives belly_core, neck_head, ear.L/R, tail, leg_front/back.L/R!)
            var boneAnim = go.AddComponent<DomengPlayhorseBoneAnim>();
            boneAnim.Initialize(go.transform);
            return go;
        }

        /// <summary>
        /// Spawns Domeng's coiled braided abaca rope (SM_Prop_LubidRopeCoil) with AbacaRope & LubidRedCloth bound.
        /// </summary>
        public static GameObject SpawnLubidRopeCoil(Transform parent, float scale = 1.0f)
        {
            EnsureLoaded();
            GameObject go;
            if (_prefabLubidRopeCoil != null)
            {
                go = InstantiateWrapped("PROP_Domeng_LubidRopeCoil", _prefabLubidRopeCoil, parent);
                ApplyNamedSubmeshMaterials(go, new[]
                {
                    ("AbacaRope",     _matAbacaRope),
                    ("LubidRedCloth", _matLubidRedCloth),
                }, castShadows: true);
            }
            else
            {
                go = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                UnityEngine.Object.Destroy(go.GetComponent<Collider>());
                go.name = "PROP_Domeng_LubidRopeCoil_Fallback";
                go.transform.SetParent(parent, false);
                go.transform.localScale = new Vector3(0.22f, 0.05f, 0.22f);
                go.GetComponent<Renderer>().sharedMaterial = _matAbacaRope;
            }
            go.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);
            return go;
        }

        /// <summary>
        /// Spawns Domeng's knotted abaca lasso-hook grab end (SM_Prop_LubidHookEnd, built facing +Y in Blender).
        /// Rotates inner wrapper Y+180 deg so lasso tip faces strictly Unity +Z!
        /// </summary>
        public static GameObject SpawnLubidHookEnd(Transform parent, float scale = 1.0f)
        {
            EnsureLoaded();
            GameObject go;
            if (_prefabLubidHookEnd != null)
            {
                go = InstantiateWrapped("PROP_Domeng_LubidHookEnd", _prefabLubidHookEnd, parent, innerYawDeg: 180f);
                ApplyNamedSubmeshMaterials(go, new[]
                {
                    ("AbacaRope",     _matAbacaRope),
                    ("LubidRedCloth", _matLubidRedCloth),
                }, castShadows: true);
            }
            else
            {
                go = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                UnityEngine.Object.Destroy(go.GetComponent<Collider>());
                go.name = "PROP_Domeng_LubidHookEnd_Fallback";
                go.transform.SetParent(parent, false);
                go.transform.localScale = new Vector3(0.12f, 0.08f, 0.16f);
                go.GetComponent<Renderer>().sharedMaterial = _matAbacaRope;
            }
            go.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);
            return go;
        }

        /// <summary>
        /// Iconic vivid fiesta-crimson Hilahang Lubid center cloth tie with cinched wrap collar + twin
        /// multi-segment fluttering crimson ribbon tails driven dynamically along the 16-pt catenary rope!
        /// </summary>
        public static GameObject SpawnLubidCenterTieMarker(Transform parent)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Domeng_LubidCenterClothTie");
            root.transform.SetParent(parent, false);

            // Cinched crimson cloth wrap collar hugging the braided abaca rope
            var collar = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            collar.name = "CrimsonWrapCollar";
            UnityEngine.Object.Destroy(collar.GetComponent<Collider>());
            collar.transform.SetParent(root.transform, false);
            collar.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
            collar.transform.localScale = new Vector3(0.072f, 0.036f, 0.072f);
            var cr = collar.GetComponent<Renderer>();
            cr.sharedMaterial = _matLubidRedCloth;
            cr.shadowCastingMode = ShadowCastingMode.Off;

            var knot = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            knot.name = "CrimsonKnot";
            UnityEngine.Object.Destroy(knot.GetComponent<Collider>());
            knot.transform.SetParent(root.transform, false);
            knot.transform.localPosition = new Vector3(0f, -0.022f, 0f);
            knot.transform.localScale = new Vector3(0.064f, 0.056f, 0.064f);
            var kr = knot.GetComponent<Renderer>();
            kr.sharedMaterial = _matLubidRedCloth;
            kr.shadowCastingMode = ShadowCastingMode.Off;

            // Twin 2-segment articulated crimson cloth ribbons that ripple & flutter dynamically in wind!
            var upperPivots = new Transform[2];
            var lowerPivots = new Transform[2];
            for (int i = 0; i < 2; i++)
            {
                float side = i == 0 ? -1f : 1f;
                var upPivot = new GameObject($"CrimsonRibbonPivotUpper_{i}");
                upPivot.transform.SetParent(root.transform, false);
                upPivot.transform.localPosition = new Vector3(side * 0.018f, -0.026f, 0f);
                upperPivots[i] = upPivot.transform;

                var segA = GameObject.CreatePrimitive(PrimitiveType.Cube);
                segA.name = $"CrimsonRibbonSegA_{i}";
                UnityEngine.Object.Destroy(segA.GetComponent<Collider>());
                segA.transform.SetParent(upPivot.transform, false);
                segA.transform.localPosition = new Vector3(0f, -0.065f, 0f);
                segA.transform.localScale = new Vector3(0.040f, 0.132f, 0.012f);
                var ra = segA.GetComponent<Renderer>();
                ra.sharedMaterial = _matLubidRedCloth;
                ra.shadowCastingMode = ShadowCastingMode.Off;

                var loPivot = new GameObject($"CrimsonRibbonPivotLower_{i}");
                loPivot.transform.SetParent(upPivot.transform, false);
                loPivot.transform.localPosition = new Vector3(0f, -0.126f, 0f);
                lowerPivots[i] = loPivot.transform;

                var segB = GameObject.CreatePrimitive(PrimitiveType.Cube);
                segB.name = $"CrimsonRibbonSegB_{i}";
                UnityEngine.Object.Destroy(segB.GetComponent<Collider>());
                segB.transform.SetParent(loPivot.transform, false);
                segB.transform.localPosition = new Vector3(0f, -0.062f, 0f);
                segB.transform.localScale = new Vector3(0.048f, 0.128f, 0.010f);
                var rb = segB.GetComponent<Renderer>();
                rb.sharedMaterial = _matLubidRedCloth;
                rb.shadowCastingMode = ShadowCastingMode.Off;
            }

            var clothAnim = root.AddComponent<DomengLubidClothMarkerAnim>();
            clothAnim.Init(upperPivots, lowerPivots);
            return root;
        }

        /// <summary>
        /// Spawns Domeng's giant Filipino baby-powder shaker bottle (SM_Prop_DomengPulbosBottle)
        /// with PulbosBottleWhite, PulbosCapBlue, and PulbosLabel accurately bound.
        /// </summary>
        public static GameObject SpawnPulbosBottle(Transform parent, float scale = 1.0f)
        {
            EnsureLoaded();
            GameObject go;
            if (_prefabPulbosBottle != null)
            {
                go = InstantiateWrapped("PROP_Domeng_PulbosBottle", _prefabPulbosBottle, parent);
                ApplyNamedSubmeshMaterials(go, new[]
                {
                    ("PulbosBottleWhite", _matPulbosBottleWhite),
                    ("PulbosCapBlue",     _matPulbosCapBlue),
                    ("PulbosLabel",       _matPulbosLabel),
                }, castShadows: true);
            }
            else
            {
                go = GameObject.CreatePrimitive(PrimitiveType.Capsule);
                UnityEngine.Object.Destroy(go.GetComponent<Collider>());
                go.name = "PROP_Domeng_PulbosBottle_Fallback";
                go.transform.SetParent(parent, false);
                go.transform.localScale = new Vector3(0.11f, 0.14f, 0.08f);
                go.GetComponent<Renderer>().sharedMaterial = _matPulbosBottleWhite;
            }
            go.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);
            return go;
        }

        // =====================================================================
        // LIVE SKILL VFX & RUNNERS (LUBID YANK, KABAYO SLAM, 8m PULBOS PIT!)
        // =====================================================================

        /// <summary>
        /// Skill 1 Hilahang Lubid Catch Burst: organic expanding golden-hemp & crimson chalk ring + pull-breeze arcs
        /// + warm sunlit concrete dust puffs!
        /// </summary>
        public static GameObject SpawnLubidYankBurst(Vector3 pos)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Domeng_LubidYankBurst_Live");
            root.transform.position = pos + Vector3.up * 0.02f;
            root.transform.rotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);

            var matChalk  = CreateChalkMat("MAT_FX_Domeng_YankChalk", ColSunGold, ColLubidCrimson, strength: 1.82f, alpha: 0.96f);
            var matBreeze = CreateMistAuraMat("MAT_FX_Domeng_YankBreeze", ColSunGold, ColLubidCrimson, vfxMode: 3f, strength: 1.66f, alpha: 0.86f, driftSpeed: 2.25f);
            var matDust   = CreateDustCloudMat("MAT_FX_Domeng_YankDust", alpha: 0.88f, strength: 1.14f);

            GameObject meshGo = null;
            if (_prefabLubidYankBurst != null)
            {
                meshGo = InstantiateWrapped("SM_FX_Domeng_LubidYankBurst_Mesh", _prefabLubidYankBurst, root.transform);
                ApplyNamedSubmeshMaterials(meshGo, new[]
                {
                    ("ChalkCrimsonRing", matChalk),
                    ("KineticBreezeArc", matBreeze),
                    ("DustCloud",        matDust),
                }, castShadows: false);
            }

            var lGo = new GameObject("LGT_Domeng_YankBurst");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.55f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColSunGold;
            lgt.range = 4.6f;
            lgt.intensity = 4.0f;

            var runner = root.AddComponent<DomengBurstPopRunner>();
            runner.Init(
                meshGo != null ? meshGo.transform : null,
                new[] { matChalk, matBreeze, matDust },
                lgt,
                startScale: 0.34f,
                endScale: 1.18f,
                duration: 0.54f,
                spinDegPerSec: 165f);
            return root;
        }

        /// <summary>
        /// Skill 2 Kabayo-Kabayuhan Slam Impact Burst: bouncy cherry-red & sunlit-gold shock rings + plush concrete
        /// dust billows + smooth curved bounce-wave shock arcs!
        /// </summary>
        public static GameObject SpawnKabayoSlamBurst(Vector3 pos)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Domeng_KabayoSlamBurst_Live");
            root.transform.position = pos + Vector3.up * 0.02f;
            root.transform.rotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);

            var matDust   = CreateDustCloudMat("MAT_FX_Domeng_SlamDust", alpha: 0.92f, strength: 1.18f);
            var matChalk  = CreateChalkMat("MAT_FX_Domeng_SlamChalk", ColSunGold, ColHorseCherryRed, strength: 1.92f, alpha: 0.98f);
            var matBreeze = CreateMistAuraMat("MAT_FX_Domeng_SlamBreeze", ColSunGold, ColHorseCherryRed, vfxMode: 3f, strength: 1.72f, alpha: 0.88f, driftSpeed: 2.15f);

            GameObject meshGo = null;
            if (_prefabKabayoSlamBurst != null)
            {
                meshGo = InstantiateWrapped("SM_FX_Domeng_KabayoSlamBurst_Mesh", _prefabKabayoSlamBurst, root.transform);
                ApplyNamedSubmeshMaterials(meshGo, new[]
                {
                    ("DustCloud",        matDust),
                    ("ChalkCrimsonRing", matChalk),
                    ("KineticBreezeArc", matBreeze),
                }, castShadows: false);
            }

            var lGo = new GameObject("LGT_Domeng_KabayoSlam");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.72f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColHorseCherryRed;
            lgt.range = 6.2f;
            lgt.intensity = 5.0f;

            var runner = root.AddComponent<DomengBurstPopRunner>();
            runner.Init(
                meshGo != null ? meshGo.transform : null,
                new[] { matDust, matChalk, matBreeze },
                lgt,
                startScale: 0.36f,
                endScale: 1.28f,
                duration: 0.68f,
                spinDegPerSec: 120f);
            return root;
        }

        /// <summary>
        /// Playful concrete hoof-bounce dust puff spawned right under Domeng's inflatable playhorse
        /// on every gallop takeoff/landing bounce (and mid-yank Lubid heel skid!).
        /// </summary>
        public static GameObject SpawnKabayoHopDustPuff(Vector3 pos, float scale = 0.42f)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Domeng_KabayoHopDust");
            root.transform.position = pos + Vector3.up * 0.02f;
            root.transform.rotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);

            var matChalk  = CreateChalkMat("MAT_FX_Domeng_HopChalk", ColSunGold, ColHorseCherryRed, strength: 1.48f, alpha: 0.78f);
            var matBreeze = CreateMistAuraMat("MAT_FX_Domeng_HopBreeze", ColSunGold, ColDustCream, vfxMode: 3f, strength: 1.32f, alpha: 0.56f, driftSpeed: 1.95f);
            var matDust   = CreateDustCloudMat("MAT_FX_Domeng_HopDust", alpha: 0.84f, strength: 1.12f);

            GameObject meshGo = null;
            if (_prefabLubidYankBurst != null)
            {
                meshGo = InstantiateWrapped("SM_FX_Domeng_HopDust_Mesh", _prefabLubidYankBurst, root.transform);
                ApplyNamedSubmeshMaterials(meshGo, new[]
                {
                    ("ChalkCrimsonRing", matChalk),
                    ("KineticBreezeArc", matBreeze),
                    ("DustCloud",        matDust),
                }, castShadows: false);
            }

            var runner = root.AddComponent<DomengBurstPopRunner>();
            runner.Init(
                meshGo != null ? meshGo.transform : null,
                new[] { matChalk, matBreeze, matDust },
                light: null,
                startScale: scale * 0.42f,
                endScale: scale * 1.18f,
                duration: 0.36f,
                spinDegPerSec: 85f,
                riseMeters: 0.06f);
            return root;
        }

        /// <summary>
        /// Directional powdery talcum burst cone emitted directly out of the scalloped blue sifter cap nozzle
        /// on every rhythmic overhead shake beat during Pulbos_UltShakeCast!
        /// </summary>
        public static GameObject SpawnPulbosShakePuff(Vector3 worldPos, Vector3 nozzleDir = default)
        {
            EnsureLoaded();
            if (nozzleDir.sqrMagnitude < 1e-4f)
                nozzleDir = Vector3.up;
            else
                nozzleDir.Normalize();

            var root = new GameObject("FX_Domeng_PulbosShakePuff");
            root.transform.position = worldPos;
            root.transform.rotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);

            var matCloud = CreatePulbosCloudMat("MAT_FX_Domeng_ShakePuff", UnityEngine.Random.Range(0f, 6.28f), isOuterAiry: true, alpha: 0.84f);
            var matMist  = CreatePulbosCloudMat("MAT_FX_Domeng_ShakePuffOuter", UnityEngine.Random.Range(0f, 6.28f), isOuterAiry: true, alpha: 0.64f);

            var cluster = new GameObject("ShakeCluster");
            cluster.transform.SetParent(root.transform, false);

            for (int k = 0; k < 2; k++)
            {
                GameObject lobe;
                Material mUse = k == 0 ? matCloud : matMist;
                if (_prefabPulbosCloudLobe != null)
                {
                    lobe = InstantiateWrapped($"Lobe_{k}", _prefabPulbosCloudLobe, cluster.transform);
                    ApplyNamedSubmeshMaterials(lobe, new[] { ("PulbosCloudMat", mUse) }, castShadows: false);
                }
                else
                {
                    lobe = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                    UnityEngine.Object.Destroy(lobe.GetComponent<Collider>());
                    lobe.transform.SetParent(cluster.transform, false);
                    lobe.GetComponent<Renderer>().sharedMaterial = mUse;
                }
                if (k == 1)
                {
                    lobe.transform.localPosition = new Vector3(0.24f, 0.14f, -0.18f);
                    lobe.transform.localScale = Vector3.one * 0.72f;
                }
            }

            Vector3 drift = nozzleDir * 1.45f + Vector3.up * 0.34f;
            var runner = root.AddComponent<DomengBurstPopRunner>();
            runner.Init(
                cluster.transform,
                new[] { matCloud, matMist },
                light: null,
                startScale: 0.14f,
                endScale: 0.78f,
                duration: 0.62f,
                spinDegPerSec: 92f,
                riseMeters: 0.18f,
                worldDriftVel: drift);
            return root;
        }

        /// <summary>
        /// Continuous live talcum powder nozzle spray cone attached directly to the scalloped blue sifter cap
        /// of SM_Prop_DomengPulbosBottle (local Y = 0.268m) during Pulbos_UltShakeCast!
        /// Streams plush billowing T_PulboMistPuff_v2 talcum spray + bright powder motes straight out of the cap holes
        /// and pulses an extra shower burst on every rhythmic overhead "SHAKA-SHAKA!" beat!
        /// </summary>
        public static DomengPulbosNozzleSprayRunner SpawnPulbosNozzleSprayCone(Transform bottleRoot)
        {
            EnsureLoaded();
            var go = new GameObject("FX_Domeng_PulbosNozzleSprayCone");
            if (bottleRoot != null)
            {
                go.transform.SetParent(bottleRoot, false);
                // Exact top of scalloped blue sifter cap on SM_Prop_DomengPulbosBottle (Z = 0.265m -> Unity Y = 0.268m!)
                go.transform.localPosition = new Vector3(0f, 0.268f, 0f);
                // Cone ParticleSystem emits along local +Z, so pitch -90 deg X aligns local +Z with bottle +Y cap nozzle!
                go.transform.localRotation = Quaternion.Euler(-90f, 0f, 0f);
            }

            var mistMat = new Material(_shSpritesDefault ?? _shUnlitFallback)
            {
                name = "MAT_FX_Domeng_NozzleSprayMist",
                mainTexture = _texPulboMistPuff,
                color = new Color(0.99f, 0.995f, 1.00f, 0.86f)
            };

            var ps = go.AddComponent<ParticleSystem>();
            var main = ps.main;
            main.startLifetime = new ParticleSystem.MinMaxCurve(0.42f, 0.78f);
            main.startSpeed = new ParticleSystem.MinMaxCurve(2.2f, 4.4f);
            main.startSize = new ParticleSystem.MinMaxCurve(0.24f, 0.48f);
            main.startRotation = new ParticleSystem.MinMaxCurve(0f, Mathf.PI * 2f);
            main.startColor = new ParticleSystem.MinMaxGradient(
                new Color(1.00f, 0.992f, 0.965f, 0.82f),
                new Color(0.86f, 0.955f, 1.00f, 0.72f));
            main.gravityModifier = 0.14f;
            main.maxParticles = 140;
            main.simulationSpace = ParticleSystemSimulationSpace.World;

            var em = ps.emission;
            em.rateOverTime = 56f;

            var sh = ps.shape;
            sh.shapeType = ParticleSystemShapeType.Cone;
            sh.angle = 26f;
            sh.radius = 0.026f; // matches exact sifter cap hole cluster diameter!

            var col = ps.colorOverLifetime;
            col.enabled = true;
            var grad = new Gradient();
            grad.SetKeys(
                new[]
                {
                    new GradientColorKey(new Color(1.00f, 0.995f, 0.975f), 0.0f),
                    new GradientColorKey(new Color(0.92f, 0.970f, 1.000f), 1.0f),
                },
                new[]
                {
                    new GradientAlphaKey(0.00f, 0.00f),
                    new GradientAlphaKey(0.92f, 0.14f),
                    new GradientAlphaKey(0.68f, 0.62f),
                    new GradientAlphaKey(0.00f, 1.00f),
                });
            col.color = new ParticleSystem.MinMaxGradient(grad);

            var sz = ps.sizeOverLifetime;
            sz.enabled = true;
            sz.size = new ParticleSystem.MinMaxCurve(1f, new AnimationCurve(
                new Keyframe(0f, 0.34f),
                new Keyframe(0.32f, 1.08f),
                new Keyframe(1f, 2.25f)));

            var rot = ps.rotationOverLifetime;
            rot.enabled = true;
            rot.z = new ParticleSystem.MinMaxCurve(-2.4f, 2.4f);

            var psr = go.GetComponent<ParticleSystemRenderer>();
            psr.sharedMaterial = mistMat;
            psr.shadowCastingMode = ShadowCastingMode.Off;
            psr.receiveShadows = false;

            var runner = go.AddComponent<DomengPulbosNozzleSprayRunner>();
            runner.Init(ps, mistMat);
            return runner;
        }

        /// <summary>
        /// Ultimate [X] Powder Puff (Baby Powder — Viper's Pit Scale!):
        /// Reuses & upgrades legacy Pulbos smoke (KALYEAH/PulboToonSmokeURP + T_PulboMistPuff_v2) into a towering,
        /// seamless 8.0m radius (16m wide), 12.0s billowing baby-powder dome with 26 instanced SM_FX_Domeng_PulbosCloudLobe
        /// meshes, scaled SM_FX_Domeng_PulbosPerimeter, drifting T_PulboMistPuff_v2 mist puffs, inside-cloud vision block,
        /// 5.0 dmg/sec (2.5 dmg / 0.5s), and shared Target_Pulbos_Cough!
        /// </summary>
        public static DomengPulbosPitRunner SpawnPulbosPowderPuffUltimate(
            Vector3 centerPos, float radius = 8.0f, float duration = 12.0f, float dps = 5.0f)
        {
            EnsureLoaded();
            float r   = Mathf.Max(2.0f, radius);
            float dur = Mathf.Max(2.0f, duration);

            var root = new GameObject("FX_Domeng_PulbosPowderPuff_8m_Ult");
            root.transform.position = centerPos;

            // 1. Grounded 8.0m Talcum Dust Perimeter Ring (SM_FX_Domeng_PulbosPerimeter native 2.0m -> radius/2.0f!)
            var matPerimChalk = CreateChalkMat("MAT_FX_Domeng_PulbosPerimChalk", ColPulbosWhite, ColPulbosSkyBlue, strength: 1.66f, alpha: 0.94f);
            var matPerimVeil  = CreateMistAuraMat("MAT_FX_Domeng_PulbosPerimVeil", ColPulbosMid, ColPulbosSkyBlue, vfxMode: 1f, strength: 1.42f, alpha: 0.64f, driftSpeed: 0.85f);

            GameObject perimGo = null;
            if (_prefabPulbosPerimeter != null)
            {
                perimGo = InstantiateWrapped("SM_FX_Domeng_PulbosPerimeter_Mesh", _prefabPulbosPerimeter, root.transform);
                perimGo.transform.localPosition = new Vector3(0f, 0.018f, 0f);
                ApplyNamedSubmeshMaterials(perimGo, new[]
                {
                    ("ChalkTalcumRing", matPerimChalk),
                    ("TalcumMistVeil",  matPerimVeil),
                }, castShadows: false);
            }

            // 2. 26 Instanced SM_FX_Domeng_PulbosCloudLobe Meshes driven by KALYEAH/PulboToonSmokeURP!
            //    Use 8 phase-staggered material variants (4 outer airy + 4 rich inner/crown) for organic breathing & SRP speed!
            var cloudMats = new Material[8];
            var cloudBaseAlphas = new float[8];
            for (int k = 0; k < 8; k++)
            {
                bool outer = k < 4;
                float baseA = outer ? 0.80f : 0.90f;
                cloudMats[k] = CreatePulbosCloudMat($"MAT_FX_Domeng_PulbosLobe_{k}", k * 1.17f, isOuterAiry: outer, alpha: baseA);
                cloudBaseAlphas[k] = baseA;
            }

            var ringOuter = new GameObject("PulbosRing_Outer12");
            ringOuter.transform.SetParent(root.transform, false);
            var ringMid = new GameObject("PulbosRing_Mid8");
            ringMid.transform.SetParent(root.transform, false);
            var ringCrown = new GameObject("PulbosRing_Crown6");
            ringCrown.transform.SetParent(root.transform, false);

            var lobes = new List<DomengPulbosPitRunner.CloudLobeEntry>(26);
            float scaleNorm = r / 8.0f;

            GameObject SpawnSingleCloudLobe(string nm, Transform parentTr, Material mat)
            {
                GameObject go;
                if (_prefabPulbosCloudLobe != null)
                {
                    go = InstantiateWrapped(nm, _prefabPulbosCloudLobe, parentTr);
                    ApplyNamedSubmeshMaterials(go, new[] { ("PulbosCloudMat", mat) }, castShadows: false);
                }
                else
                {
                    go = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                    go.name = nm;
                    UnityEngine.Object.Destroy(go.GetComponent<Collider>());
                    go.transform.SetParent(parentTr, false);
                    var mr = go.GetComponent<Renderer>();
                    mr.sharedMaterial = mat;
                    mr.shadowCastingMode = ShadowCastingMode.Off;
                    mr.receiveShadows = false;
                }
                return go;
            }

            // 2A. Outer Ring of 12 Lobes at r = 6.2m (0.775 * radius)
            for (int i = 0; i < 12; i++)
            {
                float ang = (i / 12f) * Mathf.PI * 2f;
                float lr = (6.05f + (i % 2) * 0.30f) * scaleNorm;
                float ly = (1.15f + (i % 3) * 0.34f) * scaleNorm;
                Vector3 basePos = new Vector3(Mathf.Cos(ang) * lr, ly, Mathf.Sin(ang) * lr);
                float xz = (2.32f + (i % 3) * 0.16f) * scaleNorm;
                float yy = (1.88f + (i % 2) * 0.22f) * scaleNorm;
                Vector3 baseScale = new Vector3(xz, yy, xz);

                var go = SpawnSingleCloudLobe($"PulbosLobe_Outer_{i:02d}", ringOuter.transform, cloudMats[i % 4]);
                go.transform.localPosition = basePos;
                go.transform.localRotation = Quaternion.Euler(0f, i * 37f, 0f);
                go.transform.localScale = Vector3.zero;
                lobes.Add(new DomengPulbosPitRunner.CloudLobeEntry
                {
                    tr = go.transform,
                    basePos = basePos,
                    baseScale = baseScale,
                    phase = i * 0.68f,
                    bobAmp = 0.12f,
                    ringLayer = 1
                });
            }

            // 2B. Mid Ring of 8 Lobes at r = 3.6m (0.45 * radius) — dense seamless interior fog!
            for (int i = 0; i < 8; i++)
            {
                float ang = (i / 8f) * Mathf.PI * 2f + 0.32f;
                float lr = (3.45f + (i % 2) * 0.32f) * scaleNorm;
                float ly = (1.42f + (i % 2) * 0.38f) * scaleNorm;
                Vector3 basePos = new Vector3(Mathf.Cos(ang) * lr, ly, Mathf.Sin(ang) * lr);
                float xz = (2.52f + (i % 2) * 0.24f) * scaleNorm;
                float yy = (2.00f + (i % 2) * 0.24f) * scaleNorm;
                Vector3 baseScale = new Vector3(xz, yy, xz);

                var go = SpawnSingleCloudLobe($"PulbosLobe_Mid_{i:02d}", ringMid.transform, cloudMats[4 + (i % 4)]);
                go.transform.localPosition = basePos;
                go.transform.localRotation = Quaternion.Euler(0f, i * 53f + 19f, 0f);
                go.transform.localScale = Vector3.zero;
                lobes.Add(new DomengPulbosPitRunner.CloudLobeEntry
                {
                    tr = go.transform,
                    basePos = basePos,
                    baseScale = baseScale,
                    phase = i * 0.94f + 1.1f,
                    bobAmp = 0.15f,
                    ringLayer = 0
                });
            }

            // 2C. Upper Dome Crown of 6 Lobes (y = 2.4..3.8m) — lush billowing dome top!
            for (int i = 0; i < 6; i++)
            {
                Vector3 basePos;
                Vector3 baseScale;
                if (i == 0)
                {
                    basePos = new Vector3(0f, 3.55f * scaleNorm, 0f);
                    baseScale = new Vector3(2.95f, 2.05f, 2.95f) * scaleNorm;
                }
                else
                {
                    float ang = ((i - 1) / 5f) * Mathf.PI * 2f + 0.25f;
                    float lr = 2.45f * scaleNorm;
                    float ly = (2.48f + (i % 2) * 0.56f) * scaleNorm;
                    basePos = new Vector3(Mathf.Cos(ang) * lr, ly, Mathf.Sin(ang) * lr);
                    float xz = (2.45f + (i % 2) * 0.25f) * scaleNorm;
                    float yy = (1.76f + (i % 2) * 0.22f) * scaleNorm;
                    baseScale = new Vector3(xz, yy, xz);
                }

                var go = SpawnSingleCloudLobe($"PulbosLobe_Crown_{i:02d}", ringCrown.transform, cloudMats[4 + (i % 4)]);
                go.transform.localPosition = basePos;
                go.transform.localRotation = Quaternion.Euler(0f, i * 67f, 0f);
                go.transform.localScale = Vector3.zero;
                lobes.Add(new DomengPulbosPitRunner.CloudLobeEntry
                {
                    tr = go.transform,
                    basePos = basePos,
                    baseScale = baseScale,
                    phase = i * 1.12f + 2.4f,
                    bobAmp = 0.18f,
                    ringLayer = 2
                });
            }

            // 3. Floating T_PulboMistPuff_v2 Soft Billboarding Talcum Mist Puffs drifting lazily inside!
            var mistMat = new Material(_shSpritesDefault ?? _shUnlitFallback)
            {
                name = "MAT_FX_Domeng_PulboMistPuff_Live",
                mainTexture = _texPulboMistPuff,
                color = new Color(0.98f, 0.995f, 1.00f, 0.72f)
            };

            var psList = new List<ParticleSystem>(2);
            psList.Add(BuildMistPuffParticles(root.transform, "FX_Pulbos_VolumeMistPuffs", mistMat, r, isGroundSkirt: false));
            psList.Add(BuildMistPuffParticles(root.transform, "FX_Pulbos_GroundSkirtPuffs", mistMat, r, isGroundSkirt: true));

            // 4. Soft sunlit talcum fill light inside the cloud arena
            var lGo = new GameObject("LGT_Domeng_PulbosUlt");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 2.2f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColPulbosSkyBlue;
            lgt.range = r * 1.35f;
            lgt.intensity = 3.2f;

            var runner = root.AddComponent<DomengPulbosPitRunner>();
            runner.Init(
                centerPos, r, dur, dps,
                perimGo != null ? perimGo.transform : null,
                matPerimChalk, matPerimVeil,
                ringOuter.transform, ringMid.transform, ringCrown.transform,
                lobes, cloudMats, cloudBaseAlphas,
                mistMat, psList, lgt);
            return runner;
        }

        private static ParticleSystem BuildMistPuffParticles(
            Transform parent, string name, Material mistMat, float radius, bool isGroundSkirt)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.transform.localPosition = isGroundSkirt ? Vector3.up * 0.42f : Vector3.up * 1.85f;
            if (isGroundSkirt)
                go.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);

            var ps = go.AddComponent<ParticleSystem>();
            var main = ps.main;
            main.startLifetime = new ParticleSystem.MinMaxCurve(2.0f, 3.2f);
            main.startSpeed = isGroundSkirt
                ? new ParticleSystem.MinMaxCurve(0.28f, 0.72f)
                : new ParticleSystem.MinMaxCurve(0.22f, 0.68f);
            main.startSize = isGroundSkirt
                ? new ParticleSystem.MinMaxCurve(radius * 0.34f, radius * 0.54f)
                : new ParticleSystem.MinMaxCurve(radius * 0.44f, radius * 0.74f);
            main.startRotation = new ParticleSystem.MinMaxCurve(0f, Mathf.PI * 2f);
            main.startColor = isGroundSkirt
                ? new ParticleSystem.MinMaxGradient(new Color(0.96f, 0.99f, 1.00f, 0.46f), new Color(0.86f, 0.94f, 1.00f, 0.38f))
                : new ParticleSystem.MinMaxGradient(new Color(1.00f, 0.99f, 0.96f, 0.64f), new Color(0.86f, 0.95f, 1.00f, 0.54f));
            main.maxParticles = isGroundSkirt ? 42 : 92;
            main.simulationSpace = ParticleSystemSimulationSpace.Local;

            var em = ps.emission;
            em.rateOverTime = isGroundSkirt ? 16f : 34f;
            em.SetBursts(new[] { new ParticleSystem.Burst(0.02f, isGroundSkirt ? (short)18 : (short)36) });

            var sh = ps.shape;
            sh.shapeType = isGroundSkirt ? ParticleSystemShapeType.Circle : ParticleSystemShapeType.Sphere;
            sh.radius = radius * (isGroundSkirt ? 0.90f : 0.86f);
            sh.radiusThickness = isGroundSkirt ? 0.55f : 1.0f;

            var col = ps.colorOverLifetime;
            col.enabled = true;
            var grad = new Gradient();
            grad.SetKeys(
                new[]
                {
                    new GradientColorKey(new Color(1.00f, 0.99f, 0.97f), 0f),
                    new GradientColorKey(new Color(0.90f, 0.96f, 1.00f), 1f)
                },
                new[]
                {
                    new GradientAlphaKey(0.00f, 0.00f),
                    new GradientAlphaKey(0.84f, 0.24f),
                    new GradientAlphaKey(0.72f, 0.70f),
                    new GradientAlphaKey(0.00f, 1.00f)
                });
            col.color = new ParticleSystem.MinMaxGradient(grad);

            var sz = ps.sizeOverLifetime;
            sz.enabled = true;
            sz.size = new ParticleSystem.MinMaxCurve(1f, new AnimationCurve(
                new Keyframe(0f, 0.58f), new Keyframe(0.38f, 1.06f), new Keyframe(1f, 1.35f)));

            var rot = ps.rotationOverLifetime;
            rot.enabled = true;
            rot.z = new ParticleSystem.MinMaxCurve(-0.35f, 0.35f);

            if (!isGroundSkirt)
            {
                var vel = ps.velocityOverLifetime;
                vel.enabled = true;
                vel.orbitalY = 0.55f;
                vel.y = 0.22f;
            }

            var psr = go.GetComponent<ParticleSystemRenderer>();
            psr.sharedMaterial = mistMat;
            psr.sortingFudge = -1f;
            psr.shadowCastingMode = ShadowCastingMode.Off;
            psr.receiveShadows = false;
            return ps;
        }

        /// <summary>
        /// Grounded preview ring (SM_FX_Domeng_GroundPreviewRing, native 2.0m radius) scaled cleanly to `radius`
        /// (8.0m talcum sky-blue for Powder Puff Ult, or crimson-gold for Lubid catch / Kabayo slam preview!).
        /// </summary>
        public static GameObject SpawnGroundPreviewRing(Transform parent, float radius, bool crimsonTheme = false)
        {
            EnsureLoaded();
            float r = Mathf.Max(0.25f, radius);
            var ring = InstantiateWrapped("FX_Domeng_GroundPreviewRing", _prefabGroundPreviewRing, parent);
            float xzScale = r / NATIVE_UNIT_RADIUS;
            ring.transform.localScale = new Vector3(xzScale, 1.0f, xzScale);

            Color chalkCore = crimsonTheme ? ColSunGold : ColPulbosWhite;
            Color chalkEdge = crimsonTheme ? ColLubidCrimson : ColPulbosSkyBlue;
            Color washInner = crimsonTheme ? ColHorseCherryRed : ColPulbosMid;
            Color washOuter = crimsonTheme ? ColSunGold : ColPulbosSkyBlue;

            var matChalk = CreateChalkMat("MAT_FX_Domeng_PreviewChalk", chalkCore, chalkEdge, strength: 1.68f, alpha: 0.96f);
            var matWash  = CreateMistAuraMat("MAT_FX_Domeng_PreviewWash", washInner, washOuter, vfxMode: 1f, strength: 1.26f, alpha: crimsonTheme ? 0.30f : 0.24f, driftSpeed: 0.72f, hollowCenter: 0f);

            ApplyNamedSubmeshMaterials(ring, new[]
            {
                ("ChalkTalcumRing", matChalk),
                ("PreviewWash",     matWash),
            }, castShadows: false);

            var handle = ring.AddComponent<DomengPreviewRingHandle>();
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

        internal static void ShowToast(string msg, float dur = 2.0f)
        {
            if (KalyeahVisualStyleSwitcher.Instance != null)
                KalyeahVisualStyleSwitcher.Instance.ShowToast(msg, dur);
        }
    }

    // =========================================================================
    // LIVE FX RUNNERS (8.0m PULBOS POWDER PUFF PIT, IMPACT BURSTS, PREVIEW!)
    // =========================================================================

    /// <summary>
    /// Ultimate [X] Powder Puff (Baby Powder) 8.0m Radius (16m Wide) Viper's-Pit-Scale Runner:
    /// - Smooth 0.55s billowing expansion & 1.10s airy drift-away dissipation
    /// - 26 instanced SM_FX_Domeng_PulbosCloudLobe meshes driven by KALYEAH/PulboToonSmokeURP + drifting T_PulboMistPuff_v2 puffs
    /// - Inside-cloud nearsight vision block (soft milky powder-blue OnGUI veil + inward nearsight sky-blocker dome +
    ///   temporary RenderSettings.fog boost cleanly restored on exit/disable/destroy!)
    /// - Every 0.5s deals 2.5 dmg (= 5.0 dmg/sec!) + refreshes Target_Pulbos_Cough on all active BlendTargetBots inside 8.0m!
    /// </summary>
    public class DomengPulbosPitRunner : MonoBehaviour
    {
        public struct CloudLobeEntry
        {
            public Transform tr;
            public Vector3 basePos;
            public Vector3 baseScale;
            public float phase;
            public float bobAmp;
            public int ringLayer; // 0 = Core/Mid (Beat 1), 1 = Outer Wall (Beat 2), 2 = Canopy Crown (Beat 3)
        }

        private const float EXPAND_DURATION    = 0.55f;
        private const float DISSIPATE_DURATION = 1.10f;
        private const float TICK_INTERVAL      = 0.50f;
        private const float COUGH_REFRESH_DUR  = 0.95f;

        // Shared fog state restoration across any active Pulbos Pit instances (prevents stuck fog!)
        private static readonly List<DomengPulbosPitRunner> ActivePits = new List<DomengPulbosPitRunner>(2);
        private static bool _fogCaptured;
        private static bool _origFogEnabled;
        private static FogMode _origFogMode;
        private static Color _origFogColor;
        private static float _origFogStart;
        private static float _origFogEnd;
        private static Texture2D _sharedVignetteTex;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetFogStatics()
        {
            ActivePits.Clear();
            _fogCaptured = false;
            _sharedVignetteTex = null;
        }

        private Vector3 _centerPos;
        private float _radius = 8.0f;
        private float _duration = 12.0f;
        private float _dps = 5.0f;
        private float _elapsed;
        private float _nextDmgTickAt;
        private bool _stoppedParticles;
        private float _insideAlpha;

        private Transform _perimTr;
        private Material _matPerimChalk;
        private Material _matPerimVeil;
        private Transform _ringOuterTr;
        private Transform _ringMidTr;
        private Transform _ringCrownTr;
        private List<CloudLobeEntry> _lobes;
        private Material[] _cloudMats;
        private float[] _cloudBaseAlphas;
        private Material _mistMat;
        private List<ParticleSystem> _particleSystems;
        private Light _light;

        private GameObject _nearsightDome;
        private Mesh _nearsightDomeMesh;
        private Material _nearsightDomeMat;
        private readonly List<BlendTargetBot> _botBuf = new List<BlendTargetBot>(16);

        public float Remaining => Mathf.Max(0f, _duration - _elapsed);
        public bool IsActive => _elapsed < _duration;

        public void Init(
            Vector3 centerPos, float radius, float duration, float dps,
            Transform perimTr, Material matPerimChalk, Material matPerimVeil,
            Transform ringOuterTr, Transform ringMidTr, Transform ringCrownTr,
            List<CloudLobeEntry> lobes, Material[] cloudMats, float[] cloudBaseAlphas,
            Material mistMat, List<ParticleSystem> particleSystems, Light light)
        {
            _centerPos = centerPos;
            _radius = Mathf.Max(2.0f, radius);
            _duration = Mathf.Max(2.0f, duration);
            _dps = Mathf.Max(0f, dps);
            _elapsed = 0f;
            _nextDmgTickAt = 0.25f; // First cough & damage pulse hits briskly as cloud erupts!

            _perimTr = perimTr;
            _matPerimChalk = matPerimChalk;
            _matPerimVeil = matPerimVeil;
            _ringOuterTr = ringOuterTr;
            _ringMidTr = ringMidTr;
            _ringCrownTr = ringCrownTr;
            _lobes = lobes;
            _cloudMats = cloudMats;
            _cloudBaseAlphas = cloudBaseAlphas;
            _mistMat = mistMat;
            _particleSystems = particleSystems;
            _light = light;

            if (_perimTr != null)
            {
                float xz = _radius / DomengVFXFactory.NATIVE_UNIT_RADIUS;
                _perimTr.localScale = new Vector3(xz * 0.22f, 1f, xz * 0.22f);
            }

            CaptureOriginalFogOnce();
            if (!ActivePits.Contains(this)) ActivePits.Add(this);
            EnsureSharedVignetteTex();
            BuildInwardNearsightDome();
        }

        public void ForceDissipateEarly()
        {
            if (_elapsed < _duration - DISSIPATE_DURATION)
                _elapsed = _duration - DISSIPATE_DURATION;
        }

        private static void CaptureOriginalFogOnce()
        {
            if (_fogCaptured) return;
            _fogCaptured = true;
            _origFogEnabled = RenderSettings.fog;
            _origFogMode    = RenderSettings.fogMode;
            _origFogColor   = RenderSettings.fogColor;
            _origFogStart   = RenderSettings.fogStartDistance;
            _origFogEnd     = RenderSettings.fogEndDistance;
        }

        private static void RestoreOriginalFogIfNoOwner()
        {
            if (!_fogCaptured) return;
            for (int i = 0; i < ActivePits.Count; i++)
            {
                var p = ActivePits[i];
                if (p != null && p.isActiveAndEnabled && p._insideAlpha > 0.01f)
                    return;
            }
            RenderSettings.fog              = _origFogEnabled;
            RenderSettings.fogMode          = _origFogMode;
            RenderSettings.fogColor         = _origFogColor;
            RenderSettings.fogStartDistance = _origFogStart;
            RenderSettings.fogEndDistance   = _origFogEnd;
        }

        private static void EnsureSharedVignetteTex()
        {
            if (_sharedVignetteTex != null) return;
            const int size = 128;
            var tex = new Texture2D(size, size, TextureFormat.RGBA32, false)
            {
                name = "TEX_Domeng_PulbosNearsightVignette",
                wrapMode = TextureWrapMode.Clamp
            };
            float half = (size - 1) * 0.5f;
            var cols = new Color[size * size];
            for (int y = 0; y < size; y++)
            {
                for (int x = 0; x < size; x++)
                {
                    float nx = (x - half) / half;
                    float ny = (y - half) / half;
                    float r = Mathf.Sqrt(nx * nx + ny * ny);
                    // Gentle translucent milky center (0.24 alpha so Domeng & close enemies stay crisp!) -> thick misty veil edges (0.94 alpha)!
                    float edge = Mathf.Clamp01((r - 0.26f) / 0.84f);
                    float a = Mathf.Lerp(0.24f, 0.94f, edge * edge * (3f - 2f * edge));
                    cols[y * size + x] = new Color(1f, 1f, 1f, a);
                }
            }
            tex.SetPixels(cols);
            tex.Apply(false, true);
            _sharedVignetteTex = tex;
        }

        private void BuildInwardNearsightDome()
        {
            _nearsightDome = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            _nearsightDome.name = "FX_Domeng_PulbosNearsightDome";
            UnityEngine.Object.Destroy(_nearsightDome.GetComponent<Collider>());

            // Flip triangle winding inward so dome renders softly from inside Domeng's 8m Powder Puff!
            var mf = _nearsightDome.GetComponent<MeshFilter>();
            _nearsightDomeMesh = UnityEngine.Object.Instantiate(mf.sharedMesh);
            int[] tris = _nearsightDomeMesh.triangles;
            for (int i = 0; i < tris.Length; i += 3)
            {
                int tmp = tris[i]; tris[i] = tris[i + 1]; tris[i + 1] = tmp;
            }
            _nearsightDomeMesh.triangles = tris;
            _nearsightDomeMesh.RecalculateNormals();
            mf.sharedMesh = _nearsightDomeMesh;

            Shader sh = Shader.Find("Sprites/Default") ?? Shader.Find("Universal Render Pipeline/Unlit");
            _nearsightDomeMat = new Material(sh)
            {
                name = "MAT_Domeng_PulbosNearsightDome",
                color = new Color(0.92f, 0.965f, 1.00f, 0f),
                renderQueue = 2990
            };
            var mr = _nearsightDome.GetComponent<MeshRenderer>();
            mr.sharedMaterial = _nearsightDomeMat;
            mr.shadowCastingMode = ShadowCastingMode.Off;
            mr.receiveShadows = false;
            _nearsightDome.transform.localScale = Vector3.one * 10.6f; // ~5.3m radius around camera
            _nearsightDome.SetActive(false);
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

            // Smooth 0.55s billowing expansion & 1.10s airy drift-away dissipation!
            float expandU = Mathf.Clamp01(_elapsed / EXPAND_DURATION);
            float expandEase = 1f - Mathf.Pow(1f - expandU, 3f);

            float fadeU = remaining < DISSIPATE_DURATION
                ? Mathf.Clamp01(remaining / DISSIPATE_DURATION)
                : 1f;
            float fadeSmooth = fadeU * fadeU * (3f - 2f * fadeU);
            float driftAway = 1f - fadeSmooth;

            if (remaining <= DISSIPATE_DURATION && !_stoppedParticles && _particleSystems != null)
            {
                _stoppedParticles = true;
                for (int i = 0; i < _particleSystems.Count; i++)
                {
                    if (_particleSystems[i] != null)
                        _particleSystems[i].Stop(true, ParticleSystemStopBehavior.StopEmitting);
                }
            }

            // Gentle counter-rotating cloud swirl for living billowing depth
            if (_ringOuterTr != null) _ringOuterTr.Rotate(0f,  11f * dt, 0f, Space.Self);
            if (_ringMidTr   != null) _ringMidTr.Rotate(0f,   -15f * dt, 0f, Space.Self);
            if (_ringCrownTr != null) _ringCrownTr.Rotate(0f,   8f * dt, 0f, Space.Self);

            float targetPerimXz = _radius / DomengVFXFactory.NATIVE_UNIT_RADIUS;
            if (_perimTr != null)
            {
                float xz = Mathf.Lerp(targetPerimXz * 0.22f, targetPerimXz, expandEase);
                _perimTr.localScale = new Vector3(xz, 1f, xz);
            }
            if (_matPerimChalk != null && _matPerimChalk.HasProperty("_Alpha"))
                _matPerimChalk.SetFloat("_Alpha", 0.94f * expandEase * fadeSmooth);
            if (_matPerimVeil != null && _matPerimVeil.HasProperty("_Alpha"))
                _matPerimVeil.SetFloat("_Alpha", 0.64f * expandEase * fadeSmooth);

            // Animate all 26 PulboToonSmokeURP cloud lobes with staggered 3-beat AAA bloom (ZERO thinning!):
            // Beat 1: Core/Mid 8 burst first with elastic puff overshoot -> Beat 2: Outer 12 wall surges -> Beat 3: Crown 6 rises!
            if (_lobes != null)
            {
                float fadeInflate = Mathf.Lerp(1.18f, 1.0f, fadeSmooth);
                for (int i = 0; i < _lobes.Count; i++)
                {
                    var lobe = _lobes[i];
                    if (lobe.tr == null) continue;

                    float delay = lobe.ringLayer == 0 ? 0.00f : (lobe.ringLayer == 1 ? 0.07f : 0.14f);
                    float bloomDur = lobe.ringLayer == 0 ? 0.36f : (lobe.ringLayer == 1 ? 0.48f : 0.58f);
                    float lu = Mathf.Clamp01((_elapsed - delay) / bloomDur);
                    float lEase = 1f - Mathf.Pow(1f - lu, 3f);
                    float overshoot = 1f + 0.085f * Mathf.Sin(lu * Mathf.PI) * (1f - lu * 0.55f);
                    float scaleEnv = lEase * overshoot * fadeInflate;

                    float bob = Mathf.Sin(_elapsed * 1.85f + lobe.phase) * lobe.bobAmp;
                    float breath = 1f + 0.048f * Mathf.Sin(_elapsed * 2.15f + lobe.phase * 1.3f);
                    // Staggered outward surge during initial 3-beat bloom so puffs roll organically from Domeng's shake!
                    Vector3 bloomPos = Vector3.Lerp(lobe.basePos * 0.38f, lobe.basePos, lEase);
                    lobe.tr.localPosition = bloomPos + Vector3.up * (bob + driftAway * 1.85f);
                    lobe.tr.localScale = lobe.baseScale * (scaleEnv * breath);
                }
            }

            if (_cloudMats != null)
            {
                // Subtle sunlit Manila afternoon rim warmth shimmer across all 26 billowing lobes!
                Color warmSunRim = new Color(1.00f, 0.960f, 0.825f, 1f);
                for (int i = 0; i < _cloudMats.Length; i++)
                {
                    var m = _cloudMats[i];
                    if (m == null) continue;
                    float a = _cloudBaseAlphas[i] * expandEase * fadeSmooth;
                    if (m.HasProperty("_Alpha")) m.SetFloat("_Alpha", a);
                    else m.color = new Color(0.95f, 0.98f, 1.00f, a);
                    if (m.HasProperty("_RimGlowColor"))
                    {
                        float rimWave = 0.5f + 0.5f * Mathf.Sin(_elapsed * 1.75f + i * 0.95f);
                        m.SetColor("_RimGlowColor", Color.Lerp(DomengVFXFactory.ColPulbosRim, warmSunRim, rimWave * 0.65f));
                    }
                }
            }

            if (_light != null)
                _light.intensity = 3.2f * expandEase * fadeSmooth;

            // Every 0.5s: 2.5 dmg (= 5.0 dmg/sec!) + refresh shared Target_Pulbos_Cough on enemies inside 8.0m!
            if (remaining > 0.25f && _elapsed >= _nextDmgTickAt)
            {
                _nextDmgTickAt += TICK_INTERVAL;
                ApplyPulbosTickDamageAndCough();
            }

            UpdateInsideCloudVisionBlock(dt, expandEase * fadeSmooth);
        }

        private void ApplyPulbosTickDamageAndCough()
        {
            DomengVFXFactory.CollectActiveBots(_botBuf);
            float rSq = _radius * _radius;
            float tickDmg = _dps * TICK_INTERVAL; // 5.0 * 0.5 = exact 2.5 dmg/tick!

            for (int i = 0; i < _botBuf.Count; i++)
            {
                var bot = _botBuf[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;

                Vector3 delta = bot.transform.position - _centerPos;
                if (Mathf.Abs(delta.y) > 3.6f) continue;

                float flatSq = delta.x * delta.x + delta.z * delta.z;
                if (flatSq > rSq) continue;

                if (tickDmg > 0.01f)
                    bot.ApplyDamage(tickDmg, bot.transform.position + Vector3.up * 0.72f, Vector3.up);

                if (bot.IsAlive)
                    bot.TriggerPulbosCough(COUGH_REFRESH_DUR);
            }
        }

        private void UpdateInsideCloudVisionBlock(float dt, float cloudEnv)
        {
            Camera cam = Camera.main;
            float targetInside = 0f;

            if (cam != null && cloudEnv > 0.02f)
            {
                Vector3 camPos = cam.transform.position;
                float flatDist = Vector2.Distance(new Vector2(camPos.x, camPos.z), new Vector2(_centerPos.x, _centerPos.z));
                float dy = camPos.y - _centerPos.y;
                if (flatDist < _radius && dy >= -1.2f && dy <= 4.8f)
                {
                    float edgeT = Mathf.Clamp01((_radius - flatDist) / 1.65f);
                    targetInside = edgeT * cloudEnv;
                }
            }

            _insideAlpha = Mathf.Lerp(_insideAlpha, targetInside, Mathf.Clamp01(dt * 8.5f));

            // Only the strongest active Pulbos Pit drives global RenderSettings.fog cleanly!
            float maxOther = 0f;
            for (int i = 0; i < ActivePits.Count; i++)
            {
                var other = ActivePits[i];
                if (other != null && other != this && other._insideAlpha > maxOther)
                    maxOther = other._insideAlpha;
            }

            if (_insideAlpha > 0.01f && _insideAlpha >= maxOther)
            {
                float t = Mathf.Clamp01(_insideAlpha);
                float fogCurve = 1f - Mathf.Pow(1f - t, 2.6f);

                RenderSettings.fog = true;
                RenderSettings.fogMode = FogMode.Linear;
                Color talcumFog = new Color(0.92f, 0.965f, 1.00f, 1.0f);
                RenderSettings.fogColor = Color.Lerp(_origFogColor, talcumFog, fogCurve);
                RenderSettings.fogStartDistance = Mathf.Lerp(_origFogStart, 1.60f, fogCurve);
                RenderSettings.fogEndDistance   = Mathf.Lerp(_origFogEnd,   5.20f, fogCurve);

                if (_nearsightDome != null && _nearsightDomeMat != null && cam != null)
                {
                    _nearsightDome.SetActive(true);
                    _nearsightDome.transform.position = cam.transform.position;
                    _nearsightDomeMat.color = new Color(0.92f, 0.965f, 1.00f, Mathf.Clamp01(fogCurve * 0.92f));
                }
            }
            else
            {
                if (_nearsightDome != null && _nearsightDome.activeSelf)
                    _nearsightDome.SetActive(false);
                if (maxOther <= 0.01f)
                    RestoreOriginalFogIfNoOwner();
            }
        }

        private void OnGUI()
        {
            if (_insideAlpha <= 0.015f || _sharedVignetteTex == null) return;
            // Draw behind HUD / Minimap / Mobile Touch Controls
            GUI.depth = 12;
            float a = Mathf.Clamp01(_insideAlpha);
            float pulse = 0.93f + 0.07f * Mathf.Sin(Time.time * 4.4f);
            Color prev = GUI.color;
            GUI.color = new Color(0.94f, 0.98f, 1.00f, a * 0.84f * pulse);
            GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), _sharedVignetteTex, ScaleMode.StretchToFill);
            GUI.color = prev;
        }

        private void OnDisable()
        {
            _insideAlpha = 0f;
            if (_nearsightDome != null) _nearsightDome.SetActive(false);
            ActivePits.Remove(this);
            RestoreOriginalFogIfNoOwner();
        }

        private void OnDestroy()
        {
            _insideAlpha = 0f;
            ActivePits.Remove(this);
            RestoreOriginalFogIfNoOwner();

            if (_nearsightDome != null) Destroy(_nearsightDome);
            if (_nearsightDomeMesh != null) Destroy(_nearsightDomeMesh);
            if (_nearsightDomeMat != null) Destroy(_nearsightDomeMat);
            if (_matPerimChalk != null) Destroy(_matPerimChalk);
            if (_matPerimVeil != null) Destroy(_matPerimVeil);
            if (_mistMat != null) Destroy(_mistMat);
            if (_cloudMats != null)
            {
                for (int i = 0; i < _cloudMats.Length; i++)
                    if (_cloudMats[i] != null) Destroy(_cloudMats[i]);
            }
        }
    }

    /// <summary>
    /// Organic 3-beat AAA expanding burst runner for Hilahang Lubid yank catch, Kabayo-Kabayuhan slam impact,
    /// hoof-bounce dust puffs, and directional Pulbos shaker nozzle spray bursts!
    /// Beat 1 (0..24%): Explosive elastic snap-out with punch overshoot
    /// Beat 2 (24..52%): Crisp high-readability peak hold settling smoothly
    /// Beat 3 (52..100%): Airy outward billow coast & silky dissolve!
    /// </summary>
    public class DomengBurstPopRunner : MonoBehaviour
    {
        private Transform _meshTr;
        private Material[] _mats;
        private float[] _baseAlphas;
        private Light _light;
        private float _startScale = 0.30f;
        private float _endScale = 1.20f;
        private float _duration = 0.56f;
        private float _spinDegPerSec = 140f;
        private float _riseMeters;
        private Vector3 _worldDriftVel;
        private Vector3 _baseLocalPos;
        private Vector3 _baseWorldPos;
        private float _elapsed;
        private float _peakLightInt = 4.6f;

        public void Init(
            Transform meshTr, Material[] mats, Light light,
            float startScale, float endScale, float duration,
            float spinDegPerSec = 140f, float riseMeters = 0f,
            Vector3 worldDriftVel = default)
        {
            _meshTr = meshTr;
            _mats = mats;
            _light = light;
            _startScale = startScale;
            _endScale = endScale;
            _duration = Mathf.Max(0.16f, duration);
            _spinDegPerSec = spinDegPerSec;
            _riseMeters = riseMeters;
            _worldDriftVel = worldDriftVel;
            _baseWorldPos = transform.position;
            if (_light != null)
                _peakLightInt = Mathf.Max(2.0f, _light.intensity);

            if (_meshTr != null)
            {
                _baseLocalPos = _meshTr.localPosition;
                _meshTr.localScale = Vector3.one * _startScale;
            }
            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                    _baseAlphas[i] = (_mats[i] != null && _mats[i].HasProperty("_Alpha"))
                        ? _mats[i].GetFloat("_Alpha") : 0.90f;
            }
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

            // Crisp 3-Beat AAA Timing Curve:
            // Beat 1 (0.00..0.24): Fast snap-out with elastic 1.09x overshoot punch!
            // Beat 2 (0.24..0.52): Settle cleanly 1.09x -> 1.00x at crisp full readability!
            // Beat 3 (0.52..1.00): Gentle billowing coast 1.00x -> 1.12x while fading silkily!
            float scMult;
            if (u < 0.24f)
            {
                float b1 = u / 0.24f;
                float ease1 = 1f - Mathf.Pow(1f - b1, 3f);
                scMult = Mathf.Lerp(_startScale, _endScale * 1.09f, ease1);
            }
            else if (u < 0.52f)
            {
                float b2 = (u - 0.24f) / 0.28f;
                scMult = Mathf.Lerp(_endScale * 1.09f, _endScale, b2 * b2 * (3f - 2f * b2));
            }
            else
            {
                float b3 = (u - 0.52f) / 0.48f;
                scMult = Mathf.Lerp(_endScale, _endScale * 1.12f, b3);
            }

            // Beat 1 rapid alpha pop-in -> Beat 2 solid read -> Beat 3 silky fade!
            float alphaIn = Mathf.Clamp01(u / 0.08f);
            float alphaOut = 1f - Mathf.SmoothStep(0.42f, 1.0f, u);
            float fade = alphaIn * alphaOut;

            if (_worldDriftVel.sqrMagnitude > 1e-4f)
            {
                // Decelerating powdery air drag as puff streams out of sifter nozzle!
                float dragCurve = 1f - Mathf.Pow(1f - u, 2.1f);
                transform.position = _baseWorldPos + _worldDriftVel * (dragCurve * _duration * 0.68f);
            }

            if (_meshTr != null)
            {
                _meshTr.localScale = Vector3.one * scMult;
                float spinRate = _spinDegPerSec * Mathf.Lerp(1.35f, 0.45f, u);
                _meshTr.Rotate(0f, spinRate * dt, 0f, Space.Self);
                if (_riseMeters > 0.001f)
                    _meshTr.localPosition = _baseLocalPos + Vector3.up * (_riseMeters * (1f - Mathf.Pow(1f - u, 1.6f)));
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

            if (_light != null)
                _light.intensity = _peakLightInt * Mathf.Exp(-u * 5.8f);
        }

        private void OnDestroy()
        {
            if (_mats == null) return;
            for (int i = 0; i < _mats.Length; i++)
                if (_mats[i] != null) Destroy(_mats[i]);
        }
    }

    /// <summary>
    /// Live continuous talcum nozzle spray cone runner anchored to SM_Prop_DomengPulbosBottle's blue sifter cap!
    /// Emits steady billowing talcum spray while shaking + pulses a dense puff gust on every overhead beat,
    /// then cleanly stops emitting and self-destructs once all streaming powder particles dissipate!
    /// </summary>
    public class DomengPulbosNozzleSprayRunner : MonoBehaviour
    {
        private ParticleSystem _ps;
        private Material _mat;
        private bool _stopping;
        private float _stopElapsed;

        public void Init(ParticleSystem ps, Material mat)
        {
            _ps = ps;
            _mat = mat;
        }

        public void PulseBeat(int count = 24)
        {
            if (_ps != null && !_stopping)
                _ps.Emit(Mathf.Max(6, count));
        }

        public void StopAndDetach()
        {
            if (_stopping) return;
            _stopping = true;
            _stopElapsed = 0f;
            transform.SetParent(null, true);
            if (_ps != null)
                _ps.Stop(true, ParticleSystemStopBehavior.StopEmitting);
        }

        private void Update()
        {
            if (!_stopping) return;
            _stopElapsed += Time.deltaTime;
            if (_stopElapsed >= 1.15f || (_ps != null && !_ps.IsAlive(true)))
                Destroy(gameObject);
        }

        private void OnDestroy()
        {
            if (_mat != null) Destroy(_mat);
        }
    }

    /// <summary>
    /// Live multi-segment fluttering bright red Filipino Hilahang Lubid center cloth marker!
    /// Tracks exact midpoint & tangent along Domeng's 16-point dynamic catenary rope while
    /// rippling twin 2-segment crimson cloth ribbon tails in pull velocity + wind + catch shock-waves!
    /// </summary>
    public class DomengLubidClothMarkerAnim : MonoBehaviour
    {
        private Transform[] _upperPivots;
        private Transform[] _lowerPivots;

        public void Init(Transform[] upperPivots, Transform[] lowerPivots)
        {
            _upperPivots = upperPivots;
            _lowerPivots = lowerPivots;
        }

        public void UpdateFlutter(Vector3 ropeMidPos, Vector3 ropeTangent, Vector3 streamBackDir, bool taut, float shockPulse)
        {
            transform.position = ropeMidPos;
            Vector3 fwd = ropeTangent.sqrMagnitude > 1e-4f ? ropeTangent.normalized : Vector3.forward;
            Quaternion ropeRot = Quaternion.LookRotation(fwd, Vector3.up);
            float snapRoll = Mathf.Sin(Time.time * (taut ? 32f : 18f)) * (taut ? 11f : 18f) + shockPulse * Mathf.Sin(Time.time * 68f) * 24f;
            transform.rotation = ropeRot * Quaternion.Euler(0f, 0f, snapRoll);

            if (_upperPivots == null || _lowerPivots == null) return;

            float t = Time.time;
            float speedDrag = taut ? 34f : 48f;
            // Project streamBackDir into local marker space so ribbons genuinely trail opposite rope velocity!
            Vector3 localBack = transform.InverseTransformDirection(streamBackDir.sqrMagnitude > 1e-4f ? streamBackDir.normalized : -fwd);
            float trailPitch = Mathf.Clamp(localBack.z * speedDrag, -52f, 52f);

            for (int i = 0; i < _upperPivots.Length; i++)
            {
                float side = i == 0 ? -1f : 1f;
                float phase = t * (taut ? 28f : 19f) + i * 1.9f;
                float flutterAmp = (taut ? 20f : 14f) + shockPulse * 28f;

                if (_upperPivots[i] != null)
                {
                    float swayZ = side * (16f + 8f * Mathf.Sin(phase * 0.8f)) + Mathf.Sin(phase) * flutterAmp * 0.65f;
                    float waveX = trailPitch + Mathf.Cos(phase * 1.15f) * flutterAmp * 0.55f;
                    float twistY = Mathf.Sin(phase * 0.9f) * 22f;
                    _upperPivots[i].localRotation = Quaternion.Euler(waveX, twistY, swayZ);
                }
                if (i < _lowerPivots.Length && _lowerPivots[i] != null)
                {
                    // Trailing secondary wave phase-lagged behind upper cloth segment for authentic fluttering cotton!
                    float lagPhase = phase - 1.15f;
                    float wave2X = trailPitch * 0.45f + Mathf.Sin(lagPhase * 1.25f) * flutterAmp * 0.95f;
                    float sway2Z = Mathf.Cos(lagPhase) * flutterAmp * 0.72f;
                    _lowerPivots[i].localRotation = Quaternion.Euler(wave2X, 0f, sway2Z);
                }
            }
        }
    }

    /// <summary>
    /// REAL 10-BONE INFLATABLE PLAYHORSE LIVE SKELETON ANIMATOR (LateUpdate):
    /// Brings SK_Prop_InflatableHorse.fbx's actual 10 bones alive in Unity WITHOUT modifying the FBX:
    ///   root, belly_core, neck_head, ear.L, ear.R, tail, leg_front.L, leg_front.R, leg_back.L, leg_back.R
    /// Uses rest-pose horse-space basis projection so pitch/yaw/roll & squash-stretch are 100% axis-exact!
    ///   - HoldIdle:   pneumatic vinyl breathing squish on belly_core, playful ear wiggles, happy tail wag, eager head nod
    ///   - Charging:   synced 1:1 to Kabayo_ChargeLoop (0.80s) — rubber landing compression & apex stretch on belly_core,
    ///                 galloping front leg tuck & hind leg kick, aerodynamic flopping ears, forward head lean, rapid tail wag!
    ///   - SlamImpact: dramatic elastic rubber front-compression rebound squish on belly_core, nose-boop neck_head recoil,
    ///                 wide dramatic ear flop, splayed front bracing legs & tail whip!
    /// </summary>
    public class DomengPlayhorseBoneAnim : MonoBehaviour
    {
        public enum HorseAnimMode { HoldIdle, Charging, SlamImpact }

        private struct BoneRec
        {
            public Transform tr;
            public Vector3 restLocalPos;
            public Quaternion restLocalRot;
            public Vector3 restLocalScale;
            public Vector3 axisRight; // horse +X in bone's own local frame
            public Vector3 axisUp;    // horse +Y in bone's own local frame
            public Vector3 axisFwd;   // horse +Z in bone's own local frame
            public Vector3 parentUp;  // horse +Y in bone.parent's local frame (for belly sink!)
            public float sideSign;    // +1 right (+X), -1 left (-X) in horseRoot space
            public bool valid;
        }

        private Transform _horseRoot;
        private bool _initialized;

        private BoneRec _bRoot;
        private BoneRec _bBelly;
        private BoneRec _bNeckHead;
        private BoneRec _bEarL;
        private BoneRec _bEarR;
        private BoneRec _bTail;
        private BoneRec _bLegFL;
        private BoneRec _bLegFR;
        private BoneRec _bLegBL;
        private BoneRec _bLegBR;

        private HorseAnimMode _mode = HorseAnimMode.HoldIdle;
        private float _idleTime;
        private float _mountBounceTimer;
        private float _chargeCycleU;
        private float _chargeHopY;
        private float _slamElapsed;
        private bool _slamHitEnemy;

        public void Initialize(Transform horseRoot)
        {
            _horseRoot = horseRoot != null ? horseRoot : transform;
            _initialized = true;

            _bRoot     = CaptureBone("root");
            _bBelly    = CaptureBone("belly_core");
            _bNeckHead = CaptureBone("neck_head");
            _bEarL     = CaptureBone("ear.L");
            _bEarR     = CaptureBone("ear.R");
            _bTail     = CaptureBone("tail");
            _bLegFL    = CaptureBone("leg_front.L");
            _bLegFR    = CaptureBone("leg_front.R");
            _bLegBL    = CaptureBone("leg_back.L");
            _bLegBR    = CaptureBone("leg_back.R");
        }

        private BoneRec CaptureBone(string exactName)
        {
            var rec = new BoneRec { valid = false };
            if (_horseRoot == null) return rec;
            Transform found = FindChildRecursive(_horseRoot, exactName);
            if (found == null) return rec;

            rec.tr = found;
            rec.restLocalPos = found.localPosition;
            rec.restLocalRot = found.localRotation;
            rec.restLocalScale = found.localScale;
            rec.axisRight = found.InverseTransformDirection(_horseRoot.right).normalized;
            rec.axisUp    = found.InverseTransformDirection(_horseRoot.up).normalized;
            rec.axisFwd   = found.InverseTransformDirection(_horseRoot.forward).normalized;
            rec.parentUp  = found.parent != null
                ? found.parent.InverseTransformDirection(_horseRoot.up).normalized
                : Vector3.up;
            float lx = _horseRoot.InverseTransformPoint(found.position).x;
            rec.sideSign = lx >= 0f ? 1f : -1f;
            rec.valid = true;
            return rec;
        }

        private static Transform FindChildRecursive(Transform root, string targetName)
        {
            foreach (Transform t in root.GetComponentsInChildren<Transform>(true))
            {
                if (string.Equals(t.name, targetName, StringComparison.Ordinal))
                    return t;
            }
            return null;
        }

        public void SetHoldIdle(bool triggerMountBounce = false)
        {
            _mode = HorseAnimMode.HoldIdle;
            if (triggerMountBounce)
                _mountBounceTimer = 0.45f;
        }

        public void SetCharging(float cycleU, float hopY)
        {
            _mode = HorseAnimMode.Charging;
            _chargeCycleU = Mathf.Repeat(cycleU, 1f);
            _chargeHopY = Mathf.Max(0f, hopY);
        }

        public void SetSlamImpact(float elapsed, bool hitEnemy)
        {
            _mode = HorseAnimMode.SlamImpact;
            _slamElapsed = Mathf.Max(0f, elapsed);
            _slamHitEnemy = hitEnemy;
        }

        public void ResetToRest()
        {
            if (!_initialized) return;
            RestoreBone(_bRoot);
            RestoreBone(_bBelly);
            RestoreBone(_bNeckHead);
            RestoreBone(_bEarL);
            RestoreBone(_bEarR);
            RestoreBone(_bTail);
            RestoreBone(_bLegFL);
            RestoreBone(_bLegFR);
            RestoreBone(_bLegBL);
            RestoreBone(_bLegBR);
        }

        private static void RestoreBone(BoneRec b)
        {
            if (!b.valid || b.tr == null) return;
            b.tr.localPosition = b.restLocalPos;
            b.tr.localRotation = b.restLocalRot;
            b.tr.localScale = b.restLocalScale;
        }

        private static void ApplyRot(BoneRec b, float pitchDeg, float yawDeg, float rollDeg)
        {
            if (!b.valid || b.tr == null) return;
            Quaternion q = Quaternion.AngleAxis(yawDeg, b.axisUp)
                         * Quaternion.AngleAxis(pitchDeg, b.axisRight)
                         * Quaternion.AngleAxis(rollDeg, b.axisFwd);
            b.tr.localRotation = b.restLocalRot * q;
        }

        private static void ApplyHorseScale(BoneRec b, float sx, float sy, float sz, float yOffsetMeters = 0f)
        {
            if (!b.valid || b.tr == null) return;
            Vector3 mult = new Vector3(
                Mathf.Abs(b.axisRight.x) * sx + Mathf.Abs(b.axisUp.x) * sy + Mathf.Abs(b.axisFwd.x) * sz,
                Mathf.Abs(b.axisRight.y) * sx + Mathf.Abs(b.axisUp.y) * sy + Mathf.Abs(b.axisFwd.y) * sz,
                Mathf.Abs(b.axisRight.z) * sx + Mathf.Abs(b.axisUp.z) * sy + Mathf.Abs(b.axisFwd.z) * sz);
            b.tr.localScale = Vector3.Scale(b.restLocalScale, mult);
            b.tr.localPosition = b.restLocalPos + b.parentUp * yOffsetMeters;
        }

        private void OnDisable()
        {
            ResetToRest();
        }

        private void LateUpdate()
        {
            if (!_initialized)
                Initialize(transform);

            float dt = Time.deltaTime;
            _idleTime += dt;
            if (_mountBounceTimer > 0f)
                _mountBounceTimer = Mathf.Max(0f, _mountBounceTimer - dt);

            if (_mode == HorseAnimMode.HoldIdle)
                EvaluateHoldIdle();
            else if (_mode == HorseAnimMode.Charging)
                EvaluateCharging();
            else
                EvaluateSlamImpact();
        }

        private void EvaluateHoldIdle()
        {
            // Gentle pneumatic rubber breathing squish + playful ear wiggles + happy tail wag + eager head nod!
            float t = _idleTime;
            float breath = Mathf.Sin(t * 4.2f);
            float mountWobble = 0f;
            if (_mountBounceTimer > 0f)
            {
                float mu = 1f - (_mountBounceTimer / 0.45f);
                mountWobble = Mathf.Sin(mu * Mathf.PI * 3.5f) * Mathf.Exp(-mu * 4.2f) * 0.12f;
            }

            float sy = 1f + 0.042f * breath - mountWobble;
            float sxz = 1f / Mathf.Sqrt(Mathf.Max(0.76f, sy));
            ApplyHorseScale(_bBelly, sxz, sy, sxz, yOffsetMeters: (sy - 1f) * 0.09f);
            ApplyRot(_bBelly, pitchDeg: 2.2f * Mathf.Sin(t * 4.2f - 0.5f), yawDeg: 0f, rollDeg: 1.8f * Mathf.Sin(t * 2.1f));

            // Cheerful eager head nod & curious micro-glance
            ApplyRot(_bNeckHead,
                pitchDeg: 5.5f * Mathf.Sin(t * 4.2f + 0.4f) - mountWobble * 65f,
                yawDeg:   6.0f * Mathf.Sin(t * 1.9f),
                rollDeg:  3.0f * Mathf.Cos(t * 2.1f));

            // Playful alternating floppy vinyl ear wiggles!
            float earWaveL = Mathf.Sin(t * 6.8f);
            float earWaveR = Mathf.Sin(t * 6.8f + 1.35f);
            ApplyRot(_bEarL,
                pitchDeg: -5f + 9.5f * earWaveL,
                yawDeg:   0f,
                rollDeg:  -_bEarL.sideSign * (8f + 10f * earWaveL + Mathf.Abs(mountWobble) * 140f));
            ApplyRot(_bEarR,
                pitchDeg: -5f + 9.5f * earWaveR,
                yawDeg:   0f,
                rollDeg:  -_bEarR.sideSign * (8f + 10f * earWaveR + Mathf.Abs(mountWobble) * 140f));

            // Joyful wagging vinyl tail!
            ApplyRot(_bTail,
                pitchDeg: 6f * Mathf.Sin(t * 4.2f),
                yawDeg:   22f * Mathf.Sin(t * 9.5f),
                rollDeg:  8f * Mathf.Sin(t * 9.5f));

            // Subtle planted rubber hoof flex absorbing belly breathing & mount bounce
            float splay = Mathf.Max(0f, (1f - sy) * 60f);
            ApplyRot(_bLegFL, pitchDeg: -3f * breath, yawDeg: 0f, rollDeg: _bLegFL.sideSign * splay);
            ApplyRot(_bLegFR, pitchDeg: -3f * breath, yawDeg: 0f, rollDeg: _bLegFR.sideSign * splay);
            ApplyRot(_bLegBL, pitchDeg:  3f * breath, yawDeg: 0f, rollDeg: _bLegBL.sideSign * splay);
            ApplyRot(_bLegBR, pitchDeg:  3f * breath, yawDeg: 0f, rollDeg: _bLegBR.sideSign * splay);
        }

        private void EvaluateCharging()
        {
            // Synced 1:1 to Kabayo_ChargeLoop (0.80s cycle, hop airborne in u in [0.14..0.78]!)
            float u = _chargeCycleU;
            float airW = Mathf.Clamp01(_chargeHopY / 0.120f);
            bool inAir = u >= 0.14f && u <= 0.78f;
            float airPhase = inAir ? (u - 0.14f) / 0.64f : 0f;

            // Grounded landing/takeoff pneumatic vinyl compression!
            float landSquash = 0f;
            if (u < 0.14f)
                landSquash = Mathf.Sin((u / 0.14f) * Mathf.PI);
            else if (u > 0.78f)
                landSquash = Mathf.Sin(((u - 0.78f) / 0.22f) * Mathf.PI) * 0.92f;

            // Juicy rubber belly_core squash on landing -> stretch taller at leap apex!
            float sy = inAir ? Mathf.Lerp(1.00f, 1.12f, airW) : Mathf.Lerp(1.00f, 0.83f, landSquash);
            float sx = inAir ? Mathf.Lerp(1.00f, 0.93f, airW) : Mathf.Lerp(1.00f, 1.11f, landSquash);
            float sz = inAir ? Mathf.Lerp(1.00f, 1.05f, airW) : Mathf.Lerp(1.00f, 1.06f, landSquash);
            float bellySink = inAir ? (0.010f * airW) : (-0.022f * landSquash);
            ApplyHorseScale(_bBelly, sx, sy, sz, yOffsetMeters: bellySink);

            // Rocking-horse gallop pitch: nose lifts on takeoff (-10 deg) -> dives eagerly forward on descent (+9 deg)!
            float gallopRock = inAir ? Mathf.Lerp(-10f, 9f, airPhase) : (4f * landSquash);
            ApplyRot(_bBelly, pitchDeg: gallopRock, yawDeg: 0f, rollDeg: 3.5f * Mathf.Sin(u * Mathf.PI * 2f));

            // Eager forward head crane & lively bob
            float headPitch = inAir ? Mathf.Lerp(4f, 14f, airW) : (-8f * landSquash);
            ApplyRot(_bNeckHead,
                pitchDeg: headPitch,
                yawDeg:   4.5f * Mathf.Sin(u * Mathf.PI * 2f),
                rollDeg:  3.0f * Mathf.Cos(u * Mathf.PI * 2f));

            // Aerodynamic flopping rubber ears sweeping backward on leap & bouncing forward/outward on landing!
            float earLag = Mathf.Sin((u - 0.10f) * Mathf.PI * 2f);
            float earPitch = inAir ? (-26f * airW - 8f * earLag) : (16f * landSquash);
            float earOut   = inAir ? (14f * airW + 7f * Mathf.Abs(earLag)) : (24f * landSquash);
            ApplyRot(_bEarL, pitchDeg: earPitch, yawDeg: 0f, rollDeg: -_bEarL.sideSign * earOut);
            ApplyRot(_bEarR, pitchDeg: earPitch + 3f * earLag, yawDeg: 0f, rollDeg: -_bEarR.sideSign * earOut);

            // Frantic happy gallop tail wag!
            ApplyRot(_bTail,
                pitchDeg: 18f * airW - 12f * landSquash,
                yawDeg:   30f * Mathf.Sin(Time.time * 18f),
                rollDeg:  10f * Mathf.Cos(Time.time * 18f));

            // GALLOPING LEG TUCK & KICK:
            // Front legs tuck eagerly FORWARD-UP (-pitchDeg) during leap; hind legs kick triumphantly BACKWARD (+pitchDeg)!
            float frontTuck = inAir ? (-38f * airW) : (8f * landSquash);
            float backKick  = inAir ? ( 40f * airW) : (-8f * landSquash);
            float legSplay  = inAir ? ( 9f * airW)  : (15f * landSquash);
            // Slight left-right gallop lead asymmetry for extra charm!
            float asym = 5f * Mathf.Sin(u * Mathf.PI * 2f);
            ApplyRot(_bLegFL, pitchDeg: frontTuck - asym, yawDeg: 0f, rollDeg: _bLegFL.sideSign * legSplay);
            ApplyRot(_bLegFR, pitchDeg: frontTuck + asym, yawDeg: 0f, rollDeg: _bLegFR.sideSign * legSplay);
            ApplyRot(_bLegBL, pitchDeg: backKick  + asym, yawDeg: 0f, rollDeg: _bLegBL.sideSign * (legSplay * 0.85f));
            ApplyRot(_bLegBR, pitchDeg: backKick  - asym, yawDeg: 0f, rollDeg: _bLegBR.sideSign * (legSplay * 0.85f));
        }

        private void EvaluateSlamImpact()
        {
            // Dramatic elastic rubber FRONT-COMPRESSION REBOUND SQUISH on slam impact!
            float t = _slamElapsed;
            float amp = _slamHitEnemy ? 1.0f : 0.62f;
            float damp = Mathf.Exp(-t * 4.8f) * amp;
            float osc  = Mathf.Cos(t * 22.0f);         // starts at +1 (instant front crunch!) -> rebounds negative -> wobbles!
            float oscLag = Mathf.Sin(t * 22.0f);

            // Front-to-back vinyl crunch (sz compresses 0.84x, sy compresses 0.80x, sx bulges wide 1.18x!)
            float sy = Mathf.Clamp(1f - 0.20f * damp * osc, 0.76f, 1.18f);
            float sz = Mathf.Clamp(1f - 0.16f * damp * osc, 0.80f, 1.14f);
            float sx = Mathf.Clamp(1f + 0.19f * damp * osc, 0.86f, 1.24f);
            ApplyHorseScale(_bBelly, sx, sy, sz, yOffsetMeters: (sy - 1f) * 0.12f);
            ApplyRot(_bBelly, pitchDeg: 11f * damp * osc, yawDeg: 0f, rollDeg: 6f * damp * oscLag);

            // Dramatic nose-boop upturned neck_head recoil!
            ApplyRot(_bNeckHead,
                pitchDeg: -28f * damp * osc + 10f * damp * oscLag,
                yawDeg:    9f * damp * oscLag,
                rollDeg:   5f * damp * oscLag);

            // Big dramatic outward ear flop reacting to slam impact!
            float earFlopOut = 36f * damp * Mathf.Abs(osc) + 12f * damp;
            float earFlopFwd = 18f * damp * oscLag;
            ApplyRot(_bEarL, pitchDeg: earFlopFwd, yawDeg: 0f, rollDeg: -_bEarL.sideSign * earFlopOut);
            ApplyRot(_bEarR, pitchDeg: earFlopFwd, yawDeg: 0f, rollDeg: -_bEarR.sideSign * earFlopOut);

            // Tail whip & braced splayed rubber hooves!
            ApplyRot(_bTail, pitchDeg: -24f * damp * osc, yawDeg: 32f * damp * oscLag, rollDeg: 0f);
            float hoofSplay = 22f * damp * Mathf.Max(0f, osc) + 6f * damp;
            ApplyRot(_bLegFL, pitchDeg: -24f * damp * osc, yawDeg: 0f, rollDeg: _bLegFL.sideSign * hoofSplay);
            ApplyRot(_bLegFR, pitchDeg: -24f * damp * osc, yawDeg: 0f, rollDeg: _bLegFR.sideSign * hoofSplay);
            ApplyRot(_bLegBL, pitchDeg:  16f * damp * osc, yawDeg: 0f, rollDeg: _bLegBL.sideSign * (hoofSplay * 0.85f));
            ApplyRot(_bLegBR, pitchDeg:  16f * damp * osc, yawDeg: 0f, rollDeg: _bLegBR.sideSign * (hoofSplay * 0.85f));
        }
    }

    public class DomengPreviewRingHandle : MonoBehaviour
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
            transform.Rotate(0f, 22f * Time.deltaTime, 0f, Space.Self);
        }

        private void OnDestroy()
        {
            if (_matChalk != null) Destroy(_matChalk);
            if (_matWash != null) Destroy(_matWash);
        }
    }

    // =========================================================================
    // 100% PROCEDURAL FILIPINO LUBID, INFLATABLE PLAYHORSE & PULBOS AUDIO SYNTH
    // =========================================================================

    public static class DomengAudioSynth
    {
        private const int SR = 22050;
        private static AudioClip _clipLubidEquip;
        private static AudioClip _clipLubidThrow;
        private static AudioClip _clipLubidYoinkCatch;
        private static AudioClip _clipLubidMissRetract;
        private static AudioClip _clipKabayoEquip;
        private static AudioClip _clipKabayoHopBoing;
        private static AudioClip _clipKabayoSlamImpact;
        private static AudioClip _clipPulbosEquip;
        private static AudioClip _clipPulbosShake;
        private static AudioClip _clipPulbosBillowUlt;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetClips()
        {
            _clipLubidEquip = _clipLubidThrow = _clipLubidYoinkCatch = _clipLubidMissRetract = null;
            _clipKabayoEquip = _clipKabayoHopBoing = _clipKabayoSlamImpact = null;
            _clipPulbosEquip = _clipPulbosShake = _clipPulbosBillowUlt = null;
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
        /// Thick braided Manila hemp rope rustle & confident coil swish!
        /// </summary>
        public static void PlayLubidEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipLubidEquip == null)
            {
                _clipLubidEquip = MakeClip("DomengLubidEquip", 0.36f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.34f);
                    float env = Mathf.Sin(u * Mathf.PI);
                    float hempRustle = PseudoNoise(t) * (0.28f + 0.14f * Mathf.Sin(t * 48f)) * env;
                    float ropeSwish  = Mathf.Sin(t * 2f * Mathf.PI * Mathf.Lerp(175f, 340f, u)) * 0.24f * env;
                    return hempRustle + ropeSwish;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipLubidEquip, 0.86f);
        }

        /// <summary>
        /// Fast hearty lasso-hook whip slicing through the Manila street air!
        /// </summary>
        public static void PlayLubidThrow(AudioSource src)
        {
            if (src == null) return;
            if (_clipLubidThrow == null)
            {
                _clipLubidThrow = MakeClip("DomengLubidThrow", 0.34f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.30f);
                    float fWhip = Mathf.Lerp(260f, 1180f, Mathf.Pow(u, 0.65f));
                    float env = Mathf.Sin(u * Mathf.PI);
                    float crack = (t > 0.14f && t < 0.20f) ? PseudoNoise(t) * 0.54f * Mathf.Exp(-(t - 0.14f) * 48f) : 0f;
                    float whoosh = (PseudoNoise(t) * 0.34f + Mathf.Sin(t * 2f * Mathf.PI * fWhip) * 0.28f) * env;
                    return whoosh + crack;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipLubidThrow, 0.92f);
        }

        /// <summary>
        /// Snappy "YOINK!" tug-rope catch + heavy straining rope-yank tension groan!
        /// </summary>
        public static void PlayLubidYoinkCatch(Vector3 pos)
        {
            if (_clipLubidYoinkCatch == null)
            {
                _clipLubidYoinkCatch = MakeClip("DomengLubidYoinkCatch", 0.56f, t =>
                {
                    // Snappy upward rubber-rope "YOINK!" chirp (0..0.18s)
                    float u1 = Mathf.Clamp01(t / 0.18f);
                    float fYoink = Mathf.Lerp(240f, 940f, Mathf.Pow(u1, 0.58f));
                    float yoink = t < 0.20f
                        ? (Mathf.Sin(t * 2f * Mathf.PI * fYoink) * 0.46f + Mathf.Sin(t * 2f * Mathf.PI * fYoink * 1.5f) * 0.20f) * Mathf.Sin(u1 * Mathf.PI)
                        : 0f;

                    // Heavy taut abaca rope yank creak & tug groan (0.10..0.52s)
                    float tau = t - 0.10f;
                    float creak = 0f;
                    if (tau >= 0f && tau < 0.42f)
                    {
                        float u2 = tau / 0.42f;
                        float env2 = Mathf.Sin(u2 * Mathf.PI);
                        float fStrain = Mathf.Lerp(155f, 118f, u2) + 22f * Mathf.Sin(tau * 62f);
                        creak = (Mathf.Sin(tau * 2f * Mathf.PI * fStrain) * 0.34f + PseudoNoise(t) * 0.16f) * env2;
                    }
                    return yoink + creak;
                });
            }
            AudioSource.PlayClipAtPoint(_clipLubidYoinkCatch, pos, 1.00f);
        }

        /// <summary>
        /// Brisk rope reel-back zip when Hilahang Lubid misses or hits a wall!
        /// </summary>
        public static void PlayLubidMissRetract(AudioSource src)
        {
            if (src == null) return;
            if (_clipLubidMissRetract == null)
            {
                _clipLubidMissRetract = MakeClip("DomengLubidMissRetract", 0.24f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.22f);
                    float fZip = Mathf.Lerp(580f, 240f, u);
                    return (Mathf.Sin(t * 2f * Mathf.PI * fZip) * 0.24f + PseudoNoise(t) * 0.22f) * Mathf.Sin(u * Mathf.PI);
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipLubidMissRetract, 0.78f);
        }

        /// <summary>
        /// Playful inflated vinyl rubber squeak-pop when Domeng hops onto his Kabayo playhorse!
        /// </summary>
        public static void PlayKabayoEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipKabayoEquip == null)
            {
                _clipKabayoEquip = MakeClip("DomengKabayoEquip", 0.36f, t =>
                {
                    // Soft bouncy rubber saddle thump + cheerful vinyl squeak!
                    float thump = Mathf.Sin(t * 2f * Mathf.PI * Mathf.Lerp(145f, 75f, Mathf.Clamp01(t / 0.14f))) * Mathf.Exp(-t * 18f) * 0.44f;
                    float tau = t - 0.08f;
                    float squeak = tau >= 0f && tau < 0.22f
                        ? Mathf.Sin(tau * 2f * Mathf.PI * Mathf.Lerp(620f, 980f, Mathf.Sin((tau / 0.22f) * Mathf.PI))) * Mathf.Sin((tau / 0.22f) * Mathf.PI) * 0.30f
                        : 0f;
                    return thump + squeak;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipKabayoEquip, 0.88f);
        }

        /// <summary>
        /// Comical rubber "BOING-SQUEAK!" inflatable playhorse hop bounce during Kabayo-Kabayuhan charge!
        /// </summary>
        public static void PlayKabayoHopBoing(Vector3 pos, float pitchJitter = 0f)
        {
            if (_clipKabayoHopBoing == null)
            {
                _clipKabayoHopBoing = MakeClip("DomengKabayoHopBoing", 0.38f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.34f);
                    // Classic elastic rubber BOING pitch wobble + playful vinyl horn squeak!
                    float fBoing = Mathf.Lerp(165f, 430f, Mathf.Pow(u, 0.48f)) + 52f * Mathf.Sin(t * 2f * Mathf.PI * 19f) * (1f - u);
                    float boing = (Mathf.Sin(t * 2f * Mathf.PI * fBoing) * 0.46f +
                                   Mathf.Sin(t * 2f * Mathf.PI * (fBoing * 2.0f)) * 0.14f) * Mathf.Exp(-t * 6.5f) * Mathf.Clamp01(t / 0.015f);

                    float tau = t - 0.03f;
                    float squeak = (tau >= 0f && tau < 0.16f)
                        ? Mathf.Sin(tau * 2f * Mathf.PI * Mathf.Lerp(820f, 1280f, tau / 0.16f)) * Mathf.Sin((tau / 0.16f) * Mathf.PI) * 0.24f
                        : 0f;
                    return boing + squeak;
                });
            }
            // Play 3D world-positioned boing (use temporary AudioSource for clean pitch variation if jitter != 0)
            if (Mathf.Abs(pitchJitter) < 0.001f)
            {
                AudioSource.PlayClipAtPoint(_clipKabayoHopBoing, pos, 0.94f);
                return;
            }
            var tmp = new GameObject("SFX_KabayoBoing");
            tmp.transform.position = pos;
            var a = tmp.AddComponent<AudioSource>();
            a.clip = _clipKabayoHopBoing;
            a.spatialBlend = 0.7f;
            a.volume = 0.92f;
            a.pitch = Mathf.Clamp(1.0f + pitchJitter, 0.82f, 1.24f);
            a.Play();
            UnityEngine.Object.Destroy(tmp, _clipKabayoHopBoing.length + 0.08f);
        }

        /// <summary>
        /// Boisterous rubbery "BOING-THWUMP!" impact slam when Domeng crashes his playhorse into an enemy!
        /// </summary>
        public static void PlayKabayoSlamImpact(Vector3 pos)
        {
            if (_clipKabayoSlamImpact == null)
            {
                _clipKabayoSlamImpact = MakeClip("DomengKabayoSlamImpact", 0.56f, t =>
                {
                    // Juicy low-end rubber belly THWUMP!
                    float fSub = Mathf.Lerp(155f, 54f, Mathf.Clamp01(t / 0.18f));
                    float thwump = Mathf.Sin(t * 2f * Mathf.PI * fSub) * Mathf.Exp(-t * 9.5f) * 0.62f;

                    // Elastic bouncy rubber rebound BOING!
                    float tau = t - 0.05f;
                    float boing = 0f;
                    if (tau >= 0f)
                    {
                        float fB = Mathf.Lerp(210f, 520f, Mathf.Clamp01(tau / 0.22f)) + 68f * Mathf.Sin(tau * 2f * Mathf.PI * 16f);
                        boing = Mathf.Sin(tau * 2f * Mathf.PI * fB) * Mathf.Exp(-tau * 7.2f) * 0.36f;
                    }

                    // Crisp rubber squeak & concrete dust puff burst!
                    float puff = PseudoNoise(t) * Mathf.Exp(-t * 14f) * 0.32f;
                    return thwump + boing + puff;
                });
            }
            AudioSource.PlayClipAtPoint(_clipKabayoSlamImpact, pos, 1.00f);
        }

        /// <summary>
        /// Plastic baby-powder sifter cap pop-twist when equipping Powder Puff Ult!
        /// </summary>
        public static void PlayPulbosEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipPulbosEquip == null)
            {
                _clipPulbosEquip = MakeClip("DomengPulbosEquip", 0.30f, t =>
                {
                    float pop = Mathf.Sin(t * 2f * Mathf.PI * Mathf.Lerp(520f, 920f, Mathf.Clamp01(t / 0.06f))) * Mathf.Exp(-t * 34f) * 0.40f;
                    float tau = t - 0.09f;
                    float twist = (tau >= 0f && tau < 0.16f)
                        ? (PseudoNoise(t) * 0.24f + Mathf.Sin(tau * 2f * Mathf.PI * 760f) * 0.16f) * Mathf.Sin((tau / 0.16f) * Mathf.PI)
                        : 0f;
                    return pop + twist;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipPulbosEquip, 0.84f);
        }

        /// <summary>
        /// Rhythmic plastic baby-powder shaker bottle "SHAKA-SHAKA!" beat during Pulbos_UltShakeCast!
        /// </summary>
        public static void PlayPulbosShake(Vector3 pos, int beat = 0)
        {
            if (_clipPulbosShake == null)
            {
                _clipPulbosShake = MakeClip("DomengPulbosShake", 0.22f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.20f);
                    float env = Mathf.Sin(u * Mathf.PI);
                    // Hollow plastic bottle resonance + crisp talcum powder granular rattle!
                    float rattle = PseudoNoise(t) * (0.42f + 0.18f * Mathf.Sin(t * 2f * Mathf.PI * 36f)) * env;
                    float plastic = Mathf.Sin(t * 2f * Mathf.PI * 460f) * Mathf.Exp(-t * 24f) * 0.24f;
                    return rattle + plastic;
                });
            }
            var tmp = new GameObject("SFX_PulbosShake");
            tmp.transform.position = pos;
            var a = tmp.AddComponent<AudioSource>();
            a.clip = _clipPulbosShake;
            a.spatialBlend = 0.45f;
            a.volume = 0.88f;
            a.pitch = 0.94f + (beat % 3) * 0.08f;
            a.Play();
            UnityEngine.Object.Destroy(tmp, _clipPulbosShake.length + 0.06f);
        }

        /// <summary>
        /// Lush airy "POOOOF!" giant baby-powder billow whoosh when the 8.0m Powder Puff Ultimate erupts!
        /// </summary>
        public static void PlayPulbosBillowUlt(Vector3 pos)
        {
            if (_clipPulbosBillowUlt == null)
            {
                _clipPulbosBillowUlt = MakeClip("DomengPulbosBillowUlt", 0.92f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.90f);
                    // Initial soft pressurized baby-powder puff burst -> rolling airy talcum billow!
                    float poof = Mathf.Sin(t * 2f * Mathf.PI * Mathf.Lerp(210f, 88f, Mathf.Clamp01(t / 0.24f))) * Mathf.Exp(-t * 8.0f) * 0.42f;
                    float billowEnv = Mathf.Clamp01(t / 0.08f) * Mathf.Pow(1f - u, 1.35f);
                    float airyWhoosh = PseudoNoise(t) * (0.56f + 0.14f * Mathf.Sin(t * 2f * Mathf.PI * 9f)) * billowEnv;
                    // Gentle uplifting powder-puff chime!
                    float chime = (t > 0.06f)
                        ? (Mathf.Sin((t - 0.06f) * 2f * Mathf.PI * 660f) * 0.14f +
                           Mathf.Sin((t - 0.06f) * 2f * Mathf.PI * 990f) * 0.10f) * Mathf.Exp(-(t - 0.06f) * 5.5f)
                        : 0f;
                    return poof + airyWhoosh + chime;
                });
            }
            AudioSource.PlayClipAtPoint(_clipPulbosBillowUlt, pos, 1.00f);
        }
    }
}
