using System.Collections.Generic;
using UnityEngine;

namespace Kalyeah.Playtest
{
    /// <summary>
    /// 1:1 Blender-Faithful VFX, Rigged Sako & Organic Street-Chalk / Swirling Leaves / Mist / Aura Factory for C02_Jumong!
    /// Loads all 12 exported Blender 5.3 FBX assets + textures from Resources/JumongVFX/ and pairs them with
    /// KALYEAH/JumongEarthChalkRiftURP and KALYEAH/JumongNaturalMistAuraURP shaders!
    /// </summary>
    public static class JumongVFXFactory
    {
        private static GameObject _prefabSako;
        private static RuntimeAnimatorController _sakoAnimCtrl;
        private static GameObject _prefabJumpHandle;
        private static GameObject _prefabDDHandle;
        private static GameObject _prefabLeaf;
        private static GameObject _prefabPalay;
        private static GameObject _prefabCowChalk;
        private static GameObject _prefabBakaSilhouette;
        private static GameObject _prefabClod;
        private static GameObject _prefabBreezeCurl;
        private static GameObject _prefabMistSaucer;
        private static GameObject _prefabAuraCurtain;
        private static GameObject _prefabSunbeamDome;
        private static GameObject _prefabDustCloud;

        private static Texture2D _texSakoAlbedo;
        private static Texture2D _texSakoNormal;
        private static Texture2D _texRopeAlbedo;
        private static Texture2D _texRopeNormal;

        private static Shader _shEarthRift;
        private static Shader _shMistAura;
        private static Shader _shUrpLit;
        private static Shader _shUnlitFallback;

        private static Mesh _meshUnitQuadXZ;
        private static Mesh _meshUnitDiscXZ;
        private static Mesh _meshSoftOrb;
        private static Mesh _meshDiveVeil;
        private static Mesh _meshAimRing;
        private static Mesh _meshThinRing;

        private static Material _matLeafGreen;
        private static Material _matLeafTalisay;
        private static Material _matLeafTerracotta;
        private static Material _matPalayGold;
        private static Material _matEarthClod;
        private static Material _matMoteGold;
        private static Material _matMoteIvory;

        private static bool _loaded;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStaticsOnPlay()
        {
            _loaded = false;
            _meshUnitQuadXZ = null;
            _meshUnitDiscXZ = null;
            _meshSoftOrb = null;
            _meshDiveVeil = null;
            _meshAimRing = null;
            _meshThinRing = null;
            _matLeafGreen = null;
            _matLeafTalisay = null;
            _matLeafTerracotta = null;
            _matPalayGold = null;
            _matEarthClod = null;
            _matMoteGold = null;
            _matMoteIvory = null;
            _sakoAnimCtrl = null;
        }

