using System.Collections.Generic;
using UnityEngine;

namespace Kalyeah.Playtest
{
    /// <summary>
    /// 1:1 Blender-Faithful VFX, Prop & Through-Wall Reveal Factory for C08_Karding:
    /// Loads all 11 exported Blender 5.3 FBX assets from Resources/KardingVFX/ and pairs them
    /// with KardingWallRevealURP, KardingStealthCamoURP, and KardingNaturalVFXURP shaders!
    /// </summary>
    public static class KardingVFXFactory
    {
        private static Mesh _featheredGroundDiskMesh;
        private static Mesh _duskShaftMesh;
        private static Mesh _mapWaveWallMesh;
        private static Mesh _horizonCanopyMesh;
        private static Mesh _sweepingWindArcMesh;

        private static GameObject _prefabBeetle;
        private static GameObject _prefabSpool;
        private static GameObject _prefabBeetleCrest;
        private static GameObject _prefabChalk3;
        private static GameObject _prefabChalk2;
        private static GameObject _prefabChalk1;
        private static GameObject _prefabMaskCrest;
        private static GameObject _prefabDustCloud;
        private static GameObject _prefabPebble;
        private static GameObject _prefabWindRibbon;
        private static GameObject _prefabWaveDome;

        private static Shader _shWallReveal;
        private static Shader _shStealthCamo;
        private static Shader _shNaturalVfx;
        private static Shader _shUnlitFallback;
        private static RuntimeAnimatorController _beetleAnimCtrl;

        private static bool _loaded;

        // Permanently fixes Unity "Reload Domain Disabled" Play Mode stale static caches!
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStaticsOnPlay()
        {
            _loaded = false;
            _featheredGroundDiskMesh = null;
            _duskShaftMesh = null;
            _mapWaveWallMesh = null;
            _horizonCanopyMesh = null;
            _sweepingWindArcMesh = null;
            _beetleAnimCtrl = null;
        }

        public static void EnsureLoaded()
        {
            if (_loaded && _featheredGroundDiskMesh != null && _sweepingWindArcMesh != null) return;
            _loaded = true;

            _prefabBeetle      = Resources.Load<GameObject>("KardingVFX/SK_Prop_Salagubang");
            _beetleAnimCtrl    = Resources.Load<RuntimeAnimatorController>("KardingVFX/AC_Prop_Salagubang");
            _prefabSpool       = Resources.Load<GameObject>("KardingVFX/SM_Prop_KareteSpool");
            _prefabBeetleCrest = Resources.Load<GameObject>("KardingVFX/SM_Prop_KardingBeetleCrest");
            _prefabChalk3      = Resources.Load<GameObject>("KardingVFX/SM_Prop_KardingChalk_3");
            _prefabChalk2      = Resources.Load<GameObject>("KardingVFX/SM_Prop_KardingChalk_2");
            _prefabChalk1      = Resources.Load<GameObject>("KardingVFX/SM_Prop_KardingChalk_1");
            _prefabMaskCrest   = Resources.Load<GameObject>("KardingVFX/SM_Prop_KardingMaskCrest");
            _prefabDustCloud   = Resources.Load<GameObject>("KardingVFX/SM_Prop_KardingDustCloud");
            _prefabPebble      = Resources.Load<GameObject>("KardingVFX/SM_Prop_KardingPebble");
            _prefabWindRibbon  = Resources.Load<GameObject>("KardingVFX/SM_Prop_KardingWindRibbon");
            _prefabWaveDome    = Resources.Load<GameObject>("KardingVFX/SM_Prop_KardingWaveDome");

            _shWallReveal    = Shader.Find("KALYEAH/KardingWallRevealURP");
            _shStealthCamo   = Shader.Find("KALYEAH/KardingStealthCamoURP");
            _shNaturalVfx    = Shader.Find("KALYEAH/KardingNaturalVFXURP");
            _shUnlitFallback = Shader.Find("Universal Render Pipeline/Unlit") ?? Shader.Find("Sprites/Default");

            _featheredGroundDiskMesh = BuildFeatheredGroundDiskMesh();
            _duskShaftMesh = BuildTaperedShaftMesh(0.88f, 0.34f, 6.5f);
            _mapWaveWallMesh = BuildMapWaveWallMesh();
            _horizonCanopyMesh = BuildHorizonCanopyDomeMesh();
            _sweepingWindArcMesh = BuildSweepingWindArcMesh();
        }

