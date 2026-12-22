using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Kalyeah.Playtest
{
    /// <summary>
    /// Complete 1:1 Blender-Faithful 3-Skill Controller for Hero #3: C05_Oriang (Defender — Jackstone, Kadang-Kadang, Langit-Lupa)!
    /// Implements IYoungstarSkillController for seamless integration with BlendYoungstarTPSController,
    /// PlaytestSceneHUD, MobileTouchControls, and BlendTargetBot:
    /// - Skill 1 [Z]: Jackstone Scatter — 2 independent charges (7.0s recharge each), live curved tossing arc (4-16m, 1 wall bounce)
    ///                + grounded 4.0m amethyst-gold preview ring; casts bouncing JackBall + JackStar cluster that blooms a 4.0m
    ///                Jackstone Field for 6.0s applying 40% slow (shared Target_Jackstone_OuchSlow + orbiting JackSlowRing!).
    /// - Skill 2 [C]: Coconut Stilt Echo (Kadang-Kadang) — equips two SM_Prop_KadangShell in hand_l & hand_r w/ live 25.0m
    ///                ground-aimed amber-ochre reticle + curved sound-arc preview; casts expressive Kadang_ClapCast ("TOK-TOK!")
    ///                planting an animated KadangClopEcho that walks & plays hollow coconut fake footsteps for 4.0s!
    /// - Ultimate [X]: Heaven and Earth Return (Langit-Lupa) — 2.0s revive channel (spawns solo Fallen Practice Buddy 2.2m ahead
    ///                 if none is nearby), blooms LangitCloudPillar beneath the fallen teammate, and triggers shared
    ///                 Target_LangitLupa_LiftRevive at 0.35s so the teammate levitates +0.50m through the sunlit Langit cloud
    ///                 and lands back on their feet at FULL 100% HP (no armor) as Oriang bows in LangitLupa_Finish!
    /// </summary>
    public class OriangSkillController : MonoBehaviour, IYoungstarSkillController
    {
        [Header("Core References (Auto-Wired by SceneBuilder)")]
        public BlendYoungstarTPSController tps;
        public LayerMask environmentMask = (1 << 8) | (1 << 10) | (1 << 11);

        [Header("Skill 1 [Z] — Jackstone Scatter")]
        public int jackMaxCharges = 2;
        public float jackRechargeTime = 7.0f;
        public float jackFieldRadius = 4.0f;
        public float jackFieldDuration = 6.0f;
        public float jackSlowMultiplier = 0.60f;      // 40% slow!
        public float jackMinRange = 4.0f;
        public float jackMaxRange = 16.0f;
        public float jackFlightDuration = 0.38f;
        public float jackCastAnimDuration = 0.86f;    // 26f @ 30fps
        public float jackThrowReleaseDelay = 0.18f;

        [Header("Skill 2 [C] — Coconut Stilt Echo (Kadang-Kadang)")]
        public float kadangCooldown = 8.0f;
        public float kadangMaxRange = 25.0f;
        public float kadangEchoDuration = 4.0f;
        public float kadangCastAnimDuration = 0.86f;  // 26f @ 30fps
        public float kadangClap1Delay = 0.19f;        // f6 of 26f
        public float kadangClap2Delay = 0.39f;        // f12 of 26f (echo launch!)

        [Header("Ultimate [X] — Heaven and Earth Return (Langit-Lupa)")]
        public float langitCooldown = 14.0f;
        public float langitInterruptCooldown = 2.0f;
        public float langitSearchRange = 6.5f;
        public float langitStartDur = 0.56f;          // 18f @ 30fps
        public float langitChannelDuration = 2.0f;
        public float langitFinishDur = 0.80f;         // 24f @ 30fps
        public float langitTargetLiftTriggerAt = 0.35f;

        private enum EquippedSkill { None, Jackstone, Kadang }
        private enum LangitPhase { None, Start, Channel, Finish }

        // =====================================================================
        // IYoungstarSkillController INTERFACE PROPERTIES
        // =====================================================================
        public bool IsSkillEquipped => _equippedSkill != EquippedSkill.None;

        public bool IsFullBodyActionLocked => _langitPhase != LangitPhase.None;

        public bool WantsUpperBodySkillLayer =>
            !IsFullBodyActionLocked &&
            (_equippedSkill != EquippedSkill.None || _jackCastTimer > 0f || _kadangCastTimer > 0f) &&
            IsMovingOrAirOrCrouch();

        public bool ShouldHideSlingshot =>
            _equippedSkill != EquippedSkill.None ||
            _langitPhase != LangitPhase.None ||
            _jackCastTimer > 0f ||
            _kadangCastTimer > 0f ||
            Time.time < _hideSlingshotUntil;

        public bool SuppressesGravityAndCC => false;
        public float MoveSpeedMultiplier => 1.0f;
        public float JumpHeightMultiplier => 1.0f;
        public string ActivePromptBanner { get; private set; } = "";

        public bool IsLangitChanneling =>
            _langitPhase == LangitPhase.Start || _langitPhase == LangitPhase.Channel;

        // Cached rig, animator & audio
        private Animator _anim;
        private CharacterController _cc;
        private Transform _modelRoot;
        private Transform _boneHandL;
        private Transform _boneHandR;
        private AudioSource _audio;

        // Persistent hero props
        private GameObject _jackBallGo;
        private GameObject _jackStarRGo;
        private GameObject _jackStarLGo;
        private GameObject _kadangShellLGo;
        private GameObject _kadangShellRGo;

        // Live ground placement previews & curved arc lines
        private GameObject _jackPreviewRing;
        private GameObject _jackPreviewArcRoot;
        private LineRenderer _jackPreviewLine;
        private Material _jackPreviewLineMat;

        private GameObject _kadangPreviewRing;
        private GameObject _kadangPreviewArcRoot;
        private LineRenderer _kadangPreviewLine;
        private Material _kadangPreviewLineMat;

        // Shared equip state
        private EquippedSkill _equippedSkill = EquippedSkill.None;
        private bool _wasUpperBodyEquip;
        private float _hideSlingshotUntil;

        // Skill 1 — Jackstone Scatter state (2 independent charges + multiple simultaneous flights & fields!)
        private struct JackstoneTossPlan
        {
            public Vector3 startPos;
            public Vector3 ricochetPos;
            public Vector3 landPos;
            public float ricochetT;
            public bool hasRicochet;

            public Vector3 Sample(float t01)
            {
                float t = Mathf.Clamp01(t01);
                Vector3 p;
                if (hasRicochet && ricochetT > 0.05f && ricochetT < 0.95f)
                {
                    p = t <= ricochetT
                        ? Vector3.Lerp(startPos, ricochetPos, t / ricochetT)
                        : Vector3.Lerp(ricochetPos, landPos, (t - ricochetT) / (1f - ricochetT));
                }
                else
                {
                    p = Vector3.Lerp(startPos, landPos, t);
                }

                // Playful yard-game toss arc + crisp little final bounce right before jacks scatter!
                float arcY;
                if (t < 0.78f)
                {
                    float u = t / 0.78f;
                    arcY = Mathf.Sin(u * Mathf.PI) * 1.45f;
                }
                else
                {
                    float u = (t - 0.78f) / 0.22f;
                    arcY = Mathf.Sin(u * Mathf.PI) * 0.28f;
                }
                p.y = Mathf.Lerp(startPos.y, landPos.y, t) + arcY;
                return p;
            }
        }

        private class JackstoneFlight
        {
            public GameObject root;
            public Transform ballTr;
            public Transform starTr;
            public Transform starSilverTr;
            public JackstoneTossPlan plan;
            public float elapsed;
            public float duration;
        }

        private class ActiveJackstoneField
        {
            public Vector3 center;
            public float radius;
            public float expiresAt;
        }

        private float[] _jackChargeReadyAt;
        private JackstoneTossPlan _jackPreviewPlan;
        private JackstoneTossPlan _jackPendingPlan;
        private bool _jackLaunchPending;
        private float _jackCastTimer;
        private float _jackCastElapsed;
        private readonly List<JackstoneFlight> _activeFlights = new List<JackstoneFlight>(4);
        private readonly List<ActiveJackstoneField> _activeFields = new List<ActiveJackstoneField>(4);

        // Skill 2 — Kadang-Kadang Echo state
        private float _kadangReadyAt;
        private float _kadangCastTimer;
        private float _kadangCastElapsed;
        private float _kadangClapKick;
        private bool _kadangClap1Done;
        private bool _kadangEchoPending;
        private Vector3 _kadangPreviewPos;
        private Vector3 _kadangPreviewFwd = Vector3.forward;
        private Vector3 _kadangPendingPos;
        private Vector3 _kadangPendingFwd = Vector3.forward;
        private float _kadangEchoActiveUntil;

        // Ultimate — Langit-Lupa Revive state
        private float _langitReadyAt;
        private LangitPhase _langitPhase = LangitPhase.None;
        private float _langitPhaseTimer;
        private float _langitChannelElapsed;
        private bool _langitReviveTriggered;
        private BlendTargetBot _langitTarget;
        private GameObject _activeLangitPillar;
        private int _practiceAllyIdx;
        private static readonly YoungstarHeroId[] PRACTICE_ALLIES =
        {
            YoungstarHeroId.C03_Inggo,
            YoungstarHeroId.C04_Jopay,
            YoungstarHeroId.C01_Narda,
            YoungstarHeroId.C02_Jumong,
            YoungstarHeroId.C08_Karding,
        };

        // Smooth camera FOV breath
        private float _fovOffset;

        private int WallOnlyMask => environmentMask & ~(1 << 11);

        private void Awake()
        {
            if (tps == null) tps = GetComponent<BlendYoungstarTPSController>();
            _cc = GetComponent<CharacterController>();

            _jackChargeReadyAt = new float[Mathf.Max(1, jackMaxCharges)];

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
            OriangVFXFactory.EnsureLoaded();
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
            if (_jackBallGo != null) Destroy(_jackBallGo);
            if (_jackStarRGo != null) Destroy(_jackStarRGo);
            if (_jackStarLGo != null) Destroy(_jackStarLGo);
            if (_kadangShellLGo != null) Destroy(_kadangShellLGo);
            if (_kadangShellRGo != null) Destroy(_kadangShellRGo);
            if (_jackPreviewRing != null) Destroy(_jackPreviewRing);
            if (_jackPreviewArcRoot != null) Destroy(_jackPreviewArcRoot);
            if (_jackPreviewLineMat != null) Destroy(_jackPreviewLineMat);
            if (_kadangPreviewRing != null) Destroy(_kadangPreviewRing);
            if (_kadangPreviewArcRoot != null) Destroy(_kadangPreviewArcRoot);
            if (_kadangPreviewLineMat != null) Destroy(_kadangPreviewLineMat);
            for (int i = 0; i < _activeFlights.Count; i++)
                if (_activeFlights[i].root != null) Destroy(_activeFlights[i].root);
            _activeFlights.Clear();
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
            // 1. Hero Props: Brass JackStar(s), Marbled JackBall, & Pair of Halved Coconut KadangShells!
            _jackBallGo = OriangVFXFactory.SpawnJackBall(transform);
            _jackBallGo.SetActive(false);

            _jackStarRGo = OriangVFXFactory.SpawnJackStar(transform, colorVariant: 0); // Classic Filipino Brass Gold
            _jackStarRGo.SetActive(false);

            _jackStarLGo = OriangVFXFactory.SpawnJackStar(transform, colorVariant: 1); // Classic Filipino Gleaming Silver
            _jackStarLGo.name = "PROP_Oriang_JackStar_L";
            _jackStarLGo.SetActive(false);

            _kadangShellLGo = OriangVFXFactory.SpawnKadangShell(transform);
            _kadangShellLGo.name = "PROP_Oriang_KadangShell_L";
            _kadangShellLGo.SetActive(false);

            _kadangShellRGo = OriangVFXFactory.SpawnKadangShell(transform);
            _kadangShellRGo.name = "PROP_Oriang_KadangShell_R";
            _kadangShellRGo.SetActive(false);

            // 2. Skill 1 Jackstone Scatter live 4.0m amethyst-gold ground preview ring + curved tossing arc LineRenderer
            _jackPreviewRing = OriangVFXFactory.SpawnGroundPreviewRing(null, jackFieldRadius, isAmber: false);
            _jackPreviewRing.name = "FX_Oriang_JackstonePreview_4m";
            _jackPreviewRing.SetActive(false);

            _jackPreviewLineMat = OriangVFXFactory.CreateArcPreviewLineMat();
            _jackPreviewArcRoot = CreateArcLineObject(
                "FX_Oriang_JackstoneArcPreview",
                _jackPreviewLineMat,
                OriangVFXFactory.ColLavenderSoft,
                OriangVFXFactory.ColGoldCream,
                0.055f,
                out _jackPreviewLine);
            _jackPreviewArcRoot.SetActive(false);

            // 3. Skill 2 Kadang-Kadang live 25.0m amber-ochre echo placement reticle + curved sound-arc preview line
            _kadangPreviewRing = OriangVFXFactory.SpawnGroundPreviewRing(null, OriangVFXFactory.NATIVE_ECHO_RADIUS, isAmber: true);
            _kadangPreviewRing.name = "FX_Oriang_KadangPreview_Echo";
            _kadangPreviewRing.SetActive(false);

            _kadangPreviewLineMat = OriangVFXFactory.CreateArcPreviewLineMat();
            _kadangPreviewArcRoot = CreateArcLineObject(
                "FX_Oriang_KadangSoundArcPreview",
                _kadangPreviewLineMat,
                OriangVFXFactory.ColAmberOchre,
                OriangVFXFactory.ColGoldCream,
                0.048f,
                out _kadangPreviewLine);
            _kadangPreviewArcRoot.SetActive(false);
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
                    new GradientAlphaKey(0.18f, 0.0f),
                    new GradientAlphaKey(0.86f, 0.45f),
                    new GradientAlphaKey(0.92f, 1.0f),
                });
            lr.colorGradient = grad;
            return go;
        }

        public void ForceResetAllSkills()
        {
            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            _jackCastTimer = 0f;
            _jackLaunchPending = false;
            _kadangCastTimer = 0f;
            _kadangClapKick = 0f;
            _kadangClap1Done = false;
            _kadangEchoPending = false;
            _langitPhase = LangitPhase.None;
            _langitTarget = null;
            _langitReviveTriggered = false;
            _fovOffset = 0f;
            ActivePromptBanner = "";

            if (_activeLangitPillar != null)
            {
                Destroy(_activeLangitPillar);
                _activeLangitPillar = null;
            }

            SetJackPropsActive(false);
            SetKadangPropsActive(false);
            if (_jackPreviewRing != null) _jackPreviewRing.SetActive(false);
            if (_jackPreviewArcRoot != null) _jackPreviewArcRoot.SetActive(false);
            if (_kadangPreviewRing != null) _kadangPreviewRing.SetActive(false);
            if (_kadangPreviewArcRoot != null) _kadangPreviewArcRoot.SetActive(false);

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
            if (slot == 1) ToggleEquipJackstone();
            else if (slot == 2) ToggleEquipKadang();
            else if (slot == 3) TryTriggerOrCancelLangitLupa();
        }

        public void FireEquippedSkillPrimary()
        {
            if (IsFullBodyActionLocked) return;
            if (_equippedSkill == EquippedSkill.Jackstone)
                CastJackstoneScatter();
            else if (_equippedSkill == EquippedSkill.Kadang)
                CastKadangEcho();
        }

        public void FireEquippedSkillSecondary()
        {
            if (IsLangitChanneling && !_langitReviveTriggered)
            {
                CancelLangitLupa(playReturnIdle: true);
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

            if (_jackCastTimer <= 0f) SetJackPropsActive(false);
            if (_kadangCastTimer <= 0f) SetKadangPropsActive(false);
            if (_jackPreviewRing != null) _jackPreviewRing.SetActive(false);
            if (_jackPreviewArcRoot != null) _jackPreviewArcRoot.SetActive(false);
            if (_kadangPreviewRing != null) _kadangPreviewRing.SetActive(false);
            if (_kadangPreviewArcRoot != null) _kadangPreviewArcRoot.SetActive(false);
            ActivePromptBanner = "";

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                if (_anim.layerCount > 1 && _jackCastTimer <= 0f && _kadangCastTimer <= 0f)
                    TryCrossFade("UpperEmpty", 0.08f, 1);
                if (playReturnIdle && !IsFullBodyActionLocked && _jackCastTimer <= 0f && _kadangCastTimer <= 0f)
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
                bool equipped = _equippedSkill == EquippedSkill.Jackstone;
                int charges = GetJackChargesAvailable();
                float nextCd = GetNextJackRechargeRemaining();
                string sub = equipped
                    ? "LMB · SCATTER!"
                    : (charges > 0
                        ? $"{charges}/{_jackChargeReadyAt.Length} CHG · 4m SLOW"
                        : $"{nextCd:0.0}s");
                string tag = equipped ? "SCATTER!" : $"JACKS x{charges}";
                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "Z",
                    title = "JACKSTONE",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_oriang_jackstone_scatter",
                    accentColor = OriangVFXFactory.ColAmethystMid,
                    isActiveOrHot = equipped || _jackCastTimer > 0f || _activeFields.Count > 0,
                    isOnCooldown = charges <= 0 && !equipped && _jackCastTimer <= 0f
                };
            }
            if (slot == 2)
            {
                bool equipped = _equippedSkill == EquippedSkill.Kadang;
                bool echoLive = Time.time < _kadangEchoActiveUntil;
                float cd = Mathf.Max(0f, _kadangReadyAt - Time.time);
                string sub = equipped
                    ? "LMB · CLOP 4s!"
                    : (echoLive ? $"CLOPPING! {(_kadangEchoActiveUntil - Time.time):0.0}s" : (cd > 0.05f ? $"{cd:0.0}s" : "C · 25m DECOY"));
                string tag = equipped ? "CLOP!" : (echoLive ? "ECHO!" : "KADANG");
                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "C",
                    title = "KADANG ECHO",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_oriang_kadang_echo",
                    accentColor = OriangVFXFactory.ColAmberOchre,
                    isActiveOrHot = equipped || _kadangCastTimer > 0f || echoLive,
                    isOnCooldown = cd > 0.05f && !equipped && _kadangCastTimer <= 0f
                };
            }
            else
            {
                bool channeling = IsLangitChanneling;
                bool finishing = _langitPhase == LangitPhase.Finish;
                float cd = Mathf.Max(0f, _langitReadyAt - Time.time);
                string sub = channeling
                    ? $"LIFTING {Mathf.RoundToInt(Mathf.Clamp01(_langitChannelElapsed / Mathf.Max(0.1f, langitChannelDuration)) * 100f)}%"
                    : (finishing ? "RETURNED!" : (cd > 0.05f ? $"{cd:0.0}s" : "X · REVIVE 100%"));
                string tag = channeling ? "LIFTING!" : (finishing ? "FULL HP!" : "LANGIT");
                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "X",
                    title = "LANGIT-LUPA",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_oriang_langit_lupa_ult",
                    accentColor = OriangVFXFactory.ColGoldAmber,
                    isActiveOrHot = channeling || finishing,
                    isOnCooldown = cd > 0.05f && !channeling && !finishing
                };
            }
        }

        public YoungstarMobileActionOverrides GetMobileActionOverrides()
        {
            if (_equippedSkill == EquippedSkill.Jackstone)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "SCATTER!",
                    fireRingColor = OriangVFXFactory.ColAmethystMid,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = OriangVFXFactory.ColGoldAmber
                };
            }
            if (_equippedSkill == EquippedSkill.Kadang)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "CLOP!",
                    fireRingColor = OriangVFXFactory.ColAmberOchre,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = OriangVFXFactory.ColAmethystMid
                };
            }
            if (IsLangitChanneling && !_langitReviveTriggered)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = false,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = OriangVFXFactory.ColAmberOchre
                };
            }
            return default;
        }

        // =====================================================================
        // SKILL 1 [Z]: JACKSTONE SCATTER (2 CHARGES, 4.0m RADIUS, 40% SLOW, 6.0s!)
        // =====================================================================

        private int GetJackChargesAvailable()
        {
            if (_jackChargeReadyAt == null) return 0;
            int count = 0;
            float now = Time.time;
            for (int i = 0; i < _jackChargeReadyAt.Length; i++)
                if (now >= _jackChargeReadyAt[i]) count++;
            return count;
        }

        private float GetNextJackRechargeRemaining()
        {
            if (_jackChargeReadyAt == null) return 0f;
            float now = Time.time;
            float minRem = float.MaxValue;
            for (int i = 0; i < _jackChargeReadyAt.Length; i++)
            {
                float rem = _jackChargeReadyAt[i] - now;
                if (rem > 0f && rem < minRem) minRem = rem;
            }
            return minRem < float.MaxValue ? minRem : 0f;
        }

        private bool ConsumeJackCharge()
        {
            if (_jackChargeReadyAt == null) return false;
            float now = Time.time;
            for (int i = 0; i < _jackChargeReadyAt.Length; i++)
            {
                if (now >= _jackChargeReadyAt[i])
                {
                    _jackChargeReadyAt[i] = now + jackRechargeTime;
                    return true;
                }
            }
            return false;
        }

        private void ToggleEquipJackstone()
        {
            if (IsFullBodyActionLocked) return;
            if (_equippedSkill == EquippedSkill.Jackstone)
            {
                CancelEquip(true);
                return;
            }
            if (GetJackChargesAvailable() <= 0)
            {
                ShowToast($"JACKSTONE RECHARGING ({GetNextJackRechargeRemaining():0.0}s)!", 1.2f);
                return;
            }

            FlushPendingCastLaunches();
            CancelEquip(false);

            _equippedSkill = EquippedSkill.Jackstone;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            SetKadangPropsActive(false);
            SetJackPropsActive(true);
            if (_jackPreviewRing != null) _jackPreviewRing.SetActive(true);
            if (_jackPreviewArcRoot != null) _jackPreviewArcRoot.SetActive(true);

            OriangAudioSynth.PlayJackstoneEquip(_audio);
            TryCrossFade("Jackstone_Equip", 0.05f, 0);
            TryCrossFade("Jackstone_Equip", 0.05f, 1);
            UpdateJackstonePreview();
        }

        private JackstoneTossPlan ComputeJackstoneTossPlan()
        {
            Vector3 handOrigin = _boneHandR != null
                ? _boneHandR.position
                : (transform.position + Vector3.up * 0.72f + transform.right * 0.24f);
            Vector3 flatFwd = GetCameraFlatForward();
            Transform camTr = GetActiveCameraTransform();

            float desiredDist = 9.5f;
            if (camTr != null)
            {
                Vector3 camFwd = camTr.forward;
                desiredDist = Mathf.Lerp(jackMinRange, jackMaxRange, Mathf.InverseLerp(-0.55f, 0.28f, camFwd.y));

                // Direct ground-aim lock when looking onto street/bridge inside [3.5..16m]!
                Vector3 camPos = camTr.position;
                float skipPast = Mathf.Max(0.8f, Vector3.Dot(transform.position - camPos, camFwd) + 0.60f);
                if (Physics.Raycast(camPos + camFwd * skipPast, camFwd, out RaycastHit aimHit, jackMaxRange + 8f, environmentMask, QueryTriggerInteraction.Ignore))
                {
                    if (aimHit.normal.y > 0.58f)
                    {
                        Vector3 dp = aimHit.point - transform.position;
                        dp.y = 0f;
                        float d = dp.magnitude;
                        if (d >= 3.0f && d <= jackMaxRange)
                            desiredDist = Mathf.Clamp(d, jackMinRange, jackMaxRange);
                    }
                }
            }
            desiredDist = Mathf.Clamp(desiredDist, jackMinRange, jackMaxRange);

            var plan = new JackstoneTossPlan
            {
                startPos = handOrigin,
                hasRicochet = false,
                ricochetT = 0f
            };

            // Friendly 1-wall bounce so Oriang can bank Jackstones cleanly down alleys & doorways!
            Vector3 chestOrigin = transform.position + Vector3.up * 0.64f;
            Vector3 landXZ;
            if (Physics.Raycast(chestOrigin, flatFwd, out RaycastHit wHit, desiredDist, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                Mathf.Abs(wHit.normal.y) < 0.58f && wHit.distance > 0.75f)
            {
                Vector3 wallN = new Vector3(wHit.normal.x, 0f, wHit.normal.z);
                if (wallN.sqrMagnitude < 0.001f) wallN = -flatFwd;
                wallN.Normalize();

                Vector3 ricPt = wHit.point + wallN * 0.28f;
                Vector3 reflDir = Vector3.Reflect(flatFwd, wallN);
                reflDir.y = 0f;
                if (reflDir.sqrMagnitude < 0.001f) reflDir = wallN;
                reflDir.Normalize();

                float leg1 = Mathf.Max(0.60f, wHit.distance - 0.24f);
                float remDist = Mathf.Clamp((desiredDist - leg1) * 0.85f, 1.5f, 9.5f);
                if (Physics.Raycast(ricPt, reflDir, out RaycastHit wHit2, remDist, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                    Mathf.Abs(wHit2.normal.y) < 0.58f)
                {
                    remDist = Mathf.Max(0.55f, wHit2.distance - 0.45f);
                }

                landXZ = ricPt + reflDir * remDist;
                plan.hasRicochet = true;
                plan.ricochetPos = SnapToGround(ricPt) + Vector3.up * 0.48f;
                plan.ricochetT = Mathf.Clamp(leg1 / Mathf.Max(0.1f, leg1 + remDist), 0.14f, 0.88f);
            }
            else
            {
                landXZ = transform.position + flatFwd * desiredDist;
            }

            plan.landPos = SnapToGround(landXZ);
            return plan;
        }

        private void UpdateJackstonePreview()
        {
            _jackPreviewPlan = ComputeJackstoneTossPlan();

            if (_jackPreviewRing != null)
                _jackPreviewRing.transform.position = _jackPreviewPlan.landPos + Vector3.up * 0.022f;

            if (_jackPreviewLine != null)
            {
                const int samples = 32;
                _jackPreviewLine.positionCount = samples;
                for (int i = 0; i < samples; i++)
                    _jackPreviewLine.SetPosition(i, _jackPreviewPlan.Sample(i / (float)(samples - 1)));
            }
        }

        private void CastJackstoneScatter()
        {
            if (!ConsumeJackCharge()) return;

            UpdateJackstonePreview();
            _jackPendingPlan = _jackPreviewPlan;

            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            if (_jackPreviewRing != null) _jackPreviewRing.SetActive(false);
            if (_jackPreviewArcRoot != null) _jackPreviewArcRoot.SetActive(false);

            // Face throw direction smoothly when standing
            Vector3 flatFwd = GetCameraFlatForward();
            if (!IsMovingOrAirOrCrouch())
                transform.rotation = Quaternion.LookRotation(flatFwd, Vector3.up);

            _jackCastTimer = jackCastAnimDuration;
            _jackCastElapsed = 0f;
            _jackLaunchPending = true;
            _hideSlingshotUntil = Time.time + jackCastAnimDuration + 0.06f;

            SetJackPropsActive(true);
            SetKadangPropsActive(false);

            if (IsMovingOrAirOrCrouch())
            {
                TryCrossFade("Jackstone_Cast", 0.04f, 1);
            }
            else
            {
                TryCrossFade("Jackstone_Cast", 0.04f, 0);
                TryCrossFade("Jackstone_Cast", 0.04f, 1);
            }
        }

        private void LaunchJackstoneFlight()
        {
            _jackLaunchPending = false;
            SetJackPropsActive(false);

            var root = new GameObject("FX_Oriang_JackstoneTossFlight");
            root.transform.position = _jackPendingPlan.startPos;

            var ball = OriangVFXFactory.SpawnJackBall(root.transform);
            ball.transform.localScale = Vector3.one * 1.35f;

            var star = OriangVFXFactory.SpawnJackStar(root.transform, colorVariant: 0);
            star.transform.localPosition = new Vector3(0.08f, 0.04f, -0.05f);
            star.transform.localScale = Vector3.one * 1.25f;

            var starSilver = OriangVFXFactory.SpawnJackStar(root.transform, colorVariant: 1);
            starSilver.transform.localPosition = new Vector3(-0.08f, -0.03f, 0.06f);
            starSilver.transform.localScale = Vector3.one * 1.20f;

            _activeFlights.Add(new JackstoneFlight
            {
                root = root,
                ballTr = ball.transform,
                starTr = star.transform,
                starSilverTr = starSilver.transform,
                plan = _jackPendingPlan,
                elapsed = 0f,
                duration = Mathf.Max(0.20f, jackFlightDuration)
            });
        }

        private void TickJackstoneCastAndFields(float dt)
        {
            if (_jackCastTimer > 0f)
            {
                _jackCastElapsed += dt;
                _jackCastTimer -= dt;

                if (_jackLaunchPending && _jackCastElapsed >= jackThrowReleaseDelay)
                    LaunchJackstoneFlight();

                if (_jackCastTimer <= 0f)
                {
                    if (_jackLaunchPending) LaunchJackstoneFlight();
                    _jackCastTimer = 0f;
                    if (_equippedSkill != EquippedSkill.Jackstone) SetJackPropsActive(false);
                    if (_equippedSkill == EquippedSkill.None && _kadangCastTimer <= 0f &&
                        _anim != null && _anim.isActiveAndEnabled && _anim.layerCount > 1)
                    {
                        TryCrossFade("UpperEmpty", 0.08f, 1);
                    }
                }
            }

            // Advance in-flight bouncing JackBall + JackStar clusters -> bloom 4.0m Jackstone Field!
            for (int i = _activeFlights.Count - 1; i >= 0; i--)
            {
                var fl = _activeFlights[i];
                fl.elapsed += dt;
                float u = Mathf.Clamp01(fl.elapsed / fl.duration);
                if (fl.root != null)
                {
                    fl.root.transform.position = fl.plan.Sample(u);
                    if (fl.ballTr != null) fl.ballTr.Rotate(420f * dt, 260f * dt, 180f * dt, Space.Self);
                    if (fl.starTr != null)
                    {
                        float orb = fl.elapsed * 16f;
                        fl.starTr.localPosition = new Vector3(Mathf.Cos(orb) * 0.11f, Mathf.Sin(orb * 1.4f) * 0.07f, Mathf.Sin(orb) * 0.11f);
                        fl.starTr.Rotate(-520f * dt, 380f * dt, 290f * dt, Space.Self);
                    }
                    if (fl.starSilverTr != null)
                    {
                        float orb2 = fl.elapsed * 16f + Mathf.PI;
                        fl.starSilverTr.localPosition = new Vector3(Mathf.Cos(orb2) * 0.11f, Mathf.Sin(orb2 * 1.3f) * 0.06f, Mathf.Sin(orb2) * 0.11f);
                        fl.starSilverTr.Rotate(480f * dt, -410f * dt, 310f * dt, Space.Self);
                    }
                }

                if (fl.elapsed >= fl.duration)
                {
                    Vector3 landPos = fl.plan.landPos;
                    if (fl.root != null) Destroy(fl.root);
                    _activeFlights.RemoveAt(i);

                    OriangVFXFactory.SpawnJackstoneField(landPos, jackFieldRadius, jackFieldDuration);
                    OriangAudioSynth.PlayJackstoneScatter(_audio);
                    _activeFields.Add(new ActiveJackstoneField
                    {
                        center = landPos,
                        radius = jackFieldRadius,
                        expiresAt = Time.time + jackFieldDuration
                    });
                    ShowToast("JACKSTONE SCATTER! (4m · 40% SLOW · 6s)", 2.0f);
                }
            }

            // Active 4.0m Jackstone Fields: apply 40% slow + shared Target_Jackstone_OuchSlow + orbiting JackSlowRing!
            float now = Time.time;
            for (int f = _activeFields.Count - 1; f >= 0; f--)
            {
                var field = _activeFields[f];
                if (now >= field.expiresAt)
                {
                    _activeFields.RemoveAt(f);
                    continue;
                }

                float rSq = field.radius * field.radius;
                for (int b = 0; b < BlendTargetBot.AllActive.Count; b++)
                {
                    var bot = BlendTargetBot.AllActive[b];
                    if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;
                    Vector3 d = bot.transform.position - field.center;
                    if (Mathf.Abs(d.y) > 2.2f) continue;
                    if (d.x * d.x + d.z * d.z <= rSq)
                    {
                        bot.TriggerJackstoneSlow(0.85f, jackSlowMultiplier);
                        OriangVFXFactory.ApplyJackSlowFX(bot, 0.90f);
                    }
                }
            }
        }

        // =====================================================================
        // SKILL 2 [C]: COCONUT STILT ECHO (KADANG-KADANG — 25m RANGE, 4.0s DECOY!)
        // =====================================================================

        private void ToggleEquipKadang()
        {
            if (IsFullBodyActionLocked) return;
            if (_equippedSkill == EquippedSkill.Kadang)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _kadangReadyAt)
            {
                ShowToast($"KADANG ECHO READY IN {(_kadangReadyAt - Time.time):0.0}s", 1.2f);
                return;
            }

            FlushPendingCastLaunches();
            CancelEquip(false);

            _equippedSkill = EquippedSkill.Kadang;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            SetJackPropsActive(false);
            SetKadangPropsActive(true);
            if (_kadangPreviewRing != null) _kadangPreviewRing.SetActive(true);
            if (_kadangPreviewArcRoot != null) _kadangPreviewArcRoot.SetActive(true);

            OriangAudioSynth.PlayKadangEquip(_audio);
            TryCrossFade("Kadang_Equip", 0.05f, 0);
            TryCrossFade("Kadang_Equip", 0.05f, 1);
            UpdateKadangPreview();
        }

        private void UpdateKadangPreview()
        {
            Vector3 flatFwd = GetCameraFlatForward();
            Transform camTr = GetActiveCameraTransform();
            Vector3 targetPos;

            if (camTr != null)
            {
                Vector3 camPos = camTr.position;
                Vector3 camFwd = camTr.forward;
                float skipPast = Mathf.Max(0.8f, Vector3.Dot(transform.position - camPos, camFwd) + 0.55f);
                Vector3 rayStart = camPos + camFwd * skipPast;

                if (Physics.Raycast(rayStart, camFwd, out RaycastHit hit, kadangMaxRange + 6f, environmentMask, QueryTriggerInteraction.Ignore))
                {
                    Vector3 rawPt = hit.normal.y > 0.55f
                        ? hit.point
                        : SnapToGround(hit.point + new Vector3(hit.normal.x, 0f, hit.normal.z).normalized * 0.55f);

                    // Clamp horizontal distance cleanly within 25.0m range!
                    Vector3 delta = rawPt - transform.position;
                    Vector3 flatD = new Vector3(delta.x, 0f, delta.z);
                    if (flatD.magnitude > kadangMaxRange)
                        rawPt = SnapToGround(transform.position + flatD.normalized * kadangMaxRange);
                    targetPos = rawPt;
                }
                else
                {
                    float fallbackDist = Mathf.Lerp(5.0f, kadangMaxRange, Mathf.InverseLerp(-0.52f, 0.20f, camFwd.y));
                    targetPos = SnapToGround(transform.position + flatFwd * fallbackDist);
                }
            }
            else
            {
                targetPos = SnapToGround(transform.position + flatFwd * 12.0f);
            }

            _kadangPreviewPos = targetPos;
            _kadangPreviewFwd = flatFwd;

            if (_kadangPreviewRing != null)
                _kadangPreviewRing.transform.position = _kadangPreviewPos + Vector3.up * 0.022f;

            if (_kadangPreviewLine != null)
            {
                Vector3 start = (_boneHandL != null && _boneHandR != null)
                    ? Vector3.Lerp(_boneHandL.position, _boneHandR.position, 0.5f)
                    : (transform.position + Vector3.up * 0.72f + transform.forward * 0.28f);
                Vector3 end = _kadangPreviewPos + Vector3.up * 0.08f;
                float dist = Vector3.Distance(start, end);
                float arcHeight = Mathf.Clamp(dist * 0.14f, 0.65f, 2.85f);

                const int samples = 28;
                _kadangPreviewLine.positionCount = samples;
                for (int i = 0; i < samples; i++)
                {
                    float u = i / (float)(samples - 1);
                    Vector3 p = Vector3.Lerp(start, end, u);
                    p.y += Mathf.Sin(u * Mathf.PI) * arcHeight;
                    _kadangPreviewLine.SetPosition(i, p);
                }
            }
        }

        private void CastKadangEcho()
        {
            UpdateKadangPreview();
            _kadangPendingPos = _kadangPreviewPos;
            _kadangPendingFwd = _kadangPreviewFwd;

            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            if (_kadangPreviewRing != null) _kadangPreviewRing.SetActive(false);
            if (_kadangPreviewArcRoot != null) _kadangPreviewArcRoot.SetActive(false);

            if (!IsMovingOrAirOrCrouch())
                transform.rotation = Quaternion.LookRotation(_kadangPendingFwd, Vector3.up);

            _kadangReadyAt = Time.time + kadangCooldown;
            _kadangCastTimer = kadangCastAnimDuration;
            _kadangCastElapsed = 0f;
            _kadangClap1Done = false;
            _kadangEchoPending = true;
            _hideSlingshotUntil = Time.time + kadangCastAnimDuration + 0.06f;

            SetJackPropsActive(false);
            SetKadangPropsActive(true);

            if (IsMovingOrAirOrCrouch())
            {
                TryCrossFade("Kadang_ClapCast", 0.04f, 1);
            }
            else
            {
                TryCrossFade("Kadang_ClapCast", 0.04f, 0);
                TryCrossFade("Kadang_ClapCast", 0.04f, 1);
            }
        }

        private void SpawnPendingKadangEcho()
        {
            _kadangEchoPending = false;
            OriangVFXFactory.SpawnKadangClopEcho(_kadangPendingPos, _kadangPendingFwd, kadangEchoDuration);
            _kadangEchoActiveUntil = Time.time + kadangEchoDuration;
            ShowToast("KADANG ECHO PLANTED (4s FAKE FOOTSTEPS)!", 2.2f);
        }

        private void TickKadangCast(float dt)
        {
            if (_kadangCastTimer <= 0f) return;
            _kadangCastElapsed += dt;
            _kadangCastTimer -= dt;

            // Clap #1 ("TOK!") at f6 (0.19s)
            if (!_kadangClap1Done && _kadangCastElapsed >= kadangClap1Delay)
            {
                _kadangClap1Done = true;
                _kadangClapKick = 0.85f;
                OriangAudioSynth.PlayKadangClapSingle(_audio, highPitch: false);
            }

            // Clap #2 PEAK ("TOK!!") at f12 (0.39s) -> sends resonant clop echo downrange!
            if (_kadangEchoPending && _kadangCastElapsed >= kadangClap2Delay)
            {
                _kadangClapKick = 1.00f;
                OriangAudioSynth.PlayKadangClapSingle(_audio, highPitch: true);
                SpawnPendingKadangEcho();
            }

            if (_kadangCastTimer <= 0f)
            {
                if (_kadangEchoPending) SpawnPendingKadangEcho();
                _kadangCastTimer = 0f;
                if (_equippedSkill != EquippedSkill.Kadang) SetKadangPropsActive(false);
                if (_equippedSkill == EquippedSkill.None && _jackCastTimer <= 0f &&
                    _anim != null && _anim.isActiveAndEnabled && _anim.layerCount > 1)
                {
                    TryCrossFade("UpperEmpty", 0.08f, 1);
                }
            }
        }

        // =====================================================================
        // ULTIMATE [X]: HEAVEN AND EARTH RETURN (LANGIT-LUPA — 2.0s FULL 100% HP REVIVE!)
        // =====================================================================

        private void TryTriggerOrCancelLangitLupa()
        {
            if (IsLangitChanneling)
            {
                if (!_langitReviveTriggered)
                    CancelLangitLupa(playReturnIdle: true);
                return;
            }
            if (IsFullBodyActionLocked || Time.time < _langitReadyAt) return;

            FlushPendingCastLaunches();
            CancelEquip(false);
            _jackCastTimer = 0f;
            _kadangCastTimer = 0f;

            // Search for any fallen teammate within 6.5m; in solo playtest spawn a Fallen Practice Buddy 2.2m ahead!
            BlendTargetBot target = FindClosestFallenAlly(langitSearchRange);
            if (target == null)
                target = SpawnFallenPracticeBuddyAhead();
            if (target == null) return;

            _langitTarget = target;
            _langitPhase = LangitPhase.Start;
            _langitPhaseTimer = 0f;
            _langitChannelElapsed = 0f;
            _langitReviveTriggered = false;

            // Face fallen teammate cleanly before bending toward Lupa (earth)
            Vector3 toTarget = _langitTarget.transform.position - transform.position;
            toTarget.y = 0f;
            if (toTarget.sqrMagnitude > 0.001f)
                transform.rotation = Quaternion.LookRotation(toTarget.normalized, Vector3.up);

            SetJackPropsActive(false);
            SetKadangPropsActive(false);

            // Bloom sunlit golden-lavender Langit-Lupa Cloud Pillar directly beneath the fallen teammate!
            if (_activeLangitPillar != null) Destroy(_activeLangitPillar);
            Vector3 pillarPos = SnapToGround(_langitTarget.transform.position);
            _activeLangitPillar = OriangVFXFactory.SpawnLangitCloudPillar(pillarPos, duration: langitChannelDuration + 0.80f);

            if (_anim != null && _anim.isActiveAndEnabled)
            {
                if (_anim.layerCount > 1)
                {
                    TryCrossFade("UpperEmpty", 0.04f, 1);
                    _anim.SetLayerWeight(1, 0f);
                }
                TryCrossFade("LangitLupa_Start", 0.06f, 0);
            }

            OriangAudioSynth.PlayLangitStart(_audio);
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
                if (flatSq <= bestDistSq && Mathf.Abs(d.y) <= 2.6f)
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
            float spawnDist = 2.2f;
            Vector3 probeOrigin = transform.position + Vector3.up * 0.50f;
            if (Physics.SphereCast(probeOrigin, 0.30f, fwd, out RaycastHit hit, spawnDist + 0.25f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                spawnDist = Mathf.Clamp(hit.distance - 0.35f, 1.0f, spawnDist);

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

        private void CancelLangitLupa(bool playReturnIdle)
        {
            _langitPhase = LangitPhase.None;
            _langitPhaseTimer = 0f;
            _langitChannelElapsed = 0f;
            _langitReviveTriggered = false;
            _langitTarget = null;
            _langitReadyAt = Mathf.Max(_langitReadyAt, Time.time + langitInterruptCooldown);
            ActivePromptBanner = "";

            if (_activeLangitPillar != null)
            {
                Destroy(_activeLangitPillar);
                _activeLangitPillar = null;
            }

            if (playReturnIdle && _anim != null && _anim.isActiveAndEnabled)
                TryCrossFade("Idle", 0.12f, 0);

            ShowToast("LANGIT-LUPA CANCELLED", 1.5f);
        }

        private void TickLangitLupa(float dt)
        {
            if (_langitPhase == LangitPhase.None) return;
            _langitPhaseTimer += dt;

            if (_langitPhase == LangitPhase.Start || _langitPhase == LangitPhase.Channel)
            {
                if (_langitTarget == null || (!_langitReviveTriggered && !_langitTarget.IsFallen))
                {
                    CancelLangitLupa(playReturnIdle: true);
                    return;
                }

                _langitChannelElapsed += dt;

                // Keep facing the levitating teammate serenely during channel
                Vector3 toTgt = _langitTarget.transform.position - transform.position;
                toTgt.y = 0f;
                if (toTgt.sqrMagnitude > 0.001f)
                    transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(toTgt.normalized, Vector3.up), dt * 8f);

                // At 0.35s into channel: trigger shared Target_LangitLupa_LiftRevive (levitates +0.50m through cloud -> FULL 100% HP!)
                if (!_langitReviveTriggered && _langitChannelElapsed >= langitTargetLiftTriggerAt)
                {
                    _langitReviveTriggered = true;
                    _langitTarget.ReviveFromFallenLangitLupa();
                }

                if (_langitPhase == LangitPhase.Start && _langitPhaseTimer >= langitStartDur)
                {
                    _langitPhase = LangitPhase.Channel;
                    _langitPhaseTimer = 0f;
                    TryCrossFade("LangitLupa_ChannelLoop", 0.08f, 0);
                }

                if (_langitChannelElapsed >= langitChannelDuration)
                {
                    CompleteLangitLupa();
                }
            }
            else if (_langitPhase == LangitPhase.Finish)
            {
                if (_langitPhaseTimer >= langitFinishDur)
                {
                    _langitPhase = LangitPhase.None;
                    _langitPhaseTimer = 0f;
                    _langitTarget = null;
                    _langitReviveTriggered = false;
                    TryCrossFade("Idle", 0.12f, 0);
                }
            }
        }

        private void CompleteLangitLupa()
        {
            if (!_langitReviveTriggered && _langitTarget != null)
            {
                _langitReviveTriggered = true;
                _langitTarget.ReviveFromFallenLangitLupa();
            }

            _langitReadyAt = Time.time + langitCooldown;
            _activeLangitPillar = null; // Let OriangLangitPillarRunner finish its smooth golden fade-out naturally!

            _langitPhase = LangitPhase.Finish;
            _langitPhaseTimer = 0f;
            TryCrossFade("LangitLupa_Finish", 0.06f, 0);
            OriangAudioSynth.PlayLangitReviveChime(_audio);
            ShowToast("LANGIT-LUPA! TEAMMATE RETURNED (FULL HP)!", 2.5f);
        }

        private void FlushPendingCastLaunches()
        {
            if (_jackLaunchPending) LaunchJackstoneFlight();
            if (_kadangEchoPending) SpawnPendingKadangEcho();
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
                    string holdState = _equippedSkill == EquippedSkill.Jackstone
                        ? "Jackstone_HoldLoop"
                        : "Kadang_HoldLoop";
                    TryCrossFade(holdState, 0.08f, 0);
                }
                _wasUpperBodyEquip = nowUpper;

                if (_equippedSkill == EquippedSkill.Jackstone)
                    UpdateJackstonePreview();
                else if (_equippedSkill == EquippedSkill.Kadang)
                    UpdateKadangPreview();
            }

            TickJackstoneCastAndFields(dt);
            TickKadangCast(dt);
            TickLangitLupa(dt);

            // Gentle dynamic FOV breath during Langit-Lupa channel
            float wantFov = IsLangitChanneling ? -3.5f : (_langitPhase == LangitPhase.Finish ? 2.5f : 0f);
            _fovOffset = Mathf.Lerp(_fovOffset, wantFov, dt * 6f);

            // Live contextual tactical prompt banner (Desktop + Mobile!)
            if (IsLangitChanneling)
            {
                float shown = Mathf.Min(_langitChannelElapsed, langitChannelDuration);
                ActivePromptBanner = $"LANGIT-LUPA · LIFTING TO HEAVEN ({shown:0.0}s / {langitChannelDuration:0.0}s)!";
            }
            else if (_equippedSkill == EquippedSkill.Jackstone)
            {
                int chg = GetJackChargesAvailable();
                ActivePromptBanner = $"JACKSTONE SCATTER ({chg}/{_jackChargeReadyAt.Length} CHG · 4m SLOW) · [LMB] SCATTER!  ·  [RMB] CANCEL";
            }
            else if (_equippedSkill == EquippedSkill.Kadang)
            {
                ActivePromptBanner = "KADANG-KADANG ECHO (25m · 4s FAKE FOOTSTEPS) · [LMB] CLOP ECHO!  ·  [RMB] CANCEL";
            }
            else
            {
                ActivePromptBanner = "";
            }
        }

        private void LateUpdate()
        {
            if (_jackBallGo != null && _jackBallGo.activeSelf)
                AnchorJackPropsToHands();

            if (_kadangShellLGo != null && _kadangShellLGo.activeSelf)
                AnchorKadangShellsToHands();
        }

        private void SetJackPropsActive(bool active)
        {
            if (_jackBallGo != null) _jackBallGo.SetActive(active);
            if (_jackStarRGo != null) _jackStarRGo.SetActive(active);
            if (_jackStarLGo != null) _jackStarLGo.SetActive(active);
        }

        private void SetKadangPropsActive(bool active)
        {
            if (_kadangShellLGo != null) _kadangShellLGo.SetActive(active);
            if (_kadangShellRGo != null) _kadangShellRGo.SetActive(active);
        }

        private void AnchorJackPropsToHands()
        {
            // Authentic Filipino dyakston live hand-prop animation:
            // Right hand bounces SM_Prop_JackBall on a crisp 0.60s parabolic toss arc with elastic rubber
            // squash-and-stretch on palm rebound while brass & silver SM_Prop_JackStar gleam in both palms!
            if (_boneHandR != null)
            {
                Vector3 fwdR = _boneHandR.up;
                if (fwdR.sqrMagnitude < 1e-4f) fwdR = transform.forward;
                fwdR.Normalize();

                float bounceY = 0f;
                float scaleY = 1f;
                float spinMult = 1f;
                if (_equippedSkill == EquippedSkill.Jackstone)
                {
                    // 0.60s dyakston beat matching 36f/2 = 18f @ 30fps (0.60s) HoldLoop toss rhythm!
                    float phase = Mathf.Repeat(Time.time / 0.60f, 1.0f);
                    if (phase < 0.14f)
                    {
                        // Palm catch cushion & playful rubber squash!
                        float sq = Mathf.Sin((phase / 0.14f) * Mathf.PI);
                        bounceY = -0.006f * sq;
                        scaleY = 1f - 0.20f * sq;
                        spinMult = 0.35f;
                    }
                    else if (phase < 0.88f)
                    {
                        // Crisp parabolic toss arc + launch stretch decaying cleanly into buoyant apex!
                        float u = (phase - 0.14f) / 0.74f;
                        bounceY = 4f * u * (1f - u) * 0.135f;
                        float launchStretch = Mathf.Exp(-u * 6.5f) * 0.18f;
                        float dropStretch = Mathf.Pow(Mathf.Clamp01((u - 0.65f) / 0.35f), 2f) * 0.08f;
                        scaleY = 1f + launchStretch + dropStretch;
                        spinMult = 1.65f;
                    }
                    else
                    {
                        // Nimble catch contact dip!
                        float u = (phase - 0.88f) / 0.12f;
                        bounceY = 0f;
                        scaleY = 1f - 0.10f * u;
                        spinMult = 0.60f;
                    }
                }

                float scaleXZ = 1f / Mathf.Sqrt(Mathf.Max(0.70f, scaleY));
                _jackBallGo.transform.position = _boneHandR.position + fwdR * 0.055f + Vector3.up * (0.042f + bounceY);
                _jackBallGo.transform.localScale = new Vector3(scaleXZ, scaleY, scaleXZ);
                _jackBallGo.transform.Rotate(135f * spinMult * Time.deltaTime, 185f * spinMult * Time.deltaTime, 0f, Space.Self);

                if (_jackStarRGo != null)
                {
                    float clinkRock = _equippedSkill == EquippedSkill.Jackstone ? Mathf.Sin(Time.time * 10.47f) * 14f : 0f;
                    _jackStarRGo.transform.position = _boneHandR.position + fwdR * 0.042f + _boneHandR.right * 0.026f;
                    _jackStarRGo.transform.rotation = _boneHandR.rotation * Quaternion.Euler(28f + clinkRock, Time.time * 78f, 18f);
                }
            }
            else
            {
                _jackBallGo.transform.position = transform.position + Vector3.up * 0.72f + transform.right * 0.24f;
                _jackBallGo.transform.localScale = Vector3.one;
                if (_jackStarRGo != null)
                    _jackStarRGo.transform.position = transform.position + Vector3.up * 0.66f + transform.right * 0.28f;
            }

            if (_jackStarLGo != null)
            {
                if (_boneHandL != null)
                {
                    Vector3 fwdL = _boneHandL.up;
                    if (fwdL.sqrMagnitude < 1e-4f) fwdL = transform.forward;
                    fwdL.Normalize();
                    float spareJostle = _equippedSkill == EquippedSkill.Jackstone ? 0.008f * Mathf.Abs(Mathf.Sin(Time.time * 5.23f)) : 0f;
                    _jackStarLGo.transform.position = _boneHandL.position + fwdL * 0.048f + Vector3.up * (0.018f + spareJostle);
                    _jackStarLGo.transform.rotation = _boneHandL.rotation * Quaternion.Euler(20f, -Time.time * 58f, 24f);
                }
                else
                {
                    _jackStarLGo.transform.position = transform.position + Vector3.up * 0.64f - transform.right * 0.24f;
                }
            }
        }

        private void AnchorKadangShellsToHands()
        {
            // Mount both halved coconut shells (bao) in hand_l & hand_r with rims facing each other so they clap cleanly!
            // Includes subtle playful stilt-rock tilt while equipped + tactile wooden recoil kick on every "TOK!" clap!
            _kadangClapKick *= Mathf.Exp(-Time.deltaTime * 18f);

            Vector3 handLPos = _boneHandL != null
                ? _boneHandL.position
                : (transform.position + Vector3.up * 0.70f - transform.right * 0.22f + transform.forward * 0.22f);
            Vector3 handRPos = _boneHandR != null
                ? _boneHandR.position
                : (transform.position + Vector3.up * 0.70f + transform.right * 0.22f + transform.forward * 0.22f);

            Vector3 lToR = handRPos - handLPos;
            Vector3 inwardL = lToR.sqrMagnitude > 1e-4f ? lToR.normalized : transform.right;
            Vector3 inwardR = -inwardL;

            float equipRock = _equippedSkill == EquippedSkill.Kadang ? Mathf.Sin(Time.time * 5.23f) * 9.5f : 0f;
            float clapSquash = 1f + 0.09f * _kadangClapKick;
            float clapInv = 1f / clapSquash;
            Vector3 clapScale = new Vector3(clapSquash, clapInv, clapSquash);

            if (_kadangShellLGo != null)
            {
                Vector3 fwdL = _boneHandL != null && _boneHandL.up.sqrMagnitude > 1e-4f
                    ? _boneHandL.up.normalized : transform.forward;
                Vector3 domeUpL = -inwardL; // Dome & abaca rope point outward; hollow rim faces right hand!
                Vector3 orthFwdL = Vector3.ProjectOnPlane(fwdL, domeUpL);
                if (orthFwdL.sqrMagnitude < 1e-4f) orthFwdL = transform.forward;
                _kadangShellLGo.transform.position = handLPos + fwdL * 0.044f + inwardL * (0.036f - 0.008f * _kadangClapKick);
                _kadangShellLGo.transform.rotation = Quaternion.LookRotation(orthFwdL.normalized, domeUpL) * Quaternion.Euler(equipRock, 0f, 0f);
                _kadangShellLGo.transform.localScale = clapScale;
            }

            if (_kadangShellRGo != null)
            {
                Vector3 fwdR = _boneHandR != null && _boneHandR.up.sqrMagnitude > 1e-4f
                    ? _boneHandR.up.normalized : transform.forward;
                Vector3 domeUpR = -inwardR; // Dome & abaca rope point outward; hollow rim faces left hand!
                Vector3 orthFwdR = Vector3.ProjectOnPlane(fwdR, domeUpR);
                if (orthFwdR.sqrMagnitude < 1e-4f) orthFwdR = transform.forward;
                _kadangShellRGo.transform.position = handRPos + fwdR * 0.044f + inwardR * (0.036f - 0.008f * _kadangClapKick);
                _kadangShellRGo.transform.rotation = Quaternion.LookRotation(orthFwdR.normalized, domeUpR) * Quaternion.Euler(-equipRock, 0f, 0f);
                _kadangShellRGo.transform.localScale = clapScale;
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