        public static void EnsureLoaded()
        {
            if (_loaded && _meshUnitQuadXZ != null && _meshAimRing != null) return;
            _loaded = true;

            _prefabSako        = Resources.Load<GameObject>("JumongVFX/SK_Prop_Sako");
            _sakoAnimCtrl      = Resources.Load<RuntimeAnimatorController>("JumongVFX/AC_Prop_Sako");
            _prefabJumpHandle  = Resources.Load<GameObject>("JumongVFX/SM_Prop_JumongJumpHandle");
            _prefabDDHandle    = Resources.Load<GameObject>("JumongVFX/SM_Prop_JumongDDHandle");
            _prefabLeaf           = Resources.Load<GameObject>("JumongVFX/SM_FX_Jumong_TropicalLeaf");
            _prefabPalay          = Resources.Load<GameObject>("JumongVFX/SM_FX_Jumong_PalayBlade");
            _prefabCowChalk       = Resources.Load<GameObject>("JumongVFX/SM_FX_Jumong_CowChalkGlyph");
            _prefabBakaSilhouette = Resources.Load<GameObject>("JumongVFX/SM_FX_Jumong_BakaSilhouette");
            _prefabClod           = Resources.Load<GameObject>("JumongVFX/SM_FX_Jumong_EarthClod");
            _prefabBreezeCurl  = Resources.Load<GameObject>("JumongVFX/SM_FX_Jumong_BreezeCurl");
            _prefabMistSaucer  = Resources.Load<GameObject>("JumongVFX/SM_FX_Jumong_MistSaucer");
            _prefabAuraCurtain = Resources.Load<GameObject>("JumongVFX/SM_FX_Jumong_AuraCurtain");
            _prefabSunbeamDome = Resources.Load<GameObject>("JumongVFX/SM_FX_Jumong_SunbeamDome");
            _prefabDustCloud   = Resources.Load<GameObject>("JumongVFX/SM_FX_Jumong_DustCloud");

            _texSakoAlbedo = Resources.Load<Texture2D>("JumongVFX/T_Prop_Sako_Albedo");
            _texSakoNormal = Resources.Load<Texture2D>("JumongVFX/T_Prop_Sako_Normal");
            _texRopeAlbedo = Resources.Load<Texture2D>("JumongVFX/T_Prop_JumpRope_Albedo");
            _texRopeNormal = Resources.Load<Texture2D>("JumongVFX/T_Prop_JumpRope_Normal");

            _shEarthRift     = Shader.Find("KALYEAH/JumongEarthChalkRiftURP");
            _shMistAura      = Shader.Find("KALYEAH/JumongNaturalMistAuraURP");
            _shUrpLit        = Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("KALYEAH/ToonCharacterURP");
            _shUnlitFallback = Shader.Find("Universal Render Pipeline/Unlit") ?? Shader.Find("Sprites/Default");

            _meshUnitQuadXZ = BuildQuadXZ(1.0f);
            _meshUnitDiscXZ = BuildDiscXZ(1.0f, 44);
            _meshSoftOrb    = BuildSphereMesh(0.5f, 12, 16);
            _meshDiveVeil   = BuildDiveVeilMesh(3.8f, 0.96f, 0.18f);
            _meshAimRing    = BuildRingXZ(0.92f, 1.00f, 64);
            _meshThinRing   = BuildRingXZ(0.82f, 1.00f, 56);

            _matLeafGreen      = MakeLitLeafMat(new Color(0.22f, 0.58f, 0.14f, 1f), new Color(0.26f, 0.64f, 0.16f, 1f), 0.16f);
            _matLeafTalisay    = MakeLitLeafMat(new Color(0.86f, 0.52f, 0.12f, 1f), new Color(0.94f, 0.58f, 0.14f, 1f), 0.18f);
            _matLeafTerracotta = MakeLitLeafMat(new Color(0.74f, 0.30f, 0.12f, 1f), new Color(0.82f, 0.36f, 0.14f, 1f), 0.14f);
            _matPalayGold      = MakeLitLeafMat(new Color(0.96f, 0.78f, 0.26f, 1f), new Color(1.00f, 0.82f, 0.30f, 1f), 0.24f);
            _matEarthClod      = MakeLitLeafMat(new Color(0.28f, 0.25f, 0.22f, 1f), Color.black, 0.0f, 0.10f);

            _matMoteGold  = CreateMistAuraMat(5f, new Color(1.00f, 0.84f, 0.28f, 1f), new Color(1.00f, 0.96f, 0.74f, 1f), 1.55f, 0.92f);
            _matMoteIvory = CreateMistAuraMat(5f, new Color(1.00f, 0.96f, 0.78f, 1f), new Color(1.00f, 0.99f, 0.92f, 1f), 1.35f, 0.86f);
        }

        private static Material MakeLitLeafMat(Color baseCol, Color emitCol, float emitStrength, float smoothness = 0.35f)
        {
            var m = new Material(_shUrpLit ?? _shUnlitFallback);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", baseCol);
            if (m.HasProperty("_Color")) m.SetColor("_Color", baseCol);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", smoothness);
            if (m.HasProperty("_Cull")) m.SetFloat("_Cull", 0f); // Double-sided leaves!
            if (emitStrength > 0.001f && m.HasProperty("_EmissionColor"))
            {
                m.EnableKeyword("_EMISSION");
                m.SetColor("_EmissionColor", emitCol * emitStrength);
            }
            return m;
        }

        public static Material CreateMistAuraMat(float mode, Color colA, Color colB, float strength, float alpha, float noiseScale = 4.5f, float driftSpeed = 0.55f, bool hollowCenter = true)
        {
            EnsureLoaded();
            var m = new Material(_shMistAura ?? _shUnlitFallback);
            if (m.HasProperty("_VfxMode"))      m.SetFloat("_VfxMode", mode);
            if (m.HasProperty("_ColorA"))       m.SetColor("_ColorA", colA);
            if (m.HasProperty("_ColorB"))       m.SetColor("_ColorB", colB);
            if (m.HasProperty("_Strength"))     m.SetFloat("_Strength", strength);
            if (m.HasProperty("_Alpha"))        m.SetFloat("_Alpha", alpha);
            if (m.HasProperty("_NoiseScale"))   m.SetFloat("_NoiseScale", noiseScale);
            if (m.HasProperty("_DriftSpeed"))   m.SetFloat("_DriftSpeed", driftSpeed);
            if (m.HasProperty("_HollowCenter")) m.SetFloat("_HollowCenter", hollowCenter ? 1f : 0f);
            if (m.HasProperty("_BaseColor"))    m.SetColor("_BaseColor", new Color(colA.r, colA.g, colA.b, alpha));
            return m;
        }

