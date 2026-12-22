using System.Collections.Generic;
using UnityEngine;

namespace Kalyeah.Playtest
{
    /// <summary>
    /// Interactive Water Physics Zone for KALYEAH! BLEND (Estero Canal, Plaza '94 Fountain, Panaderia Poso).
    /// Provides:
    /// - Exact geometric water queries for CharacterController wading/buoyancy/drag & downstream Estero flow
    /// - Exact surface raycast intersection for SlingshotProjectile water splashes
    /// - Zero-GC pooled stylized foam ripple rings & upward splash droplet plumes
    /// - Live MaterialPropertyBlock ripple uniforms pushed straight to BlendStylizedWaterURP.shader
    /// - Synthesized procedural water audio (plunge splash, wading slosh steps, pebble bloop!)
    /// - Subtle aqua underwater tint if the TPS camera ever dips below surfaceY
    /// </summary>
    public class BlendWaterZone : MonoBehaviour
    {
        public static readonly List<BlendWaterZone> ActiveZones = new List<BlendWaterZone>(8);

        [Header("Water Volume Bounds (World Space)")]
        public string zoneName = "Estero";
        public Vector3 boundsCenter;
        public Vector3 boundsSize = new Vector3(6f, 1.5f, 15f);
        public float surfaceY = -1.30f;
        public float bedY = -1.50f;

        [Header("Water Physics Tuning")]
        [Tooltip("Gentle water current push in m/s (e.g., Estero canal flow).")]
        public Vector3 flowVelocity = Vector3.zero;
        [Range(0.35f, 1.0f)] public float shallowMoveMultiplier = 0.72f;
        [Range(0.30f, 0.9f)] public float deepMoveMultiplier = 0.56f;
        [Range(0.55f, 1.0f)] public float jumpMultiplier = 0.86f;

        [Header("Linked Visual Water Renderer (for Live Shader Ripples)")]
        public Renderer waterSurfaceRenderer;

        private MaterialPropertyBlock _mpb;
        private static readonly int PropInteractiveRipple = Shader.PropertyToID("_InteractiveRipple");
        private static readonly int PropProjectileRipple  = Shader.PropertyToID("_ProjectileRipple");

        // Shared Zero-GC Pooled Stylized Water FX (Rings + Droplets)
        private const int RING_POOL_SIZE = 24;
        private const int DROP_POOL_SIZE = 56;
        private static Transform _fxRoot;
        private static GameObject[] _ringPool;
        private static float[] _ringStart;
        private static float[] _ringDur;
        private static float[] _ringMaxScale;
        private static int _ringCursor;

        private static GameObject[] _dropPool;
        private static Vector3[] _dropVel;
        private static float[] _dropDieAt;
        private static float[] _dropSurfaceY;
        private static int _dropCursor;

        private static Material _ringMat;
        private static Material _dropMat;
        private static Mesh _ringMesh;
        private static Texture2D _underwaterTex;
        private static int _lastFxTickFrame = -1;

        private void OnEnable()
        {
            if (!ActiveZones.Contains(this))
                ActiveZones.Add(this);
            if (_mpb == null)
                _mpb = new MaterialPropertyBlock();
        }

        private void OnDisable()
        {
            ActiveZones.Remove(this);
        }

        public bool ContainsXZ(Vector3 worldPos, float pad = 0.0f)
        {
            float hx = boundsSize.x * 0.5f + pad;
            float hz = boundsSize.z * 0.5f + pad;
            return Mathf.Abs(worldPos.x - boundsCenter.x) <= hx &&
                   Mathf.Abs(worldPos.z - boundsCenter.z) <= hz;
        }

        /// <summary>
        /// Exact deterministic query for whether a character's feet are in any water zone.
        /// Works reliably even when standing completely still (unlike OnTriggerStay on CharacterController).
        /// </summary>
        public static bool QueryWaterAt(Vector3 feetWorldPos, out BlendWaterZone hitZone, out float submergedDepth)
        {
            for (int i = 0; i < ActiveZones.Count; i++)
            {
                var z = ActiveZones[i];
                if (z == null || !z.isActiveAndEnabled) continue;
                if (!z.ContainsXZ(feetWorldPos, 0.08f)) continue;
                if (feetWorldPos.y <= z.surfaceY + 0.03f && feetWorldPos.y >= z.bedY - 0.65f)
                {
                    hitZone = z;
                    submergedDepth = Mathf.Max(0f, z.surfaceY - feetWorldPos.y);
                    return true;
                }
            }
            hitZone = null;
            submergedDepth = 0f;
            return false;
        }

