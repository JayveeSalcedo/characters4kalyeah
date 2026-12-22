using System.Collections.Generic;
using UnityEngine;

namespace Kalyeah.Playtest
{
    public enum TargetBotMoveMode
    {
        Static = 0,
        StrafePatrol = 1,
        MatchCombatAI = 2
    }

    /// <summary>
    /// Animated 12-Youngstar Practice & Duel Bot for KALYEAH! BLEND Playtest:
    /// - Spawns an actual rigged Youngstar character (C02_Jumong, C03_Inggo, C04_Jopay, C08_Karding, etc.)
    ///   cloning directly from Blend12HeroSwitcher's roster with full ToonCharacterURP look & AC_C## AnimatorController!
    /// - Supports Narda's Skill 2 Target_PitikBlinded reaction + dizzy dazzle stars
    /// - Supports Narda's Ultimate Bato-Bato-Pik full duel clips (PulledIn, ReadyBounce, Rock/Paper/Scissors, Tie, Win, Knockout!)
    /// </summary>
    public class BlendTargetBot : MonoBehaviour
    {
        public static readonly List<BlendTargetBot> AllActive = new List<BlendTargetBot>(12);

        public string BotLabel = "C02 JUMONG";
        public YoungstarHeroId botHeroId = YoungstarHeroId.C02_Jumong;
        public int teamId = 1;           // 0 = Breakers (Friendly Ally), 1 = Keepers (Enemy)
        public bool isMatchBot = false;
        public int assignedLane = 1;     // 0 = West Escolta/A, 1 = Mid Arcade, 2 = East Carriedo/B
        public Vector3 matchSpawnPos;
        public float matchSpawnYaw;
        public float maxHp = 100f;
        public float CurrentHp { get; private set; } = 100f;
        public float DisplayHpTrail { get; private set; } = 100f;
        public bool IsAlive => CurrentHp > 0.01f;
        public float RespawnRemaining { get; private set; }
        public TargetBotMoveMode moveMode = TargetBotMoveMode.StrafePatrol;
        public bool isFallenAllyDummy;
        public bool IsBlinded => _blindTimer > 0f;
        public bool IsSnared => _snareTimer > 0f;
        public bool IsStunned => _stunTimer > 0f;
        public bool IsTayaFouled => _tayaTimer > 0f;
        public bool IsMarkedByInggo => _inggoMarkTimer > 0f;
        public float InggoMarkRemaining => _inggoMarkTimer;
        public bool IsFrozen => _freezeTimer > 0f;
        public bool IsSleeping => _sleepTimer > 0f;
        public bool IsGomaAsleep => _sleepTimer > 0f;
        public bool IsDizzy => _dizzyTimer > 0f;
        public bool IsTethered => _tetherTimer > 0f;
        public bool IsKnockedDown => _knockdownTimer > 0f || _karilingKnockdownTimer > 0f;
        public bool IsKarilingKnockedDown => _karilingKnockdownTimer > 0f;
        public bool IsHookPulled => _hookPullTimer > 0f || _hookPullStaggerTimer > 0f;
        public bool IsKabayoSlammed => _kabayoSlamTimer > 0f;
        public bool IsPulbosCoughing => _pulbosCoughTimer > 0f;
        public bool IsTumbangKnockedBack => _tumbangTimer > 0f;
        public bool IsRevealed => _revealTimer > 0f;
        public bool IsJackstoneSlowed => _jackSlowTimer > 0f;
        public bool IsGarterTripped => _garterTripTimer > 0f;
        public bool IsHolensTripped => _holensTripTimer > 0f;
        public bool IsSlowed => _genericSlowTimer > 0f || _snareTimer > 0f || _tayaTimer > 0f || _jackSlowTimer > 0f || _garterTripTimer > 0f || _tetherTimer > 0f || _dizzyTimer > 0f;
        public bool IsFallen => isFallenAllyDummy && !IsAlive;
        public bool IsInDuel => _inDuel;
        public Transform HeadBone => _boneHead;

        private Vector3 _originPos;
        private Vector3 _strafeAxis = Vector3.right;
        private float _strafePhase;
        private float _flashTimer;
        private float _blindTimer;
        private float _snareTimer;
        private float _snareHitTimer;
        private float _snareSlowMul = 0.45f;
        private bool _snareWasMoving;
        private float _tayaTimer;
        private float _tayaSlowMul = 0.75f;
        private float _stunTimer;
        private float _stunHitTimer;
        private float _stunHitDuration = 0.58f;
        private float _stunLiftHeight = 0.42f;
        private float _stunBaseY;
        private float _holensTripTimer;
        private float _inggoMarkTimer;
        private float _freezeTimer;
        private bool _freezeUsedAnimState;
        private float _reviveRiseTimer;
        private float _sleepTimer;
        private float _dizzyTimer;
        private bool _dizzyUsedAnimState;
        private float _tetherTimer;
        private bool _tetherUsedAnimState;
        private Vector3 _tetherAnchor;
        private float _tetherMaxRadius = 4.0f;
        private float _knockdownTimer;
        private float _karilingKnockdownTimer;
        private float _knockdownPushTimer;
        private float _knockdownPushDuration = 0.24f;
        private float _knockdownPushDist;
        private Vector3 _knockdownStartPos;
        private Vector3 _knockdownEndPos;
        private float _hookPullTimer;
        private float _hookPullStaggerTimer;
        private float _hookPullDuration = 0.42f;
        private Vector3 _hookPullStart;
        private Vector3 _hookPullEnd;
        private float _kabayoSlamTimer;
        private float _kabayoSlideTimer;
        private float _kabayoSlideDuration = 0.48f;
        private float _kabayoSlideDist = 4.0f;
        private Vector3 _kabayoSlideDir = Vector3.back;
        private float _kabayoSlidePrevEase;
        private float _kabayoGroundY;
        private float _pulbosCoughTimer;
        private bool _pulbosCoughUsedAnimState;
        private float _tumbangTimer;
        private float _tumbangSlideTimer;
        private float _tumbangSlideDuration = 0.48f;
        private float _tumbangSlideDist = 4.0f;
        private Vector3 _tumbangSlideDir = Vector3.back;
        private float _tumbangSlidePrevEase;
        private float _revealTimer;
        private float _genericSlowTimer;
        private float _genericSlowMul = 1.0f;
        private float _jackSlowTimer;
        private float _jackSlowMul = 1.0f;
        private bool _jackSlowUsedAnimState;
        private float _garterTripTimer;
        private float _garterTripSlowMul = 1.0f;
        private bool _garterTripUsedAnimState;
        private bool _inDuel;
        private bool _isKidVisualReady;

        private Animator _anim;
        private Transform _boneHead;
        private Transform _boneFootL;
        private Transform _boneFootR;
        private GameObject _blindStars;
        private GameObject _snareLassoFx;
        private GameObject _stunHaloFx;
        private GameObject _placeholderVisuals;
        private Renderer[] _rends;
        private Collider[] _cols;
        private Material _bodyMat;
        private Color _baseColor = new Color(0.92f, 0.28f, 0.30f, 1f);

        private static readonly int HashSpeed = Animator.StringToHash("Speed");
        private static readonly int HashIsGrounded = Animator.StringToHash("IsGrounded");
        private static readonly int HashIsKnockout = Animator.StringToHash("IsKnockout");
        private static readonly int HashShoot = Animator.StringToHash("Shoot");
        private static readonly int PropPikoPhaseFactor = Shader.PropertyToID("_PikoPhaseFactor");
        private static readonly int PropPikoPhaseOriginY = Shader.PropertyToID("_PikoPhaseOriginY");
        private MaterialPropertyBlock _glitchMpb;
        private float _lastGlitchPhase = -1f;

        // Match Combat AI state (zero-GC lane pathing, tactical strafing & Tirador firing!)
        private int _aiWaypointIdx = -1;
        private bool _aiReverseRoute;
        private float _aiNextShotAt;
        private float _aiNextBurstAt;
        private int _aiBurstLeft;
        private float _aiStrafeSign = 1f;
        private float _aiStrafeFlipAt;
        private float _aiKoHideAt;
        private float _aiSmoothSpeed;
        private Vector3 _aiLastStuckPos;
        private float _aiStuckTimer;

        private void Awake()
        {
            _originPos = transform.position;
            _strafeAxis = transform.right;
            _strafePhase = Random.Range(0f, Mathf.PI * 2f);
            CurrentHp = maxHp;
            DisplayHpTrail = maxHp;
            RefreshCaches();
        }

        private void Start()
        {
            // Upgrade pre-placed scene bots to full rigged Youngstar models once Blend12HeroSwitcher is alive!
            if (!_isKidVisualReady)
                TryAttachKidModel(botHeroId);
        }

        private void OnEnable()
        {
            if (!AllActive.Contains(this)) AllActive.Add(this);
        }

        private void OnDisable()
        {
            AllActive.Remove(this);
            if (_anim != null) _anim.speed = 1f;
        }

        private void RefreshCaches()
        {
            _rends = GetComponentsInChildren<Renderer>(true);
            _cols = GetComponentsInChildren<Collider>(true);
        }

        public void SetBodyMaterial(Material mat, Color col)
        {
            _bodyMat = mat;
            _baseColor = col;
        }