        public static Material CreateEarthRiftMat()
        {
            EnsureLoaded();
            var m = new Material(_shEarthRift ?? _shUnlitFallback);
            if (m.HasProperty("_Alpha")) m.SetFloat("_Alpha", 1f);
            if (m.HasProperty("_CrackReveal")) m.SetFloat("_CrackReveal", 1f);
            return m;
        }

        public static Material CreateBraidedRopeMat(Color tint)
        {
            EnsureLoaded();
            var m = new Material(_shUrpLit ?? _shUnlitFallback);
            if (_texRopeAlbedo != null && m.HasProperty("_BaseMap")) m.SetTexture("_BaseMap", _texRopeAlbedo);
            if (_texRopeNormal != null && m.HasProperty("_BumpMap"))
            {
                m.SetTexture("_BumpMap", _texRopeNormal);
                m.EnableKeyword("_NORMALMAP");
            }
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", tint);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 0.22f);
            if (m.HasProperty("_EmissionColor"))
            {
                m.EnableKeyword("_EMISSION");
                m.SetColor("_EmissionColor", new Color(0.95f, 0.72f, 0.26f) * 0.16f);
            }
            return m;
        }

        // ---------------------------------------------------------------------
        // RIGGED & TEXTURED PROP SPAWNERS (SKILL 1 SAKO + SKILL 2 HANDLES)
        // ---------------------------------------------------------------------
        public static GameObject SpawnRiggedSako(Transform parent)
        {
            EnsureLoaded();
            if (_prefabSako != null)
            {
                var go = Object.Instantiate(_prefabSako, parent);
                go.name = "SK_Prop_Sako_Live";
                var sh = _shUrpLit ?? _shUnlitFallback;
                foreach (var r in go.GetComponentsInChildren<Renderer>(true))
                {
                    if (r is SkinnedMeshRenderer smr) smr.updateWhenOffscreen = true;
                    var mats = r.materials;
                    for (int i = 0; i < mats.Length; i++)
                    {
                        var nm = new Material(sh);
                        if (_texSakoAlbedo != null && nm.HasProperty("_BaseMap")) nm.SetTexture("_BaseMap", _texSakoAlbedo);
                        if (_texSakoNormal != null && nm.HasProperty("_BumpMap"))
                        {
                            nm.SetTexture("_BumpMap", _texSakoNormal);
                            nm.EnableKeyword("_NORMALMAP");
                            if (nm.HasProperty("_BumpScale")) nm.SetFloat("_BumpScale", 0.9f);
                        }
                        if (nm.HasProperty("_BaseColor")) nm.SetColor("_BaseColor", new Color(0.94f, 0.86f, 0.72f, 1f));
                        if (nm.HasProperty("_Smoothness")) nm.SetFloat("_Smoothness", 0.14f);
                        mats[i] = nm;
                    }
                    r.materials = mats;
                }
                var anim = go.GetComponent<Animator>() ?? go.AddComponent<Animator>();
                if (_sakoAnimCtrl != null) anim.runtimeAnimatorController = _sakoAnimCtrl;
                anim.applyRootMotion = false;
                anim.cullingMode = AnimatorCullingMode.AlwaysAnimate;
                return go;
            }

            var fb = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            Object.Destroy(fb.GetComponent<Collider>());
            fb.name = "SK_Prop_Sako_Fallback";
            fb.transform.SetParent(parent, false);
            fb.transform.localPosition = new Vector3(0f, 0.36f, 0f);
            fb.transform.localScale = new Vector3(0.46f, 0.36f, 0.46f);
            fb.GetComponent<Renderer>().material = MakeLitLeafMat(new Color(0.76f, 0.62f, 0.42f, 1f), Color.black, 0f, 0.15f);
            return fb;
        }

