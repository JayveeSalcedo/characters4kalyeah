using System.Collections.Generic;
using UnityEngine;

namespace Branch.Gameplay
{
    /// <summary>
    /// V5 Zero-GC Living World Ambient Motion (#191 P0-5):
    /// - Smoothly glides the elevated LRT-1 2-car train across the extended viaduct (Z = -26..+74) with Carriedo dwell.
    /// - Gently bobs Estero de Binondo Casco barges on the canal water (+-3.5cm heave, +-1.1 deg roll/pitch).
    /// - Gently sways draped colonial/market banners in the Manila Bay dusk breeze (+-1.8 deg).
    /// - Runs 1 pooled lightweight ambient golden-hour dust/mist ParticleSystem (32 max particles, 1 DC, 0 extra textures).
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class BranchLivingWorldMotion : MonoBehaviour
    {
        [Header("LRT-1 Passing Train (V6 Clamped to Operational Carriedo Turnback Z=14..54, Buffer @ 69m)")]
        public float trainMinZ = 14f;
        public float trainMaxZ = 54f;
        public float trainCycleDuration = 28f;
        public float trainStationDwellZ = 22f;

        [Header("Estero Casco Barge Bob")]
        public float bargeHeaveAmp = 0.035f;
        public float bargeRollDeg = 1.15f;
        public float bargePitchDeg = 0.65f;

        [Header("Draped Banner Breeze")]
        public float bannerSwayDeg = 1.8f;

        [Header("Ambient Dusk Dust Motes")]
        public bool spawnAmbientDustMotes = true;

        private struct BobEntry
        {
            public Transform tr;
            public Vector3 basePos;
            public Quaternion baseRot;
            public float phase;
        }

        private Transform m_LrtTrain;
        private Vector3 m_TrainBasePos;
        private readonly List<BobEntry> m_Barges = new List<BobEntry>(4);
        private readonly List<BobEntry> m_Banners = new List<BobEntry>(6);
        private ParticleSystem m_DustPs;
        private Texture2D m_SoftDiscTex;
        private Material m_DustMat;

        private void Start()
        {
            if (!Application.isPlaying)
                return;

            BindSceneActors();
            if (spawnAmbientDustMotes)
                SpawnAmbientDustMotes();
        }

        private void OnDestroy()
        {
            if (m_DustMat != null) Destroy(m_DustMat);
            if (m_SoftDiscTex != null) Destroy(m_SoftDiscTex);
        }

        private void BindSceneActors()
        {
            m_Barges.Clear();
            m_Banners.Clear();
            m_LrtTrain = null;

            GameObject artRoot = GameObject.Find("BRANCH_V3_WorldArt");
            if (artRoot == null) return;

            Transform[] all = artRoot.GetComponentsInChildren<Transform>(false);
            for (int i = 0; i < all.Length; i++)
            {
                Transform t = all[i];
                if (t == null) continue;
                string n = t.name;

                if (m_LrtTrain == null && n.IndexOf("LRT1_Train_2Car", System.StringComparison.OrdinalIgnoreCase) >= 0)
                {
                    m_LrtTrain = t;
                    m_TrainBasePos = t.position;
                }
                else if (n.IndexOf("CascoBarge", System.StringComparison.OrdinalIgnoreCase) >= 0)
                {
                    m_Barges.Add(new BobEntry
                    {
                        tr = t,
                        basePos = t.position,
                        baseRot = t.rotation,
                        phase = m_Barges.Count * 1.9f
                    });
                }
                else if (n.IndexOf("DrapedBanner", System.StringComparison.OrdinalIgnoreCase) >= 0)
                {
                    m_Banners.Add(new BobEntry
                    {
                        tr = t,
                        basePos = t.position,
                        baseRot = t.rotation,
                        phase = m_Banners.Count * 1.37f
                    });
                }
            }
        }

        private void Update()
        {
            if (!Application.isPlaying)
                return;

            float t = Time.time;

            // 1. LRT-1 Train passby along extended Carriedo viaduct (smooth station approach, dwell, departure)
            if (m_LrtTrain != null)
            {
                float u = (t / Mathf.Max(6f, trainCycleDuration)) % 1f;
                float z;
                if (u < 0.38f)
                {
                    float s = SmoothStep01(u / 0.38f);
                    z = Mathf.Lerp(trainMinZ, trainStationDwellZ, s);
                }
                else if (u < 0.56f)
                {
                    z = trainStationDwellZ;
                }
                else if (u < 0.92f)
                {
                    float s = SmoothStep01((u - 0.56f) / 0.36f);
                    z = Mathf.Lerp(trainStationDwellZ, trainMaxZ, s);
                }
                else
                {
                    // Return off-horizon glide
                    float s = SmoothStep01((u - 0.92f) / 0.08f);
                    z = Mathf.Lerp(trainMaxZ, trainMinZ, s);
                }
                m_LrtTrain.position = new Vector3(m_TrainBasePos.x, m_TrainBasePos.y, z);
            }

            // 2. Gentle Estero Casco Barge water heave & roll
            for (int i = 0; i < m_Barges.Count; i++)
            {
                BobEntry b = m_Barges[i];
                if (b.tr == null) continue;
                float heave = Mathf.Sin(t * 1.15f + b.phase) * bargeHeaveAmp;
                float roll = Mathf.Sin(t * 0.85f + b.phase + 0.7f) * bargeRollDeg;
                float pitch = Mathf.Cos(t * 0.70f + b.phase) * bargePitchDeg;
                b.tr.position = b.basePos + new Vector3(0f, heave, 0f);
                b.tr.rotation = b.baseRot * Quaternion.Euler(pitch, 0f, roll);
            }

            // 3. Gentle Manila Bay dusk breeze on draped banners
            for (int i = 0; i < m_Banners.Count; i++)
            {
                BobEntry b = m_Banners[i];
                if (b.tr == null) continue;
                float sway = (Mathf.Sin(t * 1.65f + b.phase) * 0.65f + Mathf.Sin(t * 3.1f + b.phase) * 0.35f) * bannerSwayDeg;
                b.tr.rotation = b.baseRot * Quaternion.Euler(sway, 0f, sway * 0.35f);
            }
        }

        private void SpawnAmbientDustMotes()
        {
            if (m_DustPs != null) return;

            var psGo = new GameObject("__AmbientDuskDustMotes_V5");
            psGo.transform.SetParent(transform, false);
            psGo.transform.position = new Vector3(-4f, 3.2f, 2f);

            m_DustPs = psGo.AddComponent<ParticleSystem>();
            var main = m_DustPs.main;
            main.loop = true;
            main.maxParticles = 36;
            main.startLifetime = new ParticleSystem.MinMaxCurve(6f, 10f);
            main.startSpeed = new ParticleSystem.MinMaxCurve(0.12f, 0.32f);
            main.startSize = new ParticleSystem.MinMaxCurve(0.05f, 0.13f);
            main.startColor = new Color(1.0f, 0.88f, 0.68f, 0.28f);
            main.simulationSpace = ParticleSystemSimulationSpace.World;

            var emission = m_DustPs.emission;
            emission.rateOverTime = 4.5f;

            var shape = m_DustPs.shape;
            shape.shapeType = ParticleSystemShapeType.Box;
            shape.scale = new Vector3(54f, 5.5f, 58f);

            var colOverLife = m_DustPs.colorOverLifetime;
            colOverLife.enabled = true;
            var grad = new Gradient();
            grad.SetKeys(
                new[] { new GradientColorKey(new Color(1f, 0.90f, 0.72f), 0f), new GradientColorKey(new Color(1f, 0.84f, 0.64f), 1f) },
                new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(0.32f, 0.25f), new GradientAlphaKey(0.32f, 0.75f), new GradientAlphaKey(0f, 1f) }
            );
            colOverLife.color = new ParticleSystem.MinMaxGradient(grad);

            var rend = psGo.GetComponent<ParticleSystemRenderer>();
            if (rend != null)
            {
                m_SoftDiscTex = BuildSoftCircleTex16();
                Shader sh = Shader.Find("Universal Render Pipeline/Particles/Unlit") ?? Shader.Find("Particles/Standard Unlit");
                if (sh != null)
                {
                    m_DustMat = new Material(sh);
                    if (m_DustMat.HasProperty("_BaseMap")) m_DustMat.SetTexture("_BaseMap", m_SoftDiscTex);
                    if (m_DustMat.HasProperty("_MainTex")) m_DustMat.SetTexture("_MainTex", m_SoftDiscTex);
                    if (m_DustMat.HasProperty("_Surface")) m_DustMat.SetFloat("_Surface", 1f);
                    if (m_DustMat.HasProperty("_Blend")) m_DustMat.SetFloat("_Blend", 2f); // Additive glow
                    m_DustMat.SetInt("_SrcBlend", (int)UnityEngine.Rendering.BlendMode.SrcAlpha);
                    m_DustMat.SetInt("_DstBlend", (int)UnityEngine.Rendering.BlendMode.One);
                    m_DustMat.SetInt("_ZWrite", 0);
                    m_DustMat.renderQueue = 3012;
                    rend.sharedMaterial = m_DustMat;
                }
                rend.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                rend.receiveShadows = false;
            }
            m_DustPs.Play();
        }

        private static Texture2D BuildSoftCircleTex16()
        {
            var tex = new Texture2D(16, 16, TextureFormat.RGBA32, false);
            tex.wrapMode = TextureWrapMode.Clamp;
            var px = new Color32[256];
            for (int y = 0; y < 16; y++)
            {
                for (int x = 0; x < 16; x++)
                {
                    float dx = (x + 0.5f) / 8f - 1f;
                    float dy = (y + 0.5f) / 8f - 1f;
                    float r = Mathf.Sqrt(dx * dx + dy * dy);
                    float a = Mathf.Clamp01(1f - r);
                    a *= a;
                    px[y * 16 + x] = new Color32(255, 255, 255, (byte)Mathf.RoundToInt(a * 255f));
                }
            }
            tex.SetPixels32(px);
            tex.Apply(false, true);
            return tex;
        }

        private static float SmoothStep01(float x)
        {
            x = Mathf.Clamp01(x);
            return x * x * (3f - 2f * x);
        }
    }
}
