using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Kalyeah.Playtest
{
    /// <summary>
    /// Complete 1:1 Blender-Faithful 3-Skill Controller for Hero #9 (Grand Finale): C12_Domeng
    /// (Controller — Hilahang Lubid Tug Hook / Kabayo-Kabayuhan Hobby Horse Charge / Baby Powder Ult)!
    /// Implements IYoungstarSkillController for seamless integration with BlendYoungstarTPSController,
    /// PlaytestSceneHUD, MobileTouchControls, and BlendTargetBot:
    /// - Skill 1 [Z]: Tug of War Hook (Hilahang Lubid · 250 Tansan · 1 Charge · 10s CD) — equips SM_Prop_LubidRopeCoil
    ///                in hand_l + SM_Prop_LubidHookEnd in hand_r (Lubid_Equip -> Lubid_HoldLoop, movement-aware) with
    ///                live 15.0m straight aim preview & catch ring; [LMB]/HOOK! plays Lubid_ThrowPull firing the
    ///                hook fast (30 m/s up to 15.0m) tethered by a live braided LineRenderer abaca rope + crimson
    ///                center cloth tie, yanking hooked enemies straight back to 1.45m in front of Domeng over 0.42s!
    /// - Skill 2 [C]: Hobby Horse Charge (Kabayo-Kabayuhan · 150 Tansan · 1 Charge · 10s CD) — mounts Domeng's reused
    ///                2K PBR SK_Prop_InflatableHorse at exact HORSE_MOUNT_OFFSET (0, 0, +0.056m) (Kabayo_Equip ->
    ///                Kabayo_HoldLoop) with live 8.0m straight charge-lane preview; [LMB]/CHARGE! surges 8.0m over
    ///                0.68s in millimeter-synced bouncy Kabayo_ChargeLoop, slamming the first enemy hit for 25 dmg +
    ///                4.0m knockback (Kabayo_SlamImpact -> Target_Kabayo_SlamKnockback)!
    /// - Ultimate [X]: Powder Puff (Baby Powder · 5 Ult Pts — starts READY in Playtest! · 16s CD) — equips giant
    ///                 SM_Prop_DomengPulbosBottle (Pulbos_Equip, movement-aware) with live 8.0m ground preview ring;
    ///                 [LMB]/[X]/POOF ULT! plays Pulbos_UltShakeCast shaking overhead & bursting into an 8.0m radius
    ///                 (16m wide), 12.0s billowing PulboToonSmokeURP baby-powder cloud (vision block + 5 dmg/sec +
    ///                 shared Target_Pulbos_Cough)!
    /// </summary>
    public class DomengSkillController : MonoBehaviour, IYoungstarSkillController
    {
        [Header("Core References (Auto-Wired by SceneBuilder)")]
        public BlendYoungstarTPSController tps;
        public LayerMask environmentMask = (1 << 0) | (1 << 8) | (1 << 10) | (1 << 11);

        [Header("Skill 1 [Z] — Tug of War Hook (Hilahang Lubid · 250 Tansan · 1 Charge)")]
        public float lubidCooldown = 10.0f;
        public float lubidMaxRange = 15.0f;
        public float lubidHookSpeed = 30.0f;
        public float lubidHitRadius = 0.85f;
        public float lubidPullStopDist = 1.45f;
        public float lubidPullDuration = 0.42f;
        public float lubidWindupDelay = 0.22f;          // f7 forward lasso whip launch!
        public float lubidThrowAnimMinDur = 1.18f;      // 36f @ 30fps

        [Header("Skill 2 [C] — Hobby Horse Charge (Kabayo-Kabayuhan · 150 Tansan · 1 Charge)")]
        public float kabayoCooldown = 10.0f;
        public float kabayoChargeDistance = 8.0f;
        public float kabayoChargeDuration = 0.68f;      // ~11.76 m/s bouncy surge!
        public float kabayoHitRadius = 1.25f;
        public float kabayoSlamDamage = 25.0f;
        public float kabayoKnockbackMeters = 4.0f;
        public float kabayoSlamAnimDuration = 0.86f;    // 26f @ 30fps
        public float kabayoChargeClipCycle = 0.80f;     // 24f @ 30fps exact bounce sync!

        [Header("Ultimate [X] — Powder Puff (Baby Powder · 5 Ult Pts — Starts Ready!)")]
        public float pulbosCooldown = 16.0f;
        public float pulbosCloudRadius = 8.0f;
        public float pulbosCloudDuration = 12.0f;
        public float pulbosCloudDps = 5.0f;
        public float pulbosUltAnimDuration = 1.25f;     // 42f @ 30fps vigorous overhead shake cast
        public float pulbosUltEruptDelay = 0.58f;       // Peak overhead shake eruption beat!

        private enum EquippedSkill { None, Lubid, Kabayo, Pulbos }
        private enum LubidPhase { None, Windup, FlyingOut, ReelingBot, RetractingMiss, Recover }
        private enum KabayoPhase { None, Charging, SlamImpact }

        // =====================================================================
        // IYoungstarSkillController INTERFACE PROPERTIES
        // =====================================================================
        public bool IsSkillEquipped => _equippedSkill != EquippedSkill.None;

        public bool IsFullBodyActionLocked =>
            _lubidPhase != LubidPhase.None ||
            _kabayoPhase != KabayoPhase.None ||
            _pulbosCastActive;

        public bool WantsUpperBodySkillLayer =>
            !IsFullBodyActionLocked &&
            (_equippedSkill == EquippedSkill.Lubid || _equippedSkill == EquippedSkill.Pulbos) &&
            IsMovingOrAirOrCrouch();

        public bool ShouldHideSlingshot =>
            _equippedSkill != EquippedSkill.None ||
            IsFullBodyActionLocked ||
            Time.time < _hideSlingshotUntil;

        public bool SuppressesGravityAndCC => _kabayoPhase == KabayoPhase.Charging;
        public float MoveSpeedMultiplier => _equippedSkill == EquippedSkill.Kabayo ? 0.45f : 1.0f;
        public float JumpHeightMultiplier => _equippedSkill == EquippedSkill.Kabayo ? 0.55f : 1.0f;
        public string ActivePromptBanner { get; private set; } = "";

        // Cached Rig, Animator & Audio
        private Animator _anim;
        private CharacterController _cc;
        private Transform _modelRoot;
        private Transform _boneHandL;
        private Transform _boneHandR;
        private AudioSource _audio;

        // Persistent Props & Live Prop Animators
        private GameObject _handCoilGo;
        private GameObject _handHookGo;
        private GameObject _mountedHorseGo;
        private DomengPlayhorseBoneAnim _horseBoneAnim;
        private GameObject _handBottleGo;

        // Live Skill 1 Flying Hook + 16-Pt Dynamic Catenary Rope LineRenderer + Fluttering Red Cloth Tie
        private const int LUBID_ROPE_PTS = 16;
        private GameObject _liveHookHeadGo;
        private GameObject _liveRopeGo;
        private LineRenderer _liveRopeLine;
        private Material _liveRopeMat;
        private GameObject _liveCenterTieGo;
        private DomengLubidClothMarkerAnim _liveCenterTieAnim;
        private readonly Vector3[] _lubidRopePoints = new Vector3[LUBID_ROPE_PTS];

        // Live Previews
        private Material _previewLineMat;
        private GameObject _lubidPrevLineGo;
        private LineRenderer _lubidPrevLine;
        private GameObject _lubidPrevCatchRing;

        private GameObject _kabayoPrevLeftRailGo;
        private LineRenderer _kabayoPrevLeftRail;
        private GameObject _kabayoPrevRightRailGo;
        private LineRenderer _kabayoPrevRightRail;
        private GameObject _kabayoPrevImpactRing;

        private GameObject _pulbosPrevRing;

        // Equip & General State
        private EquippedSkill _equippedSkill = EquippedSkill.None;
        private bool _wasUpperBodyEquip;
        private float _hideSlingshotUntil;
        private float _fovOffset;

        // Skill 1 — Hilahang Lubid State
        private float _lubidReadyAt;
        private LubidPhase _lubidPhase = LubidPhase.None;
        private float _lubidTotalElapsed;
        private float _lubidPhaseElapsed;
        private Vector3 _lubidLaunchDir;
        private Vector3 _lubidHookPos;
        private Vector3 _lubidRetractStartPos;
        private float _lubidDistTraveled;
        private BlendTargetBot _lubidCaughtBot;
        private float _lubidCatchTime = -10f;
        private bool _lubidMidPullDustSpawned;
        private Vector3 _lubidPreviewEndPos;
        private bool _lubidPreviewHasBot;

        // Skill 2 — Kabayo-Kabayuhan State
        private float _kabayoReadyAt;
        private KabayoPhase _kabayoPhase = KabayoPhase.None;
        private float _kabayoPhaseElapsed;
        private float _kabayoChargeLoopTime;
        private float _kabayoChargeDistTraveled;
        private Vector3 _kabayoChargeDir;
        private int _kabayoLastBoingCycle = -1;
        private bool _kabayoHitBotOnCharge;

        // Ultimate — Powder Puff State (starts READY at 0 cooldown in Playtest!)
        private float _pulbosReadyAt;
        private bool _pulbosCastActive;
        private float _pulbosCastElapsed;
        private bool _pulbosUltErupted;
        private int _pulbosShakesPlayed;
        private DomengPulbosNozzleSprayRunner _activeNozzleSpray;
        private DomengPulbosPitRunner _activePulbosPit;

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
            DomengVFXFactory.EnsureLoaded();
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
            if (_handCoilGo != null) Destroy(_handCoilGo);
            if (_handHookGo != null) Destroy(_handHookGo);
            if (_mountedHorseGo != null) Destroy(_mountedHorseGo);
            if (_handBottleGo != null) Destroy(_handBottleGo);
            if (_liveHookHeadGo != null) Destroy(_liveHookHeadGo);
            if (_liveRopeGo != null) Destroy(_liveRopeGo);
            if (_liveCenterTieGo != null) Destroy(_liveCenterTieGo);
            if (_liveRopeMat != null) Destroy(_liveRopeMat);
            if (_lubidPrevLineGo != null) Destroy(_lubidPrevLineGo);
            if (_lubidPrevCatchRing != null) Destroy(_lubidPrevCatchRing);
            if (_kabayoPrevLeftRailGo != null) Destroy(_kabayoPrevLeftRailGo);
            if (_kabayoPrevRightRailGo != null) Destroy(_kabayoPrevRightRailGo);
            if (_kabayoPrevImpactRing != null) Destroy(_kabayoPrevImpactRing);
            if (_pulbosPrevRing != null) Destroy(_pulbosPrevRing);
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
            // 1. Handheld & Mounted Hero Props
            _handCoilGo = DomengVFXFactory.SpawnLubidRopeCoil(transform, scale: 0.96f);
            _handCoilGo.name = "PROP_Domeng_HandLubidCoil";
            _handCoilGo.SetActive(false);

            _handHookGo = DomengVFXFactory.SpawnLubidHookEnd(transform, scale: 1.05f);
            _handHookGo.name = "PROP_Domeng_HandLubidHook";
            _handHookGo.SetActive(false);

            // Reused 2K PBR Inflatable Playhorse mounted at exact Blender-verified HORSE_MOUNT_OFFSET + live 10-bone anim!
            _mountedHorseGo = DomengVFXFactory.SpawnInflatableHorse(transform);
            _horseBoneAnim = _mountedHorseGo.GetComponent<DomengPlayhorseBoneAnim>();
            _mountedHorseGo.SetActive(false);

            _handBottleGo = DomengVFXFactory.SpawnPulbosBottle(transform, scale: 1.04f);
            _handBottleGo.name = "PROP_Domeng_HandPulbosBottle";
            _handBottleGo.SetActive(false);

            // 2. Live Hilahang Lubid Projectile Hook + 16-Pt Dynamic Catenary Braided Rope + Fluttering Red Cloth Tie
            _liveHookHeadGo = DomengVFXFactory.SpawnLubidHookEnd(null, scale: 1.24f);
            _liveHookHeadGo.name = "FX_Domeng_LiveLubidHookHead";
            _liveHookHeadGo.SetActive(false);

            _liveRopeMat = DomengVFXFactory.CreateBraidedRopeLineMat();
            _liveRopeGo = new GameObject("FX_Domeng_LiveBraidedLubidRope");
            _liveRopeLine = _liveRopeGo.AddComponent<LineRenderer>();
            _liveRopeLine.sharedMaterial = _liveRopeMat;
            _liveRopeLine.textureMode = LineTextureMode.Tile;
            _liveRopeLine.useWorldSpace = true;
            _liveRopeLine.startWidth = 0.044f;
            _liveRopeLine.endWidth = 0.044f;
            _liveRopeLine.numCornerVertices = 5;
            _liveRopeLine.numCapVertices = 3;
            _liveRopeLine.positionCount = LUBID_ROPE_PTS;
            _liveRopeLine.shadowCastingMode = ShadowCastingMode.Off;
            _liveRopeLine.receiveShadows = false;
            _liveRopeLine.startColor = Color.white;
            _liveRopeLine.endColor = Color.white;
            _liveRopeGo.SetActive(false);

            _liveCenterTieGo = DomengVFXFactory.SpawnLubidCenterTieMarker(null);
            _liveCenterTieAnim = _liveCenterTieGo.GetComponent<DomengLubidClothMarkerAnim>();
            _liveCenterTieGo.SetActive(false);

            // 3. Skill 1 Hilahang Lubid 15.0m Straight Preview Line + Catch Ring
            _previewLineMat = DomengVFXFactory.CreateDomengPreviewLineMat();
            _lubidPrevLineGo = CreateLineObject(
                "FX_Domeng_LubidPreviewLine", _previewLineMat,
                DomengVFXFactory.ColAbacaGold, DomengVFXFactory.ColSunGold, DomengVFXFactory.ColLubidCrimson,
                0.064f, 0.92f, out _lubidPrevLine);
            _lubidPrevLineGo.SetActive(false);

            _lubidPrevCatchRing = DomengVFXFactory.SpawnGroundPreviewRing(null, 0.62f, crimsonTheme: true);
            _lubidPrevCatchRing.name = "FX_Domeng_LubidCatchPreviewRing";
            _lubidPrevCatchRing.SetActive(false);

            // 4. Skill 2 Kabayo-Kabayuhan 8.0m Parallel Bounce-Track Preview Rails + 1.25m Slam Ring
            _kabayoPrevLeftRailGo = CreateLineObject(
                "FX_Domeng_KabayoPreviewRail_L", _previewLineMat,
                DomengVFXFactory.ColSunGold, DomengVFXFactory.ColHorseCherryRed, DomengVFXFactory.ColHorseCherryRed,
                0.072f, 0.90f, out _kabayoPrevLeftRail);
            _kabayoPrevLeftRailGo.SetActive(false);

            _kabayoPrevRightRailGo = CreateLineObject(
                "FX_Domeng_KabayoPreviewRail_R", _previewLineMat,
                DomengVFXFactory.ColSunGold, DomengVFXFactory.ColHorseCherryRed, DomengVFXFactory.ColHorseCherryRed,
                0.072f, 0.90f, out _kabayoPrevRightRail);
            _kabayoPrevRightRailGo.SetActive(false);

            _kabayoPrevImpactRing = DomengVFXFactory.SpawnGroundPreviewRing(null, kabayoHitRadius, crimsonTheme: true);
            _kabayoPrevImpactRing.name = "FX_Domeng_KabayoSlamPreviewRing";
            _kabayoPrevImpactRing.SetActive(false);

            // 5. Ultimate Powder Puff 8.0m Radius Talcum Arena Ground Preview Ring
            _pulbosPrevRing = DomengVFXFactory.SpawnGroundPreviewRing(null, pulbosCloudRadius, crimsonTheme: false);
            _pulbosPrevRing.name = "FX_Domeng_PulbosPreviewRing_8m";
            _pulbosPrevRing.SetActive(false);
        }

        private static GameObject CreateLineObject(
            string name, Material mat, Color c0, Color c1, Color c2, float width, float maxAlpha, out LineRenderer lr)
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
                    new GradientColorKey(c0, 0.0f),
                    new GradientColorKey(c1, 0.5f),
                    new GradientColorKey(c2, 1.0f),
                },
                new[]
                {
                    new GradientAlphaKey(maxAlpha * 0.45f, 0.0f),
                    new GradientAlphaKey(maxAlpha, 0.50f),
                    new GradientAlphaKey(maxAlpha * 0.96f, 1.0f),
                });
            lr.colorGradient = grad;
            return go;
        }

        private void ForceResetLocalEquipAndCasts()
        {
            _equippedSkill = EquippedSkill.None;
            _lubidPhase = LubidPhase.None;
            _kabayoPhase = KabayoPhase.None;
            _pulbosCastActive = false;
            _wasUpperBodyEquip = false;
            _lubidCaughtBot = null;
            _fovOffset = 0f;
            ActivePromptBanner = "";

            HideAllProps();
            HideAllPreviews();
            HideLiveLubidRopeVisuals();
            StopNozzleSprayIfActive();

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

        private void HideAllProps()
        {
            if (_handCoilGo != null) _handCoilGo.SetActive(false);
            if (_handHookGo != null) _handHookGo.SetActive(false);
            if (_mountedHorseGo != null)
            {
                if (_horseBoneAnim != null)
                    _horseBoneAnim.ResetToRest();
                _mountedHorseGo.SetActive(false);
                _mountedHorseGo.transform.localPosition = DomengVFXFactory.HORSE_MOUNT_OFFSET;
                _mountedHorseGo.transform.localRotation = Quaternion.identity;
                _mountedHorseGo.transform.localScale = Vector3.one;
            }
            if (_handBottleGo != null) _handBottleGo.SetActive(false);
        }

        private void StopNozzleSprayIfActive()
        {
            if (_activeNozzleSpray != null)
            {
                _activeNozzleSpray.StopAndDetach();
                _activeNozzleSpray = null;
            }
        }

        private void HideAllPreviews()
        {
            if (_lubidPrevLineGo != null) _lubidPrevLineGo.SetActive(false);
            if (_lubidPrevCatchRing != null) _lubidPrevCatchRing.SetActive(false);
            if (_kabayoPrevLeftRailGo != null) _kabayoPrevLeftRailGo.SetActive(false);
            if (_kabayoPrevRightRailGo != null) _kabayoPrevRightRailGo.SetActive(false);
            if (_kabayoPrevImpactRing != null) _kabayoPrevImpactRing.SetActive(false);
            if (_pulbosPrevRing != null) _pulbosPrevRing.SetActive(false);
        }

        private void HideLiveLubidRopeVisuals()
        {
            if (_liveHookHeadGo != null) _liveHookHeadGo.SetActive(false);
            if (_liveRopeGo != null) _liveRopeGo.SetActive(false);
            if (_liveCenterTieGo != null) _liveCenterTieGo.SetActive(false);
        }

        // =====================================================================
        // IYoungstarSkillController INPUT ENTRY POINTS
        // =====================================================================

        public void TriggerSkillSlot(int slot)
        {
            if (IsFullBodyActionLocked) return;

            if (slot == 1) ToggleEquipLubid();
            else if (slot == 2) ToggleEquipKabayo();
            else if (slot == 3) ToggleOrCastPulbosUlt();
        }

        public void FireEquippedSkillPrimary()
        {
            if (IsFullBodyActionLocked) return;

            if (_equippedSkill == EquippedSkill.Lubid)
                CastLubidHook();
            else if (_equippedSkill == EquippedSkill.Kabayo)
                StartKabayoCharge();
            else if (_equippedSkill == EquippedSkill.Pulbos)
                CastPulbosUltimate();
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

            if (!IsFullBodyActionLocked)
                HideAllProps();
            HideAllPreviews();
            ActivePromptBanner = "";

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                if (_anim.layerCount > 1 && !IsFullBodyActionLocked)
                    TryCrossFade("UpperEmpty", 0.08f, 1);
                if (playReturnIdle && !IsFullBodyActionLocked)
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
                bool equipped = _equippedSkill == EquippedSkill.Lubid;
                bool casting  = _lubidPhase != LubidPhase.None;
                float cd = Mathf.Max(0f, _lubidReadyAt - Time.time);

                string sub = equipped
                    ? (_lubidPreviewHasBot ? "LMB · YOINK TARGET!" : "LMB · HOOK! (15m)")
                    : (casting
                        ? "YANKING!"
                        : (cd > 0.05f ? $"{cd:0.0}s" : "Z · 15m YANK"));
                string tag = equipped ? "HOOK!" : (casting ? "YANK!" : "LUBID");

                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "Z",
                    title = "TUG HOOK",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_domeng_tug_hook",
                    accentColor = DomengVFXFactory.ColLubidCrimson,
                    isActiveOrHot = equipped || casting,
                    isOnCooldown = cd > 0.05f && !equipped && !casting
                };
            }
            if (slot == 2)
            {
                bool equipped = _equippedSkill == EquippedSkill.Kabayo;
                bool charging = _kabayoPhase != KabayoPhase.None;
                float cd = Mathf.Max(0f, _kabayoReadyAt - Time.time);

                string sub = charging
                    ? "BOING CHARGE!"
                    : (equipped
                        ? "LMB · CHARGE! (8m)"
                        : (cd > 0.05f ? $"{cd:0.0}s" : "C · 8m SLAM (25)"));
                string tag = equipped ? "CHARGE!" : (charging ? "SLAM!" : "KABAYO");

                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "C",
                    title = "HOBBY HORSE",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_domeng_hobby_horse",
                    accentColor = DomengVFXFactory.ColHorseKellyGreen,
                    isActiveOrHot = equipped || charging,
                    isOnCooldown = cd > 0.05f && !equipped && !charging
                };
            }
            else
            {
                bool equipped = _equippedSkill == EquippedSkill.Pulbos;
                bool casting  = _pulbosCastActive;
                bool livePit  = _activePulbosPit != null && _activePulbosPit.IsActive;
                float cd = Mathf.Max(0f, _pulbosReadyAt - Time.time);

                string sub = casting
                    ? "SHAKA-SHAKA!"
                    : (equipped
                        ? "LMB / X · POOF ULT!"
                        : (livePit
                            ? $"PULBOS LIVE ({_activePulbosPit.Remaining:0.0}s)"
                            : (cd > 0.05f ? $"{cd:0.0}s" : "X · ULT 8m (5 DPS)")));
                string tag = equipped ? "POOF ULT!" : (livePit ? "PULBOS!" : "POWDER");

                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "X",
                    title = "POWDER PUFF",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_domeng_powder_puff",
                    accentColor = DomengVFXFactory.ColPulbosSkyBlue,
                    isActiveOrHot = equipped || casting || livePit,
                    isOnCooldown = cd > 0.05f && !equipped && !casting && !livePit
                };
            }
        }

        public YoungstarMobileActionOverrides GetMobileActionOverrides()
        {
            if (_equippedSkill == EquippedSkill.Lubid)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "HOOK!",
                    fireRingColor = DomengVFXFactory.ColLubidCrimson,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = DomengVFXFactory.ColAbacaGold
                };
            }
            if (_equippedSkill == EquippedSkill.Kabayo)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "CHARGE!",
                    fireRingColor = DomengVFXFactory.ColHorseKellyGreen,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = DomengVFXFactory.ColHorseCherryRed
                };
            }
            if (_equippedSkill == EquippedSkill.Pulbos)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "POOF ULT!",
                    fireRingColor = DomengVFXFactory.ColPulbosSkyBlue,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = DomengVFXFactory.ColPulbosShadow
                };
            }
            return default;
        }

        // =====================================================================
        // SKILL 1 [Z]: HILAHANG LUBID (TUG OF WAR HOOK · 15.0m · 30 m/s · YANK!)
        // =====================================================================

        private void ToggleEquipLubid()
        {
            if (_equippedSkill == EquippedSkill.Lubid)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _lubidReadyAt)
            {
                ShowToast($"TUG HOOK RECHARGING ({(_lubidReadyAt - Time.time):0.0}s)!", 1.2f);
                return;
            }

            CancelEquip(false);
            _equippedSkill = EquippedSkill.Lubid;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            HideAllProps();
            HideAllPreviews();
            if (_handCoilGo != null) _handCoilGo.SetActive(true);
            if (_handHookGo != null) _handHookGo.SetActive(true);
            if (_lubidPrevLineGo != null) _lubidPrevLineGo.SetActive(true);
            if (_lubidPrevCatchRing != null) _lubidPrevCatchRing.SetActive(true);

            DomengAudioSynth.PlayLubidEquip(_audio);
            TryCrossFade("Lubid_Equip", 0.05f, 0);
            TryCrossFade("Lubid_Equip", 0.05f, 1);
            UpdateLubidPreview();
        }

        private void UpdateLubidPreview()
        {
            Vector3 flatFwd = GetCameraFlatForward();
            Vector3 chestStart = transform.position + Vector3.up * 0.62f;
            float maxDist = lubidMaxRange;

            // Stop cleanly at first solid BRANCH/BLEND wall along 15.0m!
            if (Physics.SphereCast(chestStart, 0.14f, flatFwd, out RaycastHit wHit, lubidMaxRange, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                (wHit.collider == null || !wHit.collider.transform.IsChildOf(transform)))
            {
                maxDist = Mathf.Max(0.8f, wHit.distance);
            }

            // Also check for first active BlendTargetBot along the straight 15.0m tug lane!
            BlendTargetBot lockedBot = FindFirstBotAlongRay(chestStart, flatFwd, maxDist, lubidHitRadius);
            _lubidPreviewHasBot = lockedBot != null;

            Vector3 endChest;
            if (lockedBot != null)
            {
                Vector3 toBot = lockedBot.transform.position - transform.position;
                toBot.y = 0f;
                float botDist = Mathf.Clamp(toBot.magnitude, 0.8f, maxDist);
                endChest = chestStart + flatFwd * botDist;
                _lubidPreviewEndPos = lockedBot.transform.position;
            }
            else
            {
                endChest = chestStart + flatFwd * maxDist;
                _lubidPreviewEndPos = SnapToGroundNear(endChest, transform.position.y);
            }

            Vector3 handOrigin = _boneHandR != null
                ? _boneHandR.position
                : (transform.position + Vector3.up * 0.60f + transform.right * 0.24f + flatFwd * 0.16f);

            if (_lubidPrevLine != null)
            {
                const int segs = 12;
                _lubidPrevLine.positionCount = segs;
                for (int i = 0; i < segs; i++)
                {
                    float t = i / (float)(segs - 1);
                    Vector3 p = Vector3.Lerp(handOrigin, endChest, t);
                    // Subtle rope sag when empty, pulled razor-taut when locked onto an enemy bot!
                    float sag = _lubidPreviewHasBot ? 0.02f : 0.11f;
                    p.y -= Mathf.Sin(t * Mathf.PI) * sag;
                    _lubidPrevLine.SetPosition(i, p);
                }
            }

            if (_lubidPrevCatchRing != null)
            {
                Vector3 ringGnd = SnapToGroundNear(_lubidPreviewEndPos, transform.position.y);
                _lubidPrevCatchRing.transform.position = ringGnd + Vector3.up * 0.025f;
                float pulse = _lubidPreviewHasBot ? (1.16f + 0.12f * Mathf.Sin(Time.time * 12f)) : 1.0f;
                float baseXz = 0.62f / DomengVFXFactory.NATIVE_UNIT_RADIUS;
                _lubidPrevCatchRing.transform.localScale = new Vector3(baseXz * pulse, 1f, baseXz * pulse);
            }
        }

        private void CastLubidHook()
        {
            UpdateLubidPreview();
            Vector3 flatFwd = GetCameraFlatForward();
            transform.rotation = Quaternion.LookRotation(flatFwd, Vector3.up);

            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            HideAllPreviews();

            _lubidReadyAt = Time.time + lubidCooldown;
            _lubidLaunchDir = flatFwd;
            _lubidPhase = LubidPhase.Windup;
            _lubidTotalElapsed = 0f;
            _lubidPhaseElapsed = 0f;
            _lubidDistTraveled = 0f;
            _lubidCaughtBot = null;
            _hideSlingshotUntil = Time.time + lubidThrowAnimMinDur + 0.20f;

            // Keep coil in hand_l & hook in hand_r during brief windup before launch!
            if (_handCoilGo != null) _handCoilGo.SetActive(true);
            if (_handHookGo != null) _handHookGo.SetActive(true);

            DomengAudioSynth.PlayLubidThrow(_audio);
            StartFullBodyAnim("Lubid_ThrowPull");
        }

        private void TickLubidHook(float dt)
        {
            if (_lubidPhase == LubidPhase.None) return;

            _lubidTotalElapsed += dt;
            _lubidPhaseElapsed += dt;

            Vector3 handAnchor = GetLubidRopeHandAnchor();

            if (_lubidPhase == LubidPhase.Windup)
            {
                if (_lubidPhaseElapsed >= lubidWindupDelay)
                {
                    _lubidPhase = LubidPhase.FlyingOut;
                    _lubidPhaseElapsed = 0f;
                    _lubidDistTraveled = 0f;
                    _lubidHookPos = handAnchor + _lubidLaunchDir * 0.25f;

                    if (_handHookGo != null) _handHookGo.SetActive(false);
                    if (_liveHookHeadGo != null)
                    {
                        _liveHookHeadGo.SetActive(true);
                        _liveHookHeadGo.transform.position = _lubidHookPos;
                        _liveHookHeadGo.transform.rotation = Quaternion.LookRotation(_lubidLaunchDir, Vector3.up);
                    }
                    if (_liveRopeGo != null) _liveRopeGo.SetActive(true);
                    if (_liveCenterTieGo != null) _liveCenterTieGo.SetActive(true);
                }
                return;
            }

            if (_lubidPhase == LubidPhase.FlyingOut)
            {
                float step = lubidHookSpeed * dt;
                float rem = Mathf.Max(0f, lubidMaxRange - _lubidDistTraveled);
                if (step > rem) step = rem;

                Vector3 prevPos = _lubidHookPos;
                Vector3 nextPos = prevPos + _lubidLaunchDir * step;

                // 1. Check solid wall collision first so hook stops cleanly on walls
                float wallStep = step;
                bool hitWall = false;
                if (step > 0.001f &&
                    Physics.SphereCast(prevPos, 0.12f, _lubidLaunchDir, out RaycastHit wHit, step, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                    (wHit.collider == null || !wHit.collider.transform.IsChildOf(transform)))
                {
                    wallStep = Mathf.Max(0f, wHit.distance);
                    nextPos = prevPos + _lubidLaunchDir * wallStep;
                    hitWall = true;
                }

                // 2. Swept segment hit check against ALL active BlendTargetBots (zero tunneling at 30 m/s!)
                BlendTargetBot hitBot = FindBotAlongSegment(prevPos, nextPos, lubidHitRadius);
                if (hitBot != null)
                {
                    _lubidCaughtBot = hitBot;
                    _lubidCatchTime = Time.time;
                    _lubidMidPullDustSpawned = false;
                    _lubidHookPos = hitBot.transform.position + Vector3.up * 0.56f;
                    _lubidPhase = LubidPhase.ReelingBot;
                    _lubidPhaseElapsed = 0f;

                    // Compute wall-safe pull destination 1.45m directly in front of Domeng!
                    Vector3 pullDest = ComputeLubidPullDestination();
                    hitBot.TriggerHookPull(pullDest, lubidPullDuration);

                    DomengVFXFactory.SpawnLubidYankBurst(hitBot.transform.position);
                    DomengAudioSynth.PlayLubidYoinkCatch(_lubidHookPos);
                    PlaytestHitmarker.Trigger(DomengVFXFactory.ColLubidCrimson, false);
                    ShowToast("HILAHANG LUBID! ENEMY YANKED IN!", 2.2f);
                }
                else
                {
                    _lubidHookPos = nextPos;
                    _lubidDistTraveled += wallStep;

                    if (hitWall || _lubidDistTraveled >= lubidMaxRange - 0.02f)
                    {
                        _lubidPhase = LubidPhase.RetractingMiss;
                        _lubidPhaseElapsed = 0f;
                        _lubidRetractStartPos = _lubidHookPos;
                        DomengAudioSynth.PlayLubidMissRetract(_audio);
                    }
                }

                UpdateLiveTautRopeVisual(handAnchor, _lubidHookPos, taut: false);
                return;
            }

            if (_lubidPhase == LubidPhase.ReelingBot)
            {
                if (_lubidCaughtBot != null && _lubidCaughtBot.IsAlive)
                {
                    _lubidHookPos = _lubidCaughtBot.transform.position + Vector3.up * 0.54f;
                    // Mid-pull concrete heel-skid dust burst as hooked enemy drags across the street!
                    if (!_lubidMidPullDustSpawned && _lubidPhaseElapsed >= lubidPullDuration * 0.44f)
                    {
                        _lubidMidPullDustSpawned = true;
                        DomengVFXFactory.SpawnKabayoHopDustPuff(_lubidCaughtBot.transform.position, scale: 0.46f);
                    }
                }
                else
                {
                    _lubidHookPos = Vector3.Lerp(_lubidHookPos, handAnchor, Mathf.Clamp01(dt * 12f));
                }

                UpdateLiveTautRopeVisual(handAnchor, _lubidHookPos, taut: true);

                if (_lubidPhaseElapsed >= lubidPullDuration + 0.08f)
                {
                    HideLiveLubidRopeVisuals();
                    _lubidCaughtBot = null;
                    _lubidPhase = LubidPhase.Recover;
                    _lubidPhaseElapsed = 0f;
                }
                return;
            }

            if (_lubidPhase == LubidPhase.RetractingMiss)
            {
                const float retractDur = 0.24f;
                float u = Mathf.Clamp01(_lubidPhaseElapsed / retractDur);
                float ease = u * u * (3f - 2f * u);
                _lubidHookPos = Vector3.Lerp(_lubidRetractStartPos, handAnchor, ease);
                UpdateLiveTautRopeVisual(handAnchor, _lubidHookPos, taut: false);

                if (u >= 1f)
                {
                    HideLiveLubidRopeVisuals();
                    _lubidPhase = LubidPhase.Recover;
                    _lubidPhaseElapsed = 0f;
                }
                return;
            }

            if (_lubidPhase == LubidPhase.Recover)
            {
                // Finish Lubid_ThrowPull smoothly once minimum animation beats have completed
                if (_lubidTotalElapsed >= lubidThrowAnimMinDur || _lubidPhaseElapsed >= 0.34f)
                {
                    _lubidPhase = LubidPhase.None;
                    HideAllProps();
                    HideLiveLubidRopeVisuals();
                    TryCrossFade("Idle", 0.10f, 0);
                }
            }
        }

        private Vector3 GetLubidRopeHandAnchor()
        {
            if (_boneHandL != null && _boneHandR != null && _lubidPhase == LubidPhase.ReelingBot)
                return Vector3.Lerp(_boneHandL.position, _boneHandR.position, 0.50f);
            if (_boneHandR != null)
                return _boneHandR.position;
            return transform.position + Vector3.up * 0.58f + transform.forward * 0.26f;
        }

        private Vector3 ComputeLubidPullDestination()
        {
            Vector3 dir = _lubidLaunchDir;
            dir.y = 0f;
            if (dir.sqrMagnitude < 1e-4f) dir = transform.forward;
            dir.Normalize();

            float targetDist = lubidPullStopDist;
            Vector3 probeOrigin = transform.position + Vector3.up * 0.52f;
            if (Physics.SphereCast(probeOrigin, 0.28f, dir, out RaycastHit wHit, lubidPullStopDist + 0.15f, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                (wHit.collider == null || !wHit.collider.transform.IsChildOf(transform)))
            {
                targetDist = Mathf.Max(0.85f, wHit.distance - 0.18f);
            }

            Vector3 dest = transform.position + dir * targetDist;
            return SnapToGroundNear(dest, transform.position.y);
        }

        private void UpdateLiveTautRopeVisual(Vector3 handAnchor, Vector3 hookPos, bool taut)
        {
            Vector3 span = hookPos - handAnchor;
            float dist = span.magnitude;
            Vector3 fwd = dist > 1e-4f ? (span / dist) : _lubidLaunchDir;
            Vector3 right = Vector3.Cross(Vector3.up, fwd);
            if (right.sqrMagnitude < 1e-4f) right = Vector3.right;
            else right.Normalize();

            if (_liveHookHeadGo != null && _liveHookHeadGo.activeSelf)
            {
                _liveHookHeadGo.transform.position = hookPos;
                _liveHookHeadGo.transform.rotation = Quaternion.LookRotation(fwd, Vector3.up);
            }

            // Catch snap elastic shock-wave pulse (decays swiftly over 0.28s right after hook catches!)
            float sinceCatch = Time.time - _lubidCatchTime;
            float shockPulse = (taut && sinceCatch >= 0f && sinceCatch < 0.34f)
                ? Mathf.Exp(-sinceCatch * 9.0f)
                : 0f;

            // 16-Point Dynamic Catenary Whip LineRenderer:
            // - FlyingOut: traveling S-whip ripple propagating outward + natural gravity catenary sag!
            // - ReelingBot (taut): snaps razor-taut with traveling elastic snap shock-wave pulse & taut hemp vibration!
            // - RetractingMiss: brisk recoil slack catenary wave!
            if (_liveRopeLine != null)
            {
                _liveRopeLine.positionCount = LUBID_ROPE_PTS;
                bool isRetracting = !taut && _lubidPhase == LubidPhase.RetractingMiss;
                float distScale = Mathf.Clamp(dist / 8.0f, 0.25f, 1.35f);
                float catenarySag = taut
                    ? (0.014f * distScale)
                    : ((isRetracting ? 0.24f : 0.16f) * distScale);

                float whipAmp = taut
                    ? (0.010f + 0.095f * shockPulse)
                    : ((isRetracting ? 0.125f : 0.145f) * Mathf.Clamp(dist / 6.0f, 0.35f, 1.25f));
                float waveSpeed = taut ? 46f : (isRetracting ? -22f : 26f);

                // Subtle live hemp tension thickness flex on catch shock snap!
                float width = 0.044f + (taut ? (0.010f * shockPulse - 0.004f) : 0.0f);
                _liveRopeLine.startWidth = width;
                _liveRopeLine.endWidth = width;

                for (int i = 0; i < LUBID_ROPE_PTS; i++)
                {
                    float u = i / (float)(LUBID_ROPE_PTS - 1);
                    Vector3 p = Vector3.Lerp(handAnchor, hookPos, u);
                    float parabolic = 4f * u * (1f - u); // 0 at ends, 1.0 dead-center catenary!
                    float env = Mathf.Sin(u * Mathf.PI);

                    float lateralWave;
                    float vertRipple;
                    if (taut)
                    {
                        // Traveling elastic snap wave bouncing back from hooked target + high-freq taut string strum!
                        float snapWave = Mathf.Sin((1f - u) * Mathf.PI * 3.0f - sinceCatch * 34f) * shockPulse * 0.105f * env;
                        float strum = Mathf.Sin(u * Mathf.PI * 2.0f + Time.time * waveSpeed) * 0.011f * env;
                        lateralWave = snapWave + strum;
                        vertRipple  = Mathf.Cos((1f - u) * Mathf.PI * 2.5f - sinceCatch * 30f) * shockPulse * 0.055f * env;
                    }
                    else
                    {
                        // Outward-traveling lasso S-whip ripple!
                        float whipPhase = u * Mathf.PI * 3.2f - Time.time * waveSpeed;
                        lateralWave = Mathf.Sin(whipPhase) * whipAmp * env;
                        vertRipple  = Mathf.Cos(whipPhase * 0.85f) * (whipAmp * 0.42f) * env;
                    }

                    p += right * lateralWave + Vector3.up * (-catenarySag * parabolic + vertRipple);
                    _lubidRopePoints[i] = p;
                    _liveRopeLine.SetPosition(i, p);
                }

                if (_liveRopeMat != null)
                    _liveRopeMat.mainTextureScale = new Vector2(Mathf.Max(1f, dist * 3.2f), 1f);
            }

            // Iconic bright red Filipino Hilahang Lubid center cloth marker seated DEAD-CENTER on the 16-pt catenary!
            if (_liveCenterTieGo != null && _liveCenterTieGo.activeSelf)
            {
                int midA = (LUBID_ROPE_PTS / 2) - 1;
                int midB = LUBID_ROPE_PTS / 2;
                Vector3 midPos = Vector3.Lerp(_lubidRopePoints[midA], _lubidRopePoints[midB], 0.5f);
                Vector3 localTan = (_lubidRopePoints[midB] - _lubidRopePoints[midA]);
                if (localTan.sqrMagnitude < 1e-5f) localTan = fwd;
                else localTan.Normalize();

                // Ribbons stream opposite actual rope motion (backward while flying out, forward while yanking back!)
                Vector3 streamBack = taut ? fwd : -fwd;
                if (_liveCenterTieAnim != null)
                {
                    _liveCenterTieAnim.UpdateFlutter(midPos, localTan, streamBack, taut, shockPulse);
                }
                else
                {
                    _liveCenterTieGo.transform.position = midPos;
                    _liveCenterTieGo.transform.rotation = Quaternion.LookRotation(localTan, Vector3.up);
                }
            }
        }

        // =====================================================================
        // SKILL 2 [C]: KABAYO-KABAYUHAN (HOBBY HORSE CHARGE · 8m · 25 DMG + 4m KB!)
        // =====================================================================

        private void ToggleEquipKabayo()
        {
            if (_equippedSkill == EquippedSkill.Kabayo)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _kabayoReadyAt)
            {
                ShowToast($"HOBBY HORSE RECHARGING ({(_kabayoReadyAt - Time.time):0.0}s)!", 1.2f);
                return;
            }

            CancelEquip(false);
            _equippedSkill = EquippedSkill.Kabayo;
            _wasUpperBodyEquip = false;

            HideAllProps();
            HideAllPreviews();
            if (_mountedHorseGo != null)
            {
                _mountedHorseGo.SetActive(true);
                _mountedHorseGo.transform.localPosition = DomengVFXFactory.HORSE_MOUNT_OFFSET;
                _mountedHorseGo.transform.localRotation = Quaternion.identity;
                _mountedHorseGo.transform.localScale = Vector3.one;
                if (_horseBoneAnim != null)
                    _horseBoneAnim.SetHoldIdle(triggerMountBounce: true);
            }
            if (_kabayoPrevLeftRailGo != null) _kabayoPrevLeftRailGo.SetActive(true);
            if (_kabayoPrevRightRailGo != null) _kabayoPrevRightRailGo.SetActive(true);
            if (_kabayoPrevImpactRing != null) _kabayoPrevImpactRing.SetActive(true);

            DomengAudioSynth.PlayKabayoEquip(_audio);
            if (_anim != null && _anim.isActiveAndEnabled && _anim.layerCount > 1)
            {
                TryCrossFade("UpperEmpty", 0.04f, 1);
                _anim.SetLayerWeight(1, 0f);
            }
            TryCrossFade("Kabayo_Equip", 0.05f, 0);
            UpdateKabayoPreview();
        }

        private void UpdateKabayoPreview()
        {
            Vector3 flatFwd = GetCameraFlatForward();
            Vector3 right = Vector3.Cross(Vector3.up, flatFwd).normalized;
            Vector3 chestStart = transform.position + Vector3.up * 0.52f;
            float laneDist = kabayoChargeDistance;

            if (Physics.SphereCast(chestStart, 0.34f, flatFwd, out RaycastHit wHit, kabayoChargeDistance, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                (wHit.collider == null || !wHit.collider.transform.IsChildOf(transform)) &&
                Mathf.Abs(wHit.normal.y) < 0.62f)
            {
                laneDist = Mathf.Max(0.9f, wHit.distance - 0.15f);
            }

            // Stop preview ring cleanly on first enemy bot standing in the 8.0m charge path!
            BlendTargetBot hitBot = FindFirstBotAlongRay(chestStart, flatFwd, laneDist, kabayoHitRadius * 0.92f);
            if (hitBot != null)
            {
                Vector3 toBot = hitBot.transform.position - transform.position;
                toBot.y = 0f;
                laneDist = Mathf.Clamp(toBot.magnitude, 0.9f, laneDist);
            }

            const int samples = 10;
            const float halfLaneWidth = 0.44f;
            if (_kabayoPrevLeftRail != null && _kabayoPrevRightRail != null)
            {
                _kabayoPrevLeftRail.positionCount = samples;
                _kabayoPrevRightRail.positionCount = samples;
                float refY = transform.position.y;
                for (int i = 0; i < samples; i++)
                {
                    float u = i / (float)(samples - 1);
                    float d = Mathf.Lerp(0.45f, laneDist, u);
                    Vector3 mid = SnapToGroundNear(transform.position + flatFwd * d, refY);
                    refY = mid.y;
                    float y = mid.y + 0.055f;
                    _kabayoPrevLeftRail.SetPosition(i,  new Vector3(mid.x - right.x * halfLaneWidth, y, mid.z - right.z * halfLaneWidth));
                    _kabayoPrevRightRail.SetPosition(i, new Vector3(mid.x + right.x * halfLaneWidth, y, mid.z + right.z * halfLaneWidth));
                }
            }

            if (_kabayoPrevImpactRing != null)
            {
                Vector3 endGnd = SnapToGroundNear(transform.position + flatFwd * laneDist, transform.position.y);
                _kabayoPrevImpactRing.transform.position = endGnd + Vector3.up * 0.025f;
            }
        }

        private void StartKabayoCharge()
        {
            Vector3 flatFwd = GetCameraFlatForward();
            transform.rotation = Quaternion.LookRotation(flatFwd, Vector3.up);

            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            HideAllPreviews();

            _kabayoReadyAt = Time.time + kabayoCooldown;
            _kabayoChargeDir = flatFwd;
            _kabayoPhase = KabayoPhase.Charging;
            _kabayoPhaseElapsed = 0f;
            _kabayoChargeLoopTime = 0f;
            _kabayoChargeDistTraveled = 0f;
            _kabayoLastBoingCycle = -1;
            _kabayoHitBotOnCharge = false;
            _hideSlingshotUntil = Time.time + kabayoChargeDuration + kabayoSlamAnimDuration + 0.12f;

            if (_mountedHorseGo != null)
            {
                _mountedHorseGo.SetActive(true);
                _mountedHorseGo.transform.localPosition = DomengVFXFactory.HORSE_MOUNT_OFFSET;
                _mountedHorseGo.transform.localRotation = Quaternion.identity;
                _mountedHorseGo.transform.localScale = Vector3.one;
                if (_horseBoneAnim != null)
                    _horseBoneAnim.SetHoldIdle(triggerMountBounce: true);
            }

            // Immediate kickoff BOING-SQUEAK + hoof kickoff concrete dust puff!
            DomengAudioSynth.PlayKabayoHopBoing(transform.position + Vector3.up * 0.35f, pitchJitter: -0.04f);
            DomengVFXFactory.SpawnKabayoHopDustPuff(transform.position, scale: 0.44f);
            if (_horseBoneAnim != null)
                _horseBoneAnim.SetCharging(0.04f, 0f);
            StartFullBodyAnim("Kabayo_ChargeLoop");
        }

        private void TickKabayoCharge(float dt)
        {
            if (_kabayoPhase == KabayoPhase.None) return;

            _kabayoPhaseElapsed += dt;

            if (_kabayoPhase == KabayoPhase.Charging)
            {
                _kabayoChargeLoopTime += dt;

                // EXACT BLENDER CHARGE BOUNCE SYNC (Kabayo_ChargeLoop = 24f @ 30fps = 0.80s!)
                // u in [0.14, 0.78] -> y = 0.120 * sin(pi * (u - 0.14) / 0.64)^1.15
                float u = (_kabayoChargeLoopTime % kabayoChargeClipCycle) / kabayoChargeClipCycle;
                float hopY = 0f;
                float airPitch = 0f;
                if (u >= 0.14f && u <= 0.78f)
                {
                    float s = Mathf.Sin(Mathf.PI * (u - 0.14f) / 0.64f);
                    hopY = 0.120f * Mathf.Pow(Mathf.Max(0f, s), 1.15f);
                    airPitch = Mathf.Lerp(-8f, 7f, (u - 0.14f) / 0.64f);
                }

                // Trigger cheerful rubber "BOING-SQUEAK!" + concrete hoof-bounce dust puff on every bounce takeoff cycle!
                int cycle = Mathf.FloorToInt(_kabayoChargeLoopTime / kabayoChargeClipCycle);
                if (u >= 0.14f && cycle > _kabayoLastBoingCycle)
                {
                    _kabayoLastBoingCycle = cycle;
                    if (cycle > 0)
                    {
                        DomengAudioSynth.PlayKabayoHopBoing(transform.position + Vector3.up * 0.35f, pitchJitter: 0.06f);
                        DomengVFXFactory.SpawnKabayoHopDustPuff(transform.position, scale: 0.40f);
                    }
                }

                if (_mountedHorseGo != null)
                {
                    // Exact hopY elevation stays millimeter-locked to Domeng's Blender Kabayo_ChargeLoop;
                    // REAL 10-bone skeleton (DomengPlayhorseBoneAnim) drives vinyl belly squash/stretch,
                    // galloping front-leg tuck / hind-leg kick, floppy aerodynamic ears & wagging tail!
                    _mountedHorseGo.transform.localPosition = DomengVFXFactory.HORSE_MOUNT_OFFSET + Vector3.up * hopY;
                    _mountedHorseGo.transform.localRotation = Quaternion.Euler(airPitch * 0.35f, 0f, 0f);
                    _mountedHorseGo.transform.localScale = Vector3.one;
                    if (_horseBoneAnim != null)
                        _horseBoneAnim.SetCharging(u, hopY);
                }

                // Smooth grounded forward surge (8.0m over 0.68s ~ 11.76 m/s) with wall safety!
                float speed = kabayoChargeDistance / Mathf.Max(0.15f, kabayoChargeDuration);
                float stepDist = speed * dt;
                float remDist = Mathf.Max(0f, kabayoChargeDistance - _kabayoChargeDistTraveled);
                if (stepDist > remDist) stepDist = remDist;

                bool hitWall = false;
                Vector3 probeOrigin = transform.position + Vector3.up * 0.52f;
                if (stepDist > 0.001f &&
                    Physics.SphereCast(probeOrigin, 0.32f, _kabayoChargeDir, out RaycastHit wHit, stepDist + 0.10f, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                    (wHit.collider == null || !wHit.collider.transform.IsChildOf(transform)) &&
                    Mathf.Abs(wHit.normal.y) < 0.62f)
                {
                    stepDist = Mathf.Max(0f, wHit.distance - 0.10f);
                    hitWall = true;
                }

                if (_cc != null && _cc.enabled)
                {
                    Vector3 moveDelta = _kabayoChargeDir * stepDist + Vector3.down * (18f * dt);
                    _cc.Move(moveDelta);
                }
                else
                {
                    transform.position += _kabayoChargeDir * stepDist;
                }
                _kabayoChargeDistTraveled += stepDist;

                // Check FIRST active BlendTargetBot within 1.25m along the bouncy charge!
                BlendTargetBot hitBot = FindClosestBotNear(transform.position + _kabayoChargeDir * 0.35f, kabayoHitRadius);
                if (hitBot != null)
                {
                    EnterKabayoSlamImpact(hitBot);
                    return;
                }

                if (hitWall || _kabayoChargeDistTraveled >= kabayoChargeDistance - 0.04f || _kabayoPhaseElapsed >= kabayoChargeDuration + 0.06f)
                {
                    EnterKabayoSlamImpact(null);
                }
                return;
            }

            if (_kabayoPhase == KabayoPhase.SlamImpact)
            {
                // Playful real 10-bone rubber front-compression rebound squish -> crisp dismount puff-despawn (f15..f22)!
                if (_mountedHorseGo != null && _mountedHorseGo.activeSelf)
                {
                    if (_kabayoPhaseElapsed < 0.44f)
                    {
                        float rU = _kabayoPhaseElapsed / 0.44f;
                        float pitchKick = Mathf.Sin(rU * Mathf.PI * 2f) * Mathf.Exp(-rU * 2.8f) * 6f;
                        _mountedHorseGo.transform.localPosition = DomengVFXFactory.HORSE_MOUNT_OFFSET;
                        _mountedHorseGo.transform.localRotation = Quaternion.Euler(pitchKick, 0f, 0f);
                        _mountedHorseGo.transform.localScale = Vector3.one;
                        if (_horseBoneAnim != null)
                            _horseBoneAnim.SetSlamImpact(_kabayoPhaseElapsed, _kabayoHitBotOnCharge);
                    }
                    else
                    {
                        float dU = Mathf.Clamp01((_kabayoPhaseElapsed - 0.44f) / 0.24f);
                        float s = 1f - dU * dU;
                        _mountedHorseGo.transform.localScale = Vector3.one * Mathf.Max(0.01f, s);
                        if (dU >= 1f)
                            _mountedHorseGo.SetActive(false);
                    }
                }

                if (_kabayoPhaseElapsed >= kabayoSlamAnimDuration)
                {
                    _kabayoPhase = KabayoPhase.None;
                    HideAllProps();
                    TryCrossFade("Idle", 0.10f, 0);
                }
            }
        }

        private void EnterKabayoSlamImpact(BlendTargetBot hitBot)
        {
            _kabayoPhase = KabayoPhase.SlamImpact;
            _kabayoPhaseElapsed = 0f;
            _kabayoHitBotOnCharge = hitBot != null;

            StartFullBodyAnim("Kabayo_SlamImpact");

            if (hitBot != null)
            {
                Vector3 impactPos = Vector3.Lerp(transform.position, hitBot.transform.position, 0.55f);
                DomengVFXFactory.SpawnKabayoSlamBurst(impactPos);
                DomengAudioSynth.PlayKabayoSlamImpact(impactPos + Vector3.up * 0.45f);
                hitBot.TriggerKabayoSlam(_kabayoChargeDir, kabayoKnockbackMeters, kabayoSlamDamage);
                PlaytestHitmarker.Trigger(DomengVFXFactory.ColHorseCherryRed, !hitBot.IsAlive);
                ShowToast("KABAYO SLAM! 25 DMG + KNOCKBACK!", 2.4f);
            }
            else
            {
                DomengVFXFactory.SpawnKabayoSlamBurst(transform.position + _kabayoChargeDir * 0.45f);
                DomengAudioSynth.PlayKabayoHopBoing(transform.position + Vector3.up * 0.35f, pitchJitter: -0.10f);
            }
        }

        // =====================================================================
        // ULTIMATE [X]: POWDER PUFF (BABY POWDER · 8.0m · 12.0s · 5 DMG/SEC!)
        // =====================================================================

        private void ToggleOrCastPulbosUlt()
        {
            // Pressing [X] while Powder Puff is already equipped immediately confirms & casts Ult!
            if (_equippedSkill == EquippedSkill.Pulbos)
            {
                CastPulbosUltimate();
                return;
            }
            if (Time.time < _pulbosReadyAt)
            {
                ShowToast($"POWDER PUFF ULT RECHARGING ({(_pulbosReadyAt - Time.time):0.0}s)!", 1.2f);
                return;
            }

            CancelEquip(false);
            _equippedSkill = EquippedSkill.Pulbos;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            HideAllProps();
            HideAllPreviews();
            if (_handBottleGo != null) _handBottleGo.SetActive(true);
            if (_pulbosPrevRing != null) _pulbosPrevRing.SetActive(true);

            DomengAudioSynth.PlayPulbosEquip(_audio);
            TryCrossFade("Pulbos_Equip", 0.05f, 0);
            TryCrossFade("Pulbos_Equip", 0.05f, 1);
            UpdatePulbosPreview();
        }

        private void UpdatePulbosPreview()
        {
            if (_pulbosPrevRing == null) return;
            Vector3 gnd = SnapToGroundNear(transform.position, transform.position.y);
            _pulbosPrevRing.transform.position = gnd + Vector3.up * 0.025f;
        }

        private void CastPulbosUltimate()
        {
            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            HideAllPreviews();

            _pulbosReadyAt = Time.time + pulbosCooldown;
            _pulbosCastActive = true;
            _pulbosCastElapsed = 0f;
            _pulbosUltErupted = false;
            _pulbosShakesPlayed = 0;
            _hideSlingshotUntil = Time.time + pulbosUltAnimDuration + 0.14f;

            if (_handBottleGo != null)
            {
                _handBottleGo.SetActive(true);
                StopNozzleSprayIfActive();
                _activeNozzleSpray = DomengVFXFactory.SpawnPulbosNozzleSprayCone(_handBottleGo.transform);
            }
            StartFullBodyAnim("Pulbos_UltShakeCast");
        }

        private void TickPulbosUltCast(float dt)
        {
            if (!_pulbosCastActive) return;

            _pulbosCastElapsed += dt;

            // 4 rhythmic overhead plastic bottle "SHAKA-SHAKA-SHAKA-POOF!" beats emitting directional talcum spray cones
            // directly out of the scalloped blue sifter cap nozzle of SM_Prop_DomengPulbosBottle!
            float[] shakeBeats = { 0.26f, 0.42f, 0.58f, 0.74f };
            if (_pulbosShakesPlayed < shakeBeats.Length && _pulbosCastElapsed >= shakeBeats[_pulbosShakesPlayed])
            {
                Vector3 nozzlePos;
                Vector3 nozzleDir;
                if (_handBottleGo != null)
                {
                    nozzlePos = _handBottleGo.transform.TransformPoint(new Vector3(0f, 0.268f, 0f));
                    nozzleDir = _handBottleGo.transform.up;
                }
                else
                {
                    nozzlePos = transform.position + Vector3.up * 1.24f;
                    nozzleDir = Vector3.up;
                }
                DomengAudioSynth.PlayPulbosShake(nozzlePos, _pulbosShakesPlayed);
                DomengVFXFactory.SpawnPulbosShakePuff(nozzlePos, nozzleDir);
                if (_activeNozzleSpray != null)
                    _activeNozzleSpray.PulseBeat(26);
                _pulbosShakesPlayed++;
            }

            // Stop continuous sifter nozzle cone as Domeng lowers bottle into proud belly-chuckle (~0.92s)
            if (_activeNozzleSpray != null && _pulbosCastElapsed >= 0.92f)
                StopNozzleSprayIfActive();

            // Peak overhead shake eruption -> massive 8.0m radius (16m wide), 12.0s billowing PulboToonSmokeURP dome!
            if (!_pulbosUltErupted && _pulbosCastElapsed >= pulbosUltEruptDelay)
            {
                _pulbosUltErupted = true;
                if (_activePulbosPit != null && _activePulbosPit.IsActive)
                    _activePulbosPit.ForceDissipateEarly();

                Vector3 pitCenter = SnapToGroundNear(transform.position, transform.position.y);
                _activePulbosPit = DomengVFXFactory.SpawnPulbosPowderPuffUltimate(
                    pitCenter, pulbosCloudRadius, pulbosCloudDuration, pulbosCloudDps);
                DomengAudioSynth.PlayPulbosBillowUlt(pitCenter + Vector3.up * 1.4f);
                ShowToast("POWDER PUFF ULT! 8m PULBOS CLOUD (12s · 5 DPS)!", 2.8f);
            }

            if (_pulbosCastElapsed >= pulbosUltAnimDuration)
            {
                _pulbosCastActive = false;
                StopNozzleSprayIfActive();
                HideAllProps();
                TryCrossFade("Idle", 0.10f, 0);
            }
        }

        // =====================================================================
        // FRAME UPDATE & HAND-LOCKED PROP ANCHORING
        // =====================================================================

        private void Update()
        {
            float dt = Time.deltaTime;

            // Movement-aware standing <-> moving Layer 0/1 handoff for Lubid & Pulbos (Kabayo stays seated on Layer 0!)
            if (_equippedSkill != EquippedSkill.None && !IsFullBodyActionLocked)
            {
                if (_equippedSkill == EquippedSkill.Lubid || _equippedSkill == EquippedSkill.Pulbos)
                {
                    bool nowUpper = IsMovingOrAirOrCrouch();
                    if (_wasUpperBodyEquip && !nowUpper)
                    {
                        if (_equippedSkill == EquippedSkill.Lubid)
                            TryCrossFade("Lubid_HoldLoop", 0.08f, 0);
                        else if (_equippedSkill == EquippedSkill.Pulbos)
                            TryCrossFade("Pulbos_Equip", 0.08f, 0, fixedTimeOffset: 0.62f);
                    }
                    _wasUpperBodyEquip = nowUpper;
                }

                if (_equippedSkill == EquippedSkill.Lubid)
                    UpdateLubidPreview();
                else if (_equippedSkill == EquippedSkill.Kabayo)
                    UpdateKabayoPreview();
                else if (_equippedSkill == EquippedSkill.Pulbos)
                    UpdatePulbosPreview();
            }

            TickLubidHook(dt);
            TickKabayoCharge(dt);
            TickPulbosUltCast(dt);

            // Tactile FOV surge during Hobby Horse Charge & Ult cast!
            float wantFov = _kabayoPhase == KabayoPhase.Charging ? 7.5f
                          : (_kabayoPhase == KabayoPhase.SlamImpact ? 2.5f
                          : (_lubidPhase == LubidPhase.ReelingBot ? 3.5f
                          : (_pulbosCastActive ? 4.2f : 0f)));
            _fovOffset = Mathf.Lerp(_fovOffset, wantFov, Mathf.Clamp01(dt * 9f));

            // Contextual Desktop + Mobile tactical prompt banner
            if (_kabayoPhase == KabayoPhase.Charging)
            {
                ActivePromptBanner = "KABAYO-KABAYUHAN! BOUNCING CHARGE (25 DMG + 4m KNOCKBACK)!";
            }
            else if (_pulbosCastActive)
            {
                ActivePromptBanner = "POWDER PUFF ULT! SHAKA-SHAKA 8m BABY POWDER CLOUD!";
            }
            else if (_equippedSkill == EquippedSkill.Lubid)
            {
                ActivePromptBanner = _lubidPreviewHasBot
                    ? "HILAHANG LUBID (TARGET LOCKED!) · [LMB] HOOK & YANK!  ·  [RMB] CANCEL"
                    : "HILAHANG LUBID (15m TUG-OF-WAR HOOK) · [LMB] HOOK!  ·  [RMB] CANCEL";
            }
            else if (_equippedSkill == EquippedSkill.Kabayo)
            {
                ActivePromptBanner = "KABAYO-KABAYUHAN (8m CHARGE · 25 DMG + 4m KNOCKBACK) · [LMB] CHARGE!  ·  [RMB] CANCEL";
            }
            else if (_equippedSkill == EquippedSkill.Pulbos)
            {
                ActivePromptBanner = "POWDER PUFF ULT (8m RADIUS · 12s · VISION BLOCK · 5 DPS) · [LMB / X] POOF ULT!  ·  [RMB] CANCEL";
            }
            else
            {
                ActivePromptBanner = "";
            }
        }

        private void LateUpdate()
        {
            if (_handCoilGo != null && _handCoilGo.activeSelf)
                AnchorLubidCoilToLeftHand();
            if (_handHookGo != null && _handHookGo.activeSelf)
                AnchorLubidHookToRightHand();
            if (_handBottleGo != null && _handBottleGo.activeSelf)
                AnchorPulbosBottleToHands();
        }

        private void AnchorLubidCoilToLeftHand()
        {
            if (_boneHandL != null)
            {
                Vector3 handFwd = _boneHandL.up.sqrMagnitude > 1e-4f ? _boneHandL.up.normalized : transform.forward;
                _handCoilGo.transform.position = _boneHandL.position + handFwd * 0.045f - Vector3.up * 0.035f;
                _handCoilGo.transform.rotation = _boneHandL.rotation * Quaternion.Euler(82f, 0f, 12f);
            }
            else
            {
                _handCoilGo.transform.position = transform.position + Vector3.up * 0.56f - transform.right * 0.24f + transform.forward * 0.14f;
                _handCoilGo.transform.rotation = transform.rotation * Quaternion.Euler(75f, 0f, 0f);
            }
        }

        private void AnchorLubidHookToRightHand()
        {
            if (_boneHandR != null)
            {
                Vector3 handFwd = _boneHandR.up.sqrMagnitude > 1e-4f ? _boneHandR.up.normalized : transform.forward;
                _handHookGo.transform.position = _boneHandR.position + handFwd * 0.055f;
                _handHookGo.transform.rotation = _boneHandR.rotation * Quaternion.Euler(0f, Time.time * 240f, 18f);
            }
            else
            {
                _handHookGo.transform.position = transform.position + Vector3.up * 0.64f + transform.right * 0.24f + transform.forward * 0.18f;
                _handHookGo.transform.rotation = transform.rotation;
            }
        }

        private void AnchorPulbosBottleToHands()
        {
            if (_boneHandL != null && _boneHandR != null)
            {
                Vector3 mid = Vector3.Lerp(_boneHandL.position, _boneHandR.position, 0.50f);
                // Bottle mesh is grounded at Z=0 (height 0.265m -> center around y=0.13m), offset down by half height!
                Vector3 lToR = _boneHandR.position - _boneHandL.position;
                Vector3 bottleUp = Vector3.up;
                if (_pulbosCastActive && _pulbosCastElapsed > 0.20f && _pulbosCastElapsed < 0.94f && lToR.sqrMagnitude > 0.002f)
                {
                    // Tilt bottle axis dynamically with vigorous overhead shake beats so scalloped blue sifter cap visibly sprays!
                    Vector3 side = lToR.normalized;
                    bottleUp = Vector3.Cross(side, transform.forward).normalized;
                    if (bottleUp.y < 0f) bottleUp = -bottleUp;
                    float shakeT = Mathf.Clamp01((_pulbosCastElapsed - 0.20f) / 0.74f);
                    float sway = Mathf.Sin(shakeT * Mathf.PI * 6.5f);
                    float env = Mathf.Sin(shakeT * Mathf.PI);
                    bottleUp = (bottleUp + transform.right * (sway * 0.52f * env) + transform.forward * (0.28f * env)).normalized;
                }
                Quaternion rot = Quaternion.LookRotation(Vector3.ProjectOnPlane(transform.forward, bottleUp).sqrMagnitude > 1e-4f
                    ? Vector3.ProjectOnPlane(transform.forward, bottleUp).normalized
                    : transform.forward, bottleUp);
                _handBottleGo.transform.rotation = rot;
                _handBottleGo.transform.position = mid - bottleUp * 0.125f + transform.forward * 0.025f;
            }
            else if (_boneHandR != null)
            {
                _handBottleGo.transform.position = _boneHandR.position - Vector3.up * 0.10f;
                _handBottleGo.transform.rotation = transform.rotation;
            }
            else
            {
                _handBottleGo.transform.position = transform.position + Vector3.up * 0.56f + transform.forward * 0.26f;
                _handBottleGo.transform.rotation = transform.rotation;
            }
        }

        // =====================================================================
        // HELPERS (UNITY 6.6 CLEAN — ZERO DEPRECATED API WARNINGS!)
        // =====================================================================

        private void StartFullBodyAnim(string stateName)
        {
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

        private BlendTargetBot FindFirstBotAlongRay(Vector3 origin, Vector3 flatFwd, float maxDist, float radius)
        {
            DomengVFXFactory.CollectActiveBots(_botQueryBuf);
            float bestAlong = maxDist + 0.01f;
            BlendTargetBot best = null;
            float rSq = radius * radius;

            for (int i = 0; i < _botQueryBuf.Count; i++)
            {
                var bot = _botQueryBuf[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;

                Vector3 bPos = bot.transform.position + Vector3.up * 0.55f;
                if (Mathf.Abs(bPos.y - origin.y) > 2.2f) continue;

                Vector3 rel = bPos - origin;
                rel.y = 0f;
                float along = Vector3.Dot(rel, flatFwd);
                if (along < 0.25f || along > maxDist) continue;

                Vector3 perp = rel - flatFwd * along;
                if (perp.sqrMagnitude <= rSq && along < bestAlong)
                {
                    bestAlong = along;
                    best = bot;
                }
            }
            return best;
        }

        private BlendTargetBot FindBotAlongSegment(Vector3 p0, Vector3 p1, float radius)
        {
            DomengVFXFactory.CollectActiveBots(_botQueryBuf);
            Vector3 seg = p1 - p0;
            float segLenSq = seg.sqrMagnitude;
            float bestT = 2f;
            BlendTargetBot best = null;
            float rSq = radius * radius;

            for (int i = 0; i < _botQueryBuf.Count; i++)
            {
                var bot = _botQueryBuf[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;

                Vector3 bCenter = bot.transform.position + Vector3.up * 0.56f;
                if (Mathf.Abs(bCenter.y - p0.y) > 2.2f) continue;

                float t = segLenSq > 1e-6f ? Mathf.Clamp01(Vector3.Dot(bCenter - p0, seg) / segLenSq) : 0f;
                Vector3 closest = p0 + seg * t;
                Vector3 diff = bCenter - closest;
                diff.y = 0f;
                if (diff.sqrMagnitude <= rSq && t < bestT)
                {
                    bestT = t;
                    best = bot;
                }
            }
            return best;
        }

        private BlendTargetBot FindClosestBotNear(Vector3 pos, float radius)
        {
            DomengVFXFactory.CollectActiveBots(_botQueryBuf);
            float bestSq = radius * radius;
            BlendTargetBot best = null;

            for (int i = 0; i < _botQueryBuf.Count; i++)
            {
                var bot = _botQueryBuf[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;
                Vector3 delta = bot.transform.position - pos;
                if (Mathf.Abs(delta.y) > 1.8f) continue;
                float dSq = delta.x * delta.x + delta.z * delta.z;
                if (dSq <= bestSq)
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

        private Vector3 SnapToGroundNear(Vector3 p, float refY)
        {
            Vector3 probe = new Vector3(p.x, refY + 1.65f, p.z);
            if (Physics.Raycast(probe, Vector3.down, out RaycastHit hit, 5.5f, WallOnlyMask, QueryTriggerInteraction.Ignore))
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