        public static GameObject SpawnJumpHandle(Transform parent, bool isDoubleDutch)
        {
            EnsureLoaded();
            GameObject prefab = isDoubleDutch ? (_prefabDDHandle ?? _prefabJumpHandle) : _prefabJumpHandle;
            GameObject go;
            if (prefab != null)
            {
                go = new GameObject(isDoubleDutch ? "SM_FX_DD_Handle_Live" : "SM_Prop_JumpHandle_Live");
                go.transform.SetParent(parent, false);
                var inner = Object.Instantiate(prefab, go.transform);
                inner.name = prefab.name;
                var sh = _shUrpLit ?? _shUnlitFallback;
                foreach (var r in inner.GetComponentsInChildren<Renderer>(true))
                {
                    var mats = r.materials;
                    for (int i = 0; i < mats.Length; i++)
                    {
                        var nm = new Material(sh);
                        string mn = mats[i] != null ? mats[i].name.ToLowerInvariant() : "";
                        if (mn.Contains("gold") || mn.Contains("brass") || mn.Contains("ferrule") || mn.Contains("band"))
                        {
                            if (nm.HasProperty("_BaseColor")) nm.SetColor("_BaseColor", new Color(0.95f, 0.74f, 0.24f, 1f));
                            if (nm.HasProperty("_Metallic")) nm.SetFloat("_Metallic", 0.65f);
                            if (nm.HasProperty("_Smoothness")) nm.SetFloat("_Smoothness", 0.72f);
                            if (nm.HasProperty("_EmissionColor"))
                            {
                                nm.EnableKeyword("_EMISSION");
                                nm.SetColor("_EmissionColor", new Color(1.0f, 0.78f, 0.26f) * 0.35f);
                            }
                        }
                        else if (mn.Contains("teal") || mn.Contains("stripe") || mn.Contains("paint"))
                        {
                            if (nm.HasProperty("_BaseColor")) nm.SetColor("_BaseColor", new Color(0.18f, 0.68f, 0.64f, 1f));
                            if (nm.HasProperty("_Smoothness")) nm.SetFloat("_Smoothness", 0.45f);
                        }
                        else
                        {
                            if (_texRopeAlbedo != null && nm.HasProperty("_BaseMap")) nm.SetTexture("_BaseMap", _texRopeAlbedo);
                            if (_texRopeNormal != null && nm.HasProperty("_BumpMap"))
                            {
                                nm.SetTexture("_BumpMap", _texRopeNormal);
                                nm.EnableKeyword("_NORMALMAP");
                            }
                            if (nm.HasProperty("_BaseColor")) nm.SetColor("_BaseColor", new Color(0.84f, 0.60f, 0.34f, 1f));
                            if (nm.HasProperty("_Smoothness")) nm.SetFloat("_Smoothness", 0.38f);
                        }
                        mats[i] = nm;
                    }
                    r.materials = mats;
                }
                return go;
            }

            go = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            Object.Destroy(go.GetComponent<Collider>());
            go.transform.SetParent(parent, false);
            go.transform.localScale = isDoubleDutch ? new Vector3(0.06f, 0.16f, 0.06f) : new Vector3(0.028f, 0.08f, 0.028f);
            go.GetComponent<Renderer>().material = MakeLitLeafMat(new Color(0.76f, 0.48f, 0.24f), Color.black, 0f, 0.35f);
            return go;
        }

        // ---------------------------------------------------------------------
        // NATURAL + MAGICAL ULT VFX SPAWNERS (STREET-CHALK, LEAVES, MIST, AURA!)
        // ---------------------------------------------------------------------
        public static GameObject SpawnEarthChalkRift(Transform parent, float radius, out Material mat)
        {
            EnsureLoaded();
            mat = CreateEarthRiftMat();
            var go = MakeMeshObj("FX_Baka_OrganicEarthChalk_5m", parent, _meshUnitQuadXZ, mat);
            float sz = radius * 2.24f;
            go.transform.localScale = new Vector3(sz, 1f, sz);
            return go;
        }

        public static GameObject SpawnChalkRing(Transform parent, float radius, bool thin, Color colA, Color colB, float strength, float alpha, out Material mat)
        {
            EnsureLoaded();
            mat = CreateMistAuraMat(0f, colA, colB, strength, alpha, 4.2f, 0.15f, false);
            var go = MakeMeshObj("FX_Baka_ChalkRing", parent, thin ? _meshAimRing : _meshThinRing, mat);
            go.transform.localScale = new Vector3(radius, 1f, radius);
            return go;
        }

        public static GameObject SpawnCowChalkGlyph(Transform parent, out Material mat)
        {
            EnsureLoaded();
            mat = CreateMistAuraMat(0f, new Color(0.99f, 0.94f, 0.78f, 1f), new Color(0.94f, 0.84f, 0.56f, 1f), 1.05f, 0.84f, 5.2f, 0.1f, false);
            if (_prefabCowChalk != null)
                return InstantiateStyled("FX_Baka_CowChalkGlyph", _prefabCowChalk, parent, mat);
            return MakeMeshObj("FX_Baka_CowChalkGlyph", parent, _meshAimRing, mat);
        }

        public static GameObject SpawnChalkBakaSilhouette(Transform parent, Color bodyGold, Color rimChalk, float strength, float alpha, out Material mat)
        {
            EnsureLoaded();
            mat = CreateMistAuraMat(7f, bodyGold, rimChalk, strength, alpha, 5.2f, 0.45f, false);
            if (_prefabBakaSilhouette != null)
                return InstantiateStyled("FX_Baka_ChalkSilhouette", _prefabBakaSilhouette, parent, mat);
            var fb = MakeMeshObj("FX_Baka_ChalkSilhouetteFallback", parent, _meshSoftOrb, mat);
            fb.transform.localScale = new Vector3(0.70f, 0.56f, 0.95f);
            fb.transform.localPosition = new Vector3(0f, 0.28f, 0f);
            return fb;
        }

