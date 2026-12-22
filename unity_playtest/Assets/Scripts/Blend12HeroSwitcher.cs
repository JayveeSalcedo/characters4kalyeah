using UnityEngine;

namespace Kalyeah.Playtest
{
    /// <summary>
    /// Instant Zero-Hitch 12-Character Live Hero Switcher (C01_Narda through C12_Domeng).
    /// Preserves world position, facing yaw, camera pitch, HUD bindings, Minimap & Mobile controls seamlessly!
    /// </summary>
    public class Blend12HeroSwitcher : MonoBehaviour
    {
        public static Blend12HeroSwitcher Instance { get; private set; }

        [Header("All 12 Playable Youngstars (Index 0..11 = C01..C12)")]
        public BlendYoungstarTPSController[] heroes = new BlendYoungstarTPSController[12];

        [Header("Shared Scene References")]
        public PlaytestSceneHUD hud;
        public KalyeahValorantMinimap minimap;
        public MobileTouchControls mobileControls;
        public KalyeahGraphicsSettingsManager graphicsManager;

        public YoungstarHeroId ActiveHero { get; private set; } = YoungstarHeroId.C01_Narda;
        public int ActiveIndex => (int)ActiveHero;
        public BlendYoungstarTPSController ActiveController =>
            (heroes != null && ActiveIndex >= 0 && ActiveIndex < heroes.Length) ? heroes[ActiveIndex] : null;

        private const string K_HERO = "KALYEAH_BLEND_ACTIVE_HERO_12";

        private void Awake()
        {
            Instance = this;
            if (hud == null) hud = FindFirstObjectByType<PlaytestSceneHUD>();
            if (minimap == null) minimap = FindFirstObjectByType<KalyeahValorantMinimap>();
            if (mobileControls == null) mobileControls = FindFirstObjectByType<MobileTouchControls>();
            if (graphicsManager == null) graphicsManager = FindFirstObjectByType<KalyeahGraphicsSettingsManager>();
        }

        private void Start()
        {
            int saved = Mathf.Clamp(PlayerPrefs.GetInt(K_HERO, 0), 0, 11);
            if (heroes == null || heroes.Length == 0 || heroes[saved] == null) saved = 0;
            SetHero((YoungstarHeroId)saved, preserveTransform: false, showToast: false);
        }

        public void NextHero()
        {
            int next = (ActiveIndex + 1) % 12;
            SetHero((YoungstarHeroId)next, preserveTransform: true, showToast: true);
        }

        public void PrevHero()
        {
            int prev = (ActiveIndex + 11) % 12;
            SetHero((YoungstarHeroId)prev, preserveTransform: true, showToast: true);
        }

        public void SetHero(YoungstarHeroId target, bool preserveTransform = true, bool showToast = true)
        {
            int idx = Mathf.Clamp((int)target, 0, 11);
            if (heroes == null || idx >= heroes.Length || heroes[idx] == null) return;

            var prev = ActiveController;
            var next = heroes[idx];

            Vector3 pos = prev != null ? prev.transform.position : next.transform.position;
            Quaternion rot = prev != null ? prev.transform.rotation : next.transform.rotation;
            float yaw = prev != null ? prev.GetCameraYaw() : rot.eulerAngles.y;
            float pitch = prev != null ? prev.GetCameraPitch() : 10f;

            for (int i = 0; i < heroes.Length; i++)
            {
                if (heroes[i] != null && i != idx)
                    heroes[i].gameObject.SetActive(false);
            }

            ActiveHero = target;
            PlayerPrefs.SetInt(K_HERO, idx);

            var cc = next.GetComponent<CharacterController>();
            if (cc != null) cc.enabled = false;
            if (preserveTransform)
            {
                next.transform.SetPositionAndRotation(pos, rot);
            }
            next.gameObject.SetActive(true);
            if (cc != null) cc.enabled = true;
            if (preserveTransform)
            {
                next.SyncCameraAngles(yaw, pitch);
            }

            if (hud != null) hud.playerController = next;
            if (minimap != null) minimap.playerController = next;
            if (mobileControls != null) mobileControls.tpsController = next;
            if (graphicsManager != null)
            {
                graphicsManager.RefreshSceneReferences();
                graphicsManager.ApplyLodSettings();
            }

            if (showToast && KalyeahVisualStyleSwitcher.Instance != null)
            {
                var meta = YoungstarRoster.Get(target);
                KalyeahVisualStyleSwitcher.Instance.ShowToast($"PLAYING: {meta.shortName}  ({idx + 1} / 12)", 1.9f);
            }
        }
    }
}
