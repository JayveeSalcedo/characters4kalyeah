using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Kalyeah.Playtest
{
    /// <summary>
    /// Complete 1:1 Blender-Faithful 3-Skill Controller for Hero #6: C09_Manoy
    /// (Seeker — Tag Runner Wind-Up Racer / You're It! Buff / Kariling Tire Roll Crash)!
    /// Implements IYoungstarSkillController for seamless integration with BlendYoungstarTPSController,
    /// PlaytestSceneHUD, MobileTouchControls, SlingshotProjectile (OnTiradorHitBot), and BlendTargetBot:
    /// - Skill 1 [Z]: Tag Runner (Taya · 200 Tansan · 1 Charge · 10s CD) — equips buzzing SM_Prop_WindupRacer
    ///                with live 25.0m grounded street-racer launch lane preview; [LMB]/ZOOM! deploys grounded
    ///                wind-up racer zooming at 11.0 m/s up to 25.0m with gentle manual steering (+/-25 deg/s)
    ///                AND smart Prowler-style 6.5m forward-cone chase lock-on (13.5 m/s) that tags & reveals
    ///                enemies through walls for 3.0s!
    /// - Skill 2 [C]: You're It! (Taya · 100 Tansan · 1 Charge · 12s CD) — INSTANT CAST BUFF activating 8.0s
    ///                empowered state with 3 glowing orbiting SM_FX_Manoy_TayaTagPip tokens (plays TayaBuff_Cast
    ///                on Layer 1 while sprinting or Layer 0 when stationary; Tirador ready within 0.35s!).
    ///                Each Tirador hit on an enemy pops a pip, spawns SpawnTagHitPop, and reveals through walls
    ///                for 3.0s!
    /// - Skill 3 [X]: Tire Roll Crash (Kariling · 150 Tansan · 1 Charge · 10s CD) — equips upright
    ///                SM_Prop_KarilingTire beside right hip + SM_Prop_KarilingStick in hand_r with live 20.0m
    ///                straight street-rolling lane preview; [LMB]/PUSH! launches upright spinning tire straight
    ///                downrange at 14.5 m/s for 20.0m, knocking the first hit enemy flat for 1.0s via
    ///                TriggerKarilingKnockdown(1.0f) + SpawnKarilingCrashBurst!
    /// </summary>
    public class ManoySkillController : MonoBehaviour, IYoungstarSkillController
    {
        [Header("Core References (Auto-Wired by SceneBuilder)")]
        public BlendYoungstarTPSController tps;
        public LayerMask environmentMask = (1 << 0) | (1 << 8) | (1 << 10) | (1 << 11);

        [Header("Skill 1 [Z] — Tag Runner (Taya Wind-Up Racer · 200 Tansan · 1 Charge)")]
        public float racerCooldown = 10.0f;
        public float racerMaxDistance = 25.0f;
        public float racerCruiseSpeed = 11.0f;
        public float racerChaseSpeed = 13.5f;
        public float racerManualSteerDegPerSec = 25.0f;
        public float racerChaseSteerDegPerSec = 240.0f;
        public float racerDetectRange = 6.5f;
        public float racerDetectHalfAngleDeg = 56.0f;
        public float racerTagHitRadius = 0.95f;
        public float racerRevealDuration = 3.0f;
        public float racerGroundScale = 1.35f;
        public float racerCastAnimDuration = 0.88f;     // 30f @ 30fps
        public float racerReleaseDelay = 0.38f;         // f12-f14 low track-starter flick release!

        [Header("Skill 2 [C] — You're It! (Taya Instant Buff · 100 Tansan · 1 Charge)")]
        public float youreItCooldown = 12.0f;
        public float youreItDuration = 8.0f;
        public int youreItMaxCharges = 3;
        public float youreItRevealDuration = 3.0f;
        public float youreItCastAnimDuration = 0.86f;   // 28f @ 30fps

        [Header("Skill 3 [X] — Tire Roll Crash (Kariling · 150 Tansan · 1 Charge)")]
        public float karilingCooldown = 10.0f;
        public float karilingMaxDistance = 20.0f;
        public float karilingRollSpeed = 14.5f;
        public float karilingHitRadius = 0.95f;
        public float karilingKnockdownDuration = 1.0f;
        public float karilingLaunchScale = 1.08f;
        public float karilingCastAnimDuration = 0.94f;  // 32f @ 30fps
        public float karilingReleaseDelay = 0.40f;      // f12-f14 explosive bamboo stick shove!

        private enum EquippedSkill { None, Racer, Kariling }
        private enum CastAction { None, RacerLaunch, KarilingPush }

        // =====================================================================
        // IYoungstarSkillController INTERFACE PROPERTIES
        // =====================================================================
        public bool IsSkillEquipped => _equippedSkill != EquippedSkill.None;

        public bool IsFullBodyActionLocked => _castAction != CastAction.None;

        public bool WantsUpperBodySkillLayer =>
            !IsFullBodyActionLocked &&
            ((_equippedSkill != EquippedSkill.None && IsMovingOrAirOrCrouch()) ||
             (_tayaBuffCastTimer > 0f && _tayaBuffCastUseLayer1 && !(tps != null && (tps.IsCharging || tps.IsReloading))));

        // Keep Tirador slingshot visible during TayaBuff_Cast so Manoy slaps his slingshot fork cleanly!
        public bool ShouldHideSlingshot =>
            _equippedSkill != EquippedSkill.None ||
            _castAction != CastAction.None ||
            Time.time < _hideSlingshotUntil;

        public bool SuppressesGravityAndCC => false;
        public float MoveSpeedMultiplier => 1.0f;
        public float JumpHeightMultiplier => 1.0f;
        public string ActivePromptBanner { get; private set; } = "";

        public bool IsYoureItActive => _youreItTimer > 0f && _youreItCharges > 0;
        public int YoureItChargesRemaining => _youreItCharges;
        public float YoureItTimeRemaining => _youreItTimer;

        // Cached rig, animator & audio
        private Animator _anim;
        private CharacterController _cc;
        private Transform _modelRoot;
        private Transform _boneHandL;
        private Transform _boneHandR;
        private AudioSource _audio;

        // Persistent handheld props + live wind-up racer animator
        private GameObject _handRacerGo;
        private ManoyWindupRacerLiveAnim _handRacerAnim;
        private GameObject _handTireGo;
        private GameObject _handStickGo;
        private float _racerEquipElapsed;

        // Live lane previews (Skill 1 25m racer tracks + Skill 3 20m tire-roll rails)
        private Material _previewLineMat;
        private GameObject _racerCenterRoot;
        private LineRenderer _racerCenterLine;
        private GameObject _racerLeftRoot;
        private LineRenderer _racerLeftLine;
        private GameObject _racerRightRoot;
        private LineRenderer _racerRightLine;
        private GameObject _racerEndRing;

        private GameObject _karilingCenterRoot;
        private LineRenderer _karilingCenterLine;
        private GameObject _karilingLeftRoot;
        private LineRenderer _karilingLeftLine;
        private GameObject _karilingRightRoot;
        private LineRenderer _karilingRightLine;
        private GameObject _karilingEndRing;

        // Shared equip & cast state
        private EquippedSkill _equippedSkill = EquippedSkill.None;
        private CastAction _castAction = CastAction.None;
        private bool _wasUpperBodyEquip;
        private float _castTimer;
        private float _castElapsed;
        private bool _castPayloadFired;
        private float _hideSlingshotUntil;
        private float _fovOffset;

        // Skill 1 — Tag Runner (Wind-Up Racer) state & active ground runners
        private struct LaneLaunchPlan
        {
            public Vector3 startPos;
            public Vector3 flatDir;
            public float clearDist;
            public Vector3 endGroundPos;
        }

        private class ActiveWindupRacer
        {
            public GameObject root;
            public Transform visualTr;
            public ManoyWindupRacerLiveAnim liveAnim;
            public Vector3 pos;
            public Vector3 dir;
            public float traveled;
            public float maxDist;
            public float elapsed;
            public float dustTimer;
            public int bounces;
            public BlendTargetBot lockedBot;
            public bool lockChirpPlayed;
        }

        private float _racerReadyAt;
        private LaneLaunchPlan _racerPreviewPlan;
        private LaneLaunchPlan _racerPendingPlan;
        private readonly List<ActiveWindupRacer> _activeRacers = new List<ActiveWindupRacer>(3);

        // Skill 2 — You're It! instant buff state
        private float _youreItReadyAt;
        private float _youreItTimer;
        private int _youreItCharges;
        private float _tayaBuffCastTimer;
        private float _tayaBuffCastElapsed;
        private bool _tayaBuffCastUseLayer1;
        private ManoyTayaBuffVisual _tayaBuffVisual;

        // Skill 3 — Kariling Tire Roll state & active rolling tires (with gyroscopic wobble-to-stable tilt pivot!)
        private class ActiveKarilingTire
        {
            public GameObject root;
            public Transform tireTiltTr;
            public Transform tireSpinTr;
            public Vector3 pos;
            public Vector3 dir;
            public float radius;
            public float speed;
            public float traveled;
            public float maxDist;
            public float elapsed;
            public float dustTimer;
            public float wobbleSign;
            public bool tumbling;
            public float tumbleTimer;
            public float tumbleDuration;
            public Vector3 tumbleVel;
            public Vector3 tumbleAxis;
        }

        private float _karilingReadyAt;
        private LaneLaunchPlan _karilingPreviewPlan;
        private LaneLaunchPlan _karilingPendingPlan;
        private readonly List<ActiveKarilingTire> _activeTires = new List<ActiveKarilingTire>(3);

        private static readonly int HashSpeed = Animator.StringToHash("Speed");
        private int WallOnlyMask => environmentMask & ~(1 << 11);

        private void Awake()
        {
            if (tps == null) tps = GetComponent<BlendYoungstarTPSController>();
            _cc = GetComponent<CharacterController>();

            _audio = GetComponent<AudioSource>();
            if (_audio == null)
            {
                _audio = gameObject.AddComponent<AudioSource>();
                _audio.spatialBlend = 0f;
                _audio.playOnAwake = false;
                _audio.volume = 0.88f;
            }
        }

        private void Start()
        {
            ManoyVFXFactory.EnsureLoaded();
            CacheRig();
            BuildPersistentPropsAndPreviews();
        }

        private void OnDisable()
        {
            ForceResetLocalEquipAndCasts();
        }

        private void OnDestroy()
        {
            ForceResetLocalEquipAndCasts();
            if (_handRacerGo != null) Destroy(_handRacerGo);
            if (_handTireGo != null) Destroy(_handTireGo);
            if (_handStickGo != null) Destroy(_handStickGo);
            if (_racerCenterRoot != null) Destroy(_racerCenterRoot);
            if (_racerLeftRoot != null) Destroy(_racerLeftRoot);
            if (_racerRightRoot != null) Destroy(_racerRightRoot);
            if (_racerEndRing != null) Destroy(_racerEndRing);
            if (_karilingCenterRoot != null) Destroy(_karilingCenterRoot);
            if (_karilingLeftRoot != null) Destroy(_karilingLeftRoot);
            if (_karilingRightRoot != null) Destroy(_karilingRightRoot);
            if (_karilingEndRing != null) Destroy(_karilingEndRing);
            if (_previewLineMat != null) Destroy(_previewLineMat);
        }

        private void CacheRig()
        {
            _modelRoot = transform.Find("Model");
            _anim = _modelRoot != null ? _modelRoot.GetComponent<Animator>() : GetComponentInChildren<Animator>(true);
            if (_modelRoot == null) return;
            foreach (var tr in _modelRoot.GetComponentsInChildren<Transform>(true))
            {
                if (tr.name == "hand_l") _boneHandL = tr;
                else if (tr.name == "hand_r") _boneHandR = tr;
            }
        }

        private void BuildPersistentPropsAndPreviews()
        {
            // 1. Handheld Hero Props: Multi-Part Wind-Up Racer, Upright Kariling Tire, Bamboo Pusher Stick
            _handRacerGo = ManoyVFXFactory.SpawnWindupRacer(transform, scale: 0.92f);
            _handRacerGo.name = "PROP_Manoy_HandWindupRacer";
            _handRacerAnim = _handRacerGo.GetComponent<ManoyWindupRacerLiveAnim>();
            _handRacerGo.SetActive(false);

            _handTireGo = ManoyVFXFactory.SpawnKarilingTire(transform, scale: 0.84f);
            _handTireGo.name = "PROP_Manoy_HandKarilingTire";
            _handTireGo.SetActive(false);

            _handStickGo = ManoyVFXFactory.SpawnKarilingStick(transform, scale: 0.64f);
            _handStickGo.name = "PROP_Manoy_HandKarilingStick";
            _handStickGo.SetActive(false);

            _previewLineMat = ManoyVFXFactory.CreateLanePreviewLineMat();

            // 2. Skill 1 Tag Runner live 25.0m parallel chalk racer tracks + end cap ring
            _racerCenterRoot = CreateLaneLineObject(
                "FX_Manoy_RacerLaneCenter", _previewLineMat,
                ManoyVFXFactory.ColRacerYellow, ManoyVFXFactory.ColTayaOrange,
                0.068f, 0.86f, out _racerCenterLine);
            _racerCenterRoot.SetActive(false);

            _racerLeftRoot = CreateLaneLineObject(
                "FX_Manoy_RacerLaneTrackL", _previewLineMat,
                ManoyVFXFactory.ColTayaCream, ManoyVFXFactory.ColTayaGold,
                0.044f, 0.72f, out _racerLeftLine);
            _racerLeftRoot.SetActive(false);

            _racerRightRoot = CreateLaneLineObject(
                "FX_Manoy_RacerLaneTrackR", _previewLineMat,
                ManoyVFXFactory.ColTayaCream, ManoyVFXFactory.ColTayaGold,
                0.044f, 0.72f, out _racerRightLine);
            _racerRightRoot.SetActive(false);

            _racerEndRing = ManoyVFXFactory.SpawnGroundPreviewRing(null, 1.45f);
            _racerEndRing.name = "FX_Manoy_RacerEndRing";
            _racerEndRing.SetActive(false);

            // 3. Skill 3 Kariling Tire Roll live 20.0m straight street-rolling lane preview + end ring
            _karilingCenterRoot = CreateLaneLineObject(
                "FX_Manoy_KarilingLaneCenter", _previewLineMat,
                ManoyVFXFactory.ColTayaOrange, ManoyVFXFactory.ColRacerYellow,
                0.078f, 0.90f, out _karilingCenterLine);
            _karilingCenterRoot.SetActive(false);

            _karilingLeftRoot = CreateLaneLineObject(
                "FX_Manoy_KarilingLaneRailL", _previewLineMat,
                ManoyVFXFactory.ColTayaGold, ManoyVFXFactory.ColTayaOrange,
                0.042f, 0.68f, out _karilingLeftLine);
            _karilingLeftRoot.SetActive(false);

            _karilingRightRoot = CreateLaneLineObject(
                "FX_Manoy_KarilingLaneRailR", _previewLineMat,
                ManoyVFXFactory.ColTayaGold, ManoyVFXFactory.ColTayaOrange,
                0.042f, 0.68f, out _karilingRightLine);
            _karilingRightRoot.SetActive(false);

            _karilingEndRing = ManoyVFXFactory.SpawnGroundPreviewRing(null, 1.15f);
            _karilingEndRing.name = "FX_Manoy_KarilingEndRing";
            _karilingEndRing.SetActive(false);
        }

        private static GameObject CreateLaneLineObject(
            string name, Material mat, Color startCol, Color endCol, float width, float maxAlpha, out LineRenderer lr)
        {
            var go = new GameObject(name);
            lr = go.AddComponent<LineRenderer>();
            lr.sharedMaterial = mat;
            lr.useWorldSpace = true;
            lr.startWidth = width;
            lr.endWidth = width * 0.80f;
            lr.numCornerVertices = 4;
            lr.numCapVertices = 3;
            lr.shadowCastingMode = ShadowCastingMode.Off;
            lr.receiveShadows = false;

            var grad = new Gradient();
            grad.SetKeys(
                new[]
                {
                    new GradientColorKey(startCol, 0.0f),
                    new GradientColorKey(endCol, 0.55f),
                    new GradientColorKey(startCol, 1.0f),
                },
                new[]
                {
                    new GradientAlphaKey(maxAlpha * 0.30f, 0.0f),
                    new GradientAlphaKey(maxAlpha, 0.38f),
                    new GradientAlphaKey(maxAlpha * 0.92f, 1.0f),
                });
            lr.colorGradient = grad;
            return go;
        }

        private void ForceResetLocalEquipAndCasts()
        {
            _equippedSkill = EquippedSkill.None;
            _castAction = CastAction.None;
            _wasUpperBodyEquip = false;
            _castTimer = 0f;
            _castElapsed = 0f;
            _castPayloadFired = false;
            _tayaBuffCastTimer = 0f;
            _tayaBuffCastElapsed = 0f;
            _tayaBuffCastUseLayer1 = false;
            _youreItTimer = 0f;
            _youreItCharges = 0;
            _fovOffset = 0f;
            ActivePromptBanner = "";

            if (_tayaBuffVisual != null)
            {
                Destroy(_tayaBuffVisual.gameObject);
                _tayaBuffVisual = null;
            }

            HideAllHandProps();
            HideAllPreviews();

            for (int i = 0; i < _activeRacers.Count; i++)
                if (_activeRacers[i].root != null) Destroy(_activeRacers[i].root);
            _activeRacers.Clear();

            for (int i = 0; i < _activeTires.Count; i++)
                if (_activeTires[i].root != null) Destroy(_activeTires[i].root);
            _activeTires.Clear();

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                _anim.speed = 1f;
                if (_anim.layerCount > 1)
                {
                    TryCrossFade("UpperEmpty", 0.04f, 1);
                    _anim.SetLayerWeight(1, 0f);
                }
            }
        }

        private void HideAllHandProps()
        {
            if (_handRacerGo != null) _handRacerGo.SetActive(false);
            if (_handTireGo != null) _handTireGo.SetActive(false);
            if (_handStickGo != null) _handStickGo.SetActive(false);
        }

        private void HideAllPreviews()
        {
            if (_racerCenterRoot != null) _racerCenterRoot.SetActive(false);
            if (_racerLeftRoot != null) _racerLeftRoot.SetActive(false);
            if (_racerRightRoot != null) _racerRightRoot.SetActive(false);
            if (_racerEndRing != null) _racerEndRing.SetActive(false);
            if (_karilingCenterRoot != null) _karilingCenterRoot.SetActive(false);
            if (_karilingLeftRoot != null) _karilingLeftRoot.SetActive(false);
            if (_karilingRightRoot != null) _karilingRightRoot.SetActive(false);
            if (_karilingEndRing != null) _karilingEndRing.SetActive(false);
        }

        // =====================================================================
        // IYoungstarSkillController INPUT ENTRY POINTS
        // =====================================================================

        public void TriggerSkillSlot(int slot)
        {
            if (IsFullBodyActionLocked) return;
            if (slot == 1) ToggleEquipRacer();
            else if (slot == 2) CastYoureItBuffInstant();
            else if (slot == 3) ToggleEquipKariling();
        }

        public void FireEquippedSkillPrimary()
        {
            if (IsFullBodyActionLocked) return;
            if (_equippedSkill == EquippedSkill.Racer)
                CastRacerLaunch();
            else if (_equippedSkill == EquippedSkill.Kariling)
                CastKarilingPush();
        }

        public void FireEquippedSkillSecondary()
        {
            if (IsFullBodyActionLocked) return;
            if (_equippedSkill != EquippedSkill.None)
                CancelEquip(true);
        }

        public void CancelEquip(bool playReturnIdle)
        {
            if (_equippedSkill == EquippedSkill.None) return;
            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;

            if (_castAction == CastAction.None)
                HideAllHandProps();
            HideAllPreviews();
            ActivePromptBanner = "";

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                if (_anim.layerCount > 1 && _castAction == CastAction.None && _tayaBuffCastTimer <= 0f)
                    TryCrossFade("UpperEmpty", 0.08f, 1);
                if (playReturnIdle && _castAction == CastAction.None && _tayaBuffCastTimer <= 0f)
                    TryCrossFade("Idle", 0.10f, 0);
            }
        }

        public bool TryDriveExclusiveSkillCamera(Transform camTr, Camera cam) => false;
        public float GetSkillFovOffset() => _fovOffset;

        public bool TryGetHomingTiradorTarget(Vector3 aimOrigin, Vector3 aimDir, out BlendTargetBot homingBot)
        {
            homingBot = null;
            return false;
        }

        public void OnTiradorShotFired(SlingshotProjectile proj, BlendTargetBot homingBot)
        {
            if (proj == null) return;
            // Tint empowered You're It! Tirador stones vivid sunlit tangerine-gold in flight!
            if (_youreItTimer > 0f && _youreItCharges > 0)
            {
                proj.homingTrailColor = ManoyVFXFactory.ColTayaGold;
            }
        }

        /// <summary>
        /// IYoungstarSkillController contract callback invoked by SlingshotProjectile on Tirador impact.
        /// </summary>
        public void OnTiradorHitBot(BlendTargetBot bot, float damage)
        {
            if (bot == null) return;
            Vector3 hitPoint = bot.transform.position + Vector3.up * 0.72f;
            HandleTaggedTiradorHit(bot, hitPoint);
        }

        /// <summary>
        /// Direct hitPoint overload for empowered You're It! Tirador tag feedback.
        /// </summary>
        public void OnTiradorHitBot(BlendTargetBot bot, Vector3 hitPoint)
        {
            HandleTaggedTiradorHit(bot, hitPoint);
        }

        private void HandleTaggedTiradorHit(BlendTargetBot bot, Vector3 hitPoint)
        {
            if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) return;
            if (_youreItTimer <= 0f || _youreItCharges <= 0) return;

            _youreItCharges = Mathf.Max(0, _youreItCharges - 1);
            if (_tayaBuffVisual != null)
                _tayaBuffVisual.SetRemainingPips(_youreItCharges);

            bot.TriggerReveal(youreItRevealDuration);
            ManoyVFXFactory.SpawnTagHitPop(hitPoint, scale: 1.05f);
            ManoyAudioSynth.PlayTayaTagPopDing(hitPoint, _youreItCharges);
            PlaytestHitmarker.Trigger(ManoyVFXFactory.ColTayaOrange, false);

            ShowToast($"YOU'RE IT! ENEMY REVEALED (3s) · {_youreItCharges} TAGS LEFT!", 2.2f);

            if (_youreItCharges <= 0)
            {
                EndYoureItBuff();
            }
        }

        // =====================================================================
        // MOBILE-FIRST HUD & ACTION OVERRIDES
        // =====================================================================

        public YoungstarSkillSlotHUD GetSkillSlotHUD(int slot)
        {
            if (slot == 1)
            {
                bool equipped = _equippedSkill == EquippedSkill.Racer;
                bool casting  = _castAction == CastAction.RacerLaunch;
                bool zooming  = _activeRacers.Count > 0;
                float cd = Mathf.Max(0f, _racerReadyAt - Time.time);

                string sub = equipped
                    ? "LMB · ZOOM! (25m)"
                    : (zooming
                        ? "CHASING (3s REVEAL)"
                        : (cd > 0.05f ? $"{cd:0.0}s" : "Z · 25m RACER (3s)"));
                string tag = equipped ? "ZOOM!" : (zooming ? "ZOOMING" : "RACER");

                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "Z",
                    title = "TAG RUNNER",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_manoy_tag_runner",
                    accentColor = ManoyVFXFactory.ColRacerYellow,
                    isActiveOrHot = equipped || casting || zooming,
                    isOnCooldown = cd > 0.05f && !equipped && !casting
                };
            }
            if (slot == 2)
            {
                bool buffUp = IsYoureItActive;
                float cd = Mathf.Max(0f, _youreItReadyAt - Time.time);

                string sub = buffUp
                    ? $"{_youreItCharges} TAGS · {_youreItTimer:0.0}s"
                    : (cd > 0.05f ? $"{cd:0.0}s" : "C · 3 TAG SHOTS (8s)");
                string tag = buffUp ? $"{_youreItCharges} TAGS" : "YOU'RE IT";

                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "C",
                    title = "YOU'RE IT!",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_manoy_youre_it",
                    accentColor = ManoyVFXFactory.ColTayaOrange,
                    isActiveOrHot = buffUp || _tayaBuffCastTimer > 0f,
                    isOnCooldown = cd > 0.05f && !buffUp
                };
            }
            else
            {
                bool equipped = _equippedSkill == EquippedSkill.Kariling;
                bool casting  = _castAction == CastAction.KarilingPush;
                bool rolling  = _activeTires.Count > 0;
                float cd = Mathf.Max(0f, _karilingReadyAt - Time.time);

                string sub = equipped
                    ? "LMB · PUSH! (20m)"
                    : (rolling
                        ? "ROLLING (1s DOWN)"
                        : (cd > 0.05f ? $"{cd:0.0}s" : "X · 20m TIRE (1s KD)"));
                string tag = equipped ? "PUSH!" : (rolling ? "ROLLING" : "KARILING");

                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "X",
                    title = "TIRE ROLL",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_manoy_tire_roll",
                    accentColor = ManoyVFXFactory.ColTayaGold,
                    isActiveOrHot = equipped || casting || rolling,
                    isOnCooldown = cd > 0.05f && !equipped && !casting
                };
            }
        }

        public YoungstarMobileActionOverrides GetMobileActionOverrides()
        {
            if (_equippedSkill == EquippedSkill.Racer)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "ZOOM!",
                    fireRingColor = ManoyVFXFactory.ColRacerYellow,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = ManoyVFXFactory.ColRacerRed
                };
            }
            if (_equippedSkill == EquippedSkill.Kariling)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "PUSH!",
                    fireRingColor = ManoyVFXFactory.ColTayaOrange,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = ManoyVFXFactory.ColRacerRed
                };
            }
            return default;
        }

        // =====================================================================
        // SKILL 1 [Z]: TAG RUNNER (25m WIND-UP RACER · SMART CHASE · 3s REVEAL!)
        // =====================================================================

        private void ToggleEquipRacer()
        {
            if (_equippedSkill == EquippedSkill.Racer)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _racerReadyAt)
            {
                ShowToast($"TAG RUNNER RECHARGING ({(_racerReadyAt - Time.time):0.0}s)!", 1.2f);
                return;
            }

            CancelEquip(false);
            _tayaBuffCastTimer = 0f;
            _tayaBuffCastUseLayer1 = false;
            _equippedSkill = EquippedSkill.Racer;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();
            _racerEquipElapsed = 0f;

            HideAllHandProps();
            HideAllPreviews();
            if (_handRacerGo != null) _handRacerGo.SetActive(true);
            if (_handRacerAnim != null) _handRacerAnim.ResetPose();
            if (_racerCenterRoot != null) _racerCenterRoot.SetActive(true);
            if (_racerLeftRoot != null) _racerLeftRoot.SetActive(true);
            if (_racerRightRoot != null) _racerRightRoot.SetActive(true);
            if (_racerEndRing != null) _racerEndRing.SetActive(true);

            ManoyAudioSynth.PlayRacerWindupEquip(_audio);
            TryCrossFade("Racer_Equip", 0.05f, 0);
            TryCrossFade("Racer_Equip", 0.05f, 1);
            UpdateRacerPreview();
        }

        private LaneLaunchPlan ComputeGroundLanePlan(float maxDist, float castRadius)
        {
            Vector3 flatFwd = GetCameraFlatForward();
            Vector3 launchStart = SnapToGround(transform.position + flatFwd * 0.45f);
            Vector3 probeOrigin = launchStart + Vector3.up * 0.28f;

            float clearDist = maxDist;
            if (Physics.SphereCast(probeOrigin, castRadius, flatFwd, out RaycastHit wHit, maxDist, WallOnlyMask, QueryTriggerInteraction.Ignore))
            {
                if ((wHit.collider == null || !wHit.collider.transform.IsChildOf(transform)) &&
                    Mathf.Abs(wHit.normal.y) < 0.62f)
                {
                    clearDist = Mathf.Clamp(wHit.distance - castRadius, 1.2f, maxDist);
                }
            }

            Vector3 endGround = SnapToGround(launchStart + flatFwd * clearDist);
            return new LaneLaunchPlan
            {
                startPos = launchStart,
                flatDir = flatFwd,
                clearDist = clearDist,
                endGroundPos = endGround
            };
        }

        private void UpdateLaneLines(
            LaneLaunchPlan plan, LineRenderer centerLine, LineRenderer leftLine, LineRenderer rightLine,
            GameObject endRing, float halfTrackWidth, float lineLiftY)
        {
            Vector3 start = plan.startPos;
            Vector3 fwd = plan.flatDir;
            Vector3 right = Vector3.Cross(Vector3.up, fwd).normalized;
            float dist = plan.clearDist;

            const int samples = 18;
            if (centerLine != null) centerLine.positionCount = samples;
            if (leftLine != null) leftLine.positionCount = samples;
            if (rightLine != null) rightLine.positionCount = samples;

            Vector3 prevG = start;
            for (int i = 0; i < samples; i++)
            {
                float u = i / (float)(samples - 1);
                Vector3 sampleXZ = start + fwd * (dist * u);
                Vector3 gPt = SnapToGroundNear(sampleXZ, prevG.y);
                prevG = gPt;
                float y = gPt.y + lineLiftY;

                if (centerLine != null)
                    centerLine.SetPosition(i, new Vector3(gPt.x, y + 0.01f, gPt.z));
                if (leftLine != null)
                    leftLine.SetPosition(i, new Vector3(gPt.x - right.x * halfTrackWidth, y, gPt.z - right.z * halfTrackWidth));
                if (rightLine != null)
                    rightLine.SetPosition(i, new Vector3(gPt.x + right.x * halfTrackWidth, y, gPt.z + right.z * halfTrackWidth));
            }

            if (endRing != null)
                endRing.transform.position = prevG + Vector3.up * 0.025f;
        }

        private void UpdateRacerPreview()
        {
            _racerPreviewPlan = ComputeGroundLanePlan(racerMaxDistance, castRadius: 0.16f);
            UpdateLaneLines(
                _racerPreviewPlan,
                _racerCenterLine, _racerLeftLine, _racerRightLine, _racerEndRing,
                halfTrackWidth: 0.24f, lineLiftY: 0.045f);
        }

        private void CastRacerLaunch()
        {
            UpdateRacerPreview();
            _racerPendingPlan = _racerPreviewPlan;

            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            HideAllPreviews();

            transform.rotation = Quaternion.LookRotation(_racerPendingPlan.flatDir, Vector3.up);
            _racerReadyAt = Time.time + racerCooldown;
            StartFullBodyCast(CastAction.RacerLaunch, racerCastAnimDuration, "Racer_Launch");
            if (_handRacerGo != null) _handRacerGo.SetActive(true);
        }

        private void ExecuteRacerLaunch()
        {
            if (_handRacerGo != null) _handRacerGo.SetActive(false);

            Vector3 fwd = _racerPendingPlan.flatDir;
            Vector3 spawnPos = SnapToGround(transform.position + fwd * 0.56f);

            var root = new GameObject("FX_Manoy_WindupRacer_Live");
            root.transform.position = spawnPos;
            root.transform.rotation = Quaternion.LookRotation(fwd, Vector3.up);

            var visualGo = ManoyVFXFactory.SpawnWindupRacer(root.transform, scale: racerGroundScale);
            var liveAnim = visualGo.GetComponent<ManoyWindupRacerLiveAnim>();

            ManoyAudioSynth.PlayRacerLaunchZoom(_audio);
            ManoyVFXFactory.SpawnRacerDustTrail(spawnPos - fwd * 0.16f, Quaternion.LookRotation(fwd, Vector3.up), scale: 0.60f);

            _activeRacers.Add(new ActiveWindupRacer
            {
                root = root,
                visualTr = visualGo.transform,
                liveAnim = liveAnim,
                pos = spawnPos,
                dir = fwd,
                traveled = 0f,
                maxDist = racerMaxDistance,
                elapsed = 0f,
                dustTimer = 0.12f,
                bounces = 0,
                lockedBot = null,
                lockChirpPlayed = false
            });
        }

        private void TickActiveRacers(float dt)
        {
            for (int i = _activeRacers.Count - 1; i >= 0; i--)
            {
                var r = _activeRacers[i];
                r.elapsed += dt;

                // Validate or acquire Prowler-style forward-cone enemy lock-on!
                if (r.lockedBot != null && (!r.lockedBot.IsAlive || r.lockedBot.IsFallen || r.lockedBot.IsInDuel))
                    r.lockedBot = null;

                if (r.lockedBot == null)
                {
                    r.lockedBot = FindNearestBotInRacerCone(r.pos, r.dir);
                    if (r.lockedBot != null && !r.lockChirpPlayed)
                    {
                        r.lockChirpPlayed = true;
                        ManoyAudioSynth.PlayRacerLockChirp(r.pos);
                    }
                }

                // Steer smoothly: brisk lock-on chase OR gentle manual camera steering (+/-25 deg/s)!
                float bankSign = 0f;
                if (r.lockedBot != null)
                {
                    Vector3 toBot = r.lockedBot.transform.position - r.pos;
                    toBot.y = 0f;
                    if (toBot.sqrMagnitude > 0.001f)
                    {
                        Vector3 desired = toBot.normalized;
                        float signedAng = Vector3.SignedAngle(r.dir, desired, Vector3.up);
                        float maxStep = racerChaseSteerDegPerSec * dt;
                        float stepAng = Mathf.Clamp(signedAng, -maxStep, maxStep);
                        r.dir = (Quaternion.Euler(0f, stepAng, 0f) * r.dir).normalized;
                        bankSign = Mathf.Clamp(signedAng / 35f, -1f, 1f);
                    }
                }
                else
                {
                    Vector3 camFwd = GetCameraFlatForward();
                    float signedAng = Vector3.SignedAngle(r.dir, camFwd, Vector3.up);
                    float maxStep = racerManualSteerDegPerSec * dt;
                    float stepAng = Mathf.Clamp(signedAng, -maxStep, maxStep);
                    r.dir = (Quaternion.Euler(0f, stepAng, 0f) * r.dir).normalized;
                    bankSign = Mathf.Clamp(signedAng / 35f, -1f, 1f);
                }

                float curSpeed = r.lockedBot != null ? racerChaseSpeed : racerCruiseSpeed;
                float stepDist = curSpeed * dt;
                float actualStepDist = stepDist;
                bool finished = false;

                // Wall collision with gentle angled bounce so Tag Runner zips cleanly around Escolta corners!
                Vector3 probeOrigin = r.pos + Vector3.up * 0.24f;
                if (stepDist > 0.0005f &&
                    Physics.SphereCast(probeOrigin, 0.17f, r.dir, out RaycastHit wHit, stepDist + 0.06f, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                    (wHit.collider == null || !wHit.collider.transform.IsChildOf(transform)) &&
                    Mathf.Abs(wHit.normal.y) < 0.62f)
                {
                    Vector3 flatNrm = new Vector3(wHit.normal.x, 0f, wHit.normal.z);
                    if (flatNrm.sqrMagnitude > 0.001f)
                    {
                        flatNrm.Normalize();
                        float headOnDot = Vector3.Dot(r.dir, -flatNrm);
                        if (r.bounces < 2 && headOnDot < 0.90f)
                        {
                            r.bounces++;
                            r.pos = new Vector3(wHit.point.x + flatNrm.x * 0.22f, r.pos.y, wHit.point.z + flatNrm.z * 0.22f);
                            r.dir = Vector3.Reflect(r.dir, flatNrm).normalized;
                            actualStepDist = Mathf.Max(0f, wHit.distance);
                            r.traveled += actualStepDist;
                            ManoyVFXFactory.SpawnRacerDustTrail(r.pos, Quaternion.LookRotation(r.dir, Vector3.up), scale: 0.44f);
                        }
                        else
                        {
                            r.pos = new Vector3(wHit.point.x + flatNrm.x * 0.20f, r.pos.y, wHit.point.z + flatNrm.z * 0.20f);
                            actualStepDist = Mathf.Max(0f, wHit.distance);
                            finished = true;
                        }
                    }
                    else
                    {
                        finished = true;
                    }
                }
                else
                {
                    r.pos += r.dir * stepDist;
                    r.traveled += stepDist;
                }

                // Ground continuously over BRANCH sidewalks, curbs, ramps & stairs!
                Vector3 gPos = SnapToGroundNear(r.pos, r.pos.y);
                r.pos.y = Mathf.Lerp(r.pos.y, gPos.y, Mathf.Clamp01(dt * 24f));

                if (r.root != null)
                {
                    r.root.transform.position = r.pos;
                    r.root.transform.rotation = Quaternion.LookRotation(r.dir, Vector3.up);
                    if (r.liveAnim != null)
                    {
                        // Multi-part live animation: unwinding brass key + 1:1 wheel spin + springy chassis rattle
                        // (while RacerAxleFront & RacerAxleRear stay planted cleanly flat on the concrete street!)
                        float progress01 = Mathf.Clamp01(r.traveled / Mathf.Max(0.1f, r.maxDist));
                        r.liveAnim.StepZooming(dt, actualStepDist, racerGroundScale, bankSign, r.lockedBot != null, progress01);
                    }
                    else if (r.visualTr != null)
                    {
                        float buzzY = Mathf.Abs(Mathf.Sin(r.elapsed * 38f)) * 0.012f;
                        float buzzRoll = Mathf.Sin(r.elapsed * 34f) * 3.5f - bankSign * 10f;
                        float pitch = r.lockedBot != null ? -4.5f : -1.5f;
                        r.visualTr.localPosition = new Vector3(0f, buzzY, 0f);
                        r.visualTr.localRotation = Quaternion.Euler(pitch, 0f, buzzRoll);
                    }
                }

                // Lush backlit Manila sidewalk dust trail plumes behind zooming multi-part wind-up racer!
                r.dustTimer -= dt;
                if (r.dustTimer <= 0f)
                {
                    r.dustTimer = r.lockedBot != null ? 0.12f : 0.16f;
                    ManoyVFXFactory.SpawnRacerDustTrail(
                        r.pos - r.dir * 0.14f,
                        Quaternion.LookRotation(r.dir, Vector3.up),
                        scale: r.lockedBot != null ? 0.64f : 0.52f);
                }

                // Check Tag Runner contact (< 0.95m horizontal) against active BlendTargetBots!
                BlendTargetBot taggedBot = FindBotContact(r.pos, racerTagHitRadius, maxDy: 1.65f);
                if (taggedBot != null)
                {
                    Vector3 popPos = taggedBot.transform.position + Vector3.up * 0.72f;
                    ManoyAudioSynth.PlayRacerHornChirpTag(popPos);
                    ManoyVFXFactory.SpawnTagHitPop(popPos, scale: 1.25f);
                    ManoyVFXFactory.SpawnRacerDustTrail(r.pos, Quaternion.LookRotation(r.dir, Vector3.up), scale: 0.72f);

                    taggedBot.TriggerReveal(racerRevealDuration);
                    PlaytestHitmarker.Trigger(ManoyVFXFactory.ColRacerYellow, false);
                    ShowToast("TAG RUNNER FOUND ENEMY (3s REVEAL)!", 2.4f);

                    if (r.root != null) Destroy(r.root);
                    _activeRacers.RemoveAt(i);
                    continue;
                }

                if (r.traveled >= r.maxDist)
                    finished = true;

                if (finished)
                {
                    ManoyVFXFactory.SpawnRacerDustTrail(r.pos, Quaternion.LookRotation(r.dir, Vector3.up), scale: 0.64f);
                    if (r.root != null) Destroy(r.root);
                    _activeRacers.RemoveAt(i);
                }
            }
        }

        private BlendTargetBot FindNearestBotInRacerCone(Vector3 origin, Vector3 flatDir)
        {
            float cosHalf = Mathf.Cos(racerDetectHalfAngleDeg * Mathf.Deg2Rad);
            float maxRSq = racerDetectRange * racerDetectRange;
            BlendTargetBot best = null;
            float bestDistSq = maxRSq;

            var bots = GetActiveBotsSnapshot();
            for (int i = 0; i < bots.Count; i++)
            {
                var bot = bots[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;

                Vector3 delta = bot.transform.position - origin;
                if (Mathf.Abs(delta.y) > 2.2f) continue;

                Vector3 flat = new Vector3(delta.x, 0f, delta.z);
                float dSq = flat.sqrMagnitude;
                if (dSq > bestDistSq || dSq < 0.0001f) continue;

                float dist = Mathf.Sqrt(dSq);
                float dot = Vector3.Dot(flat / dist, flatDir);
                if (dist > 2.4f && dot < cosHalf) continue;

                // Clear line-of-sight guard so racer doesn't try to chase through thick walls!
                Vector3 eyeFrom = origin + Vector3.up * 0.35f;
                Vector3 eyeTo = bot.transform.position + Vector3.up * 0.65f;
                if (Physics.Linecast(eyeFrom, eyeTo, WallOnlyMask, QueryTriggerInteraction.Ignore))
                    continue;

                bestDistSq = dSq;
                best = bot;
            }
            return best;
        }

        // =====================================================================
        // SKILL 2 [C]: YOU'RE IT! (INSTANT CAST · 8.0s · 3 TAG SHOTS · 3s REVEAL!)
        // =====================================================================

        private void CastYoureItBuffInstant()
        {
            if (Time.time < _youreItReadyAt)
            {
                ShowToast($"YOU'RE IT! RECHARGING ({(_youreItReadyAt - Time.time):0.0}s)!", 1.2f);
                return;
            }

            // Cleanly stow any equipped Racer/Kariling prop first so Manoy's slingshot is immediately in hand!
            CancelEquip(false);
            HideAllHandProps();
            HideAllPreviews();
            _hideSlingshotUntil = 0f;

            _youreItReadyAt = Time.time + youreItCooldown;
            _youreItTimer = youreItDuration;
            _youreItCharges = Mathf.Max(1, youreItMaxCharges);

            // Spawn / refresh orbiting SM_FX_Manoy_TayaBuffOrbit + 3 SM_FX_Manoy_TayaTagPip medallions!
            if (_tayaBuffVisual != null)
            {
                Destroy(_tayaBuffVisual.gameObject);
                _tayaBuffVisual = null;
            }
            _tayaBuffVisual = ManoyVFXFactory.SpawnTayaBuffVisual(transform);
            _tayaBuffVisual.SetRemainingPips(_youreItCharges);

            ManoyAudioSynth.PlayTayaBuffCast(_audio);
            ShowToast($"YOU'RE IT! {_youreItCharges} TAG SHOTS ACTIVE ({youreItDuration:0}s)!", 2.2f);

            // Expressive instant buff cast: plays on Layer 1 while moving/sprinting OR Layer 0 when stationary,
            // NEVER locking locomotion or Tirador (ready to shoot within 0.35s!).
            _tayaBuffCastTimer = youreItCastAnimDuration;
            _tayaBuffCastElapsed = 0f;
            _tayaBuffCastUseLayer1 = IsMovingOrAirOrCrouch();

            if (_tayaBuffCastUseLayer1)
            {
                TryCrossFade("TayaBuff_Cast", 0.04f, 1);
            }
            else
            {
                TryCrossFade("TayaBuff_Cast", 0.04f, 0);
                TryCrossFade("TayaBuff_Cast", 0.04f, 1);
            }
        }

        private void TickYoureItBuff(float dt)
        {
            if (_tayaBuffCastTimer > 0f)
            {
                _tayaBuffCastElapsed += dt;
                _tayaBuffCastTimer -= dt;

                // If Manoy starts sprinting mid-cast, hand upper-body cleanly to Layer 1!
                if (!_tayaBuffCastUseLayer1 && IsMovingOrAirOrCrouch())
                    _tayaBuffCastUseLayer1 = true;

                // Yield upper-body cast immediately if player starts aiming/drawing Tirador (responsive within 0.35s!)
                bool playerShootingNow = tps != null && (tps.IsCharging || tps.IsReloading);
                if (playerShootingNow || _tayaBuffCastTimer <= 0f)
                {
                    _tayaBuffCastTimer = 0f;
                    _tayaBuffCastUseLayer1 = false;
                    if (_equippedSkill == EquippedSkill.None && _castAction == CastAction.None &&
                        _anim != null && _anim.isActiveAndEnabled && _anim.layerCount > 1)
                    {
                        TryCrossFade("UpperEmpty", 0.06f, 1);
                    }
                }
            }

            if (_youreItTimer > 0f)
            {
                _youreItTimer -= dt;
                if (_youreItTimer <= 0f || _youreItCharges <= 0)
                {
                    EndYoureItBuff();
                }
            }
        }

        private void EndYoureItBuff()
        {
            _youreItTimer = 0f;
            _youreItCharges = 0;
            if (_tayaBuffVisual != null)
            {
                _tayaBuffVisual.SetRemainingPips(0);
                _tayaBuffVisual.FadeOutAndDestroy();
                _tayaBuffVisual = null;
            }
        }

        // =====================================================================
        // SKILL 3 [X]: TIRE ROLL CRASH (KARILING · 20m ROLL · 1.0s KNOCKDOWN!)
        // =====================================================================

        private void ToggleEquipKariling()
        {
            if (_equippedSkill == EquippedSkill.Kariling)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _karilingReadyAt)
            {
                ShowToast($"TIRE ROLL RECHARGING ({(_karilingReadyAt - Time.time):0.0}s)!", 1.2f);
                return;
            }

            CancelEquip(false);
            _tayaBuffCastTimer = 0f;
            _tayaBuffCastUseLayer1 = false;
            _equippedSkill = EquippedSkill.Kariling;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            HideAllHandProps();
            HideAllPreviews();
            if (_handTireGo != null) _handTireGo.SetActive(true);
            if (_handStickGo != null) _handStickGo.SetActive(true);
            if (_karilingCenterRoot != null) _karilingCenterRoot.SetActive(true);
            if (_karilingLeftRoot != null) _karilingLeftRoot.SetActive(true);
            if (_karilingRightRoot != null) _karilingRightRoot.SetActive(true);
            if (_karilingEndRing != null) _karilingEndRing.SetActive(true);

            ManoyAudioSynth.PlayKarilingEquip(_audio);
            TryCrossFade("Kariling_Equip", 0.05f, 0);
            TryCrossFade("Kariling_Equip", 0.05f, 1);
            UpdateKarilingPreview();
        }

        private void UpdateKarilingPreview()
        {
            _karilingPreviewPlan = ComputeGroundLanePlan(karilingMaxDistance, castRadius: 0.26f);
            UpdateLaneLines(
                _karilingPreviewPlan,
                _karilingCenterLine, _karilingLeftLine, _karilingRightLine, _karilingEndRing,
                halfTrackWidth: 0.34f, lineLiftY: 0.048f);
        }

        private void CastKarilingPush()
        {
            UpdateKarilingPreview();
            _karilingPendingPlan = _karilingPreviewPlan;

            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            HideAllPreviews();

            transform.rotation = Quaternion.LookRotation(_karilingPendingPlan.flatDir, Vector3.up);
            _karilingReadyAt = Time.time + karilingCooldown;
            StartFullBodyCast(CastAction.KarilingPush, karilingCastAnimDuration, "Kariling_PushCast");
            if (_handTireGo != null) _handTireGo.SetActive(true);
            if (_handStickGo != null) _handStickGo.SetActive(true);
        }

        private void ExecuteKarilingLaunch()
        {
            // Release upright tire off the bamboo stick while stick stays in hand through follow-through!
            if (_handTireGo != null) _handTireGo.SetActive(false);

            Vector3 fwd = _karilingPendingPlan.flatDir;
            float tireRadius = ManoyVFXFactory.KARILING_TIRE_RADIUS * karilingLaunchScale;
            Vector3 groundStart = SnapToGround(transform.position + fwd * 0.72f + transform.right * 0.14f);
            Vector3 centerStart = groundStart + Vector3.up * tireRadius;

            var root = new GameObject("FX_Manoy_KarilingTire_Live");
            root.transform.position = centerStart;
            root.transform.rotation = Quaternion.LookRotation(fwd, Vector3.up);

            // Clean gyroscopic tilt pivot (handles authentic Kariling wobble-to-stable camber lean without gimbal conflict!)
            var tiltPivot = new GameObject("KarilingGyroTiltPivot");
            tiltPivot.transform.SetParent(root.transform, false);
            tiltPivot.transform.localPosition = Vector3.zero;
            tiltPivot.transform.localRotation = Quaternion.identity;

            var tireGo = ManoyVFXFactory.SpawnKarilingTire(tiltPivot.transform, scale: karilingLaunchScale);

            ManoyAudioSynth.PlayKarilingPushLaunch(_audio);
            ManoyVFXFactory.SpawnRacerDustTrail(groundStart - fwd * 0.15f, Quaternion.LookRotation(fwd, Vector3.up), scale: 0.74f);

            _activeTires.Add(new ActiveKarilingTire
            {
                root = root,
                tireTiltTr = tiltPivot.transform,
                tireSpinTr = tireGo.transform,
                pos = centerStart,
                dir = fwd,
                radius = tireRadius,
                speed = karilingRollSpeed,
                traveled = 0f,
                maxDist = karilingMaxDistance,
                elapsed = 0f,
                dustTimer = 0.11f,
                wobbleSign = UnityEngine.Random.value > 0.5f ? 1f : -1f,
                tumbling = false,
                tumbleTimer = 0f,
                tumbleDuration = 0.44f
            });
        }

        private void TickActiveKarilingTires(float dt)
        {
            for (int i = _activeTires.Count - 1; i >= 0; i--)
            {
                var tr = _activeTires[i];
                tr.elapsed += dt;

                if (tr.tumbling)
                {
                    tr.tumbleTimer += dt;
                    float u = Mathf.Clamp01(tr.tumbleTimer / Mathf.Max(0.15f, tr.tumbleDuration));
                    tr.tumbleVel.y -= 13.5f * dt;
                    tr.pos += tr.tumbleVel * dt;
                    Vector3 gNow = SnapToGroundNear(tr.pos, tr.pos.y - tr.radius);
                    if (tr.pos.y < gNow.y + tr.radius * 0.45f)
                    {
                        tr.pos.y = gNow.y + tr.radius * 0.45f;
                        tr.tumbleVel.y = Mathf.Abs(tr.tumbleVel.y) * 0.42f;
                        tr.tumbleVel.x *= 0.72f;
                        tr.tumbleVel.z *= 0.72f;
                    }
                    if (tr.root != null)
                    {
                        tr.root.transform.position = tr.pos;
                        float fadeScale = Mathf.Lerp(1.0f, 0.10f, Mathf.SmoothStep(0.55f, 1.0f, u));
                        tr.root.transform.localScale = Vector3.one * fadeScale;
                        if (tr.tireSpinTr != null)
                            tr.tireSpinTr.Rotate(tr.tumbleAxis * (520f * dt), Space.Self);
                    }
                    if (u >= 1f)
                    {
                        if (tr.root != null) Destroy(tr.root);
                        _activeTires.RemoveAt(i);
                    }
                    continue;
                }

                // Authentic Filipino Kariling push-off impulse: snappy initial bamboo wrist-flick burst settling cleanly to cruise!
                float pushImpulseMul = 1f + 0.22f * Mathf.Exp(-tr.elapsed * 14f);
                float stepDist = tr.speed * pushImpulseMul * dt;
                bool hitWall = false;
                Vector3 wallHitPt = tr.pos;
                Vector3 wallNormal = -tr.dir;

                // Check solid BRANCH wall impact along straight rolling path!
                if (stepDist > 0.0005f &&
                    Physics.SphereCast(tr.pos, tr.radius * 0.88f, tr.dir, out RaycastHit wHit, stepDist + 0.08f, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                    (wHit.collider == null || !wHit.collider.transform.IsChildOf(transform)) &&
                    Mathf.Abs(wHit.normal.y) < 0.62f)
                {
                    hitWall = true;
                    wallHitPt = wHit.point + wHit.normal * (tr.radius * 0.45f);
                    wallNormal = wHit.normal;
                    tr.pos = wallHitPt;
                    tr.traveled += Mathf.Max(0f, wHit.distance);
                }
                else
                {
                    tr.pos += tr.dir * stepDist;
                    tr.traveled += stepDist;
                }

                // Follow grounded BRANCH terrain height continuously!
                Vector3 gPos = SnapToGroundNear(tr.pos, tr.pos.y - tr.radius);
                float targetCenterY = gPos.y + tr.radius;
                tr.pos.y = Mathf.Lerp(tr.pos.y, targetCenterY, Mathf.Clamp01(dt * 26f));

                if (tr.root != null)
                {
                    tr.root.transform.position = tr.pos;
                    tr.root.transform.rotation = Quaternion.LookRotation(tr.dir, Vector3.up);

                    // Authentic Kariling gyroscopic wobble-to-stable roll physics:
                    // Subtle +/-8 deg camber lean right off the bamboo stick that smooths cleanly into razor-straight
                    // high-speed gyroscopic stability across the street sprint, gently wobbling again near end-of-roll!
                    if (tr.tireTiltTr != null)
                    {
                        float launchWobble = Mathf.Exp(-tr.traveled * 0.92f) * 8.2f;
                        float endWobble = Mathf.SmoothStep(tr.maxDist - 3.2f, tr.maxDist, tr.traveled) * 7.2f;
                        float wobbleAmp = Mathf.Max(launchWobble, endWobble);
                        float phase = tr.elapsed * 15.5f * tr.wobbleSign;
                        float camberRollDeg = Mathf.Sin(phase) * wobbleAmp;
                        float precessYawDeg = Mathf.Cos(phase) * (wobbleAmp * 0.28f);
                        tr.tireTiltTr.localRotation = Quaternion.Euler(0f, precessYawDeg, camberRollDeg);
                    }

                    if (tr.tireSpinTr != null)
                    {
                        // Spin briskly around local X (+X rolls top +Y forward toward +Z!) so chalk stripes flash vividly!
                        float rollDeg = (stepDist / Mathf.Max(0.10f, tr.radius)) * Mathf.Rad2Deg * 1.12f;
                        tr.tireSpinTr.Rotate(Vector3.right, rollDeg, Space.Self);
                    }
                }

                // Lush backlit Manila street dust plumes trailing behind rolling Kariling tire!
                tr.dustTimer -= dt;
                if (tr.dustTimer <= 0f)
                {
                    tr.dustTimer = 0.14f;
                    Vector3 dustPos = new Vector3(tr.pos.x, gPos.y, tr.pos.z) - tr.dir * (tr.radius * 0.75f);
                    ManoyVFXFactory.SpawnRacerDustTrail(dustPos, Quaternion.LookRotation(tr.dir, Vector3.up), scale: 0.74f);
                }

                // Hit FIRST active BlendTargetBot (< 0.95m horizontal) -> 1.0s Kariling Knockdown + Crash VFX!
                BlendTargetBot hitBot = FindBotContact(new Vector3(tr.pos.x, gPos.y, tr.pos.z), karilingHitRadius, maxDy: 1.55f);
                if (hitBot != null)
                {
                    Vector3 botGround = SnapToGroundNear(hitBot.transform.position, hitBot.transform.position.y);
                    ManoyVFXFactory.SpawnKarilingCrashBurst(botGround, scale: 1.02f);
                    ManoyAudioSynth.PlayKarilingCrashKnockdown(botGround + Vector3.up * 0.45f);

                    // Face bot smoothly toward the incoming tire so shin-sweep & butt-flop read crisply!
                    Vector3 faceTire = new Vector3(-tr.dir.x, 0f, -tr.dir.z);
                    if (faceTire.sqrMagnitude > 0.001f)
                        hitBot.transform.rotation = Quaternion.LookRotation(faceTire.normalized, Vector3.up);

                    hitBot.TriggerKarilingKnockdown(karilingKnockdownDuration);
                    PlaytestHitmarker.Trigger(ManoyVFXFactory.ColTayaOrange, false);
                    ShowToast("KARILING CRASH! ENEMY KNOCKED DOWN (1.0s)!", 2.4f);

                    // Comedic bounce-tumble deflection off the knocked-down bot before despawning cleanly!
                    Vector3 sideBounce = Vector3.Cross(Vector3.up, tr.dir).normalized * (UnityEngine.Random.value > 0.5f ? 1f : -1f);
                    tr.tumbling = true;
                    tr.tumbleTimer = 0f;
                    tr.tumbleDuration = 0.46f;
                    tr.tumbleVel = (-tr.dir * 2.4f + sideBounce * 3.1f + Vector3.up * 3.6f);
                    tr.tumbleAxis = new Vector3(0.45f, 0.35f, 0.82f).normalized;
                    continue;
                }

                if (hitWall)
                {
                    Vector3 wallGround = new Vector3(wallHitPt.x, gPos.y, wallHitPt.z);
                    ManoyVFXFactory.SpawnKarilingCrashBurst(wallGround, scale: 0.72f);
                    ManoyAudioSynth.PlayKarilingCrashKnockdown(wallHitPt);

                    tr.tumbling = true;
                    tr.tumbleTimer = 0f;
                    tr.tumbleDuration = 0.42f;
                    Vector3 refl = Vector3.Reflect(tr.dir, new Vector3(wallNormal.x, 0f, wallNormal.z).normalized);
                    tr.tumbleVel = refl * 3.2f + Vector3.up * 3.1f;
                    tr.tumbleAxis = new Vector3(-0.55f, 0.40f, 0.72f).normalized;
                    continue;
                }

                if (tr.traveled >= tr.maxDist)
                {
                    // Gentle street-race end-of-roll wobble & dust puff!
                    ManoyVFXFactory.SpawnRacerDustTrail(new Vector3(tr.pos.x, gPos.y, tr.pos.z), Quaternion.LookRotation(tr.dir, Vector3.up), scale: 0.78f);
                    tr.tumbling = true;
                    tr.tumbleTimer = 0f;
                    tr.tumbleDuration = 0.36f;
                    tr.tumbleVel = tr.dir * 2.6f + Vector3.up * 0.9f;
                    tr.tumbleAxis = new Vector3(0.25f, 0.15f, 0.96f).normalized;
                }
            }
        }

        // =====================================================================
        // FULL-BODY CAST RUNNER (SKILL 1 RACER LAUNCH & SKILL 3 KARILING PUSH)
        // =====================================================================

        private void StartFullBodyCast(CastAction action, float duration, string stateName)
        {
            _castAction = action;
            _castTimer = Mathf.Max(0.25f, duration);
            _castElapsed = 0f;
            _castPayloadFired = false;
            _tayaBuffCastTimer = 0f;
            _tayaBuffCastUseLayer1 = false;
            _hideSlingshotUntil = Time.time + _castTimer + 0.06f;

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                _anim.SetFloat(HashSpeed, 0f);
                if (_anim.layerCount > 1)
                {
                    TryCrossFade("UpperEmpty", 0.04f, 1);
                    _anim.SetLayerWeight(1, 0f);
                }
                TryCrossFade(stateName, 0.04f, 0);
            }
        }

        private void TickFullBodyCast(float dt)
        {
            if (_castAction == CastAction.None) return;

            _castElapsed += dt;
            _castTimer -= dt;

            if (!_castPayloadFired)
            {
                float triggerAt = _castAction == CastAction.RacerLaunch ? racerReleaseDelay : karilingReleaseDelay;
                if (_castElapsed >= triggerAt)
                {
                    _castPayloadFired = true;
                    FireCastPayload(_castAction);
                }
            }

            if (_castTimer <= 0f)
            {
                if (!_castPayloadFired)
                {
                    _castPayloadFired = true;
                    FireCastPayload(_castAction);
                }
                _castAction = CastAction.None;
                _castTimer = 0f;
                HideAllHandProps();
                TryCrossFade("Idle", 0.10f, 0);
            }
        }

        private void FireCastPayload(CastAction action)
        {
            if (action == CastAction.RacerLaunch) ExecuteRacerLaunch();
            else if (action == CastAction.KarilingPush) ExecuteKarilingLaunch();
        }

        // =====================================================================
        // FRAME UPDATE & HAND-LOCKED PROP ANCHORING
        // =====================================================================

        private void Update()
        {
            float dt = Time.deltaTime;

            // Movement-aware standing <-> moving Layer 0/1 handoff + live lane previews!
            if (_equippedSkill != EquippedSkill.None && !IsFullBodyActionLocked)
            {
                bool nowUpper = IsMovingOrAirOrCrouch();
                if (_wasUpperBodyEquip && !nowUpper)
                {
                    string holdState = _equippedSkill == EquippedSkill.Racer ? "Racer_HoldLoop" : "Kariling_HoldLoop";
                    TryCrossFade(holdState, 0.08f, 0);
                }
                _wasUpperBodyEquip = nowUpper;

                if (_equippedSkill == EquippedSkill.Racer)
                {
                    _racerEquipElapsed += dt;
                    UpdateRacerPreview();
                    if (_handRacerAnim != null)
                    {
                        // First 0.78s (Racer_Equip 24f): crisp 2-burst brass key cranking; thereafter eager HoldLoop buzz!
                        if (_racerEquipElapsed < 0.78f)
                            _handRacerAnim.SetEquipCranking(_racerEquipElapsed);
                        else
                            _handRacerAnim.SetHoldBuzzing(Time.time);
                    }
                }
                else if (_equippedSkill == EquippedSkill.Kariling)
                {
                    UpdateKarilingPreview();
                }
            }

            if (_castAction == CastAction.RacerLaunch && _handRacerAnim != null && _handRacerGo != null && _handRacerGo.activeSelf)
            {
                _handRacerAnim.SetLaunchCrouch(_castElapsed);
            }

            TickFullBodyCast(dt);
            TickYoureItBuff(dt);
            TickActiveRacers(dt);
            TickActiveKarilingTires(dt);

            // Subtle energetic FOV punch on Kariling shove & Racer flick launch!
            float wantFov = _castAction == CastAction.KarilingPush ? 3.6f
                          : (_castAction == CastAction.RacerLaunch ? 2.4f
                          : (_tayaBuffCastTimer > 0f ? 1.8f : 0f));
            _fovOffset = Mathf.Lerp(_fovOffset, wantFov, dt * 8f);

            // Contextual Desktop + Mobile tactical prompt banner
            if (_equippedSkill == EquippedSkill.Racer)
            {
                ActivePromptBanner = "TAG RUNNER (25m WIND-UP RACER · SMART CHASE · 3s REVEAL) · [LMB] ZOOM!  ·  [RMB] CANCEL";
            }
            else if (_equippedSkill == EquippedSkill.Kariling)
            {
                ActivePromptBanner = "TIRE ROLL CRASH (20m KARILING · 1.0s KNOCKDOWN) · [LMB] PUSH!  ·  [RMB] CANCEL";
            }
            else if (IsYoureItActive)
            {
                ActivePromptBanner = $"YOU'RE IT! · {_youreItCharges} TAG SHOTS LEFT ({_youreItTimer:0.0}s)";
            }
            else
            {
                ActivePromptBanner = "";
            }
        }

        private void LateUpdate()
        {
            if (_handRacerGo != null && _handRacerGo.activeSelf)
                AnchorRacerToHands();
            if ((_handTireGo != null && _handTireGo.activeSelf) || (_handStickGo != null && _handStickGo.activeSelf))
                AnchorKarilingProps();
        }

        private void AnchorRacerToHands()
        {
            Vector3 fwd = transform.forward;
            if (_castAction == CastAction.RacerLaunch && _boneHandR != null)
            {
                // Track-starter low crouch release: racer drops right under Manoy's flicking right fingertips!
                Vector3 handFwd = _boneHandR.up.sqrMagnitude > 1e-4f ? _boneHandR.up.normalized : fwd;
                Vector3 p = _boneHandR.position + handFwd * 0.06f - Vector3.up * 0.04f;
                p.y = Mathf.Max(transform.position.y, p.y);
                _handRacerGo.transform.position = p;
                _handRacerGo.transform.rotation = Quaternion.LookRotation(fwd, Vector3.up);
                return;
            }

            if (_boneHandL != null)
            {
                // Cradled cleanly in cupped left palm; angles rear-roof brass key toward cranking right fingers during Equip!
                Vector3 handFwd = _boneHandL.up.sqrMagnitude > 1e-4f ? _boneHandL.up.normalized : fwd;
                bool cranking = _racerEquipElapsed < 0.78f;
                float buzzAmp = cranking ? 0.5f : 1.0f;
                float buzzX = Mathf.Sin(Time.time * 42f) * 0.003f * buzzAmp;
                float buzzY = Mathf.Cos(Time.time * 54f) * 0.0025f * buzzAmp;
                float yawAng = cranking ? -24f : -14f;
                Vector3 pos = _boneHandL.position + handFwd * 0.042f + Vector3.up * (0.014f + buzzY) + transform.right * (0.024f + buzzX);
                _handRacerGo.transform.position = pos;
                _handRacerGo.transform.rotation = Quaternion.LookRotation(fwd, Vector3.up) * Quaternion.Euler(4f, yawAng, Mathf.Sin(Time.time * 38f) * 2.5f * buzzAmp);
            }
            else
            {
                _handRacerGo.transform.position = transform.position + Vector3.up * 0.54f + fwd * 0.24f + transform.right * 0.06f;
                _handRacerGo.transform.rotation = Quaternion.LookRotation(fwd, Vector3.up);
            }
        }

        private void AnchorKarilingProps()
        {
            Vector3 fwd = transform.forward;
            Vector3 right = transform.right;
            float heldTireR = ManoyVFXFactory.KARILING_TIRE_RADIUS * 0.84f;

            // 1. Upright Kariling Tire grounded beside right hip (under left steadying palm w/ subtle balance sway!)
            Vector3 tireCenter;
            float idleSwayRoll = _castAction == CastAction.None ? Mathf.Sin(Time.time * 4.2f) * 2.4f : 0f;
            if (_boneHandL != null && _handTireGo != null && _handTireGo.activeSelf)
            {
                Vector3 pL = _boneHandL.position + fwd * 0.04f;
                float gY = transform.position.y;
                tireCenter = new Vector3(pL.x + right.x * 0.03f, gY + heldTireR, pL.z + right.z * 0.03f);
                _handTireGo.transform.position = tireCenter;
                _handTireGo.transform.rotation = Quaternion.LookRotation(fwd, Vector3.up) * Quaternion.Euler(0f, -4f, idleSwayRoll);
            }
            else
            {
                tireCenter = transform.position + right * 0.16f + fwd * 0.34f + Vector3.up * heldTireR;
                if (_handTireGo != null && _handTireGo.activeSelf)
                {
                    _handTireGo.transform.position = tireCenter;
                    _handTireGo.transform.rotation = Quaternion.LookRotation(fwd, Vector3.up) * Quaternion.Euler(0f, 0f, idleSwayRoll);
                }
            }

            // 2. Bamboo Pusher Stick held in right hand_r with forked Y-cradle hugging TOP-BACK rubber tread (~10:30 o'clock!)
            if (_handStickGo != null && _handStickGo.activeSelf)
            {
                Vector3 gripPos = _boneHandR != null
                    ? _boneHandR.position + (_boneHandR.up.sqrMagnitude > 1e-4f ? _boneHandR.up.normalized * 0.018f : Vector3.zero)
                    : (transform.position + Vector3.up * 0.52f + right * 0.21f - fwd * 0.02f);

                Vector3 aimDir;
                if (_handTireGo != null && _handTireGo.activeSelf)
                {
                    // Authentic Filipino Kariling technique: notched bamboo fork cradles TOP-BACK tread (~10:30 o'clock!)
                    Vector3 topBackTread = tireCenter - fwd * (heldTireR * 0.70f) + Vector3.up * (heldTireR * 0.72f);
                    Vector3 toTread = topBackTread - gripPos;
                    aimDir = toTread.sqrMagnitude > 0.002f ? toTread.normalized : (fwd - Vector3.up * 0.30f).normalized;
                }
                else
                {
                    // Crisp wrist-snap follow-through shove after releasing tire!
                    aimDir = (fwd - Vector3.up * 0.22f).normalized;
                }

                _handStickGo.transform.position = gripPos;
                _handStickGo.transform.rotation = Quaternion.LookRotation(aimDir, Vector3.up);
            }
        }

        // =====================================================================
        // HELPERS (ZERO DEPRECATED API WARNINGS IN UNITY 6.6!)
        // =====================================================================

        private readonly List<BlendTargetBot> _botQueryBuf = new List<BlendTargetBot>(16);

        private List<BlendTargetBot> GetActiveBotsSnapshot()
        {
            if (BlendTargetBot.AllActive.Count > 0)
                return BlendTargetBot.AllActive;

            _botQueryBuf.Clear();
            var found = FindObjectsByType<BlendTargetBot>(FindObjectsInactive.Exclude, FindObjectsSortMode.None);
            for (int i = 0; i < found.Length; i++)
                if (found[i] != null) _botQueryBuf.Add(found[i]);
            return _botQueryBuf;
        }

        private BlendTargetBot FindBotContact(Vector3 worldPos, float radius, float maxDy)
        {
            float rSq = radius * radius;
            BlendTargetBot best = null;
            float bestDistSq = rSq;

            var bots = GetActiveBotsSnapshot();
            for (int i = 0; i < bots.Count; i++)
            {
                var bot = bots[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;

                Vector3 delta = bot.transform.position - worldPos;
                if (Mathf.Abs(delta.y) > maxDy) continue;

                float flatSq = delta.x * delta.x + delta.z * delta.z;
                if (flatSq <= bestDistSq)
                {
                    bestDistSq = flatSq;
                    best = bot;
                }
            }
            return best;
        }

        private bool IsMovingOrAirOrCrouch()
        {
            if (tps != null && tps.IsCrouching) return true;
            if (_cc != null && !_cc.isGrounded) return true;
            Vector2 mv = ReadRawMoveInput();
            return mv.sqrMagnitude > 0.04f;
        }

        private Transform GetActiveCameraTransform()
        {
            if (tps != null && tps.cameraTransform != null) return tps.cameraTransform;
            return Camera.main != null ? Camera.main.transform : null;
        }

        private Vector3 GetCameraFlatForward()
        {
            Transform camTr = GetActiveCameraTransform();
            Vector3 dir = camTr != null ? camTr.forward : transform.forward;
            dir.y = 0f;
            if (dir.sqrMagnitude < 1e-4f) dir = transform.forward;
            dir.y = 0f;
            return dir.sqrMagnitude > 1e-4f ? dir.normalized : Vector3.forward;
        }

        private Vector3 SnapToGround(Vector3 p)
        {
            if (Physics.Raycast(p + Vector3.up * 3.5f, Vector3.down, out RaycastHit hit, 14f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                return hit.point;
            return new Vector3(p.x, transform.position.y, p.z);
        }

        private Vector3 SnapToGroundNear(Vector3 p, float refY)
        {
            Vector3 probe = new Vector3(p.x, refY + 1.35f, p.z);
            if (Physics.Raycast(probe, Vector3.down, out RaycastHit hit, 4.5f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                return hit.point;
            return new Vector3(p.x, refY, p.z);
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