        public static GameObject SpawnRiggedSalagubang(Transform parent)
        {
            EnsureLoaded();
            if (_prefabBeetle != null)
            {
                var go = Object.Instantiate(_prefabBeetle, parent);
                go.name = "SK_Prop_Salagubang_Live";
                StyleSalagubangMaterials(go);
                foreach (var smr in go.GetComponentsInChildren<SkinnedMeshRenderer>(true))
                    smr.updateWhenOffscreen = true;
                var anim = go.GetComponent<Animator>() ?? go.AddComponent<Animator>();
                if (_beetleAnimCtrl != null) anim.runtimeAnimatorController = _beetleAnimCtrl;
                anim.applyRootMotion = false;
                anim.cullingMode = AnimatorCullingMode.AlwaysAnimate;
                return go;
            }
            var fallback = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            fallback.name = "SK_Prop_Salagubang_Fallback";
            Object.Destroy(fallback.GetComponent<Collider>());
            fallback.transform.SetParent(parent, false);
            fallback.transform.localScale = new Vector3(0.08f, 0.11f, 0.08f);
            return fallback;
        }

        public static GameObject SpawnKareteSpool(Transform parent)
        {
            EnsureLoaded();
            if (_prefabSpool != null)
            {
                var go = Object.Instantiate(_prefabSpool, parent);
                go.name = "SM_Prop_KareteSpool_Live";
                StyleKareteSpoolMaterials(go);
                return go;
            }
            var fb = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            Object.Destroy(fb.GetComponent<Collider>());
            fb.transform.SetParent(parent, false);
            fb.transform.localScale = new Vector3(0.036f, 0.025f, 0.036f);
            return fb;
        }

