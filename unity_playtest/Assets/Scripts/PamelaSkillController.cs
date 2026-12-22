using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Kalyeah.Playtest
{
    /// <summary>
    /// Complete 1:1 Blender-Faithful 3-Skill Controller for Hero #8: C11_Pamela
    /// (Controller — Holens Marble Spill / Patintero Line Guard Ambush / Bangkang Papel Paper Swan Boat)!
    /// Implements IYoungstarSkillController for seamless integration with BlendYoungstarTPSController,
    /// PlaytestSceneHUD, MobileTouchControls, and BlendTargetBot:
    /// - Skill 1 [Z]: Marble Spill (Holens · 100 Tansan · 1 Charge · 8s CD) — equips gleaming glass holen cluster in
    ///                hand_r (Holens_Equip -> Holens_HoldLoop, movement-aware) with live 3-16m 1-wall-bounce curved
    ///                toss arc + 3.0m cerulean ground preview ring; [LMB]/SPILL! tosses scattering marbles blooming
    ///                SpawnHolensSpillField(landPos, 3.0m, 4.0s) tripping enemies walking across for 0.5s!
    /// - Skill 2 [C]: Line Guard Ambush (Patintero · 250 Tansan · 1 Charge · 14s CD) — equips SM_Prop_ChalkStick in
    ///                hand_r (Patintero_Equip -> Patintero_HoldLoop, movement-aware) with live rotatable 8.0m chalk
    ///                trap-line preview (2.5-12.0m ahead, [RMB]/[R]/Mobile ROTATE toggles Perpendicular <-> Parallel);
    ///                [LMB]/DRAW! sweeps Patintero_DrawCast placing hidden PamelaPatinteroTrapRunner that erupts a
    ///                solid 8.0m x 3.2m x 0.34m Layer-8 sightline-blocking barrier BEHIND crossing enemies for 5.0s!
    /// - Skill 3 [X]: Paper Swan Boat (Bangkang Papel · 100 Tansan · 1 Charge · 10s CD) — equips SM_Prop_PaperSwanBoat
    ///                (Boat_Equip, movement-aware) with live forward launch arrow preview; [LMB]/LAUNCH! plays
    ///                Boat_Launch -> Boat_SteerLoop and enters LIVE STEERABLE SWAN BOAT MODE (5.2 m/s, up to 15.0m,
    ///                smooth chase camera 2.2m behind & 1.15m above, Desktop mouse/WASD + Mobile touch/joystick steering!);
    ///                [LMB]/LUNGE! or auto-contact (1.2m) triggers a 2.8m swan-leap lunge stunning enemies within 1.8m
    ///                for 0.75s with origami splash; [RMB]/[X]/CANCEL recalls early cleanly!
    /// </summary>
    public class PamelaSkillController : MonoBehaviour, IYoungstarSkillController
    {
        [Header("Core References (Auto-Wired by SceneBuilder)")]
        public BlendYoungstarTPSController tps;
        public LayerMask environmentMask = (1 << 0) | (1 << 8) | (1 << 10) | (1 << 11);

        [Header("Skill 1 [Z] — Marble Spill (Holens · 100 Tansan · 1 Charge)")]
        public float holensCooldown = 8.0f;
        public float holensMinRange = 3.0f;
        public float holensMaxRange = 16.0f;
        public float holensGravity = 13.5f;
        public float holensFieldRadius = 3.0f;
        public float holensFieldDuration = 4.0f;
        public float holensCastAnimDuration = 0.90f;    // 28f @ 30fps
        public float holensReleaseDelay = 0.34f;        // f10-f11 underhand scatter toss release!

        [Header("Skill 2 [C] — Line Guard Ambush (Patintero · 250 Tansan · 1 Charge)")]
        public float patinteroCooldown = 14.0f;
        public float patinteroMinRange = 2.5f;
        public float patinteroMaxRange = 12.0f;
        public float patinteroCastAnimDuration = 1.04f; // 32f @ 30fps
        public float patinteroReleaseDelay = 0.42f;     // f13-f14 sweeping sidewalk chalk lunge!

        [Header("Skill 3 [X] — Paper Swan Boat (Bangkang Papel · 100 Tansan · 1 Charge)")]
        public float boatCooldown = 10.0f;
        public float boatGlideSpeed = 5.2f;
        public float boatMaxDistance = 15.0f;
        public float boatLateralTurnDegPerSec = 135.0f;
        public float boatLaunchDelay = 0.24f;
        public float boatLaunchPhaseDuration = 0.38f;
        public float boatAutoLungeRadius = 1.20f;
        public float boatLungeDistance = 2.80f;
        public float boatLungeDuration = 0.34f;
        public float boatLungeStunRadius = 1.80f;
        public float boatStunDuration = 0.75f;
        public float boatCamBackDist = 2.20f;
        public float boatCamHeight = 1.15f;
        public float boatCamReturnDuration = 0.26f;

        private enum EquippedSkill { None, Holens, Patintero, Boat }
        private enum CastAction { None, HolensSpill, PatinteroDraw }
        private enum BoatPhase { None, Launching, Steering, Lunging, CamReturn }

        // =====================================================================
        // IYoungstarSkillController INTERFACE PROPERTIES
        // =====================================================================
        public bool IsSkillEquipped => _equippedSkill != EquippedSkill.None;

        public bool IsFullBodyActionLocked =>
            _castAction != CastAction.None ||
            _boatPhase == BoatPhase.Launching ||
            _boatPhase == BoatPhase.Steering ||
            _boatPhase == BoatPhase.Lunging;

        public bool WantsUpperBodySkillLayer =>
            !IsFullBodyActionLocked &&
            _equippedSkill != EquippedSkill.None &&
            IsMovingOrAirOrCrouch();

        public bool ShouldHideSlingshot =>
            _equippedSkill != EquippedSkill.None ||
            IsFullBodyActionLocked ||
            Time.time < _hideSlingshotUntil;

        public bool SuppressesGravityAndCC => false;
        public float MoveSpeedMultiplier => 1.0f;
        public float JumpHeightMultiplier => 1.0f;
        public string ActivePromptBanner { get; private set; } = "";

        private bool IsBoatDriving =>
            _boatPhase == BoatPhase.Launching ||
            _boatPhase == BoatPhase.Steering ||
            _boatPhase == BoatPhase.Lunging;

        // Cached rig, animator & audio
        private Animator _anim;
        private CharacterController _cc;
        private Transform _modelRoot;
        private Transform _boneHandL;
        private Transform _boneHandR;
        private AudioSource _audio;

        // Persistent handheld props
        private GameObject _handHolensGo;
        private GameObject _handChalkGo;
        private GameObject _handBoatGo;
        private PamelaSwanBoatLiveAnim _handBoatLiveAnim;

        // Live previews
        private Material _previewLineMat;

        private GameObject _holensArcRoot;
        private LineRenderer _holensArcLine;
        private GameObject _holensPreviewRing;

        private GameObject _patinteroGhostPreview;

        private GameObject _boatPreviewRoot;
        private LineRenderer _boatPreviewLine;
        private GameObject _boatPreviewEndRing;

        // Shared equip & cast state
        private EquippedSkill _equippedSkill = EquippedSkill.None;
        private CastAction _castAction = CastAction.None;
        private bool _wasUpperBodyEquip;
        private float _castTimer;
        private float _castElapsed;
        private bool _castPayloadFired;
        private float _hideSlingshotUntil;
        private float _fovOffset;

        // Skill 1 — Holens Marble Spill toss plan & active flights
        private struct HolensTossPlan
        {
            public Vector3 startPos;
            public Vector3 launchVel;
            public Vector3 flatDir;
            public Vector3 landPos;
        }

        private class ActiveHolensFlight
        {
            public GameObject root;
            public Transform clusterTr;
            public Vector3 pos;
            public Vector3 vel;
            public float elapsed;
            public int bounces;
        }

        private float _holensReadyAt;
        private HolensTossPlan _holensPreviewPlan;
        private HolensTossPlan _holensPendingPlan;
        private readonly List<Vector3> _holensArcPts = new List<Vector3>(42);
        private readonly List<ActiveHolensFlight> _activeHolensFlights = new List<ActiveHolensFlight>(3);
        private PamelaHolensFieldRunner _activeHolensField;

        // Skill 2 — Patintero rotatable trap-line state
        private float _patinteroReadyAt;
        private bool _patinteroParallel;
        private Vector3 _patinteroPreviewPos;
        private float _patinteroPreviewYaw;
        private Vector3 _patinteroPendingPos;
        private float _patinteroPendingYaw;
        private PamelaPatinteroTrapRunner _activePatinteroTrap;

        // Skill 3 — Paper Swan Boat (Bangkang Papel) live steerable chase & lunge state
        private float _boatReadyAt;
        private BoatPhase _boatPhase = BoatPhase.None;
        private float _boatPhaseElapsed;
        private bool _boatSpawnedOnLaunch;
        private Vector3 _boatLaunchStartPos;
        private Vector3 _boatLaunchFwd;

        private GameObject _liveBoatRoot;
        private Transform _liveBoatVisualPivot;
        private Transform _liveBoatWakePivot;
        private PamelaSwanBoatLiveAnim _liveBoatAnim;
        private AudioSource _liveBoatGlideAudio;

        private Vector3 _boatPos;
        private float _boatYaw;
        private float _boatDesiredYaw;
        private float _boatCamPitch = 14f;
        private float _boatBankDeg;
        private float _boatDistanceTraveled;
        private float _boatSteerElapsed;

        private float _preLaunchTpsYaw;
        private float _preLaunchTpsPitch;
        private float _prevTpsYaw;
        private float _prevTpsPitch;

        private Vector3 _lungeStartPos;
        private Vector3 _lungeTargetPos;
        private Vector3 _lungeDir;
        private float _lungeElapsed;
        private bool _lungeHitAnyBot;
        private readonly HashSet<BlendTargetBot> _lungeHitBots = new HashSet<BlendTargetBot>();

        private Vector3 _camReturnStartPos;
        private Quaternion _camReturnStartRot;
        private float _camReturnElapsed;
        private Vector3 _lastBoatCamPos;
        private Quaternion _lastBoatCamRot;
        private bool _hasBoatCamPose;

        private readonly List<BlendTargetBot> _botQueryBuf = new List<BlendTargetBot>(16);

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
            PamelaVFXFactory.EnsureLoaded();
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
            if (_handHolensGo != null) Destroy(_handHolensGo);
            if (_handChalkGo != null) Destroy(_handChalkGo);
            if (_handBoatGo != null) Destroy(_handBoatGo);
            if (_holensArcRoot != null) Destroy(_holensArcRoot);
            if (_holensPreviewRing != null) Destroy(_holensPreviewRing);
            if (_patinteroGhostPreview != null) Destroy(_patinteroGhostPreview);
            if (_boatPreviewRoot != null) Destroy(_boatPreviewRoot);
            if (_boatPreviewEndRing != null) Destroy(_boatPreviewEndRing);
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
            // 1. Handheld Hero Props: Glass Holens Cluster, Chalk Stick, Origami Paper Swan Boat
            _handHolensGo = PamelaVFXFactory.SpawnHolenHandCluster(transform, scale: 1.05f);
            _handHolensGo.SetActive(false);

            _handChalkGo = PamelaVFXFactory.SpawnChalkStick(transform, scale: 1.12f);
            _handChalkGo.name = "PROP_Pamela_HandChalkStick";
            _handChalkGo.SetActive(false);

            _handBoatGo = PamelaVFXFactory.SpawnPaperSwanBoat(transform, scale: 0.92f);
            _handBoatGo.name = "PROP_Pamela_HandPaperSwanBoat";
            _handBoatLiveAnim = PamelaVFXFactory.AttachSwanBoatLiveAnim(_handBoatGo, visualPivot: null, wakePivot: null);
            _handBoatGo.SetActive(false);

            _previewLineMat = PamelaVFXFactory.CreatePamelaPreviewLineMat();

            // 2. Skill 1 Holens Marble Spill live curved 1-bounce toss arc + exact 3.0m cerulean ground preview ring
            _holensArcRoot = CreateLineObject(
                "FX_Pamela_HolensArcPreview", _previewLineMat,
                PamelaVFXFactory.ColHolenAqua, PamelaVFXFactory.ColHolenPearl, PamelaVFXFactory.ColHolenCobalt,
                0.052f, 0.90f, out _holensArcLine);
            _holensArcRoot.SetActive(false);

            _holensPreviewRing = PamelaVFXFactory.SpawnGroundPreviewRing(null, holensFieldRadius);
            _holensPreviewRing.name = "FX_Pamela_HolensPreviewRing_3m";
            _holensPreviewRing.SetActive(false);

            // 3. Skill 2 Patintero Line Guard live rotatable 8.0m chalk line + low translucent barrier preview
            _patinteroGhostPreview = PamelaVFXFactory.SpawnPatinteroGhostPreview(null);
            _patinteroGhostPreview.SetActive(false);

            // 4. Skill 3 Paper Swan Boat live forward launch-arrow preview + compact landing reticle
            _boatPreviewRoot = CreateLineObject(
                "FX_Pamela_BoatLaunchPreview", _previewLineMat,
                PamelaVFXFactory.ColWaterFoam, PamelaVFXFactory.ColHolenAqua, PamelaVFXFactory.ColSwanRibbon,
                0.082f, 0.92f, out _boatPreviewLine);
            _boatPreviewRoot.SetActive(false);

            _boatPreviewEndRing = PamelaVFXFactory.SpawnGroundPreviewRing(null, 0.62f);
            _boatPreviewEndRing.name = "FX_Pamela_BoatLaunchReticle";
            _boatPreviewEndRing.SetActive(false);
        }

        private static GameObject CreateLineObject(
            string name, Material mat, Color c0, Color c1, Color c2, float width, float maxAlpha, out LineRenderer lr)
        {
            var go = new GameObject(name);
            lr = go.AddComponent<LineRenderer>();
            lr.sharedMaterial = mat;
            lr.useWorldSpace = true;
            lr.startWidth = width;
            lr.endWidth = width * 0.68f;
            lr.numCornerVertices = 4;
            lr.numCapVertices = 3;
            lr.shadowCastingMode = ShadowCastingMode.Off;
            lr.receiveShadows = false;

            var grad = new Gradient();
            grad.SetKeys(
                new[]
                {
                    new GradientColorKey(c0, 0.0f),
                    new GradientColorKey(c1, 0.5f),
                    new GradientColorKey(c2, 1.0f),
                },
                new[]
                {
                    new GradientAlphaKey(maxAlpha * 0.35f, 0.0f),
                    new GradientAlphaKey(maxAlpha, 0.45f),
                    new GradientAlphaKey(maxAlpha * 0.95f, 1.0f),
                });
            lr.colorGradient = grad;
            return go;
        }

        private void ForceResetLocalEquipAndCasts()
        {
            _equippedSkill = EquippedSkill.None;
            _castAction = CastAction.None;
            _boatPhase = BoatPhase.None;
            _wasUpperBodyEquip = false;
            _castTimer = 0f;
            _castElapsed = 0f;
            _castPayloadFired = false;
            _fovOffset = 0f;
            _hasBoatCamPose = false;
            ActivePromptBanner = "";

            DestroyLiveBoat();
            HideAllHandProps();
            HideAllPreviews();

            for (int i = 0; i < _activeHolensFlights.Count; i++)
                if (_activeHolensFlights[i].root != null) Destroy(_activeHolensFlights[i].root);
            _activeHolensFlights.Clear();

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
            if (_handHolensGo != null) _handHolensGo.SetActive(false);
            if (_handChalkGo != null) _handChalkGo.SetActive(false);
            if (_handBoatGo != null) _handBoatGo.SetActive(false);
        }

        private void HideAllPreviews()
        {
            if (_holensArcRoot != null) _holensArcRoot.SetActive(false);
            if (_holensPreviewRing != null) _holensPreviewRing.SetActive(false);
            if (_patinteroGhostPreview != null) _patinteroGhostPreview.SetActive(false);
            if (_boatPreviewRoot != null) _boatPreviewRoot.SetActive(false);
            if (_boatPreviewEndRing != null) _boatPreviewEndRing.SetActive(false);
        }

        private void DestroyLiveBoat()
        {
            if (_liveBoatGlideAudio != null)
            {
                _liveBoatGlideAudio.Stop();
                _liveBoatGlideAudio = null;
            }
            if (_liveBoatRoot != null)
            {
                Destroy(_liveBoatRoot);
                _liveBoatRoot = null;
            }
            _liveBoatVisualPivot = null;
            _liveBoatWakePivot = null;
            _liveBoatAnim = null;
        }

        // =====================================================================
        // IYoungstarSkillController INPUT ENTRY POINTS
        // =====================================================================

        public void TriggerSkillSlot(int slot)
        {
            // Pressing [X] while piloting Paper Swan Boat recalls/ends steering early cleanly!
            if (_boatPhase == BoatPhase.Launching || _boatPhase == BoatPhase.Steering)
            {
                if (slot == 3)
                    EndBoatSteering(recalledEarly: true);
                return;
            }
            if (IsFullBodyActionLocked) return;

            if (slot == 1) ToggleEquipHolens();
            else if (slot == 2) ToggleEquipPatintero();
            else if (slot == 3) ToggleEquipBoat();
        }

        public void FireEquippedSkillPrimary()
        {
            // Pressing [LMB] / Mobile LUNGE! while steering Paper Swan Boat triggers 2.8m swan-leap lunge!
            if (_boatPhase == BoatPhase.Steering)
            {
                TriggerSwanBoatLunge(null);
                return;
            }
            if (IsFullBodyActionLocked) return;

            if (_equippedSkill == EquippedSkill.Holens)
                CastHolensSpill();
            else if (_equippedSkill == EquippedSkill.Patintero)
                CastPatinteroDraw();
            else if (_equippedSkill == EquippedSkill.Boat)
                LaunchPaperSwanBoat();
        }

        public void FireEquippedSkillSecondary()
        {
            // Pressing [RMB] / Mobile CANCEL while steering Paper Swan Boat recalls/ends steering early cleanly!
            if (_boatPhase == BoatPhase.Launching || _boatPhase == BoatPhase.Steering)
            {
                EndBoatSteering(recalledEarly: true);
                return;
            }
            if (IsFullBodyActionLocked) return;

            if (_equippedSkill == EquippedSkill.Patintero)
            {
                TogglePatinteroOrientation();
                return;
            }
            if (_equippedSkill != EquippedSkill.None)
                CancelEquip(true);
        }

        public void CancelEquip(bool playReturnIdle)
        {
            if (IsBoatDriving)
            {
                EndBoatSteering(recalledEarly: true);
                return;
            }
            if (_equippedSkill == EquippedSkill.None) return;
            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;

            if (_castAction == CastAction.None)
                HideAllHandProps();
            HideAllPreviews();
            ActivePromptBanner = "";

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                if (_anim.layerCount > 1 && _castAction == CastAction.None)
                    TryCrossFade("UpperEmpty", 0.08f, 1);
                if (playReturnIdle && _castAction == CastAction.None)
                    TryCrossFade("Idle", 0.10f, 0);
            }
        }

        public float GetSkillFovOffset() => _fovOffset;

        public bool TryGetHomingTiradorTarget(Vector3 aimOrigin, Vector3 aimDir, out BlendTargetBot homingBot)
        {
            homingBot = null;
            return false;
        }

        public void OnTiradorShotFired(SlingshotProjectile proj, BlendTargetBot homingBot) { }
        public void OnTiradorHitBot(BlendTargetBot bot, float damage) { }

        // =====================================================================
        // EXCLUSIVE CHASE CAMERA (BANGKANG PAPEL PAPER SWAN BOAT!)
        // =====================================================================

        public bool TryDriveExclusiveSkillCamera(Transform camTr, Camera cam)
        {
            if (_boatPhase == BoatPhase.None || camTr == null)
                return false;

            float dt = Time.deltaTime;
            float baseFov = tps != null ? tps.normalFov : 64f;

            if (_boatPhase == BoatPhase.Launching || _boatPhase == BoatPhase.Steering || _boatPhase == BoatPhase.Lunging)
            {
                Vector3 focusPos = _boatSpawnedOnLaunch
                    ? _boatPos
                    : (transform.position + transform.forward * 0.55f);

                Vector3 forward = _boatPhase == BoatPhase.Lunging
                    ? _lungeDir
                    : (Quaternion.Euler(0f, _boatYaw, 0f) * Vector3.forward);
                forward.y = 0f;
                if (forward.sqrMagnitude < 1e-4f) forward = transform.forward;
                else forward.Normalize();

                // Chase camera positioned cleanly 2.2m behind & 1.15m above the gliding origami swan boat!
                float pitchRad = Mathf.Clamp(_boatCamPitch, 4f, 34f) * Mathf.Deg2Rad;
                float backDist = _boatPhase == BoatPhase.Lunging ? (boatCamBackDist + 0.35f) : boatCamBackDist;
                float camY = boatCamHeight + Mathf.Sin(pitchRad) * 0.42f;
                Vector3 desiredPos = focusPos - forward * backDist + Vector3.up * camY;

                // Anti-clip against BRANCH architecture so chase camera NEVER clips inside walls!
                Vector3 probeStart = focusPos + Vector3.up * 0.48f;
                Vector3 toCam = desiredPos - probeStart;
                float toCamDist = toCam.magnitude;
                if (toCamDist > 0.05f &&
                    Physics.SphereCast(probeStart, 0.16f, toCam / toCamDist, out RaycastHit hit, toCamDist, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                    (hit.collider == null || !hit.collider.transform.IsChildOf(transform)))
                {
                    desiredPos = probeStart + (toCam / toCamDist) * Mathf.Max(0.45f, hit.distance - 0.10f);
                }

                Vector3 lookTarget = focusPos + forward * 2.4f + Vector3.up * 0.38f;
                Vector3 lookVec = lookTarget - desiredPos;
                Quaternion desiredRot = lookVec.sqrMagnitude > 1e-4f
                    ? Quaternion.LookRotation(lookVec.normalized, Vector3.up) * Quaternion.Euler(0f, 0f, _boatBankDeg * 0.14f)
                    : Quaternion.LookRotation(forward, Vector3.up);

                float smoothT = 1f - Mathf.Exp(-14f * dt);
                camTr.position = Vector3.Lerp(camTr.position, desiredPos, smoothT);
                camTr.rotation = Quaternion.Slerp(camTr.rotation, desiredRot, smoothT);

                if (cam != null)
                {
                    float wantFov = _boatPhase == BoatPhase.Lunging ? (baseFov + 9.0f) : (baseFov + 5.0f);
                    cam.fieldOfView = Mathf.Lerp(cam.fieldOfView, wantFov, 1f - Mathf.Exp(-9f * dt));
                }

                _lastBoatCamPos = camTr.position;
                _lastBoatCamRot = camTr.rotation;
                _hasBoatCamPose = true;
                return true;
            }

            if (_boatPhase == BoatPhase.CamReturn)
            {
                _camReturnElapsed += dt;
                float u = Mathf.Clamp01(_camReturnElapsed / Mathf.Max(0.08f, boatCamReturnDuration));
                float ease = u * u * (3f - 2f * u);

                // Compute Pamela's exact TPS shoulder target so return handoff has ZERO visual pop!
                float pYaw = tps != null ? tps.CurrentYaw : _preLaunchTpsYaw;
                float pPitch = tps != null ? tps.CurrentPitch : _preLaunchTpsPitch;
                float pDist = tps != null ? tps.normalDistance : 1.85f;
                float pShoulder = tps != null ? tps.rightShoulderOffset : 0.36f;
                float pPivotH = tps != null ? tps.pivotHeight : 0.88f;

                Quaternion tpsRot = Quaternion.Euler(pPitch, pYaw, 0f);
                Vector3 headCenter = transform.position + Vector3.up * pPivotH;
                Vector3 tpsPos = headCenter + tpsRot * new Vector3(pShoulder, 0.10f, -pDist);
                Vector3 toTps = tpsPos - headCenter;
                float toTpsDist = toTps.magnitude;
                if (toTpsDist > 0.05f &&
                    Physics.SphereCast(headCenter, 0.14f, toTps / toTpsDist, out RaycastHit hit, toTpsDist, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                    (hit.collider == null || !hit.collider.transform.IsChildOf(transform)))
                {
                    tpsPos = headCenter + (toTps / toTpsDist) * Mathf.Max(0.35f, hit.distance - 0.08f);
                }

                camTr.position = Vector3.Lerp(_camReturnStartPos, tpsPos, ease);
                camTr.rotation = Quaternion.Slerp(_camReturnStartRot, tpsRot, ease);
                if (cam != null)
                    cam.fieldOfView = Mathf.Lerp(cam.fieldOfView, baseFov, ease);

                if (u >= 1f)
                {
                    _boatPhase = BoatPhase.None;
                    _hasBoatCamPose = false;
                }
                return true;
            }

            return false;
        }

        // =====================================================================
        // MOBILE-FIRST HUD & ACTION OVERRIDES
        // =====================================================================

        public YoungstarSkillSlotHUD GetSkillSlotHUD(int slot)
        {
            if (slot == 1)
            {
                bool equipped = _equippedSkill == EquippedSkill.Holens;
                bool casting  = _castAction == CastAction.HolensSpill;
                bool active   = _activeHolensField != null || _activeHolensFlights.Count > 0;
                float cd = Mathf.Max(0f, _holensReadyAt - Time.time);

                string sub = equipped
                    ? "LMB · SPILL! (3m)"
                    : (active
                        ? "HOLENS LIVE (4s)"
                        : (cd > 0.05f ? $"{cd:0.0}s" : "Z · 3m SPILL (0.5s)"));
                string tag = equipped ? "SPILL!" : (active ? "SPILLED" : "HOLENS");

                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "Z",
                    title = "MARBLE SPILL",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_pamela_marble_spill",
                    accentColor = PamelaVFXFactory.ColHolenAqua,
                    isActiveOrHot = equipped || casting || active,
                    isOnCooldown = cd > 0.05f && !equipped && !casting
                };
            }
            if (slot == 2)
            {
                bool equipped = _equippedSkill == EquippedSkill.Patintero;
                bool casting  = _castAction == CastAction.PatinteroDraw;
                bool armed    = _activePatinteroTrap != null && _activePatinteroTrap.IsArmed;
                bool wallUp   = _activePatinteroTrap != null && _activePatinteroTrap.IsWallActive;
                float cd = Mathf.Max(0f, _patinteroReadyAt - Time.time);

                string sub = equipped
                    ? (_patinteroParallel ? "LMB DRAW · PARA" : "LMB DRAW · PERP")
                    : (wallUp
                        ? $"BARRIER UP ({_activePatinteroTrap.WallRemaining:0.0}s)"
                        : (armed
                            ? (cd > 0.05f ? $"ARMED · {cd:0.0}s" : "LINE ARMED (8m)")
                            : (cd > 0.05f ? $"{cd:0.0}s" : "C · 8m AMBUSH (5s)")));
                string tag = equipped ? "DRAW!" : (wallUp ? "WALL UP" : (armed ? "ARMED" : "PATINTERO"));

                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "C",
                    title = "LINE GUARD",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_pamela_patintero_ambush",
                    accentColor = PamelaVFXFactory.ColChalkAqua,
                    isActiveOrHot = equipped || casting || armed || wallUp,
                    isOnCooldown = cd > 0.05f && !equipped && !casting
                };
            }
            else
            {
                bool equipped = _equippedSkill == EquippedSkill.Boat;
                bool driving  = IsBoatDriving;
                float cd = Mathf.Max(0f, _boatReadyAt - Time.time);

                string sub = driving
                    ? $"STEER · {_boatDistanceTraveled:0.0}m / {boatMaxDistance:0}m"
                    : (equipped
                        ? "LMB · LAUNCH! (15m)"
                        : (cd > 0.05f ? $"{cd:0.0}s" : "X · SWAN BOAT (0.75s)"));
                string tag = driving ? "LUNGE!" : (equipped ? "LAUNCH!" : "SWAN BOAT");

                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "X",
                    title = "SWAN BOAT",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_pamela_paper_swan_boat",
                    accentColor = PamelaVFXFactory.ColSwanRibbon,
                    isActiveOrHot = equipped || driving,
                    isOnCooldown = cd > 0.05f && !equipped && !driving
                };
            }
        }

        public YoungstarMobileActionOverrides GetMobileActionOverrides()
        {
            if (_boatPhase == BoatPhase.Launching || _boatPhase == BoatPhase.Steering)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "LUNGE!",
                    fireRingColor = PamelaVFXFactory.ColHolenAqua,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = PamelaVFXFactory.ColHolenCobalt
                };
            }
            if (_equippedSkill == EquippedSkill.Holens)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "SPILL!",
                    fireRingColor = PamelaVFXFactory.ColHolenAqua,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = PamelaVFXFactory.ColHolenCobalt
                };
            }
            if (_equippedSkill == EquippedSkill.Patintero)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "DRAW!",
                    fireRingColor = PamelaVFXFactory.ColChalkAqua,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "ROTATE",
                    secondaryRingColor = PamelaVFXFactory.ColHolenPearl
                };
            }
            if (_equippedSkill == EquippedSkill.Boat)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "LAUNCH!",
                    fireRingColor = PamelaVFXFactory.ColSwanRibbon,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = PamelaVFXFactory.ColHolenCobalt
                };
            }
            return default;
        }

        // =====================================================================
        // SKILL 1 [Z]: MARBLE SPILL (HOLENS · 3-16m 1-BOUNCE · 3.0m · 4.0s · 0.5s TRIP!)
        // =====================================================================

        private void ToggleEquipHolens()
        {
            if (_equippedSkill == EquippedSkill.Holens)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _holensReadyAt)
            {
                ShowToast($"MARBLE SPILL RECHARGING ({(_holensReadyAt - Time.time):0.0}s)!", 1.2f);
                return;
            }

            CancelEquip(false);
            _equippedSkill = EquippedSkill.Holens;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            HideAllHandProps();
            HideAllPreviews();
            if (_handHolensGo != null) _handHolensGo.SetActive(true);
            if (_holensArcRoot != null) _holensArcRoot.SetActive(true);
            if (_holensPreviewRing != null) _holensPreviewRing.SetActive(true);

            PamelaAudioSynth.PlayHolensEquip(_audio);
            TryCrossFade("Holens_Equip", 0.05f, 0);
            TryCrossFade("Holens_Equip", 0.05f, 1);
            UpdateHolensPreview();
        }

        private HolensTossPlan ComputeHolensTossPlan(List<Vector3> outArcPts)
        {
            Vector3 startPos = _boneHandR != null
                ? _boneHandR.position + Vector3.up * 0.04f
                : (transform.position + Vector3.up * 0.72f + transform.right * 0.22f + transform.forward * 0.18f);

            Transform camTr = GetActiveCameraTransform();
            Vector3 flatFwd = GetCameraFlatForward();
            Vector3 aimDir = camTr != null ? camTr.forward : flatFwd;

            float pitchT = Mathf.InverseLerp(-0.48f, 0.34f, aimDir.y);
            float desiredDist = Mathf.Lerp(holensMinRange, holensMaxRange, pitchT);

            if (camTr != null)
            {
                float skipPast = Mathf.Max(0.75f, Vector3.Dot(transform.position - camTr.position, aimDir) + 0.45f);
                if (Physics.Raycast(camTr.position + aimDir * skipPast, aimDir, out RaycastHit aimHit, holensMaxRange + 4f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                {
                    if (aimHit.normal.y > 0.55f)
                    {
                        float d = Vector3.Distance(new Vector3(startPos.x, 0f, startPos.z), new Vector3(aimHit.point.x, 0f, aimHit.point.z));
                        if (d >= holensMinRange && d <= holensMaxRange)
                            desiredDist = Mathf.Clamp(d, holensMinRange, holensMaxRange);
                    }
                }
            }

            float flightEst = Mathf.Lerp(0.44f, 1.12f, Mathf.InverseLerp(holensMinRange, holensMaxRange, desiredDist));
            float horizSpeed = Mathf.Clamp(desiredDist / Mathf.Max(0.35f, flightEst), 5.0f, 16.5f);
            float upVel = Mathf.Clamp(0.5f * holensGravity * flightEst - 0.55f / Mathf.Max(0.35f, flightEst), 2.6f, 7.8f);
            Vector3 launchVel = flatFwd * horizSpeed + Vector3.up * upVel;

            // Step exact 1-wall-bounce ground-landing trajectory so preview matches live toss 1:1!
            Vector3 simPos = startPos;
            Vector3 simVel = launchVel;
            int bounces = 0;

            outArcPts?.Clear();
            outArcPts?.Add(simPos);

            const float stepDt = 0.045f;
            const int maxSteps = 44;
            bool landed = false;
            for (int i = 0; i < maxSteps; i++)
            {
                if (StepHolensSimulation(ref simPos, ref simVel, ref bounces, stepDt))
                {
                    outArcPts?.Add(simPos);
                    landed = true;
                    break;
                }
                outArcPts?.Add(simPos);
            }

            Vector3 landPos = landed ? simPos : SnapToGround(simPos);
            return new HolensTossPlan
            {
                startPos = startPos,
                launchVel = launchVel,
                flatDir = flatFwd,
                landPos = landPos
            };
        }

        private bool StepHolensSimulation(ref Vector3 pos, ref Vector3 vel, ref int bounces, float dt)
        {
            vel.y -= holensGravity * dt;
            Vector3 seg = vel * dt;
            float segDist = seg.magnitude;
            if (segDist <= 0.0004f) return false;

            if (Physics.SphereCast(pos, 0.075f, seg / segDist, out RaycastHit hit, segDist + 0.04f, WallOnlyMask, QueryTriggerInteraction.Ignore))
            {
                if (hit.collider != null && hit.collider.transform.IsChildOf(transform))
                {
                    pos += seg;
                    return false;
                }

                // Walkable ground/floor -> immediate glass holens spill!
                if (hit.normal.y >= 0.55f)
                {
                    pos = hit.point;
                    return true;
                }

                // Crisp 1-wall bank bounce off BRANCH corners & pillars!
                if (bounces < 1)
                {
                    bounces++;
                    pos = hit.point + hit.normal * 0.10f;
                    Vector3 refl = Vector3.Reflect(vel, hit.normal);
                    vel = new Vector3(refl.x * 0.64f, Mathf.Clamp(refl.y * 0.65f, -6f, 4.2f), refl.z * 0.64f);
                    return false;
                }

                pos = SnapToGround(hit.point + hit.normal * 0.14f);
                return true;
            }

            pos += seg;
            return false;
        }

        private void UpdateHolensPreview()
        {
            _holensPreviewPlan = ComputeHolensTossPlan(_holensArcPts);

            if (_holensArcLine != null && _holensArcPts.Count >= 2)
            {
                _holensArcLine.positionCount = _holensArcPts.Count;
                for (int i = 0; i < _holensArcPts.Count; i++)
                    _holensArcLine.SetPosition(i, _holensArcPts[i]);
            }

            if (_holensPreviewRing != null)
                _holensPreviewRing.transform.position = _holensPreviewPlan.landPos + Vector3.up * 0.02f;
        }

        private void CastHolensSpill()
        {
            UpdateHolensPreview();
            _holensPendingPlan = _holensPreviewPlan;

            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            HideAllPreviews();

            transform.rotation = Quaternion.LookRotation(_holensPendingPlan.flatDir, Vector3.up);
            _holensReadyAt = Time.time + holensCooldown;
            StartFullBodyCast(CastAction.HolensSpill, holensCastAnimDuration, "Holens_SpillCast");
            if (_handHolensGo != null) _handHolensGo.SetActive(true);
        }

        private void ExecuteHolensSpillRelease()
        {
            if (_handHolensGo != null) _handHolensGo.SetActive(false);

            Vector3 spawnPos = _boneHandR != null
                ? _boneHandR.position + Vector3.up * 0.04f
                : _holensPendingPlan.startPos;

            var root = new GameObject("FX_Pamela_HolensFlight");
            root.transform.position = spawnPos;
            var clusterGo = PamelaVFXFactory.SpawnHolenHandCluster(root.transform, scale: 1.42f);

            var tr = root.AddComponent<TrailRenderer>();
            tr.sharedMaterial = _previewLineMat;
            tr.time = 0.22f;
            tr.startWidth = 0.072f;
            tr.endWidth = 0.010f;
            tr.shadowCastingMode = ShadowCastingMode.Off;
            tr.receiveShadows = false;
            var grad = new Gradient();
            grad.SetKeys(
                new[]
                {
                    new GradientColorKey(PamelaVFXFactory.ColHolenPearl,  0.0f),
                    new GradientColorKey(PamelaVFXFactory.ColHolenAqua,   0.5f),
                    new GradientColorKey(PamelaVFXFactory.ColHolenCobalt, 1.0f),
                },
                new[]
                {
                    new GradientAlphaKey(0.88f, 0.0f),
                    new GradientAlphaKey(0.00f, 1.0f),
                });
            tr.colorGradient = grad;

            PamelaAudioSynth.PlayHolensSpillCast(_audio);

            _activeHolensFlights.Add(new ActiveHolensFlight
            {
                root = root,
                clusterTr = clusterGo.transform,
                pos = spawnPos,
                vel = _holensPendingPlan.launchVel,
                elapsed = 0f,
                bounces = 0
            });
        }

        private void TickActiveHolensFlights(float dt)
        {
            for (int i = _activeHolensFlights.Count - 1; i >= 0; i--)
            {
                var fl = _activeHolensFlights[i];
                fl.elapsed += dt;

                bool landed = StepHolensSimulation(ref fl.pos, ref fl.vel, ref fl.bounces, dt);
                if (fl.elapsed >= 2.2f)
                {
                    fl.pos = SnapToGround(fl.pos);
                    landed = true;
                }

                if (fl.root != null)
                {
                    fl.root.transform.position = fl.pos;
                    if (fl.clusterTr != null)
                        fl.clusterTr.Rotate(680f * dt, 920f * dt, 420f * dt, Space.Self);
                }

                if (landed)
                {
                    Vector3 landPos = SnapToGroundNear(fl.pos, fl.pos.y);
                    if (fl.root != null) Destroy(fl.root);
                    _activeHolensFlights.RemoveAt(i);
                    DeployHolensField(landPos);
                }
            }
        }

        private void DeployHolensField(Vector3 landPos)
        {
            _activeHolensField = PamelaVFXFactory.SpawnHolensSpillField(landPos, holensFieldRadius, holensFieldDuration);
            ShowToast("HOLENS SPILLED (3m · 4s · 0.5s TRIP)!", 2.2f);
        }

        // =====================================================================
        // SKILL 2 [C]: LINE GUARD AMBUSH (PATINTERO · 8m ROTATABLE · 5s BARRIER!)
        // =====================================================================

        private void ToggleEquipPatintero()
        {
            if (_equippedSkill == EquippedSkill.Patintero)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _patinteroReadyAt)
            {
                ShowToast($"PATINTERO LINE RECHARGING ({(_patinteroReadyAt - Time.time):0.0}s)!", 1.2f);
                return;
            }

            CancelEquip(false);
            _equippedSkill = EquippedSkill.Patintero;
            _patinteroParallel = false;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            HideAllHandProps();
            HideAllPreviews();
            if (_handChalkGo != null) _handChalkGo.SetActive(true);
            if (_patinteroGhostPreview != null) _patinteroGhostPreview.SetActive(true);

            PamelaAudioSynth.PlayChalkEquip(_audio);
            TryCrossFade("Patintero_Equip", 0.05f, 0);
            TryCrossFade("Patintero_Equip", 0.05f, 1);
            UpdatePatinteroPreview();
        }

        private void TogglePatinteroOrientation()
        {
            _patinteroParallel = !_patinteroParallel;
            PamelaAudioSynth.PlayChalkRotateTick(_audio);
            UpdatePatinteroPreview();
        }

        private void UpdatePatinteroPreview()
        {
            Vector3 flatFwd = GetCameraFlatForward();
            Transform camTr = GetActiveCameraTransform();
            float desiredDist = 5.5f;

            if (camTr != null)
            {
                Vector3 camPos = camTr.position;
                Vector3 camFwd = camTr.forward;
                desiredDist = Mathf.Lerp(patinteroMinRange, patinteroMaxRange, Mathf.InverseLerp(-0.50f, 0.22f, camFwd.y));

                float skipPast = Mathf.Max(0.8f, Vector3.Dot(transform.position - camPos, camFwd) + 0.55f);
                if (Physics.Raycast(camPos + camFwd * skipPast, camFwd, out RaycastHit aimHit, patinteroMaxRange + 6f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                {
                    if (aimHit.normal.y > 0.55f)
                    {
                        Vector3 dp = aimHit.point - transform.position;
                        dp.y = 0f;
                        if (dp.magnitude >= 1.6f)
                            desiredDist = Mathf.Clamp(dp.magnitude, patinteroMinRange, patinteroMaxRange);
                    }
                }
            }
            desiredDist = Mathf.Clamp(desiredDist, patinteroMinRange, patinteroMaxRange);

            Vector3 chestOrigin = transform.position + Vector3.up * 0.68f;
            if (Physics.Raycast(chestOrigin, flatFwd, out RaycastHit wHit, desiredDist, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                Mathf.Abs(wHit.normal.y) < 0.55f)
            {
                desiredDist = Mathf.Clamp(wHit.distance - 0.50f, 1.8f, patinteroMaxRange);
            }

            _patinteroPreviewPos = SnapToGround(transform.position + flatFwd * desiredDist);
            float baseYaw = Quaternion.LookRotation(flatFwd, Vector3.up).eulerAngles.y;
            _patinteroPreviewYaw = _patinteroParallel ? (baseYaw + 90f) : baseYaw;

            if (_patinteroGhostPreview != null)
            {
                _patinteroGhostPreview.transform.SetPositionAndRotation(
                    _patinteroPreviewPos + Vector3.up * 0.01f,
                    Quaternion.Euler(0f, _patinteroPreviewYaw, 0f));
            }
        }

        private void CastPatinteroDraw()
        {
            UpdatePatinteroPreview();
            _patinteroPendingPos = _patinteroPreviewPos;
            _patinteroPendingYaw = _patinteroPreviewYaw;

            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            HideAllPreviews();

            Vector3 toLine = _patinteroPendingPos - transform.position;
            toLine.y = 0f;
            if (toLine.sqrMagnitude > 0.001f)
                transform.rotation = Quaternion.LookRotation(toLine.normalized, Vector3.up);

            _patinteroReadyAt = Time.time + patinteroCooldown;
            StartFullBodyCast(CastAction.PatinteroDraw, patinteroCastAnimDuration, "Patintero_DrawCast");
            if (_handChalkGo != null) _handChalkGo.SetActive(true);
        }

        private void ExecutePatinteroPlace()
        {
            // Cleanly replace any prior un-triggered Patintero trap line!
            if (_activePatinteroTrap != null && _activePatinteroTrap.IsArmed)
            {
                _activePatinteroTrap.DisarmQuietly();
                _activePatinteroTrap = null;
            }

            PamelaAudioSynth.PlayChalkDrawLine(_audio);
            _activePatinteroTrap = PamelaVFXFactory.SpawnPatinteroTrapLine(
                _patinteroPendingPos,
                _patinteroPendingYaw,
                environmentMask);

            ShowToast("PATINTERO LINE ARMED (RISES BEHIND CROSSING ENEMY · 5s)!", 2.5f);
        }

        // =====================================================================
        // SKILL 3 [X]: PAPER SWAN BOAT (BANGKANG PAPEL · STEERABLE · 15m · 0.75s STUN!)
        // =====================================================================

        private void ToggleEquipBoat()
        {
            if (_equippedSkill == EquippedSkill.Boat)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _boatReadyAt)
            {
                ShowToast($"PAPER SWAN BOAT RECHARGING ({(_boatReadyAt - Time.time):0.0}s)!", 1.2f);
                return;
            }

            CancelEquip(false);
            _equippedSkill = EquippedSkill.Boat;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            HideAllHandProps();
            HideAllPreviews();
            if (_handBoatGo != null) _handBoatGo.SetActive(true);
            if (_boatPreviewRoot != null) _boatPreviewRoot.SetActive(true);
            if (_boatPreviewEndRing != null) _boatPreviewEndRing.SetActive(true);

            PamelaAudioSynth.PlayBoatEquip(_audio);
            TryCrossFade("Boat_Equip", 0.05f, 0);
            TryCrossFade("Boat_Equip", 0.05f, 1);
            UpdateBoatLaunchPreview();
        }

        private void UpdateBoatLaunchPreview()
        {
            Vector3 flatFwd = GetCameraFlatForward();
            Vector3 startPos = SnapToGroundNear(transform.position + flatFwd * 0.55f, transform.position.y);
            float previewDist = 4.6f;

            Vector3 probeOrigin = startPos + Vector3.up * 0.24f;
            if (Physics.SphereCast(probeOrigin, 0.22f, flatFwd, out RaycastHit wHit, previewDist, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                (wHit.collider == null || !wHit.collider.transform.IsChildOf(transform)) &&
                Mathf.Abs(wHit.normal.y) < 0.62f)
            {
                previewDist = Mathf.Clamp(wHit.distance - 0.22f, 0.9f, previewDist);
            }

            const int pts = 14;
            if (_boatPreviewLine != null)
            {
                _boatPreviewLine.positionCount = pts;
                Vector3 prevG = startPos;
                for (int i = 0; i < pts; i++)
                {
                    float u = i / (float)(pts - 1);
                    Vector3 sampleXZ = startPos + flatFwd * (previewDist * u);
                    Vector3 gPt = SnapToGroundNear(sampleXZ, prevG.y);
                    prevG = gPt;
                    _boatPreviewLine.SetPosition(i, gPt + Vector3.up * 0.055f);
                }

                if (_boatPreviewEndRing != null)
                    _boatPreviewEndRing.transform.position = prevG + Vector3.up * 0.025f;
            }
        }

        private void LaunchPaperSwanBoat()
        {
            Vector3 flatFwd = GetCameraFlatForward();
            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            HideAllPreviews();

            transform.rotation = Quaternion.LookRotation(flatFwd, Vector3.up);
            _boatReadyAt = Time.time + boatCooldown;

            _preLaunchTpsYaw = tps != null ? tps.CurrentYaw : transform.eulerAngles.y;
            _preLaunchTpsPitch = tps != null ? tps.CurrentPitch : 10f;
            _prevTpsYaw = _preLaunchTpsYaw;
            _prevTpsPitch = _preLaunchTpsPitch;

            _boatLaunchFwd = flatFwd;
            _boatYaw = Quaternion.LookRotation(flatFwd, Vector3.up).eulerAngles.y;
            _boatDesiredYaw = _boatYaw;
            _boatCamPitch = 14f;
            _boatBankDeg = 0f;
            _boatDistanceTraveled = 0f;
            _boatSteerElapsed = 0f;
            _boatPhaseElapsed = 0f;
            _boatSpawnedOnLaunch = false;
            _lungeHitAnyBot = false;
            _lungeHitBots.Clear();

            _boatLaunchStartPos = SnapToGroundNear(transform.position + flatFwd * 0.65f, transform.position.y);
            _boatPos = _boatLaunchStartPos + Vector3.up * 0.02f;

            _boatPhase = BoatPhase.Launching;
            _hideSlingshotUntil = Time.time + 4.5f;

            if (_handBoatGo != null) _handBoatGo.SetActive(true);
            if (_anim != null && _anim.isActiveAndEnabled)
            {
                _anim.SetFloat(HashSpeed, 0f);
                if (_anim.layerCount > 1)
                {
                    TryCrossFade("UpperEmpty", 0.04f, 1);
                    _anim.SetLayerWeight(1, 0f);
                }
                TryCrossFade("Boat_Launch", 0.05f, 0);
            }
            PamelaAudioSynth.PlayBoatLaunch(_audio);
        }

        private void SpawnLiveSteerableSwanBoat()
        {
            _boatSpawnedOnLaunch = true;
            if (_handBoatGo != null) _handBoatGo.SetActive(false);

            DestroyLiveBoat();

            _boatPos = SnapToGroundNear(transform.position + _boatLaunchFwd * 0.65f, transform.position.y) + Vector3.up * 0.02f;

            _liveBoatRoot = new GameObject("FX_Pamela_PaperSwanBoat_Live");
            _liveBoatRoot.transform.SetPositionAndRotation(_boatPos, Quaternion.Euler(0f, _boatYaw, 0f));

            var visualPivot = new GameObject("SwanVisualPivot");
            visualPivot.transform.SetParent(_liveBoatRoot.transform, false);
            _liveBoatVisualPivot = visualPivot.transform;
            var boatMeshGo = PamelaVFXFactory.SpawnPaperSwanBoat(_liveBoatVisualPivot, scale: 1.38f);

            var wakePivot = new GameObject("BoatWakePivot");
            wakePivot.transform.SetParent(_liveBoatRoot.transform, false);
            wakePivot.transform.localPosition = new Vector3(0f, 0.02f, -0.05f);
            _liveBoatWakePivot = wakePivot.transform;
            PamelaVFXFactory.SpawnBoatWakeRipple(_liveBoatWakePivot, scale: 1.15f);

            // Attach Zero-GC Living Origami Animator (rain-gutter buoyancy bob, turn-bank roll, wake pitch,
            // accordion wing-flap, turn-lead swan neck, AND 2.8m lunge wing-flare + swan-neck forward dart!)
            _liveBoatAnim = PamelaVFXFactory.AttachSwanBoatLiveAnim(boatMeshGo, _liveBoatVisualPivot, _liveBoatWakePivot);

            // Crisp buoyant rainwater touchdown ripple as Pamela releases her Bangkang Papel!
            PamelaVFXFactory.SpawnBoatLaunchRipple(_boatPos);

            // Soft shimmering cerulean-pearl rainwater trail behind the origami swan!
            var tr = _liveBoatRoot.AddComponent<TrailRenderer>();
            tr.sharedMaterial = _previewLineMat;
            tr.time = 0.42f;
            tr.startWidth = 0.24f;
            tr.endWidth = 0.03f;
            tr.shadowCastingMode = ShadowCastingMode.Off;
            tr.receiveShadows = false;
            var grad = new Gradient();
            grad.SetKeys(
                new[]
                {
                    new GradientColorKey(PamelaVFXFactory.ColWaterFoam,  0.0f),
                    new GradientColorKey(PamelaVFXFactory.ColWaterGlaze, 0.55f),
                    new GradientColorKey(PamelaVFXFactory.ColHolenCobalt, 1.0f),
                },
                new[]
                {
                    new GradientAlphaKey(0.62f, 0.0f),
                    new GradientAlphaKey(0.00f, 1.0f),
                });
            tr.colorGradient = grad;

            // Gentle continuous rain-gutter water ripple glide loop!
            _liveBoatGlideAudio = _liveBoatRoot.AddComponent<AudioSource>();
            _liveBoatGlideAudio.clip = PamelaAudioSynth.GetBoatWaterGlideLoopClip();
            _liveBoatGlideAudio.loop = true;
            _liveBoatGlideAudio.spatialBlend = 0.35f;
            _liveBoatGlideAudio.minDistance = 2.0f;
            _liveBoatGlideAudio.maxDistance = 16.0f;
            _liveBoatGlideAudio.volume = 0.58f;
            _liveBoatGlideAudio.playOnAwake = false;
            _liveBoatGlideAudio.Play();
        }

        private void TickPaperSwanBoat(float dt)
        {
            if (_boatPhase == BoatPhase.None || _boatPhase == BoatPhase.CamReturn)
                return;

            // Keep syncing TPS look deltas cleanly on BOTH Desktop Mouse & Mobile Touch-Drag!
            float curTpsYaw = tps != null ? tps.CurrentYaw : _prevTpsYaw;
            float curTpsPitch = tps != null ? tps.CurrentPitch : _prevTpsPitch;
            float yawDelta = Mathf.DeltaAngle(_prevTpsYaw, curTpsYaw);
            float pitchDelta = curTpsPitch - _prevTpsPitch;
            _prevTpsYaw = curTpsYaw;
            _prevTpsPitch = curTpsPitch;

            if (_boatPhase == BoatPhase.Launching)
            {
                _boatPhaseElapsed += dt;
                if (!_boatSpawnedOnLaunch && _boatPhaseElapsed >= boatLaunchDelay)
                {
                    SpawnLiveSteerableSwanBoat();
                }
                if (_boatSpawnedOnLaunch && _liveBoatRoot != null)
                {
                    float step = boatGlideSpeed * 0.55f * dt;
                    AdvanceBoatGrounded(Quaternion.Euler(0f, _boatYaw, 0f) * Vector3.forward, step, dt);
                    if (_liveBoatAnim != null)
                        _liveBoatAnim.DriveGlide(dt, 0f, 0f, speedRatio: 0.65f);
                }
                if (_boatPhaseElapsed >= boatLaunchPhaseDuration)
                {
                    if (!_boatSpawnedOnLaunch) SpawnLiveSteerableSwanBoat();
                    _boatPhase = BoatPhase.Steering;
                    _boatSteerElapsed = 0f;
                    TryCrossFade("Boat_SteerLoop", 0.08f, 0);
                }
                return;
            }

            if (_boatPhase == BoatPhase.Steering)
            {
                _boatSteerElapsed += dt;

                // Combine smooth camera yaw (mouse OR mobile touch drag) + A/D / left-joystick lateral steering!
                Vector2 move = ReadRawMoveInput();
                float lateralTurn = move.x * boatLateralTurnDegPerSec * dt;
                _boatDesiredYaw += yawDelta + lateralTurn;
                _boatCamPitch = Mathf.Clamp(_boatCamPitch + pitchDelta * 0.55f, 4f, 34f);

                float prevYaw = _boatYaw;
                _boatYaw = Mathf.LerpAngle(_boatYaw, _boatDesiredYaw, 1f - Mathf.Exp(-12f * dt));
                float yawRate = Mathf.DeltaAngle(prevYaw, _boatYaw) / Mathf.Max(0.001f, dt);
                _boatBankDeg = Mathf.Lerp(_boatBankDeg, Mathf.Clamp(-yawRate * 0.14f - move.x * 16f, -24f, 24f), 1f - Mathf.Exp(-10f * dt));

                Vector3 forward = Quaternion.Euler(0f, _boatYaw, 0f) * Vector3.forward;
                float remainingDist = Mathf.Max(0f, boatMaxDistance - _boatDistanceTraveled);
                float stepDist = Mathf.Min(boatGlideSpeed * dt, remainingDist);
                AdvanceBoatGrounded(forward, stepDist, dt);

                // Animate living rain-gutter buoyancy bob, steering turn-bank roll, prow wake pitch,
                // live origami wing-flap, turn-lead swan neck & wake shimmer (zero-GC)!
                if (_liveBoatAnim != null)
                {
                    float steerSignal = Mathf.Clamp(move.x + yawDelta * 0.08f, -1f, 1f);
                    _liveBoatAnim.DriveGlide(dt, _boatBankDeg, steerSignal, speedRatio: 1.0f);
                }
                else if (_liveBoatVisualPivot != null)
                {
                    float bobY = Mathf.Sin(_boatSteerElapsed * 10.5f) * 0.024f;
                    float pitchBob = Mathf.Cos(_boatSteerElapsed * 8.0f) * 3.5f;
                    _liveBoatVisualPivot.localPosition = new Vector3(0f, bobY, 0f);
                    _liveBoatVisualPivot.localRotation = Quaternion.Euler(pitchBob, 0f, _boatBankDeg);
                }

                // Auto-lunge immediately on colliding within 1.20m of any active BlendTargetBot!
                BlendTargetBot autoHitBot = FindClosestBotNear(_boatPos, boatAutoLungeRadius);
                if (autoHitBot != null)
                {
                    TriggerSwanBoatLunge(autoHitBot);
                    return;
                }

                // Finish cleanly at 15.0m total travel (or safety cap 4.2s)
                if (_boatDistanceTraveled >= boatMaxDistance - 0.02f || _boatSteerElapsed >= 4.2f)
                {
                    PamelaVFXFactory.SpawnSwanLungeSplash(_boatPos);
                    EndBoatSteering(recalledEarly: false);
                }
                return;
            }

            if (_boatPhase == BoatPhase.Lunging)
            {
                _lungeElapsed += dt;
                float u = Mathf.Clamp01(_lungeElapsed / Mathf.Max(0.12f, boatLungeDuration));
                float ease = 1f - Mathf.Pow(1f - u, 2.2f);

                Vector3 flatPos = Vector3.Lerp(_lungeStartPos, _lungeTargetPos, ease);
                Vector3 groundPos = SnapToGroundNear(flatPos, _boatPos.y);
                float arcY = Mathf.Sin(u * Mathf.PI) * 0.52f;
                _boatPos = new Vector3(flatPos.x, groundPos.y + 0.02f + arcY, flatPos.z);

                if (_liveBoatRoot != null)
                {
                    _liveBoatRoot.transform.position = _boatPos;
                    _liveBoatRoot.transform.rotation = Quaternion.LookRotation(_lungeDir, Vector3.up);
                }
                if (_liveBoatAnim != null)
                {
                    // Unmistakable 3-beat origami wing-flare + graceful swan-neck forward dart!
                    _liveBoatAnim.DriveLunge(dt, u);
                }
                else if (_liveBoatVisualPivot != null)
                {
                    float leapPitch = Mathf.Lerp(-24f, 18f, u);
                    _liveBoatVisualPivot.localPosition = Vector3.zero;
                    _liveBoatVisualPivot.localRotation = Quaternion.Euler(leapPitch, 0f, 0f);
                }

                // Check for enemy stun within 1.80m of the swan-leap lunge arc!
                if (TryApplySwanLungeStun(_boatPos))
                {
                    EndBoatSteering(recalledEarly: false);
                    return;
                }

                if (u >= 1f)
                {
                    if (!_lungeHitAnyBot)
                    {
                        PamelaVFXFactory.SpawnSwanLungeSplash(_boatPos);
                    }
                    EndBoatSteering(recalledEarly: false);
                }
            }
        }

        private void AdvanceBoatGrounded(Vector3 forward, float stepDist, float dt)
        {
            if (stepDist <= 0.0002f) return;

            Vector3 probeOrigin = _boatPos + Vector3.up * 0.24f;
            if (Physics.SphereCast(probeOrigin, 0.24f, forward, out RaycastHit wHit, stepDist + 0.08f, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                (wHit.collider == null || !wHit.collider.transform.IsChildOf(transform)) &&
                Mathf.Abs(wHit.normal.y) < 0.62f)
            {
                Vector3 flatNrm = new Vector3(wHit.normal.x, 0f, wHit.normal.z);
                if (flatNrm.sqrMagnitude > 0.001f)
                {
                    flatNrm.Normalize();
                    Vector3 slideDir = Vector3.ProjectOnPlane(forward, flatNrm);
                    slideDir.y = 0f;
                    if (slideDir.sqrMagnitude > 0.08f && Vector3.Dot(forward, -flatNrm) < 0.92f)
                    {
                        slideDir.Normalize();
                        float slideStep = stepDist * 0.72f;
                        _boatPos += slideDir * slideStep;
                        _boatDistanceTraveled += slideStep;
                        // Gently steer yaw along the sliding surface so the swan never dead-locks against pillars!
                        float slideYaw = Quaternion.LookRotation(slideDir, Vector3.up).eulerAngles.y;
                        _boatYaw = Mathf.LerpAngle(_boatYaw, slideYaw, Mathf.Clamp01(dt * 6f));
                        _boatDesiredYaw = Mathf.LerpAngle(_boatDesiredYaw, slideYaw, Mathf.Clamp01(dt * 4f));
                    }
                    else
                    {
                        // Soft bump off dead-on wall while still allowing immediate manual turn-away or lunge!
                        _boatPos += flatNrm * 0.05f;
                        _boatDistanceTraveled += stepDist * 0.35f;
                    }
                }
            }
            else
            {
                _boatPos += forward * stepDist;
                _boatDistanceTraveled += stepDist;
            }

            Vector3 gPt = SnapToGroundNear(_boatPos, _boatPos.y);
            _boatPos.y = Mathf.Lerp(_boatPos.y, gPt.y + 0.02f, Mathf.Clamp01(dt * 24f));

            if (_liveBoatRoot != null)
            {
                _liveBoatRoot.transform.position = _boatPos;
                _liveBoatRoot.transform.rotation = Quaternion.Euler(0f, _boatYaw, 0f);
            }
        }

        private void TriggerSwanBoatLunge(BlendTargetBot autoTargetBot)
        {
            if (_boatPhase != BoatPhase.Steering) return;
            _boatPhase = BoatPhase.Lunging;
            _lungeElapsed = 0f;
            _lungeHitAnyBot = false;
            _lungeHitBots.Clear();

            Vector3 fwd = Quaternion.Euler(0f, _boatYaw, 0f) * Vector3.forward;
            fwd.y = 0f;
            if (fwd.sqrMagnitude < 1e-4f) fwd = transform.forward;
            else fwd.Normalize();

            // Gentle aim assist toward auto-contacted or directly-in-front enemy bot for crisp feel!
            BlendTargetBot aimBot = autoTargetBot ?? FindBotInForwardCone(_boatPos, fwd, boatLungeDistance + 1.4f, 38f);
            if (aimBot != null)
            {
                Vector3 toBot = aimBot.transform.position - _boatPos;
                toBot.y = 0f;
                if (toBot.sqrMagnitude > 0.01f)
                    fwd = toBot.normalized;
            }

            _lungeDir = fwd;
            _lungeStartPos = _boatPos;

            float safeLunge = boatLungeDistance;
            if (Physics.SphereCast(_boatPos + Vector3.up * 0.28f, 0.22f, _lungeDir, out RaycastHit wHit, boatLungeDistance, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                (wHit.collider == null || !wHit.collider.transform.IsChildOf(transform)) &&
                Mathf.Abs(wHit.normal.y) < 0.60f)
            {
                safeLunge = Mathf.Max(0.45f, wHit.distance - 0.22f);
            }
            _lungeTargetPos = SnapToGroundNear(_lungeStartPos + _lungeDir * safeLunge, _lungeStartPos.y);

            if (_liveBoatWakePivot != null) _liveBoatWakePivot.gameObject.SetActive(false);
            if (_liveBoatGlideAudio != null) _liveBoatGlideAudio.Stop();

            PamelaAudioSynth.PlayBoatLungeChirp(_boatPos + Vector3.up * 0.25f);

            // Immediate proximity check at leap takeoff so point-blank lunges feel ultra-responsive!
            if (TryApplySwanLungeStun(_boatPos))
            {
                EndBoatSteering(recalledEarly: false);
            }
        }

        private bool TryApplySwanLungeStun(Vector3 checkPos)
        {
            PamelaVFXFactory.CollectActiveBots(_botQueryBuf);
            float rSq = boatLungeStunRadius * boatLungeStunRadius;
            bool stunnedAny = false;
            Vector3 splashPos = checkPos;

            for (int i = 0; i < _botQueryBuf.Count; i++)
            {
                var bot = _botQueryBuf[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;
                if (_lungeHitBots.Contains(bot)) continue;

                Vector3 delta = bot.transform.position - checkPos;
                if (Mathf.Abs(delta.y) > 2.2f) continue;

                float flatSq = delta.x * delta.x + delta.z * delta.z;
                if (flatSq > rSq) continue;

                _lungeHitBots.Add(bot);
                bot.TriggerStun(boatStunDuration);
                splashPos = bot.transform.position + Vector3.up * 0.35f;
                stunnedAny = true;
            }

            if (stunnedAny)
            {
                _lungeHitAnyBot = true;
                PamelaVFXFactory.SpawnSwanLungeSplash(splashPos);
                PamelaAudioSynth.PlayBoatStunSplash(splashPos);
                PlaytestHitmarker.Trigger(PamelaVFXFactory.ColHolenAqua, false);
                ShowToast("BANGKANG PAPEL! ENEMY STUNNED (0.75s)!", 2.5f);
            }
            return stunnedAny;
        }

        private void EndBoatSteering(bool recalledEarly)
        {
            if (_boatPhase == BoatPhase.None || _boatPhase == BoatPhase.CamReturn) return;

            DestroyLiveBoat();
            HideAllHandProps();
            _hideSlingshotUntil = Time.time + 0.14f;

            // Restore Pamela's pre-launch camera orientation & smoothly glide camera back to her shoulder!
            if (tps != null)
                tps.SyncCameraAngles(_preLaunchTpsYaw, _preLaunchTpsPitch);

            Transform camTr = GetActiveCameraTransform();
            _camReturnStartPos = _hasBoatCamPose ? _lastBoatCamPos : (camTr != null ? camTr.position : transform.position + Vector3.up * 1.2f);
            _camReturnStartRot = _hasBoatCamPose ? _lastBoatCamRot : (camTr != null ? camTr.rotation : transform.rotation);
            _camReturnElapsed = 0f;
            _boatPhase = BoatPhase.CamReturn;

            ActivePromptBanner = "";
            TryCrossFade("Idle", 0.12f, 0);

            if (recalledEarly)
                ShowToast("PAPER SWAN BOAT RECALLED!", 1.4f);
        }

        // =====================================================================
        // FULL-BODY CAST RUNNER (HOLENS SPILL & PATINTERO DRAW)
        // =====================================================================

        private void StartFullBodyCast(CastAction action, float duration, string stateName)
        {
            _castAction = action;
            _castTimer = Mathf.Max(0.25f, duration);
            _castElapsed = 0f;
            _castPayloadFired = false;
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
                float triggerAt = _castAction == CastAction.HolensSpill ? holensReleaseDelay : patinteroReleaseDelay;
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
            if (action == CastAction.HolensSpill) ExecuteHolensSpillRelease();
            else if (action == CastAction.PatinteroDraw) ExecutePatinteroPlace();
        }

        // =====================================================================
        // FRAME UPDATE & HAND-LOCKED PROP ANCHORING
        // =====================================================================

        private void Update()
        {
            float dt = Time.deltaTime;

            // Movement-aware standing <-> moving Layer 0/1 handoff + live previews + [R] Patintero rotate!
            if (_equippedSkill != EquippedSkill.None && !IsFullBodyActionLocked)
            {
                bool nowUpper = IsMovingOrAirOrCrouch();
                if (_wasUpperBodyEquip && !nowUpper)
                {
                    if (_equippedSkill == EquippedSkill.Holens)
                        TryCrossFade("Holens_HoldLoop", 0.08f, 0);
                    else if (_equippedSkill == EquippedSkill.Patintero)
                        TryCrossFade("Patintero_HoldLoop", 0.08f, 0);
                    else if (_equippedSkill == EquippedSkill.Boat)
                        TryCrossFade("Boat_Equip", 0.08f, 0, fixedTimeOffset: 0.65f);
                }
                _wasUpperBodyEquip = nowUpper;

                if (_equippedSkill == EquippedSkill.Holens)
                {
                    UpdateHolensPreview();
                }
                else if (_equippedSkill == EquippedSkill.Patintero)
                {
                    if (ReadRotateKeyDown())
                        TogglePatinteroOrientation();
                    UpdatePatinteroPreview();
                }
                else if (_equippedSkill == EquippedSkill.Boat)
                {
                    UpdateBoatLaunchPreview();
                }
            }

            TickFullBodyCast(dt);
            TickActiveHolensFlights(dt);
            TickPaperSwanBoat(dt);

            // Subtle tactile FOV feedback during casts
            float wantFov = _castAction == CastAction.PatinteroDraw ? 3.2f
                          : (_castAction == CastAction.HolensSpill ? 2.4f : 0f);
            _fovOffset = Mathf.Lerp(_fovOffset, wantFov, dt * 8f);

            // Contextual Desktop + Mobile tactical prompt banner
            if (_boatPhase == BoatPhase.Launching || _boatPhase == BoatPhase.Steering)
            {
                ActivePromptBanner = $"BANGKANG PAPEL · STEER [MOUSE/MOVE] · [LMB] LUNGE ({_boatDistanceTraveled:F1}m / {boatMaxDistance:F0}m)";
            }
            else if (_boatPhase == BoatPhase.Lunging)
            {
                ActivePromptBanner = "BANGKANG PAPEL · SWAN LEAP LUNGE!";
            }
            else if (_equippedSkill == EquippedSkill.Holens)
            {
                ActivePromptBanner = "MARBLE SPILL (3-16m 1-BOUNCE · 3m · 0.5s TRIP) · [LMB] SPILL!  ·  [RMB] CANCEL";
            }
            else if (_equippedSkill == EquippedSkill.Patintero)
            {
                string mode = _patinteroParallel ? "PARALLEL" : "PERPENDICULAR";
                ActivePromptBanner = $"PATINTERO LINE GUARD ({mode} · 8m · 5s BARRIER) · [LMB] DRAW!  ·  [RMB / R] ROTATE  ·  [C] CANCEL";
            }
            else if (_equippedSkill == EquippedSkill.Boat)
            {
                ActivePromptBanner = "BANGKANG PAPEL (STEERABLE 15m · 0.75s STUN) · [LMB] LAUNCH!  ·  [RMB] CANCEL";
            }
            else
            {
                ActivePromptBanner = "";
            }
        }

        private void LateUpdate()
        {
            if (_handHolensGo != null && _handHolensGo.activeSelf)
                AnchorHolensToRightHand();
            if (_handChalkGo != null && _handChalkGo.activeSelf)
                AnchorChalkToRightHand();
            if (_handBoatGo != null && _handBoatGo.activeSelf)
            {
                AnchorBoatToHands();
                if (_handBoatLiveAnim != null)
                    _handBoatLiveAnim.DriveGlide(Time.deltaTime, 0f, 0f, speedRatio: 0.35f);
            }
        }

        private void AnchorHolensToRightHand()
        {
            if (_boneHandR != null)
            {
                Vector3 handFwd = _boneHandR.up.sqrMagnitude > 1e-4f ? _boneHandR.up.normalized : transform.forward;
                _handHolensGo.transform.position = _boneHandR.position + handFwd * 0.044f + Vector3.up * 0.036f;
                _handHolensGo.transform.rotation = _boneHandR.rotation * Quaternion.Euler(0f, Time.time * 75f, 0f);
            }
            else
            {
                _handHolensGo.transform.position = transform.position + Vector3.up * 0.72f + transform.right * 0.22f + transform.forward * 0.18f;
            }
        }

        private void AnchorChalkToRightHand()
        {
            if (_boneHandR != null)
            {
                Vector3 handFwd = _boneHandR.up.sqrMagnitude > 1e-4f ? _boneHandR.up.normalized : transform.forward;
                _handChalkGo.transform.position = _boneHandR.position + handFwd * 0.056f;
                _handChalkGo.transform.rotation = _boneHandR.rotation * Quaternion.Euler(78f, 0f, 15f);
            }
            else
            {
                _handChalkGo.transform.position = transform.position + Vector3.up * 0.68f + transform.right * 0.24f + transform.forward * 0.20f;
            }
        }

        private void AnchorBoatToHands()
        {
            if (_boneHandL != null && _boneHandR != null)
            {
                Vector3 mid = Vector3.Lerp(_boneHandL.position, _boneHandR.position, 0.50f) + transform.forward * 0.045f + Vector3.up * 0.025f;
                _handBoatGo.transform.position = mid;
                _handBoatGo.transform.rotation = Quaternion.LookRotation(transform.forward, Vector3.up) * Quaternion.Euler(-6f, 0f, 0f);
            }
            else if (_boneHandR != null)
            {
                Vector3 handFwd = _boneHandR.up.sqrMagnitude > 1e-4f ? _boneHandR.up.normalized : transform.forward;
                _handBoatGo.transform.position = _boneHandR.position + handFwd * 0.06f + Vector3.up * 0.03f;
                _handBoatGo.transform.rotation = Quaternion.LookRotation(transform.forward, Vector3.up);
            }
            else
            {
                _handBoatGo.transform.position = transform.position + Vector3.up * 0.66f + transform.forward * 0.32f;
                _handBoatGo.transform.rotation = transform.rotation;
            }
        }

        // =====================================================================
        // HELPERS (UNITY 6.6 CLEAN — ZERO DEPRECATED API WARNINGS!)
        // =====================================================================

        private BlendTargetBot FindClosestBotNear(Vector3 pos, float radius)
        {
            PamelaVFXFactory.CollectActiveBots(_botQueryBuf);
            float bestSq = radius * radius;
            BlendTargetBot best = null;

            for (int i = 0; i < _botQueryBuf.Count; i++)
            {
                var bot = _botQueryBuf[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;
                Vector3 delta = bot.transform.position - pos;
                if (Mathf.Abs(delta.y) > 1.9f) continue;
                float dSq = delta.x * delta.x + delta.z * delta.z;
                if (dSq <= bestSq)
                {
                    bestSq = dSq;
                    best = bot;
                }
            }
            return best;
        }

        private BlendTargetBot FindBotInForwardCone(Vector3 pos, Vector3 flatFwd, float maxDist, float halfAngleDeg)
        {
            PamelaVFXFactory.CollectActiveBots(_botQueryBuf);
            float minDot = Mathf.Cos(halfAngleDeg * Mathf.Deg2Rad);
            float bestSq = maxDist * maxDist;
            BlendTargetBot best = null;

            for (int i = 0; i < _botQueryBuf.Count; i++)
            {
                var bot = _botQueryBuf[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;
                Vector3 delta = bot.transform.position - pos;
                if (Mathf.Abs(delta.y) > 2.0f) continue;
                delta.y = 0f;
                float dSq = delta.sqrMagnitude;
                if (dSq > bestSq || dSq < 0.001f) continue;
                float dot = Vector3.Dot(delta.normalized, flatFwd);
                if (dot >= minDot)
                {
                    bestSq = dSq;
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
            if (Physics.Raycast(p + Vector3.up * 4.0f, Vector3.down, out RaycastHit hit, 15f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                return hit.point;
            return new Vector3(p.x, transform.position.y, p.z);
        }

        private Vector3 SnapToGroundNear(Vector3 p, float refY)
        {
            Vector3 probe = new Vector3(p.x, refY + 1.55f, p.z);
            if (Physics.Raycast(probe, Vector3.down, out RaycastHit hit, 5.0f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                return hit.point;
            return new Vector3(p.x, refY, p.z);
        }

        private void TryCrossFade(string stateName, float fade, int layer, float fixedTimeOffset = 0f)
        {
            if (_anim == null || !_anim.isActiveAndEnabled || _anim.runtimeAnimatorController == null) return;
            if (layer >= _anim.layerCount) return;
            int hash = Animator.StringToHash(stateName);
            if (_anim.HasState(layer, hash))
                _anim.CrossFadeInFixedTime(hash, fade, layer, fixedTimeOffset);
        }

        private static bool ReadRotateKeyDown()
        {
#if ENABLE_INPUT_SYSTEM
            var kb = Keyboard.current;
            if (kb != null && kb.rKey.wasPressedThisFrame)
                return true;
#endif
#if ENABLE_LEGACY_INPUT_MANAGER
            if (Input.GetKeyDown(KeyCode.R))
                return true;
#endif
            return false;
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
                if (kb.aKey.isPressed || kb.leftArrowKey.isPressed) x -= 1f;
                if (kb.dKey.isPressed || kb.rightArrowKey.isPressed) x += 1f;
                if (kb.sKey.isPressed || kb.downArrowKey.isPressed) y -= 1f;
                if (kb.wKey.isPressed || kb.upArrowKey.isPressed) y += 1f;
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
