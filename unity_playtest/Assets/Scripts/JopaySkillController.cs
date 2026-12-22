using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Kalyeah.Playtest
{
    /// <summary>
    /// Complete 1:1 Blender-Faithful 3-Skill Controller for Hero #2: C04_Jopay (Defender — Sili-Tubig)!
    /// Implements IYoungstarSkillController for seamless integration with BlendYoungstarTPSController,
    /// PlaytestSceneHUD, MobileTouchControls, and BlendTargetBot:
    /// - Skill 1 [Z]: Water Rescue — 3.0s kneel channel with SM_Prop_Tabo + RescueRipplePool, revives fallen teammate
    ///                with 30 HP & no armor (triggers shared Target_Sili_ReviveRise; spawns solo Fallen Practice Buddy
    ///                1.8m ahead when none is nearby; cleanly interruptible by [RMB]/[Z]/Mobile CANCEL or damage!).
    /// - Skill 2 [C]: Water Splash — Equips SM_Prop_Tabo w/ live 5.0m aqua preview ring; [LMB]/[C]/SPLASH! casts 360-deg
    ///                WaterSplash_Cast + WaterSplashBurst (5.0m), cleanses slows/stuns/debuffs on Jopay + allies/bots
    ///                within 5.0m, and grants 2.5s "COOL TUBIG!" CleanseAura + +15% MoveSpeedMultiplier!
    /// - Skill 3 [X]: Pepper Tag — Equips fiery SM_Prop_SiliLabuyo w/ live 2.8m coral touch-range preview ring;
    ///                [LMB]/TAG! executes brisk 1.35m wall-safe PepperTag_LungeTag, freezing first enemy bot in 2.85m
    ///                forward cone for 1.5s (shared Target_Sili_Frozen + SiliTagBurst + FreezeLockRing + wall reveal!).
    /// </summary>
    public class JopaySkillController : MonoBehaviour, IYoungstarSkillController
    {
        [Header("Core References (Auto-Wired by SceneBuilder)")]
        public BlendYoungstarTPSController tps;
        public LayerMask environmentMask = (1 << 8) | (1 << 10) | (1 << 11);

        [Header("Skill 1 [Z] — Water Rescue")]
        public float rescueCooldown = 10.0f;
        public float rescueInterruptCooldown = 1.5f;
        public float rescueSearchRange = 5.0f;
        public float rescueKneelStartDur = 0.62f;
        public float rescueChannelDuration = 3.0f;
        public float rescueFinishRiseDur = 0.78f;
        public float rescueReviveHpFraction = 0.30f; // 30 HP & no armor!

        [Header("Skill 2 [C] — Water Splash")]
        public float waterSplashCooldown = 7.0f;
        public float waterSplashRadius = 5.0f;
        public float waterSplashCastDur = 0.90f;
        public float waterSplashTriggerDelay = 0.22f;
        public float coolTubigDuration = 2.5f;
        public float coolTubigSpeedMultiplier = 1.15f;

        [Header("Skill 3 [X] — Pepper Tag")]
        public float pepperTagCooldown = 8.0f;
        public float pepperTagRange = 2.85f;
        public float pepperLungeDistance = 1.35f;
        public float pepperLungeMoveDur = 0.30f;
        public float pepperLungeTotalDur = 0.78f;
        public float pepperFreezeDuration = 1.5f;

        private enum EquippedSkill { None, WaterSplash, PepperTag }
        private enum RescuePhase { None, KneelStart, Channel, FinishRise }

        // =====================================================================
        // IYoungstarSkillController INTERFACE PROPERTIES
        // =====================================================================
        public bool IsSkillEquipped => _equippedSkill != EquippedSkill.None;

        public bool IsFullBodyActionLocked =>
            _rescuePhase != RescuePhase.None ||
            _lungeActive;

        public bool WantsUpperBodySkillLayer =>
            !IsFullBodyActionLocked &&
            (_equippedSkill != EquippedSkill.None || _splashCastTimer > 0f) &&
            IsMovingOrAirOrCrouch();

        public bool ShouldHideSlingshot =>
            _equippedSkill != EquippedSkill.None ||
            _rescuePhase != RescuePhase.None ||
            _splashCastTimer > 0f ||
            _lungeActive ||
            Time.time < _hideSlingshotUntil;

        public bool SuppressesGravityAndCC => _lungeActive;

        public float MoveSpeedMultiplier => Time.time < _coolTubigBuffUntil ? coolTubigSpeedMultiplier : 1.0f;
        public float JumpHeightMultiplier => 1.0f;
        public string ActivePromptBanner { get; private set; } = "";

        public bool IsWaterRescueChanneling =>
            _rescuePhase == RescuePhase.KneelStart || _rescuePhase == RescuePhase.Channel;

        // Cached rig, animator & audio
        private Animator _anim;
        private CharacterController _cc;
        private Transform _modelRoot;
        private Transform _boneHandR;
        private AudioSource _audio;

        // Persistent hero props, live prop animators & grounded range preview rings
        private GameObject _taboGo;
        private JopayTaboLiveAnim _taboLiveAnim;
        private GameObject _siliGo;
        private JopaySiliLiveAnim _siliLiveAnim;
        private GameObject _splashPreviewRing;
        private GameObject _pepperPreviewRing;
        private JopayPreviewRingHandle _pepperPreviewHandle;
        private GameObject _pepperLockRing;

        // Shared equip state
        private EquippedSkill _equippedSkill = EquippedSkill.None;
        private bool _wasUpperBodyEquip;
        private float _equipEnteredAt;
        private float _hideSlingshotUntil;

        // Skill 1 — Water Rescue state
        private float _rescueReadyAt;
        private RescuePhase _rescuePhase = RescuePhase.None;
        private float _rescuePhaseTimer;
        private float _rescueChannelElapsed;
        private float _nextPourAudioAt;
        private BlendTargetBot _rescueTarget;
        private GameObject _activeRescuePool;
        private JopayRescuePoolHandle _activeRescuePoolHandle;
        private int _practiceAllyIdx;
        private static readonly YoungstarHeroId[] PRACTICE_ALLIES =
        {
            YoungstarHeroId.C03_Inggo,
            YoungstarHeroId.C01_Narda,
            YoungstarHeroId.C02_Jumong,
            YoungstarHeroId.C08_Karding,
        };

        // Skill 2 — Water Splash state
        private float _splashReadyAt;
        private float _splashCastTimer;
        private float _splashCastElapsed;
        private bool _splashBurstPending;
        private bool _splashCastStartedUpper;
        private float _coolTubigBuffUntil;

        // Skill 3 — Pepper Tag state
        private float _pepperReadyAt;
        private BlendTargetBot _pepperPreviewLockedBot;
        private bool _lungeActive;
        private float _lungeElapsed;
        private float _lungePrevProg;
        private float _lungeSafeDist;
        private Vector3 _lungeStartPos;
        private Vector3 _lungeDirWorld;
        private bool _lungeHitLanded;
        private bool _lungeWhiffBurstSpawned;

        // Smooth camera FOV breath
        private float _fovOffset;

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
                _audio.volume = 0.86f;
            }
        }

        private void Start()
        {
            JopayVFXFactory.EnsureLoaded();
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
            if (_taboGo != null) Destroy(_taboGo);
            if (_siliGo != null) Destroy(_siliGo);
            if (_splashPreviewRing != null) Destroy(_splashPreviewRing);
            if (_pepperPreviewRing != null) Destroy(_pepperPreviewRing);
            if (_pepperLockRing != null) Destroy(_pepperLockRing);
        }

        private void CacheRig()
        {
            _modelRoot = transform.Find("Model");
            _anim = _modelRoot != null ? _modelRoot.GetComponent<Animator>() : GetComponentInChildren<Animator>(true);
            if (_modelRoot == null) return;
            foreach (var tr in _modelRoot.GetComponentsInChildren<Transform>(true))
            {
                if (tr.name == "hand_r")
                {
                    _boneHandR = tr;
                    break;
                }
            }
        }

        private void BuildPersistentPropsAndPreviews()
        {
            // 1. Hero Props: Authentic Filipino aqua Tabo (+ live slosh water & spout pour arc) + Sili Labuyo (+ live stem wiggle!)
            _taboGo = JopayVFXFactory.SpawnTabo(transform);
            _taboLiveAnim = _taboGo.GetComponent<JopayTaboLiveAnim>();
            _taboGo.SetActive(false);

            _siliGo = JopayVFXFactory.SpawnSiliLabuyo(transform);
            _siliLiveAnim = _siliGo.GetComponent<JopaySiliLiveAnim>();
            _siliGo.SetActive(false);

            // 2. Skill 2 Water Splash live 5.0m aqua ground preview ring
            _splashPreviewRing = JopayVFXFactory.SpawnRangePreviewRing(
                null, waterSplashRadius, JopayVFXFactory.ColSeafoamPearl, JopayVFXFactory.ColTaboAqua);
            _splashPreviewRing.name = "FX_Jopay_WaterSplashPreview_5m";
            _splashPreviewRing.SetActive(false);

            // 3. Skill 3 Pepper Tag live 2.8m coral touch-range preview zone ahead of Jopay + enemy lock ring
            _pepperPreviewRing = JopayVFXFactory.SpawnRangePreviewRing(
                null, 1.45f, JopayVFXFactory.ColSpiceMarigold, JopayVFXFactory.ColSpiceCoral);
            _pepperPreviewRing.name = "FX_Jopay_PepperTagPreview_2m8";
            _pepperPreviewHandle = _pepperPreviewRing.GetComponent<JopayPreviewRingHandle>();
            _pepperPreviewRing.SetActive(false);

            _pepperLockRing = JopayVFXFactory.SpawnRangePreviewRing(
                null, 0.78f, JopayVFXFactory.ColChalkCream, JopayVFXFactory.ColSpiceCrimson);
            _pepperLockRing.name = "FX_Jopay_PepperTagTargetLock";
            var lockH = _pepperLockRing.GetComponent<JopayPreviewRingHandle>();
            if (lockH != null)
                lockH.SetColors(JopayVFXFactory.ColSpiceCoral, JopayVFXFactory.ColSpiceCrimson, hotLock: true);
            _pepperLockRing.SetActive(false);
        }

        public void ForceResetAllSkills()
        {
            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            _rescuePhase = RescuePhase.None;
            _rescueTarget = null;
            _splashCastTimer = 0f;
            _splashBurstPending = false;
            _lungeActive = false;
            _pepperPreviewLockedBot = null;
            _fovOffset = 0f;
            ActivePromptBanner = "";

            if (_activeRescuePool != null)
            {
                Destroy(_activeRescuePool);
                _activeRescuePool = null;
                _activeRescuePoolHandle = null;
            }
            if (_taboGo != null) _taboGo.SetActive(false);
            if (_siliGo != null) _siliGo.SetActive(false);
            if (_splashPreviewRing != null) _splashPreviewRing.SetActive(false);
            if (_pepperPreviewRing != null) _pepperPreviewRing.SetActive(false);
            if (_pepperLockRing != null) _pepperLockRing.SetActive(false);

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

        // =====================================================================
        // IYoungstarSkillController INPUT ENTRY POINTS
        // =====================================================================

        public void TriggerSkillSlot(int slot)
        {
            if (slot == 1) TryTriggerOrCancelWaterRescue();
            else if (slot == 2) TryTriggerOrCastWaterSplash();
            else if (slot == 3) ToggleEquipPepperTag();
        }

        public void FireEquippedSkillPrimary()
        {
            if (IsFullBodyActionLocked) return;
            if (_equippedSkill == EquippedSkill.WaterSplash)
                CastWaterSplash();
            else if (_equippedSkill == EquippedSkill.PepperTag)
                CastPepperTag();
        }

        public void FireEquippedSkillSecondary()
        {
            if (IsWaterRescueChanneling)
            {
                CancelWaterRescue(playReturnIdle: true, interruptedByDamage: false);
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
            _pepperPreviewLockedBot = null;

            if (_splashCastTimer <= 0f && _rescuePhase == RescuePhase.None && _taboGo != null)
                _taboGo.SetActive(false);
            if (!_lungeActive && _siliGo != null)
                _siliGo.SetActive(false);
            if (_splashPreviewRing != null) _splashPreviewRing.SetActive(false);
            if (_pepperPreviewRing != null) _pepperPreviewRing.SetActive(false);
            if (_pepperLockRing != null) _pepperLockRing.SetActive(false);
            ActivePromptBanner = "";

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                if (_anim.layerCount > 1 && _splashCastTimer <= 0f)
                    TryCrossFade("UpperEmpty", 0.08f, 1);
                if (playReturnIdle && !IsFullBodyActionLocked && _splashCastTimer <= 0f)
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

        /// <summary>
        /// External combat/damage hook: taking damage during Water Rescue interrupts the 3.0s kneel channel cleanly!
        /// </summary>
        public void InterruptRescueFromDamage()
        {
            if (!IsWaterRescueChanneling) return;
            CancelWaterRescue(playReturnIdle: true, interruptedByDamage: true);
        }

        // =====================================================================
        // MOBILE-FIRST HUD & ACTION OVERRIDES
        // =====================================================================

        public YoungstarSkillSlotHUD GetSkillSlotHUD(int slot)
        {
            if (slot == 1)
            {
                bool channeling = IsWaterRescueChanneling;
                bool rising = _rescuePhase == RescuePhase.FinishRise;
                float cd = Mathf.Max(0f, _rescueReadyAt - Time.time);
                string sub = channeling
                    ? $"RESCUING {Mathf.RoundToInt(Mathf.Clamp01(_rescueChannelElapsed / Mathf.Max(0.1f, rescueChannelDuration)) * 100f)}%"
                    : (rising ? "RESCUED!" : (cd > 0.05f ? $"{cd:0.0}s" : "Z · REVIVE 3s"));
                string tag = channeling ? "CANCEL" : (rising ? "REVIVED!" : "RESCUE");
                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "Z",
                    title = "WATER RESCUE",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_jopay_water_rescue",
                    accentColor = JopayVFXFactory.ColTaboAqua,
                    isActiveOrHot = channeling || rising,
                    isOnCooldown = cd > 0.05f && !channeling && !rising
                };
            }
            if (slot == 2)
            {
                bool equipped = _equippedSkill == EquippedSkill.WaterSplash;
                bool buffHot = Time.time < _coolTubigBuffUntil;
                float cd = Mathf.Max(0f, _splashReadyAt - Time.time);
                string sub = equipped
                    ? "LMB/C · SPLASH!"
                    : (buffHot ? $"COOL TUBIG! {(_coolTubigBuffUntil - Time.time):0.0}s" : (cd > 0.05f ? $"{cd:0.0}s" : "C · 5m CLEANSE"));
                string tag = equipped ? "SPLASH!" : (buffHot ? "+15% SPD" : "SPLASH");
                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "C",
                    title = "WATER SPLASH",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_jopay_water_splash",
                    accentColor = buffHot ? JopayVFXFactory.ColWaterMint : JopayVFXFactory.ColWaterTurquoise,
                    isActiveOrHot = equipped || _splashCastTimer > 0f || buffHot,
                    isOnCooldown = cd > 0.05f && !equipped && _splashCastTimer <= 0f
                };
            }
            else
            {
                bool equipped = _equippedSkill == EquippedSkill.PepperTag;
                float cd = Mathf.Max(0f, _pepperReadyAt - Time.time);
                string sub = equipped
                    ? (_pepperPreviewLockedBot != null ? "LMB · TAG NOW!" : "LMB · FREEZE 1.5s")
                    : (_lungeActive ? "SILI TAG!" : (cd > 0.05f ? $"{cd:0.0}s" : "X · SILI 1.5s"));
                string tag = equipped ? "TAG!" : "SILI TAG";
                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "X",
                    title = "PEPPER TAG",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_jopay_pepper_tag",
                    accentColor = JopayVFXFactory.ColSpiceCoral,
                    isActiveOrHot = equipped || _lungeActive,
                    isOnCooldown = cd > 0.05f && !equipped && !_lungeActive
                };
            }
        }

        public YoungstarMobileActionOverrides GetMobileActionOverrides()
        {
            if (IsWaterRescueChanneling)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = false,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = JopayVFXFactory.ColSpiceCoral
                };
            }
            if (_equippedSkill == EquippedSkill.WaterSplash)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "SPLASH!",
                    fireRingColor = JopayVFXFactory.ColTaboAqua,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = JopayVFXFactory.ColSpiceCoral
                };
            }
            if (_equippedSkill == EquippedSkill.PepperTag)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "TAG!",
                    fireRingColor = JopayVFXFactory.ColSpiceCoral,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = JopayVFXFactory.ColTaboAqua
                };
            }
            return default;
        }

        // =====================================================================
        // SKILL 1 [Z]: WATER RESCUE (3.0s KNEEL CHANNEL -> REVIVE 30 HP!)
        // =====================================================================

        private void TryTriggerOrCancelWaterRescue()
        {
            if (IsWaterRescueChanneling)
            {
                CancelWaterRescue(playReturnIdle: true, interruptedByDamage: false);
                return;
            }
            if (IsFullBodyActionLocked || Time.time < _rescueReadyAt) return;

            FlushPendingSplashBurstIfAny();
            CancelEquip(false);
            _splashCastTimer = 0f;

            // Find closest fallen teammate within 5.0m; if none exists in solo Playtest, spawn a Fallen Practice Buddy 1.8m ahead!
            BlendTargetBot target = FindClosestFallenAlly(rescueSearchRange);
            if (target == null)
                target = SpawnFallenPracticeBuddyAhead();
            if (target == null) return;

            _rescueTarget = target;
            _rescuePhase = RescuePhase.KneelStart;
            _rescuePhaseTimer = 0f;
            _rescueChannelElapsed = 0f;
            _nextPourAudioAt = Time.time + 0.85f;

            // Face the fallen buddy cleanly before dropping onto right knee
            Vector3 toTarget = _rescueTarget.transform.position - transform.position;
            toTarget.y = 0f;
            if (toTarget.sqrMagnitude > 0.001f)
                transform.rotation = Quaternion.LookRotation(toTarget.normalized, Vector3.up);

            if (_siliGo != null) _siliGo.SetActive(false);
            if (_taboGo != null) _taboGo.SetActive(true);
            if (_taboLiveAnim != null) _taboLiveAnim.TriggerScoopImpulse(0.90f);

            // Spawn shimmering RescueRipplePool right between Jopay and her fallen squadmate!
            if (_activeRescuePool != null) Destroy(_activeRescuePool);
            Vector3 poolMid = Vector3.Lerp(transform.position, _rescueTarget.transform.position, 0.52f);
            _activeRescuePool = JopayVFXFactory.SpawnRescueRipplePool(null);
            _activeRescuePoolHandle = _activeRescuePool.GetComponent<JopayRescuePoolHandle>();
            _activeRescuePool.transform.position = SnapToGround(poolMid) + Vector3.up * 0.015f;

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                if (_anim.layerCount > 1)
                {
                    TryCrossFade("UpperEmpty", 0.04f, 1);
                    _anim.SetLayerWeight(1, 0f);
                }
                TryCrossFade("WaterRescue_KneelStart", 0.06f, 0);
            }

            JopayAudioSynth.PlayWaterScoop(_audio);
        }

        private BlendTargetBot FindClosestFallenAlly(float maxRadius)
        {
            BlendTargetBot best = null;
            float bestDistSq = maxRadius * maxRadius;
            Vector3 myPos = transform.position;
            for (int i = 0; i < BlendTargetBot.AllActive.Count; i++)
            {
                var bot = BlendTargetBot.AllActive[i];
                if (bot == null || !bot.IsFallen) continue;
                Vector3 d = bot.transform.position - myPos;
                float flatSq = d.x * d.x + d.z * d.z;
                if (flatSq <= bestDistSq && Mathf.Abs(d.y) <= 2.4f)
                {
                    bestDistSq = flatSq;
                    best = bot;
                }
            }
            return best;
        }

        private BlendTargetBot SpawnFallenPracticeBuddyAhead()
        {
            Vector3 fwd = GetCameraFlatForward();
            float spawnDist = 1.8f;
            Vector3 probeOrigin = transform.position + Vector3.up * 0.50f;
            if (Physics.SphereCast(probeOrigin, 0.30f, fwd, out RaycastHit hit, spawnDist + 0.25f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                spawnDist = Mathf.Clamp(hit.distance - 0.35f, 0.85f, spawnDist);

            Vector3 spawnPos = SnapToGround(transform.position + fwd * spawnDist);
            Quaternion spawnRot = Quaternion.LookRotation(-fwd, Vector3.up);

            YoungstarHeroId allyHero = PRACTICE_ALLIES[_practiceAllyIdx % PRACTICE_ALLIES.Length];
            _practiceAllyIdx++;
            string allyLabel = $"FALLEN {YoungstarRoster.Get(allyHero).shortName}";

            var mgr = BlendTargetBotManager.EnsureInstance();
            var buddy = mgr.SpawnKidBotAt(spawnPos, spawnRot, allyHero, allyLabel);
            if (buddy != null)
            {
                buddy.moveMode = TargetBotMoveMode.Static;
                buddy.SetFallenState(20f);
            }
            return buddy;
        }

        private void CancelWaterRescue(bool playReturnIdle, bool interruptedByDamage)
        {
            _rescuePhase = RescuePhase.None;
            _rescuePhaseTimer = 0f;
            _rescueChannelElapsed = 0f;
            _rescueTarget = null;
            _rescueReadyAt = Mathf.Max(_rescueReadyAt, Time.time + rescueInterruptCooldown);
            ActivePromptBanner = "";

            if (_activeRescuePool != null)
            {
                Destroy(_activeRescuePool);
                _activeRescuePool = null;
                _activeRescuePoolHandle = null;
            }
            if (_taboGo != null) _taboGo.SetActive(false);

            if (playReturnIdle && _anim != null && _anim.isActiveAndEnabled)
                TryCrossFade("Idle", 0.12f, 0);

            ShowToast(interruptedByDamage ? "WATER RESCUE INTERRUPTED BY DAMAGE!" : "WATER RESCUE CANCELLED", 1.6f);
        }

        private void TickWaterRescue(float dt)
        {
            if (_rescuePhase == RescuePhase.None) return;
            _rescuePhaseTimer += dt;

            if (_rescuePhase == RescuePhase.KneelStart || _rescuePhase == RescuePhase.Channel)
            {
                if (_rescueTarget == null || !_rescueTarget.IsFallen)
                {
                    CancelWaterRescue(playReturnIdle: true, interruptedByDamage: false);
                    return;
                }

                _rescueChannelElapsed += dt;

                // Keep facing the fallen buddy gently during channel
                Vector3 toTgt = _rescueTarget.transform.position - transform.position;
                toTgt.y = 0f;
                if (toTgt.sqrMagnitude > 0.001f)
                    transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(toTgt.normalized, Vector3.up), dt * 10f);

                if (_rescuePhase == RescuePhase.KneelStart && _rescuePhaseTimer >= rescueKneelStartDur)
                {
                    _rescuePhase = RescuePhase.Channel;
                    _rescuePhaseTimer = 0f;
                    TryCrossFade("WaterRescue_ChannelLoop", 0.08f, 0);
                }

                if (_rescuePhase == RescuePhase.Channel && Time.time >= _nextPourAudioAt)
                {
                    _nextPourAudioAt = Time.time + 0.95f;
                    JopayAudioSynth.PlayWaterPourTick(_audio);
                }

                if (_rescueChannelElapsed >= rescueChannelDuration)
                {
                    CompleteWaterRescue();
                }
            }
            else if (_rescuePhase == RescuePhase.FinishRise)
            {
                if (_rescuePhaseTimer >= rescueFinishRiseDur)
                {
                    _rescuePhase = RescuePhase.None;
                    _rescuePhaseTimer = 0f;
                    _rescueTarget = null;
                    if (_taboGo != null && _equippedSkill != EquippedSkill.WaterSplash && _splashCastTimer <= 0f)
                        _taboGo.SetActive(false);
                    TryCrossFade("Idle", 0.12f, 0);
                }
            }
        }

        private void CompleteWaterRescue()
        {
            var rescued = _rescueTarget;
            _rescueTarget = null;
            _rescueReadyAt = Time.time + rescueCooldown;

            if (_activeRescuePool != null)
            {
                Destroy(_activeRescuePool);
                _activeRescuePool = null;
                _activeRescuePoolHandle = null;
            }

            if (rescued != null)
            {
                rescued.ReviveFromFallen(rescueReviveHpFraction); // 30 HP, no armor -> plays shared Target_Sili_ReviveRise!
                Vector3 splashPos = SnapToGround(rescued.transform.position);
                JopayVFXFactory.SpawnWaterSplashBurst(splashPos, 2.25f);
                JopayVFXFactory.ApplyCleanseAura(rescued.transform, coolTubigDuration);
            }
            JopayVFXFactory.ApplyCleanseAura(transform, 2.0f);
            JopayAudioSynth.PlayReviveChime(_audio);

            _rescuePhase = RescuePhase.FinishRise;
            _rescuePhaseTimer = 0f;
            TryCrossFade("WaterRescue_FinishRise", 0.06f, 0);
            ShowToast("TUBIG! TEAMMATE RESCUED (30 HP)!", 2.4f);
        }

        // =====================================================================
        // SKILL 2 [C]: WATER SPLASH (5.0m RADIUS CLEANSE + 2.5s COOL TUBIG BUFF!)
        // =====================================================================

        private void TryTriggerOrCastWaterSplash()
        {
            if (IsFullBodyActionLocked) return;

            // Tap [C] again while already holding Tabo -> immediately cast 360-deg Water Splash!
            if (_equippedSkill == EquippedSkill.WaterSplash)
            {
                if (Time.time - _equipEnteredAt > 0.12f)
                    CastWaterSplash();
                return;
            }

            if (Time.time < _splashReadyAt) return;

            CancelEquip(false);

            _equippedSkill = EquippedSkill.WaterSplash;
            _equipEnteredAt = Time.time;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            if (_siliGo != null) _siliGo.SetActive(false);
            if (_taboGo != null) _taboGo.SetActive(true);
            if (_taboLiveAnim != null) _taboLiveAnim.TriggerScoopImpulse(1.05f);
            if (_splashPreviewRing != null)
            {
                _splashPreviewRing.SetActive(true);
                _splashPreviewRing.transform.position = SnapToGround(transform.position) + Vector3.up * 0.02f;
            }

            JopayAudioSynth.PlayWaterScoop(_audio);
            TryCrossFade("WaterSplash_Equip", 0.05f, 0);
            TryCrossFade("WaterSplash_Equip", 0.05f, 1);
        }

        private void CastWaterSplash()
        {
            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            if (_splashPreviewRing != null) _splashPreviewRing.SetActive(false);

            _splashReadyAt = Time.time + waterSplashCooldown;
            _splashCastTimer = waterSplashCastDur;
            _splashCastElapsed = 0f;
            _splashBurstPending = true;
            _splashCastStartedUpper = IsMovingOrAirOrCrouch();
            _hideSlingshotUntil = Time.time + waterSplashCastDur + 0.06f;

            if (_taboGo != null) _taboGo.SetActive(true);
            if (_taboLiveAnim != null) _taboLiveAnim.TriggerScoopImpulse(1.55f);
            if (_siliGo != null) _siliGo.SetActive(false);

            if (_splashCastStartedUpper)
            {
                TryCrossFade("WaterSplash_Cast", 0.04f, 1);
            }
            else
            {
                TryCrossFade("WaterSplash_Cast", 0.04f, 0);
                TryCrossFade("WaterSplash_Cast", 0.04f, 1);
            }
        }

        private void FlushPendingSplashBurstIfAny()
        {
            if (_splashBurstPending)
                ExecuteWaterSplashBurst();
        }

        private void ExecuteWaterSplashBurst()
        {
            _splashBurstPending = false;

            Vector3 burstPos = SnapToGround(transform.position);
            JopayVFXFactory.SpawnWaterSplashBurst(burstPos, waterSplashRadius);
            JopayAudioSynth.PlayWaterSplash(_audio);

            // Grant Jopay crisp 2.5s "COOL TUBIG!" Cleanse Aura + +15% MoveSpeedMultiplier!
            _coolTubigBuffUntil = Time.time + coolTubigDuration;
            JopayVFXFactory.ApplyCleanseAura(transform, coolTubigDuration);

            // Cleanse slows, stuns, blinds, snares, freezes & debuffs on all alive bots/allies within 5.0m!
            int cleansedCount = 0;
            float rSq = waterSplashRadius * waterSplashRadius;
            Vector3 myPos = transform.position;
            for (int i = 0; i < BlendTargetBot.AllActive.Count; i++)
            {
                var bot = BlendTargetBot.AllActive[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen) continue;
                Vector3 delta = bot.transform.position - myPos;
                float flatSq = delta.x * delta.x + delta.z * delta.z;
                if (flatSq <= rSq && Mathf.Abs(delta.y) <= 2.6f)
                {
                    bot.CleanseDebuffs();
                    JopayVFXFactory.ClearSiliFreezeFX(bot);
                    JopayVFXFactory.ApplyCleanseAura(bot.transform, coolTubigDuration);
                    cleansedCount++;
                }
            }

            if (cleansedCount > 0)
                ShowToast($"COOL TUBIG! CLEANSED {cleansedCount} + +15% SPEED (2.5s)!", 2.2f);
            else
                ShowToast("COOL TUBIG! CLEANSED + +15% SPEED (2.5s)!", 2.0f);
        }

        private void TickWaterSplashCast(float dt)
        {
            if (_splashCastTimer <= 0f) return;
            _splashCastElapsed += dt;
            _splashCastTimer -= dt;

            if (_splashBurstPending && _splashCastElapsed >= waterSplashTriggerDelay)
                ExecuteWaterSplashBurst();

            if (_splashCastTimer <= 0f)
            {
                if (_splashBurstPending)
                    ExecuteWaterSplashBurst();
                _splashCastTimer = 0f;
                if (_equippedSkill != EquippedSkill.WaterSplash && _rescuePhase == RescuePhase.None && _taboGo != null)
                    _taboGo.SetActive(false);
                if (_equippedSkill == EquippedSkill.None && _anim != null && _anim.isActiveAndEnabled && _anim.layerCount > 1)
                    TryCrossFade("UpperEmpty", 0.08f, 1);
            }
        }

        // =====================================================================
        // SKILL 3 [X]: PEPPER TAG (2.8m TOUCH RANGE LUNGE -> 1.5s SILI FREEZE!)
        // =====================================================================

        private void ToggleEquipPepperTag()
        {
            if (IsFullBodyActionLocked) return;
            if (_equippedSkill == EquippedSkill.PepperTag)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _pepperReadyAt) return;

            CancelEquip(false);

            _equippedSkill = EquippedSkill.PepperTag;
            _equipEnteredAt = Time.time;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            if (_taboGo != null && _splashCastTimer <= 0f) _taboGo.SetActive(false);
            if (_siliGo != null) _siliGo.SetActive(true);
            if (_pepperPreviewRing != null) _pepperPreviewRing.SetActive(true);

            JopayAudioSynth.PlaySiliEquip(_audio);
            TryCrossFade("PepperTag_Equip", 0.05f, 0);
            TryCrossFade("PepperTag_Equip", 0.05f, 1);
            UpdatePepperTagPreview();
        }

        private void UpdatePepperTagPreview()
        {
            Vector3 flatFwd = GetCameraFlatForward();
            BlendTargetBot locked = FindBestPepperTagTarget(transform.position, flatFwd, pepperTagRange);
            _pepperPreviewLockedBot = locked;
            bool hasLock = locked != null;

            if (_pepperPreviewRing != null)
            {
                Vector3 zoneCenter = SnapToGround(transform.position + flatFwd * 1.40f);
                _pepperPreviewRing.transform.position = zoneCenter + Vector3.up * 0.022f;
                if (_pepperPreviewHandle != null)
                {
                    if (hasLock)
                        _pepperPreviewHandle.SetColors(JopayVFXFactory.ColSpiceCoral, JopayVFXFactory.ColSpiceCrimson, hotLock: true);
                    else
                        _pepperPreviewHandle.SetColors(JopayVFXFactory.ColSpiceMarigold, JopayVFXFactory.ColSpiceCoral, hotLock: false);
                }
            }

            if (_pepperLockRing != null)
            {
                _pepperLockRing.SetActive(hasLock);
                if (hasLock)
                    _pepperLockRing.transform.position = SnapToGround(locked.transform.position) + Vector3.up * 0.028f;
            }
        }

        private BlendTargetBot FindBestPepperTagTarget(Vector3 origin, Vector3 flatFwd, float maxRange)
        {
            BlendTargetBot best = null;
            float bestScore = float.MaxValue;
            float rSq = maxRange * maxRange;

            for (int i = 0; i < BlendTargetBot.AllActive.Count; i++)
            {
                var bot = BlendTargetBot.AllActive[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;

                Vector3 delta = bot.transform.position - origin;
                if (Mathf.Abs(delta.y) > 1.85f) continue;

                Vector3 flat = new Vector3(delta.x, 0f, delta.z);
                float dSq = flat.sqrMagnitude;
                if (dSq > rSq) continue;

                float dist = Mathf.Sqrt(dSq);
                float dot = dist > 0.01f ? Vector3.Dot(flat / dist, flatFwd) : 1f;
                // Accept full 2.85m forward cone (dot >= 0.22 -> ~154-deg front arc) OR point-blank (< 1.15m any angle!)
                if (dist > 1.15f && dot < 0.22f) continue;

                float score = dist - dot * 0.55f;
                if (score < bestScore)
                {
                    bestScore = score;
                    best = bot;
                }
            }
            return best;
        }

        private void CastPepperTag()
        {
            Vector3 flatFwd = GetCameraFlatForward();

            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            _pepperPreviewLockedBot = null;
            if (_pepperPreviewRing != null) _pepperPreviewRing.SetActive(false);
            if (_pepperLockRing != null) _pepperLockRing.SetActive(false);
            if (_taboGo != null && _splashCastTimer <= 0f) _taboGo.SetActive(false);

            _pepperReadyAt = Time.time + pepperTagCooldown;
            _hideSlingshotUntil = Time.time + pepperLungeTotalDur + 0.08f;

            // Face lunge direction cleanly
            transform.rotation = Quaternion.LookRotation(flatFwd, Vector3.up);

            // Compute wall-safe & bot-safe forward lunge distance (1.35m nominal!)
            float safeDist = pepperLungeDistance;
            Vector3 probeOrigin = transform.position + Vector3.up * 0.48f;
            if (Physics.SphereCast(probeOrigin, 0.28f, flatFwd, out RaycastHit wallHit, pepperLungeDistance + 0.25f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                safeDist = Mathf.Max(0.18f, wallHit.distance - 0.30f);

            // Stop cleanly right at arm's reach in front of a locked bot so Jopay pokes their shoulder without clipping!
            BlendTargetBot preLock = FindBestPepperTagTarget(transform.position, flatFwd, pepperTagRange);
            if (preLock != null)
            {
                Vector3 toBot = Vector3.ProjectOnPlane(preLock.transform.position - transform.position, Vector3.up);
                float along = Vector3.Dot(toBot, flatFwd);
                if (along > 0.2f)
                    safeDist = Mathf.Min(safeDist, Mathf.Max(0.15f, along - 0.68f));
            }

            _lungeActive = true;
            _lungeElapsed = 0f;
            _lungePrevProg = 0f;
            _lungeSafeDist = safeDist;
            _lungeStartPos = transform.position;
            _lungeDirWorld = flatFwd;
            _lungeHitLanded = false;
            _lungeWhiffBurstSpawned = false;

            if (_siliGo != null) _siliGo.SetActive(true);

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                if (_anim.layerCount > 1)
                {
                    TryCrossFade("UpperEmpty", 0.04f, 1);
                    _anim.SetLayerWeight(1, 0f);
                }
                TryCrossFade("PepperTag_LungeTag", 0.04f, 0);
            }
        }

        private void TickPepperTagLunge(float dt)
        {
            if (!_lungeActive) return;
            _lungeElapsed += dt;

            // Brisk forward lunge over first 0.30s -> playful slight settle on ground!
            float uMove = Mathf.Clamp01(_lungeElapsed / Mathf.Max(0.12f, pepperLungeMoveDur));
            float prog = 1f - Mathf.Pow(1f - uMove, 2.3f);
            float stepFwd = (prog - _lungePrevProg) * _lungeSafeDist;
            _lungePrevProg = prog;

            float downPull = (_cc != null && _cc.isGrounded) ? -2.4f * dt : -14.5f * dt;
            MoveSafeCC(_lungeDirWorld * stepFwd + Vector3.up * downPull);

            // Active poke window (0.12s .. 0.40s — spans right across peak f10..11 shoulder-poke!)
            if (!_lungeHitLanded && _lungeElapsed >= 0.12f && _lungeElapsed <= 0.42f)
            {
                BlendTargetBot hitBot = FindBestPepperTagTarget(transform.position, _lungeDirWorld, pepperTagRange)
                                     ?? FindBestPepperTagTarget(_lungeStartPos, _lungeDirWorld, pepperTagRange);
                if (hitBot != null)
                {
                    _lungeHitLanded = true;
                    _lungeWhiffBurstSpawned = true;
                    ApplyPepperTagFreezeHit(hitBot);
                }
            }

            // Even on a playful whiff, emit a crisp little chili-steam pop at peak poke (0.32s)!
            if (!_lungeHitLanded && !_lungeWhiffBurstSpawned && _lungeElapsed >= 0.32f)
            {
                _lungeWhiffBurstSpawned = true;
                Vector3 tipPos = _siliGo != null
                    ? _siliGo.transform.position + _lungeDirWorld * 0.14f
                    : transform.position + Vector3.up * 0.72f + _lungeDirWorld * 0.65f;
                JopayVFXFactory.SpawnSiliTagBurst(tipPos, scale: 0.62f);
                JopayAudioSynth.PlaySiliTagPop(_audio);
            }

            if (_lungeElapsed >= pepperLungeTotalDur)
            {
                _lungeActive = false;
                if (_siliGo != null && _equippedSkill != EquippedSkill.PepperTag)
                    _siliGo.SetActive(false);
                TryCrossFade("Idle", 0.12f, 0);
            }
        }

        private void ApplyPepperTagFreezeHit(BlendTargetBot bot)
        {
            bot.TriggerSiliFreeze(pepperFreezeDuration); // Plays shared Target_Sili_Frozen loop!
            JopayVFXFactory.SpawnSiliTagBurst(bot.transform.position + Vector3.up * 0.72f, scale: 1.0f);
            JopayVFXFactory.ApplySiliFreezeFX(bot, pepperFreezeDuration);
            PlaytestHitmarker.Trigger(JopayVFXFactory.ColSpiceCoral, false);
            JopayAudioSynth.PlaySiliTagPop(_audio);
            ShowToast("SILI! ENEMY FROZEN (1.5s)!", 2.1f);
        }

        // =====================================================================
        // FRAME UPDATE & HAND-LOCKED PROP ANCHORING
        // =====================================================================

        private void Update()
        {
            float dt = Time.deltaTime;

            // Equipped skill standing <-> moving Layer 0/1 handoff + live placement previews
            if (_equippedSkill != EquippedSkill.None && !IsFullBodyActionLocked)
            {
                bool nowUpper = IsMovingOrAirOrCrouch();
                if (_wasUpperBodyEquip && !nowUpper)
                {
                    string holdState = _equippedSkill == EquippedSkill.WaterSplash
                        ? "WaterSplash_HoldLoop"
                        : "PepperTag_HoldLoop";
                    TryCrossFade(holdState, 0.08f, 0);
                }
                _wasUpperBodyEquip = nowUpper;

                if (_equippedSkill == EquippedSkill.WaterSplash && _splashPreviewRing != null)
                {
                    _splashPreviewRing.transform.position = SnapToGround(transform.position) + Vector3.up * 0.02f;
                }
                else if (_equippedSkill == EquippedSkill.PepperTag)
                {
                    UpdatePepperTagPreview();
                }
            }

            TickWaterRescue(dt);
            TickWaterSplashCast(dt);
            TickPepperTagLunge(dt);

            // Subtle dynamic FOV breath on Cool Tubig boost & Pepper Tag lunge
            float wantFov = _lungeActive
                ? 6.5f
                : (Time.time < _coolTubigBuffUntil ? 4.0f : (IsWaterRescueChanneling ? -3.0f : 0f));
            _fovOffset = Mathf.Lerp(_fovOffset, wantFov, dt * 8f);

            // Live contextual tactical prompt banner (Desktop + Mobile!)
            if (IsWaterRescueChanneling)
            {
                float shown = Mathf.Min(_rescueChannelElapsed, rescueChannelDuration);
                ActivePromptBanner = $"TUBIG! RESCUING... ({shown:0.0}s / {rescueChannelDuration:0.0}s) · [RMB] CANCEL";
            }
            else if (_equippedSkill == EquippedSkill.WaterSplash)
            {
                ActivePromptBanner = "WATER SPLASH (5.0m CLEANSE) · [LMB / C] SPLASH!  ·  [RMB] CANCEL";
            }
            else if (_equippedSkill == EquippedSkill.PepperTag)
            {
                ActivePromptBanner = _pepperPreviewLockedBot != null
                    ? $"PEPPER TAG · LOCKED ON {_pepperPreviewLockedBot.BotLabel}! [LMB] FREEZE (1.5s)"
                    : "PEPPER TAG (2.8m REACH) · [LMB] LUNGE TAG  ·  [RMB / X] CANCEL";
            }
            else
            {
                ActivePromptBanner = "";
            }
        }

        private void LateUpdate()
        {
            if (_taboGo != null && _taboGo.activeSelf)
                AnchorTaboToRightHand();

            if (_siliGo != null && _siliGo.activeSelf)
                AnchorSiliToRightHand();
        }

        private void AnchorTaboToRightHand()
        {
            if (_boneHandR == null)
            {
                _taboGo.transform.position = transform.position + Vector3.up * 0.65f + transform.right * 0.24f;
                _taboGo.transform.rotation = transform.rotation;
                return;
            }

            // Blender hand_r primary bone axis (+Y) points from wrist to fingertips -> Unity _boneHandR.up!
            Vector3 fwd = _boneHandR.up;
            if (fwd.sqrMagnitude < 1e-4f) fwd = transform.forward;
            fwd.Normalize();

            Vector3 upHint = Vector3.up;
            if (Mathf.Abs(Vector3.Dot(fwd, upHint)) > 0.94f)
                upHint = -transform.forward;

            // Compute expressive tabo pour/splash tilt & live pour-sheet envelope matching build_jopay_animations.py!
            float pourTiltDeg = 0f;
            float pourStream01 = 0f;
            float splashWhip01 = 0f;
            if (_rescuePhase == RescuePhase.Channel)
            {
                // Exact 36f (1.2s) warm rhythmic pouring motion: tabo_tilt_deg = 18 + 34 * pour
                float pour = 0.5f - 0.5f * Mathf.Cos(_rescuePhaseTimer * (2f * Mathf.PI / 1.2f));
                pourTiltDeg = 18f + 34f * pour;
                pourStream01 = Mathf.SmoothStep(0.16f, 0.86f, pour);
                if (_activeRescuePoolHandle != null)
                    _activeRescuePoolHandle.SetPourPulse(pourStream01);
            }
            else if (_rescuePhase == RescuePhase.KneelStart)
            {
                float k = Mathf.Clamp01(_rescuePhaseTimer / Mathf.Max(0.1f, rescueKneelStartDur));
                pourTiltDeg = Mathf.Lerp(0f, 18f, k);
                pourStream01 = Mathf.SmoothStep(0.65f, 1.0f, k) * 0.25f;
            }
            else if (_splashCastTimer > 0f)
            {
                float u = Mathf.Clamp01(_splashCastElapsed / Mathf.Max(0.15f, waterSplashCastDur));
                pourTiltDeg = Mathf.Sin(u * Mathf.PI) * 52f;
                // Crisp arched water-sheet whip straight from the V-spout lip across the 360-deg splash cast apex!
                if (u >= 0.14f && u <= 0.68f)
                {
                    float su = (u - 0.14f) / 0.54f;
                    splashWhip01 = Mathf.Sin(su * Mathf.PI);
                }
            }

            Quaternion rot = Quaternion.LookRotation(fwd, upHint);
            if (Mathf.Abs(pourTiltDeg) > 0.01f)
                rot = rot * Quaternion.Euler(pourTiltDeg * 0.65f, 0f, -pourTiltDeg * 0.55f);

            _taboGo.transform.position = _boneHandR.position + fwd * 0.042f - Vector3.up * 0.004f;
            _taboGo.transform.rotation = rot;

            if (_taboLiveAnim != null)
                _taboLiveAnim.DriveAndTick(pourStream01, splashWhip01, Time.deltaTime);
        }

        private void AnchorSiliToRightHand()
        {
            if (_boneHandR == null)
            {
                _siliGo.transform.position = transform.position + Vector3.up * 0.72f + transform.right * 0.24f;
                _siliGo.transform.rotation = transform.rotation;
                if (_siliLiveAnim != null)
                    _siliLiveAnim.DriveAndTick(_pepperPreviewLockedBot != null, _lungeActive ? 0.8f : 0f, Time.deltaTime);
                return;
            }

            Vector3 fwd = _boneHandR.up;
            if (fwd.sqrMagnitude < 1e-4f) fwd = transform.forward;
            fwd.Normalize();

            Vector3 upHint = Vector3.up;
            if (Mathf.Abs(Vector3.Dot(fwd, upHint)) > 0.94f)
                upHint = -transform.forward;

            _siliGo.transform.position = _boneHandR.position + fwd * 0.050f;
            _siliGo.transform.rotation = Quaternion.LookRotation(fwd, upHint);

            if (_siliLiveAnim != null)
            {
                bool hotLock = _equippedSkill == EquippedSkill.PepperTag && _pepperPreviewLockedBot != null;
                float lungeAmt = _lungeActive
                    ? Mathf.Sin(Mathf.Clamp01(_lungeElapsed / 0.46f) * Mathf.PI)
                    : 0f;
                _siliLiveAnim.DriveAndTick(hotLock, lungeAmt, Time.deltaTime);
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

        private Vector3 GetCameraFlatForward()
        {
            Transform camTr = tps != null && tps.cameraTransform != null
                ? tps.cameraTransform
                : (Camera.main != null ? Camera.main.transform : null);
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
