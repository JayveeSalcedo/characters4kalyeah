using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Kalyeah.Playtest
{
    public enum KalyeahQualityPreset
    {
        Low = 0,
        Medium = 1,
        High = 2,
        Ultra = 3
    }

    public enum KalyeahLodOverride
    {
        Auto = -1,
        LOD0 = 0,
        LOD1 = 1,
        LOD2 = 2
    }

    public enum KalyeahJoystickMode
    {
        ValorantTactical = 0,
        CodmAlwaysSprint = 1,
        WalkDefault = 2
    }

    /// <summary>
    /// Centralized Graphics, Manual LOD Switcher (AUTO/LOD0/LOD1/LOD2 across BLEND map + all 12 Youngstars),
    /// Frame Rate Cap, Joystick Controls (CODM / Valorant), and Valorant Minimap Settings Manager.
    /// Copied directly from KALYEAH_Playtest_Unity and extended for the 12-kid roster + BLEND Overhaul LODs.
    /// </summary>
    public class KalyeahGraphicsSettingsManager : MonoBehaviour
    {
        public static KalyeahGraphicsSettingsManager Instance { get; private set; }

        public KalyeahQualityPreset QualityPreset { get; private set; } = KalyeahQualityPreset.High;
        public KalyeahLodOverride LodOverride { get; private set; } = KalyeahLodOverride.Auto;
        public int TargetFps { get; private set; } = 60;
        public float RenderScale { get; private set; } = 1.0f;
        public bool ShadowsEnabled { get; private set; } = true;

        // CODM / Valorant Mobile Joystick Settings
        public KalyeahJoystickMode JoystickMode { get; private set; } = KalyeahJoystickMode.ValorantTactical;
        public float SprintThreshold { get; private set; } = 0.82f;
        public bool FixedJoystick { get; private set; } = true;

        // Valorant Minimap Settings
        public bool MinimapRotate { get; private set; } = true;
        public bool MinimapKeepCentered { get; private set; } = false;
        public bool MinimapVisionCones { get; private set; } = true;
        public bool MinimapRegionNames { get; private set; } = true;

        public int ActivePlayerLodIndex { get; private set; } = 0;
        public int MapLodGroupCount => _sceneLodGroups != null ? Mathf.Max(0, _sceneLodGroups.Length - (_playerLodGroup != null ? 1 : 0)) : 0;

        public string ActiveLodShortLabel
        {
            get
            {
                string heroCode = Blend12HeroSwitcher.Instance != null
                    ? YoungstarRoster.Get(Blend12HeroSwitcher.Instance.ActiveHero).code
                    : "C01";
                return ActivePlayerLodIndex == 0 ? $"LOD0 · {heroCode}"
                     : ActivePlayerLodIndex == 1 ? $"LOD1 · {heroCode}"
                     : $"LOD2 · {heroCode}";
            }
        }

        public string ActiveLodDetailedLabel
        {
            get
            {
                string heroName = Blend12HeroSwitcher.Instance != null
                    ? YoungstarRoster.Get(Blend12HeroSwitcher.Instance.ActiveHero).shortName
                    : "C01 NARDA";
                string mapTag = ActivePlayerLodIndex == 0 ? "BLEND LOD0 550k"
                              : ActivePlayerLodIndex == 1 ? "BLEND LOD1 291k"
                              : "BLEND LOD2 160k";
                return $"LOD{ActivePlayerLodIndex} ({heroName} + {mapTag})";
            }
        }

        private LODGroup[] _sceneLodGroups;
        private LODGroup _playerLodGroup;
        private Light _mainSun;
        private float _nextProbeTime;

        private const string K_QUAL = "KALYEAH_BLEND_QUAL";
        private const string K_LOD  = "KALYEAH_BLEND_LOD";
        private const string K_FPS  = "KALYEAH_BLEND_FPS";
        private const string K_JMOD = "KALYEAH_BLEND_JMODE";
        private const string K_JTHR = "KALYEAH_BLEND_JTHRESH";
        private const string K_JFIX = "KALYEAH_BLEND_JFIXED";
        private const string K_MROT = "KALYEAH_BLEND_MROT";
        private const string K_MCEN = "KALYEAH_BLEND_MCEN";
        private const string K_MCON = "KALYEAH_BLEND_MCONE";
        private const string K_MREG = "KALYEAH_BLEND_MREG";

        private void Awake()
        {
            Instance = this;
            LoadPrefs();
        }

        private void Start()
        {
            RefreshSceneReferences();
            ApplyAllSettings();
        }

        private void Update()
        {
            if (Time.unscaledTime >= _nextProbeTime)
            {
                _nextProbeTime = Time.unscaledTime + 0.25f;
                SampleActivePlayerLod();
            }
        }

        public void RefreshSceneReferences()
        {
            _sceneLodGroups = FindObjectsByType<LODGroup>(FindObjectsInactive.Include, FindObjectsSortMode.None);
            _playerLodGroup = null;
            var player = Blend12HeroSwitcher.Instance != null
                ? Blend12HeroSwitcher.Instance.ActiveController
                : FindFirstObjectByType<BlendYoungstarTPSController>();
            if (player != null)
            {
                _playerLodGroup = player.GetComponentInChildren<LODGroup>(true);
            }

            _mainSun = null;
            foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.None))
            {
                if (l.type == LightType.Directional) { _mainSun = l; break; }
            }
        }

        private void LoadPrefs()
        {
            int defaultQual = Application.isMobilePlatform ? (int)KalyeahQualityPreset.Medium : (int)KalyeahQualityPreset.High;
            QualityPreset = (KalyeahQualityPreset)Mathf.Clamp(PlayerPrefs.GetInt(K_QUAL, defaultQual), 0, 3);
            LodOverride = (KalyeahLodOverride)Mathf.Clamp(PlayerPrefs.GetInt(K_LOD, -1), -1, 2);
            TargetFps = PlayerPrefs.GetInt(K_FPS, 60);
            if (TargetFps != 30 && TargetFps != 60 && TargetFps != 90 && TargetFps != 120) TargetFps = 60;

            JoystickMode = (KalyeahJoystickMode)Mathf.Clamp(PlayerPrefs.GetInt(K_JMOD, 0), 0, 2);
            SprintThreshold = Mathf.Clamp(PlayerPrefs.GetFloat(K_JTHR, 0.82f), 0.55f, 0.92f);
            FixedJoystick = PlayerPrefs.GetInt(K_JFIX, 1) == 1;

            MinimapRotate = PlayerPrefs.GetInt(K_MROT, 1) == 1;
            MinimapKeepCentered = PlayerPrefs.GetInt(K_MCEN, 0) == 1;
            MinimapVisionCones = PlayerPrefs.GetInt(K_MCON, 1) == 1;
            MinimapRegionNames = PlayerPrefs.GetInt(K_MREG, 1) == 1;
        }

        public void SetQualityPreset(KalyeahQualityPreset preset)
        {
            QualityPreset = preset;
            PlayerPrefs.SetInt(K_QUAL, (int)preset);
            ApplyAllSettings();
        }

        public void SetLodOverride(KalyeahLodOverride mode)
        {
            LodOverride = mode;
            PlayerPrefs.SetInt(K_LOD, (int)mode);
            ApplyLodSettings();
        }

        public void SetTargetFps(int fps)
        {
            TargetFps = fps;
            PlayerPrefs.SetInt(K_FPS, fps);
            ApplyFpsSetting();
        }

        public void SetJoystickMode(KalyeahJoystickMode mode)
        {
            JoystickMode = mode;
            PlayerPrefs.SetInt(K_JMOD, (int)mode);
            SyncControlsToMobile();
        }

        public void SetSprintThreshold(float val)
        {
            SprintThreshold = Mathf.Clamp(val, 0.55f, 0.92f);
            PlayerPrefs.SetFloat(K_JTHR, SprintThreshold);
            SyncControlsToMobile();
        }

        public void ToggleFixedJoystick()
        {
            FixedJoystick = !FixedJoystick;
            PlayerPrefs.SetInt(K_JFIX, FixedJoystick ? 1 : 0);
            SyncControlsToMobile();
        }

        public void ToggleMinimapRotate()
        {
            MinimapRotate = !MinimapRotate;
            PlayerPrefs.SetInt(K_MROT, MinimapRotate ? 1 : 0);
        }

        public void ToggleMinimapCentered()
        {
            MinimapKeepCentered = !MinimapKeepCentered;
            PlayerPrefs.SetInt(K_MCEN, MinimapKeepCentered ? 1 : 0);
        }

        public void ToggleMinimapVisionCones()
        {
            MinimapVisionCones = !MinimapVisionCones;
            PlayerPrefs.SetInt(K_MCON, MinimapVisionCones ? 1 : 0);
        }

        public void ApplyAllSettings()
        {
            ApplyQualitySettings();
            ApplyLodSettings();
            ApplyFpsSetting();
            SyncControlsToMobile();
        }

        private void ApplyQualitySettings()
        {
            float shadowDist;
            switch (QualityPreset)
            {
                case KalyeahQualityPreset.Low:
                    RenderScale = 0.75f;
                    ShadowsEnabled = false;
                    shadowDist = 20f;
                    QualitySettings.lodBias = 0.45f;
                    break;
                case KalyeahQualityPreset.Medium:
                    RenderScale = 0.85f;
                    ShadowsEnabled = true;
                    shadowDist = 32f;
                    QualitySettings.lodBias = 0.85f;
                    break;
                case KalyeahQualityPreset.High:
                    RenderScale = 1.00f;
                    ShadowsEnabled = true;
                    shadowDist = 48f;
                    QualitySettings.lodBias = 1.15f;
                    break;
                default:
                    RenderScale = 1.00f;
                    ShadowsEnabled = true;
                    shadowDist = 75f;
                    QualitySettings.lodBias = 1.65f;
                    break;
            }

            if (GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset urp)
            {
                urp.renderScale = RenderScale;
                urp.shadowDistance = ShadowsEnabled ? shadowDist : 0f;
            }

            if (_mainSun != null)
            {
                _mainSun.shadows = ShadowsEnabled ? LightShadows.Soft : LightShadows.None;
            }
        }

        public void ApplyLodSettings()
        {
            if (_sceneLodGroups == null || _sceneLodGroups.Length == 0) RefreshSceneReferences();

            int forceIdx = (int)LodOverride;
            QualitySettings.maximumLODLevel = forceIdx >= 0 ? forceIdx : 0;

            if (_sceneLodGroups != null)
            {
                for (int i = 0; i < _sceneLodGroups.Length; i++)
                {
                    var lg = _sceneLodGroups[i];
                    if (lg == null || !lg.enabled || !lg.gameObject.activeInHierarchy) continue;
                    int clamped = forceIdx < 0 ? -1 : Mathf.Clamp(forceIdx, 0, Mathf.Max(0, lg.lodCount - 1));
                    lg.ForceLOD(clamped);
                }
            }
            SampleActivePlayerLod();
        }

        private void ApplyFpsSetting()
        {
            QualitySettings.vSyncCount = 0;
            Application.targetFrameRate = TargetFps;
        }

        private void SyncControlsToMobile()
        {
            var mc = FindFirstObjectByType<MobileTouchControls>();
            if (mc != null)
            {
                mc.joystickMode = JoystickMode;
                mc.autoSprintThreshold = SprintThreshold;
                mc.fixedJoystick = FixedJoystick;
            }
        }

        private void SampleActivePlayerLod()
        {
            if (LodOverride != KalyeahLodOverride.Auto)
            {
                ActivePlayerLodIndex = (int)LodOverride;
                return;
            }

            if (_playerLodGroup != null)
            {
                LOD[] lods = _playerLodGroup.GetLODs();
                for (int i = 0; i < lods.Length; i++)
                {
                    if (lods[i].renderers != null)
                    {
                        for (int r = 0; r < lods[i].renderers.Length; r++)
                        {
                            if (lods[i].renderers[r] != null && lods[i].renderers[r].isVisible)
                            {
                                ActivePlayerLodIndex = i;
                                return;
                            }
                        }
                    }
                }
            }

            ActivePlayerLodIndex = QualityPreset == KalyeahQualityPreset.Low ? 2
                                 : QualityPreset == KalyeahQualityPreset.Medium ? 1 : 0;
        }
    }
}