        public void TryAttachKidModel(YoungstarHeroId hero)
        {
            botHeroId = hero;
            var switcher = Blend12HeroSwitcher.Instance ?? FindFirstObjectByType<Blend12HeroSwitcher>();
            if (switcher == null || switcher.heroes == null) return;
            int idx = Mathf.Clamp((int)hero, 0, switcher.heroes.Length - 1);
            var templateCtrl = switcher.heroes[idx];
            if (templateCtrl == null) return;

            Transform srcModel = templateCtrl.transform.Find("Model");
            if (srcModel == null) return;

            // Remove primitive capsule/sphere placeholders if present
            Transform oldTorso = transform.Find("Torso");
            Transform oldHead = transform.Find("Head");
            if (oldTorso != null) Destroy(oldTorso.gameObject);
            if (oldHead != null) Destroy(oldHead.gameObject);

            // Ensure clean hit collider on Layer 11 (PropCollider) for Tirador & skill raycasts
            var cap = GetComponent<CapsuleCollider>();
            if (cap == null) cap = gameObject.AddComponent<CapsuleCollider>();
            cap.radius = 0.28f;
            cap.height = 1.05f;
            cap.center = new Vector3(0f, 0.52f, 0f);

            GameObject modelClone = Instantiate(srcModel.gameObject, transform);
            modelClone.name = "BotModel";
            modelClone.transform.localPosition = Vector3.zero;
            modelClone.transform.localRotation = srcModel.localRotation;
            modelClone.transform.localScale = Vector3.one;

            foreach (var tr in modelClone.GetComponentsInChildren<Transform>(true))
                tr.gameObject.layer = 11;
            foreach (var c in modelClone.GetComponentsInChildren<Collider>(true))
                Destroy(c);
            // CRITICAL: Strip any nested LODGroup on cloned BotModel so bots NEVER get LOD-culled invisible at distance!
            foreach (var lg in modelClone.GetComponentsInChildren<LODGroup>(true))
                Destroy(lg);

            // On mobile, prefer LOD1 on AI bots (when present) to halve vertex skinning load in 3v3 teamfights; desktop keeps full LOD0!
            bool useBotLod1 = Application.isMobilePlatform && isMatchBot;
            bool hasLod1 = false;
            var allRends = modelClone.GetComponentsInChildren<Renderer>(true);
            if (useBotLod1)
            {
                for (int ri = 0; ri < allRends.Length; ri++)
                {
                    if (allRends[ri] != null && allRends[ri].name.EndsWith("_LOD1", System.StringComparison.OrdinalIgnoreCase))
                    {
                        hasLod1 = true;
                        break;
                    }
                }
            }
            foreach (var r in allRends)
            {
                bool isLod1 = r.name.EndsWith("_LOD1", System.StringComparison.OrdinalIgnoreCase);
                bool isLod2 = r.name.EndsWith("_LOD2", System.StringComparison.OrdinalIgnoreCase);
                bool isLod0 = r.name.EndsWith("_LOD0", System.StringComparison.OrdinalIgnoreCase);
                bool keep = (useBotLod1 && hasLod1) ? (!isLod0 && !isLod2) : (!isLod1 && !isLod2);
                if (!keep)
                {
                    r.gameObject.SetActive(false);
                }
                else
                {
                    r.gameObject.SetActive(true);
                    r.enabled = true;
                    if (r is SkinnedMeshRenderer smr)
                        smr.updateWhenOffscreen = true;
                }
            }
            foreach (var tr in modelClone.GetComponentsInChildren<Transform>(true))
            {
                if (tr.name == "head") _boneHead = tr;
                else if (tr.name == "foot_l") _boneFootL = tr;
                else if (tr.name == "foot_r") _boneFootR = tr;
                if (tr.name == "SK_Prop_Slingshot")
                {
                    tr.localPosition = Vector3.zero;
                    tr.localRotation = Quaternion.Euler(90f, 0f, 0f);
                    tr.localScale = Vector3.one;
                    var sAnim = tr.GetComponent<Animator>();
                    if (sAnim != null) sAnim.enabled = false;
                }
                else if (tr.name == "SM_Prop_AmmoPouch")
                {
                    tr.localPosition = Vector3.zero;
                    tr.localRotation = Quaternion.Euler(90f, 0f, 0f);
                    tr.localScale = Vector3.one;
                }
            }

            _anim = modelClone.GetComponent<Animator>();
            if (_anim != null)
            {
                _anim.enabled = true;
                _anim.applyRootMotion = false;
                _anim.cullingMode = AnimatorCullingMode.CullUpdateTransforms;
                _anim.SetBool(HashIsGrounded, true);
                _anim.SetFloat(HashSpeed, 0f);
            }

            _isKidVisualReady = true;
            RefreshCaches();
        }

        public Vector3 GetHealthBarWorldPos()
        {
            return transform.position + Vector3.up * 1.24f;
        }

        // =====================================================================
        // SKILL REACTIONS (PITIK BLINDED + BATO-BATO-PIK DUEL!)
        // =====================================================================
        public void TriggerPitikBlinded(float duration = 2.53f)
        {
            if (!IsAlive || _inDuel) return;
            _blindTimer = Mathf.Max(_blindTimer, duration);
            if (_anim != null && _anim.isActiveAndEnabled)
                _anim.CrossFadeInFixedTime("Target_PitikBlinded", 0.05f, 0, 0f);
            if (_blindStars == null)
                _blindStars = NardaVFXFactory.SpawnPitikVictimDazzle(transform, new Vector3(0f, 0.98f, 0f));
        }

        public void TriggerPitikBlind(float duration = 1.5f)
        {
            TriggerPitikBlinded(duration);
        }

        public void TriggerLuksongLubidSnare(float duration = 3.0f, float slowMultiplier = 0.45f)
        {
            if (!IsAlive || _inDuel) return;
            _snareTimer = Mathf.Max(_snareTimer, duration);
            _snareHitTimer = 0.53f;
            _snareSlowMul = Mathf.Clamp(slowMultiplier, 0.2f, 0.8f);
            _snareWasMoving = false;
            if (_anim != null && _anim.isActiveAndEnabled && _stunTimer <= 0f)
                _anim.CrossFadeInFixedTime("Target_LuksongLubid_SnaredHit", 0.04f, 0, 0f);
            if (_snareLassoFx == null)
                _snareLassoFx = JumongVFXFactory.SpawnTargetAnkleSnareFX(transform, _boneFootL, _boneFootR);
        }

        public void TriggerLuksongBakaStun(float duration = 1.5f)
        {
            if (!IsAlive || _inDuel) return;
            _stunTimer = Mathf.Max(_stunTimer, duration);
            _stunHitDuration = 0.58f;
            _stunHitTimer = _stunHitDuration;
            _stunLiftHeight = 0.42f;
            _stunBaseY = _originPos.y;
            TryCrossFadeState("Target_LuksongBaka_StunHit", 0.03f);
            if (_stunHaloFx == null)
            {
                if (_boneHead != null)
                    _stunHaloFx = JumongVFXFactory.SpawnTargetStunHalo(_boneHead, new Vector3(0f, 0.28f, 0f));
                else
                    _stunHaloFx = JumongVFXFactory.SpawnTargetStunHalo(transform, new Vector3(0f, 1.12f, 0f));
            }
        }

        public void TriggerStun(float duration = 0.75f)
        {
            if (!IsAlive || _inDuel) return;
            float dur = Mathf.Max(0.20f, duration);
            _stunTimer = Mathf.Max(_stunTimer, dur);
            _stunHitDuration = Mathf.Min(0.42f, dur * 0.65f);
            _stunHitTimer = _stunHitDuration;
            _stunLiftHeight = 0.14f;
            _stunBaseY = _originPos.y;
            _flashTimer = Mathf.Max(_flashTimer, 0.16f);
            if (_anim != null && _anim.isActiveAndEnabled)
            {
                _anim.speed = 1f;
                _anim.SetFloat(HashSpeed, 0f);
                TryCrossFadeState("Target_LuksongBaka_StunHit", 0.03f);
            }
            if (_stunHaloFx == null)
            {
                if (_boneHead != null)
                    _stunHaloFx = JumongVFXFactory.SpawnTargetStunHalo(_boneHead, new Vector3(0f, 0.28f, 0f));
                else
                    _stunHaloFx = JumongVFXFactory.SpawnTargetStunHalo(transform, new Vector3(0f, 1.12f, 0f));
            }
        }

        public void TriggerHolensTrip(float duration = 0.5f)
        {
            if (!IsAlive || _inDuel) return;
            float dur = Mathf.Max(0.20f, duration);
            _holensTripTimer = Mathf.Max(_holensTripTimer, dur);
            _flashTimer = Mathf.Max(_flashTimer, 0.14f);
            if (_stunTimer <= 0f && _freezeTimer <= 0f && _sleepTimer <= 0f &&
                _knockdownTimer <= 0f && _karilingKnockdownTimer <= 0f && !IsHookPulled && _kabayoSlamTimer <= 0f && _tumbangTimer <= 0f)
            {
                if (_anim != null && _anim.isActiveAndEnabled)
                {
                    _anim.speed = 1f;
                    _anim.SetFloat(HashSpeed, 0f);
                    TryCrossFadeState("Target_Holens_Trip", 0.04f);
                }
            }
        }

        public void TriggerPikoTayaFoul(float slowDuration = 1.2f, float slowMultiplier = 0.75f, float revealDuration = 1.5f)
        {
            if (!IsAlive || _inDuel) return;
            _tayaTimer = Mathf.Max(_tayaTimer, slowDuration);
            _tayaSlowMul = Mathf.Clamp(slowMultiplier, 0.55f, 0.90f);
            _flashTimer = Mathf.Max(_flashTimer, 0.16f);
            NardaVFXFactory.ApplyPikoTayaReveal(this, revealDuration);
        }

        // =====================================================================
        // SHARED STATUS EFFECTS (C03_INGGO THROUGH C12_DOMENG!)
        // =====================================================================
        private bool TryCrossFadeState(string stateName, float fade, int layer = 0)
        {
            if (_anim == null || !_anim.isActiveAndEnabled || _anim.runtimeAnimatorController == null) return false;
            int hash = Animator.StringToHash(stateName);
            if (!_anim.HasState(layer, hash)) return false;
            _anim.CrossFadeInFixedTime(hash, fade, layer, 0f);
            return true;
        }

        private Vector3 ComputeSafeHorizontalDestination(Vector3 start, Vector3 dir, float dist)
        {
            Vector3 flatDir = new Vector3(dir.x, 0f, dir.z);
            if (flatDir.sqrMagnitude < 1e-5f || dist <= 0.01f) return start;
            flatDir.Normalize();
            Vector3 probeOrigin = start + Vector3.up * 0.45f;
            int wallMask = (1 << 8) | (1 << 10);
            float safeDist = dist;
            if (Physics.Raycast(probeOrigin, flatDir, out RaycastHit hit, dist + 0.35f, wallMask, QueryTriggerInteraction.Ignore))
                safeDist = Mathf.Max(0f, hit.distance - 0.35f);
            return start + flatDir * safeDist;
        }

        public void TriggerSaranggolaMark(float duration = 4.0f)
        {
            if (!IsAlive || _inDuel) return;
            _inggoMarkTimer = Mathf.Max(_inggoMarkTimer, duration);
            _flashTimer = Mathf.Max(_flashTimer, 0.18f);
            if (_stunTimer <= 0f && _holensTripTimer <= 0f && _freezeTimer <= 0f && _sleepTimer <= 0f && _knockdownTimer <= 0f && _karilingKnockdownTimer <= 0f && !IsHookPulled && _kabayoSlamTimer <= 0f)
                TryCrossFadeState("Target_Saranggola_MarkedHit", 0.04f);
        }

        public void ClearSaranggolaMark()
        {
            _inggoMarkTimer = 0f;
        }

        public void TriggerSiliFreeze(float duration = 1.5f)
        {
            if (!IsAlive || _inDuel) return;
            _freezeTimer = Mathf.Max(_freezeTimer, duration);
            _flashTimer = Mathf.Max(_flashTimer, 0.16f);
            _freezeUsedAnimState = false;
            if (_anim != null && _anim.isActiveAndEnabled)
            {
                _anim.speed = 1f;
                _anim.SetFloat(HashSpeed, 0f);
                _freezeUsedAnimState = TryCrossFadeState("Target_Sili_Frozen", 0.04f);
                if (!_freezeUsedAnimState)
                    _anim.speed = 0f;
            }
        }

        public void TriggerGomaSleep(float duration = 2.0f)
        {
            if (!IsAlive || _inDuel) return;
            float dur = Mathf.Max(0.25f, duration);
            _sleepTimer = Mathf.Max(_sleepTimer, dur);
            _flashTimer = Mathf.Max(_flashTimer, 0.14f);
            TereVFXFactory.ApplySleepZzzHalo(this, _sleepTimer);
            if (_anim != null && _anim.isActiveAndEnabled)
            {
                _anim.speed = 1f;
                _anim.SetFloat(HashSpeed, 0f);
                if (!TryCrossFadeState("Target_Goma_Sleep", 0.08f))
                    TryCrossFadeState("Target_Sleep", 0.08f);
            }
        }

