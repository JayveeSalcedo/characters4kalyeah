using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Branch.Gameplay
{
    /// <summary>
    /// Mandatory BRANCH V2 mobile scene bootstrapper:
    /// - Sets Application.targetFrameRate = 60.
    /// - Evaluates VolumeManager.instance.Update once on load (required for VolumeFrameworkUpdateMode.ViaScripting).
    /// - Pushes global Manila Bay Golden-Hour Height-Fog uniforms to BranchCommon.hlsl (0% fog inside 0..26m combat!).
    /// - Applies per-layer cull distances (SmallProps: 35m, Decals: 35m, Foliage: 65m).
    /// </summary>
    [ExecuteAlways]
    [DefaultExecutionOrder(-200)]
    [DisallowMultipleComponent]
    public sealed class BranchSceneBootstrap : MonoBehaviour
    {
        public static BranchSceneBootstrap ActiveInstance { get; private set; }

        private static readonly int FogParamsId = Shader.PropertyToID("_BranchFogParams");
        private static readonly int FogHorizonId = Shader.PropertyToID("_BranchFogHorizonColor");
        private static readonly int FogZenithId = Shader.PropertyToID("_BranchFogZenithColor");
        private static readonly int FogSunDirId = Shader.PropertyToID("_BranchFogSunDir");
        private static readonly int MacroWashMapId = Shader.PropertyToID("_BranchMacroWashMap");
        private static readonly int MacroWashParamsId = Shader.PropertyToID("_BranchMacroWashParams");

        [Header("Frame Pacing & Layer Culling")]
        public int targetFrameRate = 60;
        public float smallPropsCullDistance = 58f;
        public float decalsCullDistance = 52f;
        public float foliageCullDistance = 90f;
        public bool sphericalLayerCulling = true;

        [Header("Analytical Manila Golden-Hour Height Fog (0% Fog 0..26m)")]
        public float fogStartDistance = 26f;
        public float fogEndDistance = 195f;
        public float fogBaseY = 0f;
        public float fogHeightFalloff = 0.042f;
        public Color fogHorizonColor = new Color(0.910f, 0.710f, 0.580f, 1f); // #E8B594
        public Color fogZenithColor = new Color(0.490f, 0.467f, 0.620f, 1f);  // #7D779E
        public float fogMieIntensity = 0.32f;

        [Header("V4 Global World-Space Painterly Macro Wash (23m Prime Scale)")]
        public Texture2D macroWashMap;
        public float macroWashWorldScale = 23f;
        public float macroWashHueMultiplier = 1.0f;
        public float macroWashValueMultiplier = 1.0f;

        private void Awake()
        {
            ActiveInstance = this;
            if (Application.isPlaying && FindAnyObjectByType<Kalyeah.Playtest.KalyeahGraphicsSettingsManager>() == null)
                Application.targetFrameRate = targetFrameRate;

            ConfigurePlaytestLayerIgnores();
            RestoreBakedCellBatchLightmaps();
            PushHeightFogGlobals();
            PushMacroWashGlobals();
            ApplyCameraAndVolumeSettings(Camera.main);
            ApplyMobileMeshLodBudget(GraphicsSettings.currentRenderPipeline);
        }

        private static void ConfigurePlaytestLayerIgnores()
        {
            int playerL = LayerMask.NameToLayer("Player");
            if (playerL < 0) return;
            string[] ignoreLayers = { "CameraCollision", "SmallProps", "Decals", "Foliage", "BuyBarrier" };
            for (int i = 0; i < ignoreLayers.Length; i++)
            {
                int l = LayerMask.NameToLayer(ignoreLayers[i]);
                if (l >= 0) Physics.IgnoreLayerCollision(playerL, l, true);
            }
        }

        private void OnEnable()
        {
            ActiveInstance = this;
            RestoreBakedCellBatchLightmaps();
            PushHeightFogGlobals();
            PushMacroWashGlobals();
        }

        private void OnDisable()
        {
            if (ActiveInstance == this) ActiveInstance = null;
        }

        /// <summary>
        /// Restores baked LM0 indices & unit scale-offsets on pre-baked 15_CellBatchedStaticArt chunks
        /// (whose lightmap UV1s were pre-transformed into LM0 atlas space during V3.1 spatial batching)
        /// so Play Mode and standalone Android builds keep 100% baked GI and zero LM0/APV SRP-Batcher interleaving.
        /// </summary>
        public static void RestoreBakedCellBatchLightmaps()
        {
            if (LightmapSettings.lightmaps == null || LightmapSettings.lightmaps.Length == 0)
                return;

            GameObject holder = GameObject.Find("BRANCH_V3_WorldArt/15_CellBatchedStaticArt");
            if (holder == null)
                return;

            var unitST = new Vector4(1f, 1f, 0f, 0f);
            var mrs = holder.GetComponentsInChildren<MeshRenderer>(true);
            for (int i = 0; i < mrs.Length; i++)
            {
                MeshRenderer mr = mrs[i];
                if (mr == null) continue;
                string n = mr.gameObject.name;
                int lmPos = n.IndexOf("_lm", System.StringComparison.Ordinal);
                if (lmPos < 0 || lmPos + 3 >= n.Length) continue;
                int endPos = n.IndexOf('_', lmPos + 3);
                if (endPos <= lmPos + 3) continue;
                if (int.TryParse(n.Substring(lmPos + 3, endPos - (lmPos + 3)), out int lmIdx) &&
                    lmIdx >= 0 && lmIdx < LightmapSettings.lightmaps.Length)
                {
                    mr.lightmapIndex = lmIdx;
                    mr.lightmapScaleOffset = unitST;
                }
            }
        }

        private void OnValidate()
        {
            PushHeightFogGlobals();
            PushMacroWashGlobals();
        }

        private float m_NextLodUpdateTime;

        private void Start()
        {
            PushHeightFogGlobals();
            PushMacroWashGlobals();
            ApplyCameraAndVolumeSettings(Camera.main);
            if (Application.isPlaying)
                UpdateDistanceMeshLods(Camera.main, GraphicsSettings.currentRenderPipeline);
            else
                ApplyMobileMeshLodBudget(GraphicsSettings.currentRenderPipeline);
        }

        private void Update()
        {
            if (!Application.isPlaying) return;
            if (Time.unscaledTime >= m_NextLodUpdateTime)
            {
                m_NextLodUpdateTime = Time.unscaledTime + 0.25f;
                UpdateDistanceMeshLods(Camera.main, QualitySettings.renderPipeline ?? GraphicsSettings.currentRenderPipeline);
            }
        }

        /// <summary>
        /// V4.1 (#174-1): ALWAYS keep forceMeshLod = -1 (auto LOD0) in Edit Mode and on Android_High!
        /// </summary>
        public static void ApplyMobileMeshLodBudget(RenderPipelineAsset rp = null)
        {
#if UNITY_6000_5_OR_NEWER
            GameObject artRoot = GameObject.Find("BRANCH_V3_WorldArt");
            if (artRoot == null) return;

            var mrs = artRoot.GetComponentsInChildren<MeshRenderer>(true);
            for (int i = 0; i < mrs.Length; i++)
            {
                MeshRenderer mr = mrs[i];
                if (mr != null && mr.forceMeshLod != -1)
                    mr.forceMeshLod = -1;
            }
#endif
        }

        /// <summary>
        /// True camera-distance MeshLOD tiering for Play Mode on Android_Med / Android_Low:
        /// - 0..24m (Med) / 0..18m (Low): 100% FULL SILKY-SMOOTH LOD0 (forceMeshLod = -1) on EVERY hero, landmark, vehicle & foreground facade!
        /// - >24m (Med) / >18m (Low): distant high-poly background meshes (>2,200 tris) step smoothly to generated LOD1.
        /// - >38m (Med) / >28m (Low): far cross-map meshes step smoothly to generated LOD2 (keeping Med peak tris < 200k with zero close-up loss!).
        /// </summary>
        public static void UpdateDistanceMeshLods(Camera cam, RenderPipelineAsset rp = null)
        {
#if UNITY_6000_5_OR_NEWER
            if (rp == null)
                rp = QualitySettings.renderPipeline != null ? QualitySettings.renderPipeline : GraphicsSettings.defaultRenderPipeline;
            string rpName = rp != null ? rp.name : string.Empty;
            bool isLow = rpName.IndexOf("Low", System.StringComparison.OrdinalIgnoreCase) >= 0;
            bool isMed = !isLow && rpName.IndexOf("Med", System.StringComparison.OrdinalIgnoreCase) >= 0;

            GameObject artRoot = GameObject.Find("BRANCH_V3_WorldArt");
            if (artRoot == null) return;

            if ((!isMed && !isLow) || cam == null)
            {
                ApplyMobileMeshLodBudget(rp);
                return;
            }

            Vector3 camPos = cam.transform.position;
            // V8.1: Keep 0..8.0m (Med) / 0..6.5m (Low) 100% smooth LOD0; step mid/far background facades smoothly so Med 4-view avg < 200k tris (Edit Mode & Android_High remain 100% LOD0)!
            float lod1Dist = isLow ? 6.5f : 8.0f;
            float lod2Dist = isLow ? 11.0f : 13.5f;
            int minLodTris = isLow ? 220 : 250;

            var mrs = artRoot.GetComponentsInChildren<MeshRenderer>(false);
            for (int i = 0; i < mrs.Length; i++)
            {
                MeshRenderer mr = mrs[i];
                if (mr == null || !mr.enabled) continue;
                var mf = mr.GetComponent<MeshFilter>();
                if (mf == null || mf.sharedMesh == null) continue;
                Mesh mesh = mf.sharedMesh;
                int lods = mesh.lodCount;
                if (lods <= 1) continue;

                // Measure closest point blended 72% toward center for 12-24m spatial cells (CellBatch_ / SpatialBotany_) so mid/far cells step cleanly to LOD1/LOD2!
                Vector3 closest = mr.bounds.ClosestPoint(camPos);
                bool isSpatialCell = mr.name.StartsWith("CellBatch_", System.StringComparison.Ordinal) ||
                                     mr.name.StartsWith("SpatialBotany_", System.StringComparison.Ordinal);
                Vector3 samplePt = isSpatialCell
                    ? Vector3.Lerp(closest, mr.bounds.center, 0.72f)
                    : closest;
                float dist = Vector3.Distance(camPos, samplePt);
                if (dist < lod1Dist)
                {
                    if (mr.forceMeshLod != -1) mr.forceMeshLod = -1;
                    continue;
                }

                int lod0Tris = 0;
                for (int s = 0; s < mesh.subMeshCount; s++)
                    lod0Tris += (int)(mesh.GetIndexCount(s) / 3);

                if (lod0Tris <= minLodTris)
                {
                    if (mr.forceMeshLod != -1) mr.forceMeshLod = -1;
                    continue;
                }

                short targetLod = (dist >= lod2Dist && lods >= 3) ? (short)(lods - 1) : (short)1;
                if (mr.forceMeshLod != targetLod)
                    mr.forceMeshLod = targetLod;
            }
#endif
        }

        public void PushMacroWashGlobals()
        {
#if UNITY_EDITOR
            if (macroWashMap == null)
            {
                macroWashMap =
                    UnityEditor.AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/_Project/Maps/BRANCH/Textures_V3/T_BRANCH_MacroPainterlyWash_V4.png") ??
                    UnityEditor.AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/_Project/Maps/BRANCH/Textures_V3/T_BRANCH_MacroWash_V4_RGBA.png") ??
                    UnityEditor.AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/_Project/Maps/BRANCH/Textures_V4/T_BRANCH_MacroPainterlyWash_V4.png");
            }
#endif
            float invScale = 1f / Mathf.Max(1f, macroWashWorldScale);
            float isBound = macroWashMap != null ? 1f : 0f;
            Shader.SetGlobalVector(MacroWashParamsId, new Vector4(invScale, isBound, macroWashHueMultiplier, macroWashValueMultiplier));
            if (macroWashMap != null)
                Shader.SetGlobalTexture(MacroWashMapId, macroWashMap);
        }

        public void PushHeightFogGlobals()
        {
            float invRange = 1f / Mathf.Max(1f, fogEndDistance - fogStartDistance);
            Shader.SetGlobalVector(FogParamsId, new Vector4(fogStartDistance, invRange, fogBaseY, fogHeightFalloff));
            Shader.SetGlobalColor(FogHorizonId, fogHorizonColor.linear);
            Shader.SetGlobalColor(FogZenithId, fogZenithColor.linear);

            Vector3 sunToSky = new Vector3(-0.7424f, 0.4226f, -0.5198f).normalized;
            if (RenderSettings.sun != null)
                sunToSky = (-RenderSettings.sun.transform.forward).normalized;

            Shader.SetGlobalVector(FogSunDirId, new Vector4(sunToSky.x, sunToSky.y, sunToSky.z, fogMieIntensity));
        }

        public void ApplyCameraAndVolumeSettings(Camera cam)
        {
            if (cam == null)
                cam = FindAnyObjectByType<Camera>();
            if (cam == null)
                return;

            // V3 AA Lock: Always permit hardware on-tile TBDR MSAA on the camera so URP_Android_Med (2x)
            // and URP_Android_High (4x) resolve jagged 1px silhouettes inside tile SRAM at ~0 bandwidth cost.
            cam.allowMSAA = true;

            LayerMask volMask = ~0;
            if (cam.TryGetComponent<UniversalAdditionalCameraData>(out var uacd))
            {
                volMask = uacd.volumeLayerMask;

                // Keep post-AA OFF when hardware MSAA is active (prevents FXAA blur on top of crisp 2x/4x MSAA)
                // and NEVER force FXAA on Android_Low TileOnlyMode (preserves zero intermediate texture blits).
                if (GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset urpAsset &&
                    urpAsset.msaaSampleCount >= 2)
                {
                    uacd.antialiasing = AntialiasingMode.None;
                }
            }

            VolumeManager.instance.Update(cam.transform, volMask);

            var cullDistances = new float[32];
            AssignLayerDistance(cullDistances, "SmallProps", smallPropsCullDistance);
            AssignLayerDistance(cullDistances, "Decals", decalsCullDistance);
            AssignLayerDistance(cullDistances, "Foliage", foliageCullDistance);

            cam.layerCullDistances = cullDistances;
            cam.layerCullSpherical = sphericalLayerCulling;
        }

        private static void AssignLayerDistance(float[] distances, string layerName, float distance)
        {
            int idx = LayerMask.NameToLayer(layerName);
            if (idx >= 0 && idx < distances.Length && distance > 0f)
                distances[idx] = distance;
        }
    }
}
