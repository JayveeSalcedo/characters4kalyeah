using System.Collections.Generic;
using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.EnhancedTouch;
using ETouch = UnityEngine.InputSystem.EnhancedTouch.Touch;
using ETouchPhase = UnityEngine.InputSystem.TouchPhase;
#endif

namespace Kalyeah.Playtest
{
    /// <summary>
    /// KALYEAH! Valorant / CODM Mobile Touch Controls (Exact Legacy Playtest Transparent Circular Glass Aesthetic):
    /// - Crisp 128x128 true-SDF circular frosted glass discs + thin/medium translucent white rings (ZERO squared/opaque blocks!)
    /// - Valorant Tactical 82% dashed Walk Ring + curved side brackets + Auto-Sprint Lock badge + CODM Walk-Hold modifier
    /// - [DefaultExecutionOrder(-100)] + bulletproof multi-touch finger ownership (auto-clears lost/canceled fingers every frame!)
    /// - Continuous JumpHeld & CrouchHeld for smooth Karding Salagubang Beetle UP/DOWN flight + responsive 1:1 right-half look drag
    /// - Full 12-Youngstar contextual Fire / Secondary (Aim) / Jump / Crouch / Skill-Icon / Cooldown-Number integration
    /// - Safe-Area bottom status pill lifted cleanly above Android navigation/gesture bar
    /// </summary>
    [DefaultExecutionOrder(-100)]
    public class MobileTouchControls : MonoBehaviour
    {
        public static MobileTouchControls ActiveInstance { get; private set; }
        public static bool IsHudHiddenForRecording { get; private set; }

        [Header("Visibility & Feel")]
        public bool forceShowOnDesktop = false;
        public bool hideButtonsForRecording = false;
        public bool fourFingerLayout = true;
        public float touchLookSensitivity = 175f;
        public KalyeahJoystickMode joystickMode = KalyeahJoystickMode.ValorantTactical;
        public float autoSprintThreshold = 0.82f;
        public bool fixedJoystick = true;

        public static void SetRecordingHudHidden(bool hidden)
        {
            IsHudHiddenForRecording = hidden;
            if (ActiveInstance != null)
                ActiveInstance.hideButtonsForRecording = hidden;
        }

        public static bool ToggleRecordingHudHidden()
        {
            SetRecordingHudHidden(!IsHudHiddenForRecording);
            return IsHudHiddenForRecording;
        }

        [Header("Auto-Bound References")]
        public BlendYoungstarTPSController tpsController;

        public bool IsActive => Application.isMobilePlatform || forceShowOnDesktop;
        public Vector2 MoveInput { get; private set; }
        public Vector2 LookDelta { get; private set; }
        public bool SprintHeld { get; private set; }
        public bool AimToggled { get; private set; }
        public bool CrouchToggled { get; private set; }
        public bool FireHeld { get; private set; }
        public bool JumpHeld { get; private set; }
        public bool CrouchHeld { get; private set; }

        private bool _groundJumpQueued;
        private bool _crouchOrSlideQueued;
        private bool _emoteQueued;
        private bool _reloadQueued;
        private bool _skillSecondaryQueued;
        private int _placeholderSkillQueued;

        public bool ConsumeGroundJump() { bool v = _groundJumpQueued; _groundJumpQueued = false; return v; }
        public bool ConsumeCrouchOrSlide() { bool v = _crouchOrSlideQueued; _crouchOrSlideQueued = false; return v; }
        public bool ConsumeEmote() { bool v = _emoteQueued; _emoteQueued = false; return v; }
        public bool ConsumeReload() { bool v = _reloadQueued; _reloadQueued = false; return v; }
        public bool ConsumeSkillSecondary() { bool v = _skillSecondaryQueued; _skillSecondaryQueued = false; return v; }
        public bool ConsumePlaceholderSkill(out int slot)
        {
            slot = _placeholderSkillQueued;
            _placeholderSkillQueued = 0;
            return slot > 0;
        }

        public void ToggleLayoutMode() => fourFingerLayout = !fourFingerLayout;
        public void ClearCrouchToggle() => CrouchToggled = false;

        /// <summary>
        /// Replaces the Crouch icon/label with Slide whenever the Youngstar is running/sprinting or actively sliding.
        /// </summary>
        public bool ShouldShowSlideIcon()
        {
            if (tpsController != null)
                return tpsController.IsSlideContextActive;
            return SprintHeld && MoveInput.sqrMagnitude > 0.12f;
        }

        private struct TouchSample
        {
            public int id;
            public Vector2 pos;   // Bottom-left screen coordinates (Unity standard)
            public Vector2 delta;
            public bool began;
            public bool ended;
        }

        private readonly List<TouchSample> _samples = new List<TouchSample>(10);
        private int _moveFingerId = -1;
        private int _lookFingerId = -1;
        private int _fireFingerId = -1;
        private int _jumpFingerId = -1;
        private int _crouchFingerId = -1;
        private int _codWalkFingerId = -1;
        private bool _autoSprintLocked;
        private bool _codWalkHeld;

        // Bottom-up screen positions & radii
        private Vector2 _joyCenter, _joyCurrent, _joyDefaultCenter;
        private float _joyRadius;
        private Vector2 _sprintCenter;
        private float _sprintRadius;
        private Vector2 _codWalkCenter;
        private float _codWalkRadius;

        private Vector2 _clawFireCenter, _thumbFireCenter, _adsCenter, _jumpCenter, _crouchCenter, _reloadCenter, _emoteCenter;
        private float _clawFireRadius, _thumbFireRadius, _adsRadius, _jumpRadius, _crouchRadius, _reloadRadius, _emoteRadius;
        private Vector2 _s1Center, _s2Center, _s3Center;
        private float _s1Radius, _s2Radius, _s3Radius;
        private float _topHudGuardY;

        private PlaytestSceneHUD _hudRef;
        private KalyeahValorantMinimap _minimapRef;

        // Crisp Legacy Valorant-Style Transparent Glass & Ring Procedural Textures
        private Texture2D _discTex;
        private Texture2D _ringThinTex;
        private Texture2D _ringMedTex;
        private Texture2D _ringDashedTex;
        private Texture2D _bracketsTex;
        private Texture2D _segRingTex;
        private Texture2D _whiteTex;

        // Pure-white custom icons
        private Texture2D _icoThumbFire, _icoClawFire, _icoAds, _icoJump, _icoCrouch, _icoSlide, _icoReload, _icoEmote;
        private Texture2D _icoCancel, _icoFootsteps, _icoSprint;
        private Texture2D _icoPikoBlink, _icoPitikBulag, _icoBatoPik;
        private Texture2D _icoSalagubang, _icoTaguTaguan, _icoSeekersCount;
        private Texture2D _icoSackRace, _icoJumpRope, _icoLeapfrogSlam;
        private readonly Dictionary<string, Texture2D> _dynamicIcons = new Dictionary<string, Texture2D>(32);

        private GUIStyle _tagStyle;
        private GUIStyle _bigNumStyle;
        private GUIStyle _statusBarStyle;
        private float _lastStyleScale = -1f;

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
            ActiveInstance = this;
            hideButtonsForRecording = IsHudHiddenForRecording;
            BuildGlassRingTextures();
            LoadCustomHudIcons();
        }

        private void OnEnable()
        {
            ActiveInstance = this;
            hideButtonsForRecording = IsHudHiddenForRecording;
#if ENABLE_INPUT_SYSTEM
            if (!EnhancedTouchSupport.enabled) EnhancedTouchSupport.Enable();
#endif
        }

        private void OnDestroy()
        {
            if (ActiveInstance == this) ActiveInstance = null;
        }