        public void WakeFromSleep(bool playWakePopAudio = true)
        {
            bool wasSleeping = _sleepTimer > 0f;
            _sleepTimer = 0f;
            TereVFXFactory.ClearSleepZzzHalo(this);
            if (!wasSleeping) return;
            if (playWakePopAudio)
                TereAudioSynth.PlayGomaWakePop(transform.position + Vector3.up * 1.15f);
            if (IsAlive && !_inDuel)
                TryCrossFadeState("Idle", 0.08f);
        }

        public void TriggerTrumpoDizzy(float duration = 2.0f)
        {
            if (!IsAlive || _inDuel) return;
            float dur = Mathf.Max(0.25f, duration);
            bool wasActive = _dizzyTimer > 0f;
            _dizzyTimer = Mathf.Max(_dizzyTimer, dur);
            _flashTimer = Mathf.Max(_flashTimer, 0.14f);
            TereVFXFactory.ApplyDizzyHeadSpiral(this, _dizzyTimer);
            if ((!wasActive || !_dizzyUsedAnimState) &&
                _stunTimer <= 0f && _holensTripTimer <= 0f && _freezeTimer <= 0f && _sleepTimer <= 0f &&
                _knockdownTimer <= 0f && _karilingKnockdownTimer <= 0f && !IsHookPulled && _kabayoSlamTimer <= 0f && _tumbangTimer <= 0f && _blindTimer <= 0f)
            {
                _dizzyUsedAnimState = TryCrossFadeState("Target_Trumpo_Dizzy", 0.06f);
            }
        }

        public void TriggerKwakTether(Vector3 anchorPos, float maxRadius = 4.0f, float duration = 2.0f)
        {
            if (!IsAlive || _inDuel) return;
            bool wasActive = _tetherTimer > 0f;
            _tetherAnchor = anchorPos;
            _tetherMaxRadius = Mathf.Max(0.4f, maxRadius);
            _tetherTimer = Mathf.Max(_tetherTimer, Mathf.Max(0.20f, duration));
            _flashTimer = Mathf.Max(_flashTimer, 0.12f);
            if ((!wasActive || !_tetherUsedAnimState) &&
                _stunTimer <= 0f && _holensTripTimer <= 0f && _freezeTimer <= 0f && _sleepTimer <= 0f &&
                _knockdownTimer <= 0f && _karilingKnockdownTimer <= 0f && !IsHookPulled && _kabayoSlamTimer <= 0f && _tumbangTimer <= 0f && _blindTimer <= 0f && _dizzyTimer <= 0f)
            {
                _tetherUsedAnimState = TryCrossFadeState("Target_Kwak_Tethered", 0.06f);
            }
        }

        public void TriggerKnockdown(Vector3 pushDir, float pushDist, float downDuration = 1.0f)
        {
            if (!IsAlive || _inDuel) return;
            _knockdownTimer = Mathf.Max(_knockdownTimer, Mathf.Max(0.25f, downDuration));
            _knockdownPushDist = Mathf.Clamp(pushDist, 0f, 12f);
            Vector3 flatDir = new Vector3(pushDir.x, 0f, pushDir.z);
            if (flatDir.sqrMagnitude < 1e-5f) flatDir = -transform.forward;
            flatDir.y = 0f;
            if (flatDir.sqrMagnitude < 1e-5f) flatDir = Vector3.back;
            flatDir.Normalize();

            _knockdownStartPos = transform.position;
            _knockdownEndPos = ComputeSafeHorizontalDestination(_knockdownStartPos, flatDir, _knockdownPushDist);
            _knockdownEndPos.y = _originPos.y;
            _knockdownPushDuration = _knockdownPushDist > 0.05f ? 0.24f : 0f;
            _knockdownPushTimer = _knockdownPushDuration;
            _flashTimer = Mathf.Max(_flashTimer, 0.16f);

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                _anim.speed = 1f;
                _anim.SetFloat(HashSpeed, 0f);
                if (!TryCrossFadeState("Target_Knockdown", 0.05f))
                    TryCrossFadeState("Knockout", 0.06f);
            }
        }

