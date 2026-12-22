using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Kalyeah.Playtest
{
    [System.Serializable]
    public struct SpawnWaypoint
    {
        public string label;
        public Vector3 position;
        public float yawDegrees;
    }

    /// <summary>
    /// KALYEAH! BLEND Playtest HUD — exact visual copy of KALYEAH_Playtest_Unity's PlaytestSceneHUD:
    /// - Top-Left compact telemetry pill (`BLEND | FPS | LOD`) + Zone label above the Frameless Valorant Minimap
    /// - Top-Center Breakers vs Keepers Objective Banner
    /// - Top-Right 12-Youngstar Switcher (`[K] C01 NARDA (1/12)`) + `4F/2F` mobile toggle + `[F1] GRAPHICS & LOD`
    /// - Center Dynamic Tirador Crosshair (spread, tension bar, reload bar, 45° hitmarker!)
    /// - Bottom 3 Skill Cards (`[Z] SKILL 1`, `[C] SKILL 2`, `[X] ULTIMATE`) WITHOUT skill icons yet (clean key badge tile!)
    ///   + `TIRADOR 12 / 12` ammo card + bottom desktop controls bar
    /// - Collapsible `[F1]` Settings Drawer with full 4x3 12-Kid Selector, LOD0/LOD1/LOD2 override, Quality Preset,
    ///   Style (`TOON / COMIC / PBR`), FPS/FOV, Joystick/Minimap toggles, Target Bots, & 8 BLEND Site Teleports!
    /// </summary>
    public class PlaytestSceneHUD : MonoBehaviour
    {
        public string mapDisplayName = "BLEND";
        public string mapSubtitle = "1990s Philippine Barangay · Breakers vs Keepers";
        public SpawnWaypoint[] teleports = new SpawnWaypoint[0];
        public BlendYoungstarTPSController playerController;
        public KalyeahVisualStyleSwitcher visualStyleSwitcher;
        public KalyeahGraphicsSettingsManager graphicsManager;
        public KalyeahValorantMinimap valorantMinimap;

        public bool IsSettingsDrawerOpen { get; private set; }

        private int _currentTeleportIndex = 0;
        private float _fpsSmooth = 60f;
        private Camera _cachedMainCam;
        private float _recordToastTimer;
        private string _recordToastMsg;

        private GUIStyle _boxStyle;
        private GUIStyle _drawerStyle;
        private GUIStyle _titleStyle;
        private GUIStyle _sectionStyle;
        private GUIStyle _subStyle;
        private GUIStyle _btnStyle;
        private GUIStyle _btnActiveStyle;
        private GUIStyle _btnToonStyle;
        private GUIStyle _btnDangerStyle;
        private GUIStyle _hintStyle;
        private GUIStyle _centerBoldStyle;
        private GUIStyle _miniBadgeStyle;
        private GUIStyle _miniSubStyle;
        private GUIStyle _keyBadgeStyle;

        private Texture2D _darkTex;
        private Texture2D _drawerTex;
        private Texture2D _accentTex;
        private Texture2D _toonTex;
        private Texture2D _dangerTex;
        private Texture2D _whiteTex;
        private Texture2D _icoCrouch;
        private Texture2D _icoSlide;
        private Texture2D _icoPikoBlink;
        private Texture2D _icoPitikBulag;
        private Texture2D _icoBatoPik;
        private Texture2D _icoSalagubang;
        private Texture2D _icoTaguTaguan;
        private Texture2D _icoSeekersCount;
        private Texture2D _icoSackRace;
        private Texture2D _icoJumpRope;
        private Texture2D _icoLeapfrogSlam;
        private readonly Dictionary<string, Texture2D> _dynamicIcons = new Dictionary<string, Texture2D>(32);

        private Texture2D GetCachedIcon(string resourcePath)
        {
            if (string.IsNullOrEmpty(resourcePath)) return null;
            if (_dynamicIcons.TryGetValue(resourcePath, out Texture2D tex))
                return tex;
            tex = Resources.Load<Texture2D>(resourcePath);
            _dynamicIcons[resourcePath] = tex;
            return tex;
        }

        private void Awake()
        {
            if (playerController == null) playerController = FindFirstObjectByType<BlendYoungstarTPSController>();
            if (visualStyleSwitcher == null) visualStyleSwitcher = FindFirstObjectByType<KalyeahVisualStyleSwitcher>();
            if (graphicsManager == null) graphicsManager = GetComponent<KalyeahGraphicsSettingsManager>();
            if (graphicsManager == null) graphicsManager = gameObject.AddComponent<KalyeahGraphicsSettingsManager>();
            if (valorantMinimap == null) valorantMinimap = GetComponent<KalyeahValorantMinimap>();
            if (valorantMinimap == null) valorantMinimap = gameObject.AddComponent<KalyeahValorantMinimap>();
            valorantMinimap.playerController = playerController;
            _icoCrouch = Resources.Load<Texture2D>("HUDIcons/ico_crouch");
            _icoSlide  = Resources.Load<Texture2D>("HUDIcons/ico_slide");
            _icoPikoBlink    = Resources.Load<Texture2D>("HUDIcons/ico_piko_blink");
            _icoPitikBulag   = Resources.Load<Texture2D>("HUDIcons/ico_pitik_bulag");
            _icoBatoPik      = Resources.Load<Texture2D>("HUDIcons/ico_bato_bato_pik");
            _icoSalagubang   = Resources.Load<Texture2D>("HUDIcons/ico_salagubang_scout");
            _icoTaguTaguan   = Resources.Load<Texture2D>("HUDIcons/ico_tagu_taguan_hide");
            _icoSeekersCount = Resources.Load<Texture2D>("HUDIcons/ico_seekers_count_ult");
            _icoSackRace     = Resources.Load<Texture2D>("HUDIcons/ico_sack_race_dash");
            _icoJumpRope     = Resources.Load<Texture2D>("HUDIcons/ico_jump_rope_snare");
            _icoLeapfrogSlam = Resources.Load<Texture2D>("HUDIcons/ico_leapfrog_slam_ult");
        }

        private void Update()
        {
            if (Time.unscaledDeltaTime > 0.0001f)
                _fpsSmooth = Mathf.Lerp(_fpsSmooth, 1f / Time.unscaledDeltaTime, Time.unscaledDeltaTime * 6f);

            PlaytestHitmarker.Tick(Time.deltaTime);

            if (_recordToastTimer > 0f)
                _recordToastTimer = Mathf.Max(0f, _recordToastTimer - Time.unscaledDeltaTime);

            if (WasKeyPressed(KeyCode.T)) TeleportNextSite();
            if (WasKeyPressed(KeyCode.V)) CycleVisualStyle();
            if (WasKeyPressed(KeyCode.K) && Blend12HeroSwitcher.Instance != null) Blend12HeroSwitcher.Instance.NextHero();
            if (WasKeyPressed(KeyCode.J) && Blend12HeroSwitcher.Instance != null) Blend12HeroSwitcher.Instance.PrevHero();
            if (WasKeyPressed(KeyCode.B)) BlendTargetBotManager.EnsureInstance().SummonBotInFrontOfPlayer(playerController);
            if (WasKeyPressed(KeyCode.F1)) ToggleSettingsDrawer();
            if (WasKeyPressed(KeyCode.F2)) ToggleRecordHideMode();
        }

        public void ToggleRecordHideMode()
        {
            bool hidden = MobileTouchControls.ToggleRecordingHudHidden();
            if (hidden)
            {
                _recordToastMsg = "● RECORD MODE ON · BUTTONS HIDDEN (STILL PRESSABLE) · TAP TOP-RIGHT TO RESTORE";
                _recordToastTimer = 2.6f;
                if (IsSettingsDrawerOpen)
                    ToggleSettingsDrawer();
            }
            else
            {
                _recordToastTimer = 0f;
                if (visualStyleSwitcher != null)
                    visualStyleSwitcher.ShowToast("RECORD MODE OFF · HUD & BUTTONS VISIBLE", 1.5f);
            }
        }

        public void ToggleSettingsDrawer()
        {
            IsSettingsDrawerOpen = !IsSettingsDrawerOpen;
            if (!Application.isMobilePlatform && playerController != null && !playerController.IsMobileMode())
            {
                Cursor.lockState = IsSettingsDrawerOpen ? CursorLockMode.None : CursorLockMode.Locked;
                Cursor.visible = IsSettingsDrawerOpen;
            }
        }

        public void CycleVisualStyle()
        {
            if (visualStyleSwitcher != null) visualStyleSwitcher.CycleStyle();
        }

        public void TeleportNextSite()
        {
            if (teleports == null || teleports.Length == 0 || playerController == null) return;
            _currentTeleportIndex = (_currentTeleportIndex + 1) % teleports.Length;
            TeleportToIndex(_currentTeleportIndex);
        }

        public void TeleportToIndex(int idx)
        {
            if (teleports == null || idx < 0 || idx >= teleports.Length || playerController == null) return;
            _currentTeleportIndex = idx;
            var wp = teleports[idx];
            playerController.TeleportTo(wp.position, wp.yawDegrees);
            if (visualStyleSwitcher != null) visualStyleSwitcher.ShowToast($"TELEPORT: {wp.label.ToUpperInvariant()}", 1.5f);
        }

        private static bool WasKeyPressed(KeyCode code)
        {
#if ENABLE_INPUT_SYSTEM
            var kb = Keyboard.current;
            if (kb != null)
            {
                switch (code)
                {
                    case KeyCode.T:  return kb.tKey.wasPressedThisFrame;
                    case KeyCode.V:  return kb.vKey.wasPressedThisFrame;
                    case KeyCode.K:  return kb.kKey.wasPressedThisFrame;
                    case KeyCode.J:  return kb.jKey.wasPressedThisFrame;
                    case KeyCode.B:  return kb.bKey.wasPressedThisFrame;
                    case KeyCode.F1: return kb.f1Key.wasPressedThisFrame;
                    case KeyCode.F2: return kb.f2Key.wasPressedThisFrame;
                }
            }
#endif
#if ENABLE_LEGACY_INPUT_MANAGER
            return Input.GetKeyDown(code);
#else
            return false;
#endif
        }

        private void EnsureStyles(float uiScale)
        {
            if (_darkTex == null)
            {
                _darkTex   = MakeTex(new Color(0.06f, 0.09f, 0.14f, 0.78f));
                _drawerTex = MakeTex(new Color(0.04f, 0.07f, 0.12f, 0.93f));
                _accentTex = MakeTex(new Color(0.95f, 0.78f, 0.26f, 0.96f));
                _toonTex   = MakeTex(new Color(0.11f, 0.80f, 0.75f, 0.96f));
                _dangerTex = MakeTex(new Color(0.88f, 0.28f, 0.32f, 0.95f));
                _whiteTex  = MakeTex(Color.white);
            }
            if (_boxStyle == null)
            {
                _boxStyle = new GUIStyle(GUI.skin.box);
                _boxStyle.normal.background = _darkTex;
                _boxStyle.padding = new RectOffset(8, 8, 4, 4);

                _drawerStyle = new GUIStyle(GUI.skin.box);
                _drawerStyle.normal.background = _drawerTex;
                _drawerStyle.padding = new RectOffset(16, 16, 12, 12);

                _titleStyle = new GUIStyle(GUI.skin.label) { fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleLeft };
                _titleStyle.normal.textColor = new Color(1.0f, 0.90f, 0.56f);

                _sectionStyle = new GUIStyle(GUI.skin.label) { fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleLeft };
                _sectionStyle.normal.textColor = new Color(0.68f, 0.78f, 0.88f);

                _subStyle = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleLeft };
                _subStyle.normal.textColor = new Color(0.90f, 0.95f, 1.0f);

                _hintStyle = new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleLeft };
                _hintStyle.normal.textColor = new Color(0.95f, 0.95f, 0.95f);

                _btnStyle = new GUIStyle(GUI.skin.button) { fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
                _btnStyle.normal.background = _darkTex;
                _btnStyle.normal.textColor = Color.white;

                _btnActiveStyle = new GUIStyle(_btnStyle);
                _btnActiveStyle.normal.background = _accentTex;
                _btnActiveStyle.normal.textColor = new Color(0.08f, 0.06f, 0.03f);

                _btnToonStyle = new GUIStyle(_btnStyle);
                _btnToonStyle.normal.background = _toonTex;
                _btnToonStyle.normal.textColor = new Color(0.03f, 0.08f, 0.11f);

                _btnDangerStyle = new GUIStyle(_btnStyle);
                _btnDangerStyle.normal.background = _dangerTex;
                _btnDangerStyle.normal.textColor = Color.white;

                _centerBoldStyle = new GUIStyle(GUI.skin.label) { fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
                _centerBoldStyle.normal.textColor = Color.white;

                _miniBadgeStyle = new GUIStyle(GUI.skin.label) { fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleLeft };
                _miniBadgeStyle.normal.textColor = Color.white;

                _miniSubStyle = new GUIStyle(GUI.skin.label) { fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleLeft };
                _miniSubStyle.normal.textColor = new Color(0.94f, 0.97f, 1.0f);

                _keyBadgeStyle = new GUIStyle(GUI.skin.label) { fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
                _keyBadgeStyle.normal.textColor = Color.white;
            }

            _titleStyle.fontSize      = Mathf.RoundToInt(14.5f * uiScale);
            _sectionStyle.fontSize    = Mathf.RoundToInt(11.0f * uiScale);
            _subStyle.fontSize        = Mathf.RoundToInt(11.5f * uiScale);
            _hintStyle.fontSize       = Mathf.RoundToInt(11.2f * uiScale);
            _btnStyle.fontSize        = Mathf.RoundToInt(11.8f * uiScale);
            _btnActiveStyle.fontSize  = Mathf.RoundToInt(11.8f * uiScale);
            _btnToonStyle.fontSize    = Mathf.RoundToInt(11.8f * uiScale);
            _btnDangerStyle.fontSize  = Mathf.RoundToInt(11.8f * uiScale);
            _centerBoldStyle.fontSize = Mathf.RoundToInt(12.8f * uiScale);
            _miniBadgeStyle.fontSize  = Mathf.RoundToInt(11.2f * uiScale);
            _miniSubStyle.fontSize    = Mathf.RoundToInt(9.8f * uiScale);
            _keyBadgeStyle.fontSize   = Mathf.RoundToInt(16.0f * uiScale);
        }

        private static Texture2D MakeTex(Color col)
        {
            var t = new Texture2D(1, 1);
            t.SetPixel(0, 0, col);
            t.Apply();
            return t;
        }

        private void OnGUI()
        {
            if (KalyeahMatchManager.ShouldHideGameplayHud) return;
            Rect safe = Screen.safeArea;
            float uiScale = Mathf.Clamp(safe.height / 720f, 0.85f, 1.80f);
            EnsureStyles(uiScale);

            bool mobileMode = playerController != null && playerController.IsMobileMode();
            float topY = (Screen.height - safe.yMax) + 8f * uiScale;
            float leftX = safe.xMin + 10f * uiScale;
            float rightX = safe.xMax - 10f * uiScale;

            if (valorantMinimap != null && valorantMinimap.IsMegamapOpen) return;
            if (IsSettingsDrawerOpen)
            {
                DrawSettingsDrawer(safe, uiScale, mobileMode);
                return;
            }

            float gearW = (mobileMode ? 156f : 178f) * uiScale;
            float btnH = 34f * uiScale;

            // CLEAN RECORDING MODE: Zero visible HUD/buttons, while EVERY mobile touch control remains 100% pressable
            // AND tapping the invisible top-right corner immediately reopens Settings to turn Record Mode off!
            if (MobileTouchControls.IsHudHiddenForRecording)
            {
                float hotW = Mathf.Max(gearW, 140f * uiScale);
                float hotH = Mathf.Max(btnH, 48f * uiScale);
                if (GUI.Button(new Rect(rightX - hotW, topY, hotW, hotH), GUIContent.none, GUIStyle.none))
                {
                    ToggleSettingsDrawer();
                }

                if (_recordToastTimer > 0.01f && !string.IsNullOrEmpty(_recordToastMsg))
                {
                    float alpha = Mathf.Clamp01(_recordToastTimer / 0.65f);
                    float cxRec = Screen.width * 0.5f;
                    float twRec = Mathf.Min(Screen.width * 0.82f, 560f * uiScale);
                    float thRec = 28f * uiScale;
                    Color prev = GUI.color;
                    GUI.color = new Color(1f, 1f, 1f, alpha);
                    GUI.Box(new Rect(cxRec - twRec * 0.5f, topY + 6f * uiScale, twRec, thRec), GUIContent.none, _boxStyle);
                    _centerBoldStyle.normal.textColor = new Color(1.0f, 0.42f, 0.40f, alpha);
                    GUI.Label(new Rect(cxRec - twRec * 0.5f, topY + 6f * uiScale, twRec, thRec), _recordToastMsg, _centerBoldStyle);
                    GUI.color = prev;
                }
                return;
            }

            // 1. TOP-LEFT TELEMETRY PILL (Exact existing HUD style!)
            string lodShort = graphicsManager != null ? graphicsManager.ActiveLodShortLabel : "LOD0 · C01";
            float pillH = (mobileMode ? 30f : 34f) * uiScale;
            float pillW = (mobileMode ? 248f : 300f) * uiScale;
            GUI.Box(new Rect(leftX, topY, pillW, pillH), GUIContent.none, _boxStyle);
            GUI.Label(new Rect(leftX + 10f * uiScale, topY, pillW - 16f * uiScale, pillH),
                $"{mapDisplayName}  |  {Mathf.RoundToInt(_fpsSmooth)} FPS  |  {lodShort}", _titleStyle);

            if (!mobileMode)
            {
                string zoneLabel = null;
                if (Branch.Gameplay.BranchZoneCallout.CurrentZone != null &&
                    !string.IsNullOrEmpty(Branch.Gameplay.BranchZoneCallout.CurrentZone.zoneDisplayName))
                {
                    zoneLabel = Branch.Gameplay.BranchZoneCallout.CurrentZone.zoneDisplayName;
                }
                if (string.IsNullOrEmpty(zoneLabel))
                    zoneLabel = (teleports != null && teleports.Length > 0) ? teleports[_currentTeleportIndex].label : "Breaker Spawn";
                GUI.Label(new Rect(leftX + 4f * uiScale, topY + pillH + 2f * uiScale, 340f * uiScale, 20f * uiScale),
                    $"Zone: {zoneLabel}", _subStyle);
            }

            // 2. TOP-RIGHT CLUSTER (12-Hero Switcher + REC Hide-HUD + 4F/2F + [F1] GRAPHICS & LOD)
            if (GUI.Button(new Rect(rightX - gearW, topY, gearW, btnH),
                mobileMode ? "⚙ GRAPHICS & LOD" : "[F1] GRAPHICS & LOD", _btnToonStyle))
            {
                ToggleSettingsDrawer();
            }

            float nextRightX = rightX - gearW - 6f * uiScale;
            if (mobileMode && playerController != null && playerController.mobileControls != null)
            {
                float layW = 46f * uiScale;
                string layLbl = playerController.mobileControls.fourFingerLayout ? "4F" : "2F";
                if (GUI.Button(new Rect(nextRightX - layW, topY, layW, btnH), layLbl, _btnStyle))
                    playerController.mobileControls.ToggleLayoutMode();
                nextRightX -= (layW + 6f * uiScale);
            }

            // One-tap REC button: hides ALL HUD & buttons while keeping every mobile touch button 100% pressable!
            float recW = (mobileMode ? 52f : 64f) * uiScale;
            if (GUI.Button(new Rect(nextRightX - recW, topY, recW, btnH), mobileMode ? "● REC" : "[F2] REC", _btnDangerStyle))
            {
                ToggleRecordHideMode();
                return;
            }
            nextRightX -= (recW + 6f * uiScale);

            bool inMatch = KalyeahMatchManager.Instance != null && KalyeahMatchManager.Instance.IsInSkirmishMatch;
            if (!inMatch && Blend12HeroSwitcher.Instance != null)
            {
                var meta = YoungstarRoster.Get(Blend12HeroSwitcher.Instance.ActiveHero);
                int num = Blend12HeroSwitcher.Instance.ActiveIndex + 1;
                float heroW = (mobileMode ? 132f : 186f) * uiScale;
                string hLbl = mobileMode ? $"⇄ {meta.shortName}" : $"[K] {meta.shortName} ({num}/12)";
                if (GUI.Button(new Rect(nextRightX - heroW, topY, heroW, btnH), hLbl, _btnActiveStyle))
                    Blend12HeroSwitcher.Instance.NextHero();
            }
            else if (inMatch)
            {
                float menuW = (mobileMode ? 104f : 124f) * uiScale;
                if (GUI.Button(new Rect(nextRightX - menuW, topY, menuW, btnH), "◀ HEROES", _btnStyle))
                    KalyeahMatchManager.Instance.EnterHeroSelect();
            }

            // 2B. TARGET BOT FLOATING HP BARS
            DrawEnemyTargetBotHUD(safe, uiScale);

            // 3. CENTER DYNAMIC TIRADOR CROSSHAIR (Hidden cleanly during cinematic Bato-Bato-Pik duel!)
            bool inDuel = playerController != null && playerController.nardaSkills != null && playerController.nardaSkills.IsDuelActive;
            if (!inDuel)
                DrawCenterCrosshair(uiScale);

            // 4. TOP-CENTER OBJECTIVE BANNER (Breakers vs Keepers · Bridge A & B)
            DrawObjectiveBanner(uiScale, topY, mobileMode);

            // 5. TOAST BANNER
            float cx = Screen.width * 0.5f;
            if (visualStyleSwitcher != null && !string.IsNullOrEmpty(visualStyleSwitcher.ActiveToastMessage))
            {
                float alpha = visualStyleSwitcher.ActiveToastAlpha;
                float tW = Mathf.Min(Screen.width * 0.52f, 460f * uiScale);
                float tH = 26f * uiScale;
                float tY = topY + 42f * uiScale;
                Color prevCol = GUI.color;
                GUI.color = new Color(1f, 1f, 1f, alpha);
                GUI.Box(new Rect(cx - tW * 0.5f, tY, tW, tH), GUIContent.none, _boxStyle);
                _centerBoldStyle.normal.textColor = new Color(0.32f, 0.96f, 0.92f, alpha);
                GUI.Label(new Rect(cx - tW * 0.5f, tY, tW, tH), visualStyleSwitcher.ActiveToastMessage, _centerBoldStyle);
                GUI.color = prevCol;
            }

            // 5B. SHARED CUSTOM SKILL PROMPT BANNER (Desktop + Mobile, automatically driven by IYoungstarSkillController.ActivePromptBanner!)
            var cskBanner = playerController != null ? playerController.customSkills : null;
            if (cskBanner != null && !string.IsNullOrEmpty(cskBanner.ActivePromptBanner))
            {
                float bw = Mathf.Min(Screen.width * 0.72f, 540f * uiScale);
                float bh = 28f * uiScale;
                float by = mobileMode ? (topY + 74f * uiScale) : (Screen.height - 134f * uiScale);
                GUI.Box(new Rect(cx - bw * 0.5f, by, bw, bh), GUIContent.none, _boxStyle);
                _centerBoldStyle.normal.textColor = new Color(1.00f, 0.90f, 0.44f, 1.0f);
                GUI.Label(new Rect(cx - bw * 0.5f, by, bw, bh), cskBanner.ActivePromptBanner, _centerBoldStyle);
            }

            // 6. BOTTOM DESKTOP SKILL DOCK (EXACT LAYOUT — WITH NO SKILL ICONS YET!) + LIVE CROUCH/SLIDE CARD + TIRADOR AMMO + CONTROLS BAR
            if (!mobileMode)
            {
                float cardW = 148f * uiScale;
                float cardH = 50f * uiScale;
                float cardGap = 10f * uiScale;
                float stanceW = 126f * uiScale;
                float ammoW = 148f * uiScale;
                float totalW = cardW * 3f + cardGap * 4f + stanceW + ammoW;
                float dx = cx - totalW * 0.5f;
                float barH = 26f * uiScale;
                float barY = Screen.height - barH - 8f * uiScale;
                float dy = barY - cardH - 8f * uiScale;

                var heroMeta = Blend12HeroSwitcher.Instance != null
                    ? YoungstarRoster.Get(Blend12HeroSwitcher.Instance.ActiveHero)
                    : YoungstarRoster.All[0];

                var nardaSk = playerController != null ? playerController.nardaSkills : null;
                var kardingSk = playerController != null ? playerController.kardingSkills : null;
                var jumongSk = playerController != null ? playerController.jumongSkills : null;
                var csk = playerController != null ? playerController.customSkills : null;
                if (nardaSk != null)
                {
                    Color mint = new Color(0.149f, 0.851f, 0.608f, 0.96f);
                    Color gold = new Color(1.000f, 0.816f, 0.212f, 0.98f);

                    bool pikoBlink = nardaSk.IsPikoBlinkable;
                    string pikoSub = nardaSk.IsPikoInFlight ? "Z · MID-SKIP!"
                                   : (nardaSk.IsPikoBeaconActive ? $"Z · BLINK ({nardaSk.PikoBeaconRemaining:F0}s)"
                                   : (nardaSk.EquippedSkill == NardaEquippedSkill.Piko ? "LMB · RMB DROP"
                                   : (nardaSk.IsNardaBahayBoostActive ? "BAHAY BOOST!"
                                   : (nardaSk.PikoCooldownRemaining > 0.05f ? $"{nardaSk.PikoCooldownRemaining:F1}s CD" : "Z · PIKO"))));
                    DrawLiveSkillCard(new Rect(dx, dy, cardW, cardH), "Z", "PIKO BLINK", pikoSub, _icoPikoBlink,
                        pikoBlink ? gold : mint,
                        nardaSk.EquippedSkill == NardaEquippedSkill.Piko || pikoBlink || nardaSk.IsNardaBahayBoostActive,
                        nardaSk.PikoCooldownRemaining > 0.05f && !pikoBlink, uiScale);

                    string pitikSub = nardaSk.EquippedSkill == NardaEquippedSkill.PitikBulag ? "LMB R / RMB L"
                                    : (nardaSk.PitikCooldownRemaining > 0.05f ? $"{nardaSk.PitikCooldownRemaining:F1}s CD" : "C · EQUIP");
                    DrawLiveSkillCard(new Rect(dx + (cardW + cardGap), dy, cardW, cardH), "C", "PITIK BULAG", pitikSub, _icoPitikBulag,
                        mint, nardaSk.EquippedSkill == NardaEquippedSkill.PitikBulag, nardaSk.PitikCooldownRemaining > 0.05f, uiScale);

                    string ultSub = nardaSk.IsDuelActive ? "IN DUEL!"
                                  : (nardaSk.EquippedSkill == NardaEquippedSkill.BatoPik ? "LMB CAST WAVE"
                                  : (nardaSk.UltCooldownRemaining > 0.05f ? $"{nardaSk.UltCooldownRemaining:F1}s CD" : "X · ULT"));
                    DrawLiveSkillCard(new Rect(dx + (cardW + cardGap) * 2f, dy, cardW, cardH), "X", "BATO-PIK", ultSub, _icoBatoPik,
                        gold, nardaSk.EquippedSkill == NardaEquippedSkill.BatoPik || nardaSk.IsDuelActive, nardaSk.UltCooldownRemaining > 0.05f && !nardaSk.IsDuelActive, uiScale);
                }
                else if (kardingSk != null)
                {
                    Color teal  = new Color(0.20f, 0.90f, 0.80f, 0.96f);
                    Color sky   = new Color(0.42f, 0.86f, 1.00f, 0.96f);
                    Color amber = new Color(1.00f, 0.68f, 0.20f, 0.98f);

                    bool s1Hot = kardingSk.IsBeetlePiloting || kardingSk.EquippedSkill == KardingEquippedSkill.Salagubang;
                    string s1Sub = kardingSk.IsBeetlePiloting ? (kardingSk.IsBeetleDartReady ? $"POV ({kardingSk.BeetleFlightRemaining:F0}s) · DART" : $"POV ({kardingSk.BeetleFlightRemaining:F0}s)")
                                 : (kardingSk.EquippedSkill == KardingEquippedSkill.Salagubang ? "LMB LAUNCH"
                                 : (kardingSk.SalagubangCooldownRemaining > 0.05f ? $"{kardingSk.SalagubangCooldownRemaining:F1}s CD" : "Z · SCOUT"));
                    DrawLiveSkillCard(new Rect(dx, dy, cardW, cardH), "Z", "SALAGUBANG", s1Sub, _icoSalagubang,
                        kardingSk.IsBeetlePiloting ? amber : teal, s1Hot,
                        kardingSk.SalagubangCooldownRemaining > 0.05f && !s1Hot, uiScale);

                    bool s2Hot = kardingSk.IsHideSkillActive;
                    string s2Sub = kardingSk.IsHideSkillActive
                        ? (kardingSk.IsCloaked ? $"HIDDEN ({kardingSk.HideRemaining:F0}s)" : $"RE-CLOAK ({kardingSk.HideRemaining:F0}s)")
                        : (kardingSk.HideCooldownRemaining > 0.05f ? $"{kardingSk.HideCooldownRemaining:F1}s CD" : "C · HIDE");
                    DrawLiveSkillCard(new Rect(dx + (cardW + cardGap), dy, cardW, cardH), "C", "HIDING SPOT", s2Sub, _icoTaguTaguan,
                        sky, s2Hot, kardingSk.HideCooldownRemaining > 0.05f && !s2Hot, uiScale);

                    bool ultHot = kardingSk.IsUltCasting;
                    string ultSub = ultHot ? "COUNTING!"
                                  : (kardingSk.UltCooldownRemaining > 0.05f ? $"{kardingSk.UltCooldownRemaining:F1}s CD" : "X · INSTANT");
                    DrawLiveSkillCard(new Rect(dx + (cardW + cardGap) * 2f, dy, cardW, cardH), "X", "SEEKER'S CNT", ultSub, _icoSeekersCount,
                        amber, ultHot, kardingSk.UltCooldownRemaining > 0.05f && !ultHot, uiScale);
                }
                else if (jumongSk != null)
                {
                    Color palay = new Color(0.98f, 0.80f, 0.28f, 0.96f);
                    Color leaf  = new Color(0.36f, 0.86f, 0.34f, 0.96f);
                    Color amber = new Color(1.00f, 0.66f, 0.18f, 0.98f);

                    bool s1Hot = jumongSk.IsSackDashing;
                    string s1Sub = s1Hot ? "HOP DASH!"
                                 : (jumongSk.SackDashCooldownRemaining > 0.05f ? $"{jumongSk.SackDashCooldownRemaining:F1}s CD" : "Z · DASH");
                    DrawLiveSkillCard(new Rect(dx, dy, cardW, cardH), "Z", "SACK RACE", s1Sub, _icoSackRace,
                        palay, s1Hot, jumongSk.SackDashCooldownRemaining > 0.05f && !s1Hot, uiScale);

                    bool s2Hot = jumongSk.EquippedSkill == JumongEquippedSkill.JumpRope;
                    string s2Sub = s2Hot ? "LMB · RMB ROT"
                                 : (jumongSk.JumpRopeCooldownRemaining > 0.05f ? $"{jumongSk.JumpRopeCooldownRemaining:F1}s CD" : "C · SNARE");
                    DrawLiveSkillCard(new Rect(dx + (cardW + cardGap), dy, cardW, cardH), "C", "JUMP ROPE", s2Sub, _icoJumpRope,
                        leaf, s2Hot, jumongSk.JumpRopeCooldownRemaining > 0.05f && !s2Hot, uiScale);

                    bool ultHot = jumongSk.IsUltActive || jumongSk.IsBakaPreviewing || jumongSk.HasPlacedBaka;
                    string ultSub = jumongSk.IsUltAiming ? "LMB · SLAM!"
                                  : (jumongSk.IsUltActive ? "VAULTING!"
                                  : (jumongSk.IsBakaPreviewing ? "LMB · PLACE"
                                  : (jumongSk.HasPlacedBaka ? $"SPRINT · {jumongSk.PlacedBakaRemaining:F0}s"
                                  : (jumongSk.UltCooldownRemaining > 0.05f ? $"{jumongSk.UltCooldownRemaining:F1}s CD" : "X · BAKA"))));
                    DrawLiveSkillCard(new Rect(dx + (cardW + cardGap) * 2f, dy, cardW, cardH), "X", "LEAPFROG", ultSub, _icoLeapfrogSlam,
                        amber, ultHot, jumongSk.UltCooldownRemaining > 0.05f && !ultHot, uiScale);
                }
                else if (csk != null)
                {
                    for (int s = 1; s <= 3; s++)
                    {
                        YoungstarSkillSlotHUD slot = csk.GetSkillSlotHUD(s);
                        string keyLbl = string.IsNullOrEmpty(slot.keyLabel) ? (s == 1 ? "Z" : (s == 2 ? "C" : "X")) : slot.keyLabel;
                        string title = string.IsNullOrEmpty(slot.title) ? (s == 3 ? "ULTIMATE" : $"SKILL {s}") : slot.title;
                        string sub = string.IsNullOrEmpty(slot.subtitle) ? keyLbl : slot.subtitle;
                        Color accent = slot.accentColor.a > 0.01f ? slot.accentColor : heroMeta.accentColor;
                        Texture2D icon = GetCachedIcon(slot.iconResource);
                        DrawLiveSkillCard(new Rect(dx + (cardW + cardGap) * (s - 1), dy, cardW, cardH),
                            keyLbl, title, sub, icon, accent, slot.isActiveOrHot, slot.isOnCooldown && !slot.isActiveOrHot, uiScale);
                    }
                }
                else
                {
                    DrawNoIconSkillCard(new Rect(dx, dy, cardW, cardH), "Z", "SKILL 1", new Color(0.28f, 0.94f, 0.96f, 0.92f), false, uiScale);
                    DrawNoIconSkillCard(new Rect(dx + (cardW + cardGap), dy, cardW, cardH), "C", "SKILL 2", heroMeta.accentColor, false, uiScale);
                    DrawNoIconSkillCard(new Rect(dx + (cardW + cardGap) * 2f, dy, cardW, cardH), "X", "ULTIMATE", new Color(1.0f, 0.86f, 0.24f, 0.96f), true, uiScale);
                }

                // Dynamic [CTRL] Stance Card: displays Crouch icon by default and replaces it with Slide while running/sliding!
                bool showSlide = playerController != null && playerController.IsSlideContextActive;
                bool isSlidingNow = playerController != null && playerController.IsSliding;
                bool isCrouchingNow = playerController != null && playerController.IsCrouching;
                bool slideReady = playerController == null || playerController.IsSlideReady;
                Rect stanceRect = new Rect(dx + (cardW + cardGap) * 3f, dy, stanceW, cardH);
                DrawStanceActionCard(stanceRect, showSlide, isSlidingNow, isCrouchingNow, slideReady, uiScale);

                Rect ammoRect = new Rect(stanceRect.xMax + cardGap, dy, ammoW, cardH);
                GUI.Box(ammoRect, GUIContent.none, _boxStyle);
                GUI.color = new Color(1.0f, 0.84f, 0.28f, 0.92f);
                GUI.DrawTexture(new Rect(ammoRect.x, ammoRect.y, ammoRect.width, 3f * uiScale), _whiteTex);
                GUI.color = Color.white;

                string ammoTxt = playerController != null && playerController.IsReloading
                    ? "RELOADING\nSTONES..."
                    : $"TIRADOR\n{(playerController != null ? playerController.CurrentPebbles : 12)} / {(playerController != null ? playerController.maxPebbles : 12)}";
                _centerBoldStyle.normal.textColor = (playerController != null && playerController.IsReloading)
                    ? new Color(0.32f, 0.96f, 1.0f)
                    : Color.white;
                GUI.Label(ammoRect, ammoTxt, _centerBoldStyle);

                string styleLabel = visualStyleSwitcher != null ? visualStyleSwitcher.StyleShortLabel : "TOON";
                string ctrlHint = showSlide ? "Ctrl Slide" : "Ctrl Crouch";
                bool locked = Cursor.lockState == CursorLockMode.Locked;
                float barW = Mathf.Min(Screen.width - 32f * uiScale, 1120f * uiScale);
                float barX = cx - barW * 0.5f;
                GUI.Box(new Rect(barX, barY, barW, barH), GUIContent.none, _boxStyle);
                _centerBoldStyle.normal.textColor = new Color(0.92f, 0.96f, 1.0f, 0.95f);
                GUI.Label(new Rect(barX + 8f * uiScale, barY, barW - 16f * uiScale, barH),
                    $"WASD Move · Shift Sprint · {ctrlHint} · Space Jump · LMB Shoot · R Reload · J/K 12 Kids · T Teleport · B Bot · Tab Map · F1 Menu · V {styleLabel} · {(locked ? "Esc Cursor" : "Click Lock")}",
                    _centerBoldStyle);
            }
        }

        private void DrawStanceActionCard(Rect r, bool showSlide, bool isSlidingNow, bool isCrouchingNow, bool slideReady, float uiScale)
        {
            GUI.Box(r, GUIContent.none, _boxStyle);
            Color accent = showSlide
                ? (isSlidingNow ? new Color(1.0f, 0.86f, 0.24f, 1.0f) : (slideReady ? new Color(1.0f, 0.78f, 0.28f, 0.94f) : new Color(0.65f, 0.70f, 0.76f, 0.72f)))
                : (isCrouchingNow ? new Color(0.28f, 0.95f, 0.92f, 0.98f) : new Color(0.62f, 0.76f, 0.88f, 0.72f));

            GUI.color = accent;
            GUI.DrawTexture(new Rect(r.x, r.y, r.width, 3f * uiScale), _whiteTex);

            float boxSz = 36f * uiScale;
            Rect iconBox = new Rect(r.x + 8f * uiScale, r.y + (r.height - boxSz) * 0.5f + 1f, boxSz, boxSz);
            GUI.color = (isSlidingNow || isCrouchingNow)
                ? new Color(accent.r, accent.g, accent.b, 0.24f)
                : new Color(1f, 1f, 1f, 0.08f);
            GUI.DrawTexture(iconBox, _whiteTex);

            GUI.color = new Color(accent.r, accent.g, accent.b, 0.62f);
            float bd = Mathf.Max(1.2f, 1.4f * uiScale);
            GUI.DrawTexture(new Rect(iconBox.x, iconBox.y, iconBox.width, bd), _whiteTex);
            GUI.DrawTexture(new Rect(iconBox.x, iconBox.yMax - bd, iconBox.width, bd), _whiteTex);
            GUI.DrawTexture(new Rect(iconBox.x, iconBox.y, bd, iconBox.height), _whiteTex);
            GUI.DrawTexture(new Rect(iconBox.xMax - bd, iconBox.y, bd, iconBox.height), _whiteTex);

            Texture2D icon = showSlide ? (_icoSlide ?? _icoCrouch) : _icoCrouch;
            if (icon != null)
            {
                float pad = 3f * uiScale;
                GUI.color = (showSlide && !slideReady && !isSlidingNow)
                    ? new Color(1f, 1f, 1f, 0.55f)
                    : (isSlidingNow || isCrouchingNow ? accent : Color.white);
                GUI.DrawTexture(new Rect(iconBox.x + pad, iconBox.y + pad, iconBox.width - pad * 2f, iconBox.height - pad * 2f), icon, ScaleMode.ScaleToFit);
            }

            GUI.color = Color.white;
            float tx = iconBox.xMax + 8f * uiScale;
            float tw = r.xMax - tx - 4f * uiScale;
            _miniBadgeStyle.normal.textColor = (isSlidingNow || isCrouchingNow) ? accent : Color.white;
            GUI.Label(new Rect(tx, r.y + 8f * uiScale, tw, 18f * uiScale), showSlide ? "SLIDE" : "CROUCH", _miniBadgeStyle);
            _miniSubStyle.normal.textColor = showSlide
                ? new Color(1.0f, 0.86f, 0.48f, 0.92f)
                : new Color(0.68f, 0.78f, 0.88f, 0.90f);
            string subLbl = isSlidingNow ? "SLIDING" : (showSlide ? (slideReady ? "CTRL · RUN" : "COOLDOWN") : (isCrouchingNow ? "CROUCHED" : "CTRL"));
            GUI.Label(new Rect(tx, r.y + 26f * uiScale, tw, 16f * uiScale), subLbl, _miniSubStyle);
        }

        private void DrawLiveSkillCard(Rect r, string hotkey, string label, string subText, Texture2D icon, Color accent, bool isActive, bool isCooldown, float uiScale)
        {
            GUI.Box(r, GUIContent.none, _boxStyle);
            Color topCol = isCooldown ? new Color(0.50f, 0.56f, 0.64f, 0.70f) : accent;
            GUI.color = topCol;
            GUI.DrawTexture(new Rect(r.x, r.y, r.width, 3f * uiScale), _whiteTex);

            float boxSz = 36f * uiScale;
            Rect iconBox = new Rect(r.x + 8f * uiScale, r.y + (r.height - boxSz) * 0.5f + 1f, boxSz, boxSz);
            GUI.color = isActive ? new Color(accent.r, accent.g, accent.b, 0.28f) : new Color(1f, 1f, 1f, 0.08f);
            GUI.DrawTexture(iconBox, _whiteTex);

            GUI.color = new Color(topCol.r, topCol.g, topCol.b, isActive ? 0.95f : 0.62f);
            float bd = Mathf.Max(1.2f, 1.5f * uiScale);
            GUI.DrawTexture(new Rect(iconBox.x, iconBox.y, iconBox.width, bd), _whiteTex);
            GUI.DrawTexture(new Rect(iconBox.x, iconBox.yMax - bd, iconBox.width, bd), _whiteTex);
            GUI.DrawTexture(new Rect(iconBox.x, iconBox.y, bd, iconBox.height), _whiteTex);
            GUI.DrawTexture(new Rect(iconBox.xMax - bd, iconBox.y, bd, iconBox.height), _whiteTex);

            if (icon != null)
            {
                float pad = 3f * uiScale;
                GUI.color = isCooldown ? new Color(1f, 1f, 1f, 0.42f) : (isActive ? accent : Color.white);
                GUI.DrawTexture(new Rect(iconBox.x + pad, iconBox.y + pad, iconBox.width - pad * 2f, iconBox.height - pad * 2f), icon, ScaleMode.ScaleToFit);
            }
            else
            {
                GUI.color = Color.white;
                _keyBadgeStyle.normal.textColor = topCol;
                GUI.Label(iconBox, hotkey, _keyBadgeStyle);
            }

            GUI.color = Color.white;
            float tx = iconBox.xMax + 8f * uiScale;
            float tw = r.xMax - tx - 4f * uiScale;
            _miniBadgeStyle.normal.textColor = isActive ? accent : Color.white;
            GUI.Label(new Rect(tx, r.y + 8f * uiScale, tw, 18f * uiScale), label, _miniBadgeStyle);
            _miniSubStyle.normal.textColor = isActive ? new Color(1f, 0.94f, 0.66f, 0.98f) : new Color(0.68f, 0.78f, 0.88f, 0.92f);
            GUI.Label(new Rect(tx, r.y + 26f * uiScale, tw, 16f * uiScale), subText, _miniSubStyle);
        }

        private void DrawNoIconSkillCard(Rect r, string hotkey, string label, Color accent, bool isUlt, float uiScale)
        {
            GUI.Box(r, GUIContent.none, _boxStyle);
            GUI.color = accent;
            GUI.DrawTexture(new Rect(r.x, r.y, r.width, 3f * uiScale), _whiteTex);

            // Empty placeholder icon slot box displaying ONLY the hotkey letter (NO skill icons yet!)
            float boxSz = 34f * uiScale;
            Rect badgeR = new Rect(r.x + 8f * uiScale, r.y + (r.height - boxSz) * 0.5f + 1f, boxSz, boxSz);
            GUI.color = new Color(1f, 1f, 1f, 0.08f);
            GUI.DrawTexture(badgeR, _whiteTex);
            GUI.color = new Color(accent.r, accent.g, accent.b, 0.55f);
            float bd = Mathf.Max(1.2f, 1.4f * uiScale);
            GUI.DrawTexture(new Rect(badgeR.x, badgeR.y, badgeR.width, bd), _whiteTex);
            GUI.DrawTexture(new Rect(badgeR.x, badgeR.yMax - bd, badgeR.width, bd), _whiteTex);
            GUI.DrawTexture(new Rect(badgeR.x, badgeR.y, bd, badgeR.height), _whiteTex);
            GUI.DrawTexture(new Rect(badgeR.xMax - bd, badgeR.y, bd, badgeR.height), _whiteTex);

            GUI.color = Color.white;
            _keyBadgeStyle.normal.textColor = accent;
            GUI.Label(badgeR, hotkey, _keyBadgeStyle);

            float tx = badgeR.xMax + 8f * uiScale;
            float tw = r.xMax - tx - 4f * uiScale;
            _miniBadgeStyle.normal.textColor = Color.white;
            GUI.Label(new Rect(tx, r.y + 8f * uiScale, tw, 18f * uiScale), label, _miniBadgeStyle);
            _miniSubStyle.normal.textColor = new Color(0.68f, 0.78f, 0.88f, 0.90f);
            GUI.Label(new Rect(tx, r.y + 26f * uiScale, tw, 16f * uiScale), isUlt ? "TBA · ULT" : "TBA · NO ICON", _miniSubStyle);
        }

        private void DrawCenterCrosshair(float uiScale)
        {
            bool aiming = playerController != null && playerController.IsAiming;
            bool charging = playerController != null && playerController.IsCharging;
            float charge01 = playerController != null ? playerController.DrawCharge : 0f;
            float recoilKick = playerController != null ? playerController.CrosshairRecoilKick : 0f;
            bool reloading = playerController != null && playerController.IsReloading;
            float reload01 = playerController != null ? playerController.ReloadProgress01 : 0f;

            float cx = Screen.width * 0.5f;
            float cy = Screen.height * 0.5f;
            float baseGap = aiming ? 4.5f : 8.5f;
            float cGap = (Mathf.Lerp(baseGap, 2.4f, charge01) + recoilKick * 7.5f) * uiScale;
            float cLen = (aiming ? 8.5f : 6.5f) * uiScale;
            float thick = Mathf.Max(2f, 2f * uiScale);

            bool aimLocked = playerController != null && playerController.AimAssistLocked;
            Color crossCol = reloading ? new Color(0.45f, 0.94f, 1.0f, 0.72f)
                           : (charging ? Color.Lerp(new Color(1.0f, 0.90f, 0.45f, 0.96f), new Color(1.0f, 0.58f, 0.18f, 1.0f), charge01)
                           : (aimLocked ? new Color(1.0f, 0.36f, 0.30f, 0.98f)
                           : (aiming ? new Color(1.0f, 0.86f, 0.35f, 0.95f) : new Color(1f, 1f, 1f, 0.88f))));

            GUI.color = crossCol;
            GUI.DrawTexture(new Rect(cx - thick * 0.75f, cy - thick * 0.75f, thick * 1.5f, thick * 1.5f), _whiteTex);
            GUI.DrawTexture(new Rect(cx - cGap - cLen, cy - thick * 0.5f, cLen, thick), _whiteTex);
            GUI.DrawTexture(new Rect(cx + cGap, cy - thick * 0.5f, cLen, thick), _whiteTex);
            GUI.DrawTexture(new Rect(cx - thick * 0.5f, cy - cGap - cLen, thick, cLen), _whiteTex);
            GUI.DrawTexture(new Rect(cx - thick * 0.5f, cy + cGap, thick, cLen), _whiteTex);

            if (PlaytestHitmarker.Timer > 0f)
            {
                float maxT = PlaytestHitmarker.WasBreak ? 0.24f : 0.16f;
                float alpha = Mathf.Clamp01(PlaytestHitmarker.Timer / maxT);
                float spread = (PlaytestHitmarker.WasBreak ? 14f : 10f) * uiScale * (1.25f - 0.25f * alpha);
                float tickSz = (PlaytestHitmarker.WasBreak ? 7.5f : 5.5f) * uiScale;
                float hThick = Mathf.Max(2.2f, 2.4f * uiScale);
                Color hmCol = PlaytestHitmarker.Color;
                GUI.color = new Color(hmCol.r, hmCol.g, hmCol.b, alpha);
                Matrix4x4 prevM = GUI.matrix;
                GUIUtility.RotateAroundPivot(45f, new Vector2(cx, cy));
                GUI.DrawTexture(new Rect(cx - spread - tickSz, cy - hThick * 0.5f, tickSz, hThick), _whiteTex);
                GUI.DrawTexture(new Rect(cx + spread, cy - hThick * 0.5f, tickSz, hThick), _whiteTex);
                GUI.DrawTexture(new Rect(cx - hThick * 0.5f, cy - spread - tickSz, hThick, tickSz), _whiteTex);
                GUI.DrawTexture(new Rect(cx - hThick * 0.5f, cy + spread, hThick, tickSz), _whiteTex);
                GUI.matrix = prevM;
            }

            if (charging && charge01 > 0.05f)
            {
                float bw = 54f * uiScale;
                float bh = 4.5f * uiScale;
                float by = cy + cGap + cLen + 10f * uiScale;
                GUI.color = new Color(0.04f, 0.06f, 0.10f, 0.75f);
                GUI.DrawTexture(new Rect(cx - bw * 0.5f - 1f, by - 1f, bw + 2f, bh + 2f), _whiteTex);
                GUI.color = Color.Lerp(new Color(1.0f, 0.86f, 0.30f, 0.96f), new Color(1.0f, 0.48f, 0.14f, 1.0f), charge01);
                GUI.DrawTexture(new Rect(cx - bw * 0.5f, by, bw * Mathf.Clamp01(charge01), bh), _whiteTex);
            }
            else if (reloading)
            {
                float bw = 96f * uiScale;
                float bh = 5.5f * uiScale;
                float by = cy + cGap + cLen + 12f * uiScale;
                GUI.color = new Color(0.04f, 0.07f, 0.12f, 0.82f);
                GUI.DrawTexture(new Rect(cx - bw * 0.5f - 1.5f, by - 1.5f, bw + 3f, bh + 3f), _whiteTex);
                GUI.color = new Color(0.24f, 0.94f, 1.0f, 0.96f);
                GUI.DrawTexture(new Rect(cx - bw * 0.5f, by, bw * Mathf.Clamp01(reload01), bh), _whiteTex);
                GUI.color = Color.white;
                _centerBoldStyle.normal.textColor = new Color(0.88f, 0.98f, 1.0f, 0.95f);
                GUI.Label(new Rect(cx - 85f * uiScale, by + bh + 2f * uiScale, 170f * uiScale, 20f * uiScale), "RELOADING STONES...", _centerBoldStyle);
            }
            GUI.color = Color.white;
        }

        private void DrawObjectiveBanner(float uiScale, float topY, bool mobileMode)
        {
            float cx = Screen.width * 0.5f;
            var mm = KalyeahMatchManager.Instance;
            bool inMatch = mm != null && mm.IsInSkirmishMatch;

            float pillW = mobileMode
                ? Mathf.Min(Screen.safeArea.width * (inMatch ? 0.34f : 0.28f), (inMatch ? 340f : 300f) * uiScale)
                : Mathf.Min(Screen.width * 0.42f, 430f * uiScale);
            float pillH = (mobileMode ? 28f : 30f) * uiScale;
            float pillY = topY + 2f * uiScale;
            Color statusCol = inMatch ? new Color(1.0f, 0.86f, 0.34f) : new Color(0.24f, 0.95f, 0.90f);

            GUI.Box(new Rect(cx - pillW * 0.5f, pillY, pillW, pillH), GUIContent.none, _boxStyle);
            GUI.color = statusCol;
            GUI.DrawTexture(new Rect(cx - pillW * 0.5f, pillY, pillW, 3f * uiScale), _whiteTex);
            GUI.color = Color.white;
            _centerBoldStyle.normal.textColor = statusCol;

            string bannerTxt;
            if (inMatch)
            {
                int sec = Mathf.CeilToInt(mm.MatchTimeRemaining);
                int m = sec / 60;
                int s = sec % 60;
                bannerTxt = $"BREAKERS {mm.BreakersScore}  ·  {m:0}:{s:00}  ·  {mm.KeepersScore} KEEPERS";
            }
            else
            {
                bannerTxt = mobileMode ? "BREAKERS vs KEEPERS" : "BREAKERS vs KEEPERS  ·  BRIDGE A & B";
            }
            GUI.Label(new Rect(cx - pillW * 0.5f, pillY + 2f * uiScale, pillW, pillH - 2f),
                bannerTxt, _centerBoldStyle);
        }

        private void DrawEnemyTargetBotHUD(Rect safe, float uiScale)
        {
            if (playerController != null && playerController.nardaSkills != null && playerController.nardaSkills.IsDuelActive)
                return;
            if (_cachedMainCam == null) _cachedMainCam = Camera.main;
            Camera cam = _cachedMainCam;
            if (cam == null) return;
            var bots = BlendTargetBot.AllActive;
            for (int i = 0; i < bots.Count; i++)
            {
                var bot = bots[i];
                if (bot == null || bot.IsInDuel) continue;
                Vector3 sp = cam.WorldToScreenPoint(bot.GetHealthBarWorldPos());
                if (sp.z <= 0.2f || sp.z > 48f) continue;

                float gx = sp.x;
                float gy = Screen.height - sp.y;
                if (gx < safe.xMin || gx > safe.xMax || gy < 40f * uiScale || gy > Screen.height - 40f * uiScale) continue;

                if (bot.IsAlive)
                {
                    float barW = 72f * uiScale;
                    float barH = 7.5f * uiScale;
                    float bx = gx - barW * 0.5f;
                    float by = gy - barH * 0.5f;

                    bool isAlly = bot.isMatchBot && bot.teamId == 0;
                    _centerBoldStyle.normal.textColor = isAlly
                        ? new Color(0.32f, 0.96f, 0.88f, 0.96f)
                        : new Color(1.0f, 0.52f, 0.48f, 0.95f);
                    GUI.Label(new Rect(gx - 68f * uiScale, by - 18f * uiScale, 136f * uiScale, 16f * uiScale),
                        $"{(isAlly ? "ALLY · " : "")}{bot.BotLabel}  {Mathf.CeilToInt(bot.CurrentHp)}", _centerBoldStyle);

                    GUI.color = new Color(0.05f, 0.04f, 0.06f, 0.84f);
                    GUI.DrawTexture(new Rect(bx - 1.5f, by - 1.5f, barW + 3f, barH + 3f), _whiteTex);
                    float trail01 = Mathf.Clamp01(bot.DisplayHpTrail / Mathf.Max(1f, bot.maxHp));
                    GUI.color = new Color(1.0f, 0.92f, 0.72f, 0.88f);
                    GUI.DrawTexture(new Rect(bx, by, barW * trail01, barH), _whiteTex);
                    float hp01 = Mathf.Clamp01(bot.CurrentHp / Mathf.Max(1f, bot.maxHp));
                    GUI.color = isAlly ? new Color(0.18f, 0.88f, 0.84f, 0.98f) : new Color(0.95f, 0.22f, 0.22f, 0.98f);
                    GUI.DrawTexture(new Rect(bx, by, barW * hp01, barH), _whiteTex);
                    GUI.color = Color.white;

                    string statusTag = bot.IsFrozen ? "FROZEN"
                                     : (bot.IsSleeping ? "ASLEEP (Zzz)"
                                     : (bot.IsHookPulled ? "HOOKED!"
                                     : (bot.IsKabayoSlammed ? "SLAMMED!"
                                     : (bot.IsStunned ? "STUNNED!"
                                     : (bot.IsHolensTripped ? "SLIPPED!"
                                     : (bot.IsTumbangKnockedBack ? "KNOCKBACK!"
                                     : (bot.IsKarilingKnockedDown ? "KNOCKED DOWN!"
                                     : (bot.IsKnockedDown ? "DOWN"
                                     : (bot.IsTethered ? "TETHERED!"
                                     : (bot.IsDizzy ? "DIZZY!"
                                     : (bot.IsGarterTripped ? "TRIPPED!"
                                     : (bot.IsPulbosCoughing ? "COUGHING!"
                                     : (bot.IsRevealed ? "SPOTTED!"
                                     : (bot.IsMarkedByInggo ? "MARKED" : null))))))))))))));
                    if (!string.IsNullOrEmpty(statusTag))
                    {
                        _miniSubStyle.alignment = TextAnchor.MiddleCenter;
                        _miniSubStyle.normal.textColor = bot.IsFrozen
                            ? new Color(0.55f, 0.90f, 1.0f, 0.98f)
                            : (bot.IsSleeping ? new Color(0.78f, 0.84f, 1.0f, 0.98f)
                            : (bot.IsHookPulled ? new Color(1.00f, 0.42f, 0.24f, 0.98f)
                            : (bot.IsKabayoSlammed ? new Color(1.00f, 0.62f, 0.16f, 0.98f)
                            : (bot.IsStunned ? new Color(1.0f, 0.88f, 0.28f, 0.98f)
                            : (bot.IsHolensTripped ? new Color(0.24f, 0.94f, 0.98f, 0.98f)
                            : (bot.IsTumbangKnockedBack ? new Color(1.0f, 0.48f, 0.18f, 0.98f)
                            : (bot.IsKarilingKnockedDown ? new Color(1.0f, 0.40f, 0.10f, 0.98f)
                            : (bot.IsTethered ? new Color(0.20f, 0.94f, 0.96f, 0.98f)
                            : (bot.IsDizzy ? new Color(1.0f, 0.86f, 0.30f, 0.98f)
                            : (bot.IsGarterTripped ? new Color(1.0f, 0.36f, 0.68f, 0.98f)
                            : (bot.IsPulbosCoughing ? new Color(0.84f, 0.95f, 1.00f, 0.98f)
                            : (bot.IsRevealed ? new Color(1.0f, 0.78f, 0.22f, 0.98f)
                            : (bot.IsMarkedByInggo ? new Color(0.32f, 0.94f, 1.0f, 0.98f)
                            : new Color(1.0f, 0.86f, 0.34f, 0.98f))))))))))))));
                        GUI.Label(new Rect(gx - 58f * uiScale, by + barH + 1f * uiScale, 116f * uiScale, 15f * uiScale), statusTag, _miniSubStyle);
                        _miniSubStyle.alignment = TextAnchor.MiddleLeft;
                    }
                }
                else if (bot.RespawnRemaining > 0.05f)
                {
                    bool fallenAlly = bot.isFallenAllyDummy;
                    _centerBoldStyle.normal.textColor = fallenAlly
                        ? new Color(0.38f, 0.96f, 0.72f, 0.95f)
                        : new Color(1.0f, 0.78f, 0.40f, 0.88f);
                    GUI.Label(new Rect(gx - 84f * uiScale, gy - 8f * uiScale, 168f * uiScale, 16f * uiScale),
                        fallenAlly ? $"FALLEN · REVIVE ({bot.RespawnRemaining:F0}s)" : $"RESPAWN {bot.RespawnRemaining:F1}s",
                        _centerBoldStyle);
                }
            }
        }

        private void DrawSettingsDrawer(Rect safe, float uiScale, bool mobileMode)
        {
            GUI.depth = -30;
            GUI.color = new Color(0.02f, 0.04f, 0.08f, 0.74f);
            GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), _whiteTex);
            GUI.color = Color.white;

            float pad = 16f * uiScale;
            float dw = Mathf.Min(safe.width - pad * 2f, 880f * uiScale);
            float dh = Mathf.Min(safe.height - pad * 2f, 580f * uiScale);
            Rect box = new Rect(safe.center.x - dw * 0.5f, (Screen.height - safe.center.y) - dh * 0.5f, dw, dh);
            GUI.Box(box, GUIContent.none, _drawerStyle);

            float ix = box.x + 18f * uiScale;
            float iy = box.y + 14f * uiScale;
            float iw = box.width - 36f * uiScale;
            float colW = (iw - 22f * uiScale) * 0.5f;
            float col2X = ix + colW + 22f * uiScale;
            float rowH = 31f * uiScale;
            float gap = 5f * uiScale;

            GUI.Label(new Rect(ix, iy, iw - 235f * uiScale, 28f * uiScale), $"KALYEAH! {mapDisplayName} PLAYTEST  //  12 YOUNGSTARS, LODs, GRAPHICS & TELEPORTS", _titleStyle);
            string altSceneName = string.Equals(SceneManager.GetActiveScene().name, "BRANCH_Playtest", System.StringComparison.OrdinalIgnoreCase)
                ? "BLEND_Playtest"
                : "BRANCH_Playtest";
            string altShort = altSceneName.StartsWith("BRANCH") ? "MAP: BRANCH" : "MAP: BLEND";
            if (Application.CanStreamedLevelBeLoaded(altSceneName))
            {
                if (GUI.Button(new Rect(box.xMax - 228f * uiScale, iy - 2f * uiScale, 110f * uiScale, 30f * uiScale), $"⇄ {altShort}", _btnToonStyle))
                {
                    IsSettingsDrawerOpen = false;
                    SceneManager.LoadScene(altSceneName);
                    return;
                }
            }
            if (GUI.Button(new Rect(box.xMax - 112f * uiScale, iy - 2f * uiScale, 94f * uiScale, 30f * uiScale), "✕ CLOSE", _btnDangerStyle))
            {
                ToggleSettingsDrawer();
                return;
            }
            iy += 34f * uiScale;
            GUI.color = new Color(1f, 1f, 1f, 0.16f);
            GUI.DrawTexture(new Rect(ix, iy, iw, 1.5f), _whiteTex);
            GUI.color = Color.white;
            iy += 10f * uiScale;

            var gm = graphicsManager;
            float yLeft = iy;
            float yRight = iy;

            // --- LEFT COLUMN: LOD + FPS + QUALITY + JOYSTICK + TARGET BOTS ---
            GUI.Label(new Rect(ix, yLeft, colW, 19f * uiScale), $"CHARACTER & {mapDisplayName} MAP LOD OVERRIDE", _sectionStyle);
            yLeft += 20f * uiScale;
            float lw = (colW - gap * 3f) * 0.25f;
            if (gm != null)
            {
                if (GUI.Button(new Rect(ix, yLeft, lw, rowH), "AUTO", gm.LodOverride == KalyeahLodOverride.Auto ? _btnActiveStyle : _btnStyle)) gm.SetLodOverride(KalyeahLodOverride.Auto);
                if (GUI.Button(new Rect(ix + (lw + gap) * 1f, yLeft, lw, rowH), "LOD0", gm.LodOverride == KalyeahLodOverride.LOD0 ? _btnActiveStyle : _btnStyle)) gm.SetLodOverride(KalyeahLodOverride.LOD0);
                if (GUI.Button(new Rect(ix + (lw + gap) * 2f, yLeft, lw, rowH), "LOD1", gm.LodOverride == KalyeahLodOverride.LOD1 ? _btnActiveStyle : _btnStyle)) gm.SetLodOverride(KalyeahLodOverride.LOD1);
                if (GUI.Button(new Rect(ix + (lw + gap) * 3f, yLeft, lw, rowH), "LOD2", gm.LodOverride == KalyeahLodOverride.LOD2 ? _btnActiveStyle : _btnStyle)) gm.SetLodOverride(KalyeahLodOverride.LOD2);
            }
            yLeft += rowH + 10f * uiScale;

            GUI.Label(new Rect(ix, yLeft, colW, 19f * uiScale), "GRAPHICS PRESET & VISUAL STYLE [V]", _sectionStyle);
            yLeft += 20f * uiScale;
            float qw = (colW - gap * 4f) / 5f;
            if (gm != null)
            {
                if (GUI.Button(new Rect(ix, yLeft, qw, rowH), "LOW", gm.QualityPreset == KalyeahQualityPreset.Low ? _btnToonStyle : _btnStyle)) gm.SetQualityPreset(KalyeahQualityPreset.Low);
                if (GUI.Button(new Rect(ix + (qw + gap) * 1f, yLeft, qw, rowH), "MED", gm.QualityPreset == KalyeahQualityPreset.Medium ? _btnToonStyle : _btnStyle)) gm.SetQualityPreset(KalyeahQualityPreset.Medium);
                if (GUI.Button(new Rect(ix + (qw + gap) * 2f, yLeft, qw, rowH), "HIGH", gm.QualityPreset == KalyeahQualityPreset.High ? _btnToonStyle : _btnStyle)) gm.SetQualityPreset(KalyeahQualityPreset.High);
                if (GUI.Button(new Rect(ix + (qw + gap) * 3f, yLeft, qw, rowH), "ULTRA", gm.QualityPreset == KalyeahQualityPreset.Ultra ? _btnToonStyle : _btnStyle)) gm.SetQualityPreset(KalyeahQualityPreset.Ultra);
            }
            string stLbl = visualStyleSwitcher != null ? visualStyleSwitcher.StyleShortLabel : "TOON";
            if (GUI.Button(new Rect(ix + (qw + gap) * 4f, yLeft, qw, rowH), stLbl, _btnActiveStyle)) CycleVisualStyle();
            yLeft += rowH + 10f * uiScale;

            GUI.Label(new Rect(ix, yLeft, colW, 19f * uiScale), "TARGET FRAME RATE & CAMERA FOV", _sectionStyle);
            yLeft += 20f * uiScale;
            float fw = (colW - gap * 5f) / 6f;
            if (gm != null)
            {
                int[] fpsOpts = { 30, 60, 90, 120 };
                for (int k = 0; k < fpsOpts.Length; k++)
                    if (GUI.Button(new Rect(ix + (fw + gap) * k, yLeft, fw, rowH), $"{fpsOpts[k]}", gm.TargetFps == fpsOpts[k] ? _btnToonStyle : _btnStyle))
                        gm.SetTargetFps(fpsOpts[k]);
            }
            if (playerController != null)
            {
                if (GUI.Button(new Rect(ix + (fw + gap) * 4f, yLeft, fw, rowH), "FOV-", _btnStyle)) playerController.NudgeFov(-3f);
                if (GUI.Button(new Rect(ix + (fw + gap) * 5f, yLeft, fw, rowH), "FOV+", _btnStyle)) playerController.NudgeFov(3f);
            }
            yLeft += rowH + 10f * uiScale;

            GUI.Label(new Rect(ix, yLeft, colW, 19f * uiScale), "VALORANT TACTICAL MINIMAP", _sectionStyle);
            yLeft += 20f * uiScale;
            float mw3 = (colW - gap * 2f) / 3f;
            if (gm != null)
            {
                if (GUI.Button(new Rect(ix, yLeft, mw3, rowH), gm.MinimapRotate ? "MAP: ROTATE" : "MAP: FIXED", gm.MinimapRotate ? _btnToonStyle : _btnStyle)) gm.ToggleMinimapRotate();
                if (GUI.Button(new Rect(ix + (mw3 + gap), yLeft, mw3, rowH), gm.MinimapKeepCentered ? "CENTER: ON" : "CENTER: OFF", gm.MinimapKeepCentered ? _btnToonStyle : _btnStyle)) gm.ToggleMinimapCentered();
                if (GUI.Button(new Rect(ix + (mw3 + gap) * 2f, yLeft, mw3, rowH), gm.MinimapVisionCones ? "CONES: ON" : "CONES: OFF", gm.MinimapVisionCones ? _btnToonStyle : _btnStyle)) gm.ToggleMinimapVisionCones();
            }
            yLeft += rowH + 10f * uiScale;

            var botMgr = BlendTargetBotManager.EnsureInstance();
            GUI.Label(new Rect(ix, yLeft, colW, 19f * uiScale), $"PRACTICE TARGET BOTS ({botMgr.ActiveBotCount}/{BlendTargetBotManager.MaxBots})  [B]", _sectionStyle);
            yLeft += 20f * uiScale;
            if (GUI.Button(new Rect(ix, yLeft, mw3, rowH), "+ SUMMON BOT", _btnToonStyle)) { botMgr.SummonBotInFrontOfPlayer(playerController); ToggleSettingsDrawer(); }
            bool isStrafe = botMgr.DefaultMoveMode == TargetBotMoveMode.StrafePatrol;
            if (GUI.Button(new Rect(ix + (mw3 + gap), yLeft, mw3, rowH), isStrafe ? "STRAFE" : "STATIC", isStrafe ? _btnActiveStyle : _btnStyle)) botMgr.ToggleMoveMode();
            if (GUI.Button(new Rect(ix + (mw3 + gap) * 2f, yLeft, mw3, rowH), "CLEAR BOTS", _btnDangerStyle)) botMgr.ClearAllBots();
            yLeft += rowH + 10f * uiScale;

            if (playerController != null && playerController.mobileControls != null)
            {
                float bw3 = (colW - gap * 2f) / 3f;
                if (gm != null)
                {
                    string jModeLbl = gm.JoystickMode == KalyeahJoystickMode.ValorantTactical ? "JOY: VALORANT"
                                    : (gm.JoystickMode == KalyeahJoystickMode.CodmAlwaysSprint ? "JOY: CODM" : "JOY: WALK");
                    if (GUI.Button(new Rect(ix, yLeft, bw3, rowH), jModeLbl, _btnToonStyle))
                    {
                        var nextMode = (KalyeahJoystickMode)(((int)gm.JoystickMode + 1) % 3);
                        gm.SetJoystickMode(nextMode);
                    }
                    if (GUI.Button(new Rect(ix + (bw3 + gap), yLeft, bw3, rowH), gm.FixedJoystick ? "JOY: FIXED" : "JOY: FLOAT", gm.FixedJoystick ? _btnActiveStyle : _btnStyle))
                    {
                        gm.ToggleFixedJoystick();
                    }
                }
                bool showMob = playerController.mobileControls.forceShowOnDesktop;
                if (Application.isMobilePlatform)
                {
                    if (GUI.Button(new Rect(ix + (bw3 + gap) * 2f, yLeft, bw3, rowH), playerController.mobileControls.fourFingerLayout ? "HUD: 4F CLAW" : "HUD: 2F THUMB", _btnActiveStyle))
                        playerController.mobileControls.ToggleLayoutMode();
                }
                else
                {
                    if (GUI.Button(new Rect(ix + (bw3 + gap) * 2f, yLeft, bw3, rowH), showMob ? "TOUCH HUD: ON" : "TOUCH HUD: OFF", showMob ? _btnToonStyle : _btnStyle))
                        playerController.mobileControls.forceShowOnDesktop = !showMob;
                }
                yLeft += rowH + 6f * uiScale;

                float bw4 = (colW - gap * 3f) * 0.25f;
                if (GUI.Button(new Rect(ix, yLeft, bw4, rowH), playerController.enableMobileAimAssist ? "AIM: ON" : "AIM: OFF", playerController.enableMobileAimAssist ? _btnToonStyle : _btnStyle))
                    playerController.enableMobileAimAssist = !playerController.enableMobileAimAssist;
                if (GUI.Button(new Rect(ix + (bw4 + gap), yLeft, bw4, rowH), playerController.mobileAutoFire ? "AUTO: ON" : "AUTO: OFF", playerController.mobileAutoFire ? _btnActiveStyle : _btnStyle))
                    playerController.mobileAutoFire = !playerController.mobileAutoFire;
                bool recHidden = MobileTouchControls.IsHudHiddenForRecording;
                if (GUI.Button(new Rect(ix + (bw4 + gap) * 2f, yLeft, bw4, rowH), recHidden ? "REC: HIDDEN" : "HIDE BTN", recHidden ? _btnDangerStyle : _btnStyle))
                {
                    ToggleRecordHideMode();
                    return;
                }
                if (KalyeahMatchManager.Instance != null)
                {
                    if (GUI.Button(new Rect(ix + (bw4 + gap) * 3f, yLeft, bw4, rowH), "MODE MENU", _btnActiveStyle))
                    {
                        ToggleSettingsDrawer();
                        KalyeahMatchManager.Instance.EnterTitleScreen();
                        return;
                    }
                }
            }

            // --- RIGHT COLUMN: ALL 12 YOUNGSTAR CHARACTERS (4x3 GRID) + 8 BLEND SITE TELEPORTS ---
            GUI.Label(new Rect(col2X, yRight, colW, 19f * uiScale), "PLAYABLE YOUNGSTARS (ALL 12 KIDS · HOTKEYS [J]/[K])", _sectionStyle);
            yRight += 20f * uiScale;
            if (Blend12HeroSwitcher.Instance != null)
            {
                int curIdx = Blend12HeroSwitcher.Instance.ActiveIndex;
                float cw3 = (colW - gap * 2f) / 3f;
                for (int i = 0; i < 12; i++)
                {
                    int col = i % 3;
                    int row = i / 3;
                    Rect br = new Rect(col2X + col * (cw3 + gap), yRight + row * (rowH + gap), cw3, rowH);
                    var meta = YoungstarRoster.All[i];
                    if (GUI.Button(br, meta.shortName, curIdx == i ? _btnActiveStyle : _btnStyle))
                    {
                        Blend12HeroSwitcher.Instance.SetHero(meta.id, preserveTransform: true, showToast: true);
                        ToggleSettingsDrawer();
                        return;
                    }
                }
                yRight += 4 * (rowH + gap) + 8f * uiScale;
            }

            GUI.Label(new Rect(col2X, yRight, colW, 19f * uiScale), $"{mapDisplayName} TACTICAL SITE TELEPORTS [T]", _sectionStyle);
            yRight += 20f * uiScale;
            if (teleports != null && teleports.Length > 0)
            {
                float tw2 = (colW - gap) * 0.5f;
                int count = Mathf.Min(teleports.Length, 8);
                for (int i = 0; i < count; i++)
                {
                    int col = i % 2;
                    int row = i / 2;
                    Rect tr = new Rect(col2X + col * (tw2 + gap), yRight + row * (rowH + gap), tw2, rowH);
                    if (GUI.Button(tr, teleports[i].label, _currentTeleportIndex == i ? _btnToonStyle : _btnStyle))
                    {
                        TeleportToIndex(i);
                        ToggleSettingsDrawer();
                        return;
                    }
                }
            }

            // Footer telemetry
            float footY = box.yMax - 30f * uiScale;
            GUI.color = new Color(1f, 1f, 1f, 0.16f);
            GUI.DrawTexture(new Rect(ix, footY - 6f * uiScale, iw, 1.5f), _whiteTex);
            GUI.color = Color.white;
            string summary = gm != null
                ? $"Active: {gm.ActiveLodDetailedLabel}  ·  Render {Mathf.RoundToInt(gm.RenderScale * 100f)}%  ·  Target {gm.TargetFps} FPS  ·  Measured {Mathf.RoundToInt(_fpsSmooth)} FPS"
                : $"Measured {Mathf.RoundToInt(_fpsSmooth)} FPS";
            _subStyle.normal.textColor = new Color(0.45f, 0.96f, 0.92f);
            GUI.Label(new Rect(ix, footY, iw, 24f * uiScale), summary, _subStyle);
            _subStyle.normal.textColor = new Color(0.90f, 0.95f, 1.0f);
        }
    }
}