        private static void StyleSalagubangMaterials(GameObject root)
        {
            var shLit = Shader.Find("Universal Render Pipeline/Lit") ?? _shUnlitFallback;
            foreach (var r in root.GetComponentsInChildren<Renderer>(true))
            {
                var mats = r.materials;
                for (int i = 0; i < mats.Length; i++)
                {
                    var m = mats[i];
                    if (m == null) continue;
                    string n = m.name.ToLowerInvariant();
                    if (n.Contains("wing") && !n.Contains("elytra"))
                    {
                        var mw = CreateNaturalMat(new Color(0.76f, 0.56f, 0.24f), new Color(1.0f, 0.86f, 0.45f), 1.0f, 0.52f, 3f);
                        mats[i] = mw;
                    }
                    else if (n.Contains("mask") || n.Contains("kraft") || n.Contains("cardboard"))
                    {
                        m.shader = shLit;
                        if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", new Color(0.76f, 0.56f, 0.34f, 1f));
                        if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 0.25f);
                    }
                    else if (n.Contains("sinulid") || n.Contains("string") || n.Contains("twine"))
                    {
                        m.shader = shLit;
                        if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", new Color(0.95f, 0.90f, 0.76f, 1f));
                        if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 0.15f);
                    }
                    else if (n.Contains("belly") || n.Contains("leg") || n.Contains("mahogany"))
                    {
                        m.shader = shLit;
                        if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", new Color(0.16f, 0.07f, 0.04f, 1f));
                        if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 0.48f);
                    }
                    else
                    {
                        // Authentic glossy jet-black Philippine Salagubang carapace!
                        m.shader = shLit;
                        if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", new Color(0.035f, 0.038f, 0.048f, 1f));
                        if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 0.88f);
                        if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", 0.12f);
                    }
                }
                r.materials = mats;
            }
        }

        private static void StyleKareteSpoolMaterials(GameObject root)
        {
            var shLit = Shader.Find("Universal Render Pipeline/Lit") ?? _shUnlitFallback;
            foreach (var r in root.GetComponentsInChildren<Renderer>(true))
            {
                bool isThread = r.name.ToLowerInvariant().Contains("thread");
                var mats = r.materials;
                for (int i = 0; i < mats.Length; i++)
                {
                    var m = new Material(shLit);
                    if (isThread || (mats[i] != null && mats[i].name.ToLowerInvariant().Contains("thread")))
                    {
                        m.SetColor("_BaseColor", new Color(0.94f, 0.90f, 0.78f, 1f));
                        m.SetFloat("_Smoothness", 0.18f);
                    }
                    else
                    {
                        // Natural turned warm Filipino wood spool
                        m.SetColor("_BaseColor", new Color(0.64f, 0.44f, 0.24f, 1f));
                        m.SetFloat("_Smoothness", 0.36f);
                    }
                    mats[i] = m;
                }
                r.materials = mats;
            }
        }

        public static GameObject SpawnChalkNumeral(int num, Transform parent)
        {
            EnsureLoaded();
            GameObject prefab = num == 3 ? _prefabChalk3 : (num == 2 ? _prefabChalk2 : _prefabChalk1);
            var go = prefab != null ? Object.Instantiate(prefab, parent) : GameObject.CreatePrimitive(PrimitiveType.Sphere);
            if (prefab == null) Object.Destroy(go.GetComponent<Collider>());
            go.name = $"FX_Karding_Chalk_{num}";
            var mat = CreateWallRevealMat(new Color(0.96f, 0.88f, 0.72f), new Color(1.0f, 0.95f, 0.84f), 1.15f, 0.76f, 2f);
            ApplyMaterialAll(go, mat);
            return go;
        }

        public static GameObject SpawnDustCloud(Transform parent, Material mat)
        {
            EnsureLoaded();
            var go = _prefabDustCloud != null ? Object.Instantiate(_prefabDustCloud, parent) : GameObject.CreatePrimitive(PrimitiveType.Sphere);
            if (_prefabDustCloud == null) Object.Destroy(go.GetComponent<Collider>());
            ApplyMaterialAll(go, mat);
            return go;
        }

        public static GameObject SpawnPebble(Transform parent, Material mat)
        {
            EnsureLoaded();
            var go = _prefabPebble != null ? Object.Instantiate(_prefabPebble, parent) : GameObject.CreatePrimitive(PrimitiveType.Cube);
            if (_prefabPebble == null) Object.Destroy(go.GetComponent<Collider>());
            ApplyMaterialAll(go, mat);
            return go;
        }

        public static GameObject SpawnWindRibbon(Transform parent, Material mat)
        {
            EnsureLoaded();
            var go = _prefabWindRibbon != null ? Object.Instantiate(_prefabWindRibbon, parent) : GameObject.CreatePrimitive(PrimitiveType.Quad);
            if (_prefabWindRibbon == null) Object.Destroy(go.GetComponent<Collider>());
            ApplyMaterialAll(go, mat);
            return go;
        }

        public static GameObject SpawnWaveDome(Transform parent, Material mat)
        {
            EnsureLoaded();
            var go = _prefabWaveDome != null ? Object.Instantiate(_prefabWaveDome, parent) : GameObject.CreatePrimitive(PrimitiveType.Sphere);
            if (_prefabWaveDome == null) Object.Destroy(go.GetComponent<Collider>());
            ApplyMaterialAll(go, mat);
            return go;
        }

        public static GameObject SpawnGroundDisk(string name, Transform parent, Material mat)
        {
            EnsureLoaded();
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var mf = go.AddComponent<MeshFilter>();
            mf.sharedMesh = _featheredGroundDiskMesh;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = mat;
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            mr.receiveShadows = false;
            return go;
        }

        public static GameObject SpawnDuskShaft(string name, Transform parent, Material mat)
        {
            EnsureLoaded();
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var mf = go.AddComponent<MeshFilter>();
            mf.sharedMesh = _duskShaftMesh;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = mat;
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            mr.receiveShadows = false;
            return go;
        }

        public static GameObject SpawnMapWaveWall(string name, Transform parent, Material mat)
        {
            EnsureLoaded();
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var mf = go.AddComponent<MeshFilter>();
            mf.sharedMesh = _mapWaveWallMesh;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = mat;
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            mr.receiveShadows = false;
            return go;
        }

        public static GameObject SpawnHorizonCanopy(string name, Transform parent, Material mat)
        {
            EnsureLoaded();
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var mf = go.AddComponent<MeshFilter>();
            mf.sharedMesh = _horizonCanopyMesh;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = mat;
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            mr.receiveShadows = false;
            return go;
        }

        public static GameObject SpawnSweepingWindArc(Transform parent, Material mat)
        {
            EnsureLoaded();
            var go = new GameObject("FX_Karding_SweepingWindArc");
            go.transform.SetParent(parent, false);
            var mf = go.AddComponent<MeshFilter>();
            mf.sharedMesh = _sweepingWindArcMesh;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = mat;
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            mr.receiveShadows = false;
            return go;
        }

        public static GameObject SpawnBeetleTagCrest(Transform parent, Material mat)
        {
            EnsureLoaded();
            var go = _prefabBeetleCrest != null ? Object.Instantiate(_prefabBeetleCrest, parent) : GameObject.CreatePrimitive(PrimitiveType.Sphere);
            if (_prefabBeetleCrest == null) Object.Destroy(go.GetComponent<Collider>());
            ApplyMaterialAll(go, mat);
            return go;
        }

        public static GameObject SpawnMaskCrest(Transform parent, Material mat)
        {
            EnsureLoaded();
            var go = _prefabMaskCrest != null ? Object.Instantiate(_prefabMaskCrest, parent) : GameObject.CreatePrimitive(PrimitiveType.Sphere);
            if (_prefabMaskCrest == null) Object.Destroy(go.GetComponent<Collider>());
            ApplyMaterialAll(go, mat);
            return go;
        }

        public static Material CreateWallRevealMat(Color coreCol, Color rimCol, float strength, float alpha, float beamMode, float scanlineAmt = 0f)
        {
            EnsureLoaded();
            var m = new Material(_shWallReveal != null ? _shWallReveal : _shUnlitFallback);
            if (m.HasProperty("_CoreColor")) m.SetColor("_CoreColor", coreCol);
            if (m.HasProperty("_RimColor")) m.SetColor("_RimColor", rimCol);
            if (m.HasProperty("_Strength")) m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha")) m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_BeamMode")) m.SetFloat("_BeamMode", beamMode);
            if (m.HasProperty("_ScanlineAmt")) m.SetFloat("_ScanlineAmt", scanlineAmt);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", rimCol);
            return m;
        }

        public static Material CreateNaturalMat(Color colA, Color colB, float strength, float alpha, float vfxMode, float noiseScale = 4.2f, float drift = 0.85f, Color? warmCol = null)
        {
            EnsureLoaded();
            var m = new Material(_shNaturalVfx != null ? _shNaturalVfx : _shUnlitFallback);
            if (m.HasProperty("_ColorA")) m.SetColor("_ColorA", colA);
            if (m.HasProperty("_ColorB")) m.SetColor("_ColorB", colB);
            if (m.HasProperty("_WarmColor")) m.SetColor("_WarmColor", warmCol ?? new Color(0.95f, 0.70f, 0.30f, 1f));
            if (m.HasProperty("_Strength")) m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha")) m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_VfxMode")) m.SetFloat("_VfxMode", vfxMode);
            if (m.HasProperty("_NoiseScale")) m.SetFloat("_NoiseScale", noiseScale);
            if (m.HasProperty("_DriftSpeed")) m.SetFloat("_DriftSpeed", drift);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", colB);
            return m;
        }

        public static Material CreateStealthCamoMat(Texture baseTex)
        {
            EnsureLoaded();
            var m = new Material(_shStealthCamo != null ? _shStealthCamo : _shUnlitFallback);
            if (baseTex != null && m.HasProperty("_BaseMap")) m.SetTexture("_BaseMap", baseTex);
            if (m.HasProperty("_CloakFactor")) m.SetFloat("_CloakFactor", 0f);
            if (m.HasProperty("_MinBodyAlpha")) m.SetFloat("_MinBodyAlpha", 0.14f);
            if (m.HasProperty("_RimColor")) m.SetColor("_RimColor", new Color(0.50f, 0.88f, 1.0f, 1f));
            return m;
        }

        public static Material CreatePebbleMat()
        {
            EnsureLoaded();
            var shLit = Shader.Find("Universal Render Pipeline/Lit") ?? _shUnlitFallback;
            var m = new Material(shLit);
            // Option A: Dark wet barangay asphalt-charcoal catching crisp pale silver moon-glints!
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", new Color(0.114f, 0.129f, 0.169f, 1f));
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 0.64f);
            if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", 0.10f);
            if (m.HasProperty("_EmissionColor"))
            {
                m.SetColor("_EmissionColor", new Color(0.12f, 0.16f, 0.24f, 1f));
                m.EnableKeyword("_EMISSION");
            }
            return m;
        }

        public static void ApplyMaterialAll(GameObject go, Material mat)
        {
            foreach (var r in go.GetComponentsInChildren<Renderer>(true))
            {
                r.sharedMaterial = mat;
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                r.receiveShadows = false;
            }
        }

        /// <summary>
        /// Spawns a live 1:1 Skinned Through-Wall Reveal Overlay directly on any BlendTargetBot!
        /// Clones the bot's SkinnedMeshRenderers sharing the bot's real moving bones + ZTest Always KardingWallRevealURP
        /// so the glowing silhouette tracks every frame of the enemy's animation straight through EVERY wall!
        /// </summary>
        public static KardingBotRevealHandle AttachThroughWallReveal(BlendTargetBot bot, bool isThermalSkill1, float duration)
        {
            EnsureLoaded();
            var existing = bot.GetComponent<KardingBotRevealHandle>();
            if (existing != null)
            {
                existing.RefreshReveal(isThermalSkill1, duration);
                return existing;
            }
            var h = bot.gameObject.AddComponent<KardingBotRevealHandle>();
            h.Initialize(bot, isThermalSkill1, duration);
            return h;
        }

        private static Mesh BuildFeatheredGroundDiskMesh()
        {
            // Seamless concentric ground ring r=0.08..1.20 (matching Blender polish_ult_natural_vfx.py -> ZERO hard cutoff edges!)
            var mesh = new Mesh { name = "ME_Karding_FeatheredGroundDisk" };
            float[] radii = { 0.08f, 0.32f, 0.56f, 0.78f, 0.96f, 1.20f };
            const int segs = 48;
            var verts = new List<Vector3>(radii.Length * segs);
            var norms = new List<Vector3>(radii.Length * segs);
            var uvs = new List<Vector2>(radii.Length * segs);
            var tris = new List<int>((radii.Length - 1) * segs * 6);

            for (int rIdx = 0; rIdx < radii.Length; rIdx++)
            {
                float r = radii[rIdx];
                for (int s = 0; s < segs; s++)
                {
                    float a = (2f * Mathf.PI * s) / segs;
                    float x = Mathf.Cos(a) * r;
                    float z = Mathf.Sin(a) * r;
                    verts.Add(new Vector3(x, 0f, z));
                    norms.Add(Vector3.up);
                    uvs.Add(new Vector2(x * 0.5f + 0.5f, z * 0.5f + 0.5f));
                }
            }
            for (int rIdx = 0; rIdx < radii.Length - 1; rIdx++)
            {
                int row0 = rIdx * segs;
                int row1 = (rIdx + 1) * segs;
                for (int s = 0; s < segs; s++)
                {
                    int sn = (s + 1) % segs;
                    tris.Add(row0 + s); tris.Add(row0 + sn); tris.Add(row1 + sn);
                    tris.Add(row0 + s); tris.Add(row1 + sn); tris.Add(row1 + s);
                }
            }
            mesh.SetVertices(verts);
            mesh.SetNormals(norms);
            mesh.SetUVs(0, uvs);
            mesh.SetTriangles(tris, 0);
            mesh.RecalculateBounds();
            return mesh;
        }

        private static Mesh BuildTaperedShaftMesh(float rBot, float rTop, float height)
        {
            var mesh = new Mesh { name = "ME_Karding_DuskShaft" };
            const int segs = 28;
            const int rings = 6;
            var verts = new List<Vector3>((rings + 1) * segs);
            var norms = new List<Vector3>((rings + 1) * segs);
            var tris = new List<int>(rings * segs * 6);

            for (int k = 0; k <= rings; k++)
            {
                float t = (float)k / rings;
                float r = Mathf.Lerp(rBot, rTop, t);
                float y = t * height;
                for (int s = 0; s < segs; s++)
                {
                    float a = (2f * Mathf.PI * s) / segs;
                    float cx = Mathf.Cos(a);
                    float cz = Mathf.Sin(a);
                    verts.Add(new Vector3(cx * r, y, cz * r));
                    norms.Add(new Vector3(cx, 0.1f, cz).normalized);
                }
            }
            for (int k = 0; k < rings; k++)
            {
                int r0 = k * segs;
                int r1 = (k + 1) * segs;
                for (int s = 0; s < segs; s++)
                {
                    int sn = (s + 1) % segs;
                    tris.Add(r0 + s); tris.Add(r1 + sn); tris.Add(r0 + sn);
                    tris.Add(r0 + s); tris.Add(r1 + s);  tris.Add(r1 + sn);
                }
            }
            mesh.SetVertices(verts);
            mesh.SetNormals(norms);
            mesh.SetTriangles(tris, 0);
            mesh.RecalculateBounds();
            return mesh;
        }

        /// <summary>
        /// High-resolution undulating map-wide atmospheric mist curtain (radius 1.0, height -0.18..+1.0).
        /// Starts slightly below ground (-0.18) so it stays anchored seamlessly across barangay stairs, curbs, and canals!
        /// </summary>
        private static Mesh BuildMapWaveWallMesh()
        {
            var mesh = new Mesh { name = "ME_Karding_MapWaveWall" };
            const int segs = 72;
            const int rings = 14;
            var verts = new List<Vector3>((rings + 1) * (segs + 1));
            var norms = new List<Vector3>((rings + 1) * (segs + 1));
            var uvs   = new List<Vector2>((rings + 1) * (segs + 1));
            var tris  = new List<int>(rings * segs * 6);

            for (int r = 0; r <= rings; r++)
            {
                float v = (float)r / rings;
                float y = Mathf.Lerp(-0.18f, 1.0f, v);
                // Natural wind-swept bell curve: slightly flared outward near ground crest, arching softly inward toward sky!
                float bell = 1.0f + Mathf.Sin(v * Mathf.PI) * 0.06f - v * v * 0.14f;
                for (int s = 0; s <= segs; s++)
                {
                    float u = (float)s / segs;
                    float a = u * Mathf.PI * 2f;
                    float wave = 1.0f + 0.032f * Mathf.Sin(a * 7f + v * 4.5f) + 0.018f * Mathf.Cos(a * 13f - v * 3.0f);
                    float rad = bell * wave;
                    float cx = Mathf.Cos(a);
                    float cz = Mathf.Sin(a);
                    verts.Add(new Vector3(cx * rad, y, cz * rad));
                    norms.Add(new Vector3(cx, 0.15f, cz).normalized);
                    uvs.Add(new Vector2(u, v));
                }
            }

            int stride = segs + 1;
            for (int r = 0; r < rings; r++)
            {
                int r0 = r * stride;
                int r1 = (r + 1) * stride;
                for (int s = 0; s < segs; s++)
                {
                    tris.Add(r0 + s); tris.Add(r1 + s + 1); tris.Add(r0 + s + 1);
                    tris.Add(r0 + s); tris.Add(r1 + s);     tris.Add(r1 + s + 1);
                }
            }
            mesh.SetVertices(verts);
            mesh.SetNormals(norms);
            mesh.SetUVs(0, uvs);
            mesh.SetTriangles(tris, 0);
            mesh.RecalculateBounds();
            return mesh;
        }

        /// <summary>
        /// Overhead atmospheric dusk-wind canopy hemisphere (r=1.0, height 0..1.0) sweeping across the sky!
        /// </summary>
        private static Mesh BuildHorizonCanopyDomeMesh()
        {
            var mesh = new Mesh { name = "ME_Karding_HorizonCanopy" };
            const int segs = 48;
            const int rings = 12;
            var verts = new List<Vector3>((rings + 1) * (segs + 1));
            var norms = new List<Vector3>((rings + 1) * (segs + 1));
            var uvs   = new List<Vector2>((rings + 1) * (segs + 1));
            var tris  = new List<int>(rings * segs * 6);

            for (int r = 0; r <= rings; r++)
            {
                float v = (float)r / rings;
                float elev = v * Mathf.PI * 0.46f;
                float ringR = Mathf.Cos(elev);
                float y = Mathf.Sin(elev);
                for (int s = 0; s <= segs; s++)
                {
                    float u = (float)s / segs;
                    float a = u * Mathf.PI * 2f;
                    float cx = Mathf.Cos(a);
                    float cz = Mathf.Sin(a);
                    verts.Add(new Vector3(cx * ringR, y, cz * ringR));
                    norms.Add(new Vector3(cx * ringR, y, cz * ringR).normalized);
                    uvs.Add(new Vector2(u, v));
                }
            }

            int stride = segs + 1;
            for (int r = 0; r < rings; r++)
            {
                int r0 = r * stride;
                int r1 = (r + 1) * stride;
                for (int s = 0; s < segs; s++)
                {
                    tris.Add(r0 + s); tris.Add(r1 + s + 1); tris.Add(r0 + s + 1);
                    tris.Add(r0 + s); tris.Add(r1 + s);     tris.Add(r1 + s + 1);
                }
            }
            mesh.SetVertices(verts);
            mesh.SetNormals(norms);
            mesh.SetUVs(0, uvs);
            mesh.SetTriangles(tris, 0);
            mesh.RecalculateBounds();
            return mesh;
        }

        /// <summary>
        /// Silky high-resolution tapered wind-gust ribbon arc (138 deg sweep, smooth helical lift in Y-up Unity space!).
        /// </summary>
        private static Mesh BuildSweepingWindArcMesh()
        {
            var mesh = new Mesh { name = "ME_Karding_SweepingWindArc" };
            const int segs = 32;
            var verts = new List<Vector3>((segs + 1) * 2);
            var norms = new List<Vector3>((segs + 1) * 2);
            var uvs   = new List<Vector2>((segs + 1) * 2);
            var tris  = new List<int>(segs * 6);

            for (int i = 0; i <= segs; i++)
            {
                float u = (float)i / segs;
                float ang = Mathf.Lerp(-1.20f, 1.20f, u);
                float sinU = Mathf.Max(0f, Mathf.Sin(u * Mathf.PI));
                float envelope = Mathf.Pow(sinU, 0.85f);
                float rad = 1.0f + envelope * 0.14f + Mathf.Sin(u * Mathf.PI * 2f) * 0.03f;
                float halfH = envelope * 0.34f;
                float yMid = Mathf.Lerp(0.06f, 0.62f, u * u * (3f - 2f * u)) + Mathf.Sin(u * Mathf.PI * 2f) * 0.05f;
                float cx = Mathf.Cos(ang);
                float cz = Mathf.Sin(ang);

                verts.Add(new Vector3(cx * rad, yMid - halfH, cz * rad));
                verts.Add(new Vector3(cx * (rad + 0.06f), yMid + halfH, cz * (rad + 0.06f)));
                norms.Add(new Vector3(cx, 0.25f, cz).normalized);
                norms.Add(new Vector3(cx, 0.25f, cz).normalized);
                uvs.Add(new Vector2(u, 0f));
                uvs.Add(new Vector2(u, 1f));
            }
            for (int i = 0; i < segs; i++)
            {
                int b0 = i * 2;
                int b1 = (i + 1) * 2;
                tris.Add(b0); tris.Add(b1 + 1); tris.Add(b1);
                tris.Add(b0); tris.Add(b0 + 1); tris.Add(b1 + 1);
            }
            mesh.SetVertices(verts);
            mesh.SetNormals(norms);
            mesh.SetUVs(0, uvs);
            mesh.SetTriangles(tris, 0);
            mesh.RecalculateBounds();
            return mesh;
        }
    }

    /// <summary>
    /// Live Through-Wall Reveal Component attached to any tagged BlendTargetBot.
    /// Supports both Skill 1 Thermal Reveal (crimson-orange scanlines + Beetle-Wing Crest)
    /// and Ultimate Natural Heat-Shimmer Reveal (sunset-amber heat shimmer + Dappled Dusk Shaft + Ground Echo + Powdery-Chalk Mask Crest)!
    /// </summary>
    public class KardingBotRevealHandle : MonoBehaviour
    {
        private BlendTargetBot _bot;
        private GameObject _root;
        private Material _silMat;
        private Material _shaftMat;
        private Material _echoMat;
        private Material _crestMat;
        private GameObject _shaftGo;
        private GameObject _echoGo;
        private GameObject _crestGo;
        private bool _isThermal;
        private float _elapsed;
        private float _duration;
        private float _pulseTimer;

        public void Initialize(BlendTargetBot bot, bool isThermalSkill1, float duration)
        {
            _bot = bot;
            _root = new GameObject("Karding_ThroughWallReveal_Root");
            _root.transform.SetParent(bot.transform, false);
            BuildVisuals(isThermalSkill1, duration);
        }

        public void RefreshReveal(bool isThermalSkill1, float duration)
        {
            if (_root != null)
            {
                for (int i = _root.transform.childCount - 1; i >= 0; i--)
                    Destroy(_root.transform.GetChild(i).gameObject);
            }
            BuildVisuals(isThermalSkill1, duration);
        }

        private void BuildVisuals(bool isThermal, float duration)
        {
            _isThermal = isThermal;
            _duration = Mathf.Max(0.8f, duration);
            _elapsed = 0f;
            _pulseTimer = 0f;

            if (isThermal)
            {
                // Skill 1 Salagubang: Fiery infrared crimson-orange -> golden Fresnel + scrolling thermal scanlines!
                _silMat = KardingVFXFactory.CreateWallRevealMat(
                    new Color(1.0f, 0.14f, 0.02f), new Color(1.0f, 0.80f, 0.14f), 2.8f, 0.92f, 0f, scanlineAmt: 1.0f);
                _crestMat = KardingVFXFactory.CreateWallRevealMat(
                    new Color(1.0f, 0.56f, 0.06f), new Color(1.0f, 0.90f, 0.34f), 2.9f, 0.95f, 2f);
            }
            else
            {
                // Ultimate Seeker's Count: Vivid Map-Wide Sunset-Amber Heat-Shimmer + 6.5m Dappled Dusk Shaft + Chalk Mask Crest!
                _silMat = KardingVFXFactory.CreateWallRevealMat(
                    new Color(1.0f, 0.30f, 0.02f), new Color(1.0f, 0.84f, 0.18f), 3.1f, 0.94f, 0f, scanlineAmt: 0.0f);
                _shaftMat = KardingVFXFactory.CreateWallRevealMat(
                    new Color(1.0f, 0.56f, 0.12f), new Color(1.0f, 0.88f, 0.38f), 2.1f, 0.72f, 1f);
                if (_shaftMat.HasProperty("_ShaftHeight")) _shaftMat.SetFloat("_ShaftHeight", 6.5f);
                _echoMat = KardingVFXFactory.CreateWallRevealMat(
                    new Color(1.0f, 0.54f, 0.10f), new Color(1.0f, 0.86f, 0.36f), 2.6f, 0.85f, 3f);
                _crestMat = KardingVFXFactory.CreateWallRevealMat(
                    new Color(1.0f, 0.56f, 0.08f), new Color(1.0f, 0.90f, 0.38f), 3.1f, 0.98f, 2f);
            }

            // Clone bot's SkinnedMeshRenderers sharing live bones so through-wall silhouette moves 1:1 with the bot!
            var srcSmrs = _bot.GetComponentsInChildren<SkinnedMeshRenderer>(false);
            foreach (var src in srcSmrs)
            {
                if (src == null || src.sharedMesh == null) continue;
                if (src.transform.IsChildOf(_root.transform)) continue;
                if (src.name.Contains("LOD1") || src.name.Contains("LOD2")) continue;

                var cloneGo = new GameObject("RevealSil_" + src.name);
                cloneGo.transform.SetParent(_root.transform, false);
                var smr = cloneGo.AddComponent<SkinnedMeshRenderer>();
                smr.sharedMesh = src.sharedMesh;
                smr.bones = src.bones;
                smr.rootBone = src.rootBone;
                smr.updateWhenOffscreen = true;
                smr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                smr.receiveShadows = false;
                var mats = new Material[src.sharedMaterials.Length];
                for (int i = 0; i < mats.Length; i++) mats[i] = _silMat;
                smr.sharedMaterials = mats;
            }

            if (!isThermal)
            {
                _shaftGo = KardingVFXFactory.SpawnDuskShaft("FX_DuskShaft", _root.transform, _shaftMat);
                _echoGo = KardingVFXFactory.SpawnGroundDisk("FX_GroundEcho", _root.transform, _echoMat);
                _echoGo.transform.localPosition = new Vector3(0f, 0.03f, 0f);
                _crestGo = KardingVFXFactory.SpawnMaskCrest(_root.transform, _crestMat);
                _crestGo.transform.localPosition = new Vector3(0f, 1.24f, 0f);
            }
            else
            {
                _echoMat = KardingVFXFactory.CreateWallRevealMat(
                    new Color(0.28f, 0.92f, 0.82f), new Color(1.0f, 0.84f, 0.24f), 2.4f, 0.78f, 3f);
                _echoGo = KardingVFXFactory.SpawnGroundDisk("FX_ThermalSonarEcho", _root.transform, _echoMat);
                _echoGo.transform.localPosition = new Vector3(0f, 0.03f, 0f);
                _crestGo = KardingVFXFactory.SpawnBeetleTagCrest(_root.transform, _crestMat);
                _crestGo.transform.localPosition = new Vector3(0f, 1.24f, 0f);
            }
        }

        private void Update()
        {
            if (_bot == null || !_bot.IsAlive)
            {
                CleanupAndDestroy();
                return;
            }

            _elapsed += Time.deltaTime;
            _pulseTimer += Time.deltaTime;
            if (_elapsed >= _duration)
            {
                CleanupAndDestroy();
                return;
            }

            float fadeIn = Mathf.Clamp01(_elapsed / 0.14f);
            float fadeOut = 1f - Mathf.Clamp01((_elapsed - (_duration - 0.55f)) / 0.55f);
            float env = fadeIn * fadeOut;

            // 3x pulsing wave energy every ~1.45s!
            float cycle = (_pulseTimer % 1.45f) / 1.45f;
            float ping = Mathf.Sin(Mathf.Clamp01(cycle / 0.35f) * Mathf.PI);

            if (_silMat != null)
            {
                _silMat.SetFloat("_Alpha", env * (0.86f + 0.14f * ping));
                _silMat.SetFloat("_Strength", (_isThermal ? 2.5f : 2.1f) + 1.2f * ping);
            }
            if (_shaftMat != null)
                _shaftMat.SetFloat("_Alpha", env * (0.50f + 0.12f * ping));

            if (_echoGo != null && _echoMat != null)
            {
                float eu = Mathf.Clamp01(cycle / 0.62f);
                float eSc = Mathf.Lerp(0.75f, _isThermal ? 2.4f : 3.2f, 1f - Mathf.Pow(1f - eu, 1.8f));
                float eOp = Mathf.Sin(eu * Mathf.PI) * env * 0.88f;
                _echoGo.transform.localScale = new Vector3(eSc, 1f, eSc);
                _echoGo.transform.Rotate(0f, 24f * Time.deltaTime, 0f, Space.Self);
                _echoMat.SetFloat("_Alpha", eOp);
            }

            if (_crestGo != null && _crestMat != null)
            {
                Camera cam = Camera.main;
                float distBoost = 1.0f;
                if (cam != null)
                {
                    Vector3 toCam = cam.transform.position - _crestGo.transform.position;
                    distBoost = Mathf.Clamp(toCam.magnitude / 9.0f, 1.0f, 3.6f);
                    toCam.y = 0f;
                    if (toCam.sqrMagnitude > 0.001f)
                        _crestGo.transform.rotation = Quaternion.LookRotation(-toCam.normalized, Vector3.up);
                }
                float bob = Mathf.Sin(_elapsed * 4.2f) * 0.05f;
                _crestGo.transform.localPosition = new Vector3(0f, 1.38f + bob + (distBoost - 1f) * 0.16f, 0f);
                float pop = Mathf.Min(1f, _elapsed / 0.20f);
                float cSc = 1.15f * distBoost * (0.86f + 0.16f * ping) * (pop < 1f ? Mathf.Lerp(0.1f, 1.18f, pop) : 1f) * fadeOut;
                _crestGo.transform.localScale = Vector3.one * Mathf.Max(0.001f, cSc);
                _crestMat.SetFloat("_Alpha", env * 0.98f);
            }
        }

        private void CleanupAndDestroy()
        {
            if (_root != null) Destroy(_root);
            Destroy(this);
        }

        private void OnDestroy()
        {
            if (_root != null) Destroy(_root);
        }
    }
}
