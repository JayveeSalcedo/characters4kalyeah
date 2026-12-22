using System.Collections.Generic;
using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Kalyeah.Playtest
{
    /// <summary>
    /// Complete 1:1 Blender-Faithful 3-Skill Controller for Hero #1: C03_Inggo (Striker — Saranggola)!
    /// Implements IYoungstarSkillController for seamless integration with BlendYoungstarTPSController,
    /// PlaytestSceneHUD, MobileTouchControls, BlendTargetBot, and SlingshotProjectile:
    /// - Skill 1 [Z]: Paper Plane Toss — 10m range, 4m wall-safe backward recoil glide, 0 dmg, 4s reveal & mark
    ///                (next Tirador shot curves aerodynamically onto the marked bot for +10 bonus breeze pop!).
    /// - Skill 2 [C]: Kite Glide — 2 independent charges (6s recharge), 8.0m steerable paraglide with
    ///                KiteGlide_BankL / Loop / BankR animations & live grounded landing preview ring!
    /// - Ultimate [X]: Kite Soar — 8.0s high aerial soar (+3.3m thermal hoist), WASD aerial glide,
    ///                 24m curved dive reticle, throwing up to 5 diving paper planes (20 dmg each, 1.9m burst)!
    /// </summary>
    public class InggoSkillController : MonoBehaviour, IYoungstarSkillController
    {
        [Header("Core References (Auto-Wired by SceneBuilder)")]
        public BlendYoungstarTPSController tps;
        public LayerMask environmentMask = (1 << 8) | (1 << 10) | (1 << 11);

        [Header("Skill 1 [Z] — Paper Plane Toss")]
        public float paperPlaneCooldown = 6.0f;
        public float paperPlaneRange = 10.0f;
        public float paperPlaneSpeed = 20.0f;
        public float recoilDistance = 4.0f;
        public float recoilDuration = 0.34f;
        public float recoilHopHeight = 0.38f;
        public float markDuration = 4.0f;
        public float homingConeDeg = 22.0f;
        public float homingMaxRange = 35.0f;
        public float homingBonusDamage = 10.0f;

        [Header("Skill 2 [C] — Kite Glide (2 Charges)")]
        public int kiteGlideMaxCharges = 2;
        public float kiteGlideRechargeTime = 6.0f;
        public float kiteGlideDistance = 8.0f;
        public float kiteGlideLaunchDur = 0.22f;
        public float kiteGlideLoopDur = 1.05f;
        public float kiteGlideLandDur = 0.36f;
        public float kiteGlideLiftHeight = 1.45f;

        [Header("Ultimate [X] — Kite Soar (5 Paper Planes)")]
        public float ultCooldown = 14.0f;
        public float ultAscentDur = 0.68f;
        public float ultAscentHeight = 3.30f;
        public float ultSoarDuration = 8.0f;
        public float ultSteerSpeed = 3.8f;
        public int ultMaxPlanes = 5;
        public float ultPlaneDamage = 20.0f;
        public float ultPlaneBurstRadius = 1.9f;
        public float ultPlaneDiveSpeed = 28.0f;
        public float ultAimMaxRange = 24.0f;
        public float ultThrowCadence = 0.36f;
        public float ultLandMinDur = 0.42f;

        private enum GlidePhase { None, Launch, Loop, Land }
        private enum SoarPhase { None, Ascent, Loop, Land }

        // =====================================================================
        // IYoungstarSkillController INTERFACE PROPERTIES
        // =====================================================================
        public bool IsSkillEquipped => _paperPlaneEquipped;

        public bool IsFullBodyActionLocked =>
            _recoilActive ||
            _glidePhase != GlidePhase.None ||
            _soarPhase != SoarPhase.None;

        public bool WantsUpperBodySkillLayer =>
            !IsFullBodyActionLocked &&
            _paperPlaneEquipped &&
            IsMovingOrAirOrCrouch();

        public bool ShouldHideSlingshot =>
            _paperPlaneEquipped ||
            _recoilActive ||
            _glidePhase != GlidePhase.None ||
            _soarPhase != SoarPhase.None ||
            Time.time < _hideSlingshotUntil;

        public bool SuppressesGravityAndCC =>
            _recoilActive ||
            _glidePhase != GlidePhase.None ||
            _soarPhase != SoarPhase.None;

        public float MoveSpeedMultiplier => 1.0f;
        public float JumpHeightMultiplier => 1.0f;
        public string ActivePromptBanner { get; private set; } = "";

        // Cached rig, animator & audio
        private Animator _anim;
        private CharacterController _cc;
        private Transform _modelRoot;
        private Transform _boneLowerArmL;
        private Transform _boneHandL;
        private Transform _boneHandR;
        private AudioSource _audio;

        // Persistent mounted props, live prop animators & preview objects
        private GameObject _kiteGo;
        private InggoKiteAeroFlex _kiteAeroFlex;
        private GameObject _kiteReelGo;
        private InggoKiteReelAnimator _kiteReelAnim;
        private GameObject _heldPlaneGo;
        private LineRenderer _s1TrajLine;
        private GameObject _s1RecoilRing;
        private GameObject _s1LockRing;
        private GameObject _glideLandRing;
        private GameObject _soarDiveRing;
        private LineRenderer _soarArcLine;
        private Material _lineMatS1;
        private Material _lineMatSoar;

        // Skill 1 state
        private bool _paperPlaneEquipped;
        private bool _wasUpperBodyEquip;
        private float _s1ReadyAt;
        private float _hideSlingshotUntil;
        private BlendTargetBot _s1PreviewLockedBot;
        private bool _recoilActive;
        private float _recoilElapsed;
        private float _recoilTotalLock = 0.42f;
        private float _recoilPrevProg;
        private float _recoilBaseY;
        private Vector3 _recoilDirWorld;
        private bool _processingMarkPop;

        // Skill 2 state (2 charges!)
        private int _glideCharges = 2;
        private float _glideRechargeTimer;
        private GlidePhase _glidePhase = GlidePhase.None;
        private float _glidePhaseTimer;
        private float _glideYaw;
        private float _glidePrevCamYaw;
        private float _glideStartY;
        private float _glidePeakLift;
        private float _glideDistTraveled;
        private float _glideCurrentSteer;
        private int _glideBankState; // -1 = BankL, 0 = Loop, +1 = BankR

        // Ultimate Kite Soar state
        private float _ultReadyAt;
        private SoarPhase _soarPhase = SoarPhase.None;
        private float _soarPhaseTimer;
        private float _soarLoopTimer;
        private float _soarBaseY;
        private float _soarTargetLift;
        private float _soarCruiseY;
        private float _soarCurrentSteer;
        private int _soarPlanesLeft;
        private float _soarNextThrowAt;
        private float _soarThrowRecoverAt;
        private bool _soarInThrowAnim;
        private bool _soarFinalePending;
        private bool _soarLandTouchdownAudioPlayed;
        private Vector3 _soarTargetPoint;

        // Smooth camera FOV breath
        private float _fovOffset;
        private readonly Vector3[] _s1LinePts = new Vector3[20];
        private readonly Vector3[] _soarLinePts = new Vector3[18];

        // Active flying paper plane projectiles (Skill 1 + Ultimate)
        private class ActivePaperPlane
        {
            public GameObject go;
            public bool isUltDive;
            public Vector3 startPos;
            public Vector3 targetPos;
            public Vector3 dir;
            public float speed;
            public float maxRange;
            public float traveled;
            public float elapsed;
            public float duration;
            public float arcLift;
            public float damage;
            public float burstRadius;
            public float wobbleSeed;
        }
        private readonly List<ActivePaperPlane> _activePlanes = new List<ActivePaperPlane>(8);

        private int WallOnlyMask => environmentMask & ~(1 << 11);

        private void Awake()
        {
            if (tps == null) tps = GetComponent<BlendYoungstarTPSController>();
            _cc = GetComponent<CharacterController>();
            _glideCharges = Mathf.Max(1, kiteGlideMaxCharges);

            _audio = GetComponent<AudioSource>();
            if (_audio == null)
            {
                _audio = gameObject.AddComponent<AudioSource>();
                _audio.spatialBlend = 0f;
                _audio.playOnAwake = false;
                _audio.volume = 0.85f;
            }
        }

        private void Start()
        {
            InggoVFXFactory.EnsureLoaded();
            CacheRig();
            BuildPersistentPropsAndPreviews();
        }

        private void OnDisable()
        {
            ForceResetAllSkills();
        }

        private void OnDestroy()
        {
            ForceResetAllSkills();
            if (_kiteGo != null) Destroy(_kiteGo);
            if (_kiteReelGo != null) Destroy(_kiteReelGo);
            if (_heldPlaneGo != null) Destroy(_heldPlaneGo);
            if (_s1TrajLine != null) Destroy(_s1TrajLine.gameObject);
            if (_s1RecoilRing != null) Destroy(_s1RecoilRing);
            if (_s1LockRing != null) Destroy(_s1LockRing);
            if (_glideLandRing != null) Destroy(_glideLandRing);
            if (_soarDiveRing != null) Destroy(_soarDiveRing);
            if (_soarArcLine != null) Destroy(_soarArcLine.gameObject);
            if (_lineMatS1 != null) Destroy(_lineMatS1);
            if (_lineMatSoar != null) Destroy(_lineMatSoar);
        }

        private void CacheRig()
        {
            _modelRoot = transform.Find("Model");
            _anim = _modelRoot != null ? _modelRoot.GetComponent<Animator>() : GetComponentInChildren<Animator>(true);
            if (_modelRoot == null) return;
            Transform lowerFallback = null;
            foreach (var tr in _modelRoot.GetComponentsInChildren<Transform>(true))
            {
                if (tr.name == "lowerarm_twist_02_l") _boneLowerArmL = tr;
                else if (tr.name == "lowerarm_l") lowerFallback = tr;
                else if (tr.name == "hand_l") _boneHandL = tr;
                else if (tr.name == "hand_r") _boneHandR = tr;
            }
            if (_boneLowerArmL == null) _boneLowerArmL = lowerFallback != null ? lowerFallback : _boneHandL;
        }

        private void BuildPersistentPropsAndPreviews()
        {
            // 1. Overhead Saranggola Kite + live bamboo flex + progressive 6-bow Buntot tail wave!
            _kiteGo = InggoVFXFactory.SpawnKiteWithBuntot(transform);
            _kiteAeroFlex = _kiteGo != null ? _kiteGo.GetComponent<InggoKiteAeroFlex>() : null;
            _kiteGo.SetActive(false);

            // 1b. Signature Filipino Wooden Karete Wrist Reel (2-part spinning spool + taut tali string!)
            _kiteReelGo = InggoVFXFactory.SpawnKiteReel(transform);
            _kiteReelAnim = _kiteReelGo != null ? _kiteReelGo.GetComponent<InggoKiteReelAnimator>() : null;
            if (_kiteReelGo != null)
            {
                _kiteReelGo.transform.localScale = Vector3.one * InggoVFXFactory.REEL_SCALE;
                _kiteReelGo.SetActive(true);
            }

            // 2. Held Notebook Paper Plane (anchored cleanly to right hand_r in LateUpdate!)
            _heldPlaneGo = InggoVFXFactory.SpawnPaperPlane(transform);
            _heldPlaneGo.SetActive(false);

            // 3. Skill 1 Dual Placement Preview: Forward 10m breezy trajectory + lock ring + 4m backward recoil landing ring
            var s1LineGo = new GameObject("FX_Inggo_S1TrajectoryLine");
            _s1TrajLine = s1LineGo.AddComponent<LineRenderer>();
            _s1TrajLine.useWorldSpace = true;
            _s1TrajLine.positionCount = _s1LinePts.Length;
            _s1TrajLine.startWidth = 0.095f;
            _s1TrajLine.endWidth = 0.045f;
            _s1TrajLine.numCapVertices = 4;
            _s1TrajLine.numCornerVertices = 4;
            _lineMatS1 = InggoVFXFactory.CreateTrajectoryLineMat();
            _s1TrajLine.sharedMaterial = _lineMatS1;
            _s1TrajLine.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            _s1TrajLine.receiveShadows = false;
            ApplyLineGradient(_s1TrajLine, InggoVFXFactory.ColSkyCerulean, InggoVFXFactory.ColSkyBright, 0.90f);
            s1LineGo.SetActive(false);

            _s1RecoilRing = InggoVFXFactory.SpawnGroundPreviewRing(null, isGold: false);
            _s1RecoilRing.transform.localScale = Vector3.one * 0.86f;
            _s1RecoilRing.SetActive(false);

            _s1LockRing = InggoVFXFactory.SpawnGroundPreviewRing(null, isGold: true);
            _s1LockRing.transform.localScale = Vector3.one * 0.78f;
            _s1LockRing.SetActive(false);

            // 4. Skill 2 Kite Glide live grounded landing preview ring
            _glideLandRing = InggoVFXFactory.SpawnGroundPreviewRing(null, isGold: false);
            _glideLandRing.transform.localScale = Vector3.one * 0.96f;
            _glideLandRing.SetActive(false);

            // 5. Ultimate Kite Soar ground-projected dive reticle + curved breeze arc LineRenderer
            _soarDiveRing = InggoVFXFactory.SpawnGroundPreviewRing(null, isGold: true);
            _soarDiveRing.transform.localScale = Vector3.one * 1.24f;
            _soarDiveRing.SetActive(false);

            var soarLineGo = new GameObject("FX_Inggo_SoarDiveArcLine");
            _soarArcLine = soarLineGo.AddComponent<LineRenderer>();
            _soarArcLine.useWorldSpace = true;
            _soarArcLine.positionCount = _soarLinePts.Length;
            _soarArcLine.startWidth = 0.085f;
            _soarArcLine.endWidth = 0.055f;
            _soarArcLine.numCapVertices = 4;
            _soarArcLine.numCornerVertices = 4;
            _lineMatSoar = InggoVFXFactory.CreateTrajectoryLineMat();
            _soarArcLine.sharedMaterial = _lineMatSoar;
            _soarArcLine.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            _soarArcLine.receiveShadows = false;
            ApplyLineGradient(_soarArcLine, InggoVFXFactory.ColSkyBright, InggoVFXFactory.ColSunGold, 0.92f);
            soarLineGo.SetActive(false);
        }

        private static void ApplyLineGradient(LineRenderer lr, Color startCol, Color endCol, float maxAlpha)
        {
            if (lr == null) return;
            var g = new Gradient();
            g.SetKeys(
                new[] { new GradientColorKey(startCol, 0f), new GradientColorKey(endCol, 1f) },
                new[] { new GradientAlphaKey(maxAlpha * 0.55f, 0f), new GradientAlphaKey(maxAlpha, 0.35f), new GradientAlphaKey(maxAlpha * 0.85f, 1f) });
            lr.colorGradient = g;
        }

        public void ForceResetAllSkills()
        {
            _paperPlaneEquipped = false;
            _wasUpperBodyEquip = false;
            _recoilActive = false;
            _glidePhase = GlidePhase.None;
            _soarPhase = SoarPhase.None;
            _soarInThrowAnim = false;
            _soarFinalePending = false;
            _s1PreviewLockedBot = null;
            _fovOffset = 0f;
            ActivePromptBanner = "";

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                _anim.speed = 1f;
                if (_anim.layerCount > 1) _anim.SetLayerWeight(1, 0f);
            }

            if (_kiteGo != null) _kiteGo.SetActive(false);
            if (_kiteReelAnim != null) _kiteReelAnim.SetReelState(0f, null, false);
            if (_heldPlaneGo != null) _heldPlaneGo.SetActive(false);
            if (_s1TrajLine != null) _s1TrajLine.gameObject.SetActive(false);
            if (_s1RecoilRing != null) _s1RecoilRing.SetActive(false);
            if (_s1LockRing != null) _s1LockRing.SetActive(false);
            if (_glideLandRing != null) _glideLandRing.SetActive(false);
            if (_soarDiveRing != null) _soarDiveRing.SetActive(false);
            if (_soarArcLine != null) _soarArcLine.gameObject.SetActive(false);

            for (int i = _activePlanes.Count - 1; i >= 0; i--)
                if (_activePlanes[i].go != null) Destroy(_activePlanes[i].go);
            _activePlanes.Clear();
        }

        // =====================================================================
        // IYoungstarSkillController INPUT ENTRY POINTS
        // =====================================================================

        public void TriggerSkillSlot(int slot)
        {
            if (slot == 1) ToggleEquipPaperPlane();
            else if (slot == 2) TryTriggerKiteGlide();
            else if (slot == 3) TryTriggerKiteSoar();
        }

        public void FireEquippedSkillPrimary()
        {
            if (_soarPhase == SoarPhase.Loop)
            {
                TryThrowSoarPaperPlane();
                return;
            }
            if (_paperPlaneEquipped && !IsFullBodyActionLocked)
            {
                CastSkill1PaperPlane();
            }
        }

        public void FireEquippedSkillSecondary()
        {
            if (_paperPlaneEquipped)
            {
                CancelEquip(true);
                return;
            }
            if (_glidePhase == GlidePhase.Launch || _glidePhase == GlidePhase.Loop)
            {
                BeginGlideLand();
                return;
            }
            if (_soarPhase == SoarPhase.Ascent || _soarPhase == SoarPhase.Loop)
            {
                BeginSoarLand();
            }
        }

        public void CancelEquip(bool playReturnIdle)
        {
            if (!_paperPlaneEquipped) return;
            _paperPlaneEquipped = false;
            _wasUpperBodyEquip = false;
            _s1PreviewLockedBot = null;
            if (_heldPlaneGo != null) _heldPlaneGo.SetActive(false);
            if (_s1TrajLine != null) _s1TrajLine.gameObject.SetActive(false);
            if (_s1RecoilRing != null) _s1RecoilRing.SetActive(false);
            if (_s1LockRing != null) _s1LockRing.SetActive(false);
            ActivePromptBanner = "";

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                if (_anim.layerCount > 1)
                    TryCrossFade("UpperEmpty", 0.08f, 1);
                if (playReturnIdle && !IsFullBodyActionLocked)
                    TryCrossFade("Idle", 0.10f, 0);
            }
        }

        public bool TryDriveExclusiveSkillCamera(Transform camTr, Camera cam) => false;

        public float GetSkillFovOffset() => _fovOffset;

        // =====================================================================
        // HOMING NEXT TIRADOR SHOT ON SARANGGOLA-MARKED BOTS!
        // =====================================================================

        public bool TryGetHomingTiradorTarget(Vector3 aimOrigin, Vector3 aimDir, out BlendTargetBot homingBot)
        {
            homingBot = null;
            Vector3 fwd = aimDir.sqrMagnitude > 1e-5f ? aimDir.normalized : transform.forward;
            float cosCone = Mathf.Cos(homingConeDeg * Mathf.Deg2Rad);

            BlendTargetBot bestInCone = null;
            float bestConeDot = cosCone;

            BlendTargetBot closestAny = null;
            float closestDistSq = homingMaxRange * homingMaxRange;

            for (int i = 0; i < BlendTargetBot.AllActive.Count; i++)
            {
                var bot = BlendTargetBot.AllActive[i];
                if (bot == null || !bot.IsAlive || !bot.IsMarkedByInggo) continue;

                Vector3 chest = bot.transform.position + Vector3.up * 0.62f;
                Vector3 toBot = chest - aimOrigin;
                float dSq = toBot.sqrMagnitude;
                if (dSq > homingMaxRange * homingMaxRange || dSq < 0.04f) continue;

                float d = Mathf.Sqrt(dSq);
                float dot = Vector3.Dot(toBot / d, fwd);
                if (dot >= bestConeDot)
                {
                    bestConeDot = dot;
                    bestInCone = bot;
                }
                if (dSq < closestDistSq)
                {
                    closestDistSq = dSq;
                    closestAny = bot;
                }
            }

            homingBot = bestInCone != null ? bestInCone : closestAny;
            return homingBot != null;
        }

        public void OnTiradorShotFired(SlingshotProjectile proj, BlendTargetBot homingBot)
        {
            if (proj == null || homingBot == null || !homingBot.IsAlive || !homingBot.IsMarkedByInggo) return;
            proj.homingTarget = homingBot;
            proj.homingTurnDegPerSec = 560f;
            proj.homingTrailColor = new Color(1.00f, 0.84f, 0.28f, 0.98f); // Bright sunlit sky-gold trail!
        }

        public void OnTiradorHitBot(BlendTargetBot bot, float damage)
        {
            if (_processingMarkPop || bot == null || !bot.IsMarkedByInggo) return;
            _processingMarkPop = true;
            try
            {
                bot.ClearSaranggolaMark();
                InggoVFXFactory.ClearInggoTargetMark(bot);

                Vector3 popPos = bot.transform.position + Vector3.up * 0.72f;
                if (bot.IsAlive)
                    bot.ApplyDamage(homingBonusDamage, popPos, transform.forward);

                InggoVFXFactory.SpawnPaperBurstImpact(popPos);
                PlaytestHitmarker.Trigger(InggoVFXFactory.ColSunGold, !bot.IsAlive);
                InggoAudioSynth.PlayHomingLockPop(_audio);
                ShowToast($"HOMING BREEZE POP! +{Mathf.RoundToInt(homingBonusDamage)} BONUS DMG", 1.8f);
            }
            finally
            {
                _processingMarkPop = false;
            }
        }

        // =====================================================================
        // MOBILE-FIRST HUD & ACTION OVERRIDES
        // =====================================================================

        public YoungstarSkillSlotHUD GetSkillSlotHUD(int slot)
        {
            if (slot == 1)
            {
                float cd = Mathf.Max(0f, _s1ReadyAt - Time.time);
                bool anyMarked = HasAnyMarkedBot();
                string sub = _paperPlaneEquipped
                    ? "LMB · THROW"
                    : (anyMarked ? "MARKED!" : (cd > 0.05f ? $"{cd:0.0}s" : "Z · MARK +4m"));
                string tag = _paperPlaneEquipped ? "AIMING" : (anyMarked ? "MARKED!" : "PLANE");
                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "Z",
                    title = "PAPER PLANE",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_paper_habulan",
                    accentColor = anyMarked ? InggoVFXFactory.ColSunGold : InggoVFXFactory.ColSkyCerulean,
                    isActiveOrHot = _paperPlaneEquipped || anyMarked || _recoilActive,
                    isOnCooldown = cd > 0.05f && !_paperPlaneEquipped
                };
            }
            if (slot == 2)
            {
                bool gliding = _glidePhase != GlidePhase.None;
                string sub = gliding
                    ? "GLIDING!"
                    : (_glideCharges > 0 ? $"{_glideCharges} CHG" : $"{_glideRechargeTimer:0.0}s");
                string tag = gliding ? "LAND" : $"{_glideCharges} CHG";
                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "C",
                    title = "KITE GLIDE",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_saranggola",
                    accentColor = new Color(0.28f, 0.94f, 0.86f, 1f),
                    isActiveOrHot = gliding,
                    isOnCooldown = _glideCharges <= 0 && !gliding
                };
            }
            else
            {
                bool soaring = _soarPhase != SoarPhase.None;
                float cd = Mathf.Max(0f, _ultReadyAt - Time.time);
                string sub = soaring
                    ? $"{_soarPlanesLeft} PLANES"
                    : (cd > 0.05f ? $"{cd:0.0}s" : "X · 5 PLANES");
                string tag = soaring ? $"{_soarPlanesLeft} LEFT" : "SOAR!";
                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "X",
                    title = "KITE SOAR",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_lipad_sipa",
                    accentColor = InggoVFXFactory.ColSunGold,
                    isActiveOrHot = soaring,
                    isOnCooldown = cd > 0.05f && !soaring
                };
            }
        }

        public YoungstarMobileActionOverrides GetMobileActionOverrides()
        {
            if (_paperPlaneEquipped)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "THROW",
                    fireRingColor = InggoVFXFactory.ColSkyCerulean,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = InggoVFXFactory.ColPaperCoral
                };
            }
            if (_glidePhase == GlidePhase.Launch || _glidePhase == GlidePhase.Loop)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = false,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "LAND",
                    secondaryRingColor = InggoVFXFactory.ColSunGold
                };
            }
            if (_soarPhase == SoarPhase.Ascent || _soarPhase == SoarPhase.Loop)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = $"FIRE ({_soarPlanesLeft})",
                    fireRingColor = InggoVFXFactory.ColSunGold,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "LAND",
                    secondaryRingColor = InggoVFXFactory.ColPaperCoral
                };
            }
            return default;
        }

        // =====================================================================
        // SKILL 1 [Z]: PAPER PLANE TOSS (10m MARK + 4m RECOIL!)
        // =====================================================================

        private void ToggleEquipPaperPlane()
        {
            if (IsFullBodyActionLocked) return;
            if (_paperPlaneEquipped)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _s1ReadyAt) return;

            _paperPlaneEquipped = true;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();
            if (_heldPlaneGo != null) _heldPlaneGo.SetActive(true);
            if (_s1TrajLine != null) _s1TrajLine.gameObject.SetActive(true);
            if (_s1RecoilRing != null) _s1RecoilRing.SetActive(true);

            InggoAudioSynth.PlayPaperEquip(_audio);
            TryCrossFade("PaperPlane_Equip", 0.05f, 0);
            TryCrossFade("PaperPlane_Equip", 0.05f, 1);
            UpdateSkill1DualPreview();
        }

        private void CastSkill1PaperPlane()
        {
            GetAimRay(out Vector3 aimOrigin, out Vector3 aimDir);
            Vector3 flatFwd = Vector3.ProjectOnPlane(aimDir, Vector3.up);
            if (flatFwd.sqrMagnitude < 1e-4f) flatFwd = transform.forward;
            flatFwd.Normalize();

            // Clear equip & start cooldown
            _paperPlaneEquipped = false;
            _wasUpperBodyEquip = false;
            _s1PreviewLockedBot = null;
            if (_heldPlaneGo != null) _heldPlaneGo.SetActive(false);
            if (_s1TrajLine != null) _s1TrajLine.gameObject.SetActive(false);
            if (_s1RecoilRing != null) _s1RecoilRing.SetActive(false);
            if (_s1LockRing != null) _s1LockRing.SetActive(false);

            _s1ReadyAt = Time.time + paperPlaneCooldown;
            _hideSlingshotUntil = Time.time + _recoilTotalLock + 0.08f;

            // Face aim direction cleanly
            transform.rotation = Quaternion.LookRotation(flatFwd, Vector3.up);

            // Launch Skill 1 Paper Plane forward 10m!
            Vector3 launchOrigin = _boneHandR != null
                ? _boneHandR.position + flatFwd * 0.14f
                : transform.position + Vector3.up * 0.78f + flatFwd * 0.35f;

            // Converge plane velocity slightly toward camera crosshair target within 10m for crisp TPS accuracy
            Vector3 targetPt = aimOrigin + aimDir * paperPlaneRange;
            if (Physics.SphereCast(aimOrigin + aimDir * 0.5f, 0.24f, aimDir, out RaycastHit aimHit, paperPlaneRange + 3f, environmentMask | (1 << 11), QueryTriggerInteraction.Ignore))
                targetPt = aimHit.point;
            Vector3 planeDir = (targetPt - launchOrigin);
            if (planeDir.sqrMagnitude < 0.04f || Vector3.Dot(planeDir.normalized, aimDir) < 0.55f)
                planeDir = aimDir;
            planeDir.Normalize();

            SpawnSkill1FlyingPlane(launchOrigin, planeDir);

            // Start 4.0m backward recoil glide + gust burst!
            _recoilActive = true;
            _recoilElapsed = 0f;
            _recoilPrevProg = 0f;
            _recoilBaseY = transform.position.y;
            _recoilDirWorld = -flatFwd;

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                if (_anim.layerCount > 1) _anim.SetLayerWeight(1, 0f);
                TryCrossFade("PaperPlane_ThrowRecoil", 0.04f, 0);
            }

            InggoVFXFactory.SpawnRecoilGustBurst(transform.position + Vector3.up * 0.62f + flatFwd * 0.18f, _recoilDirWorld);
            if (_kiteReelAnim != null) _kiteReelAnim.PulseTugBurst(440f, 0.26f);
            InggoAudioSynth.PlayPaperThrow(_audio);
        }

        private void SpawnSkill1FlyingPlane(Vector3 origin, Vector3 dir)
        {
            var planeGo = InggoVFXFactory.SpawnPaperPlane(null);
            planeGo.transform.position = origin;
            planeGo.transform.rotation = Quaternion.LookRotation(dir, Vector3.up);
            InggoVFXFactory.AddPaperPlaneSlipstreamTrail(planeGo);

            _activePlanes.Add(new ActivePaperPlane
            {
                go = planeGo,
                isUltDive = false,
                startPos = origin,
                dir = dir,
                speed = paperPlaneSpeed,
                maxRange = paperPlaneRange,
                traveled = 0f,
                elapsed = 0f,
                duration = paperPlaneRange / Mathf.Max(5f, paperPlaneSpeed) + 0.05f,
                damage = 0f,
                burstRadius = 0f,
                wobbleSeed = Random.Range(0f, Mathf.PI * 2f)
            });
        }

        private void UpdateSkill1DualPreview()
        {
            GetAimRay(out Vector3 aimOrigin, out Vector3 aimDir);
            Vector3 flatFwd = Vector3.ProjectOnPlane(aimDir, Vector3.up);
            if (flatFwd.sqrMagnitude < 1e-4f) flatFwd = transform.forward;
            flatFwd.Normalize();

            Vector3 startPt = _boneHandR != null
                ? _boneHandR.position
                : transform.position + Vector3.up * 0.78f + flatFwd * 0.28f;

            // 1. Forward 10m trajectory check for first BlendTargetBot or wall
            Vector3 endPt = startPt + aimDir * paperPlaneRange;
            BlendTargetBot lockedBot = null;

            if (Physics.SphereCast(startPt, 0.34f, aimDir, out RaycastHit hit, paperPlaneRange, environmentMask | (1 << 11), QueryTriggerInteraction.Ignore))
            {
                endPt = hit.point;
                var bot = hit.collider != null ? hit.collider.GetComponentInParent<BlendTargetBot>() : null;
                if (bot != null && bot.IsAlive)
                    lockedBot = bot;
            }

            // Secondary gentle bot-assist check along the 10m path if camera ray passed right past shoulder
            if (lockedBot == null)
            {
                float bestAlong = Vector3.Distance(startPt, endPt);
                for (int i = 0; i < BlendTargetBot.AllActive.Count; i++)
                {
                    var bot = BlendTargetBot.AllActive[i];
                    if (bot == null || !bot.IsAlive) continue;
                    Vector3 chest = bot.transform.position + Vector3.up * 0.62f;
                    Vector3 rel = chest - startPt;
                    float along = Vector3.Dot(rel, aimDir);
                    if (along < 0.4f || along > bestAlong) continue;
                    Vector3 perp = rel - aimDir * along;
                    if (perp.sqrMagnitude <= 0.55f * 0.55f)
                    {
                        bestAlong = along;
                        lockedBot = bot;
                        endPt = chest;
                    }
                }
            }

            _s1PreviewLockedBot = lockedBot;
            bool hasLock = lockedBot != null;

            if (_s1TrajLine != null)
            {
                ApplyLineGradient(
                    _s1TrajLine,
                    hasLock ? InggoVFXFactory.ColSunGold : InggoVFXFactory.ColSkyCerulean,
                    hasLock ? InggoVFXFactory.ColCreamGold : InggoVFXFactory.ColSkyBright,
                    hasLock ? 0.96f : 0.86f);
                Vector3 right = Vector3.Cross(Vector3.up, aimDir);
                if (right.sqrMagnitude < 1e-4f) right = transform.right;
                right.Normalize();
                for (int i = 0; i < _s1LinePts.Length; i++)
                {
                    float u = i / (float)(_s1LinePts.Length - 1);
                    Vector3 p = Vector3.Lerp(startPt, endPt, u);
                    // Subtle breezy S-float along the preview ribbon
                    float wave = Mathf.Sin(u * Mathf.PI) * 0.14f;
                    p += Vector3.up * (wave + 0.04f * Mathf.Sin(u * Mathf.PI * 2f - Time.time * 5f));
                    p += right * (Mathf.Sin(u * Mathf.PI * 2f - Time.time * 4f) * 0.05f * Mathf.Sin(u * Mathf.PI));
                    _s1LinePts[i] = p;
                }
                _s1TrajLine.SetPositions(_s1LinePts);
            }

            if (_s1LockRing != null)
            {
                _s1LockRing.SetActive(hasLock);
                if (hasLock)
                    _s1LockRing.transform.position = SnapToGround(lockedBot.transform.position) + Vector3.up * 0.02f;
            }

            // 2. Backward 4.0m recoil landing ring (respecting walls & snapped cleanly to walkable floor!)
            if (_s1RecoilRing != null)
            {
                Vector3 backDir = -flatFwd;
                float safeDist = recoilDistance;
                Vector3 probeOrigin = transform.position + Vector3.up * 0.48f;
                if (Physics.SphereCast(probeOrigin, 0.28f, backDir, out RaycastHit wallHit, recoilDistance, WallOnlyMask, QueryTriggerInteraction.Ignore))
                    safeDist = Mathf.Max(0.25f, wallHit.distance - 0.26f);

                Vector3 recoilLand = SnapToGround(transform.position + backDir * safeDist);
                _s1RecoilRing.transform.position = recoilLand + Vector3.up * 0.02f;
            }
        }

        private void TickSkill1Recoil(float dt)
        {
            if (!_recoilActive) return;
            _recoilElapsed += dt;

            float uMove = Mathf.Clamp01(_recoilElapsed / Mathf.Max(0.15f, recoilDuration));
            float prog = 1f - Mathf.Pow(1f - uMove, 2.2f);
            float stepH = (prog - _recoilPrevProg) * recoilDistance;
            _recoilPrevProg = prog;

            Vector3 moveDelta;
            if (uMove < 1f)
            {
                float hopY = Mathf.Sin(uMove * Mathf.PI) * recoilHopHeight;
                float wantY = _recoilBaseY + hopY;
                moveDelta = _recoilDirWorld * stepH + Vector3.up * (wantY - transform.position.y);
            }
            else
            {
                // Settle softly onto floor during final recovery frames
                float downPull = (_cc != null && _cc.isGrounded) ? -2.2f * dt : -14f * dt;
                moveDelta = Vector3.up * downPull;
            }

            MoveSafeCC(moveDelta);

            if (_recoilElapsed >= _recoilTotalLock)
            {
                _recoilActive = false;
                TryCrossFade("Idle", 0.12f, 0);
            }
        }

        // =====================================================================
        // SKILL 2 [C]: KITE GLIDE (2 CHARGES, 8.0m STEERABLE PARAGLIDE!)
        // =====================================================================

        private void TryTriggerKiteGlide()
        {
            if (_glidePhase == GlidePhase.Launch || _glidePhase == GlidePhase.Loop)
            {
                BeginGlideLand();
                return;
            }
            if (IsFullBodyActionLocked || _glideCharges <= 0) return;

            CancelEquip(false);

            _glideCharges--;
            if (_glideRechargeTimer <= 0.001f)
                _glideRechargeTimer = kiteGlideRechargeTime;

            float yaw = tps != null ? tps.CurrentYaw : transform.eulerAngles.y;
            _glideYaw = yaw;
            _glidePrevCamYaw = yaw;
            _glideStartY = transform.position.y;
            _glidePeakLift = ComputeSafeCeilingHeadroom(transform.position, kiteGlideLiftHeight);
            _glideDistTraveled = 0f;
            _glideCurrentSteer = 0f;
            _glideBankState = 0;
            _glidePhase = GlidePhase.Launch;
            _glidePhaseTimer = 0f;

            transform.rotation = Quaternion.Euler(0f, _glideYaw, 0f);
            if (_kiteGo != null) _kiteGo.SetActive(true);
            if (_glideLandRing != null) _glideLandRing.SetActive(true);
            if (_kiteAeroFlex != null) _kiteAeroFlex.TriggerHeleHeleTug(1.15f);
            if (_kiteReelAnim != null) _kiteReelAnim.PulseTugBurst(780f, 0.30f);

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                if (_anim.layerCount > 1) _anim.SetLayerWeight(1, 0f);
                TryCrossFade("KiteGlide_Launch", 0.05f, 0);
            }

            InggoVFXFactory.SpawnThermalUpdraft(transform.position, 0.85f);
            InggoAudioSynth.PlayKiteLaunch(_audio);
            InggoAudioSynth.PlayKareteReelRatchet(_audio, 0.40f);
        }

        private void BeginGlideLand()
        {
            if (_glidePhase == GlidePhase.Land || _glidePhase == GlidePhase.None) return;
            _glidePhase = GlidePhase.Land;
            _glidePhaseTimer = 0f;
            _glideCurrentSteer = 0f;
            if (_glideLandRing != null) _glideLandRing.SetActive(false);
            if (_kiteReelAnim != null) _kiteReelAnim.PulseTugBurst(-920f, 0.34f);
            TryCrossFade("KiteGlide_Land", 0.06f, 0);
            InggoAudioSynth.PlayKiteLand(_audio);
            InggoAudioSynth.PlayKareteReelRatchet(_audio, 0.34f);
        }

        private void TickKiteGlide(float dt)
        {
            if (_glidePhase == GlidePhase.None) return;
            _glidePhaseTimer += dt;

            if (_glidePhase == GlidePhase.Launch)
            {
                float u = Mathf.Clamp01(_glidePhaseTimer / Mathf.Max(0.10f, kiteGlideLaunchDur));
                float launchDist = kiteGlideDistance * 0.16f;
                float stepFwd = (launchDist / Mathf.Max(0.10f, kiteGlideLaunchDur)) * dt;
                float wantY = _glideStartY + Mathf.SmoothStep(0f, _glidePeakLift, u);

                Vector3 fwd = Quaternion.Euler(0f, _glideYaw, 0f) * Vector3.forward;
                MoveSafeCC(fwd * stepFwd + Vector3.up * (wantY - transform.position.y));
                _glideDistTraveled += stepFwd;
                UpdateGlideLandPreview(fwd);

                if (_glidePhaseTimer >= kiteGlideLaunchDur)
                {
                    _glidePhase = GlidePhase.Loop;
                    _glidePhaseTimer = 0f;
                    _glideBankState = 0;
                    TryCrossFade("KiteGlide_Loop", 0.08f, 0);
                }
            }
            else if (_glidePhase == GlidePhase.Loop)
            {
                float u = Mathf.Clamp01(_glidePhaseTimer / Mathf.Max(0.25f, kiteGlideLoopDur));

                // Responsive steering from A/D (or mobile joystick) + gentle camera turn tracking!
                Vector2 mv = ReadRawMoveInput();
                float camYaw = tps != null ? tps.CurrentYaw : _glideYaw;
                float camDelta = Mathf.DeltaAngle(_glidePrevCamYaw, camYaw);
                _glidePrevCamYaw = camYaw;

                float camSteer = Mathf.Clamp(camDelta / Mathf.Max(0.004f, dt) / 95f, -1f, 1f);
                float steer = Mathf.Clamp(mv.x + camSteer * 0.55f, -1f, 1f);
                _glideCurrentSteer = steer;

                _glideYaw += (mv.x * 74f * dt) + camDelta * 0.65f;
                transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.Euler(0f, _glideYaw, 0f), dt * 14f);

                // Drive crisp TPS-readable BankL / Loop / BankR animations + Filipino hele-hele tug burst on bank shifts!
                int wantBank = steer < -0.22f ? -1 : (steer > 0.22f ? 1 : 0);
                if (wantBank != _glideBankState)
                {
                    _glideBankState = wantBank;
                    string bankClip = wantBank < 0 ? "KiteGlide_BankL" : (wantBank > 0 ? "KiteGlide_BankR" : "KiteGlide_Loop");
                    TryCrossFade(bankClip, 0.10f, 0);
                    if (wantBank != 0)
                    {
                        if (_kiteAeroFlex != null) _kiteAeroFlex.TriggerHeleHeleTug(0.65f);
                        if (_kiteReelAnim != null) _kiteReelAnim.PulseTugBurst(480f, 0.20f);
                    }
                }

                // Cover remaining horizontal distance (~6.72m) with smooth buoyant glide arc back toward ground
                float loopDist = kiteGlideDistance * 0.84f;
                float spd = loopDist / Mathf.Max(0.25f, kiteGlideLoopDur);
                float stepFwd = spd * dt;
                Vector3 fwd = Quaternion.Euler(0f, _glideYaw, 0f) * Vector3.forward;

                // Gentle lift arch peaking at u=0.15 then gliding softly down toward floor
                float targetHeightOffset = _glidePeakLift * (1f - Mathf.Pow(u, 1.35f) * 0.88f);
                float wantY = _glideStartY + targetHeightOffset;
                float dy = wantY - transform.position.y;
                // Keep vertical motion smooth even when gliding over ledges/stairs
                dy = Mathf.Clamp(dy, -5.5f * dt, 5.5f * dt);

                MoveSafeCC(fwd * stepFwd + Vector3.up * dy);
                _glideDistTraveled += stepFwd;
                UpdateGlideLandPreview(fwd);

                bool hitFloorEarly = _glidePhaseTimer > 0.36f &&
                                     Physics.Raycast(transform.position + Vector3.up * 0.25f, Vector3.down, 0.42f, WallOnlyMask, QueryTriggerInteraction.Ignore);

                if (_glidePhaseTimer >= kiteGlideLoopDur || _glideDistTraveled >= kiteGlideDistance || hitFloorEarly)
                {
                    BeginGlideLand();
                }
            }
            else if (_glidePhase == GlidePhase.Land)
            {
                float u = Mathf.Clamp01(_glidePhaseTimer / Mathf.Max(0.15f, kiteGlideLandDur));
                // Brief athletic heel-skid deceleration forward while staying cleanly grounded!
                float skidSpeed = Mathf.Lerp(2.4f, 0f, u);
                Vector3 fwd = transform.forward;
                float downPull = (_cc != null && _cc.isGrounded) ? -2.4f : -12.5f;
                MoveSafeCC((fwd * skidSpeed + Vector3.up * downPull) * dt);

                if (_glidePhaseTimer >= kiteGlideLandDur)
                {
                    _glidePhase = GlidePhase.None;
                    if (_kiteGo != null) _kiteGo.SetActive(false);
                    TryCrossFade("Idle", 0.12f, 0);
                }
            }
        }

        private void UpdateGlideLandPreview(Vector3 fwd)
        {
            if (_glideLandRing == null) return;
            float rem = Mathf.Max(0.35f, kiteGlideDistance - _glideDistTraveled);
            float safeRem = rem;
            if (Physics.SphereCast(transform.position + Vector3.up * 0.45f, 0.28f, fwd, out RaycastHit wHit, rem, WallOnlyMask, QueryTriggerInteraction.Ignore))
                safeRem = Mathf.Max(0.25f, wHit.distance - 0.26f);
            Vector3 landPos = SnapToGround(transform.position + fwd * safeRem);
            _glideLandRing.transform.position = landPos + Vector3.up * 0.02f;
        }

        // =====================================================================
        // ULTIMATE [X]: KITE SOAR (+3.3m, 8.0s OVERWATCH, 5 DIVING PAPER PLANES!)
        // =====================================================================

        private void TryTriggerKiteSoar()
        {
            if (_soarPhase == SoarPhase.Ascent || _soarPhase == SoarPhase.Loop)
            {
                BeginSoarLand();
                return;
            }
            if (IsFullBodyActionLocked || Time.time < _ultReadyAt) return;

            CancelEquip(false);

            _soarPhase = SoarPhase.Ascent;
            _soarPhaseTimer = 0f;
            _soarLoopTimer = 0f;
            _soarBaseY = transform.position.y;
            _soarTargetLift = ComputeSafeCeilingHeadroom(transform.position, ultAscentHeight);
            _soarCruiseY = _soarBaseY + _soarTargetLift;
            _soarPlanesLeft = ultMaxPlanes;
            _soarNextThrowAt = 0f;
            _soarThrowRecoverAt = 0f;
            _soarInThrowAnim = false;
            _soarFinalePending = false;
            _soarLandTouchdownAudioPlayed = false;

            float yaw = tps != null ? tps.CurrentYaw : transform.eulerAngles.y;
            transform.rotation = Quaternion.Euler(0f, yaw, 0f);

            if (_kiteGo != null) _kiteGo.SetActive(true);
            if (_heldPlaneGo != null) _heldPlaneGo.SetActive(false);
            _soarCurrentSteer = 0f;
            if (_kiteAeroFlex != null) _kiteAeroFlex.TriggerHeleHeleTug(1.40f);
            if (_kiteReelAnim != null) _kiteReelAnim.PulseTugBurst(1040f, 0.52f);

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                if (_anim.layerCount > 1) _anim.SetLayerWeight(1, 0f);
                TryCrossFade("KiteSoar_Ascent", 0.05f, 0);
            }

            InggoVFXFactory.SpawnThermalUpdraft(transform.position, 1.35f);
            InggoAudioSynth.PlayThermalUpdraft(_audio);
            InggoAudioSynth.PlayKareteReelRatchet(_audio, 0.48f);
        }

        private void TryThrowSoarPaperPlane()
        {
            if (_soarPhase != SoarPhase.Loop || _soarPlanesLeft <= 0 || _soarFinalePending || Time.time < _soarNextThrowAt)
                return;

            _soarPlanesLeft--;
            bool isFinale = _soarPlanesLeft <= 0;
            _soarNextThrowAt = Time.time + ultThrowCadence;
            _soarInThrowAnim = true;
            _soarFinalePending = isFinale;
            _soarThrowRecoverAt = Time.time + (isFinale ? 0.50f : 0.30f);

            if (_heldPlaneGo != null) _heldPlaneGo.SetActive(false);
            if (_kiteAeroFlex != null) _kiteAeroFlex.TriggerHeleHeleTug(isFinale ? 1.15f : 0.72f);
            if (_kiteReelAnim != null) _kiteReelAnim.PulseTugBurst(isFinale ? 680f : 420f, 0.22f);
            TryCrossFade(isFinale ? "KiteSoar_ThrowFinale" : "KiteSoar_ThrowR", 0.04f, 0);
            InggoAudioSynth.PlayPaperThrow(_audio);

            UpdateSoarDiveReticle();
            Vector3 launchOrigin = _boneHandR != null
                ? _boneHandR.position
                : transform.position + Vector3.up * 0.85f + transform.right * 0.28f;
            SpawnUltDivingPlane(launchOrigin, _soarTargetPoint);
        }

        private void SpawnUltDivingPlane(Vector3 origin, Vector3 target)
        {
            Vector3 toTarget = target - origin;
            float dist = Mathf.Max(0.8f, toTarget.magnitude);
            Vector3 dir = toTarget / dist;

            var planeGo = InggoVFXFactory.SpawnPaperPlane(null);
            planeGo.transform.position = origin;
            planeGo.transform.rotation = Quaternion.LookRotation(dir, Vector3.up);
            planeGo.transform.localScale = Vector3.one * 1.18f;
            InggoVFXFactory.AddPaperPlaneSlipstreamTrail(planeGo);

            _activePlanes.Add(new ActivePaperPlane
            {
                go = planeGo,
                isUltDive = true,
                startPos = origin,
                targetPos = target,
                dir = dir,
                speed = ultPlaneDiveSpeed,
                maxRange = dist + 2f,
                traveled = 0f,
                elapsed = 0f,
                duration = Mathf.Clamp(dist / Mathf.Max(10f, ultPlaneDiveSpeed), 0.14f, 1.15f),
                arcLift = Mathf.Clamp(dist * 0.09f, 0.35f, 1.65f),
                damage = ultPlaneDamage,
                burstRadius = ultPlaneBurstRadius,
                wobbleSeed = Random.Range(0f, Mathf.PI * 2f)
            });
        }

        private void BeginSoarLand()
        {
            if (_soarPhase == SoarPhase.Land || _soarPhase == SoarPhase.None) return;
            _soarPhase = SoarPhase.Land;
            _soarPhaseTimer = 0f;
            _soarInThrowAnim = false;
            _soarFinalePending = false;
            _soarCurrentSteer = 0f;
            _ultReadyAt = Time.time + ultCooldown;

            if (_heldPlaneGo != null) _heldPlaneGo.SetActive(false);
            if (_soarDiveRing != null) _soarDiveRing.SetActive(false);
            if (_soarArcLine != null) _soarArcLine.gameObject.SetActive(false);
            if (_kiteReelAnim != null) _kiteReelAnim.PulseTugBurst(-1080f, 0.45f);
            InggoAudioSynth.PlayKareteReelRatchet(_audio, 0.40f);

            TryCrossFade("KiteSoar_Land", 0.08f, 0);
        }

        private void TickKiteSoar(float dt)
        {
            if (_soarPhase == SoarPhase.None) return;
            _soarPhaseTimer += dt;

            float camYaw = tps != null ? tps.CurrentYaw : transform.eulerAngles.y;

            if (_soarPhase == SoarPhase.Ascent)
            {
                float u = Mathf.Clamp01(_soarPhaseTimer / Mathf.Max(0.20f, ultAscentDur));
                float ease = 1f - Mathf.Pow(1f - u, 2.4f);
                float wantY = _soarBaseY + _soarTargetLift * ease;

                Vector2 mv = ReadRawMoveInput();
                Quaternion yawQ = Quaternion.Euler(0f, camYaw, 0f);
                Vector3 steerHoriz = (yawQ * new Vector3(mv.x, 0f, mv.y));
                if (steerHoriz.sqrMagnitude > 1f) steerHoriz.Normalize();

                transform.rotation = Quaternion.Slerp(transform.rotation, yawQ, dt * 10f);
                MoveSafeCC(steerHoriz * (ultSteerSpeed * 0.42f * dt) + Vector3.up * (wantY - transform.position.y));

                if (_soarPhaseTimer >= ultAscentDur)
                {
                    _soarPhase = SoarPhase.Loop;
                    _soarPhaseTimer = 0f;
                    _soarLoopTimer = 0f;
                    _soarCruiseY = transform.position.y;
                    if (_heldPlaneGo != null && _soarPlanesLeft > 0) _heldPlaneGo.SetActive(true);
                    if (_soarDiveRing != null) _soarDiveRing.SetActive(true);
                    if (_soarArcLine != null) _soarArcLine.gameObject.SetActive(true);
                    TryCrossFade("KiteSoar_Loop", 0.08f, 0);
                }
            }
            else if (_soarPhase == SoarPhase.Loop)
            {
                _soarLoopTimer += dt;

                // Gentle WASD/joystick aerial glide steering (3.8 m/s, wall-safe!)
                Vector2 mv = ReadRawMoveInput();
                _soarCurrentSteer = Mathf.Clamp(mv.x, -1f, 1f);
                Quaternion yawQ = Quaternion.Euler(0f, camYaw, 0f);
                Vector3 horiz = yawQ * new Vector3(mv.x, 0f, mv.y);
                if (horiz.sqrMagnitude > 1f) horiz.Normalize();

                transform.rotation = Quaternion.Slerp(transform.rotation, yawQ, dt * 12f);

                float bobY = _soarCruiseY + Mathf.Sin(Time.time * 2.8f) * 0.11f;
                MoveSafeCC(horiz * (ultSteerSpeed * dt) + Vector3.up * Mathf.Clamp(bobY - transform.position.y, -4f * dt, 4f * dt));

                UpdateSoarDiveReticle();

                if (_soarInThrowAnim && Time.time >= _soarThrowRecoverAt)
                {
                    _soarInThrowAnim = false;
                    if (_soarFinalePending)
                    {
                        BeginSoarLand();
                        return;
                    }
                    if (_heldPlaneGo != null && _soarPlanesLeft > 0) _heldPlaneGo.SetActive(true);
                    TryCrossFade("KiteSoar_Loop", 0.08f, 0);
                }

                if (_soarLoopTimer >= ultSoarDuration && !_soarFinalePending)
                {
                    BeginSoarLand();
                }
            }
            else if (_soarPhase == SoarPhase.Land)
            {
                // Swooping descent safely down to ground, then crisp landing settle!
                Vector3 fwd = transform.forward;
                bool isGrounded = (_cc != null && _cc.isGrounded) ||
                                  Physics.Raycast(transform.position + Vector3.up * 0.25f, Vector3.down, 0.36f, WallOnlyMask, QueryTriggerInteraction.Ignore);

                if (isGrounded && !_soarLandTouchdownAudioPlayed)
                {
                    _soarLandTouchdownAudioPlayed = true;
                    InggoAudioSynth.PlayKiteLand(_audio);
                }

                float swoopFwd = isGrounded ? Mathf.Lerp(1.6f, 0f, Mathf.Clamp01(_soarPhaseTimer / 0.55f)) : 2.6f;
                float fallSpd = isGrounded ? -2.4f : -10.8f;
                MoveSafeCC((fwd * swoopFwd + Vector3.up * fallSpd) * dt);

                bool done = (isGrounded && _soarPhaseTimer >= ultLandMinDur) || _soarPhaseTimer >= 0.85f;
                if (done)
                {
                    _soarPhase = SoarPhase.None;
                    if (_kiteGo != null) _kiteGo.SetActive(false);
                    TryCrossFade("Idle", 0.12f, 0);
                }
            }
        }

        private void UpdateSoarDiveReticle()
        {
            GetAimRay(out Vector3 aimOrigin, out Vector3 aimDir);
            float startOff = Mathf.Max(0f, Vector3.Dot(transform.position - aimOrigin, aimDir)) + 0.55f;
            Ray ray = new Ray(aimOrigin + aimDir * startOff, aimDir);

            Vector3 target;
            if (Physics.Raycast(ray, out RaycastHit hit, ultAimMaxRange + 6f, environmentMask | (1 << 11), QueryTriggerInteraction.Ignore))
            {
                Vector3 flatDelta = Vector3.ProjectOnPlane(hit.point - transform.position, Vector3.up);
                if (flatDelta.magnitude > ultAimMaxRange)
                    target = SnapToGround(transform.position + flatDelta.normalized * ultAimMaxRange);
                else
                    target = hit.point;
            }
            else
            {
                Vector3 flatFwd = Vector3.ProjectOnPlane(aimDir, Vector3.up);
                if (flatFwd.sqrMagnitude < 1e-4f) flatFwd = transform.forward;
                flatFwd.Normalize();
                target = SnapToGround(transform.position + flatFwd * Mathf.Min(ultAimMaxRange, 14.5f));
            }

            _soarTargetPoint = target;

            if (_soarDiveRing != null)
                _soarDiveRing.transform.position = _soarTargetPoint + Vector3.up * 0.03f;

            if (_soarArcLine != null)
            {
                Vector3 p0 = _boneHandR != null
                    ? _boneHandR.position
                    : transform.position + Vector3.up * 0.85f + transform.right * 0.25f;
                float dist = Vector3.Distance(p0, _soarTargetPoint);
                float lift = Mathf.Clamp(dist * 0.09f, 0.35f, 1.65f);
                for (int i = 0; i < _soarLinePts.Length; i++)
                {
                    float u = i / (float)(_soarLinePts.Length - 1);
                    Vector3 p = Vector3.Lerp(p0, _soarTargetPoint, u);
                    p.y += Mathf.Sin(u * Mathf.PI) * lift;
                    _soarLinePts[i] = p;
                }
                _soarArcLine.SetPositions(_soarLinePts);
            }
        }

        // =====================================================================
        // FLYING PAPER PLANES UPDATE (SKILL 1 MARK + ULTIMATE 20-DMG DIVE BURST)
        // =====================================================================

        private void TickActivePaperPlanes(float dt)
        {
            for (int i = _activePlanes.Count - 1; i >= 0; i--)
            {
                var p = _activePlanes[i];
                if (p.go == null)
                {
                    _activePlanes.RemoveAt(i);
                    continue;
                }

                p.elapsed += dt;
                Vector3 prevPos = p.go.transform.position;
                Vector3 nextPos;

                if (p.isUltDive)
                {
                    float u = Mathf.Clamp01(p.elapsed / Mathf.Max(0.10f, p.duration));
                    nextPos = Vector3.Lerp(p.startPos, p.targetPos, u);
                    nextPos.y += Mathf.Sin(u * Mathf.PI) * p.arcLift;
                    Vector3 move = nextPos - prevPos;
                    float dist = move.magnitude;
                    Vector3 dir = dist > 1e-4f ? move / dist : p.dir;

                    // Orient nose smoothly along curved dive velocity with sleek ace-pilot wing bank + crisp paper flutter!
                    if (dist > 1e-4f)
                    {
                        float diveBank = Mathf.Sin(u * Mathf.PI * 1.55f + p.wobbleSeed) * 15.5f
                                       + Mathf.Sin(p.elapsed * 21f + p.wobbleSeed) * 2.4f;
                        p.go.transform.rotation = Quaternion.LookRotation(dir, Vector3.up) * Quaternion.Euler(0f, 0f, diveBank);
                    }

                    bool impacted = false;
                    Vector3 impactPos = nextPos;
                    if (dist > 1e-4f && Physics.SphereCast(prevPos, 0.28f, dir, out RaycastHit hit, dist + 0.06f, environmentMask | (1 << 11), QueryTriggerInteraction.Ignore))
                    {
                        impacted = true;
                        impactPos = hit.point;
                    }
                    else if (u >= 1f)
                    {
                        impacted = true;
                        impactPos = p.targetPos;
                    }

                    if (impacted)
                    {
                        TriggerUltPlaneBurstImpact(impactPos, dir, p.damage, p.burstRadius);
                        Destroy(p.go);
                        _activePlanes.RemoveAt(i);
                        continue;
                    }

                    p.go.transform.position = nextPos;
                }
                else
                {
                    // Skill 1 Paper Plane: crisp 20m/s forward flight up to 10.0m, marks first bot hit!
                    float stepDist = p.speed * dt;
                    nextPos = prevPos + p.dir * stepDist;
                    p.traveled += stepDist;

                    // Authentic folded Eroplanong Papel aerodynamic dart glide: graceful wing-bank carve + subtle paper-edge flutter!
                    float glidePitch = Mathf.Sin(p.elapsed * 6.5f + p.wobbleSeed) * 2.6f;
                    float glideBank  = Mathf.Sin(p.elapsed * 7.8f + p.wobbleSeed) * 11.5f
                                     + Mathf.Sin(p.elapsed * 19.5f + p.wobbleSeed * 1.7f) * 2.2f;
                    p.go.transform.rotation = Quaternion.LookRotation(p.dir, Vector3.up) *
                                              Quaternion.Euler(glidePitch, 0f, glideBank);

                    if (Physics.SphereCast(prevPos, 0.36f, p.dir, out RaycastHit hit, stepDist + 0.08f, environmentMask | (1 << 11), QueryTriggerInteraction.Ignore))
                    {
                        var bot = hit.collider != null ? hit.collider.GetComponentInParent<BlendTargetBot>() : null;
                        if (bot != null && bot.IsAlive)
                        {
                            OnSkill1PlaneHitBot(bot, hit.point);
                        }
                        else
                        {
                            InggoVFXFactory.SpawnPaperBurstImpact(hit.point);
                            InggoAudioSynth.PlayPaperImpactPop(_audio);
                        }
                        Destroy(p.go);
                        _activePlanes.RemoveAt(i);
                        continue;
                    }

                    // Fallback chest proximity catch in case plane skimmed right next to a moving bot's shoulder
                    BlendTargetBot grazedBot = FindBotNearSegment(prevPos, nextPos, 0.44f);
                    if (grazedBot != null)
                    {
                        OnSkill1PlaneHitBot(grazedBot, grazedBot.transform.position + Vector3.up * 0.65f);
                        Destroy(p.go);
                        _activePlanes.RemoveAt(i);
                        continue;
                    }

                    p.go.transform.position = nextPos;

                    if (p.traveled >= p.maxRange || p.elapsed >= p.duration)
                    {
                        InggoVFXFactory.SpawnPaperBurstImpact(nextPos);
                        InggoAudioSynth.PlayPaperImpactPop(_audio);
                        Destroy(p.go);
                        _activePlanes.RemoveAt(i);
                    }
                }
            }
        }

        private void OnSkill1PlaneHitBot(BlendTargetBot bot, Vector3 hitPos)
        {
            bot.TriggerSaranggolaMark(markDuration);
            InggoVFXFactory.ApplyInggoTargetMark(bot, markDuration);
            InggoVFXFactory.SpawnPaperBurstImpact(hitPos);
            PlaytestHitmarker.Trigger(InggoVFXFactory.ColSkyCerulean, false);
            InggoAudioSynth.PlayTargetMarkChime(_audio);
            ShowToast("MARKED! NEXT TIRADOR SHOT HOMES IN!", 2.2f);
        }

        private void TriggerUltPlaneBurstImpact(Vector3 impactPos, Vector3 diveDir, float damage, float radius)
        {
            InggoVFXFactory.SpawnPaperBurstImpact(impactPos);
            InggoAudioSynth.PlayPaperImpactPop(_audio);

            float rSq = radius * radius;
            bool hitAny = false;
            bool killedAny = false;
            for (int i = 0; i < BlendTargetBot.AllActive.Count; i++)
            {
                var bot = BlendTargetBot.AllActive[i];
                if (bot == null || !bot.IsAlive) continue;
                Vector3 botCenter = bot.transform.position + Vector3.up * 0.55f;
                Vector3 delta = botCenter - impactPos;
                // Generous vertical tolerance so ground impacts cleanly catch bots standing at impact radius!
                Vector2 flat = new Vector2(delta.x, delta.z);
                if (flat.sqrMagnitude <= rSq && Mathf.Abs(delta.y) <= 1.65f)
                {
                    bot.ApplyDamage(damage, botCenter, diveDir);
                    hitAny = true;
                    if (!bot.IsAlive) killedAny = true;
                }
            }
            if (hitAny)
                PlaytestHitmarker.Trigger(InggoVFXFactory.ColSunGold, killedAny);
        }

        private static BlendTargetBot FindBotNearSegment(Vector3 a, Vector3 b, float radius)
        {
            Vector3 seg = b - a;
            float segSq = seg.sqrMagnitude;
            float rSq = radius * radius;
            for (int i = 0; i < BlendTargetBot.AllActive.Count; i++)
            {
                var bot = BlendTargetBot.AllActive[i];
                if (bot == null || !bot.IsAlive) continue;
                Vector3 chest = bot.transform.position + Vector3.up * 0.62f;
                float t = segSq > 1e-6f ? Mathf.Clamp01(Vector3.Dot(chest - a, seg) / segSq) : 0f;
                Vector3 closest = a + seg * t;
                if ((chest - closest).sqrMagnitude <= rSq)
                    return bot;
            }
            return null;
        }

        // =====================================================================
        // FRAME UPDATE & LIVE HAND-LOCKED PROP ANCHORING
        // =====================================================================

        private void Update()
        {
            float dt = Time.deltaTime;

            // Independent 2-charge recharge for Skill 2 Kite Glide!
            if (_glideCharges < kiteGlideMaxCharges)
            {
                _glideRechargeTimer -= dt;
                if (_glideRechargeTimer <= 0f)
                {
                    _glideCharges++;
                    _glideRechargeTimer = _glideCharges < kiteGlideMaxCharges ? kiteGlideRechargeTime : 0f;
                }
            }

            // Skill 1 standing <-> moving upper-body Layer 0/1 handoff + live dual preview
            if (_paperPlaneEquipped && !IsFullBodyActionLocked)
            {
                bool nowUpper = IsMovingOrAirOrCrouch();
                if (_wasUpperBodyEquip && !nowUpper)
                    TryCrossFade("PaperPlane_HoldLoop", 0.08f, 0);
                _wasUpperBodyEquip = nowUpper;
                UpdateSkill1DualPreview();
            }

            TickSkill1Recoil(dt);
            TickKiteGlide(dt);
            TickKiteSoar(dt);
            TickActivePaperPlanes(dt);

            // Smooth aerodynamic FOV breath
            float wantFov = _soarPhase != SoarPhase.None
                ? 10.5f
                : (_glidePhase != GlidePhase.None ? 7.5f : (_recoilActive ? 5.5f : 0f));
            _fovOffset = Mathf.Lerp(_fovOffset, wantFov, dt * 8f);

            // Live contextual tactical prompt banner
            if (_soarPhase == SoarPhase.Ascent || _soarPhase == SoarPhase.Loop)
                ActivePromptBanner = $"KITE SOAR · [LMB] THROW PAPER PLANE ({_soarPlanesLeft} LEFT)  ·  [WASD] STEER  ·  [RMB / X] LAND";
            else if (_glidePhase == GlidePhase.Launch || _glidePhase == GlidePhase.Loop)
                ActivePromptBanner = "KITE GLIDE · [A / D] BANK  ·  [RMB / C] LAND EARLY";
            else if (_paperPlaneEquipped)
                ActivePromptBanner = _s1PreviewLockedBot != null
                    ? $"PAPER PLANE · LOCKED ON {_s1PreviewLockedBot.BotLabel}! [LMB] MARK & 4m RECOIL"
                    : "PAPER PLANE · [LMB] THROW + 4m RECOIL  ·  [RMB / Z] CANCEL";
            else
                ActivePromptBanner = "";
        }

        private void LateUpdate()
        {
            // 1. Lock overhead SM_Prop_Kite bamboo cross-spar 1:1 to Inggo's palms + drive live bamboo flex & 6-bow Buntot wave!
            if (_kiteGo != null && _kiteGo.activeSelf)
            {
                AnchorOverheadKiteToHands();
                UpdateKiteAeroTelemetry();
            }

            // 1b. Mount Inggo's signature 2-part spinning Filipino Karete reel around left wrist + taut tali string!
            if (_kiteReelGo != null && _kiteReelGo.activeSelf)
                AnchorAndDriveKiteReel();

            // 2. Lock held SM_Prop_PaperPlane keel cleanly into Inggo's right thumb-index pinch grip with delicate breeze flutter!
            if (_heldPlaneGo != null && _heldPlaneGo.activeSelf)
                AnchorPaperPlaneToRightHand();
        }

        private void UpdateKiteAeroTelemetry()
        {
            if (_kiteAeroFlex == null) return;
            float steer = 0f;
            float climb = 0f;
            float speed = 1.0f;

            if (_glidePhase == GlidePhase.Launch)
            {
                climb = 0.85f;
                speed = 1.45f;
            }
            else if (_glidePhase == GlidePhase.Loop)
            {
                steer = _glideCurrentSteer;
                climb = -0.20f;
                speed = 1.35f + Mathf.Abs(steer) * 0.35f;
            }
            else if (_glidePhase == GlidePhase.Land)
            {
                climb = -0.75f;
                speed = 0.70f;
            }
            else if (_soarPhase == SoarPhase.Ascent)
            {
                climb = 1.0f;
                speed = 1.65f;
            }
            else if (_soarPhase == SoarPhase.Loop)
            {
                steer = _soarCurrentSteer;
                climb = 0.15f;
                speed = 1.10f + Mathf.Abs(steer) * 0.30f;
            }
            else if (_soarPhase == SoarPhase.Land)
            {
                climb = -0.85f;
                speed = 1.25f;
            }

            _kiteAeroFlex.SetFlightTelemetry(steer, climb, speed);
        }

        private void AnchorAndDriveKiteReel()
        {
            Transform wristRef = _boneLowerArmL != null ? _boneLowerArmL : _boneHandL;
            if (wristRef != null)
            {
                // Sit wrist cuff cleanly ~2cm proximal to hand_l wrist joint with forearm axis along reel sleeve (+X -> bone +Y)!
                Vector3 pos = _boneHandL != null
                    ? Vector3.Lerp(_boneHandL.position, wristRef.position, 0.30f)
                    : wristRef.position;
                _kiteReelGo.transform.position = pos;
                _kiteReelGo.transform.rotation = wristRef.rotation * Quaternion.Euler(0f, 0f, 90f);
            }

            if (_kiteReelAnim == null) return;
            bool kiteActive = _kiteGo != null && _kiteGo.activeSelf &&
                              (_glidePhase == GlidePhase.Launch || _glidePhase == GlidePhase.Loop ||
                               _soarPhase == SoarPhase.Ascent || _soarPhase == SoarPhase.Loop);
            float spinRate = 0f;
            if (_glidePhase == GlidePhase.Launch)      spinRate = 580f;
            else if (_glidePhase == GlidePhase.Loop)   spinRate = 185f + Mathf.Abs(_glideCurrentSteer) * 260f + 95f * Mathf.Sin(Time.time * 5.2f);
            else if (_glidePhase == GlidePhase.Land)   spinRate = -760f;
            else if (_soarPhase == SoarPhase.Ascent)   spinRate = 840f;
            else if (_soarPhase == SoarPhase.Loop)     spinRate = 155f + Mathf.Abs(_soarCurrentSteer) * 210f + 75f * Mathf.Sin(Time.time * 4.6f);
            else if (_soarPhase == SoarPhase.Land)     spinRate = -880f;

            Transform bridle = _kiteAeroFlex != null ? _kiteAeroFlex.BridleAnchor : null;
            _kiteReelAnim.SetReelState(spinRate, bridle, kiteActive, drivenExternally: true);
            _kiteReelAnim.TickVisuals(Time.deltaTime);
        }

        private void AnchorOverheadKiteToHands()
        {
            const float palmOffset = 0.044f; // Matches PALM_GRIP_OFFSET in build_inggo_animations.py!
            bool oneHandLeft = _soarPhase == SoarPhase.Loop ||
                               _soarPhase == SoarPhase.Land ||
                               (_soarPhase == SoarPhase.Ascent && _soarPhaseTimer > ultAscentDur * 0.45f);

            if (!oneHandLeft && _boneHandL != null && _boneHandR != null)
            {
                // Two-hand Kite Glide: bamboo cross-spar connects palmL -> palmR seamlessly through every bank angle!
                Vector3 palmL = _boneHandL.position + _boneHandL.up * palmOffset;
                Vector3 palmR = _boneHandR.position + _boneHandR.up * palmOffset;
                Vector3 sparMid = (palmL + palmR) * 0.5f;
                Vector3 sparRight = palmR - palmL;
                if (sparRight.sqrMagnitude < 1e-4f) sparRight = transform.right;
                sparRight.Normalize();

                Vector3 baseFwd = Vector3.ProjectOnPlane(transform.forward, sparRight);
                if (baseFwd.sqrMagnitude < 1e-4f) baseFwd = transform.forward;
                baseFwd.Normalize();

                // Pitch red kite nose UP +17 deg into the Manila breeze (exact match to build_inggo_animations.py!)
                Vector3 kiteFwd = Quaternion.AngleAxis(-17f, sparRight) * baseFwd;
                Vector3 kiteUp = Vector3.Cross(kiteFwd, sparRight);
                if (kiteUp.sqrMagnitude < 1e-4f) kiteUp = Vector3.up;
                kiteUp.Normalize();
                if (Vector3.Dot(kiteUp, Vector3.up) < 0f) kiteUp = -kiteUp;

                _kiteGo.transform.position = sparMid + kiteUp * 0.010f;
                _kiteGo.transform.rotation = Quaternion.LookRotation(kiteFwd, kiteUp);
            }
            else if (_boneHandL != null)
            {
                // One-hand Kite Soar: LEFT hand grips bamboo cross-spar at spar_x_l (-0.045m left of center in Unity)!
                Vector3 palmL = _boneHandL.position + _boneHandL.up * palmOffset;
                float swayRoll = -5f + 3f * Mathf.Sin(Time.time * 4.2f);
                Quaternion kiteRot = transform.rotation * Quaternion.Euler(-17f, 4f, swayRoll);
                Vector3 kiteRight = kiteRot * Vector3.right;
                Vector3 kiteUp = kiteRot * Vector3.up;

                _kiteGo.transform.position = palmL + kiteRight * 0.045f + kiteUp * 0.010f;
                _kiteGo.transform.rotation = kiteRot;
            }
            else
            {
                _kiteGo.transform.position = transform.position + Vector3.up * 1.18f;
                _kiteGo.transform.rotation = transform.rotation * Quaternion.Euler(-17f, 0f, 0f);
            }
        }

        private void AnchorPaperPlaneToRightHand()
        {
            if (_boneHandR == null)
            {
                _heldPlaneGo.transform.position = transform.position + Vector3.up * 0.80f + transform.right * 0.24f;
                _heldPlaneGo.transform.rotation = transform.rotation;
                return;
            }
            // Blender hand_r primary bone axis (+Y) points from wrist to fingertips -> Unity _boneHandR.up!
            Vector3 noseDir = _boneHandR.up;
            if (noseDir.sqrMagnitude < 1e-4f) noseDir = transform.forward;
            noseDir.Normalize();

            Vector3 upHint = Vector3.up;
            if (Mathf.Abs(Vector3.Dot(noseDir, upHint)) > 0.94f)
                upHint = -transform.forward;

            // Subtle Manila breeze flutter on held folded paper plane so it feels light & paper-crisp!
            float t = Time.time;
            float heldPitch = Mathf.Sin(t * 5.2f) * 1.8f;
            float heldRoll  = Mathf.Sin(t * 7.4f + 0.5f) * 2.4f;
            _heldPlaneGo.transform.position = _boneHandR.position + noseDir * 0.044f + Vector3.up * 0.008f;
            _heldPlaneGo.transform.rotation = Quaternion.LookRotation(noseDir, upHint) * Quaternion.Euler(heldPitch, 0f, heldRoll);
        }

        // =====================================================================
        // HELPERS
        // =====================================================================

        private bool IsMovingOrAirOrCrouch()
        {
            if (tps != null && tps.IsCrouching) return true;
            if (_cc != null && !_cc.isGrounded) return true;
            Vector2 mv = ReadRawMoveInput();
            return mv.sqrMagnitude > 0.04f;
        }

        private bool HasAnyMarkedBot()
        {
            for (int i = 0; i < BlendTargetBot.AllActive.Count; i++)
            {
                var bot = BlendTargetBot.AllActive[i];
                if (bot != null && bot.IsAlive && bot.IsMarkedByInggo) return true;
            }
            return false;
        }

        private void GetAimRay(out Vector3 origin, out Vector3 dir)
        {
            Transform camTr = tps != null && tps.cameraTransform != null
                ? tps.cameraTransform
                : (Camera.main != null ? Camera.main.transform : null);
            if (camTr != null)
            {
                origin = camTr.position;
                dir = camTr.forward;
            }
            else
            {
                origin = transform.position + Vector3.up * 0.90f;
                dir = transform.forward;
            }
        }

        private float ComputeSafeCeilingHeadroom(Vector3 pos, float desiredLift)
        {
            Vector3 start = pos + Vector3.up * 0.95f;
            if (Physics.SphereCast(start, 0.28f, Vector3.up, out RaycastHit hit, desiredLift + 0.55f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                return Mathf.Clamp(hit.distance - 0.55f, 0.35f, desiredLift);
            return desiredLift;
        }

        private Vector3 SnapToGround(Vector3 p)
        {
            if (Physics.Raycast(p + Vector3.up * 4.5f, Vector3.down, out RaycastHit hit, 16f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                return hit.point;
            return new Vector3(p.x, transform.position.y, p.z);
        }

        private void MoveSafeCC(Vector3 delta)
        {
            if (_cc != null && _cc.enabled)
                _cc.Move(delta);
            else
                transform.position += delta;
        }

        private void TryCrossFade(string stateName, float fade, int layer)
        {
            if (_anim == null || !_anim.isActiveAndEnabled || _anim.runtimeAnimatorController == null) return;
            if (layer >= _anim.layerCount) return;
            int hash = Animator.StringToHash(stateName);
            if (_anim.HasState(layer, hash))
                _anim.CrossFadeInFixedTime(hash, fade, layer, 0f);
        }

        private Vector2 ReadRawMoveInput()
        {
            if (tps != null && tps.mobileControls != null && tps.mobileControls.IsActive)
                return tps.mobileControls.MoveInput;
            float x = 0f, y = 0f;
#if ENABLE_INPUT_SYSTEM
            var kb = Keyboard.current;
            if (kb != null)
            {
                if (kb.aKey.isPressed) x -= 1f;
                if (kb.dKey.isPressed) x += 1f;
                if (kb.sKey.isPressed) y -= 1f;
                if (kb.wKey.isPressed) y += 1f;
                return new Vector2(x, y);
            }
#endif
#if ENABLE_LEGACY_INPUT_MANAGER
            x = Input.GetAxisRaw("Horizontal");
            y = Input.GetAxisRaw("Vertical");
#endif
            return new Vector2(x, y);
        }

        private static void ShowToast(string msg, float dur = 1.8f)
        {
            if (KalyeahVisualStyleSwitcher.Instance != null)
                KalyeahVisualStyleSwitcher.Instance.ShowToast(msg, dur);
        }
    }
}
