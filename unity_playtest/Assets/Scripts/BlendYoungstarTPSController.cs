using System.Collections.Generic;
using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Kalyeah.Playtest
{
    /// <summary>
    /// KALYEAH! BLEND 1.00m Youngstar TPS Controller:
    /// - 1.75m trailing right-shoulder TPS camera with SphereCast wall collision
    /// - Hybrid Hold + Click/Tap-to-Toggle Shift Sprint + Tactical Slide + SlideJump
    /// - Full 2.00s synced Reload animation (90-frame clip at 1.5x speed, scoop + pouch-load beats!)
    /// - Crisp ShootCharge -> ShootHold -> ShootRelease state flow (zero race conditions!)
    /// - Real-Time 2-Hand Elastic Slingshot Physics:
    ///     * Locks SK_Prop_Slingshot (+90 X counter-rotation) cleanly inside SOCKET_Slingshot_L (hand_l grip)
    ///     * Locks SM_Prop_AmmoPouch (+90 X counter-rotation) cleanly on SOCKET_AmmoPouch_R (hip)
    ///     * Drives leather pouch directly onto right-hand pinch fingers (index_02_r / thumb_02_r) during draw/hold
    ///     * Fires realistic spring-damper forward whip + damped oscillation on release
    ///     * Stretches all 8 rubber-band bones (band_l_01..04, band_r_01..04) taut from fork tips to pouch with volume preservation!
    /// </summary>
    [RequireComponent(typeof(CharacterController))]
    public class BlendYoungstarTPSController : MonoBehaviour
    {
        [Header("Hero Identity")]
        public YoungstarHeroId heroId = YoungstarHeroId.C01_Narda;

        [Header("Movement (1.00m Youngstar Scale)")]
        public float walkSpeed = 3.0f;
        public float runSpeed = 6.4f;
        public float crouchSpeed = 2.0f;
        public float aimWalkSpeed = 2.5f;
        public float slideInitialSpeed = 8.4f;
        public float slideEndSpeed = 3.4f;
        public float slideDuration = 0.72f;
        public float slideCooldown = 0.45f;
        public float jumpHeight = 1.38f;
        public float slideJumpHeight = 1.62f;
        public float gravity = -24f;
        public float turnSmoothSpeed = 14f;

        [Header("TPS Camera (1.75m Right-Shoulder)")]
        public Transform cameraTransform;
        public float pivotHeight = 0.88f;
        public float rightShoulderOffset = 0.36f;
        public float aimShoulderOffset = 0.42f;
        public float normalDistance = 1.85f;
        public float aimDistance = 1.25f;
        public float normalFov = 64f;
        public float aimFov = 50f;
        public float mouseSensitivity = 0.16f;
        public float minPitch = -35f;
        public float maxPitch = 65f;
        public LayerMask cameraCollisionMask = (1 << 8) | (1 << 10) | (1 << 11);

        [Header("Tirador Slingshot Combat")]
        public int maxPebbles = 12;
        public float quickTapThreshold = 0.14f;
        public float fullChargeDuration = 0.44f;   // Syncs 1:1 with ShootCharge clip (0.467s @ 1.15x = 0.41s)
        public float fireCooldown = 0.34f;
        public float chargedFireCooldown = 0.44f;
        public float reloadDuration = 2.00f;       // Syncs 1:1 with 90-frame Reload clip (3.00s @ 1.50x = 2.00s)
        public LayerMask shootHitMask = (1 << 0) | (1 << 8) | (1 << 10) | (1 << 11);

        [Header("Mobile Combat & Match Health")]
        public float maxHp = 100f;
        public float regenDelaySeconds = 5.0f;
        public float regenHpPerSecond = 14f;
        public float matchRespawnSeconds = 3.5f;
        public bool enableMobileAimAssist = true;
        public bool mobileAutoFire = false;

        [Header("References")]
        public Animator animator;
        public Animator slingshotAnimator;
        public MobileTouchControls mobileControls;
        public NardaSkillController nardaSkills;
        public KardingSkillController kardingSkills;
        public JumongSkillController jumongSkills;
        public IYoungstarSkillController customSkills;

        // Public HUD state
        public int CurrentPebbles { get; private set; }
        public float CurrentHp { get; private set; } = 100f;
        public float DisplayHpTrail { get; private set; } = 100f;
        public bool IsMatchKnockedOut { get; private set; }
        public bool IsAlive => CurrentHp > 0.01f && !IsMatchKnockedOut;
        public float RespawnRemaining { get; private set; }
        public float InvulnerableRemaining => Mathf.Max(0f, _invulnerableUntil - Time.time);
        public float DamageFlashAlpha { get; private set; }
        public float HitIndicatorAlpha { get; private set; }
        public Vector3 LastHitAttackerPos { get; private set; }
        public string LastEliminatedByLabel { get; private set; } = "";
        public bool AimAssistLocked { get; private set; }
        public bool IsAiming { get; private set; }
        public bool IsCharging { get; private set; }
        public float DrawCharge { get; private set; }
        public bool IsReloading { get; private set; }
        public float ReloadProgress01 { get; private set; }
        public bool IsCrouching { get; private set; }
        public bool IsSliding { get; private set; }
        public bool IsSprinting { get; private set; }
        public bool IsKnockedOut { get; private set; }
        public bool IsInWater { get; private set; }
        public float WaterDepth { get; private set; }
        public bool IsMakingFootstepNoise { get; private set; }
        public float CrosshairRecoilKick { get; private set; }
        public float CurrentMoveSpeed => _smoothSpeed;
        public float CurrentPlanarSpeed => _smoothSpeed;
        public float CurrentYaw => _yaw;
        public float CurrentPitch => _pitch;
        public bool IsGrounded => _cc != null && _cc.isGrounded;
        public bool IsCombatReady => IsAiming || IsCharging || Time.time < _combatReadyUntil;
        public bool IsSlideContextActive => IsSliding || (IsSprinting && !IsReloading);
        public bool IsSlideReady => Time.time >= _nextSlideTime;

        // Animator Parameter Hashes
        private static readonly int HashSpeed         = Animator.StringToHash("Speed");
        private static readonly int HashMoveX         = Animator.StringToHash("MoveX");
        private static readonly int HashMoveY         = Animator.StringToHash("MoveY");
        private static readonly int HashIsGrounded    = Animator.StringToHash("IsGrounded");
        private static readonly int HashIsCrouching   = Animator.StringToHash("IsCrouching");
        private static readonly int HashIsCombatReady = Animator.StringToHash("IsCombatReady");
        private static readonly int HashIsSliding     = Animator.StringToHash("IsSliding");
        private static readonly int HashIsCharging   = Animator.StringToHash("IsCharging");
        private static readonly int HashIsReloading  = Animator.StringToHash("IsReloading");
        private static readonly int HashIsKnockout   = Animator.StringToHash("IsKnockout");
        private static readonly int HashJump         = Animator.StringToHash("Jump");
        private static readonly int HashSlideJump    = Animator.StringToHash("SlideJump");
        private static readonly int HashShoot        = Animator.StringToHash("Shoot");
        private static readonly int HashCancelCharge = Animator.StringToHash("CancelCharge");
        private static readonly int HashEmote        = Animator.StringToHash("Emote");

        private CharacterController _cc;
        private Camera _cam;
        private AudioSource _tiradorAudio;
        private PlaytestSceneHUD _cachedHud;
        private KalyeahValorantMinimap _cachedMinimap;
        private readonly RaycastHit[] _camHitBuf = new RaycastHit[8];
        private Renderer[] _ownRenderers;
        private bool _camClipHidden;
        private float _smoothCamDist = -1f;

        // Character & Prop Bones
        private Transform _boneSpineMid;
        private Transform _boneSpineUpper;
        private Transform _boneHandR;
        private Transform _boneIndexR;
        private Transform _boneThumbR;
        private Transform _socketSlingshot;
        private Transform _socketAmmoPouch;
        private Transform _slingshotRoot;
        private Transform _slingshotArmature;
        private Transform _ammoPouchRoot;
        private Transform _boneSlingRoot;
        private Transform _boneSlingPouch;
        private readonly Transform[] _bandL = new Transform[4];
        private readonly Transform[] _bandR = new Transform[4];

        // Captured Bind-Pose Slingshot Geometry (in sling_root local space)
        private bool _slingPoseCaptured;
        private Vector3 _forkTipL;
        private Vector3 _forkTipR;
        private Vector3 _pouchRestLocal;
        private Quaternion _pouchRestRot;
        private float _segRestLenL = 0.0184f;
        private float _segRestLenR = 0.0184f;
        private readonly Quaternion[] _bandLRestRot = new Quaternion[4];
        private readonly Quaternion[] _bandRRestRot = new Quaternion[4];
        private readonly Vector3[] _bandLRestDir = new Vector3[4];
        private readonly Vector3[] _bandRRestDir = new Vector3[4];

        // Real-Time Elastic Pouch Spring-Damper State (in sling_root local space)
        private Vector3 _pouchCurLocal;
        private Vector3 _pouchVelLocal;
        private float _pouchHandWeight;
        private Vector3 _prevRootWorldPos;

        // Locomotion & Combat State
        private float _yaw;
        private bool _yawInitialized;
        private float _pitch = 10f;
        private float _verticalVelocity;
        private Vector3 _externalImpulseVel;
        private float _currentDist;
        private float _currentShoulder;
        private float _currentPivotHeight;
        private float _smoothSpeed;
        private float _smoothMoveX;
        private float _smoothMoveY;
        private float _recoilPitchOffset;
        private float _aimPitchBlend;
        private float _upperBodyWeight;
        private float _keepUpperBodyUntil;

        private bool _wasFireHeld;
        private bool _desktopCrouchToggled;
        private bool _sprintToggled;
        private float _shiftDownTime;
        private bool _shiftWasToggleOff;
        private float _chargeStartTime;
        private float _nextFireTime;
        private float _combatReadyUntil;
        private float _autoReloadAt;
        private float _reloadElapsed;
        private bool _reloadScoopPlayed;
        private bool _reloadLoadPlayed;
        private int _lastDrawTickStep;

        private float _slideTimer;
        private float _nextSlideTime;
        private Vector3 _slideDir;
        private float _emoteUntil;
        private bool _wasInWater;
        private float _nextWaterStepAt;
        private float _nextIdleRippleAt;
        private bool _autoTestMoveActive;
        private Vector2 _autoTestMove;
        private bool _autoTestSprint, _autoTestAim, _autoTestFire;

        // Match health, hit feedback & mobile aim-assist state
        private float _lastDamagedAt = -99f;
        private float _invulnerableUntil = -1f;
        private float _lastHapticAt = -10f;
        private float _nextAutoFireAt = 0f;

        public void SetAutomatedTestMove(bool active, Vector2 move)
        {
            _autoTestMoveActive = active;
            _autoTestMove = move;
            _autoTestSprint = false;
            _autoTestAim = false;
            _autoTestFire = false;
        }

        public void SetAutomatedTestInput(bool active, Vector2 move, bool sprint = false, bool aim = false, bool fire = false)
        {
            _autoTestMoveActive = active;
            _autoTestMove = move;
            _autoTestSprint = sprint;
            _autoTestAim = aim;
            _autoTestFire = fire;
        }

        private void Awake()
        {
            _cc = GetComponent<CharacterController>();
            if (animator == null) animator = GetComponentInChildren<Animator>(true);
            if (mobileControls == null) mobileControls = FindFirstObjectByType<MobileTouchControls>();
            if (nardaSkills == null) nardaSkills = GetComponent<NardaSkillController>();
            if (kardingSkills == null) kardingSkills = GetComponent<KardingSkillController>();
            if (jumongSkills == null) jumongSkills = GetComponent<JumongSkillController>();
            if (customSkills == null) customSkills = GetComponent<IYoungstarSkillController>();
            _cachedHud = FindFirstObjectByType<PlaytestSceneHUD>();
            _cachedMinimap = FindFirstObjectByType<KalyeahValorantMinimap>();

            // Runtime failsafe: strip any nested FBX LODGroup on Model so ONLY root Player LODGroup controls renderers (zero dual-LODGroup invisibility!)
            var rootLg = GetComponent<LODGroup>();
            foreach (var lg in GetComponentsInChildren<LODGroup>(true))
            {
                if (lg != rootLg) Destroy(lg);
            }

            // Guarantee player kids NEVER get frustum-culled invisible during animations (Knockout, Blink, Slide, Duel)!
            _ownRenderers = GetComponentsInChildren<Renderer>(true);
            for (int i = 0; i < _ownRenderers.Length; i++)
            {
                if (_ownRenderers[i] is SkinnedMeshRenderer smr)
                    smr.updateWhenOffscreen = true;
            }

            _tiradorAudio = GetComponent<AudioSource>();
            if (_tiradorAudio == null) _tiradorAudio = gameObject.AddComponent<AudioSource>();
            _tiradorAudio.spatialBlend = 0f;
            _tiradorAudio.playOnAwake = false;

            // Enforce crisp synced timings even if older values were serialized on scene prefab
            fullChargeDuration = 0.44f;
            reloadDuration = 2.00f;
            walkSpeed = 3.0f;
            runSpeed = 6.4f;

            CurrentPebbles = maxPebbles;
            CurrentHp = maxHp;
            DisplayHpTrail = maxHp;
            IsMatchKnockedOut = false;
            RespawnRemaining = 0f;
            _currentDist = normalDistance;
            _currentShoulder = rightShoulderOffset;
            _currentPivotHeight = pivotHeight;

            CacheBones();
        }

        private void OnEnable()
        {
            if (cameraTransform == null && Camera.main != null)
                cameraTransform = Camera.main.transform;
            if (cameraTransform != null)
                _cam = cameraTransform.GetComponent<Camera>();
            if (customSkills == null) customSkills = GetComponent<IYoungstarSkillController>();
            CacheBones();
            _prevRootWorldPos = transform.position;
            _externalImpulseVel = Vector3.zero;
            _upperBodyWeight = 0f;
            _keepUpperBodyUntil = 0f;
            if (animator != null && animator.layerCount > 1) animator.SetLayerWeight(1, 0f);
            SetCamClipHidden(false);
            _smoothCamDist = -1f;
        }

        private void OnDisable()
        {
            SetCamClipHidden(false);
        }

        private void SetCamClipHidden(bool hidden)
        {
            if (_camClipHidden == hidden) return;
            _camClipHidden = hidden;
            if (_ownRenderers == null) return;
            for (int i = 0; i < _ownRenderers.Length; i++)
            {
                if (_ownRenderers[i] != null)
                    _ownRenderers[i].forceRenderingOff = hidden;
            }
        }

        private void Start()
        {
            if (!_yawInitialized)
            {
                _yaw = transform.eulerAngles.y;
                _yawInitialized = true;
            }
            if (!IsMobileMode())
                SetCursorLock(true);
        }

        private void CacheBones()
        {
            foreach (var tr in GetComponentsInChildren<Transform>(true))
            {
                string n = tr.name;
                if (n == "spine_02" || n == "spine_03") _boneSpineMid = tr;
                else if (n == "spine_04" || n == "spine_05") _boneSpineUpper = tr;
                else if (n == "hand_r") _boneHandR = tr;
                else if (n == "index_02_r") _boneIndexR = tr;
                else if (n == "thumb_02_r") _boneThumbR = tr;
                else if (n == "SOCKET_Slingshot_L") _socketSlingshot = tr;
                else if (n == "SOCKET_AmmoPouch_R") _socketAmmoPouch = tr;
                else if (n == "SK_Prop_Slingshot") _slingshotRoot = tr;
                else if (n == "ARM_Prop_Slingshot") _slingshotArmature = tr;
                else if (n == "SM_Prop_AmmoPouch") _ammoPouchRoot = tr;
                else if (n == "sling_root") _boneSlingRoot = tr;
                else if (n == "pouch") _boneSlingPouch = tr;
                else if (n == "band_l_01") _bandL[0] = tr;
                else if (n == "band_l_02") _bandL[1] = tr;
                else if (n == "band_l_03") _bandL[2] = tr;
                else if (n == "band_l_04") _bandL[3] = tr;
                else if (n == "band_r_01") _bandR[0] = tr;
                else if (n == "band_r_02") _bandR[1] = tr;
                else if (n == "band_r_03") _bandR[2] = tr;
                else if (n == "band_r_04") _bandR[3] = tr;
            }

            // Counter-rotate FBX -90 X inside Z-up sockets so Slingshot & AmmoPouch sit 100% flush in hand & hip!
            if (_slingshotRoot != null)
            {
                _slingshotRoot.localPosition = Vector3.zero;
                _slingshotRoot.localRotation = Quaternion.Euler(90f, 0f, 0f);
                _slingshotRoot.localScale = Vector3.one;
                var sAnim = _slingshotRoot.GetComponent<Animator>();
                if (sAnim != null)
                {
                    sAnim.enabled = false; // Disable corrupted Spline-IK baked FBX clips; driven by real-time 2-hand physics!
                }
            }
            if (_ammoPouchRoot != null)
            {
                _ammoPouchRoot.localPosition = Vector3.zero;
                _ammoPouchRoot.localRotation = Quaternion.Euler(90f, 0f, 0f);
                _ammoPouchRoot.localScale = Vector3.one;
            }

            // Capture exact bind-pose slingshot geometry in sling_root local space ONCE before driving physics
            if (!_slingPoseCaptured && _boneSlingRoot != null && _boneSlingPouch != null && _bandL[0] != null && _bandR[0] != null)
            {
                _slingPoseCaptured = true;
                _forkTipL = _bandL[0].localPosition;
                _forkTipR = _bandR[0].localPosition;
                _pouchRestLocal = _boneSlingPouch.localPosition;
                _pouchRestRot = _boneSlingPouch.localRotation;
                _pouchCurLocal = _pouchRestLocal;
                _pouchVelLocal = Vector3.zero;

                if (_bandL[1] != null) _segRestLenL = Mathf.Max(0.005f, Vector3.Distance(_bandL[0].localPosition, _bandL[1].localPosition));
                if (_bandR[1] != null) _segRestLenR = Mathf.Max(0.005f, Vector3.Distance(_bandR[0].localPosition, _bandR[1].localPosition));

                for (int i = 0; i < 4; i++)
                {
                    if (_bandL[i] != null)
                    {
                        _bandLRestRot[i] = _bandL[i].localRotation;
                        Vector3 nxt = (i < 3 && _bandL[i + 1] != null) ? _bandL[i + 1].localPosition : _pouchRestLocal;
                        Vector3 d = nxt - _bandL[i].localPosition;
                        _bandLRestDir[i] = d.sqrMagnitude > 1e-6f ? d.normalized : Vector3.down;
                    }
                    if (_bandR[i] != null)
                    {
                        _bandRRestRot[i] = _bandR[i].localRotation;
                        Vector3 nxt = (i < 3 && _bandR[i + 1] != null) ? _bandR[i + 1].localPosition : _pouchRestLocal;
                        Vector3 d = nxt - _bandR[i].localPosition;
                        _bandRRestDir[i] = d.sqrMagnitude > 1e-6f ? d.normalized : Vector3.down;
                    }
                }
            }
        }

        public void RefreshCustomSkills()
        {
            customSkills = GetComponent<IYoungstarSkillController>();
        }

        public bool IsMobileMode()
        {
            return mobileControls != null && mobileControls.IsActive;
        }

        public float GetCameraYaw() => _yaw;
        public float GetCameraPitch() => _pitch;

        public void SyncCameraAngles(float yaw, float pitch)
        {
            _yaw = yaw;
            _yawInitialized = true;
            _pitch = Mathf.Clamp(pitch, minPitch, maxPitch);
        }

        public void SetCursorLock(bool locked)
        {
            if (IsMobileMode())
            {
                Cursor.lockState = CursorLockMode.None;
                Cursor.visible = true;
                return;
            }
            Cursor.lockState = locked ? CursorLockMode.Locked : CursorLockMode.None;
            Cursor.visible = !locked;
        }

        public void NudgeFov(float delta)
        {
            normalFov = Mathf.Clamp(normalFov + delta, 48f, 88f);
            aimFov = Mathf.Clamp(normalFov - 14f, 38f, 70f);
        }

        public void TeleportTo(Vector3 pos, float yawDeg)
        {
            if (_cc != null) _cc.enabled = false;
            transform.position = pos;
            transform.rotation = Quaternion.Euler(0f, yawDeg, 0f);
            _yaw = yawDeg;
            _yawInitialized = true;
            _verticalVelocity = 0f;
            _externalImpulseVel = Vector3.zero;
            _desktopCrouchToggled = false;
            IsCrouching = false;
            IsSliding = false;
            IsKnockedOut = false;
            IsInWater = false;
            WaterDepth = 0f;
            _wasInWater = false;
            _upperBodyWeight = 0f;
            _keepUpperBodyUntil = 0f;
            if (animator != null && animator.layerCount > 1) animator.SetLayerWeight(1, 0f);
            _prevRootWorldPos = pos;
            if (_cc != null) _cc.enabled = true;
        }

        /// <summary>
        /// Applies a smooth decaying external impulse (e.g., C06_Paeng playful Raze-style Tumbang Preso self-hop!).
        /// </summary>
        public void ApplyExternalImpulse(Vector3 horizontalVelocity, float verticalSpeed)
        {
            Vector3 addH = new Vector3(horizontalVelocity.x, 0f, horizontalVelocity.z);
            _externalImpulseVel += addH;
            if (_externalImpulseVel.magnitude > 14f)
                _externalImpulseVel = _externalImpulseVel.normalized * 14f;
            if (verticalSpeed > 0.05f)
            {
                bool wasGrounded = _cc != null && _cc.isGrounded;
                _verticalVelocity = Mathf.Max(_verticalVelocity, verticalSpeed);
                if (wasGrounded)
                    TriggerAnimator(HashJump);
            }
        }

        public void HealPlayer(float amount)
        {
            if (IsMatchKnockedOut || amount <= 0f) return;
            CurrentHp = Mathf.Clamp(CurrentHp + amount, 0f, maxHp);
        }

        public void ResetCombatStateForMatch(Vector3 spawnPos, float yawDeg)
        {
            CurrentHp = maxHp;
            DisplayHpTrail = maxHp;
            CurrentPebbles = maxPebbles;
            IsMatchKnockedOut = false;
            IsKnockedOut = false;
            RespawnRemaining = 0f;
            DamageFlashAlpha = 0f;
            HitIndicatorAlpha = 0f;
            LastEliminatedByLabel = "";
            _lastDamagedAt = -99f;
            _invulnerableUntil = Time.time + 2.0f;
            CancelReload();
            AbortChargeWithoutFiring();
            if (customSkills != null) customSkills.CancelEquip(false);
            TeleportTo(spawnPos, yawDeg);
        }

        public void ApplyPlayerDamage(float dmg, Vector3 hitWorldPos, Vector3 attackerWorldPos, string attackerName, YoungstarHeroId attackerHero)
        {
            if (dmg <= 0f || !IsAlive || Time.time < _invulnerableUntil) return;
            if (KalyeahMatchManager.IsGameplayBlocked) return;
            if (nardaSkills != null && nardaSkills.IsDuelActive) return;

            CurrentHp = Mathf.Max(0f, CurrentHp - dmg);
            _lastDamagedAt = Time.time;
            LastHitAttackerPos = attackerWorldPos;
            DamageFlashAlpha = Mathf.Clamp01(DamageFlashAlpha + Mathf.Lerp(0.32f, 0.72f, dmg / 35f));
            HitIndicatorAlpha = 1.0f;
            _recoilPitchOffset -= Mathf.Clamp(dmg * 0.05f, 0.4f, 1.8f);

#if UNITY_ANDROID || UNITY_IOS
            if (Application.isMobilePlatform && Time.time >= _lastHapticAt + 0.22f && (dmg >= 14f || CurrentHp <= 0.01f))
            {
                _lastHapticAt = Time.time;
                Handheld.Vibrate();
            }
#endif

            if (CurrentHp <= 0.01f)
            {
                IsMatchKnockedOut = true;
                IsKnockedOut = true;
                RespawnRemaining = matchRespawnSeconds;
                LastEliminatedByLabel = string.IsNullOrEmpty(attackerName) ? "KEEPER BOT" : attackerName;
                _desktopCrouchToggled = false;
                IsCrouching = false;
                IsSliding = false;
                _keepUpperBodyUntil = 0f;
                CancelReload();
                AbortChargeWithoutFiring();
                if (customSkills != null) customSkills.CancelEquip(false);

                if (KalyeahMatchManager.Instance != null)
                    KalyeahMatchManager.Instance.NotifyPlayerEliminated(LastEliminatedByLabel, attackerHero);
            }
        }

        private void TickCombatHealthAndRespawn(float dt)
        {
            DisplayHpTrail = Mathf.MoveTowards(DisplayHpTrail, CurrentHp, dt * 42f);
            if (DamageFlashAlpha > 0f) DamageFlashAlpha = Mathf.MoveTowards(DamageFlashAlpha, 0f, dt * 1.9f);
            if (HitIndicatorAlpha > 0f) HitIndicatorAlpha = Mathf.MoveTowards(HitIndicatorAlpha, 0f, dt * 1.15f);

            if (IsMatchKnockedOut)
            {
                RespawnRemaining -= dt;
                if (RespawnRemaining <= 0f)
                {
                    Vector3 sp = transform.position;
                    float spYaw = _yaw;
                    if (KalyeahMatchManager.Instance != null)
                        KalyeahMatchManager.Instance.GetPlayerRespawnPose(out sp, out spYaw);
                    ResetCombatStateForMatch(sp, spYaw);
                }
                return;
            }

            if (CurrentHp < maxHp && Time.time >= _lastDamagedAt + regenDelaySeconds)
            {
                CurrentHp = Mathf.Min(maxHp, CurrentHp + regenHpPerSecond * dt);
            }
        }

        private void ApplyMobileAimAssist(ref Vector2 tLook, bool activeEngage, out bool autoFireReady)
        {
            AimAssistLocked = false;
            autoFireReady = false;
            if (!enableMobileAimAssist || _cam == null) return;

            Vector3 camPos = _cam.transform.position;
            Vector3 camFwd = _cam.transform.forward;
            BlendTargetBot bestBot = null;
            float bestAngle = 6.0f;
            Vector3 bestTargetPt = Vector3.zero;

            var bots = BlendTargetBot.AllActive;
            for (int i = 0; i < bots.Count; i++)
            {
                var b = bots[i];
                if (b == null || !b.IsAlive || b.IsInDuel || b.teamId == 0) continue;
                Vector3 pt = b.transform.position + Vector3.up * 0.58f;
                Vector3 toB = pt - camPos;
                float d = toB.magnitude;
                if (d < 1.2f || d > 28f) continue;
                Vector3 dir = toB / d;
                float ang = Vector3.Angle(camFwd, dir);
                if (ang > bestAngle) continue;

                // Clear line-of-sight check (never pull through BRANCH walls!)
                if (Physics.Raycast(camPos, dir, out RaycastHit losHit, d, (1 << 8) | (1 << 10) | (1 << 11), QueryTriggerInteraction.Ignore))
                {
                    if (losHit.collider != null && losHit.collider.GetComponentInParent<BlendTargetBot>() != b)
                        continue;
                }
                bestAngle = ang;
                bestBot = b;
                bestTargetPt = pt;
            }

            if (bestBot == null) return;

            AimAssistLocked = true;
            // Smooth CODM-style reticle friction when hovering over an enemy Youngstar!
            float slowFactor = Mathf.Lerp(0.70f, 0.90f, bestAngle / 6.0f);
            tLook *= slowFactor;

            // Gentle magnetic tracking while firing, aiming, or dragging near target
            if (activeEngage || tLook.sqrMagnitude > 0.002f)
            {
                Vector3 toT = (bestTargetPt - camPos).normalized;
                float desiredYaw = Mathf.Atan2(toT.x, toT.z) * Mathf.Rad2Deg;
                float desiredPitch = -Mathf.Asin(Mathf.Clamp(toT.y, -0.95f, 0.95f)) * Mathf.Rad2Deg;
                float pullStrength = activeEngage ? 24f : 11f;
                float maxStep = pullStrength * Time.deltaTime;
                _yaw += Mathf.Clamp(Mathf.DeltaAngle(_yaw, desiredYaw), -maxStep, maxStep);
                _pitch = Mathf.Clamp(_pitch + Mathf.Clamp(desiredPitch - _pitch, -maxStep * 0.7f, maxStep * 0.7f), minPitch, maxPitch);
            }

            if (bestAngle <= 2.8f)
                autoFireReady = true;
        }

        private void Update()
        {
            SlingshotProjectile.TickFxPool();
            CrosshairRecoilKick = Mathf.MoveTowards(CrosshairRecoilKick, 0f, Time.deltaTime * 4.2f);
            _recoilPitchOffset = Mathf.MoveTowards(_recoilPitchOffset, 0f, Time.deltaTime * 6.5f);

            if (_cachedHud == null) _cachedHud = FindFirstObjectByType<PlaytestSceneHUD>();
            if (_cachedMinimap == null) _cachedMinimap = FindFirstObjectByType<KalyeahValorantMinimap>();
            bool matchBlocked = KalyeahMatchManager.IsGameplayBlocked;
            bool uiBlocked = matchBlocked || (_cachedHud != null && _cachedHud.IsSettingsDrawerOpen) || (_cachedMinimap != null && _cachedMinimap.IsMegamapOpen);

            bool mobileMode = IsMobileMode();
            if (!mobileMode && !uiBlocked)
            {
                HandleCursorToggle();
                HandleLiveCameraAdjust();
            }

            if (uiBlocked)
            {
                if (!matchBlocked) TickCombatHealthAndRespawn(Time.deltaTime);
                UpdateAnimator(0f, _cc.isGrounded, false, false, false, false, IsKnockedOut);
                return;
            }

            TickCombatHealthAndRespawn(Time.deltaTime);

            ReadDesktopInput(out Vector2 move, out Vector2 look, out bool shiftHeld, out bool shiftDown, out bool shiftUp,
                out bool jumpPressed, out bool aimHeld, out bool desktopFireHeld,
                out bool emotePressed, out bool crouchPressed, out bool reloadPressed,
                out bool knockoutPressed, out int placeholderSkillPressed);
            if (_autoTestMoveActive) move = _autoTestMove;

            // Hybrid Hold + Click/Tap-to-Toggle Shift Sprint
            if (shiftDown)
            {
                _shiftDownTime = Time.time;
                if (_sprintToggled)
                {
                    _sprintToggled = false;
                    _shiftWasToggleOff = true;
                }
                else
                {
                    _sprintToggled = true;
                    _shiftWasToggleOff = false;
                    _desktopCrouchToggled = false;
                    _combatReadyUntil = 0f;
                }
            }
            if (shiftUp)
            {
                float heldSec = Time.time - _shiftDownTime;
                if (!_shiftWasToggleOff && heldSec >= 0.24f)
                    _sprintToggled = false;
            }
            if (shiftHeld)
            {
                _desktopCrouchToggled = false;
                _combatReadyUntil = 0f;
            }
            if (move.sqrMagnitude < 0.01f || aimHeld)
                _sprintToggled = false;
            bool sprint = shiftHeld || _sprintToggled;

            if (placeholderSkillPressed > 0)
            {
                if (nardaSkills != null)
                {
                    AbortChargeWithoutFiring();
                    CancelReload();
                    nardaSkills.TriggerSkillSlot(placeholderSkillPressed);
                }
                else if (kardingSkills != null)
                {
                    AbortChargeWithoutFiring();
                    CancelReload();
                    kardingSkills.TriggerSkillSlot(placeholderSkillPressed);
                }
                else if (jumongSkills != null)
                {
                    AbortChargeWithoutFiring();
                    CancelReload();
                    jumongSkills.TriggerSkillSlot(placeholderSkillPressed);
                }
                else if (customSkills != null)
                {
                    AbortChargeWithoutFiring();
                    CancelReload();
                    customSkills.TriggerSkillSlot(placeholderSkillPressed);
                }
                else if (KalyeahVisualStyleSwitcher.Instance != null)
                {
                    string keyName = placeholderSkillPressed == 1 ? "Z (SKILL 1)" : (placeholderSkillPressed == 2 ? "C (SKILL 2)" : "X (ULTIMATE)");
                    KalyeahVisualStyleSwitcher.Instance.ShowToast($"{YoungstarRoster.Get(heroId).shortName} · {keyName} SLOT — NO SKILL ICONS YET", 1.8f);
                }
            }

            if (knockoutPressed)
            {
                IsKnockedOut = !IsKnockedOut;
                if (IsKnockedOut)
                {
                    _desktopCrouchToggled = false;
                    IsCrouching = false;
                    IsSliding = false;
                    _keepUpperBodyUntil = 0f;
                    CancelReload();
                    AbortChargeWithoutFiring();
                    if (customSkills != null) customSkills.CancelEquip(false);
                }
            }

            bool cursorWasLocked = Cursor.lockState == CursorLockMode.Locked;
            bool fireHeld = false;

            if (mobileMode && mobileControls != null)
            {
                move = mobileControls.MoveInput;
                sprint = mobileControls.SprintHeld;
                Vector2 tLook = mobileControls.LookDelta;
                ApplyMobileAimAssist(ref tLook, mobileControls.FireHeld || mobileControls.AimToggled, out bool autoFireNow);
                _yaw += tLook.x;
                _pitch = Mathf.Clamp(_pitch - tLook.y, minPitch, maxPitch);

                if (mobileControls.ConsumeGroundJump()) jumpPressed = true;
                if (mobileControls.ConsumeEmote()) emotePressed = true;
                if (mobileControls.ConsumeReload()) reloadPressed = true;
                if (mobileControls.ConsumeCrouchOrSlide()) crouchPressed = true;
                if (mobileControls.ConsumePlaceholderSkill(out int mobSk))
                {
                    if (nardaSkills != null)
                    {
                        AbortChargeWithoutFiring();
                        CancelReload();
                        nardaSkills.TriggerSkillSlot(mobSk);
                    }
                    else if (kardingSkills != null)
                    {
                        AbortChargeWithoutFiring();
                        CancelReload();
                        kardingSkills.TriggerSkillSlot(mobSk);
                    }
                    else if (jumongSkills != null)
                    {
                        AbortChargeWithoutFiring();
                        CancelReload();
                        jumongSkills.TriggerSkillSlot(mobSk);
                    }
                    else if (customSkills != null)
                    {
                        AbortChargeWithoutFiring();
                        CancelReload();
                        customSkills.TriggerSkillSlot(mobSk);
                    }
                    else if (KalyeahVisualStyleSwitcher.Instance != null)
                    {
                        string keyName = mobSk == 1 ? "SKILL 1" : (mobSk == 2 ? "SKILL 2" : "ULTIMATE");
                        KalyeahVisualStyleSwitcher.Instance.ShowToast($"{YoungstarRoster.Get(heroId).shortName} · {keyName} — NO SKILL ICONS YET", 1.8f);
                    }
                }
                if (mobileControls.AimToggled) aimHeld = true;
                fireHeld = mobileControls.FireHeld;
                bool noSkillEq = (nardaSkills == null || (!nardaSkills.IsSkillEquipped && !nardaSkills.IsFullBodyActionLocked)) &&
                                 (kardingSkills == null || (!kardingSkills.IsSkillEquipped && !kardingSkills.IsFullBodyActionLocked)) &&
                                 (jumongSkills == null || (!jumongSkills.IsSkillEquipped && !jumongSkills.IsFullBodyActionLocked)) &&
                                 (customSkills == null || (!customSkills.IsSkillEquipped && !customSkills.IsFullBodyActionLocked));
                if (!fireHeld && mobileAutoFire && autoFireNow && noSkillEq && Time.time >= _nextAutoFireAt && CurrentPebbles > 0 && !IsReloading)
                {
                    _nextAutoFireAt = Time.time + fireCooldown + 0.08f;
                    ReleaseSlingshotShot(0.25f);
                }
            }
            else
            {
                if (Cursor.lockState == CursorLockMode.Locked)
                {
                    _yaw += look.x * mouseSensitivity;
                    _pitch = Mathf.Clamp(_pitch - look.y * mouseSensitivity, minPitch, maxPitch);
                    fireHeld = cursorWasLocked && desktopFireHeld;
                }
            }
            if (_autoTestMoveActive)
            {
                move = _autoTestMove;
                sprint = _autoTestSprint;
                aimHeld = _autoTestAim;
                fireHeld = _autoTestFire;
            }

            if (IsKnockedOut)
            {
                if (!IsMatchKnockedOut && (jumpPressed || move.sqrMagnitude > 0.25f)) IsKnockedOut = false;
                else
                {
                    if (_cc.isGrounded && _verticalVelocity < 0f) _verticalVelocity = -2.2f;
                    _verticalVelocity += gravity * Time.deltaTime;
                    _cc.Move(Vector3.up * (_verticalVelocity * Time.deltaTime));
                    UpdateAnimator(0f, _cc.isGrounded, false, false, false, false, true);
                    return;
                }
            }

            bool grounded = _cc.isGrounded;
            if (grounded && _verticalVelocity < 0f) _verticalVelocity = -2.2f;

            // Live Water Physics Query (Estero Canal, Plaza '94 Fountain, Panaderia Poso!)
            BlendWaterZone activeWater;
            float subDepth;
            IsInWater = BlendWaterZone.QueryWaterAt(transform.position, out activeWater, out subDepth);
            WaterDepth = subDepth;
            if (IsInWater && !_wasInWater && activeWater != null)
            {
                float entryImpact = Mathf.Clamp01(Mathf.Max(0.42f, Mathf.Abs(_verticalVelocity) * 0.13f + _smoothSpeed * 0.11f));
                if (_verticalVelocity < -2.2f) _verticalVelocity *= 0.45f; // Water buoyancy cushions fall entry!
                activeWater.TriggerPlayerSplash(transform.position, entryImpact, true);
                if (IsSliding && _slideTimer > 0.18f) _slideTimer = 0.18f; // Hydroplane spray then settle to wade!
                _nextWaterStepAt = Time.time + 0.28f;
                _nextIdleRippleAt = Time.time + 1.4f;
            }
            _wasInWater = IsInWater;

            // Camera-relative planar move direction
            Quaternion camYawRot = Quaternion.Euler(0f, _yaw, 0f);
            Vector3 camForward = camYawRot * Vector3.forward;
            Vector3 camRight = camYawRot * Vector3.right;
            Vector3 moveDir = camForward * move.y + camRight * move.x;
            float moveMag = Mathf.Clamp01(moveDir.magnitude);
            if (moveMag > 0.001f) moveDir /= moveDir.magnitude;

            bool customLockedOrSuppressed = customSkills != null && (customSkills.IsFullBodyActionLocked || customSkills.SuppressesGravityAndCC);

            // Crouch vs Tactical Slide!
            if (crouchPressed && !customLockedOrSuppressed)
            {
                if (grounded && !IsSliding && sprint && moveMag > 0.35f && Time.time >= _nextSlideTime && !IsReloading)
                {
                    IsSliding = true;
                    _slideTimer = slideDuration;
                    _nextSlideTime = Time.time + slideDuration + slideCooldown;
                    _slideDir = moveDir;
                    _desktopCrouchToggled = false;
                    if (mobileControls != null) mobileControls.ClearCrouchToggle();
                    IsCrouching = false;
                    _keepUpperBodyUntil = 0f;
                    CancelReload();
                    AbortChargeWithoutFiring();
                }
                else if (IsSliding)
                {
                    IsSliding = false;
                }
                else
                {
                    _desktopCrouchToggled = !_desktopCrouchToggled;
                }
            }
            IsCrouching = !IsSliding && (mobileMode ? (mobileControls != null && mobileControls.CrouchToggled) : _desktopCrouchToggled);

            // Jump OR SlideJump!
            bool pikoBahayBoost = nardaSkills != null && nardaSkills.IsNardaBahayBoostActive;
            float customJumpMul = customSkills != null ? Mathf.Clamp(customSkills.JumpHeightMultiplier, 0.25f, 3.0f) : 1.0f;
            if (jumpPressed && grounded && !customLockedOrSuppressed)
            {
                if (IsReloading) CancelReload();
                if (IsSliding)
                {
                    IsSliding = false;
                    float effSlideJumpH = (pikoBahayBoost ? slideJumpHeight * 1.18f : slideJumpHeight) * customJumpMul;
                    _verticalVelocity = Mathf.Sqrt(effSlideJumpH * -2f * gravity);
                    TriggerAnimator(HashSlideJump);
                }
                else
                {
                    _desktopCrouchToggled = false;
                    if (mobileControls != null) mobileControls.ClearCrouchToggle();
                    IsCrouching = false;
                    float effJumpH = (IsInWater && activeWater != null) ? jumpHeight * activeWater.jumpMultiplier : jumpHeight;
                    if (pikoBahayBoost) effJumpH *= 1.18f;
                    effJumpH *= customJumpMul;
                    _verticalVelocity = Mathf.Sqrt(effJumpH * -2f * gravity);
                    if (IsInWater && activeWater != null)
                        activeWater.TriggerPlayerSplash(transform.position, 0.72f, true);
                    TriggerAnimator(HashJump);
                }
            }
            if (customSkills != null && customSkills.SuppressesGravityAndCC)
                _verticalVelocity = 0f;
            else
                _verticalVelocity += gravity * Time.deltaTime;

            // Reload Logic (full 2.00s synced 90-frame Reload animation; yield [R] while a skill is equipped so e.g. Paeng can rotate Bahay wall!)
            bool anySkillEquippedEarly = (nardaSkills != null && nardaSkills.IsSkillEquipped) ||
                                         (kardingSkills != null && kardingSkills.IsSkillEquipped) ||
                                         (jumongSkills != null && jumongSkills.IsSkillEquipped) ||
                                         (customSkills != null && customSkills.IsSkillEquipped);
            if (!IsReloading && CurrentPebbles <= 0 && _autoReloadAt > 0f && Time.time >= _autoReloadAt && grounded && !IsSliding && !anySkillEquippedEarly)
                TryStartReload();
            if (reloadPressed && grounded && !IsSliding && !anySkillEquippedEarly)
                TryStartReload();
            TickReload();

            // When a hero is in a full-body skill lock (Narda Blink/Duel, Karding Beetle POV/Ult, Jumong Sack Dash/Leapfrog Ult, OR shared custom skill lock), yield locomotion/animator cleanly!
            bool nardaLocked = nardaSkills != null && nardaSkills.IsFullBodyActionLocked;
            bool kardingLocked = kardingSkills != null && kardingSkills.IsFullBodyActionLocked;
            bool jumongLocked = jumongSkills != null && jumongSkills.IsFullBodyActionLocked;
            bool customLocked = customSkills != null && customSkills.IsFullBodyActionLocked;
            if (nardaLocked || kardingLocked || jumongLocked || customLocked)
            {
                bool lockedFireDown = fireHeld && !_wasFireHeld;
                _wasFireHeld = fireHeld;
                AbortChargeWithoutFiring();

                // Forward LMB (Pollen Tag Dart) & RMB / Mobile Recall directly while Karding is piloting his Salagubang!
                if (kardingLocked && kardingSkills.IsBeetlePiloting)
                {
                    bool lockedRmbDown = false;
#if ENABLE_INPUT_SYSTEM
                    if (Mouse.current != null && Mouse.current.rightButton.wasPressedThisFrame) lockedRmbDown = true;
#elif ENABLE_LEGACY_INPUT_MANAGER
                    if (Input.GetMouseButtonDown(1)) lockedRmbDown = true;
#endif
                    bool lockedMobSec = mobileMode && mobileControls != null && mobileControls.ConsumeSkillSecondary();
                    if (lockedFireDown && (mobileMode || Cursor.lockState == CursorLockMode.Locked))
                        kardingSkills.FireEquippedSkillPrimary();
                    else if (lockedMobSec || (lockedRmbDown && !mobileMode && Cursor.lockState == CursorLockMode.Locked))
                        kardingSkills.FireEquippedSkillSecondary();
                }

                // Forward LMB directly while Jumong is hovering in Leapfrog Slam Air-Aim!
                if (jumongLocked && jumongSkills.IsUltAiming && lockedFireDown && (mobileMode || Cursor.lockState == CursorLockMode.Locked))
                {
                    jumongSkills.FireEquippedSkillPrimary();
                }

                // Forward LMB / RMB / Mobile Fire & Secondary directly for custom full-body locked skills (e.g. Inggo Kite Soar aerial shots, steerable skills!)
                if (customLocked)
                {
                    bool lockedRmbDown = false;
#if ENABLE_INPUT_SYSTEM
                    if (Mouse.current != null && Mouse.current.rightButton.wasPressedThisFrame) lockedRmbDown = true;
#elif ENABLE_LEGACY_INPUT_MANAGER
                    if (Input.GetMouseButtonDown(1)) lockedRmbDown = true;
#endif
                    bool lockedMobSec = mobileMode && mobileControls != null && mobileControls.ConsumeSkillSecondary();
                    if (lockedFireDown && (mobileMode || Cursor.lockState == CursorLockMode.Locked))
                        customSkills.FireEquippedSkillPrimary();
                    else if (lockedMobSec || (lockedRmbDown && !mobileMode && Cursor.lockState == CursorLockMode.Locked))
                        customSkills.FireEquippedSkillSecondary();
                }

                if ((nardaLocked && nardaSkills.IsDuelActive) ||
                    (jumongLocked && (jumongSkills.IsUltActive || jumongSkills.IsSackDashing)) ||
                    (customLocked && customSkills.SuppressesGravityAndCC))
                {
                    _verticalVelocity = 0f;
                }
                else
                {
                    if (_cc.isGrounded && _verticalVelocity < 0f) _verticalVelocity = -2.2f;
                    _verticalVelocity += gravity * Time.deltaTime;
                    _cc.Move(Vector3.up * (_verticalVelocity * Time.deltaTime));
                }
                return;
            }

            // Hybrid Quick-Tap + Hold-Charge Tirador Combat (or Equipped Skill Primary/Secondary Cast!)
            bool fireDown = fireHeld && !_wasFireHeld;
            bool fireUp = !fireHeld && _wasFireHeld;
            _wasFireHeld = fireHeld;

            bool nardaEquipped = nardaSkills != null && nardaSkills.IsSkillEquipped;
            bool kardingEquipped = kardingSkills != null && kardingSkills.IsSkillEquipped;
            bool jumongEquipped = jumongSkills != null && jumongSkills.IsSkillEquipped;
            bool customEquipped = customSkills != null && customSkills.IsSkillEquipped;
            bool skillEquipped = nardaEquipped || kardingEquipped || jumongEquipped || customEquipped;
            bool mobileSecondaryDown = mobileMode && mobileControls != null && mobileControls.ConsumeSkillSecondary();
            if (skillEquipped)
            {
                bool rmbDown = false;
#if ENABLE_INPUT_SYSTEM
                if (Mouse.current != null && Mouse.current.rightButton.wasPressedThisFrame) rmbDown = true;
#elif ENABLE_LEGACY_INPUT_MANAGER
                if (Input.GetMouseButtonDown(1)) rmbDown = true;
#endif
                if (fireDown && (mobileMode || Cursor.lockState == CursorLockMode.Locked))
                {
                    if (nardaEquipped) nardaSkills.FireEquippedSkillPrimary();
                    else if (kardingEquipped) kardingSkills.FireEquippedSkillPrimary();
                    else if (jumongEquipped) jumongSkills.FireEquippedSkillPrimary();
                    else if (customEquipped) customSkills.FireEquippedSkillPrimary();
                }
                else if (mobileSecondaryDown || (rmbDown && !mobileMode && Cursor.lockState == CursorLockMode.Locked))
                {
                    if (nardaEquipped) nardaSkills.FireEquippedSkillSecondary();
                    else if (kardingEquipped) kardingSkills.FireEquippedSkillSecondary();
                    else if (jumongEquipped) jumongSkills.FireEquippedSkillSecondary();
                    else if (customEquipped) customSkills.FireEquippedSkillSecondary();
                }
                IsCharging = false;
                DrawCharge = 0f;
            }

            bool canOperateTirador = !skillEquipped && !IsSliding && (mobileMode || Cursor.lockState == CursorLockMode.Locked);
            if (canOperateTirador)
            {
                if (fireDown)
                {
                    if (CurrentPebbles <= 0)
                    {
                        if (!IsReloading && grounded) TryStartReload();
                    }
                    else
                    {
                        if (kardingSkills != null && kardingSkills.IsHideSkillActive)
                            kardingSkills.NotifyShotFired();
                        if (IsReloading) CancelReload();
                        if (Time.time >= _nextFireTime)
                        {
                            IsCharging = true;
                            _chargeStartTime = Time.time;
                            DrawCharge = 0.001f;
                            _lastDrawTickStep = 0;
                            _combatReadyUntil = Time.time + 1.8f;
                        }
                    }
                }

                if (IsCharging && fireHeld)
                {
                    float heldSec = Time.time - _chargeStartTime;
                    DrawCharge = Mathf.Clamp(heldSec / Mathf.Max(0.15f, fullChargeDuration), 0.001f, 0.999f);
                    _combatReadyUntil = Time.time + 1.4f;

                    int step = DrawCharge >= 0.96f ? 4 : (DrawCharge >= 0.72f ? 3 : (DrawCharge >= 0.44f ? 2 : (DrawCharge >= 0.18f ? 1 : 0)));
                    if (step > _lastDrawTickStep)
                    {
                        _lastDrawTickStep = step;
                        if (step == 4) TiradorAudioSynth.PlayDrawReady(_tiradorAudio);
                        else TiradorAudioSynth.PlayDrawTick(_tiradorAudio, DrawCharge);
                    }
                }

                if (IsCharging && (fireUp || !fireHeld))
                {
                    float heldSec = Time.time - _chargeStartTime;
                    float effectiveCharge = (heldSec < quickTapThreshold)
                        ? 0f
                        : Mathf.Clamp01((heldSec - quickTapThreshold * 0.65f) / Mathf.Max(0.12f, fullChargeDuration - quickTapThreshold * 0.65f));
                    IsCharging = false;
                    DrawCharge = 0f;
                    ReleaseSlingshotShot(effectiveCharge);
                }
            }
            else if (IsCharging)
            {
                AbortChargeWithoutFiring();
            }

            IsAiming = !skillEquipped && aimHeld && !IsReloading && !IsSliding;

            // Smooth capsule & camera height for Slide / Crouch / Reload (matches ~0.58m crouched head height)
            float targetCapH = IsSliding ? 0.58f : (IsCrouching ? 0.72f : 1.00f);
            _cc.height = Mathf.Lerp(_cc.height, targetCapH, Time.deltaTime * 14f);
            _cc.center = new Vector3(0f, _cc.height * 0.5f, 0f);
            float targetPivot = IsSliding ? pivotHeight * 0.56f : (IsCrouching ? pivotHeight * 0.72f : pivotHeight);
            _currentPivotHeight = Mathf.Lerp(_currentPivotHeight, targetPivot, Time.deltaTime * 12f);

            // Compute Horizontal Velocity
            Vector3 horizVel;
            float animSpeedTarget = 0f;
            if (IsSliding)
            {
                _slideTimer -= Time.deltaTime;
                float t01 = 1f - Mathf.Clamp01(_slideTimer / Mathf.Max(0.1f, slideDuration));
                float spd = Mathf.Lerp(slideInitialSpeed, slideEndSpeed, t01);
                horizVel = _slideDir * spd;
                animSpeedTarget = spd;
                if (_slideDir.sqrMagnitude > 0.01f)
                    transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(_slideDir, Vector3.up), Time.deltaTime * 16f);
                if (_slideTimer <= 0f || !grounded) IsSliding = false;
            }
            else
            {
                bool combatFaceCam = IsAiming || IsCharging || skillEquipped || (!sprint && Time.time < _combatReadyUntil);
                float targetSpeed = 0f;
                if (moveMag > 0.05f)
                {
                    float maxSpd = IsReloading
                                 ? (IsCrouching ? crouchSpeed * 0.92f : (sprint ? runSpeed * 0.82f : walkSpeed * 0.88f))
                                 : (IsCrouching ? crouchSpeed
                                 : (IsCharging
                                     ? (sprint && !IsAiming ? runSpeed * 0.80f : Mathf.Lerp(aimWalkSpeed, aimWalkSpeed * 0.88f, DrawCharge))
                                     : (IsAiming
                                         ? aimWalkSpeed
                                         : (sprint ? runSpeed : (combatFaceCam && !skillEquipped ? aimWalkSpeed : walkSpeed)))));
                    targetSpeed = maxSpd * Mathf.Lerp(0.45f, 1.0f, moveMag);
                }

                if (combatFaceCam)
                {
                    Quaternion targetRot = Quaternion.Euler(0f, _yaw, 0f);
                    transform.rotation = Quaternion.Slerp(transform.rotation, targetRot, Time.deltaTime * turnSmoothSpeed * 1.6f);
                }
                else if (moveMag > 0.05f)
                {
                    Quaternion targetRot = Quaternion.LookRotation(moveDir, Vector3.up);
                    transform.rotation = Quaternion.Slerp(transform.rotation, targetRot, Time.deltaTime * turnSmoothSpeed);
                }
                horizVel = moveDir * targetSpeed;
                animSpeedTarget = targetSpeed;
                if (pikoBahayBoost)
                {
                    horizVel *= 1.28f;
                    animSpeedTarget *= 1.28f;
                }
                if (customSkills != null)
                {
                    float customSpdMul = Mathf.Clamp(customSkills.MoveSpeedMultiplier, 0.1f, 3.0f);
                    if (Mathf.Abs(customSpdMul - 1.0f) > 0.001f)
                    {
                        horizVel *= customSpdMul;
                        animSpeedTarget *= customSpdMul;
                    }
                }
            }

            if (_externalImpulseVel.sqrMagnitude > 0.0001f)
            {
                horizVel += _externalImpulseVel;
                float decay = grounded ? 6.5f : 2.0f;
                _externalImpulseVel = Vector3.MoveTowards(
                    _externalImpulseVel,
                    Vector3.zero,
                    decay * Time.deltaTime * Mathf.Max(3.2f, _externalImpulseVel.magnitude));
                if (_externalImpulseVel.sqrMagnitude < 0.01f)
                    _externalImpulseVel = Vector3.zero;
            }

            // Apply Water Wading Drag, Gentle Estero Current & Footstep Splash/Ripple Feedback!
            if (IsInWater && activeWater != null)
            {
                float dragMult = activeWater.ComputeMoveMultiplier(WaterDepth);
                horizVel *= dragMult;
                animSpeedTarget *= dragMult;
                if (grounded)
                    horizVel += activeWater.flowVelocity;

                float planarSpd = horizVel.magnitude;
                if (planarSpd > 0.35f)
                {
                    if (Time.time >= _nextWaterStepAt)
                    {
                        float spd01 = Mathf.Clamp01(planarSpd / 4.8f);
                        activeWater.TriggerPlayerSplash(transform.position, Mathf.Lerp(0.32f, 0.85f, spd01), IsSliding);
                        _nextWaterStepAt = Time.time + Mathf.Lerp(0.38f, 0.21f, spd01);
                    }
                }
                else if (Time.time >= _nextIdleRippleAt)
                {
                    activeWater.TriggerPlayerSplash(transform.position, 0.22f, false);
                    _nextIdleRippleAt = Time.time + 1.75f;
                }
            }

            IsSprinting = !IsSliding && moveMag > 0.08f && sprint && !IsCrouching && !IsAiming;
            bool waterNoise = IsInWater && horizVel.sqrMagnitude > 0.12f;
            IsMakingFootstepNoise = (grounded && (IsSprinting || IsSliding || waterNoise)) || !grounded || Time.time < (_combatReadyUntil - 1.3f);

            if (customSkills != null && customSkills.SuppressesGravityAndCC)
            {
                _verticalVelocity = 0f;
            }
            else
            {
                _cc.Move((horizVel + Vector3.up * _verticalVelocity) * Time.deltaTime);
            }

            // Emote [H] (plays Dance_DinorobongTubo on C08_Karding!)
            if (emotePressed && grounded && !IsReloading && !IsCharging && !IsSliding)
            {
                _emoteUntil = Time.time + 4.5f;
                TriggerAnimator(HashEmote);
            }
            if (moveMag > 0.35f && Time.time < _emoteUntil) _emoteUntil = 0f;

            _smoothSpeed = Mathf.Lerp(_smoothSpeed, animSpeedTarget, Time.deltaTime * 16f);
            if (IsSprinting && _smoothSpeed < 4.35f) _smoothSpeed = 4.35f;

            // Compute character-local (MoveX, MoveY) for True 8-Way Directional Aim & Crouch Strafing!
            float targetMoveX = 0f;
            float targetMoveY = 0f;
            if (!IsSliding && moveMag > 0.05f)
            {
                targetMoveX = Vector3.Dot(moveDir, transform.right) * moveMag;
                targetMoveY = Vector3.Dot(moveDir, transform.forward) * moveMag;
            }
            _smoothMoveX = Mathf.Lerp(_smoothMoveX, targetMoveX, Time.deltaTime * 14f);
            _smoothMoveY = Mathf.Lerp(_smoothMoveY, targetMoveY, Time.deltaTime * 14f);

            UpdateAnimator(_smoothSpeed, grounded, IsCrouching, IsSliding, IsCharging, IsReloading, false);
        }

        private void AbortChargeWithoutFiring()
        {
            if (!IsCharging) return;
            IsCharging = false;
            DrawCharge = 0f;
            _keepUpperBodyUntil = 0f;
            TriggerAnimator(HashCancelCharge);
        }

        private void TryStartReload()
        {
            if (IsReloading || CurrentPebbles >= maxPebbles) return;
            IsReloading = true;
            _reloadElapsed = 0f;
            ReloadProgress01 = 0f;
            _reloadScoopPlayed = false;
            _reloadLoadPlayed = false;
            _autoReloadAt = 0f;
            AbortChargeWithoutFiring();
        }

        private void CancelReload()
        {
            if (!IsReloading) return;
            IsReloading = false;
            ReloadProgress01 = 0f;
        }

        private void TickReload()
        {
            if (!IsReloading) return;
            _reloadElapsed += Time.deltaTime;
            ReloadProgress01 = Mathf.Clamp01(_reloadElapsed / Mathf.Max(0.4f, reloadDuration));

            // Frame 38 (42%): Right hand scoops stones from AmmoPouch on right hip!
            if (!_reloadScoopPlayed && ReloadProgress01 >= 0.42f)
            {
                _reloadScoopPlayed = true;
                TiradorAudioSynth.PlayStoneScoop(_tiradorAudio);
            }
            // Frame 70 (76%): Right hand brings stone directly to left-hand slingshot pouch & seats it!
            if (!_reloadLoadPlayed && ReloadProgress01 >= 0.76f)
            {
                _reloadLoadPlayed = true;
                CurrentPebbles = maxPebbles;
                TiradorAudioSynth.PlayPouchLoad(_tiradorAudio);
                // Subtle tactile elastic seating bounce on pouch
                _pouchVelLocal += new Vector3(0f, 0.35f, -0.15f);
            }
            if (ReloadProgress01 >= 1.0f)
            {
                CurrentPebbles = maxPebbles;
                IsReloading = false;
                ReloadProgress01 = 0f;
            }
        }

        private void UpdateAnimator(float speed, bool grounded, bool crouching, bool sliding, bool charging, bool reloading, bool knockout)
        {
            if (animator == null || !animator.isActiveAndEnabled || animator.runtimeAnimatorController == null) return;
            animator.SetFloat(HashSpeed, speed);
            animator.SetFloat(HashMoveX, _smoothMoveX);
            animator.SetFloat(HashMoveY, _smoothMoveY);
            animator.SetBool(HashIsGrounded, grounded);
            animator.SetBool(HashIsCrouching, crouching);
            animator.SetBool(HashIsCombatReady, IsCombatReady);
            animator.SetBool(HashIsSliding, sliding);
            animator.SetBool(HashIsCharging, charging);
            animator.SetBool(HashIsReloading, reloading);
            animator.SetBool(HashIsKnockout, knockout);

            // Layer 1 (UpperBody_Overlay): engages during mid-air jump-shooting OR while MOVING/CROUCHING with a Narda skill!
            // When standing still with a skill, Base Layer 0 plays Narda's 100% FULL-BODY Blender stance/lunge (hips, legs, skirt)!
            if (animator.layerCount > 1)
            {
                bool movingOrAirOrCrouch = speed >= 0.18f || !grounded || crouching;
                bool wantNardaUpper = nardaSkills != null && nardaSkills.WantsUpperBodySkillLayer && movingOrAirOrCrouch && !sliding && !knockout;
                bool wantKardingUpper = kardingSkills != null && kardingSkills.WantsUpperBodySkillLayer && !sliding && !knockout;
                bool wantJumongUpper = jumongSkills != null && jumongSkills.WantsUpperBodySkillLayer && movingOrAirOrCrouch && !sliding && !knockout;
                bool wantCustomUpper = customSkills != null && customSkills.WantsUpperBodySkillLayer && !sliding && !knockout;
                bool wantSkillUpper = wantNardaUpper || wantKardingUpper || wantJumongUpper || wantCustomUpper;
                bool wantAirUpper = !grounded && !sliding && !knockout && (charging || Time.time < _keepUpperBodyUntil);
                bool wantUpper = wantSkillUpper || wantAirUpper;
                float rate = wantSkillUpper ? 24f : ((grounded || sliding || knockout) ? 24f : (wantAirUpper ? 20f : 12f));
                _upperBodyWeight = Mathf.MoveTowards(_upperBodyWeight, wantUpper ? 1f : 0f, Time.deltaTime * rate);
                animator.SetLayerWeight(1, _upperBodyWeight);
            }
        }

        private void TriggerAnimator(int triggerHash)
        {
            if (animator != null && animator.isActiveAndEnabled && animator.runtimeAnimatorController != null)
                animator.SetTrigger(triggerHash);
        }

        private void LateUpdate()
        {
            // 1. Subtle vertical spine aim pitch so kids aim up at Rafters & B-Heaven!
            bool fullBodySkillLocked = (nardaSkills != null && nardaSkills.IsFullBodyActionLocked) ||
                                       (kardingSkills != null && kardingSkills.IsFullBodyActionLocked) ||
                                       (jumongSkills != null && jumongSkills.IsFullBodyActionLocked) ||
                                       (customSkills != null && customSkills.IsFullBodyActionLocked);
            bool wantsPitch = IsCombatReady && !IsReloading && !IsSliding && !IsKnockedOut && !fullBodySkillLocked;
            _aimPitchBlend = Mathf.MoveTowards(_aimPitchBlend, wantsPitch ? 1f : 0f, Time.deltaTime * 10f);
            if (_aimPitchBlend > 0.01f && _boneSpineUpper != null)
            {
                float clampedPitch = Mathf.Clamp(_pitch, -30f, 34f) * _aimPitchBlend;
                Vector3 rightAxis = transform.right;
                if (_boneSpineMid != null)
                    _boneSpineMid.rotation = Quaternion.AngleAxis(clampedPitch * 0.35f, rightAxis) * _boneSpineMid.rotation;
                _boneSpineUpper.rotation = Quaternion.AngleAxis(clampedPitch * 0.60f, rightAxis) * _boneSpineUpper.rotation;
            }

            // 2. Real-Time 2-Hand Elastic Slingshot Physics (cleanly hidden while holding Karete Spool, wrapped in Hiding Spot cape, or casting Ult!)
            bool hideSlingshot = (nardaSkills != null && nardaSkills.ShouldHideSlingshot) ||
                                 (kardingSkills != null && kardingSkills.ShouldHideSlingshot) ||
                                 (jumongSkills != null && jumongSkills.ShouldHideSlingshot) ||
                                 (customSkills != null && customSkills.ShouldHideSlingshot);
            if (_slingshotRoot != null && _slingshotRoot.gameObject.activeSelf == hideSlingshot)
                _slingshotRoot.gameObject.SetActive(!hideSlingshot);
            if (!hideSlingshot)
                DriveSlingshotPhysics();

            // 3. TPS Camera
            UpdateTPSCamera(Time.deltaTime * 12f);
        }

        private void DriveSlingshotPhysics()
        {
            // Keep socketed prop roots strictly locked at +90 X counter-rotation & scale 1.0!
            if (_socketSlingshot != null) _socketSlingshot.localScale = Vector3.one;
            if (_slingshotRoot != null)
            {
                _slingshotRoot.localPosition = Vector3.zero;
                _slingshotRoot.localRotation = Quaternion.Euler(90f, 0f, 0f);
                _slingshotRoot.localScale = Vector3.one;
            }
            if (_slingshotArmature != null) _slingshotArmature.localScale = Vector3.one;
            if (_ammoPouchRoot != null)
            {
                _ammoPouchRoot.localPosition = Vector3.zero;
                _ammoPouchRoot.localRotation = Quaternion.Euler(90f, 0f, 0f);
                _ammoPouchRoot.localScale = Vector3.one;
            }

            if (!_slingPoseCaptured || _boneSlingRoot == null || _boneSlingPouch == null) return;
            _boneSlingRoot.localScale = Vector3.one;

            float dt = Mathf.Clamp(Time.deltaTime, 0.001f, 0.05f);

            // Subtle inertial sway from body movement when slack
            Vector3 worldDelta = transform.position - _prevRootWorldPos;
            _prevRootWorldPos = transform.position;
            Vector3 localInertial = _boneSlingRoot.InverseTransformVector(-worldDelta / dt) * 0.008f;

            // Compute right-hand pinch point in sling_root local space
            bool hasPinchTarget = false;
            Vector3 pinchLocal = _pouchRestLocal;
            if (_boneIndexR != null || _boneHandR != null)
            {
                Vector3 pinchWorld = (_boneIndexR != null && _boneThumbR != null)
                    ? (_boneIndexR.position + _boneThumbR.position) * 0.5f
                    : (_boneIndexR != null ? _boneIndexR.position : _boneHandR.position);
                pinchLocal = _boneSlingRoot.InverseTransformPoint(pinchWorld);
                // Clamp max physically believable draw distance (0.36m) so extreme frames never tear the mesh
                Vector3 forkMid = (_forkTipL + _forkTipR) * 0.5f;
                Vector3 fromFork = pinchLocal - forkMid;
                if (fromFork.magnitude > 0.36f)
                    pinchLocal = forkMid + fromFork.normalized * 0.36f;
                hasPinchTarget = true;
            }

            // Target blend weight between right-hand pinch & free elastic spring-damper!
            float wantHandWeight = 0f;
            if (IsCharging && hasPinchTarget)
            {
                wantHandWeight = 1.0f;
            }
            else if (IsReloading && ReloadProgress01 > 0.62f && ReloadProgress01 < 0.84f && hasPinchTarget)
            {
                // Right hand seats stone gently into pouch at f60..f78 of Reload!
                float bell = Mathf.Sin(Mathf.InverseLerp(0.62f, 0.84f, ReloadProgress01) * Mathf.PI);
                wantHandWeight = bell * 0.65f;
            }

            // Snap off instantly on release (fast 40/s), latch smoothly on draw (18/s)
            float blendRate = wantHandWeight > _pouchHandWeight ? 18f : 42f;
            _pouchHandWeight = Mathf.MoveTowards(_pouchHandWeight, wantHandWeight, dt * blendRate);

            if (_pouchHandWeight >= 0.99f)
            {
                // Directly locked to pinching fingers!
                _pouchCurLocal = Vector3.Lerp(_pouchCurLocal, pinchLocal, Mathf.Clamp01(dt * 32f));
                _pouchVelLocal = Vector3.zero;
            }
            else
            {
                // Elastic rubber spring-damper toward rest pouch position (whips & vibrates naturally on release!)
                Vector3 restTarget = _pouchRestLocal + Vector3.ClampMagnitude(localInertial, 0.025f);
                const float stiffness = 560f;
                const float damping = 13.5f;
                Vector3 accel = (restTarget - _pouchCurLocal) * stiffness - _pouchVelLocal * damping;
                _pouchVelLocal += accel * dt;
                _pouchCurLocal += _pouchVelLocal * dt;

                if (_pouchHandWeight > 0.001f)
                    _pouchCurLocal = Vector3.Lerp(_pouchCurLocal, pinchLocal, _pouchHandWeight);
            }

            // Apply pouch transform (scale strictly 1.0!)
            _boneSlingPouch.localPosition = _pouchCurLocal;
            _boneSlingPouch.localScale = Vector3.one;

            Vector3 forkCenter = (_forkTipL + _forkTipR) * 0.5f;
            Vector3 pullVec = _pouchCurLocal - forkCenter;
            float pullDist = pullVec.magnitude;
            if (pullDist > 0.025f)
            {
                // Gently orient pouch to face toward the fork center along its pull axis
                Vector3 restPullDir = (_pouchRestLocal - forkCenter).normalized;
                Quaternion alignQ = Quaternion.FromToRotation(restPullDir, pullVec / pullDist);
                _boneSlingPouch.localRotation = Quaternion.Slerp(_pouchRestRot, alignQ * _pouchRestRot, Mathf.Clamp01(pullDist * 5f));
            }
            else
            {
                _boneSlingPouch.localRotation = _pouchRestRot;
            }

            // Compute left/right pouch attachment edge points (~1.4cm lateral offset across the leather pouch)
            Vector3 forkRightAxis = (_forkTipL - _forkTipR);
            forkRightAxis = forkRightAxis.sqrMagnitude > 1e-6f ? forkRightAxis.normalized : Vector3.right;
            Vector3 pouchEdgeL = _pouchCurLocal + forkRightAxis * 0.014f;
            Vector3 pouchEdgeR = _pouchCurLocal - forkRightAxis * 0.014f;

            // Drive all 4 segments of Left & Right rubber bands cleanly from Fork Tip -> Pouch Edge!
            float slack01 = Mathf.Clamp01(1f - (pullDist - 0.06f) / 0.14f);
            Vector3 gravityLocal = _boneSlingRoot.InverseTransformDirection(Vector3.down);

            DriveBandChain(_bandL, _bandLRestRot, _bandLRestDir, _forkTipL, pouchEdgeL, _segRestLenL, slack01, gravityLocal);
            DriveBandChain(_bandR, _bandRRestRot, _bandRRestDir, _forkTipR, pouchEdgeR, _segRestLenR, slack01, gravityLocal);
        }

        private static void DriveBandChain(
            Transform[] bones,
            Quaternion[] restRots,
            Vector3[] restDirs,
            Vector3 startLocal,
            Vector3 endLocal,
            float segRestLen,
            float slack01,
            Vector3 gravityLocal)
        {
            Vector3 span = endLocal - startLocal;
            float totalLen = span.magnitude;
            float sagAmt = slack01 * 0.014f;

            Vector3 EvalPt(float t)
            {
                Vector3 p = Vector3.Lerp(startLocal, endLocal, t);
                float droop = 4f * t * (1f - t) * sagAmt;
                return p + gravityLocal * droop;
            }

            for (int i = 0; i < 4; i++)
            {
                var b = bones[i];
                if (b == null) continue;
                Vector3 p0 = EvalPt(i * 0.25f);
                Vector3 p1 = EvalPt((i + 1) * 0.25f);
                Vector3 seg = p1 - p0;
                float segLen = seg.magnitude;

                b.localPosition = p0;
                if (segLen > 1e-5f)
                {
                    Vector3 segDir = seg / segLen;
                    b.localRotation = Quaternion.FromToRotation(restDirs[i], segDir) * restRots[i];
                }
                else
                {
                    b.localRotation = restRots[i];
                }

                // Volume-preserving elastic rubber stretch along bone length (+Y), NEVER balloons!
                float stretch = Mathf.Clamp(segLen / Mathf.Max(0.005f, segRestLen), 0.72f, 3.6f);
                float thin = Mathf.Clamp(1f / Mathf.Sqrt(Mathf.Max(1.0f, stretch)), 0.56f, 1.04f);
                b.localScale = new Vector3(thin, stretch, thin);
            }
        }

        private void UpdateTPSCamera(float lerpT)
        {
            if (cameraTransform == null) return;
            if (_cam == null) _cam = cameraTransform.GetComponent<Camera>();

            // Title / Hero Select / Match Summary cinematic camera takes top priority cleanly!
            if (KalyeahMatchManager.TryDriveMenuCamera(cameraTransform, _cam))
            {
                SetCamClipHidden(false);
                return;
            }

            // Exclusive skill camera takeover (Narda Bato-Bato-Pik Duel, Karding Salagubang Beetle POV, Jumong Leapfrog Ult, OR shared custom skill camera!)
            if ((nardaSkills != null && nardaSkills.TryDriveExclusiveSkillCamera(cameraTransform, _cam)) ||
                (kardingSkills != null && kardingSkills.TryDriveExclusiveSkillCamera(cameraTransform, _cam)) ||
                (jumongSkills != null && jumongSkills.TryDriveExclusiveSkillCamera(cameraTransform, _cam)) ||
                (customSkills != null && customSkills.TryDriveExclusiveSkillCamera(cameraTransform, _cam)))
            {
                SetCamClipHidden(false);
                return;
            }

            float chargeFocus = IsCharging ? DrawCharge : 0f;
            float wantDist = IsSliding
                ? normalDistance + 0.35f
                : (IsAiming ? aimDistance : Mathf.Lerp(normalDistance, normalDistance - 0.24f, chargeFocus));
            float wantShoulder = IsAiming ? aimShoulderOffset : rightShoulderOffset;
            float wantFov = IsSliding
                ? normalFov + 5.5f
                : (IsSprinting
                    ? normalFov + 4.5f
                    : (IsAiming ? aimFov - chargeFocus * 3.0f : normalFov - chargeFocus * 4.2f));
            if (customSkills != null)
                wantFov = Mathf.Clamp(wantFov + customSkills.GetSkillFovOffset(), 34f, 108f);

            _currentDist = Mathf.Lerp(_currentDist, wantDist, Mathf.Clamp01(lerpT));
            _currentShoulder = Mathf.Lerp(_currentShoulder, wantShoulder, Mathf.Clamp01(lerpT));
            if (_cam != null)
                _cam.fieldOfView = Mathf.Lerp(_cam.fieldOfView, wantFov, Mathf.Clamp01(lerpT));

            Quaternion rot = Quaternion.Euler(_pitch + _recoilPitchOffset, _yaw, 0f);
            Vector3 headCenter = transform.position + Vector3.up * _currentPivotHeight;

            // Stage 1: Resolve right-shoulder pivot first (ignores Target Bots so bots never snap the camera into Narda's face!)
            Vector3 shoulderVec = rot * new Vector3(_currentShoulder, 0.10f, 0f);
            float shLen = shoulderVec.magnitude;
            float safeSh = shLen;
            if (shLen > 0.001f)
            {
                Vector3 shDir = shoulderVec / shLen;
                int nSh = Physics.SphereCastNonAlloc(headCenter, 0.12f, shDir, _camHitBuf, shLen, cameraCollisionMask, QueryTriggerInteraction.Ignore);
                for (int i = 0; i < nSh; i++)
                {
                    var col = _camHitBuf[i].collider;
                    if (col == null || col.GetComponentInParent<BlendTargetBot>() != null) continue;
                    float d = Mathf.Max(0.05f, _camHitBuf[i].distance - 0.05f);
                    if (d < safeSh) safeSh = d;
                }
            }
            Vector3 shoulderPivot = headCenter + (shLen > 0.001f ? (shoulderVec / shLen) * safeSh : Vector3.zero);

            // Stage 2: Cast backward from shoulderPivot (ignoring Target Bots!) with smooth wall-push recovery
            Vector3 backDir = rot * Vector3.back;
            float targetBackDist = _currentDist;
            int nBack = Physics.SphereCastNonAlloc(shoulderPivot, 0.14f, backDir, _camHitBuf, _currentDist, cameraCollisionMask, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < nBack; i++)
            {
                var col = _camHitBuf[i].collider;
                if (col == null || col.GetComponentInParent<BlendTargetBot>() != null) continue;
                float d = Mathf.Max(0.28f, _camHitBuf[i].distance - 0.08f);
                if (d < targetBackDist) targetBackDist = d;
            }

            if (_smoothCamDist < 0f) _smoothCamDist = targetBackDist;
            else if (targetBackDist < _smoothCamDist) _smoothCamDist = Mathf.Lerp(_smoothCamDist, targetBackDist, Mathf.Clamp01(Time.deltaTime * 28f));
            else _smoothCamDist = Mathf.Lerp(_smoothCamDist, targetBackDist, Mathf.Clamp01(Time.deltaTime * 10f));

            Vector3 finalCamPos = shoulderPivot + backDir * _smoothCamDist;
            cameraTransform.position = finalCamPos;
            cameraTransform.rotation = rot;

            // If wedged tightly into a wall corner (<0.48m from head), cleanly hide own body mesh ONLY while clipped (ZERO hollow-skull poly-soup!)
            float distToHead = Vector3.Distance(finalCamPos, headCenter);
            if (!_camClipHidden && distToHead < 0.46f) SetCamClipHidden(true);
            else if (_camClipHidden && distToHead > 0.54f) SetCamClipHidden(false);

            // Additive non-exclusive FX (Piko Blink FOV warp, Pitik Blinded roll, Karding Hero Stomp camera punch!)
            if (nardaSkills != null)
                nardaSkills.ApplyAdditiveCameraFX(cameraTransform, _cam);
            if (kardingSkills != null)
                kardingSkills.ApplyAdditiveCameraFX(cameraTransform, _cam);
            if (jumongSkills != null)
                jumongSkills.ApplyAdditiveCameraFX(cameraTransform, _cam);
        }

        private Vector3 GetSlingshotMuzzlePosition()
        {
            if (_bandL[0] != null && _bandR[0] != null)
                return (_bandL[0].position + _bandR[0].position) * 0.5f + transform.forward * 0.05f;
            if (_socketSlingshot != null)
                return _socketSlingshot.position + Vector3.up * 0.08f + transform.forward * 0.08f;
            float h = IsCrouching ? 0.55f : 0.76f;
            return transform.position + Vector3.up * h + transform.forward * 0.36f;
        }

        private void ReleaseSlingshotShot(float charge01)
        {
            if (kardingSkills != null) kardingSkills.NotifyShotFired();
            charge01 = Mathf.Clamp01(charge01);
            _nextFireTime = Time.time + Mathf.Lerp(fireCooldown, chargedFireCooldown, charge01);
            _combatReadyUntil = Time.time + 1.5f;
            CrosshairRecoilKick = Mathf.Lerp(0.55f, 1.0f, charge01);
            _recoilPitchOffset -= Mathf.Lerp(0.55f, 1.35f, charge01);

            // Launch elastic forward pouch whip impulse through the Y-fork!
            if (_slingPoseCaptured)
            {
                Vector3 forkCenter = (_forkTipL + _forkTipR) * 0.5f;
                Vector3 snapDir = forkCenter - _pouchCurLocal;
                if (snapDir.sqrMagnitude < 1e-5f) snapDir = Vector3.forward;
                _pouchHandWeight = 0f;
                _pouchVelLocal = snapDir.normalized * Mathf.Lerp(2.4f, 4.6f, charge01);
            }

            CurrentPebbles = Mathf.Max(0, CurrentPebbles - 1);
            if (CurrentPebbles <= 0) _autoReloadAt = Time.time + 0.38f;

            transform.rotation = Quaternion.Euler(0f, _yaw, 0f);
            _keepUpperBodyUntil = Time.time + 0.42f; // Holds Layer 1 at weight 1.0 cleanly across ShootRelease (0.53s @ 1.25x)!
            TriggerAnimator(HashShoot);
            TiradorAudioSynth.PlayReleaseSnap(_tiradorAudio, charge01);

            Vector3 muzzle = GetSlingshotMuzzlePosition();
            Vector3 aimOrigin = _cam != null ? _cam.transform.position : muzzle;
            Vector3 aimDir = _cam != null ? _cam.transform.forward : transform.forward;
            Vector3 shotDir = transform.forward;
            if (_cam != null)
            {
                Ray ray = _cam.ViewportPointToRay(new Vector3(0.5f, 0.5f, 0f));
                aimOrigin = ray.origin;
                aimDir = ray.direction;
                Vector3 aimTarget;
                if (Physics.Raycast(ray, out RaycastHit hit, 160f, shootHitMask, QueryTriggerInteraction.Ignore))
                    aimTarget = hit.distance < 2.2f ? (ray.origin + ray.direction * 2.6f) : hit.point;
                else
                    aimTarget = ray.origin + ray.direction * 120f;

                Vector3 toTarget = (aimTarget - muzzle).normalized;
                shotDir = Vector3.Dot(toTarget, ray.direction) > 0.72f ? toTarget : ray.direction;
            }

            BlendTargetBot homingBot = null;
            if (customSkills != null && customSkills.TryGetHomingTiradorTarget(aimOrigin, aimDir, out homingBot) &&
                homingBot != null && homingBot.IsAlive)
            {
                Vector3 toHoming = (homingBot.transform.position + Vector3.up * 0.62f - muzzle).normalized;
                if (Vector3.Dot(toHoming, shotDir) > 0.50f)
                    shotDir = Vector3.Slerp(shotDir, toHoming, 0.35f).normalized;
            }
            else
            {
                homingBot = null;
            }

            // Subtle mobile bullet cone magnetism (2.4 deg within 30m clear LOS) so touch shots feel crisp like CODM/Valorant Mobile!
            if (IsMobileMode() && enableMobileAimAssist && _cam != null && homingBot == null)
            {
                float bestCone = 2.4f;
                Vector3 bestPt = Vector3.zero;
                var bots = BlendTargetBot.AllActive;
                for (int i = 0; i < bots.Count; i++)
                {
                    var b = bots[i];
                    if (b == null || !b.IsAlive || b.IsInDuel || b.teamId == 0) continue;
                    Vector3 pt = b.transform.position + Vector3.up * 0.58f;
                    Vector3 toB = pt - aimOrigin;
                    float distB = toB.magnitude;
                    if (distB < 1.2f || distB > 30f) continue;
                    float ang = Vector3.Angle(aimDir, toB / distB);
                    if (ang < bestCone)
                    {
                        if (Physics.Raycast(aimOrigin, toB / distB, out RaycastHit los, distB, shootHitMask, QueryTriggerInteraction.Ignore))
                        {
                            if (los.collider != null && los.collider.GetComponentInParent<BlendTargetBot>() != b)
                                continue;
                        }
                        bestCone = ang;
                        bestPt = pt;
                    }
                }
                if (bestCone < 2.4f)
                    shotDir = (bestPt - muzzle).normalized;
            }

            SlingshotProjectile proj = SlingshotProjectile.SpawnAndLaunch(
                muzzle, shotDir, charge01, shootHitMask,
                team: 0, shooterLabel: $"YOU ({YoungstarRoster.Get(heroId).displayName})", shooterHero: heroId, customDamage: -1f, shooterRoot: transform);
            if (proj != null && customSkills != null)
            {
                if (homingBot != null)
                {
                    proj.homingTarget = homingBot;
                    proj.homingTrailColor = new Color(0.30f, 0.90f, 1.00f, 0.98f);
                }
                proj.onHitBotCallback = customSkills.OnTiradorHitBot;
                customSkills.OnTiradorShotFired(proj, homingBot);
            }
        }

        private void HandleLiveCameraAdjust()
        {
            float scroll = 0f;
            bool fovDown = false;
            bool fovUp = false;
#if ENABLE_INPUT_SYSTEM
            if (Mouse.current != null) scroll = Mouse.current.scroll.ReadValue().y * 0.002f;
            if (Keyboard.current != null)
            {
                fovDown = Keyboard.current.leftBracketKey.wasPressedThisFrame;
                fovUp = Keyboard.current.rightBracketKey.wasPressedThisFrame;
            }
#elif ENABLE_LEGACY_INPUT_MANAGER
            scroll = Input.GetAxis("Mouse ScrollWheel");
            fovDown = Input.GetKeyDown(KeyCode.LeftBracket);
            fovUp = Input.GetKeyDown(KeyCode.RightBracket);
#endif
            if (Mathf.Abs(scroll) > 0.001f)
            {
                normalDistance = Mathf.Clamp(normalDistance - scroll * 0.65f, 1.05f, 3.20f);
                aimDistance = Mathf.Clamp(normalDistance * 0.68f, 0.85f, 2.20f);
            }
            if (fovDown) NudgeFov(-3f);
            if (fovUp) NudgeFov(3f);
        }

        private void HandleCursorToggle()
        {
            // Never fight cursor unlock during interactive Bato-Bato-Pik RPS duel buttons!
            if (nardaSkills != null && nardaSkills.IsDuelActive)
                return;
            bool esc = false;
            bool leftClick = false;
#if ENABLE_INPUT_SYSTEM
            if (Keyboard.current != null && Keyboard.current.escapeKey.wasPressedThisFrame) esc = true;
            if (Mouse.current != null && Mouse.current.leftButton.wasPressedThisFrame) leftClick = true;
#elif ENABLE_LEGACY_INPUT_MANAGER
            esc = Input.GetKeyDown(KeyCode.Escape);
            leftClick = Input.GetMouseButtonDown(0);
#endif
            if (esc) SetCursorLock(false);
            else if (leftClick && Cursor.lockState != CursorLockMode.Locked)
            {
                Vector2 mpos = Vector2.zero;
#if ENABLE_INPUT_SYSTEM
                if (Mouse.current != null) mpos = Mouse.current.position.ReadValue();
#elif ENABLE_LEGACY_INPUT_MANAGER
                mpos = Input.mousePosition;
#endif
                bool inTopBar = mpos.y > Screen.height - 96f;
                if (!inTopBar) SetCursorLock(true);
            }
        }

        private static void ReadDesktopInput(out Vector2 move, out Vector2 look,
            out bool shiftHeld, out bool shiftDown, out bool shiftUp,
            out bool jumpPressed, out bool aimHeld, out bool fireHeld, out bool emotePressed,
            out bool crouchPressed, out bool reloadPressed, out bool knockoutPressed, out int placeholderSkillPressed)
        {
            move = Vector2.zero;
            look = Vector2.zero;
            shiftHeld = false;
            shiftDown = false;
            shiftUp = false;
            jumpPressed = false;
            aimHeld = false;
            fireHeld = false;
            emotePressed = false;
            crouchPressed = false;
            reloadPressed = false;
            knockoutPressed = false;
            placeholderSkillPressed = 0;

#if ENABLE_INPUT_SYSTEM
            var kb = Keyboard.current;
            var ms = Mouse.current;
            if (kb != null)
            {
                if (kb.wKey.isPressed || kb.upArrowKey.isPressed) move.y += 1f;
                if (kb.sKey.isPressed || kb.downArrowKey.isPressed) move.y -= 1f;
                if (kb.dKey.isPressed || kb.rightArrowKey.isPressed) move.x += 1f;
                if (kb.aKey.isPressed || kb.leftArrowKey.isPressed) move.x -= 1f;
                shiftHeld = kb.leftShiftKey.isPressed || kb.rightShiftKey.isPressed;
                shiftDown = kb.leftShiftKey.wasPressedThisFrame || kb.rightShiftKey.wasPressedThisFrame;
                shiftUp   = kb.leftShiftKey.wasReleasedThisFrame || kb.rightShiftKey.wasReleasedThisFrame;
                jumpPressed = kb.spaceKey.wasPressedThisFrame;
                emotePressed = kb.hKey.wasPressedThisFrame;
                crouchPressed = kb.leftCtrlKey.wasPressedThisFrame || kb.rightCtrlKey.wasPressedThisFrame;
                reloadPressed = kb.rKey.wasPressedThisFrame;
                knockoutPressed = kb.nKey.wasPressedThisFrame;
                if (kb.zKey.wasPressedThisFrame) placeholderSkillPressed = 1;
                else if (kb.cKey.wasPressedThisFrame) placeholderSkillPressed = 2;
                else if (kb.xKey.wasPressedThisFrame) placeholderSkillPressed = 3;
            }
            if (ms != null)
            {
                look = ms.delta.ReadValue();
                aimHeld = ms.rightButton.isPressed;
                fireHeld = ms.leftButton.isPressed;
            }
#if ENABLE_LEGACY_INPUT_MANAGER
            if (!shiftHeld && (Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift))) shiftHeld = true;
            if (!shiftDown && (Input.GetKeyDown(KeyCode.LeftShift) || Input.GetKeyDown(KeyCode.RightShift))) shiftDown = true;
            if (!shiftUp && (Input.GetKeyUp(KeyCode.LeftShift) || Input.GetKeyUp(KeyCode.RightShift))) shiftUp = true;
            if (!crouchPressed && (Input.GetKeyDown(KeyCode.LeftControl) || Input.GetKeyDown(KeyCode.RightControl))) crouchPressed = true;
#endif
            return;
#endif
#if ENABLE_LEGACY_INPUT_MANAGER
            move = new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical"));
            look = new Vector2(Input.GetAxis("Mouse X") * 12f, Input.GetAxis("Mouse Y") * 12f);
            shiftHeld = Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift);
            shiftDown = Input.GetKeyDown(KeyCode.LeftShift) || Input.GetKeyDown(KeyCode.RightShift);
            shiftUp   = Input.GetKeyUp(KeyCode.LeftShift) || Input.GetKeyUp(KeyCode.RightShift);
            jumpPressed = Input.GetKeyDown(KeyCode.Space);
            aimHeld = Input.GetMouseButton(1);
            fireHeld = Input.GetMouseButton(0);
            emotePressed = Input.GetKeyDown(KeyCode.H);
            crouchPressed = Input.GetKeyDown(KeyCode.LeftControl) || Input.GetKeyDown(KeyCode.RightControl);
            reloadPressed = Input.GetKeyDown(KeyCode.R);
            knockoutPressed = Input.GetKeyDown(KeyCode.N);
            if (Input.GetKeyDown(KeyCode.Z)) placeholderSkillPressed = 1;
            else if (Input.GetKeyDown(KeyCode.C)) placeholderSkillPressed = 2;
            else if (Input.GetKeyDown(KeyCode.X)) placeholderSkillPressed = 3;
#endif
        }
    }
}
