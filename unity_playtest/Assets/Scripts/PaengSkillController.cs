using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Kalyeah.Playtest
{
    /// <summary>
    /// Complete 1:1 Blender-Faithful 3-Skill Controller for Hero #4: C06_Paeng
    /// (Defender — Gagamba Spider Watch, Tumbang Preso Can Knockdown, Bahay-Bahayan Playhouse Wall)!
    /// Implements IYoungstarSkillController for seamless integration with BlendYoungstarTPSController,
    /// PlaytestSceneHUD, MobileTouchControls, SlingshotProjectile (IKalyeahBreakableGadget), and BlendTargetBot:
    /// - Skill 1 [Z]: Spider Watch (Gagamba) — equips SM_Prop_GagambaMatchbox with live 6.0m ground preview (1-5m),
    ///                casts Gagamba_Place low Filipino squat to deploy a persistent 50 HP breakable spider trap + 6.0m
    ///                amber silk watch web; spots any enemy entering 6.0m, reveals through walls for 3.0s, & breaks!
    /// - Skill 2 [C]: Can Knockdown (Tumbang Preso) — equips Spartan SM_Prop_Tsinelas with live ballistic arc (3-18m)
    ///                + 3.0m orange-ochre blast preview ring; throws spinning slipper that explodes with tumbling
    ///                SM_Prop_LataCan ("CLANG-KLANK-CLATTER!"), deals 25 dmg & 4.0m Target_TumbangPreso_Knockback,
    ///                plus playful Raze-style self-hop if detonated within 3.0m of Paeng!
    /// - Skill 3 [X]: Playhouse Wall (Bahay-Bahayan) — equips wide cardboard-framing stance with live rotatable
    ///                6.0m x 3.0m translucent SM_Prop_BahayCardboardWall ghost (2.5-12m, [RMB]/[R]/Mobile ROTATE
    ///                toggles Perpendicular <-> Parallel); casts Bahay_BuildCast double-palm shove raising a solid
    ///                300 HP / 20s physical cardboard barricade that blocks movement, LoS & Tirador shots!
    /// </summary>
    public class PaengSkillController : MonoBehaviour, IYoungstarSkillController
    {
        [Header("Core References (Auto-Wired by SceneBuilder)")]
        public BlendYoungstarTPSController tps;
        public LayerMask environmentMask = (1 << 0) | (1 << 8) | (1 << 10) | (1 << 11);

        [Header("Skill 1 [Z] — Spider Watch (Gagamba)")]
        public float gagambaCooldown = 10.0f;
        public float gagambaMinRange = 1.0f;
        public float gagambaMaxRange = 5.0f;
        public float gagambaDetectRadius = 6.0f;
        public float gagambaMaxHp = 50f;
        public float gagambaPlaceAnimDuration = 0.90f;   // 32f @ 30fps (crisp full squat + cheeky tap!)
        public float gagambaPlaceSpawnDelay = 0.44f;     // f14-f15 hands reach street

        [Header("Skill 2 [C] — Can Knockdown (Tumbang Preso)")]
        public float tsinelasCooldown = 8.0f;
        public float tsinelasMinRange = 3.0f;
        public float tsinelasMaxRange = 18.0f;
        public float tsinelasBlastRadius = 3.0f;
        public float tsinelasDamage = 25f;
        public float tsinelasKnockbackMeters = 4.0f;
        public float tsinelasFlightDuration = 0.42f;
        public float tsinelasThrowAnimDuration = 0.72f;  // 30f @ 30fps
        public float tsinelasReleaseDelay = 0.34f;       // f11-f12 whip release!

        [Header("Skill 3 [X] — Playhouse Wall (Bahay-Bahayan)")]
        public float bahayCooldown = 14.0f;
        public float bahayMinRange = 2.5f;
        public float bahayMaxRange = 12.0f;
        public float bahayWallDuration = 20.0f;
        public float bahayWallMaxHp = 300f;
        public float bahayBuildAnimDuration = 0.84f;     // 34f @ 30fps
        public float bahayBuildSpawnDelay = 0.38f;       // f12-f14 double-palm shove peak!

        private enum EquippedSkill { None, Gagamba, Tsinelas, Bahay }
        private enum CastAction { None, GagambaPlace, TsinelasThrow, BahayBuild }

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

        // Persistent handheld props
        private GameObject _handMatchboxGo;
        private PaengGagambaPropRig _handMatchboxRig;
        private GameObject _handTsinelasGo;

        // Live placement previews & trajectory arc
        private GameObject _gagambaPreviewRing;
        private GameObject _tsinelasPreviewRing;
        private GameObject _tsinelasArcRoot;
        private LineRenderer _tsinelasArcLine;
        private Material _tsinelasArcMat;
        private GameObject _bahayGhostPreview;

        // Shared equip & cast state
        private EquippedSkill _equippedSkill = EquippedSkill.None;
        private CastAction _castAction = CastAction.None;
        private bool _wasUpperBodyEquip;
        private float _castTimer;
        private float _castElapsed;
        private bool _castPayloadFired;
        private float _hideSlingshotUntil;
        private float _fovOffset;

        // Skill 1 — Gagamba state
        private float _gagambaReadyAt;
        private Vector3 _gagambaPreviewPos;
        private float _gagambaPreviewYaw;
        private Vector3 _gagambaPendingPos;
        private float _gagambaPendingYaw;
        private PaengGagambaWatchRunner _activeGagambaWatch;

        // Skill 2 — Tsinelas ballistic arc & live flights
        private struct TsinelasArcPlan
        {
            public Vector3 startPos;
            public Vector3 impactPos;
            public Vector3 throwDir;
            public float arcHeight;

            public Vector3 Sample(float t01)
            {
                float t = Mathf.Clamp01(t01);
                Vector3 p = Vector3.Lerp(startPos, impactPos, t);
                p.y += Mathf.Sin(t * Mathf.PI) * arcHeight;
                return p;
            }
        }

        private class TsinelasFlight
        {
            public GameObject root;
            public Transform slipperTr;
            public TsinelasArcPlan plan;
            public Vector3 prevPos;
            public float elapsed;
            public float duration;
        }

        private float _tsinelasReadyAt;
        private TsinelasArcPlan _tsinelasPreviewPlan;
        private TsinelasArcPlan _tsinelasPendingPlan;
        private readonly List<TsinelasFlight> _activeFlights = new List<TsinelasFlight>(4);

        // Skill 3 — Bahay-Bahayan rotatable wall state
        private float _bahayReadyAt;
        private bool _bahayParallel;
        private Vector3 _bahayPreviewPos;
        private float _bahayPreviewYaw;
        private Vector3 _bahayPendingPos;
        private float _bahayPendingYaw;
        private readonly List<PaengBahayWallRunner> _activeWalls = new List<PaengBahayWallRunner>(3);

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
            PaengVFXFactory.EnsureLoaded();
            CacheRig();
            BuildPersistentPropsAndPreviews();
        }

        private void OnDisable()
        {
            // Cleanly cancel active equip/casts when switching heroes while leaving deployed fort/spider active for playtesting!
            ForceResetLocalEquipAndCasts();
        }

        private void OnDestroy()
        {
            ForceResetLocalEquipAndCasts();
            if (_handMatchboxGo != null) Destroy(_handMatchboxGo);
            if (_handTsinelasGo != null) Destroy(_handTsinelasGo);
            if (_gagambaPreviewRing != null) Destroy(_gagambaPreviewRing);
            if (_tsinelasPreviewRing != null) Destroy(_tsinelasPreviewRing);
            if (_tsinelasArcRoot != null) Destroy(_tsinelasArcRoot);
            if (_tsinelasArcMat != null) Destroy(_tsinelasArcMat);
            if (_bahayGhostPreview != null) Destroy(_bahayGhostPreview);
            if (_activeGagambaWatch != null) Destroy(_activeGagambaWatch.gameObject);
            for (int i = 0; i < _activeWalls.Count; i++)
                if (_activeWalls[i] != null) Destroy(_activeWalls[i].gameObject);
            _activeWalls.Clear();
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
            // 1. Handheld Hero Props: Articulated Posporo Gagamba Matchbox + Spartan Tsinelas
            _handMatchboxGo = PaengVFXFactory.SpawnGagambaProp(transform, isDeployed: false);
            _handMatchboxRig = _handMatchboxGo != null ? _handMatchboxGo.GetComponent<PaengGagambaPropRig>() : null;
            _handMatchboxGo.SetActive(false);

            _handTsinelasGo = PaengVFXFactory.SpawnTsinelasProp(transform);
            _handTsinelasGo.SetActive(false);

            // 2. Skill 1 Spider Watch live 6.0m amber placement preview ring
            _gagambaPreviewRing = PaengVFXFactory.SpawnGroundPreviewRing(null, gagambaDetectRadius, isOrange: false);
            _gagambaPreviewRing.name = "FX_Paeng_GagambaPreview_6m";
            _gagambaPreviewRing.SetActive(false);

            // 3. Skill 2 Can Knockdown live 3.0m orange-ochre blast ring + curved trajectory LineRenderer
            _tsinelasPreviewRing = PaengVFXFactory.SpawnGroundPreviewRing(null, tsinelasBlastRadius, isOrange: true);
            _tsinelasPreviewRing.name = "FX_Paeng_TsinelasPreview_3m";
            _tsinelasPreviewRing.SetActive(false);

            _tsinelasArcMat = PaengVFXFactory.CreateArcPreviewLineMat();
            _tsinelasArcRoot = CreateArcLineObject(
                "FX_Paeng_TsinelasArcPreview",
                _tsinelasArcMat,
                PaengVFXFactory.ColChalkOrange,
                PaengVFXFactory.ColChalkCream,
                0.056f,
                out _tsinelasArcLine);
            _tsinelasArcRoot.SetActive(false);

            // 4. Skill 3 Playhouse Wall live 6.0m x 3.0m rotatable translucent cardboard ghost preview (zero collider!)
            _bahayGhostPreview = PaengVFXFactory.SpawnBahayGhostPreview(null);
            _bahayGhostPreview.SetActive(false);
        }

        private static GameObject CreateArcLineObject(
            string name, Material mat, Color startCol, Color endCol, float width, out LineRenderer lr)
        {
            var go = new GameObject(name);
            lr = go.AddComponent<LineRenderer>();
            lr.sharedMaterial = mat;
            lr.useWorldSpace = true;
            lr.startWidth = width;
            lr.endWidth = width * 0.72f;
            lr.numCornerVertices = 4;
            lr.numCapVertices = 3;
            lr.shadowCastingMode = ShadowCastingMode.Off;
            lr.receiveShadows = false;

            var grad = new Gradient();
            grad.SetKeys(
                new[]
                {
                    new GradientColorKey(startCol, 0.0f),
                    new GradientColorKey(endCol, 0.65f),
                    new GradientColorKey(startCol, 1.0f),
                },
                new[]
                {
                    new GradientAlphaKey(0.20f, 0.0f),
                    new GradientAlphaKey(0.88f, 0.45f),
                    new GradientAlphaKey(0.94f, 1.0f),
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

            for (int i = 0; i < _activeFlights.Count; i++)
                if (_activeFlights[i].root != null) Destroy(_activeFlights[i].root);
            _activeFlights.Clear();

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
            if (_handMatchboxGo != null) _handMatchboxGo.SetActive(false);
            if (_handTsinelasGo != null) _handTsinelasGo.SetActive(false);
        }

        private void HideAllPreviews()
        {
            if (_gagambaPreviewRing != null) _gagambaPreviewRing.SetActive(false);
            if (_tsinelasPreviewRing != null) _tsinelasPreviewRing.SetActive(false);
            if (_tsinelasArcRoot != null) _tsinelasArcRoot.SetActive(false);
            if (_bahayGhostPreview != null) _bahayGhostPreview.SetActive(false);
        }

        // =====================================================================
        // IYoungstarSkillController INPUT ENTRY POINTS
        // =====================================================================

        public void TriggerSkillSlot(int slot)
        {
            if (IsFullBodyActionLocked) return;
            if (slot == 1) ToggleEquipGagamba();
            else if (slot == 2) ToggleEquipTsinelas();
            else if (slot == 3) ToggleEquipBahay();
        }

        public void FireEquippedSkillPrimary()
        {
            if (IsFullBodyActionLocked) return;
            if (_equippedSkill == EquippedSkill.Gagamba)
                CastGagambaPlace();
            else if (_equippedSkill == EquippedSkill.Tsinelas)
                CastTsinelasThrow();
            else if (_equippedSkill == EquippedSkill.Bahay)
                CastBahayBuild();
        }

        public void FireEquippedSkillSecondary()
        {
            if (IsFullBodyActionLocked) return;
            if (_equippedSkill == EquippedSkill.Bahay)
            {
                ToggleBahayOrientation();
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
                bool equipped = _equippedSkill == EquippedSkill.Gagamba;
                bool casting  = _castAction == CastAction.GagambaPlace;
                bool watchUp  = _activeGagambaWatch != null && _activeGagambaWatch.IsActiveWatch;
                float cd = Mathf.Max(0f, _gagambaReadyAt - Time.time);

                string sub = equipped
                    ? "LMB · PLANT (6m)"
                    : (watchUp
                        ? (cd > 0.05f ? $"WATCHING · {cd:0.0}s" : "WATCHING · Z RE-PLANT")
                        : (cd > 0.05f ? $"{cd:0.0}s" : "Z · 6m SPIDER TRAP"));
                string tag = equipped ? "PLANT!" : (watchUp ? "WATCH!" : "GAGAMBA");

                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "Z",
                    title = "SPIDER WATCH",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_paeng_spider_watch",
                    accentColor = PaengVFXFactory.ColChalkAmber,
                    isActiveOrHot = equipped || casting || watchUp,
                    isOnCooldown = cd > 0.05f && !equipped && !casting
                };
            }
            if (slot == 2)
            {
                bool equipped = _equippedSkill == EquippedSkill.Tsinelas;
                bool casting  = _castAction == CastAction.TsinelasThrow;
                float cd = Mathf.Max(0f, _tsinelasReadyAt - Time.time);

                string sub = equipped
                    ? "LMB · THROW (3m)"
                    : (cd > 0.05f ? $"{cd:0.0}s" : "C · 25 DMG · 4m KB");
                string tag = equipped ? "THROW!" : "TSINELAS";

                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "C",
                    title = "CAN KNOCKDOWN",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_paeng_can_knockdown",
                    accentColor = PaengVFXFactory.ColChalkOrange,
                    isActiveOrHot = equipped || casting || _activeFlights.Count > 0,
                    isOnCooldown = cd > 0.05f && !equipped && !casting
                };
            }
            else
            {
                PruneWalls();
                bool equipped = _equippedSkill == EquippedSkill.Bahay;
                bool casting  = _castAction == CastAction.BahayBuild;
                bool fortUp   = _activeWalls.Count > 0;
                float cd = Mathf.Max(0f, _bahayReadyAt - Time.time);

                string fortSub = "";
                if (fortUp)
                {
                    var latest = _activeWalls[_activeWalls.Count - 1];
                    fortSub = $"FORT {Mathf.CeilToInt(latest.CurrentHp)}HP · {latest.RemainingDuration:0}s";
                }

                string sub = equipped
                    ? (_bahayParallel ? "LMB BUILD · PARA" : "LMB BUILD · PERP")
                    : (fortUp && cd > 0.05f ? fortSub : (cd > 0.05f ? $"{cd:0.0}s" : "X · 6m FORT (300HP)"));
                string tag = equipped ? "BUILD!" : (fortUp ? "FORT UP" : "BAHAY");

                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "X",
                    title = "PLAYHOUSE WALL",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_paeng_playhouse_wall",
                    accentColor = new Color(0.32f, 0.90f, 0.56f, 1.0f),
                    isActiveOrHot = equipped || casting || fortUp,
                    isOnCooldown = cd > 0.05f && !equipped && !casting
                };
            }
        }

        public YoungstarMobileActionOverrides GetMobileActionOverrides()
        {
            if (_equippedSkill == EquippedSkill.Gagamba)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "PLANT!",
                    fireRingColor = PaengVFXFactory.ColChalkAmber,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = PaengVFXFactory.ColPosporoRed
                };
            }
            if (_equippedSkill == EquippedSkill.Tsinelas)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "THROW!",
                    fireRingColor = PaengVFXFactory.ColChalkOrange,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = PaengVFXFactory.ColTsinelasStrap
                };
            }
            if (_equippedSkill == EquippedSkill.Bahay)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "BUILD!",
                    fireRingColor = new Color(0.32f, 0.90f, 0.56f, 1.0f),
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "ROTATE",
                    secondaryRingColor = PaengVFXFactory.ColPosporoGold
                };
            }
            return default;
        }

        // =====================================================================
        // SKILL 1 [Z]: SPIDER WATCH (GAGAMBA — 1-5m PLANT, 6.0m WATCH, 3.0s REVEAL!)
        // =====================================================================

        private void ToggleEquipGagamba()
        {
            if (_equippedSkill == EquippedSkill.Gagamba)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _gagambaReadyAt)
            {
                ShowToast($"SPIDER WATCH RECHARGING ({(_gagambaReadyAt - Time.time):0.0}s)!", 1.2f);
                return;
            }

            CancelEquip(false);
            _equippedSkill = EquippedSkill.Gagamba;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            HideAllHandProps();
            HideAllPreviews();
            if (_handMatchboxGo != null)
            {
                _handMatchboxGo.SetActive(true);
                if (_handMatchboxRig != null) _handMatchboxRig.PlayEquipOpen();
            }
            if (_gagambaPreviewRing != null) _gagambaPreviewRing.SetActive(true);

            PaengAudioSynth.PlayMatchboxEquip(_audio);
            TryCrossFade("Gagamba_Equip", 0.05f, 0);
            TryCrossFade("Gagamba_Equip", 0.05f, 1);
            UpdateGagambaPreview();
        }

        private void UpdateGagambaPreview()
        {
            Vector3 flatFwd = GetCameraFlatForward();
            Transform camTr = GetActiveCameraTransform();
            float desiredDist = 2.4f;

            if (camTr != null)
            {
                Vector3 camPos = camTr.position;
                Vector3 camFwd = camTr.forward;
                desiredDist = Mathf.Lerp(gagambaMinRange, gagambaMaxRange, Mathf.InverseLerp(-0.55f, 0.16f, camFwd.y));

                float skipPast = Mathf.Max(0.7f, Vector3.Dot(transform.position - camPos, camFwd) + 0.45f);
                if (Physics.Raycast(camPos + camFwd * skipPast, camFwd, out RaycastHit aimHit, gagambaMaxRange + 6f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                {
                    if (aimHit.normal.y > 0.55f)
                    {
                        Vector3 dp = aimHit.point - transform.position;
                        dp.y = 0f;
                        if (dp.magnitude >= 0.7f)
                            desiredDist = Mathf.Clamp(dp.magnitude, gagambaMinRange, gagambaMaxRange);
                    }
                }
            }
            desiredDist = Mathf.Clamp(desiredDist, gagambaMinRange, gagambaMaxRange);

            // Prevent planting inside BRANCH walls!
            Vector3 chestOrigin = transform.position + Vector3.up * 0.55f;
            if (Physics.Raycast(chestOrigin, flatFwd, out RaycastHit wHit, desiredDist, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                Mathf.Abs(wHit.normal.y) < 0.55f)
            {
                desiredDist = Mathf.Clamp(wHit.distance - 0.35f, 0.75f, gagambaMaxRange);
            }

            _gagambaPreviewPos = SnapToGround(transform.position + flatFwd * desiredDist);
            _gagambaPreviewYaw = Quaternion.LookRotation(flatFwd, Vector3.up).eulerAngles.y;

            if (_gagambaPreviewRing != null)
                _gagambaPreviewRing.transform.position = _gagambaPreviewPos + Vector3.up * 0.02f;
        }

        private void CastGagambaPlace()
        {
            UpdateGagambaPreview();
            _gagambaPendingPos = _gagambaPreviewPos;
            _gagambaPendingYaw = _gagambaPreviewYaw;

            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            HideAllPreviews();

            // Face planting spot cleanly during full-body Filipino squat!
            Vector3 toPlant = _gagambaPendingPos - transform.position;
            toPlant.y = 0f;
            if (toPlant.sqrMagnitude > 0.001f)
                transform.rotation = Quaternion.LookRotation(toPlant.normalized, Vector3.up);

            _gagambaReadyAt = Time.time + gagambaCooldown;
            StartFullBodyCast(CastAction.GagambaPlace, gagambaPlaceAnimDuration, "Gagamba_Place");
            if (_handMatchboxGo != null)
            {
                _handMatchboxGo.SetActive(true);
                if (_handMatchboxRig != null) _handMatchboxRig.TriggerStickTap();
            }
        }

        private void ExecuteGagambaDeploy()
        {
            if (_handMatchboxGo != null) _handMatchboxGo.SetActive(false);

            // Cleanly replace any prior Spider Watch!
            if (_activeGagambaWatch != null)
            {
                _activeGagambaWatch.BreakCleanly(silent: true);
                _activeGagambaWatch = null;
            }

            PaengAudioSynth.PlayGagambaPlant(_audio);
            _activeGagambaWatch = PaengVFXFactory.SpawnDeployedGagambaWatch(
                _gagambaPendingPos,
                _gagambaPendingYaw,
                gagambaDetectRadius,
                gagambaMaxHp,
                onBroken: () =>
                {
                    _activeGagambaWatch = null;
                    ShowToast("GAGAMBA WATCH DESTROYED!", 1.8f);
                },
                onSpotted: bot =>
                {
                    _activeGagambaWatch = null;
                    ShowToast("GAGAMBA SPOTTED ENEMY (3s REVEAL)!", 2.6f);
                });

            ShowToast("GAGAMBA SPIDER WATCH PLANTED (6m ZONE)!", 2.0f);
        }

        // =====================================================================
        // SKILL 2 [C]: CAN KNOCKDOWN (TUMBANG PRESO — 3-18m THROW, 3.0m BLAST, 25 DMG + 4m KB!)
        // =====================================================================

        private void ToggleEquipTsinelas()
        {
            if (_equippedSkill == EquippedSkill.Tsinelas)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _tsinelasReadyAt)
            {
                ShowToast($"CAN KNOCKDOWN READY IN {(_tsinelasReadyAt - Time.time):0.0}s", 1.2f);
                return;
            }

            CancelEquip(false);
            _equippedSkill = EquippedSkill.Tsinelas;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            HideAllHandProps();
            HideAllPreviews();
            if (_handTsinelasGo != null) _handTsinelasGo.SetActive(true);
            if (_tsinelasPreviewRing != null) _tsinelasPreviewRing.SetActive(true);
            if (_tsinelasArcRoot != null) _tsinelasArcRoot.SetActive(true);

            PaengAudioSynth.PlayTsinelasEquip(_audio);
            TryCrossFade("Tsinelas_Equip", 0.05f, 0);
            TryCrossFade("Tsinelas_Equip", 0.05f, 1);
            UpdateTsinelasPreview();
        }

        private TsinelasArcPlan ComputeTsinelasArcPlan()
        {
            Vector3 handOrigin = _boneHandR != null
                ? _boneHandR.position
                : (transform.position + Vector3.up * 0.70f + transform.right * 0.28f);
            Vector3 flatFwd = GetCameraFlatForward();
            Transform camTr = GetActiveCameraTransform();

            float desiredDist = 10.5f;
            Vector3 targetPt = Vector3.zero;
            bool hasDirectHit = false;

            if (camTr != null)
            {
                Vector3 camPos = camTr.position;
                Vector3 camFwd = camTr.forward;
                desiredDist = Mathf.Lerp(tsinelasMinRange, tsinelasMaxRange, Mathf.InverseLerp(-0.52f, 0.25f, camFwd.y));

                float skipPast = Mathf.Max(0.8f, Vector3.Dot(transform.position - camPos, camFwd) + 0.55f);
                if (Physics.Raycast(camPos + camFwd * skipPast, camFwd, out RaycastHit aimHit, tsinelasMaxRange + 6f, environmentMask, QueryTriggerInteraction.Ignore))
                {
                    Vector3 dp = aimHit.point - transform.position;
                    dp.y = 0f;
                    float flatD = dp.magnitude;
                    if (flatD >= 1.5f && flatD <= tsinelasMaxRange)
                    {
                        hasDirectHit = true;
                        targetPt = aimHit.normal.y > 0.55f
                            ? aimHit.point
                            : (aimHit.point + aimHit.normal * 0.16f);
                        desiredDist = Mathf.Clamp(flatD, tsinelasMinRange, tsinelasMaxRange);
                    }
                }
            }

            Vector3 impactPos;
            if (hasDirectHit)
            {
                impactPos = targetPt;
            }
            else
            {
                desiredDist = Mathf.Clamp(desiredDist, tsinelasMinRange, tsinelasMaxRange);
                Vector3 chestOrigin = transform.position + Vector3.up * 0.66f;
                if (Physics.Raycast(chestOrigin, flatFwd, out RaycastHit wHit, desiredDist, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                    Mathf.Abs(wHit.normal.y) < 0.55f && wHit.distance > 0.85f)
                {
                    impactPos = SnapToGround(wHit.point + wHit.normal * 0.22f);
                }
                else
                {
                    impactPos = SnapToGround(transform.position + flatFwd * desiredDist);
                }
            }

            Vector3 dir = impactPos - transform.position;
            dir.y = 0f;
            dir = dir.sqrMagnitude > 1e-4f ? dir.normalized : flatFwd;

            float span = Vector3.Distance(handOrigin, impactPos);
            float arcH = Mathf.Clamp(span * 0.115f, 0.45f, 1.85f);

            return new TsinelasArcPlan
            {
                startPos = handOrigin,
                impactPos = impactPos,
                throwDir = dir,
                arcHeight = arcH
            };
        }

        private void UpdateTsinelasPreview()
        {
            _tsinelasPreviewPlan = ComputeTsinelasArcPlan();

            if (_tsinelasPreviewRing != null)
            {
                Vector3 ringPos = SnapToGround(_tsinelasPreviewPlan.impactPos);
                _tsinelasPreviewRing.transform.position = ringPos + Vector3.up * 0.024f;
            }

            if (_tsinelasArcLine != null)
            {
                const int samples = 30;
                _tsinelasArcLine.positionCount = samples;
                for (int i = 0; i < samples; i++)
                    _tsinelasArcLine.SetPosition(i, _tsinelasPreviewPlan.Sample(i / (float)(samples - 1)));
            }
        }

        private void CastTsinelasThrow()
        {
            UpdateTsinelasPreview();
            _tsinelasPendingPlan = _tsinelasPreviewPlan;

            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            HideAllPreviews();

            transform.rotation = Quaternion.LookRotation(_tsinelasPendingPlan.throwDir, Vector3.up);
            _tsinelasReadyAt = Time.time + tsinelasCooldown;
            StartFullBodyCast(CastAction.TsinelasThrow, tsinelasThrowAnimDuration, "Tsinelas_Throw");
            if (_handTsinelasGo != null) _handTsinelasGo.SetActive(true);
        }

        private void ExecuteTsinelasLaunch()
        {
            if (_handTsinelasGo != null) _handTsinelasGo.SetActive(false);

            // Refresh start origin directly from Paeng's whipping right hand!
            if (_boneHandR != null)
                _tsinelasPendingPlan.startPos = _boneHandR.position;

            var root = new GameObject("FX_Paeng_TsinelasFlight");
            root.transform.position = _tsinelasPendingPlan.startPos;
            root.transform.rotation = Quaternion.LookRotation(_tsinelasPendingPlan.throwDir, Vector3.up);

            var slipper = PaengVFXFactory.SpawnTsinelasProp(root.transform);
            slipper.transform.localScale = Vector3.one * 1.40f; // Crisp TPS-readable flying Spartan slipper!

            PaengAudioSynth.PlayTsinelasThrow(_audio);
            _activeFlights.Add(new TsinelasFlight
            {
                root = root,
                slipperTr = slipper.transform,
                plan = _tsinelasPendingPlan,
                prevPos = _tsinelasPendingPlan.startPos,
                elapsed = 0f,
                duration = Mathf.Max(0.24f, tsinelasFlightDuration)
            });
        }

        private void TickTsinelasFlights(float dt)
        {
            for (int i = _activeFlights.Count - 1; i >= 0; i--)
            {
                var fl = _activeFlights[i];
                fl.elapsed += dt;
                float u = Mathf.Clamp01(fl.elapsed / fl.duration);
                Vector3 nextPos = fl.plan.Sample(u);

                // Mid-flight raycast against walls, ground, AND BlendTargetBots!
                Vector3 seg = nextPos - fl.prevPos;
                float segDist = seg.magnitude;
                bool impacted = false;
                Vector3 hitPos = nextPos;

                if (u > 0.10f && segDist > 0.002f)
                {
                    if (Physics.Raycast(fl.prevPos, seg / segDist, out RaycastHit hit, segDist + 0.06f, environmentMask, QueryTriggerInteraction.Ignore))
                    {
                        // Never clip against Paeng himself
                        if (hit.collider == null || !hit.collider.transform.IsChildOf(transform))
                        {
                            hitPos = hit.point;
                            impacted = true;
                        }
                    }
                }

                if (fl.root != null)
                {
                    fl.root.transform.position = hitPos;
                    if (fl.slipperTr != null)
                    {
                        // Authentic Tumbang Preso razor-flat frisbee spin (~1560 deg/s yaw, sleek -9 deg bank!)
                        float spinYaw = fl.elapsed * 1560f;
                        float flutter = Mathf.Sin(fl.elapsed * 32f) * 3.5f;
                        fl.slipperTr.localRotation = Quaternion.Euler(-9f + flutter, spinYaw, Mathf.Cos(fl.elapsed * 26f) * 3.0f);
                    }
                }
                fl.prevPos = nextPos;

                if (impacted || u >= 1f)
                {
                    if (fl.root != null) Destroy(fl.root);
                    _activeFlights.RemoveAt(i);
                    DetonateTumbangPreso(hitPos, fl.plan.throwDir);
                }
            }
        }

        private void DetonateTumbangPreso(Vector3 impactPos, Vector3 throwDir)
        {
            Vector3 groundPos = SnapToGround(impactPos);
            if (Mathf.Abs(groundPos.y - impactPos.y) > 1.8f)
                groundPos = impactPos;

            PaengVFXFactory.SpawnLataTumbleBurst(groundPos, tsinelasBlastRadius, throwDir, environmentMask);

            // Knockback every active enemy BlendTargetBot inside 3.0m!
            int hitCount = 0;
            float rSq = tsinelasBlastRadius * tsinelasBlastRadius;
            for (int i = 0; i < BlendTargetBot.AllActive.Count; i++)
            {
                var bot = BlendTargetBot.AllActive[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;
                Vector3 delta = bot.transform.position - groundPos;
                if (Mathf.Abs(delta.y) > 2.4f) continue;
                float flatSq = delta.x * delta.x + delta.z * delta.z;
                if (flatSq <= rSq)
                {
                    Vector3 away = new Vector3(delta.x, 0f, delta.z);
                    away = away.sqrMagnitude > 0.01f ? away.normalized : throwDir;
                    bot.TriggerTumbangKnockback(away, tsinelasKnockbackMeters, tsinelasDamage);
                    hitCount++;
                }
            }

            // Bonus playful Raze-style self-hop if Paeng detonates Tumbang Preso within 3.0m of himself!
            bool selfHopped = false;
            if (tps != null)
            {
                Vector3 toPaeng = transform.position - groundPos;
                float paengFlatSq = toPaeng.x * toPaeng.x + toPaeng.z * toPaeng.z;
                if (paengFlatSq <= rSq && Mathf.Abs(toPaeng.y) <= 2.2f)
                {
                    Vector3 hopDir = new Vector3(toPaeng.x, 0f, toPaeng.z);
                    hopDir = hopDir.sqrMagnitude > 0.04f ? hopDir.normalized : GetCameraFlatForward();
                    tps.ApplyExternalImpulse(hopDir * 5.4f, 6.4f);
                    selfHopped = true;
                }
            }

            if (hitCount > 0)
                ShowToast($"TUMBANG PRESO! {hitCount} KNOCKED BACK 4m ({Mathf.RoundToInt(tsinelasDamage)} DMG)!", 2.2f);
            else if (selfHopped)
                ShowToast("TUMBANG PRESO BLAST-HOP!", 1.8f);
            else
                ShowToast("TUMBANG PRESO! LATA CLANG!", 1.6f);
        }

        // =====================================================================
        // SKILL 3 [X]: PLAYHOUSE WALL (BAHAY-BAHAYAN — 6m x 3m, 300 HP, 20s, ROTATABLE!)
        // =====================================================================

        private void ToggleEquipBahay()
        {
            if (_equippedSkill == EquippedSkill.Bahay)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _bahayReadyAt)
            {
                ShowToast($"PLAYHOUSE WALL READY IN {(_bahayReadyAt - Time.time):0.0}s", 1.2f);
                return;
            }

            CancelEquip(false);
            _equippedSkill = EquippedSkill.Bahay;
            _bahayParallel = false;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            HideAllHandProps();
            HideAllPreviews();
            if (_bahayGhostPreview != null) _bahayGhostPreview.SetActive(true);

            PaengAudioSynth.PlayBahayEquip(_audio);
            TryCrossFade("Bahay_Equip", 0.05f, 0);
            TryCrossFade("Bahay_Equip", 0.05f, 1);
            UpdateBahayPreview();
        }

        private void ToggleBahayOrientation()
        {
            _bahayParallel = !_bahayParallel;
            PaengAudioSynth.PlayBahayRotateTick(_audio);
            UpdateBahayPreview();
        }

        private void UpdateBahayPreview()
        {
            Vector3 flatFwd = GetCameraFlatForward();
            Transform camTr = GetActiveCameraTransform();
            float desiredDist = 5.5f;

            if (camTr != null)
            {
                Vector3 camPos = camTr.position;
                Vector3 camFwd = camTr.forward;
                desiredDist = Mathf.Lerp(bahayMinRange, bahayMaxRange, Mathf.InverseLerp(-0.50f, 0.22f, camFwd.y));

                float skipPast = Mathf.Max(0.8f, Vector3.Dot(transform.position - camPos, camFwd) + 0.55f);
                if (Physics.Raycast(camPos + camFwd * skipPast, camFwd, out RaycastHit aimHit, bahayMaxRange + 6f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                {
                    if (aimHit.normal.y > 0.55f)
                    {
                        Vector3 dp = aimHit.point - transform.position;
                        dp.y = 0f;
                        if (dp.magnitude >= 1.8f)
                            desiredDist = Mathf.Clamp(dp.magnitude, bahayMinRange, bahayMaxRange);
                    }
                }
            }
            desiredDist = Mathf.Clamp(desiredDist, bahayMinRange, bahayMaxRange);

            Vector3 chestOrigin = transform.position + Vector3.up * 0.72f;
            if (Physics.Raycast(chestOrigin, flatFwd, out RaycastHit wHit, desiredDist, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                Mathf.Abs(wHit.normal.y) < 0.55f)
            {
                desiredDist = Mathf.Clamp(wHit.distance - 0.55f, 1.8f, bahayMaxRange);
            }

            _bahayPreviewPos = SnapToGround(transform.position + flatFwd * desiredDist);
            float baseYaw = Quaternion.LookRotation(flatFwd, Vector3.up).eulerAngles.y;
            _bahayPreviewYaw = _bahayParallel ? (baseYaw + 90f) : baseYaw;

            if (_bahayGhostPreview != null)
            {
                _bahayGhostPreview.transform.SetPositionAndRotation(
                    _bahayPreviewPos + Vector3.up * 0.01f,
                    Quaternion.Euler(0f, _bahayPreviewYaw, 0f));
            }
        }

        private void CastBahayBuild()
        {
            UpdateBahayPreview();
            _bahayPendingPos = _bahayPreviewPos;
            _bahayPendingYaw = _bahayPreviewYaw;

            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            HideAllPreviews();

            Vector3 toFort = _bahayPendingPos - transform.position;
            toFort.y = 0f;
            if (toFort.sqrMagnitude > 0.001f)
                transform.rotation = Quaternion.LookRotation(toFort.normalized, Vector3.up);

            _bahayReadyAt = Time.time + bahayCooldown;
            StartFullBodyCast(CastAction.BahayBuild, bahayBuildAnimDuration, "Bahay_BuildCast");
        }

        private void ExecuteBahayBuild()
        {
            PruneWalls();
            if (_activeWalls.Count >= 2 && _activeWalls[0] != null)
            {
                _activeWalls[0].ForceCollapseNow();
                _activeWalls.RemoveAt(0);
            }

            var wall = PaengVFXFactory.SpawnBahayCardboardWall(
                _bahayPendingPos,
                _bahayPendingYaw,
                bahayWallDuration,
                bahayWallMaxHp);
            _activeWalls.Add(wall);

            PaengAudioSynth.PlayBahayBuildRise(_audio);
            ShowToast("BAHAY-BAHAYAN FORT UP (300 HP · 20s)!", 2.4f);
        }

        private void PruneWalls()
        {
            for (int i = _activeWalls.Count - 1; i >= 0; i--)
                if (_activeWalls[i] == null || !_activeWalls[i].IsStanding)
                    _activeWalls.RemoveAt(i);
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
                float triggerAt = _castAction == CastAction.GagambaPlace ? gagambaPlaceSpawnDelay
                                : (_castAction == CastAction.TsinelasThrow ? tsinelasReleaseDelay
                                : bahayBuildSpawnDelay);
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
            if (action == CastAction.GagambaPlace) ExecuteGagambaDeploy();
            else if (action == CastAction.TsinelasThrow) ExecuteTsinelasLaunch();
            else if (action == CastAction.BahayBuild) ExecuteBahayBuild();
        }

        // =====================================================================
        // FRAME UPDATE & HAND-LOCKED PROP ANCHORING
        // =====================================================================

        private void Update()
        {
            float dt = Time.deltaTime;

            // Equipped skill standing <-> moving Layer 0/1 handoff + live previews + [R] wall rotate!
            if (_equippedSkill != EquippedSkill.None && !IsFullBodyActionLocked)
            {
                bool nowUpper = IsMovingOrAirOrCrouch();
                if (_wasUpperBodyEquip && !nowUpper)
                {
                    string holdState = _equippedSkill == EquippedSkill.Gagamba ? "Gagamba_HoldLoop"
                                     : (_equippedSkill == EquippedSkill.Tsinelas ? "Tsinelas_HoldLoop" : "Bahay_HoldLoop");
                    TryCrossFade(holdState, 0.08f, 0);
                }
                _wasUpperBodyEquip = nowUpper;

                if (_equippedSkill == EquippedSkill.Gagamba)
                {
                    UpdateGagambaPreview();
                }
                else if (_equippedSkill == EquippedSkill.Tsinelas)
                {
                    UpdateTsinelasPreview();
                }
                else if (_equippedSkill == EquippedSkill.Bahay)
                {
                    if (ReadRotateKeyDown())
                        ToggleBahayOrientation();
                    UpdateBahayPreview();
                }
            }

            TickFullBodyCast(dt);
            TickTsinelasFlights(dt);

            // Subtle kinetic FOV breath on Tsinelas whip & Bahay double-palm shove
            float wantFov = _castAction == CastAction.TsinelasThrow ? 3.5f
                          : (_castAction == CastAction.BahayBuild ? 2.5f : 0f);
            _fovOffset = Mathf.Lerp(_fovOffset, wantFov, dt * 8f);

            // Contextual Desktop + Mobile tactical prompt banner
            if (_equippedSkill == EquippedSkill.Gagamba)
            {
                ActivePromptBanner = "SPIDER WATCH (6m ZONE · 3s REVEAL) · [LMB] PLANT!  ·  [RMB] CANCEL";
            }
            else if (_equippedSkill == EquippedSkill.Tsinelas)
            {
                ActivePromptBanner = "CAN KNOCKDOWN (3m BLAST · 25 DMG · 4m KB) · [LMB] THROW!  ·  [RMB] CANCEL";
            }
            else if (_equippedSkill == EquippedSkill.Bahay)
            {
                string mode = _bahayParallel ? "PARALLEL" : "PERPENDICULAR";
                ActivePromptBanner = $"PLAYHOUSE WALL ({mode} · 300 HP · 20s) · [LMB] BUILD!  ·  [RMB / R] ROTATE  ·  [X] CANCEL";
            }
            else
            {
                ActivePromptBanner = "";
            }
        }

        private void LateUpdate()
        {
            if (_handMatchboxGo != null && _handMatchboxGo.activeSelf)
                AnchorMatchboxToHands();
            if (_handTsinelasGo != null && _handTsinelasGo.activeSelf)
                AnchorTsinelasToRightHand();
        }

        private void AnchorMatchboxToHands()
        {
            if (_boneHandL != null && _boneHandR != null)
            {
                // Nestled cleanly between cupped hands (or on left palm during equip/place!)
                Vector3 pos = Vector3.Lerp(_boneHandL.position, _boneHandR.position, 0.44f) + transform.forward * 0.032f - Vector3.up * 0.022f;
                _handMatchboxGo.transform.position = pos;
                _handMatchboxGo.transform.rotation = Quaternion.LookRotation(transform.forward, Vector3.up) * Quaternion.Euler(0f, 18f, 0f);
            }
            else if (_boneHandL != null)
            {
                _handMatchboxGo.transform.position = _boneHandL.position + _boneHandL.up * 0.045f;
                _handMatchboxGo.transform.rotation = Quaternion.LookRotation(transform.forward, Vector3.up);
            }
            else
            {
                _handMatchboxGo.transform.position = transform.position + Vector3.up * 0.58f + transform.forward * 0.28f;
                _handMatchboxGo.transform.rotation = transform.rotation;
            }
        }

        private void AnchorTsinelasToRightHand()
        {
            if (_boneHandR != null)
            {
                Vector3 fwdR = _boneHandR.up.sqrMagnitude > 1e-4f ? _boneHandR.up.normalized : transform.forward;
                Vector3 upR  = Vector3.ProjectOnPlane(Vector3.up, fwdR);
                if (upR.sqrMagnitude < 1e-4f) upR = transform.up;
                _handTsinelasGo.transform.position = _boneHandR.position + fwdR * 0.068f;
                _handTsinelasGo.transform.rotation = Quaternion.LookRotation(fwdR, upR.normalized) * Quaternion.Euler(8f, 22f, -12f);
            }
            else
            {
                _handTsinelasGo.transform.position = transform.position + Vector3.up * 0.66f + transform.right * 0.28f;
                _handTsinelasGo.transform.rotation = transform.rotation;
            }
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
