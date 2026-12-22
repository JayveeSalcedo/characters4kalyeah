using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kalyeah.Playtest
{
    /// <summary>
    /// 1:1 Blender-Faithful Authentic Filipino Street-Craft Props & Natural VFX Factory for Hero #8: C11_Pamela
    /// (Controller — Holens Marble Spill / Patintero Line Guard Ambush / Bangkang Papel Paper Swan Boat)!
    /// Loads all 3 hero props (SM_Prop_HolenMarble, SM_Prop_ChalkStick, SM_Prop_PaperSwanBoat) and all 5 organic
    /// sunlit-BRANCH VFX meshes (SM_FX_Pamela_HolensSpillField, SM_FX_Pamela_PatinteroTrapLine,
    /// SM_FX_Pamela_PatinteroWall, SM_FX_Pamela_BoatWakeRipple, SM_FX_Pamela_GroundPreviewRing) from
    /// Resources/PamelaVFX/, mapping ALL 10 Blender submesh material slots accurately by exact material name
    /// so ZERO grey fallback materials exist.
    /// Wraps every Blender FBX inside an identity Y-up pivot (InstantiateWrapped) with clean Y+180 deg inner
    /// orientation pivot for forward-facing +Y Blender assets (PaperSwanBoat & BoatWakeRipple -> Unity +Z!).
    /// </summary>
    public static class PamelaVFXFactory
    {
        // Authentic Sunlit Manila Rain-Gutter, Glass Holens, Sidewalk Chalk & Origami Palette for C11_Pamela!
        public static readonly Color ColHolenAqua     = new Color(0.180f, 0.855f, 0.945f, 1.00f); // vivid cerulean-aqua cat's-eye glass marble
        public static readonly Color ColHolenCobalt   = new Color(0.220f, 0.560f, 0.985f, 1.00f); // bright cobalt sky glass swirl
        public static readonly Color ColHolenPearl    = new Color(0.920f, 0.985f, 1.000f, 1.00f); // crisp sunlit glass specular highlight

        public static readonly Color ColChalkWhite    = new Color(0.960f, 0.985f, 1.000f, 1.00f); // powdery white Manila sidewalk chalk
        public static readonly Color ColChalkAqua     = new Color(0.240f, 0.900f, 0.965f, 1.00f); // bright aqua-cerulean Patintero chalk
        public static readonly Color ColChalkDeep     = new Color(0.130f, 0.620f, 0.920f, 1.00f); // crisp cerulean chalk shadow edge
        public static readonly Color ColChalkWrapper  = new Color(0.220f, 0.720f, 0.970f, 1.00f); // sky-blue paper chalk wrapper

        public static readonly Color ColOrigamiPaper  = new Color(0.975f, 0.965f, 0.925f, 1.00f); // crisp folded notebook bond origami paper
        public static readonly Color ColSwanRibbon    = new Color(0.220f, 0.785f, 0.985f, 1.00f); // Pamela's sky-cerulean HUD/accent ribbon
        public static readonly Color ColRibbonCoral   = new Color(0.950f, 0.240f, 0.400f, 1.00f); // festive coral-pink origami chest bow & banderitas
        public static readonly Color ColRibbonGold    = new Color(0.990f, 0.740f, 0.120f, 1.00f); // sunlit marigold-gold fiesta banderitas & cord

        public static readonly Color ColWaterGlaze    = new Color(0.280f, 0.890f, 0.975f, 1.00f); // sunlit rain-gutter turquoise sheen
        public static readonly Color ColWaterFoam     = new Color(0.900f, 0.985f, 1.000f, 1.00f); // airy rainwater ripple pearl foam
        public static readonly Color ColCurtainTeal   = new Color(0.135f, 0.730f, 0.890f, 1.00f); // lush sky-teal sightline-blocking curtain base
        public static readonly Color ColCurtainMid    = new Color(0.380f, 0.870f, 0.960f, 1.00f); // shimmering aquamarine curtain midtone
        public static readonly Color ColCurtainPearl  = new Color(0.880f, 0.980f, 1.000f, 1.00f); // pearlescent curtain crest rim

        // Native Blender asset dimensions (metres)
        public const float NATIVE_UNIT_RADIUS    = 2.00f; // HolensSpillField & GroundPreviewRing native radius
        public const float PATINTERO_WALL_WIDTH  = 8.00f;
        public const float PATINTERO_WALL_HEIGHT = 3.20f;
        public const float PATINTERO_WALL_DEPTH  = 0.38f;

        // Cached FBX prefabs
        private static GameObject _prefabHolenMarble;
        private static GameObject _prefabChalkStick;
        private static GameObject _prefabPaperSwanBoat;
        private static GameObject _prefabHolensSpillField;
        private static GameObject _prefabPatinteroTrapLine;
        private static GameObject _prefabPatinteroWall;
        private static GameObject _prefabBoatWakeRipple;
        private static GameObject _prefabGroundPreviewRing;

        // Cached URP shaders (registered in BlendPlaytestSceneBuilder.EnsureAlwaysIncludedVfxShaders)
        private static Shader _shToonChar;
        private static Shader _shUrpLit;
        private static Shader _shChalkStroke;
        private static Shader _shMistAura;
        private static Shader _shCelVfx;
        private static Shader _shParticlesUnlit;
        private static Shader _shSpritesDefault;
        private static Shader _shUnlitFallback;

        // Cached shared opaque hero-prop materials (ALL 10 Pamela slots matched by exact name — ZERO grey fallbacks!)
        private static Material _matHolenGlass;
        private static Material _matChalkBody;
        private static Material _matChalkWrapper;
        private static Material _matOrigamiPaper;
        private static Material _matSwanRibbonAccent;
        private static Texture2D _texWaterCurtain;
        private static Mesh[] _jewelMarbleMeshes;

        private static bool _loaded;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStaticsOnPlay()
        {
            _loaded = false;
            _prefabHolenMarble = null;
            _prefabChalkStick = null;
            _prefabPaperSwanBoat = null;
            _prefabHolensSpillField = null;
            _prefabPatinteroTrapLine = null;
            _prefabPatinteroWall = null;
            _prefabBoatWakeRipple = null;
            _prefabGroundPreviewRing = null;

            _matHolenGlass = null;
            _matChalkBody = null;
            _matChalkWrapper = null;
            _matOrigamiPaper = null;
            _matSwanRibbonAccent = null;
            _texWaterCurtain = null;
            if (_jewelMarbleMeshes != null)
            {
                for (int i = 0; i < _jewelMarbleMeshes.Length; i++)
                    if (_jewelMarbleMeshes[i] != null) UnityEngine.Object.Destroy(_jewelMarbleMeshes[i]);
                _jewelMarbleMeshes = null;
            }
        }

        public static void EnsureLoaded()
        {
            if (_loaded && _matHolenGlass != null) return;
            _loaded = true;

            _prefabHolenMarble       = Resources.Load<GameObject>("PamelaVFX/SM_Prop_HolenMarble");
            _prefabChalkStick        = Resources.Load<GameObject>("PamelaVFX/SM_Prop_ChalkStick");
            _prefabPaperSwanBoat     = Resources.Load<GameObject>("PamelaVFX/SM_Prop_PaperSwanBoat");
            _prefabHolensSpillField  = Resources.Load<GameObject>("PamelaVFX/SM_FX_Pamela_HolensSpillField");
            _prefabPatinteroTrapLine = Resources.Load<GameObject>("PamelaVFX/SM_FX_Pamela_PatinteroTrapLine");
            _prefabPatinteroWall     = Resources.Load<GameObject>("PamelaVFX/SM_FX_Pamela_PatinteroWall");
            _prefabBoatWakeRipple    = Resources.Load<GameObject>("PamelaVFX/SM_FX_Pamela_BoatWakeRipple");
            _prefabGroundPreviewRing = Resources.Load<GameObject>("PamelaVFX/SM_FX_Pamela_GroundPreviewRing");

            _shToonChar       = Shader.Find("KALYEAH/ToonCharacterURP");
            _shUrpLit         = Shader.Find("Universal Render Pipeline/Lit");
            _shChalkStroke    = Shader.Find("KALYEAH/NardaChalkStrokeURP");
            _shMistAura       = Shader.Find("KALYEAH/JumongNaturalMistAuraURP");
            _shCelVfx         = Shader.Find("KALYEAH/NardaCelVFXURP");
            _shParticlesUnlit = Shader.Find("Universal Render Pipeline/Particles/Unlit");
            _shSpritesDefault = Shader.Find("Sprites/Default");
            _shUnlitFallback  = Shader.Find("Universal Render Pipeline/Unlit") ?? _shSpritesDefault;

            // --- Slot 1: HolenGlass (SM_Prop_HolenMarble) — Opaque vertex-colored glassy cat's-eye marble! ---
            _matHolenGlass = CreateVertexColorPropMat(
                "MAT_Prop_Pamela_HolenGlass",
                fallbackCol: ColHolenAqua,
                coreTint: new Color(0.96f, 0.99f, 1.02f, 1f),
                midTint:  new Color(1.08f, 1.14f, 1.18f, 1f),
                rimTint:  new Color(1.38f, 1.46f, 1.54f, 1f),
                coreInt: 1.16f, midInt: 1.36f, rimInt: 1.82f,
                fresnelPow: 1.35f);

            // --- Slots 2 & 3: ChalkBody + ChalkWrapper (SM_Prop_ChalkStick) ---
            _matChalkBody = CreateVertexColorPropMat(
                "MAT_Prop_Pamela_ChalkBody",
                fallbackCol: ColChalkWhite,
                coreTint: new Color(0.98f, 0.99f, 1.00f, 1f),
                midTint:  new Color(1.06f, 1.08f, 1.10f, 1f),
                rimTint:  new Color(1.18f, 1.24f, 1.30f, 1f),
                coreInt: 1.14f, midInt: 1.24f, rimInt: 1.40f,
                fresnelPow: 1.05f);

            _matChalkWrapper = CreateVertexColorPropMat(
                "MAT_Prop_Pamela_ChalkWrapper",
                fallbackCol: ColChalkWrapper,
                coreTint: new Color(0.96f, 0.98f, 1.02f, 1f),
                midTint:  new Color(1.06f, 1.10f, 1.14f, 1f),
                rimTint:  new Color(1.22f, 1.28f, 1.36f, 1f),
                coreInt: 1.12f, midInt: 1.26f, rimInt: 1.48f,
                fresnelPow: 1.10f);

            // --- Slots 4 & 5: OrigamiPaper + SwanRibbonAccent (SM_Prop_PaperSwanBoat & SM_FX_Pamela_PatinteroWall) ---
            _matOrigamiPaper = CreateVertexColorPropMat(
                "MAT_Prop_Pamela_OrigamiPaper",
                fallbackCol: ColOrigamiPaper,
                coreTint: new Color(0.98f, 0.98f, 0.96f, 1f),
                midTint:  new Color(1.06f, 1.07f, 1.05f, 1f),
                rimTint:  new Color(1.20f, 1.26f, 1.32f, 1f),
                coreInt: 1.12f, midInt: 1.24f, rimInt: 1.46f,
                fresnelPow: 1.00f);

            // Preserve Blender's authentic coral-pink & marigold-gold Col vertex colors on the swan bow & collar!
            _matSwanRibbonAccent = CreateVertexColorPropMat(
                "MAT_Prop_Pamela_SwanRibbonAccent",
                fallbackCol: ColRibbonCoral,
                coreTint: new Color(1.00f, 0.98f, 0.96f, 1f),
                midTint:  new Color(1.10f, 1.07f, 1.04f, 1f),
                rimTint:  new Color(1.32f, 1.24f, 1.18f, 1f),
                coreInt: 1.16f, midInt: 1.32f, rimInt: 1.58f,
                fresnelPow: 1.15f);

            EnsureWaterCurtainTexture();
            EnsureJewelMarbleMeshes();
        }

        /// <summary>
        /// Pre-builds 6 zero-GC jewel cat's-eye mesh variants from SM_Prop_HolenMarble ONCE on load
        /// (Turquoise, Cobalt, Emerald, Ruby, Amber, Violet — matching Blender's 4-petal twisted glass vanes!)
        /// so live bouncing marbles & Pamela's palm cluster gleam with authentic multicolored Filipino holens!
        /// </summary>
        private static void EnsureJewelMarbleMeshes()
        {
            if (_jewelMarbleMeshes != null || _prefabHolenMarble == null) return;
            var mf = _prefabHolenMarble.GetComponentInChildren<MeshFilter>(true);
            if (mf == null || mf.sharedMesh == null || !mf.sharedMesh.isReadable) return;

            Mesh src = mf.sharedMesh;
            Vector3[] verts = src.vertices;
            if (verts == null || verts.Length == 0) return;

            // 6 authentic Filipino cat's-eye glass marble palettes (linear-friendly vibrant sRGB for URP vertex color)
            var palettes = new (Color deep, Color mid, Color vaneA, Color vaneB, Color gold)[]
            {
                // 0: Turquoise (Pamela signature aqua-emerald-cobalt-gold cat's-eye)
                (new Color(0.05f, 0.42f, 0.68f), new Color(0.14f, 0.84f, 0.92f), new Color(0.10f, 0.90f, 0.64f), new Color(0.16f, 0.40f, 0.98f), new Color(1.00f, 0.82f, 0.18f)),
                // 1: Cobalt Sapphire
                (new Color(0.08f, 0.18f, 0.72f), new Color(0.18f, 0.50f, 0.98f), new Color(0.24f, 0.88f, 0.98f), new Color(0.92f, 0.98f, 1.00f), new Color(1.00f, 0.84f, 0.22f)),
                // 2: Emerald Jade
                (new Color(0.05f, 0.40f, 0.22f), new Color(0.14f, 0.82f, 0.44f), new Color(0.38f, 0.96f, 0.52f), new Color(0.18f, 0.84f, 0.90f), new Color(1.00f, 0.86f, 0.20f)),
                // 3: Jewel Ruby
                (new Color(0.58f, 0.06f, 0.16f), new Color(0.94f, 0.18f, 0.34f), new Color(1.00f, 0.48f, 0.58f), new Color(1.00f, 0.64f, 0.14f), new Color(1.00f, 0.96f, 0.88f)),
                // 4: Honey Amber
                (new Color(0.66f, 0.26f, 0.04f), new Color(0.98f, 0.62f, 0.10f), new Color(1.00f, 0.88f, 0.26f), new Color(0.94f, 0.20f, 0.28f), new Color(1.00f, 0.98f, 0.92f)),
                // 5: Amethyst Violet
                (new Color(0.32f, 0.10f, 0.68f), new Color(0.64f, 0.28f, 0.96f), new Color(0.86f, 0.54f, 1.00f), new Color(0.20f, 0.86f, 0.96f), new Color(1.00f, 0.86f, 0.24f)),
            };

            Color pearl = new Color(0.94f, 0.99f, 1.00f, 1f);
            _jewelMarbleMeshes = new Mesh[palettes.Length];

            for (int p = 0; p < palettes.Length; p++)
            {
                Mesh clone = UnityEngine.Object.Instantiate(src);
                clone.name = $"SM_Prop_HolenMarble_Jewel_{p}";
                var pal = palettes[p];
                var cols = new Color[verts.Length];

                for (int i = 0; i < verts.Length; i++)
                {
                    Vector3 u = verts[i].normalized;
                    float twist = 1.85f * u.z + 0.52f * Mathf.Sin(u.z * 4.2f);
                    float ca = Mathf.Cos(twist);
                    float sa = Mathf.Sin(twist);
                    float tx = u.x * ca - u.y * sa;
                    float ty = u.x * sa + u.y * ca;

                    float vd1 = Mathf.Abs(ty + 0.25f * Mathf.Sin(tx * 3.6f + u.z * 2.6f));
                    float vd2 = Mathf.Abs(tx - 0.24f * Mathf.Cos(ty * 3.4f - u.z * 2.4f));
                    float pet1 = Mathf.Exp(-((vd1 / 0.23f) * (vd1 / 0.23f)));
                    float pet2 = Mathf.Exp(-((vd2 / 0.21f) * (vd2 / 0.21f)));

                    float bodyGrad = Mathf.Clamp01(0.50f + 0.38f * u.z + 0.12f * Mathf.Sin(tx * 4.5f));
                    Color c = Color.Lerp(pal.deep, pal.mid, bodyGrad);
                    c = Color.Lerp(c, pal.vaneA, Mathf.Clamp(pet1 * 0.92f, 0f, 0.94f));
                    c = Color.Lerp(c, pal.vaneB, Mathf.Clamp(pet2 * 0.82f * (1f - 0.30f * pet1), 0f, 0.88f));

                    float coreThread = Mathf.Exp(-((vd1 / 0.080f) * (vd1 / 0.080f))) * (0.58f + 0.42f * Mathf.Cos(u.z * 4.4f + tx * 2.6f));
                    c = Color.Lerp(c, pal.gold, Mathf.Clamp(coreThread * 0.88f, 0f, 0.90f));

                    float glint = Mathf.Exp(-((vd2 / 0.062f) * (vd2 / 0.062f))) * Mathf.SmoothStep(-0.25f, 0.72f, u.z);
                    float dx = u.x - 0.34f, dy = u.y + 0.28f, dz = u.z - 0.56f;
                    float bubble = Mathf.Exp(-(dx * dx + dy * dy + dz * dz) / 0.045f);
                    c = Color.Lerp(c, pearl, Mathf.Clamp(glint * 0.76f + bubble * 0.82f, 0f, 0.88f));
                    c.a = 1f;
                    cols[i] = c;
                }

                clone.colors = cols;
                _jewelMarbleMeshes[p] = clone;
            }
        }

        private static void EnsureWaterCurtainTexture()
        {
            if (_texWaterCurtain != null) return;
            const int sz = 128;
            _texWaterCurtain = new Texture2D(sz, sz, TextureFormat.RGBA32, true)
            {
                name = "TEX_Pamela_PatinteroWaterCurtain",
                wrapMode = TextureWrapMode.Repeat,
                filterMode = FilterMode.Bilinear
            };

            // Seamless vertical flowing water-curtain caustics (rich semi-opaque sky-teal -> pearl streaks!)
            for (int y = 0; y < sz; y++)
            {
                float v = y / (float)sz;
                for (int x = 0; x < sz; x++)
                {
                    float u = x / (float)sz;
                    float a1 = u * Mathf.PI * 2f;
                    float b1 = v * Mathf.PI * 2f;

                    float streak1 = 0.5f + 0.5f * Mathf.Sin(a1 * 5f + Mathf.Sin(b1 * 2f) * 1.3f);
                    float streak2 = 0.5f + 0.5f * Mathf.Sin(a1 * 11f - b1 * 3f + Mathf.Cos(a1 * 3f) * 0.9f);
                    float ripple  = 0.5f + 0.5f * Mathf.Cos(b1 * 4f + Mathf.Sin(a1 * 7f) * 0.8f);

                    float flow = Mathf.Clamp01(streak1 * 0.48f + streak2 * 0.32f + ripple * 0.20f);
                    float shimmer = Mathf.SmoothStep(0.28f, 0.90f, flow);

                    // Keep brightness well-balanced around 0.86..1.16 so Blender vertex colors stay rich & lush!
                    float r = Mathf.Lerp(0.76f, 1.06f, shimmer);
                    float g = Mathf.Lerp(0.92f, 1.10f, shimmer);
                    float b = Mathf.Lerp(0.98f, 1.12f, shimmer);
                    float alpha = Mathf.Lerp(0.90f, 1.00f, shimmer);
                    _texWaterCurtain.SetPixel(x, y, new Color(r, g, b, alpha));
                }
            }
            _texWaterCurtain.Apply(true);
        }

        // =====================================================================
        // IDENTITY-WRAPPER FBX INSTANTIATION & NAME-SAFE SUBMESH BINDER
        // =====================================================================

        /// <summary>
        /// Wraps a Blender FBX inside an identity Y-up pivot. When `innerYawDeg` is non-zero (e.g., 180 deg for
        /// Blender +Y-facing PaperSwanBoat & BoatWakeRipple), inserts an intermediate Y-up OrientPivot so the
        /// wrapper's local +Z aligns strictly forward regardless of FBX root -90 X axis conversion!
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
        // MATERIAL BUILDERS (ALL 10 PAMELA SLOTS — ZERO GREY FALLBACKS!)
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
            if (m.HasProperty("_RimPower")) m.SetFloat("_RimPower", 2.8f);
            if (m.HasProperty("_OutlineWidth")) m.SetFloat("_OutlineWidth", outlineWidth);
            if (m.HasProperty("_OutlineColor")) m.SetColor("_OutlineColor", outlineCol);
            if (m.HasProperty("_EmissionColor")) m.SetColor("_EmissionColor", emissionCol);
            if (m.HasProperty("_Cull")) m.SetFloat("_Cull", 2f);
            return m;
        }

        /// <summary>
        /// Opaque (or alpha-fadeable) vertex-colored hero prop & scatter mesh material via KALYEAH/NardaCelVFXURP Mode 0
        /// multiplying Blender vertex colors (`Col`) with a sunlit 3-stop Fresnel ramp!
        /// </summary>
        private static Material CreateVertexColorPropMat(
            string matName, Color fallbackCol,
            Color coreTint, Color midTint, Color rimTint,
            float coreInt = 1.12f, float midInt = 1.26f, float rimInt = 1.52f,
            float fresnelPow = 1.10f,
            bool alphaFadeable = false,
            bool doubleSided = false)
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
                m.SetFloat("_Cull", doubleSided ? 0f : 2f);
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
                if (p.HasProperty("_Cull")) p.SetFloat("_Cull", doubleSided ? 0f : 2f);
                if (p.HasProperty("_BaseColor")) p.SetColor("_BaseColor", Color.white);
                if (!alphaFadeable)
                {
                    p.DisableKeyword("_SURFACE_TYPE_TRANSPARENT");
                    p.renderQueue = (int)RenderQueue.Geometry;
                }
                return p;
            }
            return CreateToonSolidMat(
                matName, fallbackCol, fallbackCol * 0.55f, ColHolenPearl, Color.black,
                0f, 0.35f, 0.42f, 0.44f, 0.0009f, fallbackCol * 0.28f);
        }

        /// <summary>
        /// Slot 7: ChalkAquaRing — powdery aqua-cerulean Manila sidewalk chalk stroke via KALYEAH/NardaChalkStrokeURP!
        /// </summary>
        public static Material CreateChalkAquaMat(string matName, Color chalkCore, Color edgeCol, float strength = 1.62f, float alpha = 0.96f)
        {
            EnsureLoaded();
            var m = new Material(_shChalkStroke ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_ChalkColor")) m.SetColor("_ChalkColor", chalkCore);
            if (m.HasProperty("_RiftColor"))  m.SetColor("_RiftColor", edgeCol);
            if (m.HasProperty("_Strength"))   m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))      m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_GritScale"))  m.SetFloat("_GritScale", 82f);
            if (m.HasProperty("_DustScale"))  m.SetFloat("_DustScale", 22f);
            if (m.HasProperty("_BaseColor"))  m.SetColor("_BaseColor", new Color(chalkCore.r, chalkCore.g, chalkCore.b, alpha));
            return m;
        }

        /// <summary>
        /// Slot 8: WaterGlazeMist — shimmering sunlit rainwater glaze / trailing wake mist via KALYEAH/JumongNaturalMistAuraURP!
        /// </summary>
        public static Material CreateWaterGlazeMistMat(
            string matName, Color innerCol, Color outerCol,
            float vfxMode = 1f, float strength = 1.48f, float alpha = 0.72f, float driftSpeed = 1.25f)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", vfxMode);
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", innerCol);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", outerCol);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 4.6f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", driftSpeed);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(innerCol.r, innerCol.g, innerCol.b, alpha));
            return m;
        }

        /// <summary>
        /// Slot 9: PatinteroBarrierCurtain — lush semi-opaque sky-teal-to-pearl flowing curtain material (opacity 0.94,
        /// double-sided, scrolling vertical caustic shimmer via NardaCelVFXURP Mode 0!) that genuinely blocks sightlines
        /// across the 8.0m x 3.2m Patintero wall in sunlit BRANCH while still dissolving gracefully on expiry!
        /// </summary>
        public static Material CreatePatinteroCurtainMat(string matName, float alpha = 0.94f)
        {
            EnsureLoaded();
            if (_shCelVfx != null)
            {
                var m = new Material(_shCelVfx) { name = matName };
                m.SetFloat("_ShaderMode", 0f);
                if (_texWaterCurtain != null)
                {
                    m.SetTexture("_BaseMap", _texWaterCurtain);
                    m.SetTextureScale("_BaseMap", new Vector2(3.5f, 1.5f));
                }
                // Sky-teal core -> aquamarine mid -> luminous pearl-white Fresnel edge (multiplies cleanly with Blender Col!)
                m.SetColor("_Color",    new Color(0.56f, 0.90f, 0.98f, 1.0f));
                m.SetColor("_MidColor", new Color(0.76f, 0.96f, 1.00f, 1.0f));
                m.SetColor("_RimColor", new Color(1.00f, 1.00f, 1.00f, 1.0f));
                m.SetFloat("_Intensity",    1.08f);
                m.SetFloat("_MidIntensity", 1.24f);
                m.SetFloat("_RimIntensity", 1.48f);
                m.SetFloat("_MidPos",       0.48f);
                m.SetFloat("_FresnelPower", 1.25f);
                m.SetFloat("_Alpha",        alpha);
                m.SetFloat("_ScrollU",      0.06f);
                m.SetFloat("_ScrollV",     -0.36f);
                m.SetFloat("_Cull",         0f); // Double-sided — blocks sightlines cleanly from BOTH sides!
                m.SetFloat("_ZWrite",       1f);
                m.SetFloat("_SrcBlend",     (float)BlendMode.SrcAlpha);
                m.SetFloat("_DstBlend",     (float)BlendMode.OneMinusSrcAlpha);
                m.renderQueue = (int)RenderQueue.Transparent + 12;
                return m;
            }
            return CreateWaterGlazeMistMat(matName, ColCurtainTeal, ColCurtainPearl, vfxMode: 3f, strength: 1.45f, alpha: 0.92f, driftSpeed: 1.15f);
        }

        /// <summary>
        /// Slot 10: PreviewWash — seamless filled cerulean radial ground wash (ZERO center hole!)
        /// </summary>
        public static Material CreatePreviewWashMat(string matName, Color innerCol, Color outerCol, float strength = 1.24f, float alpha = 0.28f)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback) { name = matName };
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", 1f);
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", innerCol);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", outerCol);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", 4.0f);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", 0.72f);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(innerCol.r, innerCol.g, innerCol.b, alpha));
            return m;
        }

        public static Material CreatePamelaPreviewLineMat()
        {
            EnsureLoaded();
            var m = new Material(_shSpritesDefault ?? _shUnlitFallback) { name = "MAT_Pamela_PreviewLine" };
            if (m.HasProperty("_Color")) m.SetColor("_Color", Color.white);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", Color.white);
            return m;
        }

        // =====================================================================
        // HERO PROPS: HOLEN MARBLE, CHALK STICK, PAPER SWAN BOAT, BOAT WAKE
        // =====================================================================

        /// <summary>
        /// Spawns Pamela's glossy glass Filipino Holen marble (SM_Prop_HolenMarble, 0.055m dia) with HolenGlass bound.
        /// Supports 6 authentic Filipino cat's-eye jewel palettes (0=Turquoise, 1=Cobalt, 2=Emerald, 3=Ruby, 4=Amber, 5=Violet)!
        /// </summary>
        public static GameObject SpawnHolenMarble(Transform parent, float scale = 1.0f, int jewelIndex = 0)
        {
            EnsureLoaded();
            GameObject go;
            if (_prefabHolenMarble != null)
            {
                go = InstantiateWrapped("PROP_Pamela_HolenMarble", _prefabHolenMarble, parent);
                if (_jewelMarbleMeshes != null && _jewelMarbleMeshes.Length > 0)
                {
                    int idx = ((jewelIndex % _jewelMarbleMeshes.Length) + _jewelMarbleMeshes.Length) % _jewelMarbleMeshes.Length;
                    Mesh jewelMesh = _jewelMarbleMeshes[idx];
                    if (jewelMesh != null)
                    {
                        var mf = go.GetComponentInChildren<MeshFilter>(true);
                        if (mf != null) mf.sharedMesh = jewelMesh;
                    }
                }
                ApplyNamedSubmeshMaterials(go, new[]
                {
                    ("HolenGlass", _matHolenGlass),
                }, castShadows: true);
            }
            else
            {
                go = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                UnityEngine.Object.Destroy(go.GetComponent<Collider>());
                go.name = "PROP_Pamela_HolenMarble_Fallback";
                go.transform.SetParent(parent, false);
                go.transform.localScale = Vector3.one * 0.055f;
                go.GetComponent<Renderer>().sharedMaterial = _matHolenGlass;
            }
            go.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);
            return go;
        }

        /// <summary>
        /// Spawns a gleaming multicolored 3-marble Holens palm cluster (Turquoise, Ruby & Amber-Gold SM_Prop_HolenMarble)
        /// for crisp TPS hand visibility echoing authentic Filipino street holens!
        /// </summary>
        public static GameObject SpawnHolenHandCluster(Transform parent, float scale = 1.0f)
        {
            EnsureLoaded();
            var root = new GameObject("PROP_Pamela_HolenHandCluster");
            root.transform.SetParent(parent, false);
            root.transform.localPosition = Vector3.zero;
            root.transform.localRotation = Quaternion.identity;

            Vector3[] offsets =
            {
                new Vector3( 0.000f,  0.008f,  0.006f),
                new Vector3(-0.028f, -0.004f, -0.012f),
                new Vector3( 0.028f, -0.002f, -0.010f),
            };
            float[] scales = { 1.15f, 0.98f, 1.04f };
            int[] jewelIds = { 0, 3, 4 }; // Turquoise + Ruby + Honey-Amber jewel cluster!
            Vector3[] eulers =
            {
                new Vector3( 12f,  25f,  0f),
                new Vector3(-24f, 130f, 35f),
                new Vector3( 40f, 240f, -18f),
            };

            for (int i = 0; i < offsets.Length; i++)
            {
                var m = SpawnHolenMarble(root.transform, scales[i], jewelIds[i]);
                m.transform.localPosition = offsets[i];
                m.transform.localEulerAngles = eulers[i];
            }

            root.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);
            return root;
        }

        /// <summary>
        /// Spawns Pamela's Manila sidewalk Patintero chalk stick (SM_Prop_ChalkStick) with ChalkBody + ChalkWrapper bound.
        /// </summary>
        public static GameObject SpawnChalkStick(Transform parent, float scale = 1.0f)
        {
            EnsureLoaded();
            GameObject go;
            if (_prefabChalkStick != null)
            {
                go = InstantiateWrapped("PROP_Pamela_ChalkStick", _prefabChalkStick, parent);
                ApplyNamedSubmeshMaterials(go, new[]
                {
                    ("ChalkBody",    _matChalkBody),
                    ("ChalkWrapper", _matChalkWrapper),
                }, castShadows: true);
            }
            else
            {
                go = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                UnityEngine.Object.Destroy(go.GetComponent<Collider>());
                go.name = "PROP_Pamela_ChalkStick_Fallback";
                go.transform.SetParent(parent, false);
                go.transform.localScale = new Vector3(0.018f, 0.062f, 0.018f);
                go.GetComponent<Renderer>().sharedMaterial = _matChalkBody;
            }
            go.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);
            return go;
        }

        /// <summary>
        /// Spawns Pamela's hand-folded origami Paper Swan Boat (SM_Prop_PaperSwanBoat, built facing +Y in Blender,
        /// grounded Z = 0). Rotates inner wrapper Y+180 deg so prow & swan beak face strictly Unity +Z!
        /// </summary>
        public static GameObject SpawnPaperSwanBoat(Transform parent, float scale = 1.0f)
        {
            EnsureLoaded();
            GameObject go;
            if (_prefabPaperSwanBoat != null)
            {
                go = InstantiateWrapped("PROP_Pamela_PaperSwanBoat", _prefabPaperSwanBoat, parent, innerYawDeg: 180f);
                ApplyNamedSubmeshMaterials(go, new[]
                {
                    ("OrigamiPaper",     _matOrigamiPaper),
                    ("SwanRibbonAccent", _matSwanRibbonAccent),
                }, castShadows: true);
            }
            else
            {
                go = GameObject.CreatePrimitive(PrimitiveType.Cube);
                UnityEngine.Object.Destroy(go.GetComponent<Collider>());
                go.name = "PROP_Pamela_PaperSwanBoat_Fallback";
                go.transform.SetParent(parent, false);
                go.transform.localScale = new Vector3(0.24f, 0.22f, 0.42f);
                go.GetComponent<Renderer>().sharedMaterial = _matOrigamiPaper;
            }
            go.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);
            return go;
        }

        /// <summary>
        /// Spawns Pamela's trailing water-ripple V-wake (SM_FX_Pamela_BoatWakeRipple, 0.85m x 1.25m).
        /// Rotates inner wrapper Y+180 deg so wake arcs trail cleanly behind Unity +Z!
        /// </summary>
        public static GameObject SpawnBoatWakeRipple(Transform parent, float scale = 1.0f)
        {
            EnsureLoaded();
            var matChalk = CreateChalkAquaMat("MAT_FX_Pamela_WakeChalk", ColWaterFoam, ColChalkAqua, strength: 1.56f, alpha: 0.90f);
            var matMist  = CreateWaterGlazeMistMat("MAT_FX_Pamela_WakeMist", ColWaterGlaze, ColWaterFoam, vfxMode: 3f, strength: 1.50f, alpha: 0.78f, driftSpeed: 2.20f);

            GameObject go;
            if (_prefabBoatWakeRipple != null)
            {
                go = InstantiateWrapped("FX_Pamela_BoatWakeRipple", _prefabBoatWakeRipple, parent, innerYawDeg: 180f);
                ApplyNamedSubmeshMaterials(go, new[]
                {
                    ("ChalkAquaRing",  matChalk),
                    ("WaterGlazeMist", matMist),
                }, castShadows: false);
            }
            else
            {
                go = new GameObject("FX_Pamela_BoatWakeRipple_Fallback");
                go.transform.SetParent(parent, false);
            }

            go.transform.localScale = Vector3.one * Mathf.Max(0.1f, scale);
            var cleaner = go.AddComponent<PamelaOwnedMaterialsCleanup>();
            cleaner.Init(new[] { matChalk, matMist });
            return go;
        }

        // =====================================================================
        // LIVE SKILL VFX & DEPLOYABLE RUNNERS (HOLENS, PATINTERO, SWAN SPLASH!)
        // =====================================================================

        /// <summary>
        /// Attaches zero-GC living origami animation (buoyancy bob, turn-bank roll, wake pitch, origami wing-flap
        /// & graceful lunge wing-flare + swan-neck forward dart) onto a spawned PaperSwanBoat!
        /// </summary>
        public static PamelaSwanBoatLiveAnim AttachSwanBoatLiveAnim(GameObject boatWrapper, Transform visualPivot, Transform wakePivot)
        {
            if (boatWrapper == null) return null;
            var anim = boatWrapper.GetComponent<PamelaSwanBoatLiveAnim>();
            if (anim == null) anim = boatWrapper.AddComponent<PamelaSwanBoatLiveAnim>();
            anim.Init(boatWrapper, visualPivot, wakePivot);
            return anim;
        }

        /// <summary>
        /// Crisp buoyant rainwater touchdown ripple burst when Pamela sets her Bangkang Papel onto the street!
        /// </summary>
        public static GameObject SpawnBoatLaunchRipple(Vector3 pos)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Pamela_BoatLaunchRipple_Live");
            root.transform.position = pos + Vector3.up * 0.022f;
            root.transform.rotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);

            var matChalk = CreateChalkAquaMat("MAT_FX_Pamela_BoatTouchChalk", ColWaterFoam, ColWaterGlaze, strength: 1.75f, alpha: 0.94f);
            var matWash  = CreateWaterGlazeMistMat("MAT_FX_Pamela_BoatTouchWash", ColWaterGlaze, ColWaterFoam, vfxMode: 1f, strength: 1.56f, alpha: 0.68f, driftSpeed: 1.85f);

            GameObject ringMesh = null;
            if (_prefabGroundPreviewRing != null)
            {
                ringMesh = InstantiateWrapped("SM_FX_Pamela_BoatTouchRing", _prefabGroundPreviewRing, root.transform);
                ApplyNamedSubmeshMaterials(ringMesh, new[]
                {
                    ("ChalkAquaRing", matChalk),
                    ("PreviewWash",   matWash),
                }, castShadows: false);
            }

            Transform[] drops = new Transform[4];
            Vector3[] dirs = new Vector3[4];
            for (int i = 0; i < 4; i++)
            {
                float ang = (i * 90f + 45f + UnityEngine.Random.Range(-14f, 14f)) * Mathf.Deg2Rad;
                var d = SpawnHolenMarble(root.transform, 0.72f, i % 2);
                d.transform.localPosition = new Vector3(Mathf.Cos(ang) * 0.14f, 0.06f, Mathf.Sin(ang) * 0.14f);
                drops[i] = d.transform;
                dirs[i] = new Vector3(Mathf.Cos(ang) * 1.15f, UnityEngine.Random.Range(1.25f, 1.85f), Mathf.Sin(ang) * 1.15f);
            }

            var runner = root.AddComponent<PamelaSplashPopRunner>();
            runner.Init(
                ringMesh != null ? ringMesh.transform : null,
                new[] { matChalk, matWash },
                light: null,
                scatterPieces: drops,
                scatterDirs: dirs,
                startScale: 0.16f,
                endScale: 0.56f,
                duration: 0.42f);
            return root;
        }

        /// <summary>
        /// Beat-1 crisp ground chalk-water anticipation flash & sparkling spray along the 8.0m Patintero line
        /// the instant an enemy triggers the ambush!
        /// </summary>
        public static GameObject SpawnPatinteroAnticipationBurst(Vector3 wallPos, float yawDeg)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Pamela_PatinteroAnticipationFlash_Live");
            root.transform.SetPositionAndRotation(wallPos + Vector3.up * 0.025f, Quaternion.Euler(0f, yawDeg, 0f));

            var matFlashChalk = CreateChalkAquaMat("MAT_FX_Pamela_AnticipationChalk", ColHolenPearl, ColChalkAqua, strength: 2.35f, alpha: 1.00f);
            var matFlashMist  = CreateWaterGlazeMistMat("MAT_FX_Pamela_AnticipationMist", ColWaterFoam, ColWaterGlaze, vfxMode: 3f, strength: 2.10f, alpha: 0.92f, driftSpeed: 2.60f);

            GameObject lineFlash = null;
            if (_prefabPatinteroTrapLine != null)
            {
                lineFlash = InstantiateWrapped("SM_FX_Pamela_AnticipationLine", _prefabPatinteroTrapLine, root.transform);
                ApplyNamedSubmeshMaterials(lineFlash, new[]
                {
                    ("ChalkAquaRing",  matFlashChalk),
                    ("WaterGlazeMist", matFlashMist),
                }, castShadows: false);
            }

            // 6 sparkling aqua-chalk water droplets shooting up along the 8.0m line!
            Transform[] droplets = new Transform[6];
            Vector3[] dirs = new Vector3[6];
            for (int i = 0; i < 6; i++)
            {
                float xSpan = Mathf.Lerp(-3.4f, 3.4f, i / 5f);
                var drop = SpawnHolenMarble(root.transform, UnityEngine.Random.Range(0.95f, 1.35f), i % 3);
                drop.transform.localPosition = new Vector3(xSpan, 0.08f, UnityEngine.Random.Range(-0.12f, 0.12f));
                droplets[i] = drop.transform;
                dirs[i] = new Vector3(UnityEngine.Random.Range(-0.45f, 0.45f), UnityEngine.Random.Range(3.2f, 4.8f), UnityEngine.Random.Range(-0.65f, 0.65f));
            }

            var lGo = new GameObject("LGT_Pamela_PatinteroFlash");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.85f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColHolenPearl;
            lgt.range = 9.5f;
            lgt.intensity = 6.8f;

            var runner = root.AddComponent<PamelaSplashPopRunner>();
            runner.Init(
                lineFlash != null ? lineFlash.transform : null,
                new[] { matFlashChalk, matFlashMist },
                lgt,
                scatterPieces: droplets,
                scatterDirs: dirs,
                startScale: 1.00f,
                endScale: 1.06f,
                duration: 0.36f,
                spinRing: false);
            return root;
        }

        /// <summary>
        /// Skill 1 Marble Spill (Holens): spawns scaled SM_FX_Pamela_HolensSpillField (radius / 2.0f -> 3.0m!)
        /// PLUS 10 live individual rolling/bouncing cat's-eye SM_Prop_HolenMarble jewel spheres (6 palettes!)
        /// and a crisp 3-beat impact flash ring! Scans active BlendTargetBots inside radius every frame,
        /// tripping anyone entering/walking across for 0.5s (with 1.45s per-bot re-trip immunity)!
        /// </summary>
        public static PamelaHolensFieldRunner SpawnHolensSpillField(Vector3 pos, float radius = 3.0f, float duration = 4.0f)
        {
            EnsureLoaded();
            float r = Mathf.Max(0.8f, radius);
            float dur = Mathf.Max(0.5f, duration);

            var root = new GameObject("FX_Pamela_HolensSpillField_Live");
            root.transform.position = pos + Vector3.up * 0.015f;
            root.transform.rotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);

            var matScatter = CreateVertexColorPropMat(
                "MAT_FX_Pamela_HolenScatter_Live",
                fallbackCol: ColHolenAqua,
                coreTint: new Color(0.96f, 0.99f, 1.02f, 1f),
                midTint:  new Color(1.08f, 1.14f, 1.18f, 1f),
                rimTint:  new Color(1.42f, 1.50f, 1.58f, 1f),
                coreInt: 1.18f, midInt: 1.40f, rimInt: 1.88f,
                fresnelPow: 1.35f,
                alphaFadeable: false);
            var matChalk = CreateChalkAquaMat("MAT_FX_Pamela_HolensChalk_Live", ColChalkAqua, ColChalkDeep, strength: 1.72f, alpha: 0.96f);
            var matMist  = CreateWaterGlazeMistMat("MAT_FX_Pamela_HolensGlaze_Live", ColWaterGlaze, ColWaterFoam, vfxMode: 1f, strength: 1.48f, alpha: 0.56f, driftSpeed: 1.05f);

            GameObject fieldMeshGo = null;
            if (_prefabHolensSpillField != null)
            {
                fieldMeshGo = InstantiateWrapped("SM_FX_Pamela_HolensSpillField_Mesh", _prefabHolensSpillField, root.transform);
                ApplyNamedSubmeshMaterials(fieldMeshGo, new[]
                {
                    ("HolenScatter",   matScatter),
                    ("ChalkAquaRing",  matChalk),
                    ("WaterGlazeMist", matMist),
                }, castShadows: false);
            }

            // Beat-1 impact anticipation flash ring blooming outward across the 3.0m circle!
            Material matFlashChalk = CreateChalkAquaMat("MAT_FX_Pamela_HolensImpactFlashChalk", ColHolenPearl, ColHolenAqua, strength: 2.25f, alpha: 0.98f);
            Material matFlashWash  = CreatePreviewWashMat("MAT_FX_Pamela_HolensImpactFlashWash", ColHolenPearl, ColWaterGlaze, strength: 1.85f, alpha: 0.60f);
            GameObject flashRingGo = null;
            if (_prefabGroundPreviewRing != null)
            {
                flashRingGo = InstantiateWrapped("FX_Pamela_HolensImpactFlash", _prefabGroundPreviewRing, root.transform);
                flashRingGo.transform.localPosition = new Vector3(0f, 0.014f, 0f);
                ApplyNamedSubmeshMaterials(flashRingGo, new[]
                {
                    ("ChalkAquaRing", matFlashChalk),
                    ("PreviewWash",   matFlashWash),
                }, castShadows: false);
            }

            // 10 live individual rolling/bouncing cat's-eye SM_Prop_HolenMarble jewel spheres (all 6 palettes!)
            const int liveCount = 10;
            Transform[] liveMarbles = new Transform[liveCount];
            float[] liveMarbleScales = new float[liveCount];
            for (int i = 0; i < liveCount; i++)
            {
                float sc = UnityEngine.Random.Range(1.18f, 1.48f);
                var mGo = SpawnHolenMarble(root.transform, sc, jewelIndex: i % 6);
                mGo.name = $"PROP_Pamela_LiveBounceMarble_{i}";
                liveMarbles[i] = mGo.transform;
                liveMarbleScales[i] = sc;
            }

            var lGo = new GameObject("LGT_Pamela_HolensField");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.58f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColHolenAqua;
            lgt.range = r * 1.55f;
            lgt.intensity = 5.2f;

            PamelaAudioSynth.PlayHolensClatterField(pos + Vector3.up * 0.20f);

            var runner = root.AddComponent<PamelaHolensFieldRunner>();
            runner.Init(
                pos, r, dur,
                fieldMeshGo != null ? fieldMeshGo.transform : null,
                flashRingGo != null ? flashRingGo.transform : null,
                liveMarbles, liveMarbleScales,
                matScatter, matChalk, matMist, matFlashChalk, matFlashWash, lgt);
            return runner;
        }

        /// <summary>
        /// Subtle crisp aqua-glass sparkle pop under a bot's feet when they slip on Pamela's Holens!
        /// </summary>
        public static GameObject SpawnMarbleSparklePop(Vector3 worldPos)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Pamela_MarbleSparklePop_Live");
            root.transform.position = worldPos;
            root.transform.rotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);

            var matChalk = CreateChalkAquaMat("MAT_FX_Pamela_SparkleChalk", ColHolenPearl, ColHolenAqua, strength: 1.85f, alpha: 0.96f);
            var matWash  = CreatePreviewWashMat("MAT_FX_Pamela_SparkleWash", ColHolenAqua, ColWaterFoam, strength: 1.65f, alpha: 0.55f);

            GameObject ringMesh = null;
            if (_prefabGroundPreviewRing != null)
            {
                ringMesh = InstantiateWrapped("SM_FX_Pamela_SparkleRing", _prefabGroundPreviewRing, root.transform);
                ApplyNamedSubmeshMaterials(ringMesh, new[]
                {
                    ("ChalkAquaRing", matChalk),
                    ("PreviewWash",   matWash),
                }, castShadows: false);
            }

            // 3 tiny tumbling multicolored glass marbles popping outward off the slip!
            Transform[] marbles = new Transform[3];
            Vector3[] dirs = new Vector3[3];
            for (int i = 0; i < 3; i++)
            {
                float ang = (i * 120f + UnityEngine.Random.Range(-18f, 18f)) * Mathf.Deg2Rad;
                var m = SpawnHolenMarble(root.transform, 1.20f, jewelIndex: (i * 2 + 1) % 6);
                m.transform.localPosition = new Vector3(Mathf.Cos(ang) * 0.08f, 0.05f, Mathf.Sin(ang) * 0.08f);
                marbles[i] = m.transform;
                dirs[i] = new Vector3(Mathf.Cos(ang), 1.35f, Mathf.Sin(ang));
            }

            var runner = root.AddComponent<PamelaSplashPopRunner>();
            runner.Init(
                ringMesh != null ? ringMesh.transform : null,
                new[] { matChalk, matWash },
                light: null,
                scatterPieces: marbles,
                scatterDirs: dirs,
                startScale: 0.10f,
                endScale: 0.42f,
                duration: 0.44f);
            return root;
        }

        /// <summary>
        /// Skill 2 Line Guard Ambush (Patintero): places subtle grounded 8.0m SM_FX_Pamela_PatinteroTrapLine waiting for
        /// an enemy BlendTargetBot to cross; on crossing/proximity erects solid 8.0m x 3.2m x 0.34m SM_FX_Pamela_PatinteroWall
        /// BEHIND the enemy with BoxCollider on Layer 8 (Environment) lasting 5.0s!
        /// </summary>
        public static PamelaPatinteroTrapRunner SpawnPatinteroTrapLine(Vector3 pos, float yawDeg, LayerMask envMask)
        {
            EnsureLoaded();
            int mask = envMask.value != 0 ? envMask.value : ((1 << 0) | (1 << 8) | (1 << 10));

            var root = new GameObject("GADGET_Pamela_PatinteroTrap_Live");
            root.transform.position = pos;
            root.transform.rotation = Quaternion.Euler(0f, yawDeg, 0f);

            var matLineChalk = CreateChalkAquaMat("MAT_FX_Pamela_TrapLineChalk", ColChalkWhite, ColChalkAqua, strength: 1.54f, alpha: 0.90f);
            var matLineMist  = CreateWaterGlazeMistMat("MAT_FX_Pamela_TrapLineMist", ColWaterGlaze, ColWaterFoam, vfxMode: 3f, strength: 1.34f, alpha: 0.56f, driftSpeed: 1.05f);

            GameObject lineMeshGo = null;
            if (_prefabPatinteroTrapLine != null)
            {
                lineMeshGo = InstantiateWrapped("SM_FX_Pamela_PatinteroTrapLine_Mesh", _prefabPatinteroTrapLine, root.transform);
                lineMeshGo.transform.localPosition = new Vector3(0f, 0.015f, 0f);
                ApplyNamedSubmeshMaterials(lineMeshGo, new[]
                {
                    ("ChalkAquaRing",  matLineChalk),
                    ("WaterGlazeMist", matLineMist),
                }, castShadows: false);
            }

            var runner = root.AddComponent<PamelaPatinteroTrapRunner>();
            runner.Init(pos, yawDeg, mask, lineMeshGo, matLineChalk, matLineMist);
            return runner;
        }

        /// <summary>
        /// Internal builder used by PamelaPatinteroTrapRunner to instantiate SM_FX_Pamela_PatinteroWall with all 4
        /// Blender submesh slots accurately bound (PatinteroBarrierCurtain, ChalkAquaRing, OrigamiPaper, SwanRibbonAccent)!
        /// </summary>
        internal static GameObject BuildPatinteroWallVisual(
            Transform parent,
            out Material matCurtain,
            out Material matChalk,
            out Material matOrigami,
            out Material matRibbon)
        {
            EnsureLoaded();
            matCurtain = CreatePatinteroCurtainMat("MAT_FX_Pamela_PatinteroCurtain_Live", alpha: 0.94f);
            matChalk   = CreateChalkAquaMat("MAT_FX_Pamela_PatinteroWallChalk_Live", ColChalkWhite, ColChalkAqua, strength: 1.76f, alpha: 0.98f);
            // Preserve Blender's crisp ivory-white origami swans & white banderitas AND coral-pink / marigold-gold fiesta pennants!
            // Double-sided + renderQueue above curtain (+24/+26) + solid ZWrite while up -> clean harmonious fade on expiry!
            matOrigami = CreateVertexColorPropMat(
                "MAT_FX_Pamela_PatinteroWallOrigami_Live",
                fallbackCol: ColOrigamiPaper,
                coreTint: new Color(0.99f, 0.99f, 0.98f, 1f),
                midTint:  new Color(1.08f, 1.10f, 1.10f, 1f),
                rimTint:  new Color(1.26f, 1.34f, 1.40f, 1f),
                coreInt: 1.18f, midInt: 1.30f, rimInt: 1.54f,
                alphaFadeable: true,
                doubleSided: true);
            if (matOrigami.HasProperty("_ZWrite")) matOrigami.SetFloat("_ZWrite", 1f);
            matOrigami.renderQueue = (int)RenderQueue.Transparent + 24;

            matRibbon = CreateVertexColorPropMat(
                "MAT_FX_Pamela_PatinteroWallRibbon_Live",
                fallbackCol: ColRibbonCoral,
                coreTint: new Color(1.02f, 0.98f, 0.95f, 1f),
                midTint:  new Color(1.12f, 1.08f, 1.04f, 1f),
                rimTint:  new Color(1.32f, 1.24f, 1.16f, 1f),
                coreInt: 1.18f, midInt: 1.34f, rimInt: 1.60f,
                fresnelPow: 1.15f,
                alphaFadeable: true,
                doubleSided: true);
            if (matRibbon.HasProperty("_ZWrite")) matRibbon.SetFloat("_ZWrite", 1f);
            matRibbon.renderQueue = (int)RenderQueue.Transparent + 26;

            GameObject wallGo;
            if (_prefabPatinteroWall != null)
            {
                wallGo = InstantiateWrapped("SM_FX_Pamela_PatinteroWall_Mesh", _prefabPatinteroWall, parent);
                foreach (var c in wallGo.GetComponentsInChildren<Collider>(true))
                    UnityEngine.Object.Destroy(c);
                ApplyNamedSubmeshMaterials(wallGo, new[]
                {
                    ("PatinteroBarrierCurtain", matCurtain),
                    ("ChalkAquaRing",           matChalk),
                    ("OrigamiPaper",            matOrigami),
                    ("SwanRibbonAccent",        matRibbon),
                }, castShadows: false);
            }
            else
            {
                wallGo = GameObject.CreatePrimitive(PrimitiveType.Cube);
                UnityEngine.Object.Destroy(wallGo.GetComponent<Collider>());
                wallGo.name = "SM_FX_Pamela_PatinteroWall_Fallback";
                wallGo.transform.SetParent(parent, false);
                wallGo.transform.localPosition = new Vector3(0f, PATINTERO_WALL_HEIGHT * 0.5f, 0f);
                wallGo.transform.localScale = new Vector3(PATINTERO_WALL_WIDTH, PATINTERO_WALL_HEIGHT, 0.34f);
                wallGo.GetComponent<Renderer>().sharedMaterial = matCurtain;
            }
            return wallGo;
        }

        /// <summary>
        /// Skill 2 Rotatable Preview: clean 8.0m chalk trap-line + subtle translucent low wall preview outline (ZERO colliders!).
        /// </summary>
        public static GameObject SpawnPatinteroGhostPreview(Transform parent)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Pamela_PatinteroGhostPreview");
            root.transform.SetParent(parent, false);

            var matLineChalk = CreateChalkAquaMat("MAT_FX_Pamela_GhostLineChalk", ColChalkWhite, ColChalkAqua, strength: 1.66f, alpha: 0.96f);
            var matLineMist  = CreateWaterGlazeMistMat("MAT_FX_Pamela_GhostLineMist", ColWaterGlaze, ColWaterFoam, vfxMode: 3f, strength: 1.40f, alpha: 0.65f, driftSpeed: 1.25f);
            var matGhostWall = CreateWaterGlazeMistMat("MAT_FX_Pamela_GhostWallOutline", ColCurtainTeal, ColCurtainPearl, vfxMode: 3f, strength: 1.32f, alpha: 0.30f, driftSpeed: 0.85f);
            var matGhostTrim = CreateChalkAquaMat("MAT_FX_Pamela_GhostWallTrim", ColChalkAqua, ColChalkWhite, strength: 1.50f, alpha: 0.55f);

            if (_prefabPatinteroTrapLine != null)
            {
                var lineGo = InstantiateWrapped("Ghost_TrapLineMesh", _prefabPatinteroTrapLine, root.transform);
                lineGo.transform.localPosition = new Vector3(0f, 0.02f, 0f);
                foreach (var c in lineGo.GetComponentsInChildren<Collider>(true))
                    UnityEngine.Object.Destroy(c);
                ApplyNamedSubmeshMaterials(lineGo, new[]
                {
                    ("ChalkAquaRing",  matLineChalk),
                    ("WaterGlazeMist", matLineMist),
                }, castShadows: false);
            }

            // Subtle translucent low wall silhouette preview (~36% height -> ~1.15m tall!) so orientation reads effortlessly!
            Transform wallPreviewTr = null;
            if (_prefabPatinteroWall != null)
            {
                var wallGhost = InstantiateWrapped("Ghost_WallSilhouette", _prefabPatinteroWall, root.transform);
                wallGhost.transform.localPosition = new Vector3(0f, 0.01f, 0f);
                wallGhost.transform.localScale = new Vector3(1.0f, 0.36f, 0.85f);
                foreach (var c in wallGhost.GetComponentsInChildren<Collider>(true))
                    UnityEngine.Object.Destroy(c);
                ApplyNamedSubmeshMaterials(wallGhost, new[]
                {
                    ("PatinteroBarrierCurtain", matGhostWall),
                    ("ChalkAquaRing",           matGhostTrim),
                    ("OrigamiPaper",            matGhostTrim),
                    ("SwanRibbonAccent",        matGhostWall),
                }, castShadows: false);
                wallPreviewTr = wallGhost.transform;
            }

            var handle = root.AddComponent<PamelaPatinteroGhostHandle>();
            handle.Init(wallPreviewTr, new[] { matLineChalk, matLineMist, matGhostWall, matGhostTrim });
            return root;
        }

        /// <summary>
        /// Graceful origami-splash water burst + soft chalk swirl when Pamela's Paper Swan Boat lunges into an enemy!
        /// </summary>
        public static GameObject SpawnSwanLungeSplash(Vector3 pos)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Pamela_SwanLungeSplash_Live");
            root.transform.position = pos + Vector3.up * 0.04f;
            root.transform.rotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);

            var matChalk = CreateChalkAquaMat("MAT_FX_Pamela_SplashChalk", ColWaterFoam, ColChalkAqua, strength: 1.92f, alpha: 0.98f);
            var matWash  = CreateWaterGlazeMistMat("MAT_FX_Pamela_SplashMist", ColWaterGlaze, ColWaterFoam, vfxMode: 1f, strength: 1.72f, alpha: 0.86f, driftSpeed: 2.10f);

            GameObject ringMesh = null;
            if (_prefabGroundPreviewRing != null)
            {
                ringMesh = InstantiateWrapped("SM_FX_Pamela_SplashRing", _prefabGroundPreviewRing, root.transform);
                ApplyNamedSubmeshMaterials(ringMesh, new[]
                {
                    ("ChalkAquaRing", matChalk),
                    ("PreviewWash",   matWash),
                }, castShadows: false);
            }

            // Fluttering sunlit water droplets & jewel spray beads arching outward!
            Transform[] droplets = new Transform[6];
            Vector3[] dirs = new Vector3[6];
            for (int i = 0; i < 6; i++)
            {
                float ang = (i * 60f + UnityEngine.Random.Range(-14f, 14f)) * Mathf.Deg2Rad;
                var drop = SpawnHolenMarble(root.transform, UnityEngine.Random.Range(1.05f, 1.50f), jewelIndex: i % 3);
                drop.transform.localPosition = new Vector3(Mathf.Cos(ang) * 0.14f, 0.14f, Mathf.Sin(ang) * 0.14f);
                droplets[i] = drop.transform;
                dirs[i] = new Vector3(Mathf.Cos(ang) * 1.95f, UnityEngine.Random.Range(1.75f, 2.60f), Mathf.Sin(ang) * 1.95f);
            }

            var lGo = new GameObject("LGT_Pamela_SwanSplash");
            lGo.transform.SetParent(root.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.55f, 0f);
            var lgt = lGo.AddComponent<Light>();
            lgt.type = LightType.Point;
            lgt.color = ColHolenAqua;
            lgt.range = 4.6f;
            lgt.intensity = 4.2f;

            var runner = root.AddComponent<PamelaSplashPopRunner>();
            runner.Init(
                ringMesh != null ? ringMesh.transform : null,
                new[] { matChalk, matWash },
                lgt,
                scatterPieces: droplets,
                scatterDirs: dirs,
                startScale: 0.24f,
                endScale: 1.05f,
                duration: 0.58f);
            return root;
        }

        /// <summary>
        /// Grounded cerulean-aqua chalk preview ring (SM_FX_Pamela_GroundPreviewRing, native 2.0m radius)
        /// scaled cleanly to `radius` (e.g., 3.0m for Holens Marble Spill, 0.55m for Boat launch reticle!).
        /// </summary>
        public static GameObject SpawnGroundPreviewRing(Transform parent, float radius)
        {
            EnsureLoaded();
            float r = Mathf.Max(0.25f, radius);
            var ring = InstantiateWrapped("FX_Pamela_GroundPreviewRing", _prefabGroundPreviewRing, parent);
            float xzScale = r / NATIVE_UNIT_RADIUS;
            ring.transform.localScale = new Vector3(xzScale, 1.0f, xzScale);

            var matChalk = CreateChalkAquaMat("MAT_FX_Pamela_PreviewChalk", ColChalkAqua, ColChalkDeep, strength: 1.66f, alpha: 0.96f);
            var matWash  = CreatePreviewWashMat("MAT_FX_Pamela_PreviewWash", ColWaterGlaze, ColHolenCobalt, strength: 1.24f, alpha: 0.26f);

            ApplyNamedSubmeshMaterials(ring, new[]
            {
                ("ChalkAquaRing", matChalk),
                ("PreviewWash",   matWash),
            }, castShadows: false);

            var handle = ring.AddComponent<PamelaPreviewRingHandle>();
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
    // LIVE FX RUNNERS (HOLENS FIELD, PATINTERO TRAP/WALL, SPLASH POP, PREVIEW!)
    // =========================================================================

    /// <summary>
    /// Skill 1 Marble Spill (Holens) Runner (V2 Upgraded):
    /// Keeps 100% of the lush SM_FX_Pamela_HolensSpillField (20 cat's-eye marbles + chalk circle + glaze)
    /// AND spawns 10 live individual rolling/bouncing cat's-eye SM_Prop_HolenMarble jewel spheres (all 6 palettes!)
    /// that physically arc out, bounce 2-3 times off concrete, and roll smoothly to rest across the 3.0m field,
    /// backed by a crisp 3-beat impact flash curve & dynamic marble kick reactions whenever an enemy slips!
    /// </summary>
    public class PamelaHolensFieldRunner : MonoBehaviour
    {
        private const float TRIP_DURATION = 0.50f;
        private const float BOT_RETRIP_IMMUNITY = 1.45f;
        private const float MARBLE_GRAVITY = 13.5f;

        private struct LiveMarble
        {
            public Transform tr;
            public Vector3 localPos;
            public Vector3 localVel;
            public float radius;
            public float baseScale;
            public int bounces;
        }

        private Vector3 _centerPos;
        private float _radius = 3.0f;
        private float _duration = 4.0f;
        private float _elapsed;
        private float _targetXzScale = 1.5f;

        private Transform _fieldMeshTr;
        private Transform _flashRingTr;
        private LiveMarble[] _liveMarbles;
        private Material _matScatter;
        private Material _matChalk;
        private Material _matMist;
        private Material _matFlashChalk;
        private Material _matFlashWash;
        private Light _light;

        private readonly List<BlendTargetBot> _botBuf = new List<BlendTargetBot>(16);
        private readonly Dictionary<BlendTargetBot, float> _botNextTripAt = new Dictionary<BlendTargetBot, float>(8);

        public float Remaining => Mathf.Max(0f, _duration - _elapsed);
        public int TotalTripsTriggered { get; private set; }

        public void Init(
            Vector3 centerPos, float radius, float duration,
            Transform fieldMeshTr,
            Transform flashRingTr,
            Transform[] liveMarbleTransforms,
            float[] liveMarbleScales,
            Material matScatter, Material matChalk, Material matMist,
            Material matFlashChalk, Material matFlashWash, Light light)
        {
            _centerPos = centerPos;
            _radius = Mathf.Max(0.8f, radius);
            _duration = Mathf.Max(0.5f, duration);
            _elapsed = 0f;
            _fieldMeshTr = fieldMeshTr;
            _flashRingTr = flashRingTr;
            _matScatter = matScatter;
            _matChalk = matChalk;
            _matMist = matMist;
            _matFlashChalk = matFlashChalk;
            _matFlashWash = matFlashWash;
            _light = light;
            _targetXzScale = _radius / PamelaVFXFactory.NATIVE_UNIT_RADIUS; // 3.0 / 2.0 = 1.5x!

            if (_fieldMeshTr != null)
                _fieldMeshTr.localScale = new Vector3(_targetXzScale * 0.28f, 0.65f, _targetXzScale * 0.28f);
            if (_flashRingTr != null)
                _flashRingTr.localScale = new Vector3(_targetXzScale * 0.24f, 1.0f, _targetXzScale * 0.24f);

            // Initialize 10 live individual rolling/bouncing cat's-eye jewel marbles (zero-GC flat struct array!)
            if (liveMarbleTransforms != null && liveMarbleTransforms.Length > 0)
            {
                int n = liveMarbleTransforms.Length;
                _liveMarbles = new LiveMarble[n];
                const float golden = 2.3999632f;
                for (int i = 0; i < n; i++)
                {
                    float sc = (liveMarbleScales != null && i < liveMarbleScales.Length) ? liveMarbleScales[i] : 1.25f;
                    float mRad = 0.0275f * sc;
                    float ang = i * golden + UnityEngine.Random.Range(-0.22f, 0.22f);
                    float startR = UnityEngine.Random.Range(0.06f, 0.24f);
                    float speedXZ = Mathf.Lerp(2.35f, 5.15f, (i + 0.5f) / n) * (_radius / 3.0f);
                    float speedY  = UnityEngine.Random.Range(1.75f, 3.15f);

                    Vector3 startPos = new Vector3(Mathf.Cos(ang) * startR, mRad + UnityEngine.Random.Range(0.08f, 0.22f), Mathf.Sin(ang) * startR);
                    Vector3 vel = new Vector3(Mathf.Cos(ang) * speedXZ, speedY, Mathf.Sin(ang) * speedXZ);

                    Transform tr = liveMarbleTransforms[i];
                    if (tr != null)
                    {
                        tr.localPosition = startPos;
                        tr.localRotation = Quaternion.Euler(UnityEngine.Random.Range(0f, 360f), UnityEngine.Random.Range(0f, 360f), UnityEngine.Random.Range(0f, 360f));
                    }

                    _liveMarbles[i] = new LiveMarble
                    {
                        tr = tr,
                        localPos = startPos,
                        localVel = vel,
                        radius = mRad,
                        baseScale = sc,
                        bounces = 0
                    };
                }
            }

            ScanAndTripBots();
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

            // AAA 3-Beat Lush Curve:
            // Beat 1 (0.00..0.12s): Impact flash ring bloom + bright sunlit light spike!
            // Beat 2 (0.00..0.26s): Crisp EaseOutBack chalk circle settle while 10 live jewel marbles bounce & roll!
            // Beat 3 (0.26..3.65s sustain -> 3.65..4.00s): Living glass Fresnel gleam + smooth unified dissolve!
            float popU = Mathf.Clamp01(_elapsed / 0.24f);
            float popBack = 1f + 2.15f * Mathf.Pow(popU - 1f, 3f) + 1.15f * Mathf.Pow(popU - 1f, 2f);
            float fadeOut = Mathf.Clamp01(remaining / 0.38f);
            float env = Mathf.Clamp01(popU * 1.4f) * fadeOut;

            if (_fieldMeshTr != null)
            {
                float xz = Mathf.Lerp(0.28f, 1.0f, popBack) * _targetXzScale * Mathf.Lerp(0.84f, 1.0f, fadeOut);
                float y  = Mathf.Lerp(0.60f, 1.06f, Mathf.Clamp01(popBack)) * Mathf.Lerp(0.14f, 1.0f, fadeOut);
                _fieldMeshTr.localScale = new Vector3(xz, y, xz);
            }

            // Beat-1 transient impact flash ring!
            if (_flashRingTr != null)
            {
                float flashU = Mathf.Clamp01(_elapsed / 0.34f);
                if (flashU >= 1f)
                {
                    if (_flashRingTr.gameObject.activeSelf) _flashRingTr.gameObject.SetActive(false);
                }
                else
                {
                    float flashEase = 1f - Mathf.Pow(1f - flashU, 3f);
                    float flashFade = 1f - Mathf.SmoothStep(0.18f, 1.0f, flashU);
                    float fScale = Mathf.Lerp(0.24f, 1.12f, flashEase) * _targetXzScale;
                    _flashRingTr.localScale = new Vector3(fScale, 1.0f, fScale);
                    _flashRingTr.Rotate(0f, 110f * dt, 0f, Space.Self);
                    if (_matFlashChalk != null && _matFlashChalk.HasProperty("_Alpha")) _matFlashChalk.SetFloat("_Alpha", 0.98f * flashFade);
                    if (_matFlashWash  != null && _matFlashWash.HasProperty("_Alpha"))  _matFlashWash.SetFloat("_Alpha", 0.60f * flashFade);
                }
            }

            // Step 10 live individual rolling/bouncing cat's-eye glass marbles (zero-GC!)
            TickLiveMarbles(dt, fadeOut);

            // Living sunlit glass Fresnel gleam on the 20 lush field marbles!
            if (_matScatter != null && _matScatter.HasProperty("_RimIntensity"))
                _matScatter.SetFloat("_RimIntensity", 1.88f + 0.28f * Mathf.Sin(_elapsed * 7.5f));

            if (_matChalk != null && _matChalk.HasProperty("_Alpha")) _matChalk.SetFloat("_Alpha", 0.96f * env);
            if (_matMist  != null && _matMist.HasProperty("_Alpha"))  _matMist.SetFloat("_Alpha", 0.56f * env);
            if (_light != null)
            {
                float impactSpike = Mathf.Exp(-_elapsed * 9.5f) * 3.0f;
                _light.intensity = (2.75f + impactSpike) * env * (0.92f + 0.08f * Mathf.Sin(_elapsed * 12f));
            }

            if (remaining > 0.12f)
                ScanAndTripBots();
        }

        private void TickLiveMarbles(float dt, float fadeOut)
        {
            if (_liveMarbles == null) return;
            float maxR = _radius * 0.91f;
            float maxRSq = maxR * maxR;
            float scaleFade = Mathf.Lerp(0.12f, 1.0f, fadeOut);

            for (int i = 0; i < _liveMarbles.Length; i++)
            {
                ref LiveMarble m = ref _liveMarbles[i];
                if (m.tr == null) continue;

                // Gravity & parabolic concrete bounce (2-3 crisp glass bounces -> smooth concrete roll!)
                if (m.localPos.y > m.radius + 0.001f || m.localVel.y > 0.01f)
                {
                    m.localVel.y -= MARBLE_GRAVITY * dt;
                    m.localPos += m.localVel * dt;

                    if (m.localPos.y <= m.radius)
                    {
                        m.localPos.y = m.radius;
                        if (Mathf.Abs(m.localVel.y) > 0.42f && m.bounces < 3)
                        {
                            m.bounces++;
                            float rest = 0.58f - 0.09f * m.bounces;
                            m.localVel.y = Mathf.Abs(m.localVel.y) * rest;
                            // Realistic Manila concrete pebble bounce micro-deflection!
                            float jitterRad = ((i % 2 == 0 ? 1f : -1f) * (5.5f + m.bounces * 2.5f)) * Mathf.Deg2Rad;
                            float cj = Mathf.Cos(jitterRad), sj = Mathf.Sin(jitterRad);
                            float nx = (m.localVel.x * cj - m.localVel.z * sj) * 0.84f;
                            float nz = (m.localVel.x * sj + m.localVel.z * cj) * 0.84f;
                            m.localVel.x = nx;
                            m.localVel.z = nz;
                        }
                        else
                        {
                            m.localVel.y = 0f;
                        }
                    }
                }
                else
                {
                    // Smooth rolling deceleration across sunlit concrete pavement!
                    m.localPos.y = m.radius;
                    float flatSpd = Mathf.Sqrt(m.localVel.x * m.localVel.x + m.localVel.z * m.localVel.z);
                    if (flatSpd > 0.02f)
                    {
                        float nextSpd = Mathf.Max(0f, flatSpd - 2.35f * dt);
                        float ratio = nextSpd / flatSpd;
                        m.localVel.x *= ratio;
                        m.localVel.z *= ratio;
                        m.localPos.x += m.localVel.x * dt;
                        m.localPos.z += m.localVel.z * dt;
                    }
                    else
                    {
                        m.localVel.x = 0f;
                        m.localVel.z = 0f;
                    }
                }

                // Softly contain rolling marbles inside the 3.0m chalk ring!
                float rSq = m.localPos.x * m.localPos.x + m.localPos.z * m.localPos.z;
                if (rSq > maxRSq)
                {
                    float dist = Mathf.Sqrt(rSq);
                    float invD = 1f / Mathf.Max(0.001f, dist);
                    float rx = m.localPos.x * invD;
                    float rz = m.localPos.z * invD;
                    m.localPos.x = rx * maxR;
                    m.localPos.z = rz * maxR;
                    float dotOut = m.localVel.x * rx + m.localVel.z * rz;
                    if (dotOut > 0f)
                    {
                        m.localVel.x = (m.localVel.x - 1.65f * dotOut * rx) * 0.55f;
                        m.localVel.z = (m.localVel.z - 1.65f * dotOut * rz) * 0.55f;
                    }
                }

                m.tr.localPosition = m.localPos;
                m.tr.localScale = Vector3.one * (m.baseScale * scaleFade);

                // True rolling angular spin around the ground perpendicular axis!
                float vx = m.localVel.x, vz = m.localVel.z;
                float spdSq = vx * vx + vz * vz;
                if (spdSq > 0.0004f)
                {
                    float spd = Mathf.Sqrt(spdSq);
                    Vector3 rollAxis = new Vector3(vz / spd, 0f, -vx / spd);
                    float degStep = (spd * dt / Mathf.Max(0.015f, m.radius)) * Mathf.Rad2Deg;
                    m.tr.localRotation = Quaternion.AngleAxis(degStep, rollAxis) * m.tr.localRotation;
                }
            }
        }

        private void KickNearbyMarblesFromSlip(Vector3 worldFootPos)
        {
            if (_liveMarbles == null) return;
            Vector3 localFoot = transform.InverseTransformPoint(worldFootPos);
            for (int i = 0; i < _liveMarbles.Length; i++)
            {
                ref LiveMarble m = ref _liveMarbles[i];
                if (m.tr == null) continue;
                Vector3 delta = m.localPos - localFoot;
                delta.y = 0f;
                float dSq = delta.sqrMagnitude;
                if (dSq < 1.35f * 1.35f)
                {
                    Vector3 dir = dSq > 0.001f ? (delta / Mathf.Sqrt(dSq)) : new Vector3(Mathf.Cos(i * 1.1f), 0f, Mathf.Sin(i * 1.1f));
                    m.localVel.x += dir.x * UnityEngine.Random.Range(1.6f, 3.0f);
                    m.localVel.z += dir.z * UnityEngine.Random.Range(1.6f, 3.0f);
                    m.localVel.y = Mathf.Max(m.localVel.y, UnityEngine.Random.Range(1.3f, 2.2f));
                    m.bounces = Mathf.Min(m.bounces, 1);
                }
            }
        }

        private void ScanAndTripBots()
        {
            PamelaVFXFactory.CollectActiveBots(_botBuf);
            float rSq = _radius * _radius;
            float now = Time.time;

            for (int i = 0; i < _botBuf.Count; i++)
            {
                var bot = _botBuf[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;

                Vector3 delta = bot.transform.position - _centerPos;
                if (Mathf.Abs(delta.y) > 2.2f) continue;

                float flatSq = delta.x * delta.x + delta.z * delta.z;
                if (flatSq > rSq) continue;

                if (_botNextTripAt.TryGetValue(bot, out float nextAt) && now < nextAt)
                    continue;

                _botNextTripAt[bot] = now + BOT_RETRIP_IMMUNITY;
                TotalTripsTriggered++;

                bot.TriggerHolensTrip(TRIP_DURATION);
                Vector3 footPos = bot.transform.position + Vector3.up * 0.14f;
                KickNearbyMarblesFromSlip(footPos);
                PamelaAudioSynth.PlayHolensSlipTrip(footPos);
                PamelaVFXFactory.SpawnMarbleSparklePop(footPos);
                PlaytestHitmarker.Trigger(PamelaVFXFactory.ColHolenAqua, false);
            }
        }

        private void OnDestroy()
        {
            if (_matScatter != null) Destroy(_matScatter);
            if (_matChalk != null) Destroy(_matChalk);
            if (_matMist != null) Destroy(_matMist);
            if (_matFlashChalk != null) Destroy(_matFlashChalk);
            if (_matFlashWash != null) Destroy(_matFlashWash);
        }
    }

    /// <summary>
    /// Zero-GC Living Fiesta Wall Animator for SM_FX_Pamela_PatinteroWall:
    /// Animates breeze-fluttering Philippine fiesta banderitas pennants (S-wave hinged cleanly along the
    /// 3-arch golden festoon cord!), gently bobbing & rocking 3 crest white origami swans, flowing water-chalk
    /// curtain wind billows, and breathing helical side chalk swirls — 100% axis-auto-detected & zero per-frame GC!
    /// </summary>
    public class PamelaPatinteroWallLiveAnim : MonoBehaviour
    {
        private const byte ZONE_NONE    = 0;
        private const byte ZONE_CURTAIN = 1;
        private const byte ZONE_PENNANT = 2;
        private const byte ZONE_SWAN    = 3;
        private const byte ZONE_HELIX   = 4;

        private Mesh _mesh;
        private Vector3[] _baseVerts;
        private Vector3[] _workVerts;
        private byte[] _zone;
        private float[] _w0; // curtain: h01 | pennant: drop01 | swan: localX from pivot | helix: heightZ
        private float[] _w1; // curtain/pennant: spanX | swan: localZ from pivot | helix: phase
        private float[] _w2; // pennant: depthSign | swan: swanPhase
        private int _axW, _axD, _axH;
        private float _hSign;
        private float _elapsed;
        private float _surgeBoost;
        private bool _ready;

        public void Init(GameObject wallVisualRoot)
        {
            if (wallVisualRoot == null) return;
            var mf = wallVisualRoot.GetComponentInChildren<MeshFilter>(true);
            if (mf == null || mf.sharedMesh == null || !mf.sharedMesh.isReadable) return;

            Mesh src = mf.sharedMesh;
            _mesh = UnityEngine.Object.Instantiate(src);
            _mesh.name = src.name + "_LiveAnim";
            _mesh.MarkDynamic();
            mf.sharedMesh = _mesh;

            _baseVerts = _mesh.vertices;
            int count = _baseVerts.Length;
            if (count == 0) return;

            _workVerts = new Vector3[count];
            _zone = new byte[count];
            _w0 = new float[count];
            _w1 = new float[count];
            _w2 = new float[count];

            // Auto-detect width (~8.0m), height (~3.2m), depth (~0.34m) axes from mesh bounds (FBX-axis-agnostic!)
            Bounds b = _mesh.bounds;
            Vector3 sz = b.size;
            _axW = (sz.x >= sz.y && sz.x >= sz.z) ? 0 : ((sz.y >= sz.z) ? 1 : 2);
            _axD = (sz.x <= sz.y && sz.x <= sz.z) ? 0 : ((sz.y <= sz.z) ? 1 : 2);
            _axH = 3 - _axW - _axD;
            _hSign = b.center[_axH] >= 0f ? 1f : -1f;
            float hBase = _hSign > 0f ? b.min[_axH] : b.max[_axH];

            // Map every vertex to its Blender material submesh slot (0=Curtain, 1=Chalk, 2=Origami, 3=Ribbon)
            byte[] vertSub = new byte[count];
            for (int i = 0; i < count; i++) vertSub[i] = 255;
            int subCount = _mesh.subMeshCount;
            for (int sm = 0; sm < subCount; sm++)
            {
                int[] tris = _mesh.GetTriangles(sm);
                for (int t = 0; t < tris.Length; t++)
                {
                    int vi = tris[t];
                    if (vi >= 0 && vi < count && vertSub[vi] == 255)
                        vertSub[vi] = (byte)sm;
                }
            }

            float[] swanXs = { -2.56f, 0.00f, 2.56f };
            for (int i = 0; i < count; i++)
            {
                Vector3 v = _baseVerts[i];
                _workVerts[i] = v;
                float spanX   = v[_axW];
                float depthY  = v[_axD];
                float heightZ = (v[_axH] - hBase) * _hSign;
                byte sm = vertSub[i];

                if (sm == 0)
                {
                    // Lush double water-chalk curtain & cascading rain veils (pinned cleanly at Z=0!)
                    _zone[i] = ZONE_CURTAIN;
                    _w0[i] = Mathf.Clamp01(heightZ / 3.06f);
                    _w1[i] = spanX;
                    _w2[i] = depthY >= 0f ? 1f : -1f;
                }
                else if (sm == 1 && heightZ > 0.10f)
                {
                    // Helical side chalk swirls (ground chalk anchor <= 0.10m stays locked flat on asphalt!)
                    _zone[i] = ZONE_HELIX;
                    _w0[i] = heightZ;
                    _w1[i] = spanX >= 0f ? 1f : -1f;
                    _w2[i] = Mathf.Clamp01((heightZ - 0.10f) / 2.95f);
                }
                else if (sm == 2 && Mathf.Abs(depthY) <= 0.088f && heightZ > 2.74f)
                {
                    // Three crisp white origami swans perched atop the crest (-2.56, 0.00, +2.56)!
                    int bestS = 1;
                    float bestD = 999f;
                    for (int s = 0; s < 3; s++)
                    {
                        float d = Mathf.Abs(spanX - swanXs[s]);
                        if (d < bestD) { bestD = d; bestS = s; }
                    }
                    _zone[i] = ZONE_SWAN;
                    _w0[i] = spanX - swanXs[bestS];
                    _w1[i] = heightZ - 2.968f;
                    _w2[i] = bestS * 2.094f; // 120 deg phase stagger across the 3 crest swans!
                }
                else if ((sm == 2 || sm == 3) && heightZ > 2.25f)
                {
                    // Fiesta banderitas pennants, golden festoon cords & corner tassels!
                    float cordZ = EvalFestoonZ(spanX);
                    float drop01 = Mathf.Clamp01((cordZ - heightZ) / 0.36f);
                    _zone[i] = ZONE_PENNANT;
                    _w0[i] = drop01;
                    _w1[i] = spanX;
                    _w2[i] = depthY >= 0f ? 1f : -1f;
                }
            }

            _surgeBoost = 1.0f;
            Bounds padB = _mesh.bounds;
            padB.Expand(new Vector3(0.30f, 0.30f, 0.30f));
            _mesh.bounds = padB;
            _ready = true;
        }

        public void SetSurgeBoost(float surge01)
        {
            _surgeBoost = Mathf.Clamp01(surge01);
        }

        private static float EvalFestoonZ(float xVal)
        {
            float tSw = ((xVal + 3.85f) / 7.70f) * 3.0f;
            float local = tSw - Mathf.Floor(tSw);
            float sag = 4.0f * local * (1.0f - local);
            return 3.05f - 0.20f * sag;
        }

        private void Update()
        {
            if (!_ready || _mesh == null) return;
            _elapsed += Time.deltaTime;
            float t = _elapsed;
            float surgeAmp = 1.0f + _surgeBoost * 1.35f;
            int count = _baseVerts.Length;

            for (int i = 0; i < count; i++)
            {
                byte z = _zone[i];
                if (z == ZONE_NONE) continue;

                Vector3 v = _baseVerts[i];
                if (z == ZONE_CURTAIN)
                {
                    float h01 = _w0[i];
                    float sx = _w1[i];
                    float sinH = Mathf.Sin(h01 * Mathf.PI);
                    float billow = (Mathf.Sin(t * 3.8f + sx * 1.15f - h01 * 4.4f) * 0.036f +
                                    Mathf.Cos(t * 6.2f - sx * 1.95f + h01 * 3.1f) * 0.014f) * sinH * surgeAmp;
                    float crestRip = Mathf.Sin(t * 4.8f + sx * 1.65f) * 0.032f * h01 * h01;
                    v[_axD] += billow;
                    v[_axH] += crestRip * _hSign;
                }
                else if (z == ZONE_PENNANT)
                {
                    // Traveling Manila-afternoon breeze S-wave fluttering all 15 fiesta banderitas pennants!
                    float drop01 = _w0[i];
                    float sx = _w1[i];
                    float cordSwayD = Mathf.Sin(t * 3.2f + sx * 0.85f) * 0.012f * surgeAmp;
                    float cordBounceH = Mathf.Cos(t * 4.6f + sx * 1.25f) * 0.010f * surgeAmp;

                    float flex = drop01 * Mathf.Sqrt(drop01);
                    float flutterD = (Mathf.Sin(t * 8.2f + sx * 1.55f - drop01 * 2.4f) * 0.072f +
                                      Mathf.Sin(t * 14.2f + sx * 3.10f - drop01 * 3.4f) * 0.024f) * flex * surgeAmp;
                    float flutterLiftH = (Mathf.Abs(flutterD) * 0.32f + _surgeBoost * 0.075f * flex);
                    float flutterLatW  = Mathf.Cos(t * 7.6f + sx * 1.40f - drop01 * 1.8f) * 0.018f * flex;

                    v[_axD] += cordSwayD + flutterD;
                    v[_axH] += (cordBounceH + flutterLiftH) * _hSign;
                    v[_axW] += flutterLatW;
                }
                else if (z == ZONE_SWAN)
                {
                    // Gently bobbing, breeze-rocking & wing-fluttering 3 white origami swans atop the crest!
                    float lx = _w0[i];
                    float lz = _w1[i];
                    float ph = _w2[i];
                    float bobH = Mathf.Sin(t * 3.4f + ph) * 0.042f + _surgeBoost * 0.085f;
                    float rockRad = Mathf.Sin(t * 2.7f + ph * 1.3f) * (6.2f * Mathf.Deg2Rad);
                    float cosR = Mathf.Cos(rockRad);
                    float sinR = Mathf.Sin(rockRad);
                    float rotDx = (lx * cosR - lz * sinR) - lx;
                    float rotDz = (lx * sinR + lz * cosR) - lz;
                    float wingRipD = lz > 0.05f ? Mathf.Sin(t * 7.4f + ph + lx * 10f) * 0.018f * Mathf.Clamp01((lz - 0.05f) / 0.18f) : 0f;

                    v[_axW] += rotDx;
                    v[_axH] += (bobH + rotDz) * _hSign;
                    v[_axD] += wingRipD + Mathf.Sin(t * 2.4f + ph) * 0.012f;
                }
                else if (z == ZONE_HELIX)
                {
                    float hz = _w0[i];
                    float side = _w1[i];
                    float wH = _w2[i];
                    float spiral = Mathf.Sin(t * 6.4f - hz * 3.4f) * 0.022f * wH * surgeAmp;
                    v[_axD] += spiral;
                    v[_axW] += Mathf.Cos(t * 6.4f - hz * 3.4f) * 0.012f * side * wH;
                }

                _workVerts[i] = v;
            }

            _mesh.SetVertices(_workVerts);
        }

        private void OnDestroy()
        {
            if (_mesh != null)
            {
                Destroy(_mesh);
                _mesh = null;
            }
        }
    }

    /// <summary>
    /// Zero-GC Living Origami Animator for SM_Prop_PaperSwanBoat (Bangkang Papel):
    /// Drives authentic Manila rain-gutter water buoyancy bob + steering turn-bank roll + gentle prow wake pitch
    /// while gliding, LIVE accordion-pleated origami wing-flap & turn-lead swan neck, AND an unmistakable
    /// origami paper wing-flare + graceful swan-neck dart forward during the 2.8m stun lunge!
    /// </summary>
    public class PamelaSwanBoatLiveAnim : MonoBehaviour
    {
        private const byte PART_HULL   = 0;
        private const byte PART_WING_L = 1;
        private const byte PART_WING_R = 2;
        private const byte PART_NECK   = 3;
        private const byte PART_RIBBON = 4;
        private const byte PART_TAIL   = 5;

        private Transform _visualPivot;
        private Transform _wakePivot;
        private Mesh _mesh;
        private Vector3[] _baseVerts;
        private Vector3[] _workVerts;
        private byte[] _part;
        private float[] _w0; // primary anatomical weight [0..1]
        private float[] _w1; // secondary span/drop coordinate
        private int _axW, _axL, _axH;
        private float _hSign, _hBase, _lFwdSign;

        private float _animTime;
        private float _wingFlapDeg;
        private float _wingSweepBack;
        private float _neckDartFwd;
        private float _neckPitchRad;
        private float _neckYawRad;
        private float _tailFlareDeg;
        private float _ribbonStream;
        private bool _meshReady;

        public void Init(GameObject boatWrapper, Transform visualPivot, Transform wakePivot)
        {
            _visualPivot = visualPivot;
            _wakePivot = wakePivot;
            if (boatWrapper == null) return;

            var mf = boatWrapper.GetComponentInChildren<MeshFilter>(true);
            if (mf == null || mf.sharedMesh == null || !mf.sharedMesh.isReadable) return;

            Mesh src = mf.sharedMesh;
            _mesh = UnityEngine.Object.Instantiate(src);
            _mesh.name = src.name + "_LiveOrigami";
            _mesh.MarkDynamic();
            mf.sharedMesh = _mesh;

            _baseVerts = _mesh.vertices;
            int count = _baseVerts.Length;
            if (count == 0) return;

            _workVerts = new Vector3[count];
            _part = new byte[count];
            _w0 = new float[count];
            _w1 = new float[count];

            // Auto-detect Length (~0.34m, largest), Height (~0.22m, non-zero center), Width (~0.21m, centered at 0)!
            Bounds b = _mesh.bounds;
            Vector3 sz = b.size;
            _axL = (sz.x >= sz.y && sz.x >= sz.z) ? 0 : ((sz.y >= sz.z) ? 1 : 2);
            int remA = (_axL + 1) % 3;
            int remB = (_axL + 2) % 3;
            if (Mathf.Abs(b.center[remA]) >= Mathf.Abs(b.center[remB]))
            {
                _axH = remA;
                _axW = remB;
            }
            else
            {
                _axH = remB;
                _axW = remA;
            }
            _hSign = b.center[_axH] >= 0f ? 1f : -1f;
            _hBase = _hSign > 0f ? b.min[_axH] : b.max[_axH];

            // Determine forward sign along _axL using swan head/beak vertices (h > 0.175m sits strictly near beak +Y!)
            float sumHighL = 0f;
            int highCount = 0;
            for (int i = 0; i < count; i++)
            {
                float h = (_baseVerts[i][_axH] - _hBase) * _hSign;
                if (h > 0.175f)
                {
                    sumHighL += _baseVerts[i][_axL];
                    highCount++;
                }
            }
            _lFwdSign = (highCount > 0 && sumHighL < 0f) ? -1f : 1f;

            // Identify SwanRibbonAccent (submesh 1) cleanly via triangle indices
            byte[] vertSub = new byte[count];
            for (int sm = 0; sm < _mesh.subMeshCount; sm++)
            {
                int[] tris = _mesh.GetTriangles(sm);
                for (int t = 0; t < tris.Length; t++)
                {
                    int vi = tris[t];
                    if (vi >= 0 && vi < count) vertSub[vi] = (byte)sm;
                }
            }

            // Classify every vertex cleanly into Hull, Left/Right 4-Pleat Origami Wings, Neck/Head/Beak, Ribbon, or Tail-Fan!
            for (int i = 0; i < count; i++)
            {
                Vector3 v = _baseVerts[i];
                _workVerts[i] = v;

                float wCoord = v[_axW];
                float lCoord = v[_axL] * _lFwdSign;
                float hCoord = (v[_axH] - _hBase) * _hSign;

                if (vertSub[i] == 1)
                {
                    _part[i] = PART_RIBBON;
                    // Tail stream weight: 0 at top collar (h>=0.118m), 1 at hanging ribbon tips (h<=0.094m)!
                    _w0[i] = Mathf.Clamp01((0.120f - hCoord) / 0.028f);
                    _w1[i] = Mathf.Clamp01((hCoord - 0.092f) / 0.040f);
                }
                else if (Mathf.Abs(wCoord) > 0.0245f && hCoord > 0.068f && lCoord < 0.068f)
                {
                    _part[i] = wCoord >= 0f ? PART_WING_R : PART_WING_L;
                    _w0[i] = Mathf.Clamp01((Mathf.Abs(wCoord) - 0.0245f) / 0.080f);
                    _w1[i] = Mathf.Clamp01((0.055f - lCoord) / 0.170f); // chord phase along swept wing
                }
                else if (Mathf.Abs(wCoord) <= 0.0245f && hCoord > 0.092f && lCoord > 0.055f)
                {
                    _part[i] = PART_NECK;
                    _w0[i] = Mathf.Clamp01((hCoord - 0.092f) / 0.128f);
                    _w1[i] = Mathf.Clamp01((lCoord - 0.075f) / 0.095f);
                }
                else if (Mathf.Abs(wCoord) <= 0.026f && lCoord < -0.068f && hCoord > 0.066f)
                {
                    _part[i] = PART_TAIL;
                    _w0[i] = Mathf.Clamp01((-0.068f - lCoord) / 0.068f);
                    _w1[i] = wCoord;
                }
                else
                {
                    _part[i] = PART_HULL;
                }
            }

            Bounds padB = _mesh.bounds;
            padB.Expand(new Vector3(0.16f, 0.16f, 0.16f));
            _mesh.bounds = padB;
            _meshReady = true;
        }

        /// <summary>
        /// Drive living Manila rain-gutter glide: buoyancy bob, turn-bank roll, prow wake pitch,
        /// gentle origami paper wing-flap, turn-lead swan neck, and trailing wake ripple pulse!
        /// </summary>
        public void DriveGlide(float dt, float bankDeg, float steerInput, float speedRatio = 1.0f)
        {
            _animTime += dt;
            float t = _animTime;
            float spd = Mathf.Clamp(speedRatio, 0.2f, 1.4f);

            // Compound Manila rain-gutter water buoyancy bob + lively prow wake pitch + responsive turn-bank roll!
            if (_visualPivot != null)
            {
                float heaveY = (Mathf.Sin(t * 7.6f) * 0.022f + Mathf.Sin(t * 13.4f + 0.9f) * 0.007f) * (0.75f + 0.25f * spd);
                float wakePitch = -3.8f * spd + Mathf.Cos(t * 7.6f + 0.55f) * 4.4f + Mathf.Sin(t * 13.4f) * 1.4f;
                float swayYaw = Mathf.Sin(t * 4.4f) * 2.2f;
                _visualPivot.localPosition = new Vector3(0f, heaveY, 0f);
                _visualPivot.localRotation = Quaternion.Euler(wakePitch, swayYaw, bankDeg);
            }

            if (_wakePivot != null && _wakePivot.gameObject.activeSelf)
            {
                float pulseX = 1.0f + 0.09f * Mathf.Sin(t * 11.5f);
                float pulseZ = 1.0f + 0.07f * Mathf.Cos(t * 9.5f);
                _wakePivot.localScale = new Vector3(pulseX, 1.0f, pulseZ);
            }

            // Smooth origami wing-flap, turn-lead neck gaze (looks cleanly INTO turn!), fluttering ribbon tails & buoyant tail-fan!
            float targetFlap = Mathf.Sin(t * 6.2f) * 7.8f + Mathf.Abs(bankDeg) * 0.16f;
            float targetNeckYaw = Mathf.Clamp(-steerInput * 15.0f + bankDeg * 0.45f, -18f, 18f) * Mathf.Deg2Rad;
            float targetNeckPitch = Mathf.Sin(t * 7.6f - 0.8f) * (3.6f * Mathf.Deg2Rad);

            float k = 1f - Mathf.Exp(-14f * dt);
            _wingFlapDeg   = Mathf.Lerp(_wingFlapDeg,   targetFlap, k);
            _wingSweepBack = Mathf.Lerp(_wingSweepBack, 0.004f * spd, k);
            _neckDartFwd   = Mathf.Lerp(_neckDartFwd,   0.006f * Mathf.Sin(t * 7.6f), k);
            _neckPitchRad  = Mathf.Lerp(_neckPitchRad,  targetNeckPitch, k);
            _neckYawRad    = Mathf.Lerp(_neckYawRad,    targetNeckYaw, k);
            _tailFlareDeg  = Mathf.Lerp(_tailFlareDeg,  Mathf.Sin(t * 8.4f) * 5.0f, k);
            _ribbonStream  = Mathf.Lerp(_ribbonStream,  0.009f + 0.005f * Mathf.Sin(t * 15.0f), k);

            ApplyOrigamiDeformation(bankDeg);
        }

        /// <summary>
        /// Drive unmistakable 3-beat 2.8m stun lunge:
        /// Beat 1 (u 0..0.16): Coil dip & rapid origami wing spread!
        /// Beat 2 (u 0.16..0.76): Dramatic origami paper wing-flare (+27 deg lift & sweep) + graceful swan-neck dart forward!
        /// Beat 3 (u 0.76..1.00): Graceful swan-dive into origami splash!
        /// </summary>
        public void DriveLunge(float dt, float u)
        {
            _animTime += dt;
            float t = _animTime;
            float cu = Mathf.Clamp01(u);

            // 3-beat lunge curves!
            float flareCurve;
            float neckDartCurve;
            float leapPitch;
            if (cu < 0.16f)
            {
                float b1 = cu / 0.16f;
                flareCurve = Mathf.Lerp(0.15f, 0.92f, b1 * b1);
                neckDartCurve = -0.22f * Mathf.Sin(b1 * Mathf.PI); // crisp anticipation neck coil!
                leapPitch = Mathf.Lerp(-6f, -26f, b1);
            }
            else if (cu < 0.76f)
            {
                float b2 = (cu - 0.16f) / 0.60f;
                float dartEase = 1f - Mathf.Pow(1f - Mathf.Clamp01(b2 / 0.45f), 3f);
                flareCurve = 1.0f + 0.12f * Mathf.Sin(b2 * Mathf.PI * 2.0f);
                neckDartCurve = Mathf.Lerp(0.10f, 1.00f, dartEase);
                leapPitch = Mathf.Lerp(-26f, 8f, b2);
            }
            else
            {
                float b3 = (cu - 0.76f) / 0.24f;
                flareCurve = Mathf.Lerp(0.95f, 0.42f, b3);
                neckDartCurve = Mathf.Lerp(1.00f, 0.68f, b3);
                leapPitch = Mathf.Lerp(8f, 22f, b3);
            }

            if (_visualPivot != null)
            {
                _visualPivot.localPosition = Vector3.zero;
                _visualPivot.localRotation = Quaternion.Euler(leapPitch, 0f, 0f);
            }

            _wingFlapDeg   = 26.5f * flareCurve + Mathf.Sin(t * 22.0f) * 2.5f;
            _wingSweepBack = 0.026f * flareCurve;
            _neckDartFwd   = 0.064f * neckDartCurve;
            _neckPitchRad  = (20.0f * neckDartCurve) * Mathf.Deg2Rad;
            _neckYawRad    = 0f;
            _tailFlareDeg  = 18.0f * flareCurve;
            _ribbonStream  = 0.028f * Mathf.Max(0.3f, flareCurve) + 0.006f * Mathf.Sin(t * 26.0f);

            ApplyOrigamiDeformation(0f);
        }

        private void ApplyOrigamiDeformation(float bankDeg)
        {
            if (!_meshReady || _mesh == null) return;
            int count = _baseVerts.Length;
            float t = _animTime;
            float bankWingBias = Mathf.Clamp(bankDeg * 0.18f, -5.0f, 5.0f);

            const float wingPivotW = 0.026f;
            const float wingPivotH = 0.077f;
            const float neckPivotL = 0.075f;
            const float neckPivotH = 0.095f;
            const float tailPivotL = -0.072f;
            const float tailPivotH = 0.072f;

            for (int i = 0; i < count; i++)
            {
                byte p = _part[i];
                if (p == PART_HULL) continue;

                Vector3 v = _baseVerts[i];
                float wCoord = v[_axW];
                float lCoord = v[_axL] * _lFwdSign;
                float hCoord = (v[_axH] - _hBase) * _hSign;

                if (p == PART_WING_L || p == PART_WING_R)
                {
                    float sgn = (p == PART_WING_R) ? 1f : -1f;
                    float ws = _w0[i];
                    float chordPh = _w1[i];
                    float ripple = Mathf.Sin(t * 9.5f - ws * 2.2f - chordPh * 1.4f) * 2.2f * ws;
                    float angRad = (_wingFlapDeg + sgn * bankWingBias + ripple) * Mathf.Deg2Rad * Mathf.Pow(ws, 0.85f);

                    float relW = (Mathf.Abs(wCoord) - wingPivotW);
                    float relH = (hCoord - wingPivotH);
                    float ca = Mathf.Cos(angRad);
                    float sa = Mathf.Sin(angRad);

                    float newAbsW = wingPivotW + relW * ca - relH * sa;
                    float newH    = wingPivotH + relW * sa + relH * ca;
                    float newL    = lCoord - _wingSweepBack * ws;

                    v[_axW] = sgn * newAbsW;
                    v[_axH] = _hBase + newH * _hSign;
                    v[_axL] = newL * _lFwdSign;
                }
                else if (p == PART_NECK)
                {
                    float wn = _w0[i];
                    float relL = lCoord - neckPivotL;
                    float relH = hCoord - neckPivotH;

                    // Forward strike pitch + smooth turn-lead yaw + graceful forward dart extension!
                    float pRad = _neckPitchRad * (0.45f + 0.55f * wn);
                    float cp = Mathf.Cos(pRad);
                    float sp = Mathf.Sin(pRad);
                    float pL = relL * cp + relH * sp;
                    float pH = -relL * sp + relH * cp;

                    float yRad = _neckYawRad * wn;
                    float cy = Mathf.Cos(yRad);
                    float sy = Mathf.Sin(yRad);
                    float newW = wCoord * cy + pL * sy;
                    float newL = neckPivotL + (-wCoord * sy + pL * cy) + _neckDartFwd * Mathf.Pow(wn, 1.05f);
                    float newH = neckPivotH + pH - _neckDartFwd * 0.16f * wn;

                    v[_axW] = newW;
                    v[_axL] = newL * _lFwdSign;
                    v[_axH] = _hBase + newH * _hSign;
                }
                else if (p == PART_RIBBON)
                {
                    float tailW = _w0[i];
                    float collarW = _w1[i];
                    float flutterW = Mathf.Sin(t * 17.5f + wCoord * 40f) * 0.005f * tailW;
                    float newL = lCoord + _neckDartFwd * 0.28f * collarW - _ribbonStream * tailW;
                    float newH = hCoord + _ribbonStream * 0.35f * tailW;
                    v[_axW] = wCoord + flutterW;
                    v[_axL] = newL * _lFwdSign;
                    v[_axH] = _hBase + newH * _hSign;
                }
                else if (p == PART_TAIL)
                {
                    float wt = _w0[i];
                    float angRad = (_tailFlareDeg * wt) * Mathf.Deg2Rad;
                    float relL = lCoord - tailPivotL;
                    float relH = hCoord - tailPivotH;
                    float ct = Mathf.Cos(angRad);
                    float st = Mathf.Sin(angRad);
                    float newL = tailPivotL + relL * ct + relH * st;
                    float newH = tailPivotH - relL * st + relH * ct;
                    v[_axL] = newL * _lFwdSign;
                    v[_axH] = _hBase + newH * _hSign;
                }

                _workVerts[i] = v;
            }

            _mesh.SetVertices(_workVerts);
        }

        private void OnDestroy()
        {
            if (_mesh != null)
            {
                Destroy(_mesh);
                _mesh = null;
            }
        }
    }

    /// <summary>
    /// Skill 2 Line Guard Ambush (Patintero) Runner (V2 Upgraded):
    /// - Armed Phase: shows subtle grounded 8.0m SM_FX_Pamela_PatinteroTrapLine waiting for any enemy BlendTargetBot
    ///   to cross (tracking signed side per bot OR proximity <= 0.75m along the 8.0m segment).
    /// - Triggered Phase: fires Beat-1 ground anticipation flash + spray along the 8.0m line, erupts solid 8.0m x 3.2m
    ///   SM_FX_Pamela_PatinteroWall BEHIND the crossing enemy in a dramatic upward-cascading water-chalk surge with
    ///   live breeze-fluttering fiesta banderitas & gently bobbing 3 white origami swans (PamelaPatinteroWallLiveAnim!),
    ///   erecting a Layer 8 BoxCollider lasting 5.0s before ALL 4 materials evaporate harmoniously together!
    /// </summary>
    public class PamelaPatinteroTrapRunner : MonoBehaviour
    {
        private const float HALF_WIDTH = 4.05f;
        private const float PROX_TRIGGER_DIST = 0.75f;
        private const float WALL_RISE_DURATION = 0.25f;
        private const float WALL_STAND_DURATION = 5.00f;
        private const float WALL_FADE_TAIL = 0.42f;
        private const float ARM_GRACE_SEC = 0.16f;

        private enum TrapState { Armed, WallActive, Done }
        private TrapState _state = TrapState.Armed;

        private Vector3 _linePos;
        private float _yawDeg;
        private int _envMask;
        private Vector3 _lineRight;
        private Vector3 _lineNormal;
        private float _armedElapsed;

        private GameObject _lineMeshGo;
        private Material _matLineChalk;
        private Material _matLineMist;

        private GameObject _wallRootGo;
        private Transform _wallVisualTr;
        private PamelaPatinteroWallLiveAnim _wallLiveAnim;
        private BoxCollider _wallCollider;
        private Material _matWallCurtain;
        private Material _matWallChalk;
        private Material _matWallOrigami;
        private Material _matWallRibbon;
        private Light _wallLight;
        private float _wallElapsed;
        private bool _evapSfxPlayed;

        private readonly List<BlendTargetBot> _botBuf = new List<BlendTargetBot>(16);
        private readonly Dictionary<BlendTargetBot, float> _prevSignedPerp = new Dictionary<BlendTargetBot, float>(12);
        private readonly Dictionary<BlendTargetBot, Vector3> _prevBotPos = new Dictionary<BlendTargetBot, Vector3>(12);

        public bool IsArmed => _state == TrapState.Armed;
        public bool IsWallActive => _state == TrapState.WallActive;
        public float WallRemaining => _state == TrapState.WallActive ? Mathf.Max(0f, WALL_STAND_DURATION - _wallElapsed) : 0f;

        public void Init(
            Vector3 linePos, float yawDeg, int envMask,
            GameObject lineMeshGo, Material matLineChalk, Material matLineMist)
        {
            _linePos = linePos;
            _yawDeg = yawDeg;
            _envMask = envMask;
            Quaternion rot = Quaternion.Euler(0f, yawDeg, 0f);
            _lineRight = rot * Vector3.right;
            _lineNormal = rot * Vector3.forward;

            _lineMeshGo = lineMeshGo;
            _matLineChalk = matLineChalk;
            _matLineMist = matLineMist;
            _armedElapsed = 0f;

            // Seed initial signed sides for bots already in the scene so clean crossings detect accurately!
            PamelaVFXFactory.CollectActiveBots(_botBuf);
            for (int i = 0; i < _botBuf.Count; i++)
            {
                var b = _botBuf[i];
                if (b == null || !b.IsAlive) continue;
                Vector3 d = b.transform.position - _linePos;
                _prevSignedPerp[b] = Vector3.Dot(d, _lineNormal);
                _prevBotPos[b] = b.transform.position;
            }
        }

        public void DisarmQuietly()
        {
            if (_state != TrapState.Armed) return;
            _state = TrapState.Done;
            Destroy(gameObject);
        }

        private void Update()
        {
            float dt = Time.deltaTime;
            if (_state == TrapState.Armed)
            {
                TickArmed(dt);
            }
            else if (_state == TrapState.WallActive)
            {
                TickWallActive(dt);
            }
        }

        private void TickArmed(float dt)
        {
            _armedElapsed += dt;

            // Gentle breathing sidewalk chalk glow while waiting for an ambush!
            float pulse = 0.84f + 0.16f * Mathf.Sin(_armedElapsed * 4.2f);
            if (_matLineChalk != null && _matLineChalk.HasProperty("_Alpha"))
                _matLineChalk.SetFloat("_Alpha", 0.88f * pulse);
            if (_matLineMist != null && _matLineMist.HasProperty("_Alpha"))
                _matLineMist.SetFloat("_Alpha", 0.52f * pulse);

            PamelaVFXFactory.CollectActiveBots(_botBuf);
            for (int i = 0; i < _botBuf.Count; i++)
            {
                var bot = _botBuf[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;

                Vector3 bPos = bot.transform.position;
                Vector3 d = bPos - _linePos;
                float along = Vector3.Dot(d, _lineRight);
                float signedPerp = Vector3.Dot(d, _lineNormal);

                bool hasPrev = _prevSignedPerp.TryGetValue(bot, out float prevSide);
                _prevBotPos.TryGetValue(bot, out Vector3 prevPos);

                bool validY = Mathf.Abs(d.y) <= 2.2f;
                bool inSpan = Mathf.Abs(along) <= HALF_WIDTH;

                bool triggered = false;
                float wallPerpOffset = 0f;

                if (_armedElapsed >= ARM_GRACE_SEC && validY && inSpan)
                {
                    // Case 1: Clean crossing across the 8.0m Patintero line segment!
                    bool crossed = hasPrev &&
                                   Mathf.Abs(prevSide) <= 2.6f && Mathf.Abs(signedPerp) <= 2.6f &&
                                   ((prevSide < -0.02f && signedPerp >= -0.02f) ||
                                    (prevSide >  0.02f && signedPerp <=  0.02f));
                    if (crossed)
                    {
                        triggered = true;
                        // Erect wall cleanly BEHIND the crossing enemy (on the side they just came from)!
                        float behindSign = prevSide >= 0f ? 1f : -1f;
                        wallPerpOffset = behindSign * 0.65f;
                    }
                    else if (Mathf.Abs(signedPerp) <= PROX_TRIGGER_DIST)
                    {
                        // Case 2: Enemy stepped directly onto / stands within 0.75m of the Patintero trap line!
                        triggered = true;
                        Vector3 moveDelta = hasPrev ? (bPos - prevPos) : Vector3.zero;
                        float moveAlongNormal = Vector3.Dot(moveDelta, _lineNormal);
                        if (Mathf.Abs(moveAlongNormal) > 0.004f)
                        {
                            float moveSign = moveAlongNormal >= 0f ? 1f : -1f;
                            wallPerpOffset = Mathf.Clamp(signedPerp - moveSign * 0.72f, -1.15f, 1.15f);
                        }
                        else if (Mathf.Abs(signedPerp) > 0.38f)
                        {
                            // Stationary near the line -> erect right on the chalk line!
                            wallPerpOffset = 0f;
                        }
                        else
                        {
                            // Standing dead-center on the line -> erect cleanly behind their facing direction!
                            float backSign = Vector3.Dot(-bot.transform.forward, _lineNormal) >= 0f ? 1f : -1f;
                            wallPerpOffset = backSign * 0.62f;
                        }
                    }
                }

                _prevSignedPerp[bot] = signedPerp;
                _prevBotPos[bot] = bPos;

                if (triggered)
                {
                    TriggerAmbushWall(wallPerpOffset);
                    return;
                }
            }
        }

        private void TriggerAmbushWall(float wallPerpOffset)
        {
            _state = TrapState.WallActive;
            _wallElapsed = 0f;
            _evapSfxPlayed = false;

            if (_lineMeshGo != null)
            {
                Destroy(_lineMeshGo);
                _lineMeshGo = null;
            }

            Vector3 wallWorldPos = _linePos + _lineNormal * wallPerpOffset;
            if (Physics.Raycast(wallWorldPos + Vector3.up * 2.4f, Vector3.down, out RaycastHit gHit, 6.0f, _envMask, QueryTriggerInteraction.Ignore))
                wallWorldPos.y = gHit.point.y;
            else
                wallWorldPos.y = _linePos.y;

            // Beat-1 Crisp Anticipation Flash + Sparkling 8.0m Water-Chalk Spray!
            PamelaVFXFactory.SpawnPatinteroAnticipationBurst(wallWorldPos, _yawDeg);

            _wallRootGo = new GameObject("BARRIER_Pamela_PatinteroWall_Solid");
            _wallRootGo.transform.SetParent(transform, false);
            _wallRootGo.transform.SetPositionAndRotation(wallWorldPos, Quaternion.Euler(0f, _yawDeg, 0f));
            _wallRootGo.layer = 8; // Environment — physically blocks movement, camera, LoS, and Tirador shots!

            _wallCollider = _wallRootGo.AddComponent<BoxCollider>();
            _wallCollider.center = new Vector3(0f, PamelaVFXFactory.PATINTERO_WALL_HEIGHT * 0.5f, 0f); // (0, 1.6, 0)
            _wallCollider.size   = new Vector3(PamelaVFXFactory.PATINTERO_WALL_WIDTH, PamelaVFXFactory.PATINTERO_WALL_HEIGHT, PamelaVFXFactory.PATINTERO_WALL_DEPTH); // (8.0, 3.2, 0.38)

            var wallVisual = PamelaVFXFactory.BuildPatinteroWallVisual(
                _wallRootGo.transform,
                out _matWallCurtain,
                out _matWallChalk,
                out _matWallOrigami,
                out _matWallRibbon);
            foreach (var tr in wallVisual.GetComponentsInChildren<Transform>(true))
                tr.gameObject.layer = 8;

            // Attach Zero-GC Living Fiesta Banderitas + Bobbing 3 Origami Swans + Billowing Curtain animator!
            _wallLiveAnim = wallVisual.AddComponent<PamelaPatinteroWallLiveAnim>();
            _wallLiveAnim.Init(wallVisual);

            _wallVisualTr = wallVisual.transform;
            _wallVisualTr.localScale = new Vector3(1.0f, 0.06f, 1.0f);

            var lGo = new GameObject("LGT_Pamela_PatinteroWall");
            lGo.transform.SetParent(_wallRootGo.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 1.65f, 0f);
            _wallLight = lGo.AddComponent<Light>();
            _wallLight.type = LightType.Point;
            _wallLight.color = PamelaVFXFactory.ColChalkAqua;
            _wallLight.range = 8.8f;
            _wallLight.intensity = 5.4f;

            PamelaAudioSynth.PlayPatinteroWallSurge(wallWorldPos + Vector3.up * 1.4f);
            PlaytestHitmarker.Trigger(PamelaVFXFactory.ColChalkAqua, false);
            PamelaVFXFactory.ShowToast("PATINTERO AMBUSH TRIGGERED! BARRIER UP (5s)!", 2.5f);
        }

        private void TickWallActive(float dt)
        {
            _wallElapsed += dt;
            float remaining = WALL_STAND_DURATION - _wallElapsed;
            if (remaining <= 0f)
            {
                _state = TrapState.Done;
                Destroy(gameObject);
                return;
            }

            // Beat 2: Fast 0.25s upward cascading water-chalk surge with crisp elastic crest!
            float riseU = Mathf.Clamp01(_wallElapsed / WALL_RISE_DURATION);
            float riseEase = 1f - Mathf.Pow(1f - riseU, 3f);
            float overshoot = Mathf.Sin(riseU * Mathf.PI) * 0.062f;
            float yScale = Mathf.Lerp(0.06f, 1.0f, riseEase) + overshoot;

            // Updraft surge decays smoothly over first 0.55s, blasting fiesta banderitas & scrolling caustics fast!
            float surge01 = 1f - Mathf.SmoothStep(0.0f, 0.55f, _wallElapsed);
            if (_wallLiveAnim != null)
                _wallLiveAnim.SetSurgeBoost(surge01);

            // Beat 3: Graceful harmonious chalk-mist evaporation across ALL 4 wall materials in final 0.42s!
            float fade01 = Mathf.Clamp01(remaining / WALL_FADE_TAIL);
            if (fade01 < 0.99f && !_evapSfxPlayed)
            {
                _evapSfxPlayed = true;
                if (_wallRootGo != null)
                    PamelaAudioSynth.PlayPatinteroWallEvaporate(_wallRootGo.transform.position + Vector3.up * 1.4f);
            }

            if (_wallCollider != null && remaining < 0.14f)
                _wallCollider.enabled = false;

            if (_wallVisualTr != null)
            {
                float breath = 1f + 0.012f * Mathf.Sin(_wallElapsed * 5.2f);
                float evapShrinkY = Mathf.Lerp(0.74f, 1.0f, fade01);
                _wallVisualTr.localScale = new Vector3(1.0f, yScale * breath * evapShrinkY, Mathf.Lerp(0.45f, 1.0f, fade01));
            }

            if (_matWallCurtain != null)
            {
                if (_matWallCurtain.HasProperty("_Alpha"))
                    _matWallCurtain.SetFloat("_Alpha", 0.94f * fade01);
                if (_matWallCurtain.HasProperty("_ScrollV"))
                    _matWallCurtain.SetFloat("_ScrollV", Mathf.Lerp(-0.42f, -1.85f, surge01));
                if (_matWallCurtain.HasProperty("_RimIntensity"))
                    _matWallCurtain.SetFloat("_RimIntensity", Mathf.Lerp(1.50f, 2.20f, surge01));
                if (fade01 < 0.95f && _matWallCurtain.HasProperty("_ZWrite"))
                    _matWallCurtain.SetFloat("_ZWrite", 0f);
            }
            if (_matWallChalk != null && _matWallChalk.HasProperty("_Alpha"))
                _matWallChalk.SetFloat("_Alpha", 0.98f * fade01);
            if (_matWallOrigami != null)
            {
                if (_matWallOrigami.HasProperty("_Alpha")) _matWallOrigami.SetFloat("_Alpha", fade01);
                if (fade01 < 0.95f && _matWallOrigami.HasProperty("_ZWrite")) _matWallOrigami.SetFloat("_ZWrite", 0f);
            }
            if (_matWallRibbon != null)
            {
                if (_matWallRibbon.HasProperty("_Alpha")) _matWallRibbon.SetFloat("_Alpha", fade01);
                if (fade01 < 0.95f && _matWallRibbon.HasProperty("_ZWrite")) _matWallRibbon.SetFloat("_ZWrite", 0f);
            }
            if (_wallLight != null)
            {
                float surgeBoost = Mathf.Lerp(2.3f, 5.4f, surge01);
                _wallLight.intensity = surgeBoost * fade01;
            }
        }

        private void OnDestroy()
        {
            if (_matLineChalk != null) Destroy(_matLineChalk);
            if (_matLineMist != null) Destroy(_matLineMist);
            if (_matWallCurtain != null) Destroy(_matWallCurtain);
            if (_matWallChalk != null) Destroy(_matWallChalk);
            if (_matWallOrigami != null) Destroy(_matWallOrigami);
            if (_matWallRibbon != null) Destroy(_matWallRibbon);
        }
    }

    /// <summary>
    /// Expanding water-chalk burst + playful scattering glass/droplet arc runner
    /// (used for Marble Spill slip sparkles, Patintero anticipation flash, boat touchdown & lunge splash!).
    /// </summary>
    public class PamelaSplashPopRunner : MonoBehaviour
    {
        private Transform _ringTr;
        private Material[] _mats;
        private float[] _baseAlphas;
        private Light _light;
        private Transform[] _scatterPieces;
        private Vector3[] _scatterDirs;
        private Vector3[] _scatterStarts;
        private float _startScale = 0.2f;
        private float _endScale = 1.0f;
        private float _duration = 0.50f;
        private bool _spinRing = true;
        private float _elapsed;

        public void Init(
            Transform ringTr, Material[] mats, Light light,
            Transform[] scatterPieces, Vector3[] scatterDirs,
            float startScale, float endScale, float duration,
            bool spinRing = true)
        {
            _ringTr = ringTr;
            _mats = mats;
            _light = light;
            _scatterPieces = scatterPieces;
            _scatterDirs = scatterDirs;
            _startScale = startScale;
            _endScale = endScale;
            _duration = Mathf.Max(0.18f, duration);
            _spinRing = spinRing;

            if (_mats != null)
            {
                _baseAlphas = new float[_mats.Length];
                for (int i = 0; i < _mats.Length; i++)
                    _baseAlphas[i] = (_mats[i] != null && _mats[i].HasProperty("_Alpha"))
                        ? _mats[i].GetFloat("_Alpha") : 0.92f;
            }
            if (_scatterPieces != null)
            {
                _scatterStarts = new Vector3[_scatterPieces.Length];
                for (int i = 0; i < _scatterPieces.Length; i++)
                    if (_scatterPieces[i] != null) _scatterStarts[i] = _scatterPieces[i].localPosition;
            }
            if (_ringTr != null)
                _ringTr.localScale = new Vector3(_startScale, 1f, _startScale);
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

            float pop = 1f - Mathf.Pow(1f - Mathf.Clamp01(u / 0.35f), 3f);
            float fade = 1f - Mathf.SmoothStep(0.32f, 1.0f, u);

            if (_ringTr != null)
            {
                float xz = Mathf.Lerp(_startScale, _endScale, pop);
                _ringTr.localScale = new Vector3(xz, 1f, xz);
                if (_spinRing)
                    _ringTr.Rotate(0f, 190f * dt, 0f, Space.Self);
            }

            if (_scatterPieces != null && _scatterDirs != null && _scatterStarts != null)
            {
                for (int i = 0; i < _scatterPieces.Length; i++)
                {
                    var tr = _scatterPieces[i];
                    if (tr == null) continue;
                    Vector3 v0 = _scatterDirs[i];
                    float t = _elapsed;
                    Vector3 p = _scatterStarts[i] + new Vector3(v0.x * t, v0.y * t - 4.9f * t * t, v0.z * t);
                    if (p.y < 0.02f) p.y = 0.02f;
                    tr.localPosition = p;
                    tr.Rotate(420f * dt, 580f * dt, 240f * dt, Space.Self);
                    tr.localScale = Vector3.one * Mathf.Lerp(0.15f, 1.15f, fade);
                }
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
                _light.intensity = 4.2f * Mathf.Exp(-u * 6.5f);
        }

        private void OnDestroy()
        {
            if (_mats == null) return;
            for (int i = 0; i < _mats.Length; i++)
                if (_mats[i] != null) Destroy(_mats[i]);
        }
    }

    public class PamelaPreviewRingHandle : MonoBehaviour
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

    public class PamelaPatinteroGhostHandle : MonoBehaviour
    {
        private Transform _wallPreviewTr;
        private Material[] _mats;

        public void Init(Transform wallPreviewTr, Material[] mats)
        {
            _wallPreviewTr = wallPreviewTr;
            _mats = mats;
        }

        private void Update()
        {
            if (_wallPreviewTr != null)
            {
                float breath = 0.34f + 0.04f * Mathf.Sin(Time.time * 4.5f);
                _wallPreviewTr.localScale = new Vector3(1.0f, breath, 0.85f);
            }
        }

        private void OnDestroy()
        {
            if (_mats == null) return;
            for (int i = 0; i < _mats.Length; i++)
                if (_mats[i] != null) Destroy(_mats[i]);
        }
    }

    public class PamelaOwnedMaterialsCleanup : MonoBehaviour
    {
        private Material[] _mats;
        public void Init(Material[] mats) => _mats = mats;
        private void OnDestroy()
        {
            if (_mats == null) return;
            for (int i = 0; i < _mats.Length; i++)
                if (_mats[i] != null) Destroy(_mats[i]);
        }
    }

    // =========================================================================
    // 100% PROCEDURAL FILIPINO HOLENS, PATINTERO & BANGKANG PAPEL AUDIO SYNTH
    // =========================================================================

    public static class PamelaAudioSynth
    {
        private const int SR = 22050;
        private static AudioClip _clipHolensEquip;
        private static AudioClip _clipHolensSpillCast;
        private static AudioClip _clipHolensClatterField;
        private static AudioClip _clipHolensSlipTrip;
        private static AudioClip _clipChalkEquip;
        private static AudioClip _clipChalkRotateTick;
        private static AudioClip _clipChalkDrawLine;
        private static AudioClip _clipPatinteroWallSurge;
        private static AudioClip _clipPatinteroWallEvap;
        private static AudioClip _clipBoatEquip;
        private static AudioClip _clipBoatLaunch;
        private static AudioClip _clipBoatWaterGlideLoop;
        private static AudioClip _clipBoatLungeChirp;
        private static AudioClip _clipBoatStunSplash;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetClips()
        {
            _clipHolensEquip = _clipHolensSpillCast = _clipHolensClatterField = _clipHolensSlipTrip = null;
            _clipChalkEquip = _clipChalkRotateTick = _clipChalkDrawLine = _clipPatinteroWallSurge = _clipPatinteroWallEvap = null;
            _clipBoatEquip = _clipBoatLaunch = _clipBoatWaterGlideLoop = _clipBoatLungeChirp = _clipBoatStunSplash = null;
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

        private static float GlassClink(float dt, float f0, float decay)
        {
            if (dt < 0f) return 0f;
            float env = Mathf.Exp(-dt * decay) * Mathf.Clamp01(dt / 0.002f);
            return (Mathf.Sin(dt * 2f * Mathf.PI * f0) * 0.44f +
                    Mathf.Sin(dt * 2f * Mathf.PI * (f0 * 1.52f)) * 0.28f +
                    Mathf.Sin(dt * 2f * Mathf.PI * (f0 * 2.31f)) * 0.16f) * env;
        }

        /// <summary>
        /// Sparkling glass marble clink-rattle in Pamela's palm!
        /// </summary>
        public static void PlayHolensEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipHolensEquip == null)
            {
                float[] ts = { 0.00f, 0.055f, 0.115f, 0.165f, 0.235f };
                float[] fs = { 2180f, 2640f, 1980f, 2920f, 2420f };
                _clipHolensEquip = MakeClip("PamelaHolensEquip", 0.38f, t =>
                {
                    float acc = 0f;
                    for (int k = 0; k < ts.Length; k++)
                        acc += GlassClink(t - ts[k], fs[k], 38f) * 0.42f;
                    return acc;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipHolensEquip, 0.84f);
        }

        /// <summary>
        /// Crisp underhand holens spill swoosh + trailing glass rattle!
        /// </summary>
        public static void PlayHolensSpillCast(AudioSource src)
        {
            if (src == null) return;
            if (_clipHolensSpillCast == null)
            {
                _clipHolensSpillCast = MakeClip("PamelaHolensSpillCast", 0.34f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.28f);
                    float env = Mathf.Sin(u * Mathf.PI);
                    float whoosh = (PseudoNoise(t) * 0.26f + Mathf.Sin(t * 2f * Mathf.PI * Mathf.Lerp(320f, 760f, u)) * 0.22f) * env;
                    float clinks = GlassClink(t - 0.04f, 2520f, 42f) * 0.36f + GlassClink(t - 0.11f, 3040f, 45f) * 0.32f;
                    return whoosh + clinks;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipHolensSpillCast, 0.86f);
        }

        /// <summary>
        /// Scattered glass marble bounce clatter cascading across Manila concrete pavement!
        /// </summary>
        public static void PlayHolensClatterField(Vector3 pos)
        {
            if (_clipHolensClatterField == null)
            {
                float[] ts = { 0.00f, 0.032f, 0.068f, 0.105f, 0.148f, 0.195f, 0.255f, 0.320f, 0.395f, 0.470f };
                float[] fs = { 2150f, 2740f, 1890f, 3120f, 2410f, 2880f, 2060f, 3260f, 2580f, 2240f };
                float[] ws = { 0.56f, 0.52f, 0.48f, 0.44f, 0.40f, 0.35f, 0.30f, 0.26f, 0.22f, 0.18f };
                _clipHolensClatterField = MakeClip("PamelaHolensClatterField", 0.62f, t =>
                {
                    float acc = 0f;
                    for (int k = 0; k < ts.Length; k++)
                        acc += GlassClink(t - ts[k], fs[k], 32f + k * 2f) * ws[k];
                    float grit = PseudoNoise(t) * Mathf.Exp(-t * 14f) * 0.14f;
                    return acc + grit;
                });
            }
            AudioSource.PlayClipAtPoint(_clipHolensClatterField, pos, 0.96f);
        }

        /// <summary>
        /// Playful glassy marble scatter-slip + brief cartoon-crisp stumble ping!
        /// </summary>
        public static void PlayHolensSlipTrip(Vector3 pos)
        {
            if (_clipHolensSlipTrip == null)
            {
                _clipHolensSlipTrip = MakeClip("PamelaHolensSlipTrip", 0.42f, t =>
                {
                    // Rapid rising-falling slip slide + 3 glass marble kicks!
                    float u = Mathf.Clamp01(t / 0.26f);
                    float slideFreq = 420f + 560f * Mathf.Sin(u * Mathf.PI);
                    float slide = Mathf.Sin(t * 2f * Mathf.PI * slideFreq) * Mathf.Sin(u * Mathf.PI) * 0.30f;
                    float clinks = GlassClink(t - 0.01f, 2480f, 36f) * 0.44f
                                 + GlassClink(t - 0.07f, 2960f, 38f) * 0.38f
                                 + GlassClink(t - 0.15f, 2120f, 34f) * 0.32f;
                    return slide + clinks;
                });
            }
            AudioSource.PlayClipAtPoint(_clipHolensSlipTrip, pos, 0.94f);
        }

        /// <summary>
        /// Crisp dry chalk-stick tap & finger ready click!
        /// </summary>
        public static void PlayChalkEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipChalkEquip == null)
            {
                _clipChalkEquip = MakeClip("PamelaChalkEquip", 0.24f, t =>
                {
                    float tap = (Mathf.Sin(t * 2f * Mathf.PI * 1240f) * 0.32f + PseudoNoise(t) * 0.28f) * Mathf.Exp(-t * 48f);
                    float grit = PseudoNoise(t) * Mathf.Sin(Mathf.Clamp01((t - 0.05f) / 0.14f) * Mathf.PI) * 0.18f;
                    return tap + (t >= 0.05f ? grit : 0f);
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipChalkEquip, 0.80f);
        }

        /// <summary>
        /// Clean tactile orientation tick when rotating Patintero Perpendicular <-> Parallel!
        /// </summary>
        public static void PlayChalkRotateTick(AudioSource src)
        {
            if (src == null) return;
            if (_clipChalkRotateTick == null)
            {
                _clipChalkRotateTick = MakeClip("PamelaChalkRotateTick", 0.14f, t =>
                {
                    return (Mathf.Sin(t * 2f * Mathf.PI * 1080f) * 0.34f +
                            Mathf.Sin(t * 2f * Mathf.PI * 1620f) * 0.20f) * Mathf.Exp(-t * 36f);
                });
            }
            src.pitch = 1.06f;
            src.PlayOneShot(_clipChalkRotateTick, 0.72f);
        }

        /// <summary>
        /// Authentic gritty sidewalk chalk scraping sweep across 8.0m of concrete!
        /// </summary>
        public static void PlayChalkDrawLine(AudioSource src)
        {
            if (src == null) return;
            if (_clipChalkDrawLine == null)
            {
                _clipChalkDrawLine = MakeClip("PamelaChalkDrawLine", 0.56f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.52f);
                    float env = Mathf.Sin(u * Mathf.PI) * (0.72f + 0.28f * Mathf.Sin(t * 2f * Mathf.PI * 24f));
                    // Granular concrete chalk scrape + subtle high harmonic squeak
                    float scrape = PseudoNoise(t) * 0.36f * env;
                    float squeak = Mathf.Sin(t * 2f * Mathf.PI * Mathf.Lerp(1480f, 1920f, u)) * 0.14f * env;
                    // Crisp chalk-armed chime at the end of the stroke!
                    float tau = t - 0.38f;
                    float chime = tau >= 0f
                        ? (Mathf.Sin(tau * 2f * Mathf.PI * 880f) * 0.26f + Mathf.Sin(tau * 2f * Mathf.PI * 1318.5f) * 0.18f) * Mathf.Exp(-tau * 16f)
                        : 0f;
                    return scrape + squeak + chime;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipChalkDrawLine, 0.90f);
        }

        /// <summary>
        /// Dramatic water-curtain surge WHOOSH-SPLASH! when Patintero ambush barrier erupts!
        /// </summary>
        public static void PlayPatinteroWallSurge(Vector3 pos)
        {
            if (_clipPatinteroWallSurge == null)
            {
                _clipPatinteroWallSurge = MakeClip("PamelaPatinteroWallSurge", 0.72f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.72f);
                    // Rising water-curtain surge WHOOSH!
                    float surgeEnv = Mathf.Clamp01(t / 0.06f) * Mathf.Exp(-t * 4.2f);
                    float fLow = Mathf.Lerp(110f, 440f, Mathf.Clamp01(t / 0.22f));
                    float whoosh = (PseudoNoise(t) * 0.52f + Mathf.Sin(t * 2f * Mathf.PI * fLow) * 0.34f) * surgeEnv;
                    // Sparkling aqua-chalk crest splash chime!
                    float splash = GlassClink(t - 0.08f, 1180f, 14f) * 0.34f + GlassClink(t - 0.15f, 1560f, 16f) * 0.28f;
                    float mistTail = PseudoNoise(t) * (1f - u) * Mathf.Clamp01(t / 0.18f) * 0.18f;
                    return whoosh + splash + mistTail;
                });
            }
            AudioSource.PlayClipAtPoint(_clipPatinteroWallSurge, pos, 1.00f);
        }

        /// <summary>
        /// Soft misty chalk shimmer as the 5.0s Patintero barrier evaporates cleanly!
        /// </summary>
        public static void PlayPatinteroWallEvaporate(Vector3 pos)
        {
            if (_clipPatinteroWallEvap == null)
            {
                _clipPatinteroWallEvap = MakeClip("PamelaPatinteroWallEvap", 0.48f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.48f);
                    float env = Mathf.Sin(u * Mathf.PI) * (1f - u * 0.45f);
                    float mist = PseudoNoise(t) * 0.26f * env;
                    float tone = Mathf.Sin(t * 2f * Mathf.PI * Mathf.Lerp(920f, 520f, u)) * 0.18f * env;
                    return mist + tone;
                });
            }
            AudioSource.PlayClipAtPoint(_clipPatinteroWallEvap, pos, 0.84f);
        }

        /// <summary>
        /// Crisp origami paper-fold rustle when equipping Bangkang Papel!
        /// </summary>
        public static void PlayBoatEquip(AudioSource src)
        {
            if (src == null) return;
            if (_clipBoatEquip == null)
            {
                _clipBoatEquip = MakeClip("PamelaBoatEquip", 0.36f, t =>
                {
                    float fold1 = PseudoNoise(t) * Mathf.Sin(Mathf.Clamp01(t / 0.15f) * Mathf.PI) * 0.30f;
                    float fold2 = t >= 0.14f ? PseudoNoise(t) * Mathf.Sin(Mathf.Clamp01((t - 0.14f) / 0.18f) * Mathf.PI) * 0.26f : 0f;
                    float crease = Mathf.Sin(t * 2f * Mathf.PI * 740f) * Mathf.Exp(-Mathf.Abs(t - 0.16f) * 42f) * 0.22f;
                    return fold1 + fold2 + crease;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipBoatEquip, 0.84f);
        }

        /// <summary>
        /// Lively paper-swan launch flutter + crisp rain-gutter splashdown!
        /// </summary>
        public static void PlayBoatLaunch(AudioSource src)
        {
            if (src == null) return;
            if (_clipBoatLaunch == null)
            {
                _clipBoatLaunch = MakeClip("PamelaBoatLaunch", 0.46f, t =>
                {
                    float rustle = PseudoNoise(t) * Mathf.Exp(-t * 14f) * 0.30f;
                    float tau = t - 0.12f;
                    float splash = tau >= 0f
                        ? (PseudoNoise(t) * 0.38f + Mathf.Sin(tau * 2f * Mathf.PI * Mathf.Lerp(420f, 920f, Mathf.Clamp01(tau / 0.18f))) * 0.28f) * Mathf.Exp(-tau * 10f)
                        : 0f;
                    return rustle + splash;
                });
            }
            src.pitch = 1.0f;
            src.PlayOneShot(_clipBoatLaunch, 0.90f);
        }

        /// <summary>
        /// Gentle seamless looping rain-gutter water ripple glide for Bangkang Papel!
        /// </summary>
        public static AudioClip GetBoatWaterGlideLoopClip()
        {
            if (_clipBoatWaterGlideLoop == null)
            {
                // Exact integer cycle counts over 1.00s for 100% click-free seamless looping!
                _clipBoatWaterGlideLoop = MakeClip("PamelaBoatWaterGlideLoop", 1.0f, t =>
                {
                    float wave = 0.72f + 0.28f * Mathf.Sin(t * 2f * Mathf.PI * 4f);
                    float lap1 = Mathf.Sin(t * 2f * Mathf.PI * 310f + Mathf.Sin(t * 2f * Mathf.PI * 7f) * 2.2f) * 0.12f;
                    float lap2 = Mathf.Sin(t * 2f * Mathf.PI * 520f + Mathf.Cos(t * 2f * Mathf.PI * 5f) * 1.8f) * 0.08f;
                    float trickle = PseudoNoise(t) * (0.14f + 0.06f * Mathf.Sin(t * 2f * Mathf.PI * 11f));
                    return (lap1 + lap2 + trickle) * wave;
                });
            }
            return _clipBoatWaterGlideLoop;
        }

        /// <summary>
        /// Crisp playful splash-chirp as Bangkang Papel leaps forward 2.8m!
        /// </summary>
        public static void PlayBoatLungeChirp(Vector3 pos)
        {
            if (_clipBoatLungeChirp == null)
            {
                _clipBoatLungeChirp = MakeClip("PamelaBoatLungeChirp", 0.32f, t =>
                {
                    float u = Mathf.Clamp01(t / 0.30f);
                    float fChirp = Mathf.Lerp(540f, 1380f, Mathf.Pow(u, 0.55f));
                    float chirp = (Mathf.Sin(t * 2f * Mathf.PI * fChirp) * 0.42f +
                                   Mathf.Sin(t * 2f * Mathf.PI * (fChirp * 1.5f)) * 0.18f) * Mathf.Sin(u * Mathf.PI);
                    float spray = PseudoNoise(t) * Mathf.Exp(-t * 14f) * 0.32f;
                    return chirp + spray;
                });
            }
            AudioSource.PlayClipAtPoint(_clipBoatLungeChirp, pos, 0.94f);
        }

        /// <summary>
        /// Juicy splash-chirp stun impact chime when Paper Swan Boat stuns an enemy for 0.75s!
        /// </summary>
        public static void PlayBoatStunSplash(Vector3 pos)
        {
            if (_clipBoatStunSplash == null)
            {
                _clipBoatStunSplash = MakeClip("PamelaBoatStunSplash", 0.52f, t =>
                {
                    float splash = (PseudoNoise(t) * 0.46f + Mathf.Sin(t * 2f * Mathf.PI * 260f) * 0.32f) * Mathf.Exp(-t * 15f);
                    // Bright crisp stun bell triad (C6 -> E6 -> G6!)
                    float n1 = GlassClink(t - 0.02f, 1046.5f, 14f) * 0.46f;
                    float n2 = GlassClink(t - 0.09f, 1318.5f, 14f) * 0.42f;
                    float n3 = GlassClink(t - 0.16f, 1567.9f, 12f) * 0.40f;
                    return splash + n1 + n2 + n3;
                });
            }
            AudioSource.PlayClipAtPoint(_clipBoatStunSplash, pos, 1.00f);
        }
    }
}