        public static GameObject SpawnMistSaucer(Transform parent, Color innerCol, Color outerCol, float strength, float alpha, bool hollowCenter, out Material mat)
        {
            EnsureLoaded();
            mat = CreateMistAuraMat(1f, innerCol, outerCol, strength, alpha, 4.6f, 0.55f, hollowCenter);
            if (_prefabMistSaucer != null)
                return InstantiateStyled("FX_Baka_GroundMist", _prefabMistSaucer, parent, mat);
            return MakeMeshObj("FX_Baka_GroundMist", parent, _meshUnitDiscXZ, mat);
        }

        public static GameObject SpawnAuraCurtain(Transform parent, Color botCol, Color topCol, float strength, float alpha, out Material mat)
        {
            EnsureLoaded();
            mat = CreateMistAuraMat(2f, botCol, topCol, strength, alpha, 3.0f, 0.75f, false);
            if (_prefabAuraCurtain != null)
                return InstantiateStyled("FX_Baka_SunAuraVeil", _prefabAuraCurtain, parent, mat);
            return MakeMeshObj("FX_Baka_SunAuraVeil", parent, _meshUnitDiscXZ, mat);
        }

        public static GameObject SpawnBreezeCurl(Transform parent, Color colA, Color colB, float strength, float alpha, out Material mat)
        {
            EnsureLoaded();
            mat = CreateMistAuraMat(3f, colA, colB, strength, alpha, 3.5f, 1.0f, false);
            if (_prefabBreezeCurl != null)
                return InstantiateStyled("FX_Baka_BreezeCurl", _prefabBreezeCurl, parent, mat);
            return MakeMeshObj("FX_Baka_BreezeCurl", parent, _meshDiveVeil, mat);
        }

        public static GameObject SpawnDiveWindVeil(Transform parent, Color colA, Color colB, float strength, float alpha, out Material mat)
        {
            EnsureLoaded();
            mat = CreateMistAuraMat(3f, colA, colB, strength, alpha, 4.0f, 1.35f, false);
            return MakeMeshObj("FX_Baka_DiveWindVeil", parent, _meshDiveVeil, mat);
        }

        public static GameObject SpawnSunbeamDome(Transform parent, out Material mat)
        {
            EnsureLoaded();
            mat = CreateMistAuraMat(6f, new Color(1.00f, 0.86f, 0.48f, 1f), new Color(0.98f, 0.96f, 0.90f, 1f), 1.15f, 0.24f);
            if (_prefabSunbeamDome != null)
                return InstantiateStyled("FX_Baka_SunbeamDome", _prefabSunbeamDome, parent, mat);
            return MakeMeshObj("FX_Baka_SunbeamDome", parent, _meshSoftOrb, mat);
        }

        public static GameObject SpawnDustCloud(Transform parent, Color colA, Color colB, float alpha, out Material mat)
        {
            EnsureLoaded();
            mat = CreateMistAuraMat(4f, colA, colB, 1.05f, alpha, 2.5f, 0.65f, false);
            if (_prefabDustCloud != null)
                return InstantiateStyled("FX_Baka_DustCloud", _prefabDustCloud, parent, mat);
            return MakeMeshObj("FX_Baka_DustCloud", parent, _meshSoftOrb, mat);
        }

        public static GameObject SpawnGroundAuraHalo(Transform parent, float radius, out Material mat)
        {
            EnsureLoaded();
            mat = CreateMistAuraMat(1f, new Color(1.00f, 0.68f, 0.14f, 1f), new Color(1.00f, 0.86f, 0.38f, 1f), 1.45f, 0.28f, 2.2f, 0.2f, false);
            var go = MakeMeshObj("FX_Baka_GroundAuraHalo", parent, _meshUnitDiscXZ, mat);
            go.transform.localScale = new Vector3(radius, 1f, radius);
            return go;
        }

        public static GameObject SpawnLeafOrPalay(Transform parent, int variant)
        {
            EnsureLoaded();
            bool isPalay = (variant % 4 == 0);
            GameObject prefab = isPalay ? _prefabPalay : _prefabLeaf;
            Material mat = isPalay
                ? _matPalayGold
                : (variant % 4 == 1 ? _matLeafGreen : (variant % 4 == 2 ? _matLeafTalisay : _matLeafTerracotta));
            if (prefab != null)
                return InstantiateStyled(isPalay ? "FX_Jumong_PalayBlade" : "FX_Jumong_Leaf", prefab, parent, mat);
            var fb = MakeMeshObj("FX_Jumong_LeafFallback", parent, _meshUnitQuadXZ, mat);
            fb.transform.localScale = isPalay ? new Vector3(0.045f, 1f, 0.30f) : new Vector3(0.12f, 1f, 0.24f);
            return fb;
        }