        /// <summary>
        /// Exact segment-vs-water-surface intersection for slingshot pebbles!
        /// </summary>
        public static bool RaycastWaterSurface(Vector3 p0, Vector3 p1, out BlendWaterZone hitZone, out Vector3 hitPoint)
        {
            float bestT = 2f;
            hitZone = null;
            hitPoint = Vector3.zero;
            float dy = p1.y - p0.y;

            for (int i = 0; i < ActiveZones.Count; i++)
            {
                var z = ActiveZones[i];
                if (z == null || !z.isActiveAndEnabled) continue;

                // Crossing water plane from above OR traveling inside water!
                bool crossesDown = p0.y >= z.surfaceY && p1.y <= z.surfaceY && Mathf.Abs(dy) > 1e-5f;
                if (!crossesDown) continue;

                float t = (z.surfaceY - p0.y) / dy;
                if (t < 0f || t > 1f || t >= bestT) continue;
                Vector3 pt = Vector3.Lerp(p0, p1, t);
                if (z.ContainsXZ(pt, 0.04f))
                {
                    bestT = t;
                    hitZone = z;
                    hitPoint = pt;
                }
            }
            return hitZone != null;
        }

        public float ComputeMoveMultiplier(float submergedDepth)
        {
            float depth01 = Mathf.Clamp01((submergedDepth - 0.04f) / 0.36f);
            return Mathf.Lerp(shallowMoveMultiplier, deepMoveMultiplier, depth01);
        }

        public void TriggerPlayerSplash(Vector3 worldPos, float impactIntensity01, bool isBigEntry)
        {
            impactIntensity01 = Mathf.Clamp01(impactIntensity01);
            Vector3 surfPos = new Vector3(worldPos.x, surfaceY, worldPos.z);

            PushShaderRipple(PropInteractiveRipple, surfPos, Mathf.Lerp(0.55f, 1.35f, impactIntensity01));
            SpawnRippleRing(surfPos, Mathf.Lerp(0.52f, 1.25f, impactIntensity01), Mathf.Lerp(0.55f, 0.95f, impactIntensity01));
            if (isBigEntry)
                SpawnRippleRing(surfPos, Mathf.Lerp(0.85f, 1.75f, impactIntensity01), 1.15f);

            int dropCount = isBigEntry ? Mathf.RoundToInt(Mathf.Lerp(9f, 18f, impactIntensity01)) : Mathf.RoundToInt(Mathf.Lerp(4f, 8f, impactIntensity01));
            float upSpeed = isBigEntry ? Mathf.Lerp(2.4f, 4.4f, impactIntensity01) : Mathf.Lerp(1.1f, 2.2f, impactIntensity01);
            float spread  = isBigEntry ? Mathf.Lerp(1.1f, 2.2f, impactIntensity01) : Mathf.Lerp(0.6f, 1.25f, impactIntensity01);
            SpawnDropletBurst(surfPos, dropCount, upSpeed, spread, isBigEntry ? 0.068f : 0.046f);

            if (isBigEntry)
                WaterAudioSynth.PlaySplashEntry(surfPos, impactIntensity01);
            else
                WaterAudioSynth.PlayWadeStep(surfPos, impactIntensity01);
        }

        public void TriggerProjectileSplash(Vector3 hitPos, float charge01)
        {
            Vector3 surfPos = new Vector3(hitPos.x, surfaceY, hitPos.z);
            PushShaderRipple(PropProjectileRipple, surfPos, Mathf.Lerp(0.85f, 1.50f, charge01));
            SpawnRippleRing(surfPos, Mathf.Lerp(0.65f, 1.35f, charge01), 0.85f);
            SpawnRippleRing(surfPos, Mathf.Lerp(1.05f, 1.85f, charge01), 1.15f);
            SpawnDropletBurst(surfPos, Mathf.RoundToInt(Mathf.Lerp(8f, 14f, charge01)),
                Mathf.Lerp(2.6f, 4.8f, charge01), Mathf.Lerp(0.75f, 1.45f, charge01), Mathf.Lerp(0.048f, 0.068f, charge01));
            WaterAudioSynth.PlayPebblePlop(surfPos, charge01);
        }

        private void PushShaderRipple(int propId, Vector3 surfPos, float intensity)
        {
            if (waterSurfaceRenderer == null) return;
            if (_mpb == null) _mpb = new MaterialPropertyBlock();
            waterSurfaceRenderer.GetPropertyBlock(_mpb);
            _mpb.SetVector(propId, new Vector4(surfPos.x, surfPos.z, Time.time, intensity));
            waterSurfaceRenderer.SetPropertyBlock(_mpb);
        }