        public void TriggerHookPull(Vector3 destWorldPos, float pullDuration = 0.42f)
        {
            if (!IsAlive || _inDuel) return;
            _hookPullStart = transform.position;
            Vector3 toTarget = destWorldPos - _hookPullStart;
            Vector3 flatToTarget = new Vector3(toTarget.x, 0f, toTarget.z);
            float flatDist = flatToTarget.magnitude;

            Vector3 safeEnd = _hookPullStart;
            if (flatDist > 0.02f)
            {
                Vector3 flatDir = flatToTarget / flatDist;
                transform.rotation = Quaternion.LookRotation(flatDir, Vector3.up);

                int wallMask = (1 << 0) | (1 << 8) | (1 << 10) | (1 << 16);
                float safeDist = flatDist;
                Vector3 probeOrigin = _hookPullStart + Vector3.up * 0.48f;
                if (Physics.SphereCast(probeOrigin, 0.28f, flatDir, out RaycastHit wHit, flatDist + 0.16f, wallMask, QueryTriggerInteraction.Ignore))
                {
                    if (wHit.collider == null || wHit.collider.GetComponentInParent<BlendTargetBot>() == null)
                        safeDist = Mathf.Max(0f, wHit.distance - 0.16f);
                }
                safeEnd = _hookPullStart + flatDir * safeDist;
            }

            int groundMask = (1 << 0) | (1 << 8) | (1 << 10);
            if (Physics.Raycast(safeEnd + Vector3.up * 1.45f, Vector3.down, out RaycastHit gHit, 3.6f, groundMask, QueryTriggerInteraction.Ignore))
                safeEnd.y = gHit.point.y;
            else
                safeEnd.y = destWorldPos.y;

            _hookPullEnd = safeEnd;
            _hookPullDuration = Mathf.Max(0.12f, pullDuration);
            _hookPullTimer = _hookPullDuration;
            _hookPullStaggerTimer = 0.25f;
            _flashTimer = Mathf.Max(_flashTimer, 0.18f);

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                _anim.speed = 1f;
                _anim.SetFloat(HashSpeed, 0f);
                if (!TryCrossFadeState("Target_Lubid_HookedPull", 0.04f))
                    TryCrossFadeState("Target_HookPulled", 0.04f);
            }
        }

        public void TriggerKabayoSlam(Vector3 pushDirXZ, float knockbackMeters = 4.0f, float damage = 25f)
        {
            if (!IsAlive || _inDuel) return;

            Vector3 flatDir = new Vector3(pushDirXZ.x, 0f, pushDirXZ.z);
            if (flatDir.sqrMagnitude < 1e-5f) flatDir = -transform.forward;
            flatDir.y = 0f;
            if (flatDir.sqrMagnitude < 1e-5f) flatDir = Vector3.back;
            flatDir.Normalize();

            // Deal damage FIRST so it triggers hitmarker/flash/sleep-wake cleanly and NEVER interrupts Target_Kabayo_SlamKnockback!
            if (damage > 0.01f)
            {
                ApplyDamage(damage, transform.position + Vector3.up * 0.55f, flatDir);
                if (!IsAlive) return;
            }

            // Face toward Domeng's charge impact so comedic chest-pop airborne recoil aligns 1:1 with travel direction!
            transform.rotation = Quaternion.LookRotation(-flatDir, Vector3.up);

            _kabayoSlamTimer = 1.00f; // 30f @ 30fps
            _kabayoSlideDuration = 0.48f;
            _kabayoSlideTimer = _kabayoSlideDuration;
            _kabayoSlideDist = Mathf.Clamp(knockbackMeters, 0f, 12f);
            _kabayoSlideDir = flatDir;
            _kabayoSlidePrevEase = 0f;
            _kabayoGroundY = transform.position.y;
            _flashTimer = Mathf.Max(_flashTimer, 0.20f);

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                _anim.speed = 1f;
                _anim.SetFloat(HashSpeed, 0f);
                if (!TryCrossFadeState("Target_Kabayo_SlamKnockback", 0.04f))
                    if (!TryCrossFadeState("Target_TumbangPreso_Knockback", 0.04f))
                        TryCrossFadeState("Target_Knockdown", 0.05f);
            }
        }

        public void TriggerPulbosCough(float duration = 0.95f)
        {
            if (!IsAlive || _inDuel) return;
            float dur = Mathf.Max(0.20f, duration);
            bool wasActive = _pulbosCoughTimer > 0f;
            _pulbosCoughTimer = Mathf.Max(_pulbosCoughTimer, dur);

            // Never override higher-priority hard CC (Stun/Knockdown/Sleep/HookedPull/KabayoSlam/Freeze/Blind/Snare!)
            if ((!wasActive || !_pulbosCoughUsedAnimState) &&
                _stunTimer <= 0f && _holensTripTimer <= 0f && _freezeTimer <= 0f && _sleepTimer <= 0f &&
                _knockdownTimer <= 0f && _karilingKnockdownTimer <= 0f && !IsHookPulled && _kabayoSlamTimer <= 0f &&
                _tumbangTimer <= 0f && _blindTimer <= 0f && _snareTimer <= 0f && _dizzyTimer <= 0f &&
                _tetherTimer <= 0f && _jackSlowTimer <= 0f && _garterTripTimer <= 0f)
            {
                _pulbosCoughUsedAnimState = TryCrossFadeState("Target_Pulbos_Cough", 0.08f);
            }
        }

        public void TriggerTumbangKnockback(Vector3 awayDirXZ, float knockbackMeters = 4.0f, float damage = 25f)
        {
            if (!IsAlive || _inDuel) return;

            Vector3 flatDir = new Vector3(awayDirXZ.x, 0f, awayDirXZ.z);
            if (flatDir.sqrMagnitude < 1e-5f) flatDir = -transform.forward;
            flatDir.y = 0f;
            if (flatDir.sqrMagnitude < 1e-5f) flatDir = Vector3.back;
            flatDir.Normalize();

            // Deal damage FIRST so it triggers hitmarker/flash/sleep-wake cleanly and NEVER interrupts the knockback clip!
            if (damage > 0.01f)
            {
                ApplyDamage(damage, transform.position + Vector3.up * 0.55f, flatDir);
                if (!IsAlive) return;
            }

            // Face toward the blast origin so the backward chest-jolt & heel-stumble aligns 1:1 with travel direction!
            transform.rotation = Quaternion.LookRotation(-flatDir, Vector3.up);

            _tumbangTimer = 1.20f;
            _tumbangSlideDuration = 0.48f;
            _tumbangSlideTimer = _tumbangSlideDuration;
            _tumbangSlideDist = Mathf.Clamp(knockbackMeters, 0f, 12f);
            _tumbangSlideDir = flatDir;
            _tumbangSlidePrevEase = 0f;
            _flashTimer = Mathf.Max(_flashTimer, 0.18f);

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                _anim.speed = 1f;
                _anim.SetFloat(HashSpeed, 0f);
                if (!TryCrossFadeState("Target_TumbangPreso_Knockback", 0.04f))
                    TryCrossFadeState("Target_Knockdown", 0.05f);
            }
        }

        public void TriggerReveal(float duration = 3.0f)
        {
            if (!IsAlive || _inDuel) return;
            float dur = Mathf.Max(0.4f, duration);
            _revealTimer = Mathf.Max(_revealTimer, dur);
            _flashTimer = Mathf.Max(_flashTimer, 0.14f);
            PaengVFXFactory.ApplyGagambaReveal(this, dur);
        }

        public void TriggerSlow(float duration, float slowMultiplier)
        {
            if (!IsAlive || _inDuel) return;
            float clamped = Mathf.Clamp(slowMultiplier, 0.15f, 0.95f);
            _genericSlowMul = _genericSlowTimer <= 0f ? clamped : Mathf.Min(_genericSlowMul, clamped);
            _genericSlowTimer = Mathf.Max(_genericSlowTimer, duration);
        }

        public void TriggerJackstoneSlow(float duration = 0.85f, float slowMultiplier = 0.60f)
        {
            if (!IsAlive || _inDuel) return;
            bool wasActive = _jackSlowTimer > 0f;
            _jackSlowTimer = Mathf.Max(_jackSlowTimer, Mathf.Max(0.15f, duration));
            _jackSlowMul = Mathf.Clamp(slowMultiplier, 0.30f, 0.90f);
            if ((!wasActive || !_jackSlowUsedAnimState) &&
                _stunTimer <= 0f && _holensTripTimer <= 0f && _freezeTimer <= 0f && _sleepTimer <= 0f &&
                _knockdownTimer <= 0f && _karilingKnockdownTimer <= 0f && !IsHookPulled && _kabayoSlamTimer <= 0f && _blindTimer <= 0f && _snareTimer <= 0f && _garterTripTimer <= 0f)
            {
                _jackSlowUsedAnimState = TryCrossFadeState("Target_Jackstone_OuchSlow", 0.08f);
            }
        }

        public void TriggerGarterTrip(float duration = 2.0f, float slowMultiplier = 0.60f)
        {
            if (!IsAlive || _inDuel) return;
            float dur = Mathf.Max(0.25f, duration);
            bool wasActive = _garterTripTimer > 0f;
            _garterTripTimer = Mathf.Max(_garterTripTimer, dur);
            _garterTripSlowMul = Mathf.Clamp(slowMultiplier, 0.30f, 0.90f);
            _flashTimer = Mathf.Max(_flashTimer, 0.16f);

            TriggerReveal(dur);
            KikayVFXFactory.ApplyGarterSnapFX(this, dur);

            if ((!wasActive || !_garterTripUsedAnimState) &&
                _stunTimer <= 0f && _holensTripTimer <= 0f && _freezeTimer <= 0f && _sleepTimer <= 0f &&
                _knockdownTimer <= 0f && _karilingKnockdownTimer <= 0f && !IsHookPulled && _kabayoSlamTimer <= 0f && _tumbangTimer <= 0f && _blindTimer <= 0f)
            {
                _garterTripUsedAnimState = TryCrossFadeState("Target_Garter_Tripped", 0.06f);
            }
        }

        public void TriggerKarilingKnockdown(float duration = 1.0f)
        {
            if (!IsAlive || _inDuel) return;
            float dur = Mathf.Max(0.35f, duration);
            _karilingKnockdownTimer = Mathf.Max(_karilingKnockdownTimer, dur);
            _flashTimer = Mathf.Max(_flashTimer, 0.18f);

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                _anim.speed = 1f;
                _anim.SetFloat(HashSpeed, 0f);
                if (!TryCrossFadeState("Target_Kariling_Knockdown", 0.04f))
                    if (!TryCrossFadeState("Target_Knockdown", 0.05f))
                        TryCrossFadeState("Knockout", 0.06f);
            }
        }

        public void CleanseDebuffs()
        {
            _blindTimer = 0f;
            _snareTimer = 0f;
            _snareHitTimer = 0f;
            _tayaTimer = 0f;
            _stunTimer = 0f;
            _stunHitTimer = 0f;
            _holensTripTimer = 0f;
            _inggoMarkTimer = 0f;
            _freezeTimer = 0f;
            _freezeUsedAnimState = false;
            _reviveRiseTimer = 0f;
            _sleepTimer = 0f;
            _dizzyTimer = 0f;
            _dizzyUsedAnimState = false;
            _tetherTimer = 0f;
            _tetherUsedAnimState = false;
            _knockdownTimer = 0f;
            _karilingKnockdownTimer = 0f;
            _knockdownPushTimer = 0f;
            _hookPullTimer = 0f;
            _hookPullStaggerTimer = 0f;
            _kabayoSlamTimer = 0f;
            _kabayoSlideTimer = 0f;
            _kabayoSlidePrevEase = 0f;
            _pulbosCoughTimer = 0f;
            _pulbosCoughUsedAnimState = false;
            _tumbangTimer = 0f;
            _tumbangSlideTimer = 0f;
            _tumbangSlidePrevEase = 0f;
            _revealTimer = 0f;
            _genericSlowTimer = 0f;
            _genericSlowMul = 1.0f;
            _jackSlowTimer = 0f;
            _jackSlowMul = 1.0f;
            _jackSlowUsedAnimState = false;
            _garterTripTimer = 0f;
            _garterTripSlowMul = 1.0f;
            _garterTripUsedAnimState = false;

            if (_blindStars != null) { Destroy(_blindStars); _blindStars = null; }
            if (_snareLassoFx != null) { Destroy(_snareLassoFx); _snareLassoFx = null; }
            if (_stunHaloFx != null) { Destroy(_stunHaloFx); _stunHaloFx = null; }
            OriangVFXFactory.ClearJackSlowFX(this);
            PaengVFXFactory.ClearGagambaReveal(this);
            KikayVFXFactory.ClearGarterSnapFX(this);
            TereVFXFactory.ClearSleepZzzHalo(this);
            TereVFXFactory.ClearDizzyHeadSpiral(this);

            if (_anim != null) _anim.speed = 1f;
            if (IsAlive && !_inDuel)
            {
                Vector3 p = transform.position;
                p.y = _originPos.y;
                transform.position = p;
                TryCrossFadeState("Idle", 0.10f);
            }
        }

        public void SetFallenState(float fallenWindowSeconds = 18.0f)
        {
            isFallenAllyDummy = true;
            CurrentHp = 0f;
            DisplayHpTrail = 0f;
            RespawnRemaining = Mathf.Max(2.0f, fallenWindowSeconds);
            CleanseDebuffs();
            SetVisualActive(true);
            if (_anim != null && _anim.isActiveAndEnabled)
            {
                _anim.speed = 1f;
                _anim.SetBool(HashIsKnockout, true);
                TryCrossFadeState("Knockout", 0.05f);
            }
        }

        public void ReviveFromFallen(float hpFraction)
        {
            float frac = Mathf.Clamp(hpFraction, 0.05f, 1.0f);
            CurrentHp = Mathf.Clamp(maxHp * frac, 1f, maxHp);
            DisplayHpTrail = CurrentHp;
            RespawnRemaining = 0f;
            _flashTimer = 0.22f;
            CleanseDebuffs();
            SetVisualActive(true);
            if (_anim != null && _anim.isActiveAndEnabled)
            {
                _anim.speed = 1f;
                _anim.SetBool(HashIsKnockout, false);
                _anim.SetFloat(HashSpeed, 0f);
                if (TryCrossFadeState("Target_Sili_ReviveRise", 0.06f))
                    _reviveRiseTimer = 1.08f;
                else
                    TryCrossFadeState("Idle", 0.12f);
            }
        }

        public void ReviveFromFallenLangitLupa()
        {
            CurrentHp = maxHp; // Full 100% HP & no armor!
            DisplayHpTrail = maxHp;
            RespawnRemaining = 0f;
            _flashTimer = 0.28f;
            CleanseDebuffs();
            SetVisualActive(true);
            if (_anim != null && _anim.isActiveAndEnabled)
            {
                _anim.speed = 1f;
                _anim.SetBool(HashIsKnockout, false);
                _anim.SetFloat(HashSpeed, 0f);
                if (TryCrossFadeState("Target_LangitLupa_LiftRevive", 0.06f))
                    _reviveRiseTimer = 1.48f;
                else
                    TryCrossFadeState("Idle", 0.12f);
            }
        }

        public void EnterDuelLock()
        {
            _inDuel = true;
            CleanseDebuffs();
            if (_anim != null && _anim.isActiveAndEnabled)
            {
                _anim.cullingMode = AnimatorCullingMode.AlwaysAnimate;
                _anim.SetBool(HashIsKnockout, false);
                _anim.SetFloat(HashSpeed, 0f);
                _anim.SetBool(HashIsGrounded, true);
            }
        }

        public void PlayDuelState(string stateName, float fade = 0.10f)
        {
            if (_anim != null && _anim.isActiveAndEnabled)
                _anim.CrossFadeInFixedTime(stateName, fade, 0, 0f);
        }

        public void PlayDuelKnockout()
        {
            if (_anim != null && _anim.isActiveAndEnabled)
            {
                _anim.SetBool(HashIsKnockout, true);
                _anim.CrossFadeInFixedTime("Knockout", 0.04f, 0, 0f);
            }
        }

        /// <summary>
        /// 1:1 Blender V3 3D Voronoi Impact Glitch fracture pulse on ToonCharacterURP renderers during KO!
        /// </summary>
        public void SetVoronoiGlitchPhase(float phase01)
        {
            float p = Mathf.Clamp01(phase01);
            if (p <= 0.001f && _lastGlitchPhase <= 0.001f && _lastGlitchPhase >= 0f) return;
            _lastGlitchPhase = p;
            if (_rends == null || _rends.Length == 0) RefreshCaches();
            if (_glitchMpb == null) _glitchMpb = new MaterialPropertyBlock();
            _glitchMpb.SetFloat(PropPikoPhaseFactor, p);
            _glitchMpb.SetFloat(PropPikoPhaseOriginY, transform.position.y);
            for (int i = 0; i < _rends.Length; i++)
            {
                var r = _rends[i];
                if (r == null) continue;
                bool isFx = false;
                for (Transform pt = r.transform; pt != null && pt != transform; pt = pt.parent)
                {
                    if (pt.name.StartsWith("FX_")) { isFx = true; break; }
                }
                if (isFx) continue;
                var sm = r.sharedMaterial;
                if (sm != null && sm.HasProperty(PropPikoPhaseFactor))
                    r.SetPropertyBlock(p > 0.001f ? _glitchMpb : null);
            }
        }

        public void ExitDuelLock(bool wasKnockedOut)
        {
            _inDuel = false;
            SetVoronoiGlitchPhase(0f);
            if (_anim != null && _anim.isActiveAndEnabled)
            {
                _anim.cullingMode = AnimatorCullingMode.CullUpdateTransforms;
                _anim.SetBool(HashIsKnockout, false);
                _anim.CrossFadeInFixedTime("Idle", 0.14f, 0, 0f);
            }
            // Keep duel opponent visible and recover cleanly back to full HP (never turn kids invisible after a duel!)
            CurrentHp = maxHp;
            DisplayHpTrail = maxHp;
            SetVisualActive(true);
            _originPos = transform.position;
        }

        public void TakeDamage(float dmg, Vector3 hitPoint = default, Vector3 hitDir = default)
        {
            ApplyDamage(dmg, hitPoint, hitDir);
        }

        public void ApplyDamage(float dmg, Vector3 hitPoint, Vector3 hitDir, int attackerTeam = 0, string attackerName = null, YoungstarHeroId attackerHero = YoungstarHeroId.C01_Narda)
        {
            if (!IsAlive || _inDuel) return;
            if (isMatchBot && attackerTeam == teamId) return; // Friendly fire protection in matches!

            float prevHp = CurrentHp;
            CurrentHp = Mathf.Max(0f, CurrentHp - dmg);
            float actualDmg = prevHp - CurrentHp;
            _flashTimer = 0.12f;

            // Wake-on-damage for Tere's Rubber Band Lullaby sleep (clears SleepZzzHalo & plays crisp wake pop immediately!)
            if (dmg > 0.01f && IsGomaAsleep)
            {
                WakeFromSleep(playWakePopAudio: CurrentHp > 0.01f);
            }

            bool killed = CurrentHp <= 0.01f;
            bool isPlayerAttacker = attackerTeam == 0 && (string.IsNullOrEmpty(attackerName) || attackerName.StartsWith("YOU"));
            if (isPlayerAttacker)
            {
                PlaytestHitmarker.Trigger(killed ? new Color(1.0f, 0.30f, 0.24f) : new Color(1.0f, 0.90f, 0.36f), killed);
                if (KalyeahMatchManager.Instance != null)
                    KalyeahMatchManager.Instance.RecordPlayerDamage(actualDmg);
            }

            if (killed)
            {
                CleanseDebuffs();
                if (isMatchBot && KalyeahMatchManager.Instance != null)
                {
                    string killer = string.IsNullOrEmpty(attackerName)
                        ? (attackerTeam == 0 ? "YOU" : "KEEPER")
                        : attackerName;
                    KalyeahMatchManager.Instance.NotifyBotEliminated(this, attackerTeam, killer, attackerHero);
                }

                if (isFallenAllyDummy)
                {
                    RespawnRemaining = 18.0f;
                    SetVisualActive(true);
                    if (_anim != null && _anim.isActiveAndEnabled)
                    {
                        _anim.speed = 1f;
                        _anim.SetBool(HashIsKnockout, true);
                        TryCrossFadeState("Knockout", 0.05f);
                    }
                }
                else if (isMatchBot)
                {
                    RespawnRemaining = 4.5f;
                    _aiKoHideAt = Time.time + 1.15f;
                    if (_cols != null)
                    {
                        for (int ci = 0; ci < _cols.Length; ci++)
                            if (_cols[ci] != null) _cols[ci].enabled = false;
                    }
                    if (_anim != null && _anim.isActiveAndEnabled)
                    {
                        _anim.speed = 1f;
                        _anim.SetBool(HashIsKnockout, true);
                        TryCrossFadeState("Knockout", 0.05f);
                    }
                }
                else
                {
                    RespawnRemaining = 4.0f;
                    SetVisualActive(false);
                }
            }
        }

        private void SetVisualActive(bool active)
        {
            if (_rends != null)
            {
                for (int i = 0; i < _rends.Length; i++)
                    if (_rends[i] != null) _rends[i].enabled = active;
            }
            if (_cols != null)
            {
                for (int i = 0; i < _cols.Length; i++)
                    if (_cols[i] != null) _cols[i].enabled = active;
            }
        }

        private void Update()
        {
            if (IsAlive)
            {
                DisplayHpTrail = Mathf.MoveTowards(DisplayHpTrail, CurrentHp, Time.deltaTime * 48f);

                if (_inDuel) return;

                if (_inggoMarkTimer > 0f)
                    _inggoMarkTimer = Mathf.Max(0f, _inggoMarkTimer - Time.deltaTime);
                if (_revealTimer > 0f)
                    _revealTimer = Mathf.Max(0f, _revealTimer - Time.deltaTime);
                if (_tayaTimer > 0f)
                    _tayaTimer = Mathf.Max(0f, _tayaTimer - Time.deltaTime);
                if (_genericSlowTimer > 0f)
                {
                    _genericSlowTimer = Mathf.Max(0f, _genericSlowTimer - Time.deltaTime);
                    if (_genericSlowTimer <= 0f) _genericSlowMul = 1.0f;
                }
                bool tetherExpiredThisFrame = false;
                if (_tetherTimer > 0f)
                {
                    _tetherTimer = Mathf.Max(0f, _tetherTimer - Time.deltaTime);
                    if (_tetherTimer <= 0f) tetherExpiredThisFrame = true;
                }

                // Shared displacement / hard CC priority: Kabayo Slam -> Tumbang Knockback -> Hook Pull -> Knockdown -> Freeze -> Sleep -> Stun -> Blind
                if (_kabayoSlamTimer > 0f)
                {
                    _kabayoSlamTimer = Mathf.Max(0f, _kabayoSlamTimer - Time.deltaTime);
                    if (_kabayoSlideTimer > 0f)
                    {
                        _kabayoSlideTimer = Mathf.Max(0f, _kabayoSlideTimer - Time.deltaTime);
                        float u = 1f - (_kabayoSlideTimer / Mathf.Max(0.01f, _kabayoSlideDuration));
                        // Crisp cubic ease-out deceleration + playful 0.25m rubbery bounce hop arc!
                        float ease = 1f - Mathf.Pow(1f - u, 3f);
                        float deltaDist = Mathf.Max(0f, (ease - _kabayoSlidePrevEase) * _kabayoSlideDist);
                        _kabayoSlidePrevEase = ease;

                        Vector3 nextPos = transform.position;
                        if (deltaDist > 0.0005f)
                        {
                            int wallMask = (1 << 0) | (1 << 8) | (1 << 10) | (1 << 16);
                            Vector3 probeOrigin = new Vector3(transform.position.x, _kabayoGroundY + 0.50f, transform.position.z);
                            float allowed = deltaDist;
                            if (Physics.SphereCast(probeOrigin, 0.28f, _kabayoSlideDir, out RaycastHit wHit, deltaDist + 0.14f, wallMask, QueryTriggerInteraction.Ignore))
                            {
                                if (wHit.collider == null || wHit.collider.GetComponentInParent<BlendTargetBot>() == null)
                                {
                                    allowed = Mathf.Max(0f, wHit.distance - 0.14f);
                                    if (allowed <= 0.002f)
                                        _kabayoSlideTimer = 0f;
                                }
                            }
                            nextPos += _kabayoSlideDir * allowed;
                        }

                        int groundMask = (1 << 0) | (1 << 8) | (1 << 10);
                        if (Physics.Raycast(new Vector3(nextPos.x, _kabayoGroundY + 1.25f, nextPos.z), Vector3.down, out RaycastHit gHit, 3.2f, groundMask, QueryTriggerInteraction.Ignore))
                            _kabayoGroundY = gHit.point.y;

                        float hopY = _kabayoSlideTimer > 0f ? Mathf.Sin(u * Mathf.PI) * 0.25f : 0f;
                        nextPos.y = _kabayoGroundY + hopY;
                        transform.position = nextPos;
                        _originPos = new Vector3(nextPos.x, _kabayoGroundY, nextPos.z);
                    }
                    else
                    {
                        Vector3 settled = transform.position;
                        settled.y = _kabayoGroundY;
                        transform.position = settled;
                        _originPos = settled;
                    }

                    if (_anim != null) _anim.SetFloat(HashSpeed, 0f);
                    if (_kabayoSlamTimer <= 0f)
                    {
                        Vector3 settled = transform.position;
                        settled.y = _kabayoGroundY;
                        transform.position = settled;
                        _originPos = settled;
                        TryCrossFadeState("Idle", 0.14f);
                    }
                    TickDamageFlash();
                    return;
                }

                if (_tumbangTimer > 0f)
                {
                    _tumbangTimer = Mathf.Max(0f, _tumbangTimer - Time.deltaTime);
                    if (_tumbangSlideTimer > 0f)
                    {
                        _tumbangSlideTimer = Mathf.Max(0f, _tumbangSlideTimer - Time.deltaTime);
                        float u = 1f - (_tumbangSlideTimer / Mathf.Max(0.01f, _tumbangSlideDuration));
                        // Crisp cubic ease-out deceleration (snappy initial blast -> braking heel-skid!)
                        float ease = 1f - Mathf.Pow(1f - u, 3f);
                        float deltaDist = Mathf.Max(0f, (ease - _tumbangSlidePrevEase) * _tumbangSlideDist);
                        _tumbangSlidePrevEase = ease;

                        if (deltaDist > 0.0005f)
                        {
                            int wallMask = (1 << 0) | (1 << 8) | (1 << 10) | (1 << 16);
                            Vector3 probeOrigin = transform.position + Vector3.up * 0.50f;
                            float allowed = deltaDist;
                            if (Physics.SphereCast(probeOrigin, 0.28f, _tumbangSlideDir, out RaycastHit wHit, deltaDist + 0.14f, wallMask, QueryTriggerInteraction.Ignore))
                            {
                                if (wHit.collider == null || wHit.collider.GetComponentInParent<BlendTargetBot>() == null)
                                {
                                    allowed = Mathf.Max(0f, wHit.distance - 0.14f);
                                    if (allowed <= 0.002f)
                                        _tumbangSlideTimer = 0f; // Stopped cleanly against BRANCH wall / Bahay fort!
                                }
                            }

                            Vector3 nextPos = transform.position + _tumbangSlideDir * allowed;
                            int groundMask = (1 << 0) | (1 << 8) | (1 << 10);
                            if (Physics.Raycast(nextPos + Vector3.up * 1.15f, Vector3.down, out RaycastHit gHit, 2.8f, groundMask, QueryTriggerInteraction.Ignore))
                                nextPos.y = gHit.point.y;
                            else
                                nextPos.y = _originPos.y;
                            transform.position = nextPos;
                            _originPos = nextPos;
                        }
                    }

                    if (_anim != null) _anim.SetFloat(HashSpeed, 0f);
                    if (_tumbangTimer <= 0f)
                    {
                        _originPos = transform.position;
                        TryCrossFadeState("Idle", 0.14f);
                    }
                    TickDamageFlash();
                    return;
                }

                if (_hookPullTimer > 0f || _hookPullStaggerTimer > 0f)
                {
                    if (_hookPullTimer > 0f)
                    {
                        _hookPullTimer = Mathf.Max(0f, _hookPullTimer - Time.deltaTime);
                        float u = 1f - (_hookPullTimer / Mathf.Max(0.01f, _hookPullDuration));
                        float smooth = u * u * (3f - 2f * u);
                        Vector3 p = Vector3.Lerp(_hookPullStart, _hookPullEnd, smooth);
                        int groundMask = (1 << 0) | (1 << 8) | (1 << 10);
                        if (Physics.Raycast(p + Vector3.up * 1.25f, Vector3.down, out RaycastHit gHit, 3.2f, groundMask, QueryTriggerInteraction.Ignore))
                            p.y = gHit.point.y;
                        else
                            p.y = Mathf.Lerp(_hookPullStart.y, _hookPullEnd.y, smooth);
                        transform.position = p;
                        if (_hookPullTimer <= 0f)
                        {
                            transform.position = _hookPullEnd;
                            _originPos = _hookPullEnd;
                        }
                    }
                    else
                    {
                        _hookPullStaggerTimer = Mathf.Max(0f, _hookPullStaggerTimer - Time.deltaTime);
                        if (_hookPullStaggerTimer <= 0f)
                        {
                            transform.position = _hookPullEnd;
                            _originPos = _hookPullEnd;
                            TryCrossFadeState("Idle", 0.12f);
                        }
                    }
                    if (_anim != null) _anim.SetFloat(HashSpeed, 0f);
                    TickDamageFlash();
                    return;
                }

                if (_karilingKnockdownTimer > 0f)
                {
                    _karilingKnockdownTimer = Mathf.Max(0f, _karilingKnockdownTimer - Time.deltaTime);
                    if (_anim != null) _anim.SetFloat(HashSpeed, 0f);
                    if (_karilingKnockdownTimer <= 0f)
                    {
                        Vector3 p = transform.position;
                        p.y = _originPos.y;
                        transform.position = p;
                        TryCrossFadeState("Idle", 0.14f);
                    }
                    TickDamageFlash();
                    return;
                }

                if (_knockdownTimer > 0f)
                {
                    _knockdownTimer = Mathf.Max(0f, _knockdownTimer - Time.deltaTime);
                    if (_knockdownPushTimer > 0f)
                    {
                        _knockdownPushTimer = Mathf.Max(0f, _knockdownPushTimer - Time.deltaTime);
                        float u = 1f - (_knockdownPushTimer / Mathf.Max(0.01f, _knockdownPushDuration));
                        float ease = 1f - (1f - u) * (1f - u);
                        Vector3 p = Vector3.Lerp(_knockdownStartPos, _knockdownEndPos, ease);
                        p.y = _originPos.y + Mathf.Sin(u * Mathf.PI) * Mathf.Min(0.32f, _knockdownPushDist * 0.08f);
                        transform.position = p;
                        if (_knockdownPushTimer <= 0f)
                        {
                            transform.position = _knockdownEndPos;
                            _originPos = _knockdownEndPos;
                        }
                    }
                    if (_anim != null) _anim.SetFloat(HashSpeed, 0f);
                    if (_knockdownTimer <= 0f)
                    {
                        Vector3 p = transform.position;
                        p.y = _originPos.y;
                        transform.position = p;
                        TryCrossFadeState("Idle", 0.14f);
                    }
                    TickDamageFlash();
                    return;
                }

                if (_reviveRiseTimer > 0f)
                {
                    _reviveRiseTimer = Mathf.Max(0f, _reviveRiseTimer - Time.deltaTime);
                    if (_anim != null && _anim.isActiveAndEnabled)
                    {
                        _anim.speed = 1f;
                        _anim.SetFloat(HashSpeed, 0f);
                    }
                    TickDamageFlash();
                    return;
                }

                if (_freezeTimer > 0f)
                {
                    _freezeTimer = Mathf.Max(0f, _freezeTimer - Time.deltaTime);
                    if (_anim != null && _anim.isActiveAndEnabled)
                    {
                        if (_freezeUsedAnimState)
                        {
                            _anim.speed = 1f;
                            _anim.SetFloat(HashSpeed, 0f);
                        }
                        else
                        {
                            _anim.speed = 0f;
                        }
                    }
                    if (_freezeTimer <= 0f)
                    {
                        if (_anim != null) _anim.speed = 1f;
                        if (_freezeUsedAnimState)
                        {
                            _freezeUsedAnimState = false;
                            TryCrossFadeState("Idle", 0.14f);
                        }
                    }
                    TickDamageFlash();
                    return;
                }
                else if (_anim != null && _anim.speed < 0.01f)
                {
                    _anim.speed = 1f;
                }

                if (_sleepTimer > 0f)
                {
                    _sleepTimer = Mathf.Max(0f, _sleepTimer - Time.deltaTime);
                    if (_anim != null) _anim.SetFloat(HashSpeed, 0f);
                    if (_sleepTimer <= 0f)
                    {
                        TereVFXFactory.ClearSleepZzzHalo(this);
                        TryCrossFadeState("Idle", 0.14f);
                    }
                    TickDamageFlash();
                    return;
                }

                if (_stunTimer > 0f)
                {
                    _stunTimer -= Time.deltaTime;
                    if (_stunHaloFx != null) _stunHaloFx.transform.Rotate(0f, 240f * Time.deltaTime, 0f);
                    if (_stunHitTimer > 0f)
                    {
                        _stunHitTimer -= Time.deltaTime;
                        float uHit = 1f - Mathf.Clamp01(_stunHitTimer / Mathf.Max(0.05f, _stunHitDuration));
                        float lift = uHit < 0.65f ? Mathf.Sin((uHit / 0.65f) * Mathf.PI) * _stunLiftHeight : 0f;
                        Vector3 p = transform.position;
                        p.y = _stunBaseY + lift;
                        transform.position = p;
                        if (_stunHitTimer <= 0f && _stunTimer > 0f)
                            TryCrossFadeState("Target_LuksongBaka_StunLoop", 0.08f);
                    }
                    if (_anim != null) _anim.SetFloat(HashSpeed, 0f);
                    if (_stunTimer <= 0f)
                    {
                        Vector3 p = transform.position; p.y = _originPos.y; transform.position = p;
                        if (_stunHaloFx != null) { Destroy(_stunHaloFx); _stunHaloFx = null; }
                        TryCrossFadeState("Idle", 0.14f);
                    }
                    TickDamageFlash();
                    return;
                }

                if (_holensTripTimer > 0f)
                {
                    _holensTripTimer = Mathf.Max(0f, _holensTripTimer - Time.deltaTime);
                    if (_anim != null) _anim.SetFloat(HashSpeed, 0f);
                    if (_holensTripTimer <= 0f)
                    {
                        TryCrossFadeState("Idle", 0.12f);
                    }
                    TickDamageFlash();
                    return;
                }

                if (_blindTimer > 0f)
                {
                    _blindTimer -= Time.deltaTime;
                    if (_blindStars != null) _blindStars.transform.Rotate(0f, 220f * Time.deltaTime, 0f);
                    if (_anim != null) _anim.SetFloat(HashSpeed, 0f);
                    if (_blindTimer <= 0f)
                    {
                        if (_blindStars != null) { Destroy(_blindStars); _blindStars = null; }
                        if (_anim != null && _anim.isActiveAndEnabled) _anim.CrossFadeInFixedTime("Idle", 0.14f, 0, 0f);
                    }
                    TickDamageFlash();
                    return;
                }

                bool snaredNow = _snareTimer > 0f;
                if (snaredNow)
                {
                    _snareTimer -= Time.deltaTime;
                    if (_snareHitTimer > 0f)
                    {
                        _snareHitTimer -= Time.deltaTime;
                        if (_snareHitTimer <= 0f && _snareTimer > 0f && _anim != null && _anim.isActiveAndEnabled)
                        {
                            bool isPatrol = moveMode == TargetBotMoveMode.StrafePatrol;
                            _snareWasMoving = isPatrol;
                            _anim.CrossFadeInFixedTime(isPatrol ? "Target_LuksongLubid_SnaredHobbleWalk" : "Target_LuksongLubid_SnaredSlowLoop", 0.10f, 0, 0f);
                        }
                    }
                    if (_snareTimer <= 0f)
                    {
                        snaredNow = false;
                        if (_snareLassoFx != null) { Destroy(_snareLassoFx); _snareLassoFx = null; }
                        if (_anim != null && _anim.isActiveAndEnabled) _anim.CrossFadeInFixedTime("Idle", 0.14f, 0, 0f);
                    }
                }

                bool dizzyNow = _dizzyTimer > 0f;
                if (dizzyNow)
                {
                    _dizzyTimer = Mathf.Max(0f, _dizzyTimer - Time.deltaTime);
                    transform.Rotate(0f, Mathf.Sin(Time.time * 9.5f) * 48f * Time.deltaTime, 0f);
                    if (!_dizzyUsedAnimState && !snaredNow)
                        _dizzyUsedAnimState = TryCrossFadeState("Target_Trumpo_Dizzy", 0.06f);
                    if (_dizzyTimer <= 0f)
                    {
                        dizzyNow = false;
                        TereVFXFactory.ClearDizzyHeadSpiral(this);
                        if (_dizzyUsedAnimState)
                        {
                            _dizzyUsedAnimState = false;
                            TryCrossFadeState("Idle", 0.14f);
                        }
                    }
                }

                bool tetheredNow = _tetherTimer > 0f;
                if (tetheredNow)
                {
                    if (!_tetherUsedAnimState && !snaredNow && !dizzyNow)
                        _tetherUsedAnimState = TryCrossFadeState("Target_Kwak_Tethered", 0.06f);
                }
                else if (tetherExpiredThisFrame || _tetherUsedAnimState)
                {
                    if (_tetherUsedAnimState)
                    {
                        _tetherUsedAnimState = false;
                        if (!snaredNow && !dizzyNow && _jackSlowTimer <= 0f && _garterTripTimer <= 0f)
                            TryCrossFadeState("Idle", 0.14f);
                    }
                }

                bool jackSlowNow = _jackSlowTimer > 0f;
                if (jackSlowNow)
                {
                    _jackSlowTimer = Mathf.Max(0f, _jackSlowTimer - Time.deltaTime);
                    if (!_jackSlowUsedAnimState && !snaredNow && !dizzyNow && !tetheredNow && _garterTripTimer <= 0f)
                        _jackSlowUsedAnimState = TryCrossFadeState("Target_Jackstone_OuchSlow", 0.08f);
                    if (_jackSlowTimer <= 0f)
                    {
                        jackSlowNow = false;
                        _jackSlowMul = 1.0f;
                        if (_jackSlowUsedAnimState)
                        {
                            _jackSlowUsedAnimState = false;
                            TryCrossFadeState("Idle", 0.14f);
                        }
                    }
                }

                bool garterTripNow = _garterTripTimer > 0f;
                if (garterTripNow)
                {
                    _garterTripTimer = Mathf.Max(0f, _garterTripTimer - Time.deltaTime);
                    if (!_garterTripUsedAnimState && !snaredNow && !dizzyNow && !tetheredNow)
                        _garterTripUsedAnimState = TryCrossFadeState("Target_Garter_Tripped", 0.06f);
                    if (_garterTripTimer <= 0f)
                    {
                        garterTripNow = false;
                        _garterTripSlowMul = 1.0f;
                        if (_garterTripUsedAnimState)
                        {
                            _garterTripUsedAnimState = false;
                            TryCrossFadeState("Idle", 0.14f);
                        }
                    }
                }

                bool pulbosCoughNow = _pulbosCoughTimer > 0f;
                if (pulbosCoughNow)
                {
                    _pulbosCoughTimer = Mathf.Max(0f, _pulbosCoughTimer - Time.deltaTime);
                    if (!_pulbosCoughUsedAnimState && !snaredNow && !dizzyNow && !tetheredNow && !jackSlowNow && !garterTripNow)
                        _pulbosCoughUsedAnimState = TryCrossFadeState("Target_Pulbos_Cough", 0.08f);
                    if (_pulbosCoughTimer <= 0f)
                    {
                        pulbosCoughNow = false;
                        if (_pulbosCoughUsedAnimState)
                        {
                            _pulbosCoughUsedAnimState = false;
                            if (!snaredNow && !dizzyNow && !tetheredNow && !jackSlowNow && !garterTripNow)
                                TryCrossFadeState("Idle", 0.14f);
                        }
                    }
                }

                if (moveMode == TargetBotMoveMode.MatchCombatAI)
                {
                    float speedMul = (snaredNow ? _snareSlowMul : 1.0f)
                                   * (_tayaTimer > 0f ? _tayaSlowMul : 1.0f)
                                   * (_genericSlowTimer > 0f ? _genericSlowMul : 1.0f)
                                   * (jackSlowNow ? _jackSlowMul : 1.0f)
                                   * (garterTripNow ? _garterTripSlowMul : 1.0f)
                                   * (pulbosCoughNow ? 0.78f : 1.0f)
                                   * (tetheredNow ? 0.35f : 1.0f)
                                   * (dizzyNow ? 0.55f : 1.0f);
                    TickMatchCombatAI(speedMul, snaredNow, dizzyNow, tetheredNow, jackSlowNow, garterTripNow, pulbosCoughNow);
                }
                else if (moveMode == TargetBotMoveMode.StrafePatrol)
                {
                    float speedMul = (snaredNow ? _snareSlowMul : 1.0f)
                                   * (_tayaTimer > 0f ? _tayaSlowMul : 1.0f)
                                   * (_genericSlowTimer > 0f ? _genericSlowMul : 1.0f)
                                   * (jackSlowNow ? _jackSlowMul : 1.0f)
                                   * (garterTripNow ? _garterTripSlowMul : 1.0f)
                                   * (pulbosCoughNow ? 0.78f : 1.0f)
                                   * (tetheredNow ? 0.35f : 1.0f)
                                   * (dizzyNow ? 0.55f : 1.0f);
                    _strafePhase += Time.deltaTime * 1.45f * speedMul;
                    float offset = Mathf.Sin(_strafePhase) * 2.1f;
                    Vector3 prev = transform.position;
                    Vector3 next = _originPos + _strafeAxis * offset;
                    if (tetheredNow)
                        next = ClampToTether(next);
                    transform.position = next;
                    float spd = (next - prev).magnitude / Mathf.Max(0.001f, Time.deltaTime);
                    if (snaredNow && _snareHitTimer <= 0f && !_snareWasMoving && _anim != null && _anim.isActiveAndEnabled)
                    {
                        _snareWasMoving = true;
                        _anim.CrossFadeInFixedTime("Target_LuksongLubid_SnaredHobbleWalk", 0.10f, 0, 0f);
                    }
                    if (_anim != null && !snaredNow &&
                        !(dizzyNow && _dizzyUsedAnimState) &&
                        !(tetheredNow && _tetherUsedAnimState) &&
                        !(jackSlowNow && _jackSlowUsedAnimState) &&
                        !(garterTripNow && _garterTripUsedAnimState) &&
                        !(pulbosCoughNow && _pulbosCoughUsedAnimState))
                    {
                        _anim.SetBool(HashIsGrounded, true);
                        _anim.SetFloat(HashSpeed, Mathf.Clamp(spd, 0f, 3.0f));
                    }
                }
                else
                {
                    if (tetheredNow)
                        transform.position = ClampToTether(transform.position);
                    if (snaredNow && _snareHitTimer <= 0f && _snareWasMoving && _anim != null && _anim.isActiveAndEnabled)
                    {
                        _snareWasMoving = false;
                        _anim.CrossFadeInFixedTime("Target_LuksongLubid_SnaredSlowLoop", 0.10f, 0, 0f);
                    }
                    if (_anim != null && !snaredNow &&
                        !(dizzyNow && _dizzyUsedAnimState) &&
                        !(tetheredNow && _tetherUsedAnimState) &&
                        !(jackSlowNow && _jackSlowUsedAnimState) &&
                        !(garterTripNow && _garterTripUsedAnimState) &&
                        !(pulbosCoughNow && _pulbosCoughUsedAnimState))
                    {
                        _anim.SetBool(HashIsGrounded, true);
                        _anim.SetFloat(HashSpeed, 0f);
                    }
                }

                TickDamageFlash();
            }
            else
            {
                if (isMatchBot && _aiKoHideAt > 0f && Time.time >= _aiKoHideAt)
                {
                    _aiKoHideAt = 0f;
                    SetVisualActive(false);
                }
                RespawnRemaining -= Time.deltaTime;
                if (RespawnRemaining <= 0f)
                {
                    CurrentHp = maxHp;
                    DisplayHpTrail = maxHp;
                    _aiKoHideAt = 0f;
                    if (isMatchBot)
                    {
                        transform.position = matchSpawnPos;
                        transform.rotation = Quaternion.Euler(0f, matchSpawnYaw, 0f);
                        _originPos = matchSpawnPos;
                        _aiWaypointIdx = -1;
                        _aiReverseRoute = false;
                        assignedLane = Random.Range(0, 3);
                        _aiNextShotAt = Time.time + Random.Range(1.0f, 1.8f);
                    }
                    else
                    {
                        transform.position = _originPos;
                    }
                    SetVisualActive(true);
                    if (_anim != null && _anim.isActiveAndEnabled)
                    {
                        _anim.speed = 1f;
                        _anim.SetBool(HashIsKnockout, false);
                        _anim.CrossFadeInFixedTime("Idle", 0.08f, 0, 0f);
                    }
                }
            }
        }

        private void TickMatchCombatAI(
            float speedMul,
            bool snaredNow,
            bool dizzyNow,
            bool tetheredNow,
            bool jackSlowNow,
            bool garterTripNow,
            bool pulbosCoughNow)
        {
            if (KalyeahMatchManager.IsGameplayBlocked)
            {
                if (_anim != null && _anim.isActiveAndEnabled)
                {
                    _anim.SetBool(HashIsGrounded, true);
                    _anim.SetFloat(HashSpeed, 0f);
                }
                return;
            }

            float dt = Time.deltaTime;
            int wallMask = (1 << 8) | (1 << 10) | (1 << 16);
            int groundMask = (1 << 0) | (1 << 8) | (1 << 10);
            int losMask = (1 << 8) | (1 << 10);

            // 1. Acquire closest visible opposing combatant within 25m
            Vector3 myEye = transform.position + Vector3.up * 0.72f;
            Vector3 bestTargetPos = Vector3.zero;
            bool hasTarget = false;
            float bestTargetDist = 25.5f;

            if (teamId != 0)
            {
                var player = Blend12HeroSwitcher.Instance != null ? Blend12HeroSwitcher.Instance.ActiveController : null;
                if (player != null && player.IsAlive && (player.nardaSkills == null || !player.nardaSkills.IsDuelActive))
                {
                    // Respect Karding's Tagu-Taguan cloak!
                    bool playerCloaked = player.kardingSkills != null && player.kardingSkills.IsCloaked;
                    Vector3 pEye = player.transform.position + Vector3.up * 0.58f;
                    float pd = Vector3.Distance(myEye, pEye);
                    if ((!playerCloaked || pd < 4.5f) && pd < bestTargetDist)
                    {
                        Vector3 dir = (pEye - myEye) / Mathf.Max(0.01f, pd);
                        if (!Physics.Raycast(myEye, dir, pd - 0.35f, losMask, QueryTriggerInteraction.Ignore))
                        {
                            bestTargetDist = pd;
                            bestTargetPos = player.transform.position;
                            hasTarget = true;
                        }
                    }
                }
            }

            for (int i = 0; i < AllActive.Count; i++)
            {
                var other = AllActive[i];
                if (other == null || other == this || !other.IsAlive || other.IsInDuel || other.teamId == teamId) continue;
                Vector3 oEye = other.transform.position + Vector3.up * 0.58f;
                float od = Vector3.Distance(myEye, oEye);
                if (od >= bestTargetDist) continue;
                Vector3 dir = (oEye - myEye) / Mathf.Max(0.01f, od);
                if (!Physics.Raycast(myEye, dir, od - 0.35f, losMask, QueryTriggerInteraction.Ignore))
                {
                    bestTargetDist = od;
                    bestTargetPos = other.transform.position;
                    hasTarget = true;
                }
            }

            Vector3 moveDir = Vector3.zero;
            float wishSpeed = 0f;
            Vector3 lookDir = transform.forward;

            if (hasTarget)
            {
                Vector3 toT = bestTargetPos - transform.position;
                toT.y = 0f;
                if (toT.sqrMagnitude > 0.001f) lookDir = toT.normalized;

                if (Time.time >= _aiStrafeFlipAt)
                {
                    _aiStrafeSign = -_aiStrafeSign;
                    _aiStrafeFlipAt = Time.time + Random.Range(1.35f, 2.65f);
                }

                Vector3 right = Vector3.Cross(Vector3.up, lookDir).normalized;
                Vector3 strafe = right * _aiStrafeSign;
                if (bestTargetDist > 13.5f)
                    moveDir = (lookDir * 0.72f + strafe * 0.55f).normalized;
                else if (bestTargetDist < 5.2f)
                    moveDir = (-lookDir * 0.65f + strafe * 0.75f).normalized;
                else
                    moveDir = strafe;

                wishSpeed = 3.25f * speedMul;

                // Fire pooled Tirador pebbles with difficulty-calibrated cadence & spread!
                if (Time.time >= _aiNextShotAt)
                {
                    float fireInterval = 1.18f;
                    float spreadDeg = 3.2f;
                    float shotDmg = 11f;
                    if (KalyeahMatchManager.Instance != null)
                        KalyeahMatchManager.Instance.GetBotCombatTuning(out fireInterval, out spreadDeg, out shotDmg);

                    if (_aiBurstLeft > 0)
                    {
                        _aiBurstLeft--;
                        _aiNextShotAt = Time.time + 0.22f;
                        spreadDeg *= 1.15f;
                    }
                    else
                    {
                        if (Time.time >= _aiNextBurstAt)
                        {
                            _aiBurstLeft = 2;
                            _aiNextBurstAt = Time.time + Random.Range(7.5f, 11.5f);
                            _aiNextShotAt = Time.time + 0.22f;
                        }
                        else
                        {
                            _aiNextShotAt = Time.time + fireInterval * Random.Range(0.82f, 1.24f);
                        }
                    }

                    Vector3 muzzle = transform.position + Vector3.up * 0.68f + lookDir * 0.30f;
                    Vector3 aimPt = bestTargetPos + Vector3.up * 0.56f;
                    Vector3 aimDir = (aimPt - muzzle).normalized;
                    Quaternion jitter = Quaternion.Euler(Random.Range(-spreadDeg, spreadDeg), Random.Range(-spreadDeg, spreadDeg), 0f);
                    Vector3 finalDir = (jitter * aimDir).normalized;

                    int projMask = (1 << 0) | (1 << 8) | (1 << 10) | (1 << 11);
                    SlingshotProjectile.SpawnAndLaunch(
                        muzzle, finalDir, 0.32f, projMask,
                        team: teamId, shooterLabel: BotLabel, shooterHero: botHeroId, customDamage: shotDmg, shooterRoot: transform);

                    if (_anim != null && _anim.isActiveAndEnabled)
                        _anim.SetTrigger(HashShoot);
                }
            }
            else
            {
                // Advance cleanly along BRANCH 3-lane tactical waypoints!
                Vector3 wp = KalyeahBranchNavGraph.GetNextWaypoint(teamId, assignedLane, ref _aiWaypointIdx, ref _aiReverseRoute, transform.position);
                Vector3 toWp = wp - transform.position;
                toWp.y = 0f;
                if (toWp.sqrMagnitude > 0.04f)
                {
                    moveDir = toWp.normalized;
                    lookDir = moveDir;
                    wishSpeed = 4.55f * speedMul;
                }
            }

            // Local obstacle avoidance + wall slide so bots cleanly navigate Escolta & Carriedo corners!
            Vector3 prevPos = transform.position;
            if (wishSpeed > 0.05f && moveDir.sqrMagnitude > 0.01f)
            {
                float step = wishSpeed * dt;
                Vector3 probe = transform.position + Vector3.up * 0.48f;
                if (Physics.SphereCast(probe, 0.30f, moveDir, out RaycastHit wHit, step + 0.28f, wallMask, QueryTriggerInteraction.Ignore))
                {
                    Vector3 slide = Vector3.ProjectOnPlane(moveDir, wHit.normal);
                    slide.y = 0f;
                    if (slide.sqrMagnitude > 0.04f)
                        moveDir = slide.normalized;
                    else
                    {
                        _aiStrafeSign = -_aiStrafeSign;
                        moveDir = Vector3.Cross(Vector3.up, wHit.normal).normalized * _aiStrafeSign;
                    }
                    step *= 0.65f;
                }

                Vector3 nextPos = transform.position + moveDir * step;
                if (tetheredNow)
                    nextPos = ClampToTether(nextPos);

                if (Physics.Raycast(nextPos + Vector3.up * 1.35f, Vector3.down, out RaycastHit gHit, 3.6f, groundMask, QueryTriggerInteraction.Ignore))
                    nextPos.y = Mathf.Lerp(transform.position.y, gHit.point.y, Mathf.Clamp01(dt * 18f));

                transform.position = nextPos;
                _originPos = nextPos;
            }
            else if (tetheredNow)
            {
                transform.position = ClampToTether(transform.position);
            }

            // Anti-stuck check while patrolling lanes
            if (!hasTarget)
            {
                _aiStuckTimer += dt;
                if (_aiStuckTimer >= 1.6f)
                {
                    if (Vector3.Distance(transform.position, _aiLastStuckPos) < 0.45f)
                    {
                        assignedLane = (assignedLane + 1) % 3;
                        _aiWaypointIdx = -1;
                    }
                    _aiLastStuckPos = transform.position;
                    _aiStuckTimer = 0f;
                }
            }

            if (lookDir.sqrMagnitude > 0.001f)
            {
                Quaternion targetRot = Quaternion.LookRotation(lookDir, Vector3.up);
                transform.rotation = Quaternion.Slerp(transform.rotation, targetRot, Mathf.Clamp01(dt * 11f));
            }

            float actualSpd = (transform.position - prevPos).magnitude / Mathf.Max(0.001f, dt);
            _aiSmoothSpeed = Mathf.Lerp(_aiSmoothSpeed, actualSpd, Mathf.Clamp01(dt * 10f));

            if (_anim != null && _anim.isActiveAndEnabled && !snaredNow &&
                !(dizzyNow && _dizzyUsedAnimState) &&
                !(tetheredNow && _tetherUsedAnimState) &&
                !(jackSlowNow && _jackSlowUsedAnimState) &&
                !(garterTripNow && _garterTripUsedAnimState) &&
                !(pulbosCoughNow && _pulbosCoughUsedAnimState))
            {
                _anim.SetBool(HashIsGrounded, true);
                _anim.SetFloat(HashSpeed, Mathf.Clamp(_aiSmoothSpeed, 0f, 6.0f));
            }
        }

        private Vector3 ClampToTether(Vector3 pos)
        {
            Vector3 flat = new Vector3(pos.x - _tetherAnchor.x, 0f, pos.z - _tetherAnchor.z);
            float dist = flat.magnitude;
            if (dist <= 1e-5f) return pos;

            // Elastic pull-back when straining near outer rim (> 88% radius) + strict clamp inside tether radius!
            float pullEdge = _tetherMaxRadius * 0.88f;
            if (dist > pullEdge)
            {
                float targetDist = dist > _tetherMaxRadius
                    ? Mathf.Lerp(dist, _tetherMaxRadius * 0.96f, Mathf.Clamp01(Time.deltaTime * 10f))
                    : Mathf.Lerp(dist, pullEdge, Mathf.Clamp01(Time.deltaTime * 4.5f));
                targetDist = Mathf.Min(targetDist, _tetherMaxRadius);
                Vector3 clamped = (flat / dist) * targetDist;
                return new Vector3(_tetherAnchor.x + clamped.x, pos.y, _tetherAnchor.z + clamped.z);
            }
            return pos;
        }

        private void TickDamageFlash()
        {
            if (_flashTimer <= 0f) return;
            _flashTimer -= Time.deltaTime;
            if (_bodyMat != null)
            {
                Color c = _flashTimer > 0f ? Color.white : _baseColor;
                if (_bodyMat.HasProperty("_BaseColor")) _bodyMat.SetColor("_BaseColor", c);
                else _bodyMat.color = c;
            }
        }
    }

    public static class PlaytestHitmarker
    {
        public static float Timer { get; private set; }
        public static bool WasBreak { get; private set; }
        public static Color Color { get; private set; } = Color.white;

        public static void Trigger(Color col, bool isKill)
        {
            Color = col;
            WasBreak = isKill;
            Timer = isKill ? 0.24f : 0.16f;
        }

        public static void Tick(float dt)
        {
            if (Timer > 0f) Timer = Mathf.Max(0f, Timer - dt);
        }
    }

    public class BlendTargetBotManager : MonoBehaviour
    {
        public static BlendTargetBotManager Instance { get; private set; }
        public const int MaxBots = 8;
        public TargetBotMoveMode DefaultMoveMode = TargetBotMoveMode.StrafePatrol;

        private static readonly YoungstarHeroId[] BOT_CYCLE =
        {
            YoungstarHeroId.C02_Jumong,
            YoungstarHeroId.C03_Inggo,
            YoungstarHeroId.C04_Jopay,
            YoungstarHeroId.C05_Oriang,
            YoungstarHeroId.C08_Karding,
            YoungstarHeroId.C06_Paeng,
            YoungstarHeroId.C07_Kikay,
            YoungstarHeroId.C12_Domeng,
        };
        private int _botCycleIdx;

        public int ActiveBotCount => BlendTargetBot.AllActive.Count;

        public static BlendTargetBotManager EnsureInstance()
        {
            if (Instance != null) return Instance;
            var found = FindFirstObjectByType<BlendTargetBotManager>();
            if (found != null) { Instance = found; return found; }
            var go = new GameObject("BlendTargetBotManager");
            Instance = go.AddComponent<BlendTargetBotManager>();
            return Instance;
        }

        private void Awake()
        {
            Instance = this;
        }

        public void ToggleMoveMode()
        {
            DefaultMoveMode = DefaultMoveMode == TargetBotMoveMode.StrafePatrol
                ? TargetBotMoveMode.Static
                : TargetBotMoveMode.StrafePatrol;
            for (int i = 0; i < BlendTargetBot.AllActive.Count; i++)
            {
                if (BlendTargetBot.AllActive[i] != null)
                    BlendTargetBot.AllActive[i].moveMode = DefaultMoveMode;
            }
        }

        public void ClearAllBots()
        {
            var copy = new List<BlendTargetBot>(BlendTargetBot.AllActive);
            for (int i = 0; i < copy.Count; i++)
            {
                if (copy[i] != null) Destroy(copy[i].gameObject);
            }
        }

        public BlendTargetBot SummonBotInFrontOfPlayer(BlendYoungstarTPSController player)
        {
            if (player == null) return null;
            if (BlendTargetBot.AllActive.Count >= MaxBots)
            {
                var oldest = BlendTargetBot.AllActive[0];
                if (oldest != null && !oldest.IsInDuel) Destroy(oldest.gameObject);
            }

            Vector3 fwd = player.transform.forward;
            fwd.y = 0f;
            if (fwd.sqrMagnitude < 0.001f) fwd = Vector3.forward;
            fwd.Normalize();

            Vector3 spawnPos = player.transform.position + fwd * 6.0f;
            if (Physics.Raycast(spawnPos + Vector3.up * 3.0f, Vector3.down, out RaycastHit hit, 8f, (1 << 8) | (1 << 11), QueryTriggerInteraction.Ignore))
            {
                spawnPos.y = hit.point.y;
            }
            YoungstarHeroId hero = BOT_CYCLE[_botCycleIdx % BOT_CYCLE.Length];
            _botCycleIdx++;
            return SpawnKidBotAt(spawnPos, Quaternion.LookRotation(-fwd, Vector3.up), hero, YoungstarRoster.Get(hero).shortName);
        }

        public BlendTargetBot SpawnKidBotAt(Vector3 pos, Quaternion rot, YoungstarHeroId heroId, string label)
        {
            var bot = SpawnBotAt(pos, rot, label);
            bot.botHeroId = heroId;
            bot.TryAttachKidModel(heroId);
            return bot;
        }

        public BlendTargetBot SpawnBotAt(Vector3 pos, Quaternion rot, string label)
        {
            GameObject root = new GameObject($"TargetBot_{label}");
            root.transform.SetPositionAndRotation(pos, rot);
            root.layer = 11; // PropCollider

            // Fallback placeholder replaced cleanly by real rigged Youngstar model on Start() / TryAttachKidModel()!
            Shader lit = Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Sprites/Default");
            Color bodyCol = new Color(0.92f, 0.26f, 0.30f, 1f);
            Material bodyMat = new Material(lit);
            if (bodyMat.HasProperty("_BaseColor")) bodyMat.SetColor("_BaseColor", bodyCol);
            else bodyMat.color = bodyCol;

            GameObject torso = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            torso.name = "Torso";
            torso.transform.SetParent(root.transform, false);
            torso.transform.localPosition = new Vector3(0f, 0.48f, 0f);
            torso.transform.localScale = new Vector3(0.34f, 0.42f, 0.28f);
            torso.layer = 11;
            torso.GetComponent<Renderer>().sharedMaterial = bodyMat;

            var bot = root.AddComponent<BlendTargetBot>();
            bot.BotLabel = label;
            bot.botHeroId = BOT_CYCLE[_botCycleIdx % BOT_CYCLE.Length];
            _botCycleIdx++;
            bot.moveMode = DefaultMoveMode;
            bot.SetBodyMaterial(bodyMat, bodyCol);
            return bot;
        }
    }
}