        public static GameObject SpawnEarthClod(Transform parent)
        {
            EnsureLoaded();
            if (_prefabClod != null)
                return InstantiateStyled("FX_Jumong_EarthClod", _prefabClod, parent, _matEarthClod, castShadows: true);
            var fb = MakeMeshObj("FX_Jumong_EarthClodFallback", parent, _meshSoftOrb, _matEarthClod, castShadows: true);
            fb.transform.localScale = new Vector3(0.11f, 0.06f, 0.10f);
            return fb;
        }

        public static GameObject SpawnSoftMote(Transform parent, bool gold, float radius = 0.065f)
        {
            EnsureLoaded();
            var go = MakeMeshObj("FX_Jumong_SunMote", parent, _meshSoftOrb, gold ? _matMoteGold : _matMoteIvory);
            go.transform.localScale = Vector3.one * (radius * 2f);
            return go;
        }

        /// <summary>
        /// Warm Chalk-Gold Twin Stun Halo + 4 Orbiting Glowing Alitaptap Sun-Orbs for Stunned Enemy Targets!
        /// </summary>
        public static GameObject SpawnTargetStunHalo(Transform parent, Vector3 localOffset)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Shared_JumongStunHalo");
            root.transform.SetParent(parent, false);
            root.transform.localPosition = localOffset;

            SpawnChalkRing(root.transform, 0.24f, true, new Color(1.00f, 0.80f, 0.26f), new Color(1.00f, 0.90f, 0.56f), 1.35f, 0.88f, out _).transform.localRotation = Quaternion.Euler(14f, 0f, 0f);
            var r2 = SpawnChalkRing(root.transform, 0.17f, true, new Color(0.99f, 0.95f, 0.84f), new Color(1.00f, 0.88f, 0.58f), 1.15f, 0.82f, out _);
            r2.transform.localPosition = new Vector3(0f, 0.03f, 0f);
            r2.transform.localRotation = Quaternion.Euler(-14f, 0f, 0f);

            for (int i = 0; i < 4; i++)
            {
                float ang = i * Mathf.PI * 0.5f;
                var orb = SpawnSoftMote(root.transform, i % 2 == 0, 0.044f);
                orb.transform.localPosition = new Vector3(Mathf.Cos(ang) * 0.21f, 0.02f * ((i % 2 == 0) ? 1f : -1f), Mathf.Sin(ang) * 0.21f);
            }
            return root;
        }

        /// <summary>
        /// Self-contained Figure-8 Braided Abaca Ankle Knot + Chalk Snare Ring for Snared Enemy Targets!
        /// </summary>
        public static GameObject SpawnTargetAnkleSnareFX(Transform parent, Transform footL, Transform footR)
        {
            EnsureLoaded();
            var root = new GameObject("FX_Shared_JumongAnkleSnare");
            root.transform.SetParent(parent, false);
            root.transform.localPosition = Vector3.zero;

            var comp = root.AddComponent<JumongAnkleLassoFX>();
            comp.Init(footL, footR, CreateBraidedRopeMat(new Color(0.92f, 0.78f, 0.52f, 1f)));

            SpawnChalkRing(root.transform, 0.42f, true, new Color(0.99f, 0.84f, 0.36f), new Color(0.98f, 0.94f, 0.82f), 1.25f, 0.82f, out _).transform.localPosition = new Vector3(0f, 0.025f, 0f);
            return root;
        }

        private static GameObject InstantiateStyled(string name, GameObject prefab, Transform parent, Material mat, bool castShadows = false)
        {
            // Wrap single-mesh Blender FBX prefabs in a clean identity Y-up pivot so caller rotation/localRotation
            // NEVER wipes out the FBX's -90° X Z-up->Y-up conversion!
            var wrapper = new GameObject(name);
            wrapper.transform.SetParent(parent, false);
            var inner = Object.Instantiate(prefab, wrapper.transform);
            inner.name = prefab.name;
            foreach (var r in inner.GetComponentsInChildren<Renderer>(true))
            {
                r.sharedMaterial = mat;
                r.shadowCastingMode = castShadows ? UnityEngine.Rendering.ShadowCastingMode.On : UnityEngine.Rendering.ShadowCastingMode.Off;
                r.receiveShadows = castShadows;
            }
            return wrapper;
        }