        private void Update()
        {
            TickSharedWaterFx();
        }

        private void OnGUI()
        {
            // Subtle translucent aqua overlay ONLY if the TPS camera itself dips underwater
            if (ActiveZones.Count == 0 || ActiveZones[0] != this) return;
            var cam = Camera.main;
            if (cam == null) return;
            Vector3 cp = cam.transform.position;
            bool camUnderwater = false;
            for (int i = 0; i < ActiveZones.Count; i++)
            {
                var z = ActiveZones[i];
                if (z != null && z.ContainsXZ(cp, 0.05f) && cp.y < z.surfaceY - 0.02f && cp.y > z.bedY - 0.5f)
                {
                    camUnderwater = true;
                    break;
                }
            }
            if (!camUnderwater) return;
            if (_underwaterTex == null)
            {
                _underwaterTex = new Texture2D(1, 1, TextureFormat.RGBA32, false);
                _underwaterTex.SetPixel(0, 0, new Color(0.10f, 0.52f, 0.62f, 0.34f));
                _underwaterTex.Apply();
            }
            GUI.DrawTexture(new Rect(0f, 0f, Screen.width, Screen.height), _underwaterTex);
        }

        // =========================================================================
        // Zero-GC Pooled Ripple Rings & Stylized Splash Droplets
        // =========================================================================
        private static void EnsureFxPool()
        {
            if (_fxRoot != null && _ringPool != null && _dropPool != null) return;

            var rootGo = new GameObject("Kalyeah_WaterSplashPool");
            _fxRoot = rootGo.transform;

            Shader unlit = Shader.Find("Universal Render Pipeline/Unlit");
            if (unlit == null) unlit = Shader.Find("Sprites/Default");

            _ringMat = new Material(unlit) { name = "MAT_WaterRippleRing" };
            ConfigureTransparentUnlit(_ringMat, new Color(0.92f, 0.99f, 1.0f, 0.72f));

            _dropMat = new Material(unlit) { name = "MAT_WaterSplashDrop" };
            ConfigureTransparentUnlit(_dropMat, new Color(0.86f, 0.97f, 1.0f, 0.88f));

            _ringMesh = BuildAnnulusMesh(28, 0.76f, 1.0f);

            _ringPool = new GameObject[RING_POOL_SIZE];
            _ringStart = new float[RING_POOL_SIZE];
            _ringDur = new float[RING_POOL_SIZE];
            _ringMaxScale = new float[RING_POOL_SIZE];
            _ringCursor = 0;

            for (int i = 0; i < RING_POOL_SIZE; i++)
            {
                var go = new GameObject($"WaterRipple_{i:00}");
                go.transform.SetParent(_fxRoot, false);
                var mf = go.AddComponent<MeshFilter>();
                mf.sharedMesh = _ringMesh;
                var mr = go.AddComponent<MeshRenderer>();
                mr.sharedMaterial = _ringMat;
                mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                mr.receiveShadows = false;
                go.SetActive(false);
                _ringPool[i] = go;
            }

            _dropPool = new GameObject[DROP_POOL_SIZE];
            _dropVel = new Vector3[DROP_POOL_SIZE];
            _dropDieAt = new float[DROP_POOL_SIZE];
            _dropSurfaceY = new float[DROP_POOL_SIZE];
            _dropCursor = 0;

            for (int i = 0; i < DROP_POOL_SIZE; i++)
            {
                var go = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                go.name = $"WaterDrop_{i:00}";
                go.transform.SetParent(_fxRoot, false);
                var col = go.GetComponent<Collider>();
                if (col != null) Destroy(col);
                var mr = go.GetComponent<MeshRenderer>();
                if (mr != null)
                {
                    mr.sharedMaterial = _dropMat;
                    mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                    mr.receiveShadows = false;
                }
                go.SetActive(false);
                _dropPool[i] = go;
            }
        }

