using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Kalyeah.Playtest
{
    /// <summary>
    /// Complete 1:1 Blender-Faithful 3-Skill Controller for Hero #5: C07_Kikay
    /// (Seeker — Pog Flash / Pogs, Paper Plane Scout / Eroplanong Papel, Chinese Garter Trap)!
    /// Implements IYoungstarSkillController for seamless integration with BlendYoungstarTPSController,
    /// PlaytestSceneHUD, MobileTouchControls, SlingshotProjectile (IKalyeahBreakableGadget), and BlendTargetBot:
    /// - Skill 1 [Z]: Pog Flash (Pogs) — equips SM_Prop_HoloPog on right thumb with live 4-18m curved
    ///                1-wall-bounce arc preview + exact 1.0s pop marker & flash ring; flips spinning pog
    ///                that pops exactly 1.0s after flip, blinding enemies within 16m with LoS & facing
    ///                (or within 4.5m proximity) for 1.5s via TriggerPitikBlind(1.5f)!
    /// - Skill 2 [C]: Paper Plane Scout (Eroplanong Papel) — equips SM_Prop_KikayPaperPlane with live 30m
    ///                straight glide corridor preview + 8m scan ring; launches plane at 14 m/s up to 30m,
    ///                pulsing SM_FX_Kikay_PlaneScoutWave (8m radius) every 0.38s and revealing every enemy
    ///                within 8m horizontal distance through walls for 2.0s!
    /// - Skill 3 [X]: Chinese Garter Trap (Chinese Garter) — stretches rainbow SM_Prop_ChineseGarterLink
    ///                between Kikay's hands with live smart 10m tripwire placement preview (snapping snugly
    ///                to facing BRANCH walls/pillars or grounded open-street pegs, [RMB]/[R]/ROTATE toggles
    ///                Perpendicular <-> Parallel); plants 40 HP breakable trap (40% slow + Target_Garter_Tripped
    ///                + 2.0s through-wall reveal + ankle tangle FX)!
    /// </summary>
    public class KikaySkillController : MonoBehaviour, IYoungstarSkillController
    {
        [Header("Core References (Auto-Wired by SceneBuilder)")]
        public BlendYoungstarTPSController tps;
        public LayerMask environmentMask = (1 << 0) | (1 << 8) | (1 << 10) | (1 << 11);

        [Header("Skill 1 [Z] — Pog Flash (Pogs · 150 Tansan · 1 Charge)")]
        public float pogCooldown = 8.0f;
        public float pogMinRange = 4.0f;
        public float pogMaxRange = 18.0f;
        public float pogPopDelay = 1.0f;
        public float pogGravity = 11.2f;
        public float pogBlindRadius = 16.0f;
        public float pogProximityBlindRadius = 4.5f;
        public float pogFacingDotThreshold = 0.10f;
        public float pogBlindDuration = 1.5f;
        public float pogCastAnimDuration = 0.78f;       // 28f @ 30fps
        public float pogReleaseDelay = 0.32f;           // f10-f12 thumb-flick launch!

        [Header("Skill 2 [C] — Paper Plane Scout (Eroplanong Papel · 150 Tansan · 1 Charge)")]
        public float planeCooldown = 10.0f;
        public float planeMaxRange = 30.0f;
        public float planeSpeed = 14.0f;
        public float planeScanRadius = 8.0f;
        public float planePulseInterval = 0.38f;
        public float planeRevealDuration = 2.0f;
        public float planeCastAnimDuration = 0.82f;     // 30f @ 30fps
        public float planeReleaseDelay = 0.38f;         // f12-f13 straight aerodynamic release!

        [Header("Skill 3 [X] — Chinese Garter Trap (Chinese Garter · 150 Tansan · 1 Charge)")]
        public float garterCooldown = 12.0f;
        public float garterMinAimRange = 2.0f;
        public float garterMaxAimRange = 9.0f;
        public float garterMaxHalfSpan = 5.0f;          // 10.0m max total span!
        public float garterOpenHalfSpan = 3.8f;         // 7.6m clean default street span when no walls hit
        public float garterTrapMaxHp = 40f;
        public float garterCastAnimDuration = 0.90f;    // 32f @ 30fps
        public float garterSpawnDelay = 0.46f;          // f15-f16 twin-arm wide pin snap!

        private enum EquippedSkill { None, Pog, Plane, Garter }
        private enum CastAction { None, PogFlip, PlaneThrow, GarterPlant }

        // =====================================================================
        // IYoungstarSkillController INTERFACE PROPERTIES
        // =====================================================================
        public bool IsSkillEquipped => _equippedSkill != EquippedSkill.None;

        public bool IsFullBodyActionLocked => _castAction != CastAction.None;

        public bool WantsUpperBodySkillLayer =>
            !IsFullBodyActionLocked &&
            _equippedSkill != EquippedSkill.None &&
            IsMovingOrAirOrCrouch();

        public bool ShouldHideSlingshot =>
            _equippedSkill != EquippedSkill.None ||
            _castAction != CastAction.None ||
            Time.time < _hideSlingshotUntil;

        public bool SuppressesGravityAndCC => false;
        public float MoveSpeedMultiplier => 1.0f;
        public float JumpHeightMultiplier => 1.0f;
        public string ActivePromptBanner { get; private set; } = "";

        // Cached rig, animator & audio
        private Animator _anim;
        private CharacterController _cc;
        private Transform _modelRoot;
        private Transform _boneHandL;
        private Transform _boneHandR;
        private AudioSource _audio;

        // Persistent handheld props & live procedural animation drivers
        private GameObject _handPogGo;
        private GameObject _handPlaneGo;
        private GameObject _handGarterGo;
        private KikayPlaneRibbonWave _handPlaneWave;
        private KikayGarterElasticWave _handGarterWave;
        private float _lastHandGarterSpan = 0.42f;
        private float _lastHandPluckAt = -10f;

        // Live placement & trajectory previews
        private Material _previewLineMat;
        private GameObject _pogArcRoot;
        private LineRenderer _pogArcLine;
        private GameObject _pogPopMarker;
        private GameObject _pogGroundRing;

        private GameObject _planeCenterLineRoot;
        private LineRenderer _planeCenterLine;
        private GameObject _planeEdgeLeftRoot;
        private LineRenderer _planeEdgeLeftLine;
        private GameObject _planeEdgeRightRoot;
        private LineRenderer _planeEdgeRightLine;
        private GameObject _planeScanPreviewRing;

        private KikayGarterGhostPreview _garterGhostPreview;

        // Shared equip & cast state
        private EquippedSkill _equippedSkill = EquippedSkill.None;
        private CastAction _castAction = CastAction.None;
        private bool _wasUpperBodyEquip;
        private float _castTimer;
        private float _castElapsed;
        private bool _castPayloadFired;
        private float _hideSlingshotUntil;
        private float _fovOffset;

        // Skill 1 — Pog Flash state & live tumbling flights
        private struct PogThrowPlan
        {
            public Vector3 startPos;
            public Vector3 launchVel;
            public Vector3 flatDir;
            public Vector3 predictedPopPos;
        }

        private class ActivePogFlight
        {
            public GameObject root;
            public Transform pogTr;
            public KikayPogFlightGlint glint;
            public Vector3 pos;
            public Vector3 vel;
            public float elapsed;
            public float popDelay;
            public int bounces;
            public bool hovering;
        }

        private float _pogReadyAt;
        private PogThrowPlan _pogPreviewPlan;
        private PogThrowPlan _pogPendingPlan;
        private readonly List<Vector3> _pogArcPts = new List<Vector3>(36);
        private readonly List<ActivePogFlight> _activePogs = new List<ActivePogFlight>(4);

        // Skill 2 — Paper Plane Scout state & live gliding scouts
        private struct PlaneLaunchPlan
        {
            public Vector3 startPos;
            public Vector3 flatDir;
            public float clearDist;
        }

        private class ActiveScoutPlane
        {
            public GameObject root;
            public Transform planeTr;
            public Vector3 pos;
            public Vector3 prevPulsePos;
            public Vector3 dir;
            public float speed;
            public float traveled;
            public float maxRange;
            public float elapsed;
            public float pulseTimer;
            public readonly HashSet<BlendTargetBot> spottedBots = new HashSet<BlendTargetBot>();
        }

        private float _planeReadyAt;
        private PlaneLaunchPlan _planePreviewPlan;
        private PlaneLaunchPlan _planePendingPlan;
        private readonly List<ActiveScoutPlane> _activePlanes = new List<ActiveScoutPlane>(3);

        // Skill 3 — Chinese Garter smart tripwire state
        private struct GarterPlacePlan
        {
            public Vector3 centerPos;
            public Vector3 pointA;
            public Vector3 pointB;
            public Vector3 normalA;
            public Vector3 normalB;
            public bool wallPinnedA;
            public bool wallPinnedB;
            public float span;
        }

        private float _garterReadyAt;
        private bool _garterParallel;
        private GarterPlacePlan _garterPreviewPlan;
        private GarterPlacePlan _garterPendingPlan;
        private KikayChineseGarterTrapRunner _activeGarterTrap;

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
            KikayVFXFactory.EnsureLoaded();
            CacheRig();
            BuildPersistentPropsAndPreviews();
        }

        private void OnDisable()
        {
            // Cleanly cancel active equip/casts when switching heroes while leaving deployed Chinese Garter trap active!
            ForceResetLocalEquipAndCasts();
        }

        private void OnDestroy()
        {
            ForceResetLocalEquipAndCasts();
            if (_handPogGo != null) Destroy(_handPogGo);
            if (_handPlaneGo != null) Destroy(_handPlaneGo);
            if (_handGarterGo != null) Destroy(_handGarterGo);
            if (_pogArcRoot != null) Destroy(_pogArcRoot);
            if (_pogPopMarker != null) Destroy(_pogPopMarker);
            if (_pogGroundRing != null) Destroy(_pogGroundRing);
            if (_planeCenterLineRoot != null) Destroy(_planeCenterLineRoot);
            if (_planeEdgeLeftRoot != null) Destroy(_planeEdgeLeftRoot);
            if (_planeEdgeRightRoot != null) Destroy(_planeEdgeRightRoot);
            if (_planeScanPreviewRing != null) Destroy(_planeScanPreviewRing);
            if (_garterGhostPreview != null) Destroy(_garterGhostPreview.gameObject);
            if (_previewLineMat != null) Destroy(_previewLineMat);
            if (_activeGarterTrap != null) Destroy(_activeGarterTrap.gameObject);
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
            // 1. Handheld Hero Props: Holo Pog, Live-Flutter Ribbon Paper Plane, Live-Elastic Rainbow Garter Band
            _handPogGo = KikayVFXFactory.SpawnHoloPog(transform, scale: 1.25f);
            _handPogGo.SetActive(false);

            _handPlaneGo = KikayVFXFactory.SpawnKikayPaperPlane(transform, scale: 1.08f, inFlight: false);
            _handPlaneWave = _handPlaneGo.GetComponent<KikayPlaneRibbonWave>();
            _handPlaneGo.SetActive(false);

            _handGarterGo = KikayVFXFactory.SpawnChineseGarterSegment(transform);
            _handGarterGo.name = "PROP_Kikay_HandGarter";
            _handGarterWave = _handGarterGo.AddComponent<KikayGarterElasticWave>();
            _handGarterWave.InitSingle(_handGarterGo.transform, yzScale: 1.05f);
            _handGarterGo.SetActive(false);

            _previewLineMat = KikayVFXFactory.CreateArcPreviewLineMat();

            // 2. Skill 1 Pog Flash live curved 1-bounce arc + 1.0s pop marker + soft ground flash ring
            _pogArcRoot = CreateLineObject(
                "FX_Kikay_PogArcPreview",
                _previewLineMat,
                KikayVFXFactory.ColHoloCyan,
                KikayVFXFactory.ColHoloGold,
                0.048f,
                0.86f,
                out _pogArcLine);
            _pogArcRoot.SetActive(false);

            _pogPopMarker = KikayVFXFactory.SpawnPogPopMarker(null);
            _pogPopMarker.SetActive(false);

            _pogGroundRing = KikayVFXFactory.SpawnGroundPreviewRing(null, 2.4f);
            _pogGroundRing.name = "FX_Kikay_PogGroundRing";
            _pogGroundRing.SetActive(false);

            // 3. Skill 2 Paper Plane Scout live 30m straight flight line + 8m scan corridor hints + 8m scan ring
            _planeCenterLineRoot = CreateLineObject(
                "FX_Kikay_PlaneCorridorCenter",
                _previewLineMat,
                KikayVFXFactory.ColChalkRoseGold,
                KikayVFXFactory.ColHoloGold,
                0.068f,
                0.90f,
                out _planeCenterLine);
            _planeCenterLineRoot.SetActive(false);

            _planeEdgeLeftRoot = CreateLineObject(
                "FX_Kikay_PlaneCorridorEdgeL",
                _previewLineMat,
                KikayVFXFactory.ColChalkBlush,
                KikayVFXFactory.ColGossipPeach,
                0.036f,
                0.48f,
                out _planeEdgeLeftLine);
            _planeEdgeLeftRoot.SetActive(false);

            _planeEdgeRightRoot = CreateLineObject(
                "FX_Kikay_PlaneCorridorEdgeR",
                _previewLineMat,
                KikayVFXFactory.ColChalkBlush,
                KikayVFXFactory.ColGossipPeach,
                0.036f,
                0.48f,
                out _planeEdgeRightLine);
            _planeEdgeRightRoot.SetActive(false);

            _planeScanPreviewRing = KikayVFXFactory.SpawnGroundPreviewRing(null, planeScanRadius);
            _planeScanPreviewRing.name = "FX_Kikay_PlaneScanPreview_8m";
            _planeScanPreviewRing.SetActive(false);

            // 4. Skill 3 Chinese Garter live smart 10m tripwire placement ghost preview
            _garterGhostPreview = KikayVFXFactory.SpawnGarterGhostPreview(null);
            _garterGhostPreview.gameObject.SetActive(false);
        }

        private static GameObject CreateLineObject(
            string name, Material mat, Color startCol, Color endCol, float width, float maxAlpha, out LineRenderer lr)
        {
            var go = new GameObject(name);
            lr = go.AddComponent<LineRenderer>();
            lr.sharedMaterial = mat;
            lr.useWorldSpace = true;
            lr.startWidth = width;
            lr.endWidth = width * 0.78f;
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
                    new GradientAlphaKey(maxAlpha * 0.25f, 0.0f),
                    new GradientAlphaKey(maxAlpha, 0.40f),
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
            _fovOffset = 0f;
            ActivePromptBanner = "";

            HideAllHandProps();
            HideAllPreviews();

            for (int i = 0; i < _activePogs.Count; i++)
                if (_activePogs[i].root != null) Destroy(_activePogs[i].root);
            _activePogs.Clear();

            for (int i = 0; i < _activePlanes.Count; i++)
                if (_activePlanes[i].root != null) Destroy(_activePlanes[i].root);
            _activePlanes.Clear();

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
            if (_handPogGo != null) _handPogGo.SetActive(false);
            if (_handPlaneGo != null) _handPlaneGo.SetActive(false);
            if (_handGarterGo != null) _handGarterGo.SetActive(false);
        }

        private void HideAllPreviews()
        {
            if (_pogArcRoot != null) _pogArcRoot.SetActive(false);
            if (_pogPopMarker != null) _pogPopMarker.SetActive(false);
            if (_pogGroundRing != null) _pogGroundRing.SetActive(false);
            if (_planeCenterLineRoot != null) _planeCenterLineRoot.SetActive(false);
            if (_planeEdgeLeftRoot != null) _planeEdgeLeftRoot.SetActive(false);
            if (_planeEdgeRightRoot != null) _planeEdgeRightRoot.SetActive(false);
            if (_planeScanPreviewRing != null) _planeScanPreviewRing.SetActive(false);
            if (_garterGhostPreview != null) _garterGhostPreview.gameObject.SetActive(false);
        }

        public void NotifyTrapCleared(KikayChineseGarterTrapRunner trap)
        {
            if (_activeGarterTrap == trap)
                _activeGarterTrap = null;
        }

        // =====================================================================
        // IYoungstarSkillController INPUT ENTRY POINTS
        // =====================================================================

        public void TriggerSkillSlot(int slot)
        {
            if (IsFullBodyActionLocked) return;
            if (slot == 1) ToggleEquipPog();
            else if (slot == 2) ToggleEquipPlane();
            else if (slot == 3) ToggleEquipGarter();
        }

        public void FireEquippedSkillPrimary()
        {
            if (IsFullBodyActionLocked) return;
            if (_equippedSkill == EquippedSkill.Pog)
                CastPogFlip();
            else if (_equippedSkill == EquippedSkill.Plane)
                CastPlaneThrow();
            else if (_equippedSkill == EquippedSkill.Garter)
                CastGarterPlant();
        }

        public void FireEquippedSkillSecondary()
        {
            if (IsFullBodyActionLocked) return;
            if (_equippedSkill == EquippedSkill.Garter)
            {
                ToggleGarterOrientation();
                return;
            }
            if (_equippedSkill != EquippedSkill.None)
            {
                CancelEquip(true);
            }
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
                if (_anim.layerCount > 1 && _castAction == CastAction.None)
                    TryCrossFade("UpperEmpty", 0.08f, 1);
                if (playReturnIdle && _castAction == CastAction.None)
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

        public void OnTiradorShotFired(SlingshotProjectile proj, BlendTargetBot homingBot) { }
        public void OnTiradorHitBot(BlendTargetBot bot, float damage) { }

        // =====================================================================
        // MOBILE-FIRST HUD & ACTION OVERRIDES
        // =====================================================================

        public YoungstarSkillSlotHUD GetSkillSlotHUD(int slot)
        {
            if (slot == 1)
            {
                bool equipped = _equippedSkill == EquippedSkill.Pog;
                bool casting  = _castAction == CastAction.PogFlip;
                float cd = Mathf.Max(0f, _pogReadyAt - Time.time);

                string sub = equipped
                    ? "LMB · FLIP (1.0s POP)"
                    : (cd > 0.05f ? $"{cd:0.0}s" : "Z · 1.5s FLASH (16m)");
                string tag = equipped ? "FLIP!" : "POGS";

                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "Z",
                    title = "POG FLASH",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_kikay_pog_flash",
                    accentColor = KikayVFXFactory.ColHoloCyan,
                    isActiveOrHot = equipped || casting || _activePogs.Count > 0,
                    isOnCooldown = cd > 0.05f && !equipped && !casting
                };
            }
            if (slot == 2)
            {
                bool equipped = _equippedSkill == EquippedSkill.Plane;
                bool casting  = _castAction == CastAction.PlaneThrow;
                bool flying   = _activePlanes.Count > 0;
                float cd = Mathf.Max(0f, _planeReadyAt - Time.time);

                string sub = equipped
                    ? "LMB · LAUNCH (30m)"
                    : (flying
                        ? "SCOUTING (8m PULSE)"
                        : (cd > 0.05f ? $"{cd:0.0}s" : "C · 30m SCOUT (2s)"));
                string tag = equipped ? "LAUNCH!" : (flying ? "SCOUT!" : "PLANE");

                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "C",
                    title = "PAPER PLANE",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_kikay_paper_plane_scout",
                    accentColor = KikayVFXFactory.ColChalkRoseGold,
                    isActiveOrHot = equipped || casting || flying,
                    isOnCooldown = cd > 0.05f && !equipped && !casting
                };
            }
            else
            {
                bool equipped = _equippedSkill == EquippedSkill.Garter;
                bool casting  = _castAction == CastAction.GarterPlant;
                bool trapUp   = _activeGarterTrap != null && _activeGarterTrap.IsActiveTrap;
                float cd = Mathf.Max(0f, _garterReadyAt - Time.time);

                string sub = equipped
                    ? (_garterParallel ? "LMB SET · PARALLEL" : "LMB SET · PERP")
                    : (trapUp
                        ? (cd > 0.05f ? $"ARMED · {cd:0.0}s" : "ARMED · X RE-SET")
                        : (cd > 0.05f ? $"{cd:0.0}s" : "X · 10m TRIP (40HP)"));
                string tag = equipped ? "SET TRAP!" : (trapUp ? "ARMED" : "GARTER");

                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "X",
                    title = "CHINESE GARTER",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_kikay_chinese_garter",
                    accentColor = KikayVFXFactory.ColChalkMagenta,
                    isActiveOrHot = equipped || casting || trapUp,
                    isOnCooldown = cd > 0.05f && !equipped && !casting
                };
            }
        }

        public YoungstarMobileActionOverrides GetMobileActionOverrides()
        {
            if (_equippedSkill == EquippedSkill.Pog)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "FLIP!",
                    fireRingColor = KikayVFXFactory.ColHoloCyan,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = KikayVFXFactory.ColRibbonMagenta
                };
            }
            if (_equippedSkill == EquippedSkill.Plane)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "LAUNCH!",
                    fireRingColor = KikayVFXFactory.ColChalkRoseGold,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = KikayVFXFactory.ColRibbonMagenta
                };
            }
            if (_equippedSkill == EquippedSkill.Garter)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "SET TRAP!",
                    fireRingColor = KikayVFXFactory.ColChalkMagenta,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "ROTATE",
                    secondaryRingColor = KikayVFXFactory.ColHoloGold
                };
            }
            return default;
        }

        // =====================================================================
        // SKILL 1 [Z]: POG FLASH (POGS — 4-18m 1-BOUNCE ARC, EXACT 1.0s POP, 1.5s BLIND!)
        // =====================================================================

        private void ToggleEquipPog()
        {
            if (_equippedSkill == EquippedSkill.Pog)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _pogReadyAt)
            {
                ShowToast($"POG FLASH RECHARGING ({(_pogReadyAt - Time.time):0.0}s)!", 1.2f);
                return;
            }

            CancelEquip(false);
            _equippedSkill = EquippedSkill.Pog;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            HideAllHandProps();
            HideAllPreviews();
            if (_handPogGo != null) _handPogGo.SetActive(true);
            if (_pogArcRoot != null) _pogArcRoot.SetActive(true);
            if (_pogPopMarker != null) _pogPopMarker.SetActive(true);
            if (_pogGroundRing != null) _pogGroundRing.SetActive(true);

            KikayAudioSynth.PlayPogEquip(_audio);
            TryCrossFade("Pog_Equip", 0.05f, 0);
            TryCrossFade("Pog_Equip", 0.05f, 1);
            UpdatePogPreview();
        }

        private PogThrowPlan ComputePogThrowPlan(List<Vector3> outArcPoints)
        {
            Vector3 startPos = _boneHandR != null
                ? _boneHandR.position + Vector3.up * 0.04f
                : (transform.position + Vector3.up * 0.78f + transform.right * 0.16f + transform.forward * 0.22f);

            Transform camTr = GetActiveCameraTransform();
            Vector3 flatFwd = GetCameraFlatForward();
            Vector3 aimDir = camTr != null ? camTr.forward : flatFwd;

            // Pitch maps toss range cleanly across 4.0..18.0m while keeping crisp upward coin-flip arc!
            float pitchT = Mathf.InverseLerp(-0.45f, 0.34f, aimDir.y);
            float desiredDist = Mathf.Lerp(pogMinRange, pogMaxRange, pitchT);

            if (camTr != null)
            {
                float skipPast = Mathf.Max(0.7f, Vector3.Dot(transform.position - camTr.position, aimDir) + 0.45f);
                if (Physics.Raycast(camTr.position + aimDir * skipPast, aimDir, out RaycastHit aimHit, pogMaxRange + 4f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                {
                    if (aimHit.normal.y > 0.55f)
                    {
                        float d = Vector3.Distance(startPos, aimHit.point);
                        if (d >= pogMinRange && d <= pogMaxRange)
                            desiredDist = Mathf.Clamp(d, pogMinRange, pogMaxRange);
                    }
                }
            }

            float horizSpeed = Mathf.Clamp(desiredDist / Mathf.Max(0.5f, pogPopDelay * 0.92f), 4.5f, 19.5f);
            float upBoost = Mathf.Lerp(3.2f, 5.2f, pitchT) + Mathf.Clamp(aimDir.y * 5.2f, -1.6f, 3.8f);
            Vector3 launchVel = flatFwd * horizSpeed + Vector3.up * upBoost;

            // Step exact 1.0s trajectory with 1 clean wall/floor bounce so preview == live flight 1:1!
            Vector3 simPos = startPos;
            Vector3 simVel = launchVel;
            int bounces = 0;
            bool hovering = false;

            outArcPoints?.Clear();
            outArcPoints?.Add(simPos);

            const int steps = 30;
            float dt = pogPopDelay / steps;
            for (int i = 0; i < steps; i++)
            {
                StepPogSimulation(ref simPos, ref simVel, ref bounces, ref hovering, dt, playBounceAudio: false);
                outArcPoints?.Add(simPos);
            }

            return new PogThrowPlan
            {
                startPos = startPos,
                launchVel = launchVel,
                flatDir = flatFwd,
                predictedPopPos = simPos
            };
        }

        private void StepPogSimulation(
            ref Vector3 pos, ref Vector3 vel, ref int bounces, ref bool hovering, float dt, bool playBounceAudio)
        {
            if (hovering) return;

            vel.y -= pogGravity * dt;
            Vector3 seg = vel * dt;
            float segDist = seg.magnitude;
            if (segDist <= 0.0004f) return;

            if (Physics.Raycast(pos, seg / segDist, out RaycastHit hit, segDist + 0.05f, WallOnlyMask, QueryTriggerInteraction.Ignore))
            {
                if (hit.collider != null && hit.collider.transform.IsChildOf(transform))
                {
                    pos += seg;
                    return;
                }

                Vector3 hitPt = hit.point + hit.normal * 0.08f;
                if (bounces < 1)
                {
                    bounces++;
                    pos = hitPt;
                    Vector3 refl = Vector3.Reflect(vel, hit.normal);
                    if (hit.normal.y > 0.55f)
                    {
                        // Floor skip: lively bounce back up to eye level for clean pop-flash!
                        vel = new Vector3(refl.x * 0.64f, Mathf.Clamp(Mathf.Abs(refl.y) * 0.68f, 2.4f, 5.2f), refl.z * 0.64f);
                    }
                    else
                    {
                        // Crisp 1-wall corner bank bounce!
                        vel = refl * 0.66f;
                        vel.y = Mathf.Max(vel.y, 1.4f);
                    }
                    if (playBounceAudio)
                        KikayAudioSynth.PlayPogBounce(hitPt);
                }
                else
                {
                    // Second impact before 1.0s -> hover & spin dramatically slightly off the surface until exact 1.0s pop!
                    pos = hitPt + (hit.normal.y > 0.55f ? Vector3.up * 0.32f : hit.normal * 0.14f);
                    vel = Vector3.zero;
                    hovering = true;
                    if (playBounceAudio)
                        KikayAudioSynth.PlayPogBounce(hitPt);
                }
            }
            else
            {
                pos += seg;
            }
        }

        private void UpdatePogPreview()
        {
            _pogPreviewPlan = ComputePogThrowPlan(_pogArcPts);

            if (_pogArcLine != null && _pogArcPts.Count >= 2)
            {
                _pogArcLine.positionCount = _pogArcPts.Count;
                for (int i = 0; i < _pogArcPts.Count; i++)
                    _pogArcLine.SetPosition(i, _pogArcPts[i]);
            }

            if (_pogPopMarker != null)
                _pogPopMarker.transform.position = _pogPreviewPlan.predictedPopPos;

            if (_pogGroundRing != null)
            {
                Vector3 groundPos = SnapToGround(_pogPreviewPlan.predictedPopPos);
                _pogGroundRing.transform.position = groundPos + Vector3.up * 0.02f;
            }
        }

        private void CastPogFlip()
        {
            UpdatePogPreview();
            _pogPendingPlan = _pogPreviewPlan;

            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            HideAllPreviews();

            transform.rotation = Quaternion.LookRotation(_pogPendingPlan.flatDir, Vector3.up);
            _pogReadyAt = Time.time + pogCooldown;
            StartFullBodyCast(CastAction.PogFlip, pogCastAnimDuration, "Pog_FlipCast");
            if (_handPogGo != null) _handPogGo.SetActive(true);
        }

        private void ExecutePogFlipLaunch()
        {
            if (_handPogGo != null) _handPogGo.SetActive(false);

            Vector3 spawnPos = _boneHandR != null
                ? _boneHandR.position + Vector3.up * 0.05f
                : _pogPendingPlan.startPos;

            var root = new GameObject("FX_Kikay_HoloPogFlight");
            root.transform.position = spawnPos;
            var pogGo = KikayVFXFactory.SpawnHoloPog(root.transform, scale: 1.72f);
            var glint = KikayVFXFactory.SpawnPogFlightGlint(root.transform);

            KikayAudioSynth.PlayPogFlip(_audio);
            _activePogs.Add(new ActivePogFlight
            {
                root = root,
                pogTr = pogGo.transform,
                glint = glint,
                pos = spawnPos,
                vel = _pogPendingPlan.launchVel,
                elapsed = 0f,
                popDelay = pogPopDelay,
                bounces = 0,
                hovering = false
            });
        }

        private void TickPogFlights(float dt)
        {
            for (int i = _activePogs.Count - 1; i >= 0; i--)
            {
                var fl = _activePogs[i];
                fl.elapsed += dt;

                int prevBounces = fl.bounces;
                StepPogSimulation(ref fl.pos, ref fl.vel, ref fl.bounces, ref fl.hovering, dt, playBounceAudio: true);

                float u = Mathf.Clamp01(fl.elapsed / Mathf.Max(0.1f, fl.popDelay));
                if (fl.root != null)
                {
                    fl.root.transform.position = fl.pos;
                    if (fl.pogTr != null)
                    {
                        // Accelerating Filipino coin-flip holographic tumble catching sunlight right up to the 1.0s pop!
                        float ramp = Mathf.Lerp(1.0f, 2.85f, u * u);
                        float bounceKick = fl.bounces > prevBounces ? 55f : 0f;
                        fl.pogTr.Rotate((1260f * ramp * dt) + bounceKick, 440f * ramp * dt, 210f * ramp * dt, Space.Self);
                    }
                }
                if (fl.glint != null)
                    fl.glint.UpdateProgress(u, dt);

                if (fl.elapsed >= fl.popDelay)
                {
                    Vector3 popPos = fl.pos;
                    if (fl.root != null) Destroy(fl.root);
                    _activePogs.RemoveAt(i);
                    DetonatePogFlash(popPos);
                }
            }
        }

        private void DetonatePogFlash(Vector3 popPos)
        {
            KikayVFXFactory.SpawnPogFlashBurst(popPos);
            KikayAudioSynth.PlayPogFlashPop(popPos);

            // Blind any active BlendTargetBot within 16m with unobstructed LoS and facing toward burst (dot > 0.10) or within 4.5m proximity!
            int blindedCount = 0;
            for (int i = 0; i < BlendTargetBot.AllActive.Count; i++)
            {
                var bot = BlendTargetBot.AllActive[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;

                Vector3 botEye = bot.transform.position + Vector3.up * 0.85f;
                Vector3 toBurst = popPos - botEye;
                float dist = toBurst.magnitude;
                if (dist > pogBlindRadius) continue;

                // Clear line of sight check against solid BRANCH walls
                if (dist > 0.20f && Physics.Linecast(popPos, botEye, WallOnlyMask, QueryTriggerInteraction.Ignore))
                    continue;

                Vector3 toBurstDir = dist > 0.001f ? (toBurst / dist) : bot.transform.forward;
                bool facingBurst = Vector3.Dot(bot.transform.forward, toBurstDir) > pogFacingDotThreshold;
                bool closeProximity = dist <= pogProximityBlindRadius;

                if (facingBurst || closeProximity)
                {
                    bot.TriggerPitikBlind(pogBlindDuration);
                    blindedCount++;
                }
            }

            if (blindedCount > 0)
            {
                PlaytestHitmarker.Trigger(KikayVFXFactory.ColFlashGold, false);
                ShowToast($"POG FLASH! BLINDED {blindedCount} ENEMIES (1.5s)!", 2.2f);
            }
            else
            {
                ShowToast("POG FLASH!", 1.3f);
            }
        }

        // =====================================================================
        // SKILL 2 [C]: PAPER PLANE SCOUT (EROPLANONG PAPEL — 30m GLIDE, 8m PULSES, 2s REVEAL!)
        // =====================================================================

        private void ToggleEquipPlane()
        {
            if (_equippedSkill == EquippedSkill.Plane)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _planeReadyAt)
            {
                ShowToast($"PAPER PLANE SCOUT RECHARGING ({(_planeReadyAt - Time.time):0.0}s)!", 1.2f);
                return;
            }

            CancelEquip(false);
            _equippedSkill = EquippedSkill.Plane;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            HideAllHandProps();
            HideAllPreviews();
            if (_handPlaneGo != null) _handPlaneGo.SetActive(true);
            if (_planeCenterLineRoot != null) _planeCenterLineRoot.SetActive(true);
            if (_planeEdgeLeftRoot != null) _planeEdgeLeftRoot.SetActive(true);
            if (_planeEdgeRightRoot != null) _planeEdgeRightRoot.SetActive(true);
            if (_planeScanPreviewRing != null) _planeScanPreviewRing.SetActive(true);

            KikayAudioSynth.PlayPlaneEquip(_audio);
            TryCrossFade("Plane_Equip", 0.05f, 0);
            TryCrossFade("Plane_Equip", 0.05f, 1);
            UpdatePlanePreview();
        }

        private PlaneLaunchPlan ComputePlaneLaunchPlan()
        {
            Vector3 flatFwd = GetCameraFlatForward();
            Vector3 launchStart = transform.position + Vector3.up * 0.84f + flatFwd * 0.35f;

            float clearDist = planeMaxRange;
            if (Physics.SphereCast(launchStart, 0.14f, flatFwd, out RaycastHit wHit, planeMaxRange, WallOnlyMask, QueryTriggerInteraction.Ignore))
            {
                if (wHit.collider == null || !wHit.collider.transform.IsChildOf(transform))
                    clearDist = Mathf.Clamp(wHit.distance - 0.18f, 1.5f, planeMaxRange);
            }

            return new PlaneLaunchPlan
            {
                startPos = launchStart,
                flatDir = flatFwd,
                clearDist = clearDist
            };
        }

        private void UpdatePlanePreview()
        {
            _planePreviewPlan = ComputePlaneLaunchPlan();
            Vector3 start = _planePreviewPlan.startPos;
            Vector3 fwd = _planePreviewPlan.flatDir;
            Vector3 right = Vector3.Cross(Vector3.up, fwd).normalized;
            float dist = _planePreviewPlan.clearDist;

            // 1. Center straight glide trajectory line up to 30m (clipped to solid walls)
            if (_planeCenterLine != null)
            {
                const int samples = 16;
                _planeCenterLine.positionCount = samples;
                for (int i = 0; i < samples; i++)
                {
                    float u = i / (float)(samples - 1);
                    Vector3 p = start + fwd * (dist * u);
                    p.y += Mathf.Sin(u * Mathf.PI) * 0.16f;
                    _planeCenterLine.SetPosition(i, p);
                }
            }

            // 2. Grounded left/right 8m corridor edge boundary hints!
            const int edgeSamples = 10;
            if (_planeEdgeLeftLine != null && _planeEdgeRightLine != null)
            {
                _planeEdgeLeftLine.positionCount = edgeSamples;
                _planeEdgeRightLine.positionCount = edgeSamples;
                float edgeHalf = planeScanRadius;
                for (int i = 0; i < edgeSamples; i++)
                {
                    float u = i / (float)(edgeSamples - 1);
                    Vector3 cPos = start + fwd * (dist * u);
                    Vector3 gCenter = SnapToGround(cPos);
                    float yH = gCenter.y + 0.05f;
                    _planeEdgeLeftLine.SetPosition(i, new Vector3(gCenter.x - right.x * edgeHalf, yH, gCenter.z - right.z * edgeHalf));
                    _planeEdgeRightLine.SetPosition(i, new Vector3(gCenter.x + right.x * edgeHalf, yH, gCenter.z + right.z * edgeHalf));
                }
            }

            // 3. Gliding 8m scan preview ring pulsing along the corridor so player immediately reads 8m scan width!
            if (_planeScanPreviewRing != null)
            {
                float scanAlong = Mathf.Repeat(Time.time * 9.5f, Mathf.Max(3.5f, dist));
                Vector3 ringPt = SnapToGround(start + fwd * scanAlong);
                _planeScanPreviewRing.transform.position = ringPt + Vector3.up * 0.025f;
            }
        }

        private void CastPlaneThrow()
        {
            UpdatePlanePreview();
            _planePendingPlan = _planePreviewPlan;

            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            HideAllPreviews();

            transform.rotation = Quaternion.LookRotation(_planePendingPlan.flatDir, Vector3.up);
            _planeReadyAt = Time.time + planeCooldown;
            StartFullBodyCast(CastAction.PlaneThrow, planeCastAnimDuration, "Plane_Throw");
            if (_handPlaneGo != null) _handPlaneGo.SetActive(true);
        }

        private void ExecutePlaneLaunch()
        {
            if (_handPlaneGo != null) _handPlaneGo.SetActive(false);

            Vector3 fwd = _planePendingPlan.flatDir;
            Vector3 launchOrigin = _boneHandR != null
                ? _boneHandR.position + fwd * 0.12f
                : (transform.position + Vector3.up * 0.84f + fwd * 0.35f);

            var root = new GameObject("FX_Kikay_ScoutPaperPlane_Live");
            root.transform.position = launchOrigin;
            root.transform.rotation = Quaternion.LookRotation(fwd, Vector3.up);

            var planeGo = KikayVFXFactory.SpawnKikayPaperPlane(root.transform, scale: 1.48f, inFlight: true);
            KikayVFXFactory.AttachPlaneWingtipTrails(planeGo.transform);

            KikayAudioSynth.PlayPlaneLaunch(_audio);
            _activePlanes.Add(new ActiveScoutPlane
            {
                root = root,
                planeTr = planeGo.transform,
                pos = launchOrigin,
                prevPulsePos = launchOrigin,
                dir = fwd,
                speed = planeSpeed,
                traveled = 0f,
                maxRange = planeMaxRange,
                elapsed = 0f,
                pulseTimer = 0.06f // Quick initial scan pulse right out of hand, then every 0.38s!
            });
        }

        private void TickScoutPlanes(float dt)
        {
            for (int i = _activePlanes.Count - 1; i >= 0; i--)
            {
                var fl = _activePlanes[i];
                fl.elapsed += dt;

                float stepDist = fl.speed * dt;
                Vector3 step = fl.dir * stepDist;
                bool stopped = false;

                if (stepDist > 0.0005f &&
                    Physics.SphereCast(fl.pos, 0.12f, fl.dir, out RaycastHit hit, stepDist + 0.06f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                {
                    if (hit.collider == null || !hit.collider.transform.IsChildOf(transform))
                    {
                        fl.pos = hit.point - fl.dir * 0.14f;
                        fl.traveled += Mathf.Max(0f, hit.distance);
                        stopped = true;
                    }
                    else
                    {
                        fl.pos += step;
                        fl.traveled += stepDist;
                    }
                }
                else
                {
                    fl.pos += step;
                    fl.traveled += stepDist;
                }

                if (fl.traveled >= fl.maxRange)
                    stopped = true;

                if (fl.root != null)
                {
                    float launchRise = Mathf.Exp(-fl.elapsed * 5.2f);
                    float bobY = Mathf.Sin(fl.elapsed * 5.4f) * 0.085f + launchRise * 0.055f;
                    fl.root.transform.position = fl.pos + Vector3.up * bobY;
                    fl.root.transform.rotation = Quaternion.LookRotation(fl.dir, Vector3.up);
                    if (fl.planeTr != null)
                    {
                        // Graceful Eroplanong Papel aerodynamic thermal banking & launch-to-glide pitch arc!
                        float bank = Mathf.Sin(fl.elapsed * 4.2f) * 16.5f;
                        float pitch = Mathf.Lerp(-3.5f, 7.0f, launchRise) + Mathf.Cos(fl.elapsed * 5.4f) * 4.2f;
                        fl.planeTr.localRotation = Quaternion.Euler(pitch, 0f, bank);
                    }
                }

                fl.pulseTimer -= dt;
                if (fl.pulseTimer <= 0f || stopped)
                {
                    fl.pulseTimer = planePulseInterval;
                    FirePlaneScoutPulse(fl);
                }

                if (stopped)
                {
                    SlingshotProjectile.SpawnPavementDustBurst(fl.pos, 0.14f);
                    if (fl.root != null) Destroy(fl.root);
                    _activePlanes.RemoveAt(i);
                }
            }
        }

        private void FirePlaneScoutPulse(ActiveScoutPlane fl)
        {
            Vector3 groundPos = SnapToGround(fl.pos);
            if (Mathf.Abs(groundPos.y - fl.pos.y) > 4.0f)
                groundPos = new Vector3(fl.pos.x, transform.position.y, fl.pos.z);

            KikayVFXFactory.SpawnPlaneScoutPulse(groundPos, planeScanRadius);

            // Scan all active BlendTargetBots within 8.0m horizontal distance of the flight segment [prevPulsePos, pos]!
            Vector2 aXZ = new Vector2(fl.prevPulsePos.x, fl.prevPulsePos.z);
            Vector2 bXZ = new Vector2(fl.pos.x, fl.pos.z);
            Vector2 abXZ = bXZ - aXZ;
            float abLenSq = abXZ.sqrMagnitude;
            float rSq = planeScanRadius * planeScanRadius;

            int newlySpotted = 0;
            bool anyInPulse = false;

            for (int i = 0; i < BlendTargetBot.AllActive.Count; i++)
            {
                var bot = BlendTargetBot.AllActive[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;

                Vector3 bp = bot.transform.position;
                if (Mathf.Abs(bp.y - fl.pos.y) > 5.5f) continue;

                Vector2 pXZ = new Vector2(bp.x, bp.z);
                float t = abLenSq > 1e-5f ? Mathf.Clamp01(Vector2.Dot(pXZ - aXZ, abXZ) / abLenSq) : 1f;
                Vector2 closestXZ = Vector2.Lerp(aXZ, bXZ, t);
                if ((pXZ - closestXZ).sqrMagnitude <= rSq)
                {
                    bot.TriggerReveal(planeRevealDuration);
                    anyInPulse = true;
                    if (fl.spottedBots.Add(bot))
                        newlySpotted++;
                }
            }

            fl.prevPulsePos = fl.pos;
            KikayAudioSynth.PlayPlaneScoutPing(fl.pos, spottedEnemy: anyInPulse);

            if (newlySpotted > 0)
            {
                PlaytestHitmarker.Trigger(KikayVFXFactory.ColChalkRoseGold, false);
                ShowToast($"PAPER PLANE SCOUT SPOTTED {fl.spottedBots.Count} ENEMIES (2s REVEAL)!", 2.3f);
            }
        }

        // =====================================================================
        // SKILL 3 [X]: CHINESE GARTER TRAP (10m SMART TRIPWIRE, 40 HP BREAKABLE, 40% SLOW + 2s REVEAL!)
        // =====================================================================

        private void ToggleEquipGarter()
        {
            if (_equippedSkill == EquippedSkill.Garter)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _garterReadyAt)
            {
                ShowToast($"CHINESE GARTER RECHARGING ({(_garterReadyAt - Time.time):0.0}s)!", 1.2f);
                return;
            }

            CancelEquip(false);
            _equippedSkill = EquippedSkill.Garter;
            _garterParallel = false;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            HideAllHandProps();
            HideAllPreviews();
            if (_handGarterGo != null) _handGarterGo.SetActive(true);
            if (_handGarterWave != null)
                _handGarterWave.TriggerPluck(0.50f, ampFwd: 0.022f, ampUp: 0.018f, freq: 44f, damping: 6.2f);
            if (_garterGhostPreview != null) _garterGhostPreview.gameObject.SetActive(true);

            KikayAudioSynth.PlayGarterEquip(_audio);
            TryCrossFade("Garter_Equip", 0.05f, 0);
            TryCrossFade("Garter_Equip", 0.05f, 1);
            UpdateGarterPreview();
        }

        private void ToggleGarterOrientation()
        {
            _garterParallel = !_garterParallel;
            KikayAudioSynth.PlayGarterRotateTick(_audio);
            UpdateGarterPreview();
        }

        private GarterPlacePlan ComputeGarterPlacePlan()
        {
            Vector3 flatFwd = GetCameraFlatForward();
            Transform camTr = GetActiveCameraTransform();
            float desiredDist = 4.6f;

            if (camTr != null)
            {
                Vector3 camPos = camTr.position;
                Vector3 camFwd = camTr.forward;
                desiredDist = Mathf.Lerp(garterMinAimRange, garterMaxAimRange, Mathf.InverseLerp(-0.50f, 0.20f, camFwd.y));

                float skipPast = Mathf.Max(0.7f, Vector3.Dot(transform.position - camPos, camFwd) + 0.45f);
                if (Physics.Raycast(camPos + camFwd * skipPast, camFwd, out RaycastHit aimHit, garterMaxAimRange + 5f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                {
                    if (aimHit.normal.y > 0.55f)
                    {
                        Vector3 dp = aimHit.point - transform.position;
                        dp.y = 0f;
                        if (dp.magnitude >= 1.2f)
                            desiredDist = Mathf.Clamp(dp.magnitude, garterMinAimRange, garterMaxAimRange);
                    }
                }
            }
            desiredDist = Mathf.Clamp(desiredDist, garterMinAimRange, garterMaxAimRange);

            // Prevent placing center past a solid BRANCH wall!
            Vector3 chestOrigin = transform.position + Vector3.up * 0.55f;
            if (Physics.Raycast(chestOrigin, flatFwd, out RaycastHit blockHit, desiredDist, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                Mathf.Abs(blockHit.normal.y) < 0.55f)
            {
                desiredDist = Mathf.Clamp(blockHit.distance - 0.42f, 1.0f, garterMaxAimRange);
            }

            Vector3 groundCenter = SnapToGround(transform.position + flatFwd * desiredDist);
            Vector3 wireCenter = groundCenter + Vector3.up * KikayVFXFactory.GARTER_WIRE_HEIGHT;

            // Default: Perpendicular across corridor/street; [RMB]/[R]/ROTATE toggles Parallel!
            Vector3 perpAxis = Vector3.Cross(Vector3.up, flatFwd).normalized;
            Vector3 spanAxis = _garterParallel ? flatFwd : perpAxis;

            // Smart wall-snap raycasts left & right up to 5.0m each side (10.0m max total span!)
            ResolveGarterEndpoint(wireCenter, -spanAxis, garterMaxHalfSpan, garterOpenHalfSpan,
                out Vector3 ptA, out Vector3 nrmA, out bool wallA);
            ResolveGarterEndpoint(wireCenter, spanAxis, garterMaxHalfSpan, garterOpenHalfSpan,
                out Vector3 ptB, out Vector3 nrmB, out bool wallB);

            // Enforce strict max 10.0m span & minimum 1.2m readability!
            Vector3 delta = ptB - ptA;
            float span = delta.magnitude;
            if (span > 10.0f)
            {
                Vector3 mid = (ptA + ptB) * 0.5f;
                Vector3 dir = delta / span;
                ptA = mid - dir * 5.0f;
                ptB = mid + dir * 5.0f;
                span = 10.0f;
            }
            else if (span < 1.2f)
            {
                ptA = wireCenter - spanAxis * 0.75f;
                ptB = wireCenter + spanAxis * 0.75f;
                wallA = wallB = false;
                nrmA = nrmB = Vector3.up;
                span = 1.5f;
            }

            return new GarterPlacePlan
            {
                centerPos = (ptA + ptB) * 0.5f,
                pointA = ptA,
                pointB = ptB,
                normalA = nrmA,
                normalB = nrmB,
                wallPinnedA = wallA,
                wallPinnedB = wallB,
                span = span
            };
        }

        private void ResolveGarterEndpoint(
            Vector3 wireCenter, Vector3 dir, float maxWallDist, float openFallbackDist,
            out Vector3 endpoint, out Vector3 normal, out bool wallPinned)
        {
            if (Physics.Raycast(wireCenter, dir, out RaycastHit wHit, maxWallDist, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                Mathf.Abs(wHit.normal.y) < 0.58f && wHit.distance >= 0.35f)
            {
                endpoint = wHit.point + wHit.normal * 0.04f;
                normal = wHit.normal;
                wallPinned = true;
                return;
            }

            // Open-street grounded peg fallback — check floor continuity so pegs NEVER float off ledges/footbridges!
            float bestDist = openFallbackDist;
            float baseFloorY = wireCenter.y - KikayVFXFactory.GARTER_WIRE_HEIGHT;
            float step = 0.45f;
            for (float d = openFallbackDist; d >= 0.85f; d -= step)
            {
                Vector3 probe = wireCenter + dir * d;
                if (Physics.Raycast(probe + Vector3.up * 0.65f, Vector3.down, out RaycastHit gHit, 2.2f, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                    Mathf.Abs(gHit.point.y - baseFloorY) <= 0.65f)
                {
                    bestDist = d;
                    endpoint = new Vector3(probe.x, gHit.point.y + KikayVFXFactory.GARTER_WIRE_HEIGHT, probe.z);
                    normal = Vector3.up;
                    wallPinned = false;
                    return;
                }
            }

            endpoint = wireCenter + dir * Mathf.Min(bestDist, 1.4f);
            normal = Vector3.up;
            wallPinned = false;
        }

        private void UpdateGarterPreview()
        {
            _garterPreviewPlan = ComputeGarterPlacePlan();
            if (_garterGhostPreview != null)
            {
                _garterGhostPreview.UpdateEndpoints(
                    _garterPreviewPlan.pointA,
                    _garterPreviewPlan.pointB,
                    _garterPreviewPlan.normalA,
                    _garterPreviewPlan.normalB,
                    _garterPreviewPlan.wallPinnedA,
                    _garterPreviewPlan.wallPinnedB);
            }
        }

        private void CastGarterPlant()
        {
            UpdateGarterPreview();
            _garterPendingPlan = _garterPreviewPlan;

            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            HideAllPreviews();

            Vector3 toTrap = _garterPendingPlan.centerPos - transform.position;
            toTrap.y = 0f;
            if (toTrap.sqrMagnitude > 0.001f)
                transform.rotation = Quaternion.LookRotation(toTrap.normalized, Vector3.up);

            _garterReadyAt = Time.time + garterCooldown;
            StartFullBodyCast(CastAction.GarterPlant, garterCastAnimDuration, "Garter_PlantCast");
            if (_handGarterGo != null) _handGarterGo.SetActive(true);
            if (_handGarterWave != null)
                _handGarterWave.TriggerPluck(0.50f, ampFwd: 0.028f, ampUp: 0.020f, freq: 52f, damping: 6.0f);
        }

        private void ExecuteGarterPlant()
        {
            if (_handGarterGo != null) _handGarterGo.SetActive(false);

            // Cleanly replace any prior active Chinese Garter trap!
            if (_activeGarterTrap != null)
            {
                _activeGarterTrap.BreakCleanly(silent: true);
                _activeGarterTrap = null;
            }

            KikayAudioSynth.PlayGarterPlant(_audio);
            _activeGarterTrap = KikayVFXFactory.SpawnChineseGarterTrap(
                _garterPendingPlan.pointA,
                _garterPendingPlan.pointB,
                _garterPendingPlan.normalA,
                _garterPendingPlan.normalB,
                _garterPendingPlan.wallPinnedA,
                _garterPendingPlan.wallPinnedB,
                ownerController: this,
                maxHp: garterTrapMaxHp,
                onBroken: () => { _activeGarterTrap = null; },
                onTripped: _ => { _activeGarterTrap = null; });

            ShowToast("CHINESE GARTER TRAP SET (BREAKABLE · 40% SLOW)!", 2.2f);
        }

        // =====================================================================
        // FULL-BODY CAST RUNNER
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
                float triggerAt = _castAction == CastAction.PogFlip ? pogReleaseDelay
                                : (_castAction == CastAction.PlaneThrow ? planeReleaseDelay
                                : garterSpawnDelay);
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
            if (action == CastAction.PogFlip) ExecutePogFlipLaunch();
            else if (action == CastAction.PlaneThrow) ExecutePlaneLaunch();
            else if (action == CastAction.GarterPlant) ExecuteGarterPlant();
        }

        // =====================================================================
        // FRAME UPDATE & HAND-LOCKED PROP ANCHORING
        // =====================================================================

        private void Update()
        {
            float dt = Time.deltaTime;

            // Movement-aware standing <-> moving Layer 0/1 handoff + live previews + [R] garter rotate!
            if (_equippedSkill != EquippedSkill.None && !IsFullBodyActionLocked)
            {
                bool nowUpper = IsMovingOrAirOrCrouch();
                if (_wasUpperBodyEquip && !nowUpper)
                {
                    string holdState = _equippedSkill == EquippedSkill.Pog ? "Pog_HoldLoop"
                                     : (_equippedSkill == EquippedSkill.Plane ? "Plane_HoldLoop" : "Garter_HoldLoop");
                    TryCrossFade(holdState, 0.08f, 0);
                }
                _wasUpperBodyEquip = nowUpper;

                if (_equippedSkill == EquippedSkill.Pog)
                {
                    UpdatePogPreview();
                }
                else if (_equippedSkill == EquippedSkill.Plane)
                {
                    UpdatePlanePreview();
                }
                else if (_equippedSkill == EquippedSkill.Garter)
                {
                    if (ReadRotateKeyDown())
                        ToggleGarterOrientation();
                    UpdateGarterPreview();
                }
            }

            TickFullBodyCast(dt);
            TickPogFlights(dt);
            TickScoutPlanes(dt);

            // Subtle airy FOV breath on Paper Plane launch & Pog thumb-flick
            float wantFov = _castAction == CastAction.PlaneThrow ? 3.2f
                          : (_castAction == CastAction.PogFlip ? 2.2f : 0f);
            _fovOffset = Mathf.Lerp(_fovOffset, wantFov, dt * 8f);

            // Contextual Desktop + Mobile tactical prompt banner
            if (_equippedSkill == EquippedSkill.Pog)
            {
                ActivePromptBanner = "POG FLASH (1.0s POP · 1 BOUNCE · 1.5s BLIND) · [LMB] FLIP!  ·  [RMB] CANCEL";
            }
            else if (_equippedSkill == EquippedSkill.Plane)
            {
                ActivePromptBanner = "PAPER PLANE SCOUT (30m GLIDE · 8m PULSES · 2s REVEAL) · [LMB] LAUNCH!  ·  [RMB] CANCEL";
            }
            else if (_equippedSkill == EquippedSkill.Garter)
            {
                string mode = _garterParallel ? "PARALLEL" : "PERPENDICULAR";
                string wallHint = (_garterPreviewPlan.wallPinnedA && _garterPreviewPlan.wallPinnedB) ? "WALL-PINNED" : $"{_garterPreviewPlan.span:0.0}m SPAN";
                ActivePromptBanner = $"CHINESE GARTER ({mode} · {wallHint} · 40 HP) · [LMB] SET TRAP!  ·  [RMB / R] ROTATE  ·  [X] CANCEL";
            }
            else
            {
                ActivePromptBanner = "";
            }
        }

        private void LateUpdate()
        {
            if (_handPogGo != null && _handPogGo.activeSelf)
                AnchorPogToRightThumb();
            if (_handPlaneGo != null && _handPlaneGo.activeSelf)
                AnchorPlaneToRightHand();
            if (_handGarterGo != null && _handGarterGo.activeSelf)
                AnchorGarterBetweenHands();
        }

        private void AnchorPogToRightThumb()
        {
            if (_boneHandR != null)
            {
                Vector3 handFwd = _boneHandR.up.sqrMagnitude > 1e-4f ? _boneHandR.up.normalized : transform.forward;
                _handPogGo.transform.position = _boneHandR.position + handFwd * 0.048f + Vector3.up * 0.028f;
                // Gentle iridescent tilt-shimmer on thumb while held!
                float shimmerYaw = Time.time * 95f;
                _handPogGo.transform.rotation = Quaternion.LookRotation(transform.forward, Vector3.up) * Quaternion.Euler(14f, shimmerYaw, 10f);
            }
            else
            {
                _handPogGo.transform.position = transform.position + Vector3.up * 0.72f + transform.right * 0.16f + transform.forward * 0.24f;
                _handPogGo.transform.rotation = transform.rotation;
            }
        }

        private void AnchorPlaneToRightHand()
        {
            if (_handPlaneWave != null)
                _handPlaneWave.SetFlightIntensity(_castAction == CastAction.PlaneThrow ? 0.85f : 0.22f);

            if (_boneHandR != null)
            {
                Vector3 aimDir = GetCameraFlatForward();
                Vector3 noseDir = Vector3.Slerp(aimDir, transform.forward, 0.35f).normalized;
                _handPlaneGo.transform.position = _boneHandR.position + Vector3.up * 0.022f + noseDir * 0.040f;
                _handPlaneGo.transform.rotation = Quaternion.LookRotation(noseDir, Vector3.up) * Quaternion.Euler(-6f, 0f, -8f);
            }
            else
            {
                _handPlaneGo.transform.position = transform.position + Vector3.up * 0.80f + transform.right * 0.18f + transform.forward * 0.24f;
                _handPlaneGo.transform.rotation = transform.rotation;
            }
        }

        private void AnchorGarterBetweenHands()
        {
            float span = 0.42f;
            if (_boneHandL != null && _boneHandR != null)
            {
                Vector3 pL = _boneHandL.position + transform.forward * 0.030f;
                Vector3 pR = _boneHandR.position + transform.forward * 0.030f;
                Vector3 delta = pR - pL;
                span = Mathf.Clamp(delta.magnitude, 0.16f, 1.40f);
                Vector3 dir = delta.sqrMagnitude > 1e-5f ? delta.normalized : transform.right;

                Vector3 fwd = Vector3.Cross(dir, Vector3.up);
                if (fwd.sqrMagnitude < 1e-4f) fwd = transform.forward;
                else fwd.Normalize();

                _handGarterGo.transform.position = (pL + pR) * 0.5f;
                _handGarterGo.transform.rotation = Quaternion.LookRotation(fwd, Vector3.Cross(fwd, dir).normalized);
                _handGarterGo.transform.localScale = new Vector3(span, 1.05f, 1.05f);
            }
            else
            {
                _handGarterGo.transform.position = transform.position + Vector3.up * 0.56f + transform.forward * 0.28f;
                _handGarterGo.transform.rotation = transform.rotation;
                _handGarterGo.transform.localScale = new Vector3(0.42f, 1.05f, 1.05f);
            }

            // Live elastic catenary sag + bow & snappy TWANG! whenever Kikay tugs or snaps the Chinese Garter!
            if (_handGarterWave != null)
            {
                float dt = Mathf.Max(0.004f, Time.deltaTime);
                float spanVel = (span - _lastHandGarterSpan) / dt;
                float slackSag = Mathf.InverseLerp(0.41f, 0.18f, span) * 0.042f;
                float tugBow = Mathf.Clamp(spanVel * 0.016f, -0.024f, 0.032f);
                _handGarterWave.SetHandheldTension(slackSag, tugBow);

                if (spanVel > 0.72f && Time.time - _lastHandPluckAt > 0.26f)
                {
                    _lastHandPluckAt = Time.time;
                    _handGarterWave.TriggerPluck(0.50f, ampFwd: 0.022f, ampUp: 0.016f, freq: 50f, damping: 6.8f);
                }
            }
            _lastHandGarterSpan = span;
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
            if (Physics.Raycast(p + Vector3.up * 4.5f, Vector3.down, out RaycastHit hit, 16f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                return hit.point;
            return new Vector3(p.x, transform.position.y, p.z);
        }

        private void TryCrossFade(string stateName, float fade, int layer)
        {
            if (_anim == null || !_anim.isActiveAndEnabled || _anim.runtimeAnimatorController == null) return;
            if (layer >= _anim.layerCount) return;
            int hash = Animator.StringToHash(stateName);
            if (_anim.HasState(layer, hash))
                _anim.CrossFadeInFixedTime(hash, fade, layer, 0f);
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