        private static GameObject MakeMeshObj(string name, Transform parent, Mesh mesh, Material mat, bool castShadows = false)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var mf = go.AddComponent<MeshFilter>();
            mf.sharedMesh = mesh;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = mat;
            mr.shadowCastingMode = castShadows ? UnityEngine.Rendering.ShadowCastingMode.On : UnityEngine.Rendering.ShadowCastingMode.Off;
            mr.receiveShadows = castShadows;
            return go;
        }

        // ---------------------------------------------------------------------
        // CLEAN PROCEDURAL HELPER MESHES (XZ Ground-Aligned, Clean UVs)
        // ---------------------------------------------------------------------
        private static Mesh BuildQuadXZ(float size)
        {
            float h = size * 0.5f;
            var m = new Mesh { name = "ME_Jumong_QuadXZ" };
            m.vertices = new[] { new Vector3(-h, 0f, -h), new Vector3(h, 0f, -h), new Vector3(h, 0f, h), new Vector3(-h, 0f, h) };
            m.normals  = new[] { Vector3.up, Vector3.up, Vector3.up, Vector3.up };
            m.uv       = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) };
            m.triangles = new[] { 0, 2, 1, 0, 3, 2 };
            m.RecalculateBounds();
            return m;
        }

        private static Mesh BuildDiscXZ(float r, int segs)
        {
            var m = new Mesh { name = "ME_Jumong_DiscXZ" };
            var verts = new Vector3[segs + 1];
            var norms = new Vector3[segs + 1];
            var uvs   = new Vector2[segs + 1];
            var tris  = new int[segs * 3];
            verts[0] = Vector3.zero; norms[0] = Vector3.up; uvs[0] = new Vector2(0.5f, 0.5f);
            for (int i = 0; i < segs; i++)
            {
                float a = (i / (float)segs) * Mathf.PI * 2f;
                verts[i + 1] = new Vector3(Mathf.Cos(a) * r, 0f, Mathf.Sin(a) * r);
                norms[i + 1] = Vector3.up;
                uvs[i + 1]   = new Vector2(0.5f + 0.5f * Mathf.Cos(a), 0.5f + 0.5f * Mathf.Sin(a));
                int next = (i + 1) % segs;
                tris[i * 3 + 0] = 0;
                tris[i * 3 + 1] = next + 1;
                tris[i * 3 + 2] = i + 1;
            }
            m.vertices = verts; m.normals = norms; m.uv = uvs; m.triangles = tris;
            m.RecalculateBounds();
            return m;
        }

        private static Mesh BuildRingXZ(float rIn, float rOut, int segs)
        {
            var m = new Mesh { name = "ME_Jumong_RingXZ" };
            int vCnt = (segs + 1) * 2;
            var verts = new Vector3[vCnt];
            var norms = new Vector3[vCnt];
            var uvs   = new Vector2[vCnt];
            var tris  = new int[segs * 6];
            for (int i = 0; i <= segs; i++)
            {
                float u = i / (float)segs;
                float a = u * Mathf.PI * 2f;
                float c = Mathf.Cos(a), s = Mathf.Sin(a);
                verts[i * 2 + 0] = new Vector3(c * rIn,  0f, s * rIn);
                verts[i * 2 + 1] = new Vector3(c * rOut, 0f, s * rOut);
                norms[i * 2 + 0] = Vector3.up;
                norms[i * 2 + 1] = Vector3.up;
                uvs[i * 2 + 0]   = new Vector2(u, 0f);
                uvs[i * 2 + 1]   = new Vector2(u, 1f);
                if (i < segs)
                {
                    int b = i * 2;
                    tris[i * 6 + 0] = b;     tris[i * 6 + 1] = b + 3; tris[i * 6 + 2] = b + 1;
                    tris[i * 6 + 3] = b;     tris[i * 6 + 4] = b + 2; tris[i * 6 + 5] = b + 3;
                }
            }
            m.vertices = verts; m.normals = norms; m.uv = uvs; m.triangles = tris;
            m.RecalculateBounds();
            return m;
        }

        private static Mesh BuildSphereMesh(float radius, int latSegs, int lonSegs)
        {
            var m = new Mesh { name = "ME_Jumong_SoftOrb" };
            var verts = new List<Vector3>();
            var norms = new List<Vector3>();
            var uvs   = new List<Vector2>();
            var tris  = new List<int>();
            for (int y = 0; y <= latSegs; y++)
            {
                float v = y / (float)latSegs;
                float phi = v * Mathf.PI;
                for (int x = 0; x <= lonSegs; x++)
                {
                    float u = x / (float)lonSegs;
                    float th = u * Mathf.PI * 2f;
                    Vector3 n = new Vector3(Mathf.Sin(phi) * Mathf.Cos(th), Mathf.Cos(phi), Mathf.Sin(phi) * Mathf.Sin(th));
                    verts.Add(n * radius);
                    norms.Add(n);
                    uvs.Add(new Vector2(u, v));
                }
            }
            int stride = lonSegs + 1;
            for (int y = 0; y < latSegs; y++)
            {
                for (int x = 0; x < lonSegs; x++)
                {
                    int a = y * stride + x;
                    int b = a + 1;
                    int c = a + stride;
                    int d = c + 1;
                    tris.Add(a); tris.Add(b); tris.Add(c);
                    tris.Add(b); tris.Add(d); tris.Add(c);
                }
            }
            m.SetVertices(verts); m.SetNormals(norms); m.SetUVs(0, uvs); m.SetTriangles(tris, 0);
            m.RecalculateBounds();
            return m;
        }

        // 3-fin silky comet wind-veil extending cleanly along -Z (trailing BEHIND forward +Z dive velocity!)
        private static Mesh BuildDiveVeilMesh(float length, float wHead, float wTail)
        {
            var m = new Mesh { name = "ME_Jumong_DiveVeil" };
            var verts = new List<Vector3>();
            var norms = new List<Vector3>();
            var uvs   = new List<Vector2>();
            var tris  = new List<int>();
            int segs = 20;
            float[] finAngles = { 0f, 60f, -60f };
            for (int fi = 0; fi < finAngles.Length; fi++)
            {
                Quaternion q = Quaternion.Euler(0f, 0f, finAngles[fi]);
                int baseV = verts.Count;
                for (int i = 0; i <= segs; i++)
                {
                    float u = i / (float)segs;
                    float z = -u * length; // Trails strictly behind +Z forward!
                    float w = Mathf.Lerp(wHead, wTail, Mathf.Pow(u, 0.65f)) * Mathf.Pow(Mathf.Sin(Mathf.Clamp(u * 1.03f, 0.04f, 0.99f) * Mathf.PI), 0.45f);
                    float sway = 0.08f * Mathf.Sin(u * Mathf.PI * 2.5f + fi * 1.9f) * u;
                    verts.Add(q * new Vector3(-w * 0.5f + sway, 0f, z));
                    verts.Add(q * new Vector3( w * 0.5f + sway, 0f, z));
                    Vector3 n = q * Vector3.up;
                    norms.Add(n); norms.Add(n);
                    uvs.Add(new Vector2(u, 0f));
                    uvs.Add(new Vector2(u, 1f));
                    if (i < segs)
                    {
                        int b = baseV + i * 2;
                        tris.Add(b); tris.Add(b + 2); tris.Add(b + 1);
                        tris.Add(b + 1); tris.Add(b + 2); tris.Add(b + 3);
                    }
                }
            }
            m.SetVertices(verts); m.SetNormals(norms); m.SetUVs(0, uvs); m.SetTriangles(tris, 0);
            m.RecalculateBounds();
            return m;
        }
    }

    /// <summary>
    /// Live Figure-8 braided abaca rope binding both ankles of a snared enemy target in real time!
    /// Matches Blender SM_FX_Shared_RopeLasso 1:1 as the snared target hobbles!
    /// </summary>
    public class JumongAnkleLassoFX : MonoBehaviour
    {
        private Transform _footL;
        private Transform _footR;
        private LineRenderer _lr;
        private const int Pts = 36;
        private readonly Vector3[] _buf = new Vector3[Pts];

        public void Init(Transform footL, Transform footR, Material ropeMat)
        {
            _footL = footL;
            _footR = footR;
            _lr = gameObject.AddComponent<LineRenderer>();
            _lr.useWorldSpace = true;
            _lr.loop = true;
            _lr.positionCount = Pts;
            _lr.startWidth = 0.026f;
            _lr.endWidth = 0.026f;
            _lr.numCapVertices = 4;
            _lr.numCornerVertices = 4;
            _lr.material = ropeMat;
            _lr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            _lr.receiveShadows = false;
        }

        private void LateUpdate()
        {
            if (_lr == null) return;
            Vector3 pL = _footL != null ? _footL.position + Vector3.up * 0.06f : transform.position + transform.right * -0.10f + Vector3.up * 0.10f;
            Vector3 pR = _footR != null ? _footR.position + Vector3.up * 0.06f : transform.position + transform.right *  0.10f + Vector3.up * 0.10f;
            Vector3 mid = (pL + pR) * 0.5f;
            Vector3 axis = pR - pL;
            float halfSep = Mathf.Clamp(axis.magnitude * 0.5f, 0.07f, 0.34f);
            Vector3 right = axis.sqrMagnitude > 1e-5f ? axis.normalized : transform.right;
            Vector3 fwd = Vector3.Cross(Vector3.up, right).normalized;
            if (fwd.sqrMagnitude < 1e-4f) fwd = transform.forward;

            // Dual wrap Figure-8 knot around both ankles!
            for (int i = 0; i < Pts; i++)
            {
                float t = (i / (float)Pts) * Mathf.PI * 2f;
                float rX = (halfSep + 0.068f) * Mathf.Cos(t);
                float rZ = 0.088f * Mathf.Sin(t * 2f) + 0.022f * Mathf.Sin(t);
                float rY = 0.024f * Mathf.Sin(t * 3f + Time.time * 4f);
                _buf[i] = mid + right * rX + fwd * rZ + Vector3.up * rY;
            }
            _lr.SetPositions(_buf);
        }
    }
}