        private void Start()
        {
            if (tpsController == null) tpsController = FindAnyObjectByType<BlendYoungstarTPSController>();
            _hudRef = FindAnyObjectByType<PlaytestSceneHUD>();
            _minimapRef = FindAnyObjectByType<KalyeahValorantMinimap>();
            var cfg = KalyeahGraphicsSettingsManager.Instance;
            if (cfg != null)
            {
                joystickMode = cfg.JoystickMode;
                autoSprintThreshold = cfg.SprintThreshold;
                fixedJoystick = cfg.FixedJoystick;
            }
            ComputeLayout();
        }

        private void LoadCustomHudIcons()
        {
            _icoThumbFire    = Resources.Load<Texture2D>("HUDIcons/ico_thumb_fire");
            _icoClawFire     = Resources.Load<Texture2D>("HUDIcons/ico_claw_fire") ?? _icoThumbFire;
            _icoAds          = Resources.Load<Texture2D>("HUDIcons/ico_ads");
            _icoJump         = Resources.Load<Texture2D>("HUDIcons/ico_jump");
            _icoCrouch       = Resources.Load<Texture2D>("HUDIcons/ico_crouch");
            _icoSlide        = Resources.Load<Texture2D>("HUDIcons/ico_slide");
            _icoReload       = Resources.Load<Texture2D>("HUDIcons/ico_reload");
            _icoEmote        = Resources.Load<Texture2D>("HUDIcons/ico_emote");
            _icoCancel       = Resources.Load<Texture2D>("HUDIcons/ico_cancel");
            _icoFootsteps    = Resources.Load<Texture2D>("HUDIcons/ico_footsteps");
            _icoSprint       = Resources.Load<Texture2D>("HUDIcons/ico_sprint");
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

        private void ComputeLayout()
        {
            Rect safe = Screen.safeArea;
            float w = safe.width;
            float h = safe.height;
            float sx = safe.xMin;
            float sy = safe.yMin;

            // Narrow top telemetry/settings bar guard
            _topHudGuardY = sy + h - Mathf.Clamp(h * 0.115f, 48f, 92f);

            // LEFT: Movement Joystick positioned cleanly BELOW the top-left Valorant Minimap!
            _joyRadius = Mathf.Clamp(h * 0.125f, 64f, 118f);
            _joyDefaultCenter = new Vector2(sx + w * 0.125f, sy + h * 0.22f);
            if (_moveFingerId < 0 || fixedJoystick) _joyCenter = _joyDefaultCenter;

            // Auto-Sprint Lock badge cleanly above joystick & below minimap
            _sprintRadius = Mathf.Clamp(h * 0.040f, 20f, 36f);
            _sprintCenter = new Vector2(_joyDefaultCenter.x, _joyDefaultCenter.y + _joyRadius + h * 0.105f);

            // Optional CODM Walk-Hold circular glass button (ONLY shown in CODM Always-Sprint mode)
            _codWalkRadius = Mathf.Clamp(h * 0.046f, 22f, 42f);
            _codWalkCenter = new Vector2(_joyDefaultCenter.x + _joyRadius + _codWalkRadius * 1.45f, _joyDefaultCenter.y + h * 0.03f);

            // 4-Finger Left-Index Claw Fire cleanly to the right of top-left Minimap
            _clawFireRadius  = Mathf.Clamp(h * 0.070f, 36f, 66f);
            _clawFireCenter  = new Vector2(sx + w * 0.245f, sy + h * 0.72f);

            // RIGHT: Valorant Primary Thumb Fire + Jump + Crouch/Slide + Reload + ADS/Alt + Emote
            _thumbFireRadius = Mathf.Clamp(h * 0.088f, 48f, 84f);
            _thumbFireCenter = new Vector2(sx + w * 0.825f, sy + h * 0.30f);

            _jumpRadius      = Mathf.Clamp(h * 0.064f, 34f, 60f);
            _jumpCenter      = new Vector2(sx + w * 0.935f, sy + h * 0.43f);

            _crouchRadius    = Mathf.Clamp(h * 0.058f, 32f, 54f);
            _crouchCenter    = new Vector2(sx + w * 0.925f, sy + h * 0.20f);

            _reloadRadius    = Mathf.Clamp(h * 0.050f, 26f, 46f);
            _reloadCenter    = new Vector2(sx + w * 0.755f, sy + h * 0.145f);

            _adsRadius       = Mathf.Clamp(h * 0.056f, 30f, 52f);
            _adsCenter       = new Vector2(sx + w * 0.785f, sy + h * 0.79f);

            _emoteRadius     = Mathf.Clamp(h * 0.044f, 22f, 42f);
            _emoteCenter     = new Vector2(sx + w * 0.942f, sy + h * 0.79f);

            // 3-Skill Arc (S1, S2, S3 Ultimate) — exact legacy Playtest Valorant spacing!
            _s1Radius = Mathf.Clamp(h * 0.062f, 34f, 58f);
            _s2Radius = _s1Radius;
            _s3Radius = Mathf.Clamp(h * 0.068f, 38f, 64f);
            _s1Center = new Vector2(sx + w * 0.690f, sy + h * 0.585f);
            _s2Center = new Vector2(sx + w * 0.775f, sy + h * 0.565f);
            _s3Center = new Vector2(sx + w * 0.870f, sy + h * 0.635f);
        }

        private bool IsUiOrDuelBlocking()
        {
            if (KalyeahMatchManager.ShouldHideGameplayHud) return true;
            if (_hudRef == null) _hudRef = FindAnyObjectByType<PlaytestSceneHUD>();
            if (_minimapRef == null) _minimapRef = FindAnyObjectByType<KalyeahValorantMinimap>();
            if ((_hudRef != null && _hudRef.IsSettingsDrawerOpen) || (_minimapRef != null && _minimapRef.IsMegamapOpen))
                return true;
            if (tpsController != null && tpsController.nardaSkills != null && tpsController.nardaSkills.IsDuelActive)
                return true;
            return false;
        }

        private void ResetLiveInputs()
        {
            MoveInput = Vector2.zero;
            LookDelta = Vector2.zero;
            SprintHeld = false;
            FireHeld = false;
            JumpHeld = false;
            CrouchHeld = false;
            _moveFingerId = -1;
            _lookFingerId = -1;
            _fireFingerId = -1;
            _jumpFingerId = -1;
            _crouchFingerId = -1;
            _codWalkFingerId = -1;
        }

        private void Update()
        {
            if (!IsActive || IsUiOrDuelBlocking())
            {
                ResetLiveInputs();
                return;
            }

            ComputeLayout();
            GatherTouches();
            ProcessTouches();
        }

        private void GatherTouches()
        {
            _samples.Clear();
#if ENABLE_INPUT_SYSTEM
            if (EnhancedTouchSupport.enabled && ETouch.activeTouches.Count > 0)
            {
                foreach (var t in ETouch.activeTouches)
                {
                    _samples.Add(new TouchSample
                    {
                        id = t.touchId,
                        pos = t.screenPosition,
                        delta = t.delta,
                        began = t.phase == ETouchPhase.Began,
                        ended = t.phase == ETouchPhase.Ended || t.phase == ETouchPhase.Canceled
                    });
                }
                return;
            }
            var ts = Touchscreen.current;
            if (ts != null)
            {
                foreach (var tc in ts.touches)
                {
                    if (!tc.press.isPressed && !tc.press.wasReleasedThisFrame) continue;
                    var ph = tc.phase.ReadValue();
                    _samples.Add(new TouchSample
                    {
                        id = tc.touchId.ReadValue(),
                        pos = tc.position.ReadValue(),
                        delta = tc.delta.ReadValue(),
                        began = ph == UnityEngine.InputSystem.TouchPhase.Began,
                        ended = ph == UnityEngine.InputSystem.TouchPhase.Ended || ph == UnityEngine.InputSystem.TouchPhase.Canceled
                    });
                }
                if (_samples.Count > 0) return;
            }
            // Desktop mouse fallback when testing with Mobile Touch HUD preview!
            var mouse = Mouse.current;
            if (forceShowOnDesktop && mouse != null && (mouse.leftButton.isPressed || mouse.leftButton.wasReleasedThisFrame))
            {
                _samples.Add(new TouchSample
                {
                    id = 999,
                    pos = mouse.position.ReadValue(),
                    delta = mouse.delta.ReadValue(),
                    began = mouse.leftButton.wasPressedThisFrame,
                    ended = mouse.leftButton.wasReleasedThisFrame
                });
                return;
            }
#endif
#if ENABLE_LEGACY_INPUT_MANAGER
            for (int i = 0; i < Input.touchCount; i++)
            {
                UnityEngine.Touch t = Input.GetTouch(i);
                _samples.Add(new TouchSample
                {
                    id = t.fingerId,
                    pos = t.position,
                    delta = t.deltaPosition,
                    began = t.phase == UnityEngine.TouchPhase.Began,
                    ended = t.phase == UnityEngine.TouchPhase.Ended || t.phase == UnityEngine.TouchPhase.Canceled
                });
            }
            if (_samples.Count == 0 && forceShowOnDesktop && (Input.GetMouseButton(0) || Input.GetMouseButtonUp(0)))
            {
                _samples.Add(new TouchSample
                {
                    id = 999,
                    pos = Input.mousePosition,
                    delta = new Vector2(Input.GetAxisRaw("Mouse X") * 16f, Input.GetAxisRaw("Mouse Y") * 16f),
                    began = Input.GetMouseButtonDown(0),
                    ended = Input.GetMouseButtonUp(0)
                });
            }
#endif
        }

        private bool HasActiveSkillSecondaryAction()
        {
            if (tpsController == null) return false;
            if (tpsController.nardaSkills != null && tpsController.nardaSkills.IsSkillEquipped) return true;
            if (tpsController.kardingSkills != null && (tpsController.kardingSkills.IsSkillEquipped || tpsController.kardingSkills.IsBeetlePiloting)) return true;
            if (tpsController.jumongSkills != null && tpsController.jumongSkills.IsSkillEquipped) return true;
            if (tpsController.customSkills != null)
            {
                var mobOv = tpsController.customSkills.GetMobileActionOverrides();
                if (tpsController.customSkills.IsSkillEquipped || mobOv.overrideSecondaryOnAimBtn)
                    return true;
            }
            return false;
        }

        private void ProcessTouches()
        {
            LookDelta = Vector2.zero;
            bool moveStill = false;
            bool lookStill = false;
            bool fireStill = false;
            bool jumpStill = false;
            bool crouchStill = false;
            bool codWalkStill = false;

            float invH = 1f / Mathf.Max(Screen.height, 400f);
            bool beetlePiloting = tpsController != null && tpsController.kardingSkills != null && tpsController.kardingSkills.IsBeetlePiloting;

            for (int i = 0; i < _samples.Count; i++)
            {
                var s = _samples[i];

                // --- 1. Handle ongoing active finger owners FIRST (cleanly prevents steals!) ---
                if (s.id == _moveFingerId)
                {
                    if (s.ended)
                    {
                        float upDist = s.pos.y - _joyCenter.y;
                        float latDist = Mathf.Abs(s.pos.x - _joyCenter.x);
                        if (upDist > _joyRadius * 1.42f && latDist < _joyRadius * 0.75f)
                            _autoSprintLocked = true;
                        _moveFingerId = -1;
                        _joyCenter = _joyDefaultCenter;
                    }
                    else
                    {
                        moveStill = true;
                        _joyCurrent = s.pos;
                    }
                    continue;
                }

                if (s.id == _fireFingerId)
                {
                    if (s.ended) { _fireFingerId = -1; }
                    else
                    {
                        fireStill = true;
                        // Smooth aim-tracking while holding right-thumb fire!
                        if (s.pos.x > Screen.width * 0.42f)
                            LookDelta += s.delta * (touchLookSensitivity * invH * 0.85f);
                    }
                    continue;
                }

                if (s.id == _jumpFingerId)
                {
                    if (s.ended) { _jumpFingerId = -1; }
                    else { jumpStill = true; }
                    continue;
                }

                if (s.id == _crouchFingerId)
                {
                    if (s.ended) { _crouchFingerId = -1; }
                    else { crouchStill = true; }
                    continue;
                }

                if (s.id == _codWalkFingerId)
                {
                    if (s.ended) { _codWalkFingerId = -1; }
                    else { codWalkStill = true; }
                    continue;
                }

                if (s.id == _lookFingerId)
                {
                    if (s.ended) { _lookFingerId = -1; }
                    else
                    {
                        lookStill = true;
                        LookDelta += s.delta * (touchLookSensitivity * invH);
                    }
                    continue;
                }

                // --- 2. Route new finger-down touches ---
                if (!s.began) continue;
                if (s.pos.y >= _topHudGuardY) continue;
                if (!IsHudHiddenForRecording && _minimapRef != null && _minimapRef.ContainsScreenPointBottomUp(s.pos)) continue;

                // Right Thumb Fire / 4F Left-Index Claw Fire
                if (Hit(s.pos, _thumbFireCenter, _thumbFireRadius * 1.18f) ||
                    (fourFingerLayout && Hit(s.pos, _clawFireCenter, _clawFireRadius * 1.20f)))
                {
                    _fireFingerId = s.id;
                    fireStill = true;
                    continue;
                }

                // JUMP (Also acts as continuous UP ascend while piloting Karding's Salagubang!)
                if (Hit(s.pos, _jumpCenter, _jumpRadius * 1.22f))
                {
                    _jumpFingerId = s.id;
                    jumpStill = true;
                    _groundJumpQueued = true;
                    if (!beetlePiloting) CrouchToggled = false;
                    continue;
                }

                // CROUCH / SLIDE (Also acts as continuous DOWN descend while piloting Karding's Salagubang!)
                if (Hit(s.pos, _crouchCenter, _crouchRadius * 1.20f))
                {
                    _crouchFingerId = s.id;
                    crouchStill = true;
                    if (!beetlePiloting)
                    {
                        _crouchOrSlideQueued = true;
                        if (ShouldShowSlideIcon())
                            CrouchToggled = false;
                        else
                            CrouchToggled = !CrouchToggled;
                    }
                    continue;
                }

                // RELOAD
                if (Hit(s.pos, _reloadCenter, _reloadRadius * 1.20f))
                {
                    _reloadQueued = true;
                    continue;
                }

                // ADS / SKILL SECONDARY (DROP / CURVE L / ROTATE / CANCEL / RECALL / LAND!)
                if (Hit(s.pos, _adsCenter, _adsRadius * 1.20f))
                {
                    if (HasActiveSkillSecondaryAction()) _skillSecondaryQueued = true;
                    else AimToggled = !AimToggled;
                    continue;
                }

                // EMOTE
                if (Hit(s.pos, _emoteCenter, _emoteRadius * 1.22f))
                {
                    _emoteQueued = true;
                    continue;
                }

                // 3-SKILL ARC (S1 / S2 / S3 Ultimate)
                if (Hit(s.pos, _s1Center, _s1Radius * 1.18f)) { _placeholderSkillQueued = 1; continue; }
                if (Hit(s.pos, _s2Center, _s2Radius * 1.18f)) { _placeholderSkillQueued = 2; continue; }
                if (Hit(s.pos, _s3Center, _s3Radius * 1.18f)) { _placeholderSkillQueued = 3; continue; }

                // Auto-Sprint Lock direct tap toggle
                if (Hit(s.pos, _sprintCenter, _sprintRadius * 1.35f))
                {
                    _autoSprintLocked = !_autoSprintLocked;
                    continue;
                }

                // CODM Walk Hold modifier button (ONLY in CODM Always-Sprint mode)
                if (joystickMode == KalyeahJoystickMode.CodmAlwaysSprint && Hit(s.pos, _codWalkCenter, _codWalkRadius * 1.25f))
                {
                    _codWalkFingerId = s.id;
                    codWalkStill = true;
                    continue;
                }

                // Left-Half Movement Joystick (Fixed OR Floating!)
                bool inJoyZone = fixedJoystick
                    ? Hit(s.pos, _joyDefaultCenter, _joyRadius * 1.85f)
                    : (s.pos.x < Screen.width * 0.44f && s.pos.y < Screen.height * 0.62f);

                if (inJoyZone && _moveFingerId < 0)
                {
                    _moveFingerId = s.id;
                    _autoSprintLocked = false;
                    _joyCenter = fixedJoystick ? _joyDefaultCenter : s.pos;
                    _joyCurrent = s.pos;
                    moveStill = true;
                    continue;
                }

                // Right-Half (or any remaining free area!) Camera Look Swiping
                if (s.pos.x >= Screen.width * 0.34f && _lookFingerId < 0)
                {
                    _lookFingerId = s.id;
                    lookStill = true;
                }
            }

            // CRITICAL: Always clean up any finger ID that disappeared without an Ended event!
            if (!moveStill)    { _moveFingerId = -1; _joyCenter = _joyDefaultCenter; }
            if (!lookStill)    _lookFingerId = -1;
            if (!fireStill)    _fireFingerId = -1;
            if (!jumpStill)    _jumpFingerId = -1;
            if (!crouchStill)  _crouchFingerId = -1;
            if (!codWalkStill) _codWalkFingerId = -1;

            FireHeld = _fireFingerId >= 0;
            JumpHeld = _jumpFingerId >= 0;
            CrouchHeld = _crouchFingerId >= 0;
            _codWalkHeld = _codWalkFingerId >= 0;

            // Evaluate Valorant Tactical / CODM Always-Sprint / Walk-Default Joystick Output!
            if (_moveFingerId >= 0)
            {
                Vector2 diff = _joyCurrent - _joyCenter;
                float rawDist = diff.magnitude;
                float normDist = Mathf.Clamp01(rawDist / Mathf.Max(_joyRadius, 1f));
                if (normDist < 0.12f)
                {
                    MoveInput = Vector2.zero;
                    SprintHeld = false;
                }
                else
                {
                    MoveInput = (diff / Mathf.Max(rawDist, 0.001f)) * normDist;
                    if (joystickMode == KalyeahJoystickMode.ValorantTactical)
                        SprintHeld = normDist >= autoSprintThreshold;
                    else if (joystickMode == KalyeahJoystickMode.CodmAlwaysSprint)
                        SprintHeld = !_codWalkHeld;
                    else
                        SprintHeld = _autoSprintLocked;

                    if (SprintHeld && normDist > 0.35f) CrouchToggled = false;
                }
            }
            else if (_autoSprintLocked)
            {
                MoveInput = Vector2.up;
                SprintHeld = true;
            }
            else
            {
                MoveInput = Vector2.zero;
                SprintHeld = false;
            }
        }

        private static bool Hit(Vector2 p, Vector2 c, float r) => Vector2.SqrMagnitude(p - c) <= r * r;

        // =====================================================================
        // RENDER EXACT LEGACY PLAYTEST TRANSPARENT CIRCULAR GLASS HUD!
        // =====================================================================
        private void OnGUI()
        {
            if (!IsActive || IsUiOrDuelBlocking()) return;
            // Clean Recording Mode: hide ALL touch button visuals & status bar while Update() keeps every button 100% pressable!
            if (hideButtonsForRecording || IsHudHiddenForRecording) return;

            ComputeLayout();
            Rect safe = Screen.safeArea;
            float uiScale = Mathf.Clamp(safe.height / 720f, 0.85f, 1.85f);
            EnsureStyles(uiScale);

            GUI.depth = -2;

            // --- 1. CODM / VALORANT TRANSPARENT CIRCULAR JOYSTICK + AUTO-SPRINT LOCK ---
            DrawJoystickCluster(uiScale);

            var nsk = tpsController != null ? tpsController.nardaSkills : null;
            var ksk = tpsController != null ? tpsController.kardingSkills : null;
            var jsk = tpsController != null ? tpsController.jumongSkills : null;
            var csk = tpsController != null ? tpsController.customSkills : null;
            YoungstarMobileActionOverrides customOv = csk != null ? csk.GetMobileActionOverrides() : default;

            bool isCharging  = tpsController != null && tpsController.IsCharging;
            float charge01   = tpsController != null ? tpsController.DrawCharge : 0f;
            bool isReloading = tpsController != null && tpsController.IsReloading;
            int curAmmo      = tpsController != null ? tpsController.CurrentPebbles : 12;

            // --- 2. RESOLVE CONTEXTUAL FIRE & SECONDARY (AIM) LABELS/RINGS ACROSS ALL 12 HEROES ---
            string fireLbl = "";
            string clawLbl = isCharging ? "RELEASE!" : "SHOOT";
            Texture2D fireIcon = _icoThumbFire;
            Texture2D clawIcon = _icoClawFire;
            bool fireHot = false;
            Color fireRingCol = isCharging
                ? Color.Lerp(new Color(1.0f, 0.88f, 0.36f, 0.96f), new Color(1.0f, 0.52f, 0.20f, 1.0f), charge01)
                : new Color(0.96f, 0.99f, 1.0f, 0.82f);

            string adsLbl = "";
            Texture2D adsIcon = _icoAds;
            bool adsActive = AimToggled;
            Color adsRingCol = AimToggled ? new Color(0.35f, 0.96f, 1f, 0.95f) : new Color(1f, 1f, 1f, 0.45f);

            bool beetlePiloting = ksk != null && ksk.IsBeetlePiloting;

            if (nsk != null)
            {
                if (nsk.EquippedSkill == NardaEquippedSkill.Piko)
                {
                    fireLbl = clawLbl = "THROW"; fireHot = true; fireRingCol = new Color(1.0f, 0.86f, 0.36f, 0.96f);
                    adsLbl = "DROP"; adsActive = true; adsRingCol = new Color(0.32f, 0.96f, 0.82f, 0.95f);
                }
                else if (nsk.EquippedSkill == NardaEquippedSkill.PitikBulag)
                {
                    fireLbl = clawLbl = "CURVE R"; fireHot = true; fireRingCol = new Color(1.0f, 0.86f, 0.36f, 0.96f);
                    adsLbl = "CURVE L"; adsActive = true; adsRingCol = new Color(0.32f, 0.96f, 0.82f, 0.95f);
                }
                else if (nsk.EquippedSkill == NardaEquippedSkill.BatoPik)
                {
                    fireLbl = clawLbl = "DUEL!"; fireHot = true; fireRingCol = new Color(1.0f, 0.84f, 0.28f, 0.98f);
                    adsLbl = "CANCEL"; adsIcon = _icoCancel ?? _icoAds; adsActive = true; adsRingCol = new Color(1.0f, 0.48f, 0.48f, 0.95f);
                }
            }
            else if (ksk != null)
            {
                if (ksk.IsBeetlePiloting)
                {
                    fireLbl = clawLbl = ksk.IsBeetleDartReady ? "DART!" : "FIRED";
                    fireHot = ksk.IsBeetleDartReady;
                    fireRingCol = ksk.IsBeetleDartReady ? new Color(1.0f, 0.82f, 0.28f, 0.98f) : new Color(1f, 1f, 1f, 0.35f);
                    adsLbl = "RECALL"; adsIcon = _icoCancel ?? _icoAds; adsActive = true; adsRingCol = new Color(0.36f, 0.94f, 0.86f, 0.96f);
                }
                else if (ksk.EquippedSkill == KardingEquippedSkill.Salagubang)
                {
                    fireLbl = clawLbl = "LAUNCH"; fireHot = true; fireRingCol = new Color(1.0f, 0.84f, 0.32f, 0.98f);
                    adsLbl = "CANCEL"; adsIcon = _icoCancel ?? _icoAds; adsActive = true; adsRingCol = new Color(1.0f, 0.48f, 0.48f, 0.95f);
                }
            }
            else if (jsk != null)
            {
                if (jsk.IsUltAiming)
                {
                    fireLbl = clawLbl = "SLAM!"; fireHot = true; fireRingCol = new Color(1.0f, 0.80f, 0.26f, 0.98f);
                }
                else if (jsk.EquippedSkill == JumongEquippedSkill.JumpRope)
                {
                    fireLbl = clawLbl = "WALL"; fireHot = true; fireRingCol = new Color(0.42f, 0.94f, 0.48f, 0.96f);
                    adsLbl = "ROTATE"; adsActive = true; adsRingCol = new Color(0.98f, 0.86f, 0.38f, 0.95f);
                }
                else if (jsk.IsBakaPreviewing)
                {
                    fireLbl = clawLbl = "PLACE"; fireHot = true; fireRingCol = new Color(1.0f, 0.82f, 0.28f, 0.98f);
                    adsLbl = "CANCEL"; adsIcon = _icoCancel ?? _icoAds; adsActive = true; adsRingCol = new Color(1.0f, 0.48f, 0.48f, 0.95f);
                }
            }
            else if (csk != null)
            {
                if (customOv.overrideFire)
                {
                    fireLbl = clawLbl = string.IsNullOrEmpty(customOv.fireLabel) ? "CAST" : customOv.fireLabel;
                    fireHot = true;
                    fireRingCol = customOv.fireRingColor.a > 0.01f ? customOv.fireRingColor : new Color(1.0f, 0.86f, 0.34f, 0.98f);
                }
                if (customOv.overrideSecondaryOnAimBtn)
                {
                    adsLbl = string.IsNullOrEmpty(customOv.secondaryLabel) ? "ALT" : customOv.secondaryLabel;
                    adsActive = true;
                    if (adsLbl.Contains("CANCEL") || adsLbl.Contains("LAND"))
                        adsIcon = _icoCancel ?? _icoAds;
                    adsRingCol = customOv.secondaryRingColor.a > 0.01f ? customOv.secondaryRingColor : new Color(0.35f, 0.96f, 0.92f, 0.95f);
                }
            }

            // --- 3. 4F LEFT-INDEX CLAW FIRE (Sleek Transparent Circular Glass!) ---
            if (fourFingerLayout)
            {
                DrawGlassButton(_clawFireCenter, _clawFireRadius, clawIcon, clawLbl,
                    FireHeld && _fireFingerId >= 0, fireRingCol, 1f, uiScale, 0.62f, fireHot);
            }

            // --- 4. RIGHT COMBAT & MOVEMENT CLUSTER (Exact Legacy Transparent Circular Glass!) ---
            DrawGlassButton(_thumbFireCenter, _thumbFireRadius, fireIcon, fireLbl,
                FireHeld, fireRingCol, 1f, uiScale, 0.66f, fireHot);

            // JUMP / BEETLE ASCEND ("UP")
            string jumpLbl = beetlePiloting ? "UP" : "JUMP";
            Color jumpRing = beetlePiloting
                ? (JumpHeld ? new Color(0.32f, 0.96f, 0.86f, 0.98f) : new Color(0.75f, 0.96f, 0.94f, 0.72f))
                : new Color(1f, 1f, 1f, 0.45f);
            DrawGlassButton(_jumpCenter, _jumpRadius, _icoJump, jumpLbl, JumpHeld, jumpRing, 1f, uiScale);

            // CROUCH / SLIDE / BEETLE DESCEND ("DOWN")
            bool showSlide = !beetlePiloting && ShouldShowSlideIcon();
            bool isSlidingNow = !beetlePiloting && tpsController != null && tpsController.IsSliding;
            bool slideReady = tpsController == null || tpsController.IsSlideReady;
            Texture2D stanceIcon = showSlide ? (_icoSlide ?? _icoCrouch) : _icoCrouch;
            string stanceLbl = beetlePiloting ? "DOWN" : (showSlide ? "SLIDE" : "CROUCH");
            bool stanceActive = beetlePiloting ? CrouchHeld : (isSlidingNow || CrouchToggled);
            Color stanceRing = beetlePiloting
                ? (CrouchHeld ? new Color(1.0f, 0.78f, 0.30f, 0.98f) : new Color(0.92f, 0.90f, 0.78f, 0.68f))
                : (isSlidingNow ? new Color(1.0f, 0.86f, 0.32f, 0.98f)
                : (showSlide ? (slideReady ? new Color(1.0f, 0.86f, 0.42f, 0.82f) : new Color(1f, 1f, 1f, 0.30f))
                : (CrouchToggled ? new Color(0.35f, 0.96f, 1f, 0.95f) : new Color(1f, 1f, 1f, 0.45f))));
            DrawGlassButton(_crouchCenter, _crouchRadius, stanceIcon, stanceLbl, stanceActive, stanceRing, 1f, uiScale);

            // RELOAD
            Color reloadRing = isReloading
                ? new Color(0.28f, 0.96f, 1.0f, 0.98f)
                : (curAmmo <= 3 ? new Color(1.0f, 0.80f, 0.28f, 0.90f) : new Color(1f, 1f, 1f, 0.42f));
            DrawGlassButton(_reloadCenter, _reloadRadius, _icoReload, isReloading ? "SCOOP..." : "", isReloading, reloadRing, 1f, uiScale);

            // ADS / CONTEXTUAL SECONDARY
            DrawGlassButton(_adsCenter, _adsRadius, adsIcon, adsLbl, adsActive, adsRingCol, 1f, uiScale);

            // EMOTE
            DrawGlassButton(_emoteCenter, _emoteRadius, _icoEmote, "", false, new Color(1f, 1f, 1f, 0.40f), 1f, uiScale);

            // --- 5. 3-SKILL ARC (EXACT LEGACY GLASS CIRCLES + PURE-WHITE ICONS + COOLDOWN OVERLAY + SEGMENTED ULT RING!) ---
            DrawAllHeroSkillArc(nsk, ksk, jsk, csk, uiScale);

            // --- 6. SAFE-AREA BOTTOM STATUS BAR (Lifted cleanly above gesture bar!) ---
            DrawSafeAreaStatusBar(safe, uiScale, beetlePiloting);
        }

        private void DrawAllHeroSkillArc(
            NardaSkillController nsk,
            KardingSkillController ksk,
            JumongSkillController jsk,
            IYoungstarSkillController csk,
            float uiScale)
        {
            if (nsk != null)
            {
                bool pikoBlinkable = nsk.IsPikoBlinkable;
                bool pikoHot = pikoBlinkable || nsk.EquippedSkill == NardaEquippedSkill.Piko || nsk.IsNardaBahayBoostActive;
                string pikoTag = pikoBlinkable ? "BLINK!"
                               : (nsk.EquippedSkill == NardaEquippedSkill.Piko ? "CANCEL"
                               : (nsk.IsNardaBahayBoostActive ? "BAHAY!" : "PIKO"));
                DrawSkillGlassButton(_s1Center, _s1Radius, _icoPikoBlink, "Z", pikoTag,
                    pikoHot, nsk.PikoCooldownRemaining > 0.05f && !pikoHot, nsk.PikoCooldownRemaining,
                    pikoBlinkable ? new Color(1.0f, 0.86f, 0.36f, 0.98f) : new Color(0.32f, 0.96f, 0.82f, 0.95f), false, uiScale);

                bool pitikHot = nsk.EquippedSkill == NardaEquippedSkill.PitikBulag;
                DrawSkillGlassButton(_s2Center, _s2Radius, _icoPitikBulag, "C", "PITIK",
                    pitikHot, nsk.PitikCooldownRemaining > 0.05f && !pitikHot, nsk.PitikCooldownRemaining,
                    new Color(0.32f, 0.96f, 0.82f, 0.95f), false, uiScale);

                bool ultHot = nsk.IsDuelActive || nsk.EquippedSkill == NardaEquippedSkill.BatoPik;
                DrawSkillGlassButton(_s3Center, _s3Radius, _icoBatoPik, "X", nsk.IsDuelActive ? "DUEL!" : "BATO-PIK",
                    ultHot, nsk.UltCooldownRemaining > 0.05f && !ultHot, nsk.UltCooldownRemaining,
                    new Color(0.98f, 0.86f, 0.42f, 0.98f), true, uiScale);
            }
            else if (ksk != null)
            {
                bool s1Hot = ksk.IsBeetlePiloting || ksk.EquippedSkill == KardingEquippedSkill.Salagubang;
                string s1Tag = ksk.IsBeetlePiloting ? "RECALL" : (ksk.EquippedSkill == KardingEquippedSkill.Salagubang ? "CANCEL" : "SCOUT");
                DrawSkillGlassButton(_s1Center, _s1Radius, _icoSalagubang, "Z", s1Tag,
                    s1Hot, ksk.SalagubangCooldownRemaining > 0.05f && !s1Hot, ksk.SalagubangCooldownRemaining,
                    ksk.IsBeetlePiloting ? new Color(1.0f, 0.78f, 0.28f, 0.98f) : new Color(0.32f, 0.96f, 0.86f, 0.95f), false, uiScale);

                bool s2Hot = ksk.IsHideSkillActive;
                string s2Tag = ksk.IsHideSkillActive ? (ksk.IsCloaked ? "HIDDEN" : "CLOAK") : "HIDE";
                DrawSkillGlassButton(_s2Center, _s2Radius, _icoTaguTaguan, "C", s2Tag,
                    s2Hot, ksk.HideCooldownRemaining > 0.05f && !s2Hot, ksk.HideCooldownRemaining,
                    new Color(0.45f, 0.90f, 1.0f, 0.96f), false, uiScale);

                bool ultHot = ksk.IsUltCasting;
                DrawSkillGlassButton(_s3Center, _s3Radius, _icoSeekersCount, "X", ultHot ? "COUNT!" : "SEEKER",
                    ultHot, ksk.UltCooldownRemaining > 0.05f && !ultHot, ksk.UltCooldownRemaining,
                    new Color(0.98f, 0.82f, 0.36f, 0.98f), true, uiScale);
            }
            else if (jsk != null)
            {
                bool s1Hot = jsk.IsSackDashing;
                DrawSkillGlassButton(_s1Center, _s1Radius, _icoSackRace, "Z", s1Hot ? "HOP!" : "SAKO",
                    s1Hot, jsk.SackDashCooldownRemaining > 0.05f && !s1Hot, jsk.SackDashCooldownRemaining,
                    new Color(0.98f, 0.84f, 0.36f, 0.96f), false, uiScale);

                bool s2Hot = jsk.EquippedSkill == JumongEquippedSkill.JumpRope;
                DrawSkillGlassButton(_s2Center, _s2Radius, _icoJumpRope, "C", s2Hot ? "WALL" : "ROPE",
                    s2Hot, jsk.JumpRopeCooldownRemaining > 0.05f && !s2Hot, jsk.JumpRopeCooldownRemaining,
                    new Color(0.44f, 0.92f, 0.44f, 0.96f), false, uiScale);

                bool ultHot = jsk.IsUltActive || jsk.IsBakaPreviewing || jsk.HasPlacedBaka;
                string ultTag = jsk.IsUltAiming ? "SLAM!"
                              : (jsk.IsUltActive ? "LEAP!"
                              : (jsk.IsBakaPreviewing ? "PLACE!"
                              : (jsk.HasPlacedBaka ? "SPRINT!" : "BAKA")));
                DrawSkillGlassButton(_s3Center, _s3Radius, _icoLeapfrogSlam, "X", ultTag,
                    ultHot, jsk.UltCooldownRemaining > 0.05f && !ultHot, jsk.UltCooldownRemaining,
                    new Color(0.98f, 0.84f, 0.36f, 0.98f), true, uiScale);
            }
            else if (csk != null)
            {
                for (int s = 1; s <= 3; s++)
                {
                    YoungstarSkillSlotHUD slot = csk.GetSkillSlotHUD(s);
                    Vector2 sc = s == 1 ? _s1Center : (s == 2 ? _s2Center : _s3Center);
                    float sr   = s == 1 ? _s1Radius : (s == 2 ? _s2Radius : _s3Radius);
                    string keyLbl = string.IsNullOrEmpty(slot.keyLabel) ? (s == 1 ? "Z" : (s == 2 ? "C" : "X")) : slot.keyLabel;
                    string tag = !string.IsNullOrEmpty(slot.mobileTag) ? slot.mobileTag : (!string.IsNullOrEmpty(slot.title) ? slot.title : keyLbl);
                    Color accent = slot.accentColor.a > 0.01f ? slot.accentColor : new Color(0.36f, 0.96f, 1.0f, 0.95f);
                    Texture2D icon = GetCachedIcon(slot.iconResource);
                    bool onCd = slot.isOnCooldown && !slot.isActiveOrHot;
                    float parsedCd = onCd ? TryParseCooldownSeconds(slot.subtitle) : 0f;

                    DrawSkillGlassButton(sc, sr, icon, keyLbl, tag,
                        slot.isActiveOrHot, onCd, parsedCd, accent, s == 3, uiScale);
                }
            }
            else
            {
                DrawSkillGlassButton(_s1Center, _s1Radius, null, "Z", "SKILL 1", false, false, 0f, new Color(0.36f, 0.94f, 1.0f, 0.90f), false, uiScale);
                DrawSkillGlassButton(_s2Center, _s2Radius, null, "C", "SKILL 2", false, false, 0f, new Color(0.36f, 0.94f, 1.0f, 0.90f), false, uiScale);
                DrawSkillGlassButton(_s3Center, _s3Radius, null, "X", "ULT",     false, false, 0f, new Color(0.98f, 0.86f, 0.42f, 0.96f), true,  uiScale);
            }
        }

        private static float TryParseCooldownSeconds(string sub)
        {
            if (string.IsNullOrEmpty(sub)) return 0f;
            int idx = sub.IndexOf('s');
            if (idx <= 0) return 0f;
            int start = idx - 1;
            while (start > 0 && (char.IsDigit(sub[start - 1]) || sub[start - 1] == '.')) start--;
            string num = sub.Substring(start, idx - start);
            return float.TryParse(num, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float v) ? v : 0f;
        }

        private void DrawJoystickCluster(float uiScale)
        {
            Vector2 joyTopDown = ToTopDown(_joyCenter);
            Vector2 sprTopDown = ToTopDown(_sprintCenter);

            // Subtle vertical rail to Auto-Sprint Lock
            GUI.color = new Color(0.96f, 0.90f, 0.62f, _autoSprintLocked ? 0.88f : 0.34f);
            float railTop = sprTopDown.y + _sprintRadius;
            float railBot = joyTopDown.y - _joyRadius;
            if (railBot > railTop)
                GUI.DrawTexture(new Rect(joyTopDown.x - 1.5f, railTop, 3f, railBot - railTop), _whiteTex);

            // Auto-Sprint Lock circular glass badge
            Color lockBg = _autoSprintLocked ? new Color(0.95f, 0.80f, 0.30f, 0.78f) : new Color(0.08f, 0.12f, 0.19f, 0.46f);
            Color lockRing = _autoSprintLocked ? new Color(1.0f, 0.92f, 0.56f, 0.98f) : new Color(0.96f, 0.90f, 0.66f, 0.68f);
            DrawFilledGlassCircle(_sprintCenter, _sprintRadius, lockBg, lockRing);
            DrawCenteredIcon(_sprintCenter, _sprintRadius * 1.15f, _icoSprint, _autoSprintLocked ? new Color(0.08f, 0.08f, 0.12f, 1f) : Color.white);

            // Transparent Circular Outer Joystick Base (Glows warm gold rim when sprinting!)
            Color outerRingCol = SprintHeld
                ? new Color(1.0f, 0.86f, 0.34f, 0.95f)
                : new Color(0.94f, 0.90f, 0.72f, 0.58f);
            DrawFilledGlassCircle(_joyCenter, _joyRadius, new Color(0.06f, 0.10f, 0.16f, 0.32f), outerRingCol);

            // Curved Valorant side brackets
            float brSz = _joyRadius * 2.26f;
            GUI.color = outerRingCol * new Color(1f, 1f, 1f, 0.68f);
            GUI.DrawTexture(new Rect(joyTopDown.x - brSz * 0.5f, joyTopDown.y - brSz * 0.5f, brSz, brSz), _bracketsTex);

            // Visible Inner Walk/Sprint 82% Dashed Ring
            if (joystickMode == KalyeahJoystickMode.ValorantTactical)
            {
                float walkR = _joyRadius * autoSprintThreshold;
                GUI.color = SprintHeld ? new Color(1f, 0.92f, 0.62f, 0.30f) : new Color(0.92f, 0.97f, 1.0f, 0.52f);
                GUI.DrawTexture(new Rect(joyTopDown.x - walkR, joyTopDown.y - walkR, walkR * 2f, walkR * 2f), _ringDashedTex);
            }

            // Frosted Circular Thumb Knob + Footsteps/Sprint Icon
            Vector2 knobPos = _joyCenter + MoveInput * (_joyRadius * 0.86f);
            float knobR = _joyRadius * 0.36f;
            DrawFilledGlassCircle(knobPos, knobR, new Color(0.16f, 0.22f, 0.32f, 0.78f),
                SprintHeld ? new Color(1f, 0.88f, 0.42f, 0.95f) : new Color(1f, 1f, 1f, 0.62f));
            DrawCenteredIcon(knobPos, knobR * 1.15f, SprintHeld ? _icoSprint : _icoFootsteps, Color.white);

            // Optional CODM Walk Hold circular glass button
            if (joystickMode == KalyeahJoystickMode.CodmAlwaysSprint)
            {
                DrawGlassButton(_codWalkCenter, _codWalkRadius, _icoFootsteps, "WALK", _codWalkHeld,
                    _codWalkHeld ? new Color(0.38f, 0.96f, 1f, 0.95f) : new Color(1f, 1f, 1f, 0.48f), 1f, uiScale);
            }
            GUI.color = Color.white;
        }

        private void DrawSkillGlassButton(
            Vector2 center,
            float radius,
            Texture2D icon,
            string fallbackKey,
            string tag,
            bool isHot,
            bool isCooldown,
            float cdSeconds,
            Color activeRingAccent,
            bool isUlt,
            float uiScale)
        {
            // Exact Legacy Playtest transparent frosted dark-glass circle (NEVER opaque neon blocks!)
            Color ringCol = isHot
                ? activeRingAccent
                : (isUlt && !isCooldown
                    ? new Color(0.98f, 0.86f, 0.42f, 0.94f)
                    : (!isCooldown ? new Color(1f, 1f, 1f, 0.56f) : new Color(0.70f, 0.78f, 0.86f, 0.34f)));

            Color bgCol = isHot
                ? new Color(0.08f, 0.22f, 0.32f, 0.72f)
                : new Color(0.08f, 0.12f, 0.19f, 0.50f);

            DrawFilledGlassCircle(center, radius, bgCol, ringCol);

            // Segmented Ultimate outer ring on Skill 3 (X)
            if (isUlt)
            {
                Vector2 td = ToTopDown(center);
                float sr = radius * 1.18f;
                GUI.color = (!isCooldown || isHot) ? new Color(0.98f, 0.86f, 0.42f, 0.92f) : new Color(0.55f, 0.84f, 0.94f, 0.52f);
                GUI.DrawTexture(new Rect(td.x - sr, td.y - sr, sr * 2f, sr * 2f), _segRingTex);
            }

            // Pure-white icon (dimmed to 24% alpha when recharging!)
            float iconAlpha = isCooldown ? 0.24f : 0.97f;
            if (icon != null)
            {
                DrawCenteredIcon(center, radius * 1.32f, icon, new Color(1f, 1f, 1f, iconAlpha));
            }
            else if (!isCooldown)
            {
                Vector2 td = ToTopDown(center);
                _bigNumStyle.normal.textColor = new Color(1f, 1f, 1f, 0.94f);
                GUI.Label(new Rect(td.x - radius, td.y - radius, radius * 2f, radius * 2f), fallbackKey, _bigNumStyle);
            }

            if (isCooldown)
            {
                Vector2 td = ToTopDown(center);
                GUI.color = new Color(0.03f, 0.05f, 0.09f, 0.48f);
                GUI.DrawTexture(new Rect(td.x - radius, td.y - radius, radius * 2f, radius * 2f), _discTex);
                if (cdSeconds > 0.05f)
                {
                    _bigNumStyle.normal.textColor = isUlt ? new Color(0.56f, 0.96f, 1.0f, 1f) : Color.white;
                    GUI.Label(new Rect(td.x - radius, td.y - radius, radius * 2f, radius * 2f), $"{Mathf.CeilToInt(cdSeconds)}", _bigNumStyle);
                }
            }

            Color tagCol = isHot ? activeRingAccent : (isUlt && !isCooldown ? new Color(0.98f, 0.88f, 0.50f, 1f) : new Color(0.94f, 0.97f, 1f, 0.94f));
            DrawTagBelow(center, radius, tag, tagCol, uiScale);
            GUI.color = Color.white;
        }

        private void DrawSafeAreaStatusBar(Rect safe, float uiScale, bool beetlePiloting)
        {
            float barW = Mathf.Clamp(safe.width * 0.34f, 250f, 400f);
            float barH = 28f * uiScale;
            float bx = Screen.width * 0.5f - barW * 0.5f;
            float by = Screen.height - safe.yMin - barH - 12f * uiScale;

            GUI.color = new Color(0.05f, 0.08f, 0.13f, 0.68f);
            GUI.DrawTexture(new Rect(bx, by, barW, barH), _whiteTex);
            GUI.color = new Color(1f, 1f, 1f, 0.22f);
            GUI.DrawTexture(new Rect(bx, by, barW, 1.5f), _whiteTex);
            GUI.DrawTexture(new Rect(bx, by + barH - 1.5f, barW, 1.5f), _whiteTex);

            float hp = tpsController != null ? tpsController.CurrentHp : 100f;
            float maxHpVal = tpsController != null ? Mathf.Max(1f, tpsController.maxHp) : 100f;
            float hp01 = Mathf.Clamp01(hp / maxHpVal);

            // Live subtle HP fill bar along bottom of status pill!
            Color hpBarCol = hp01 > 0.50f
                ? new Color(0.20f, 0.90f, 0.72f, 0.85f)
                : (hp01 > 0.25f ? new Color(1.00f, 0.78f, 0.24f, 0.90f) : new Color(0.96f, 0.24f, 0.26f, 0.96f));
            GUI.color = hpBarCol;
            GUI.DrawTexture(new Rect(bx, by + barH - 3.5f * uiScale, barW * hp01, 3.5f * uiScale), _whiteTex);

            int ammo = tpsController != null ? tpsController.CurrentPebbles : 12;
            int maxAmmo = tpsController != null ? tpsController.maxPebbles : 12;
            bool reloading = tpsController != null && tpsController.IsReloading;
            string heroCode = Blend12HeroSwitcher.Instance != null
                ? YoungstarRoster.Get(Blend12HeroSwitcher.Instance.ActiveHero).shortName
                : "YOUNGSTAR";

            string rightTxt = beetlePiloting
                ? "BEETLE POV · SWIPE TO TURN"
                : (reloading ? "SCOOPING STONES..." : $"TIRADOR {ammo}/{maxAmmo}");

            string fullTxt = $"{heroCode}   |   HP {Mathf.CeilToInt(hp)}   |   {rightTxt}";
            _statusBarStyle.normal.textColor = beetlePiloting
                ? new Color(1.0f, 0.88f, 0.42f, 1f)
                : (reloading ? new Color(0.34f, 0.96f, 1.0f, 1f) : Color.white);
            GUI.color = Color.white;
            GUI.Label(new Rect(bx, by, barW, barH), fullTxt, _statusBarStyle);
        }

        private void DrawGlassButton(
            Vector2 center,
            float radius,
            Texture2D icon,
            string tag,
            bool active,
            Color ringCol,
            float alphaMul,
            float uiScale,
            float iconFrac = 0.64f,
            bool subtleHotTint = false)
        {
            Color bg = active
                ? new Color(0.08f, 0.25f, 0.36f, 0.72f * alphaMul)
                : (subtleHotTint
                    ? new Color(0.09f, 0.16f, 0.24f, 0.58f * alphaMul)
                    : new Color(0.08f, 0.12f, 0.19f, 0.48f * alphaMul));

            DrawFilledGlassCircle(center, radius, bg, ringCol);
            DrawCenteredIcon(center, radius * 2f * iconFrac, icon, new Color(1f, 1f, 1f, 0.96f * alphaMul));
            if (!string.IsNullOrEmpty(tag))
                DrawTagBelow(center, radius, tag, new Color(ringCol.r, ringCol.g, ringCol.b, 0.96f * alphaMul), uiScale);
            GUI.color = Color.white;
        }

        private void DrawFilledGlassCircle(Vector2 centerBottomUp, float radius, Color fillCol, Color ringCol)
        {
            Vector2 td = ToTopDown(centerBottomUp);
            Rect r = new Rect(td.x - radius, td.y - radius, radius * 2f, radius * 2f);
            GUI.color = fillCol;
            GUI.DrawTexture(r, _discTex);
            GUI.color = ringCol;
            GUI.DrawTexture(r, _ringMedTex);
            GUI.color = Color.white;
        }

        private void DrawCenteredIcon(Vector2 centerBottomUp, float size, Texture2D tex, Color tint)
        {
            if (tex == null) return;
            Vector2 td = ToTopDown(centerBottomUp);
            GUI.color = tint;
            GUI.DrawTexture(new Rect(td.x - size * 0.5f, td.y - size * 0.5f, size, size), tex, ScaleMode.ScaleToFit);
            GUI.color = Color.white;
        }

        private void DrawTagBelow(Vector2 centerBottomUp, float radius, string label, Color col, float uiScale)
        {
            Vector2 td = ToTopDown(centerBottomUp);
            float lw = Mathf.Max(radius * 2.5f, 84f * uiScale);
            float lh = 16f * uiScale;
            Rect r = new Rect(td.x - lw * 0.5f, td.y + radius + 2f * uiScale, lw, lh);
            _tagStyle.normal.textColor = new Color(0f, 0f, 0f, 0.85f);
            GUI.Label(new Rect(r.x + 1f, r.y + 1f, r.width, r.height), label, _tagStyle);
            _tagStyle.normal.textColor = col;
            GUI.Label(r, label, _tagStyle);
        }

        private static Vector2 ToTopDown(Vector2 bottomUp) => new Vector2(bottomUp.x, Screen.height - bottomUp.y);

        private void EnsureStyles(float uiScale)
        {
            if (Mathf.Abs(uiScale - _lastStyleScale) < 0.02f && _tagStyle != null) return;
            _lastStyleScale = uiScale;

            _tagStyle = new GUIStyle(GUI.skin.label)
            {
                fontSize = Mathf.RoundToInt(10.5f * uiScale),
                fontStyle = FontStyle.Bold,
                alignment = TextAnchor.MiddleCenter
            };
            _bigNumStyle = new GUIStyle(GUI.skin.label)
            {
                fontSize = Mathf.RoundToInt(17f * uiScale),
                fontStyle = FontStyle.Bold,
                alignment = TextAnchor.MiddleCenter
            };
            _statusBarStyle = new GUIStyle(GUI.skin.label)
            {
                fontSize = Mathf.RoundToInt(11.5f * uiScale),
                fontStyle = FontStyle.Bold,
                alignment = TextAnchor.MiddleCenter
            };
        }

        /// <summary>
        /// Exact Legacy Playtest 128x128 true-SDF circular transparent glass textures!
        /// Uses linear signed-distance clamps (NEVER Unity's misapplied Mathf.SmoothStep(edge0, edge1, r))
        /// so corners outside the circle are strictly 0.000 alpha on every Android Vulkan/GLES3 GPU!
        /// </summary>
        private void BuildGlassRingTextures()
        {
            _whiteTex = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            _whiteTex.SetPixels(new[] { Color.white, Color.white, Color.white, Color.white });
            _whiteTex.Apply();

            int sz = 128;
            float half = sz * 0.5f;
            _discTex       = new Texture2D(sz, sz, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            _ringThinTex   = new Texture2D(sz, sz, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            _ringMedTex    = new Texture2D(sz, sz, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            _ringDashedTex = new Texture2D(sz, sz, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            _bracketsTex   = new Texture2D(sz, sz, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            _segRingTex    = new Texture2D(sz, sz, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };

            for (int y = 0; y < sz; y++)
            {
                for (int x = 0; x < sz; x++)
                {
                    float dx = (x + 0.5f - half) / half;
                    float dy = (y + 0.5f - half) / half;
                    float d = Mathf.Sqrt(dx * dx + dy * dy);
                    float ang = Mathf.Atan2(dy, dx);

                    float discA = Mathf.Clamp01((0.965f - d) * 28f);
                    float thinA = Mathf.Clamp01(1f - Mathf.Abs(d - 0.955f) / 0.025f);
                    float medA  = Mathf.Clamp01(1f - Mathf.Abs(d - 0.945f) / 0.036f);
                    bool dashOn = Mathf.Sin(ang * 14f) > -0.15f;
                    float dashA = dashOn ? Mathf.Clamp01(1f - Mathf.Abs(d - 0.945f) / 0.032f) : 0f;

                    bool sideBrk = Mathf.Abs(Mathf.Cos(ang)) > 0.78f;
                    float brkA = sideBrk ? Mathf.Clamp01(1f - Mathf.Abs(d - 0.94f) / 0.036f) : 0f;

                    bool segOn = Mathf.Abs(Mathf.Sin(ang * 3f)) > 0.18f;
                    float segA = segOn ? Mathf.Clamp01(1f - Mathf.Abs(d - 0.94f) / 0.045f) : 0f;

                    _discTex.SetPixel(x, y, new Color(1f, 1f, 1f, discA));
                    _ringThinTex.SetPixel(x, y, new Color(1f, 1f, 1f, thinA));
                    _ringMedTex.SetPixel(x, y, new Color(1f, 1f, 1f, medA));
                    _ringDashedTex.SetPixel(x, y, new Color(1f, 1f, 1f, dashA));
                    _bracketsTex.SetPixel(x, y, new Color(1f, 1f, 1f, brkA));
                    _segRingTex.SetPixel(x, y, new Color(1f, 1f, 1f, segA));
                }
            }
            _discTex.Apply();
            _ringThinTex.Apply();
            _ringMedTex.Apply();
            _ringDashedTex.Apply();
            _bracketsTex.Apply();
            _segRingTex.Apply();
        }
    }
}