        private static void ConfigureTransparentUnlit(Material m, Color col)
        {
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", col);
            if (m.HasProperty("_Color")) m.SetColor("_Color", col);
            if (m.HasProperty("_Surface")) m.SetFloat("_Surface", 1f);
            if (m.HasProperty("_Blend")) m.SetFloat("_Blend", 0f);
            m.SetInt("_SrcBlend", (int)UnityEngine.Rendering.BlendMode.SrcAlpha);
            m.SetInt("_DstBlend", (int)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
            m.SetInt("_ZWrite", 0);
            m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            m.renderQueue = (int)UnityEngine.Rendering.RenderQueue.Transparent + 10;
        }

        private static Mesh BuildAnnulusMesh(int segs, float innerR, float outerR)
        {
            var mesh = new Mesh { name = "Mesh_WaterRippleRing" };
            var verts = new Vector3[segs * 2];
            var tris = new int[segs * 6];
            for (int i = 0; i < segs; i++)
            {
                float a = (i / (float)segs) * Mathf.PI * 2f;
                float c = Mathf.Cos(a);
                float s = Mathf.Sin(a);
                verts[i * 2]     = new Vector3(c * innerR, 0f, s * innerR);
                verts[i * 2 + 1] = new Vector3(c * outerR, 0f, s * outerR);

                int next = (i + 1) % segs;
                int t = i * 6;
                tris[t]     = i * 2;
                tris[t + 1] = i * 2 + 1;
                tris[t + 2] = next * 2 + 1;
                tris[t + 3] = i * 2;
                tris[t + 4] = next * 2 + 1;
                tris[t + 5] = next * 2;
            }
            mesh.vertices = verts;
            mesh.triangles = tris;
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            return mesh;
        }

        private static void SpawnRippleRing(Vector3 surfPos, float maxRadius, float duration)
        {
            EnsureFxPool();
            int idx = _ringCursor;
            _ringCursor = (_ringCursor + 1) % RING_POOL_SIZE;
            var go = _ringPool[idx];
            if (go == null) return;
            go.transform.position = surfPos + Vector3.up * 0.018f;
            go.transform.localScale = Vector3.one * 0.10f;
            _ringStart[idx] = Time.time;
            _ringDur[idx] = Mathf.Max(0.25f, duration);
            _ringMaxScale[idx] = maxRadius;
            go.SetActive(true);
        }

        private static void SpawnDropletBurst(Vector3 surfPos, int count, float upSpeed, float radialSpread, float size)
        {
            EnsureFxPool();
            for (int k = 0; k < count; k++)
            {
                int idx = _dropCursor;
                _dropCursor = (_dropCursor + 1) % DROP_POOL_SIZE;
                var go = _dropPool[idx];
                if (go == null) continue;

                float ang = (k / (float)Mathf.Max(1, count)) * Mathf.PI * 2f + Random.Range(-0.35f, 0.35f);
                float spd = radialSpread * Random.Range(0.45f, 1.15f);
                float vy  = upSpeed * Random.Range(0.65f, 1.20f);
                float sc  = size * Random.Range(0.65f, 1.35f);

                go.transform.position = surfPos + new Vector3(Mathf.Cos(ang) * 0.08f, 0.04f, Mathf.Sin(ang) * 0.08f);
                go.transform.localScale = new Vector3(sc, sc * 1.45f, sc);
                _dropVel[idx] = new Vector3(Mathf.Cos(ang) * spd, vy, Mathf.Sin(ang) * spd);
                _dropSurfaceY[idx] = surfPos.y;
                _dropDieAt[idx] = Time.time + Random.Range(0.38f, 0.72f);
                go.SetActive(true);
            }
        }

        public static void TickSharedWaterFx()
        {
            if (_lastFxTickFrame == Time.frameCount) return;
            _lastFxTickFrame = Time.frameCount;
            if (_ringPool == null || _dropPool == null) return;

            float now = Time.time;
            float dt = Time.deltaTime;

            for (int i = 0; i < RING_POOL_SIZE; i++)
            {
                var go = _ringPool[i];
                if (go == null || !go.activeSelf) continue;
                float u = (now - _ringStart[i]) / _ringDur[i];
                if (u >= 1f)
                {
                    go.SetActive(false);
                }
                else
                {
                    float ease = 1f - (1f - u) * (1f - u);
                    float r = Mathf.Lerp(0.10f, _ringMaxScale[i], ease);
                    float thin = Mathf.Lerp(1.0f, 0.15f, u);
                    go.transform.localScale = new Vector3(r, thin, r);
                }
            }

            for (int i = 0; i < DROP_POOL_SIZE; i++)
            {
                var go = _dropPool[i];
                if (go == null || !go.activeSelf) continue;
                if (now >= _dropDieAt[i])
                {
                    go.SetActive(false);
                    continue;
                }
                _dropVel[i].y -= 14.5f * dt;
                go.transform.position += _dropVel[i] * dt;
                if (go.transform.position.y < _dropSurfaceY[i] - 0.04f && _dropVel[i].y < 0f)
                {
                    go.SetActive(false);
                }
                else
                {
                    go.transform.localScale = Vector3.Lerp(go.transform.localScale, Vector3.zero, dt * 2.4f);
                }
            }
        }
    }

    public static class WaterAudioSynth
    {
        private const int SR = 22050;
        private static AudioClip _clipSplashEntry;
        private static AudioClip _clipWadeStep;
        private static AudioClip _clipPebblePlop;

        private static void EnsureClips()
        {
            if (_clipSplashEntry != null) return;
            _clipSplashEntry = BuildSplashEntryClip();
            _clipWadeStep    = BuildWadeStepClip();
            _clipPebblePlop  = BuildPebblePlopClip();
        }

        public static void PlaySplashEntry(Vector3 pos, float intensity01)
        {
            EnsureClips();
            AudioSource.PlayClipAtPoint(_clipSplashEntry, pos, Mathf.Lerp(0.45f, 0.92f, intensity01));
        }

        public static void PlayWadeStep(Vector3 pos, float speed01)
        {
            EnsureClips();
            AudioSource.PlayClipAtPoint(_clipWadeStep, pos, Mathf.Lerp(0.24f, 0.56f, speed01));
        }

        public static void PlayPebblePlop(Vector3 pos, float charge01)
        {
            EnsureClips();
            AudioSource.PlayClipAtPoint(_clipPebblePlop, pos, Mathf.Lerp(0.48f, 0.85f, charge01));
        }

        private static AudioClip BuildSplashEntryClip()
        {
            int n = (int)(SR * 0.48f);
            float[] buf = new float[n];
            uint seed = 0x5A1A54;
            float lp = 0f;
            float lp2 = 0f;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / n;
                float sec = (float)i / SR;
                seed = seed * 1664525u + 1013904223u;
                float white = ((seed >> 9) / 8388608f) * 2f - 1f;
                // Smooth low-pass sweep for authentic liquid plunge + spray!
                float cut = Mathf.Lerp(0.32f, 0.06f, t);
                lp += (white - lp) * cut;
                lp2 += (lp - lp2) * (cut * 1.4f);
                float plunge = Mathf.Sin(2f * Mathf.PI * Mathf.Lerp(210f, 75f, t) * sec) * Mathf.Exp(-t * 9.5f);
                float env = Mathf.Sin(Mathf.Min(1f, t * 12f) * Mathf.PI * 0.5f) * Mathf.Exp(-t * 4.2f);
                buf[i] = Mathf.Clamp((lp2 * 1.65f + plunge * 0.45f) * env, -0.95f, 0.95f);
            }
            return MakeClip("SFX_Water_SplashEntry", buf);
        }

        private static AudioClip BuildWadeStepClip()
        {
            int n = (int)(SR * 0.24f);
            float[] buf = new float[n];
            uint seed = 0x91ADE1;
            float lp = 0f;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / n;
                seed = seed * 1664525u + 1013904223u;
                float white = ((seed >> 9) / 8388608f) * 2f - 1f;
                lp += (white - lp) * Mathf.Lerp(0.24f, 0.08f, t);
                float env = Mathf.Sin(t * Mathf.PI) * Mathf.Exp(-t * 3.8f);
                buf[i] = Mathf.Clamp(lp * 1.5f * env, -0.90f, 0.90f);
            }
            return MakeClip("SFX_Water_WadeStep", buf);
        }

        private static AudioClip BuildPebblePlopClip()
        {
            int n = (int)(SR * 0.26f);
            float[] buf = new float[n];
            float phase = 0f;
            uint seed = 0xB100B1;
            float lp = 0f;
            for (int i = 0; i < n; i++)
            {
                float t = (float)i / n;
                // Classic rising-pitch bubble bloop!
                float freq = Mathf.Lerp(320f, 920f, Mathf.Pow(t, 0.65f));
                phase += 2f * Mathf.PI * freq / SR;
                float bloop = Mathf.Sin(phase) * Mathf.Exp(-t * 14f);
                seed = seed * 1664525u + 1013904223u;
                float white = ((seed >> 9) / 8388608f) * 2f - 1f;
                lp += (white - lp) * 0.16f;
                float spray = lp * Mathf.Exp(-t * 9.0f) * 0.55f;
                buf[i] = Mathf.Clamp(bloop * 0.72f + spray, -0.95f, 0.95f);
            }
            return MakeClip("SFX_Water_PebblePlop", buf);
        }

        private static AudioClip MakeClip(string name, float[] samples)
        {
            var clip = AudioClip.Create(name, samples.Length, 1, SR, false);
            clip.SetData(samples, 0);
            return clip;
        }
    }
}
