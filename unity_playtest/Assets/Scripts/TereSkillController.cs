using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Kalyeah.Playtest
{
    /// <summary>
    /// Complete 1:1 Blender-Faithful 3-Skill Controller for Hero #7: C10_Tere
    /// (Controller — Dr. Kwak-Kwak Knot / Goma Pitikan Sleep / Trumpo Spinning Top)!
    /// Implements IYoungstarSkillController for seamless integration with BlendYoungstarTPSController,
    /// PlaytestSceneHUD, MobileTouchControls, and BlendTargetBot:
    /// - Skill 1 [Z]: Doctor Quack's Knot (Dr. Kwak-Kwak · 150 Tansan · 1 Charge · 10s CD) — equips tie-dye
    ///                SM_Prop_KwakKnotOrb in hand_r with live 3-18m 1-wall-bounce curved toss arc preview +
    ///                grounded 4.0m tie-dye preview ring; [LMB]/TOSS! launches tumbling orb that blooms
    ///                SpawnKwakTetherZone(landPos, 4.0m, 2.0s) tethering all enemies inside 4.0m with live
    ///                woven tie-dye elastic cords!
    /// - Skill 2 [C]: Rubber Band Lullaby (Goma Pitikan · 150 Tansan · 1 Charge · 9s CD) — stretches
    ///                SM_Prop_GomaBand between left finger-gun and right pinch with live 20.0m snappy straight
    ///                aim-flick line preview stopping cleanly at first wall or bot; [LMB]/FLICK! fires fast
    ///                spinning rubber band (26 m/s, 20.0m) putting hit enemy to sleep for 2.0s (wakes on ANY
    ///                damage!) with floating SleepZzzHalo!
    /// - Skill 3 [X]: Spinning Top Daze (Trumpo · 150 Tansan · 1 Charge · 12s CD) — equips wound SM_Prop_Trumpo
    ///                in hand_r + SM_Prop_TrumpoTansan with live 5.0m radius drop-spot preview (1.5-6.5m ahead);
    ///                [LMB]/SPIN! performs iconic whip-throw + 0.35s taut white tyate string snap-back, spawning
    ///                SpawnTrumpoSpinningField(landPos, 5.0m, 3.5s) dizzying enemies in 5.0m for 2.0s!
    /// </summary>
    public class TereSkillController : MonoBehaviour, IYoungstarSkillController
    {
        [Header("Core References (Auto-Wired by SceneBuilder)")]
        public BlendYoungstarTPSController tps;
        public LayerMask environmentMask = (1 << 0) | (1 << 8) | (1 << 10) | (1 << 11);

        [Header("Skill 1 [Z] — Doctor Quack's Knot (Dr. Kwak-Kwak · 150 Tansan · 1 Charge)")]
        public float kwakCooldown = 10.0f;
        public float kwakMinRange = 3.0f;
        public float kwakMaxRange = 18.0f;
        public float kwakGravity = 13.5f;
        public float kwakTetherRadius = 4.0f;
        public float kwakTetherDuration = 2.0f;
        public float kwakCastAnimDuration = 0.90f;      // 28f @ 30fps
        public float kwakReleaseDelay = 0.36f;          // f11-f12 underhand-to-side lob release!

        [Header("Skill 2 [C] — Rubber Band Lullaby (Goma Pitikan · 150 Tansan · 1 Charge)")]
        public float gomaCooldown = 9.0f;
        public float gomaMaxRange = 20.0f;
        public float gomaSpeed = 26.0f;
        public float gomaHitRadius = 0.44f;
        public float gomaSleepDuration = 2.0f;
        public float gomaCastAnimDuration = 0.82f;      // 26f @ 30fps
        public float gomaReleaseDelay = 0.19f;          // f6-f7 snappy elastic finger-gun release!

        [Header("Skill 3 [X] — Spinning Top Daze (Trumpo · 150 Tansan · 1 Charge)")]
        public float trumpoCooldown = 12.0f;
        public float trumpoMinRange = 1.5f;
        public float trumpoMaxRange = 6.5f;
        public float trumpoVortexRadius = 5.0f;
        public float trumpoSpinDuration = 3.5f;
        public float trumpoCastAnimDuration = 1.04f;    // 32f @ 30fps
        public float trumpoReleaseDelay = 0.35f;        // f11-f12 diagonal whip release!
        public float trumpoStringSnapDuration = 0.42f;  // 0.42s spiraling unspooling tyate string whip & snap-back!

        private enum EquippedSkill { None, Kwak, Goma, Trumpo }
        private enum CastAction { None, KwakToss, GomaFlick, TrumpoSpin }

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

        // Persistent handheld props & living prop animators
        private GameObject _handKwakGo;
        private GameObject _handGomaGo;
        private GameObject _handTrumpoGo;
        private GameObject _handTansanGo;
        private TereKwakOrbPulseAnim _handKwakPulse;
        private TereGomaElasticAnim  _handGomaElastic;

        // Live previews & dynamic tyate whip string
        private Material _previewLineMat;

        private GameObject _kwakArcRoot;
        private LineRenderer _kwakArcLine;
        private GameObject _kwakPreviewRing;

        private GameObject _gomaLineRoot;
        private LineRenderer _gomaPreviewLine;
        private GameObject _gomaEndRing;

        private GameObject _trumpoArcRoot;
        private LineRenderer _trumpoArcLine;
        private GameObject _trumpoPreviewRing;

        private GameObject _tyateStringRoot;
        private LineRenderer _tyateStringLine;
        private float _tyateSnapTimer;
        private Vector3 _tyateTargetPos;

        // Shared equip & cast state
        private EquippedSkill _equippedSkill = EquippedSkill.None;
        private CastAction _castAction = CastAction.None;
        private bool _wasUpperBodyEquip;
        private float _castTimer;
        private float _castElapsed;
        private bool _castPayloadFired;
        private float _hideSlingshotUntil;
        private float _fovOffset;

        // Skill 1 — Dr. Kwak-Kwak toss plan & active flights
        private struct KwakTossPlan
        {
            public Vector3 startPos;
            public Vector3 launchVel;
            public Vector3 flatDir;
            public Vector3 landPos;
        }

        private class ActiveKwakOrb
        {
            public GameObject root;
            public Transform orbTr;
            public TereKwakOrbPulseAnim pulseAnim;
            public Vector3 pos;
            public Vector3 vel;
            public float elapsed;
            public int bounces;
        }

        private float _kwakReadyAt;
        private KwakTossPlan _kwakPreviewPlan;
        private KwakTossPlan _kwakPendingPlan;
        private readonly List<Vector3> _kwakArcPts = new List<Vector3>(42);
        private readonly List<ActiveKwakOrb> _activeKwakOrbs = new List<ActiveKwakOrb>(3);
        private TereKwakTetherZoneRunner _activeKwakZone;

        // Skill 2 — Goma Pitikan straight aim plan & active rubber-band darts
        private struct GomaAimPlan
        {
            public Vector3 startPos;
            public Vector3 aimDir;
            public Vector3 flatDir;
            public Vector3 endPos;
            public float clearDist;
            public bool lockedOnBot;
        }

        private class ActiveGomaDart
        {
            public GameObject root;
            public Transform bandTr;
            public TereGomaElasticAnim elasticAnim;
            public Vector3 pos;
            public Vector3 dir;
            public float speed;
            public float traveled;
            public float maxRange;
            public float elapsed;
        }

        private float _gomaReadyAt;
        private GomaAimPlan _gomaPreviewPlan;
        private GomaAimPlan _gomaPendingPlan;
        private readonly List<ActiveGomaDart> _activeGomaDarts = new List<ActiveGomaDart>(3);

        // Skill 3 — Trumpo drop-spot plan & active spinning field
        private struct TrumpoDropPlan
        {
            public Vector3 handStart;
            public Vector3 flatDir;
            public Vector3 landPos;
        }

        private float _trumpoReadyAt;
        private TrumpoDropPlan _trumpoPreviewPlan;
        private TrumpoDropPlan _trumpoPendingPlan;
        private TereTrumpoFieldRunner _activeTrumpoField;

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
            TereVFXFactory.EnsureLoaded();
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
            if (_handKwakGo != null) Destroy(_handKwakGo);
            if (_handGomaGo != null) Destroy(_handGomaGo);
            if (_handTrumpoGo != null) Destroy(_handTrumpoGo);
            if (_handTansanGo != null) Destroy(_handTansanGo);
            if (_kwakArcRoot != null) Destroy(_kwakArcRoot);
            if (_kwakPreviewRing != null) Destroy(_kwakPreviewRing);
            if (_gomaLineRoot != null) Destroy(_gomaLineRoot);
            if (_gomaEndRing != null) Destroy(_gomaEndRing);
            if (_trumpoArcRoot != null) Destroy(_trumpoArcRoot);
            if (_trumpoPreviewRing != null) Destroy(_trumpoPreviewRing);
            if (_tyateStringRoot != null) Destroy(_tyateStringRoot);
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
            // 1. Handheld Hero Props + Living Prop Animators: Tie-Dye Knot Orb, Elastic Goma Band, Trumpo, Tansan
            _handKwakGo = TereVFXFactory.SpawnKwakKnotOrb(transform, scale: 1.04f);
            _handKwakGo.name = "PROP_Tere_HandKwakKnotOrb";
            _handKwakPulse = _handKwakGo.AddComponent<TereKwakOrbPulseAnim>();
            _handKwakPulse.Configure(TereKwakOrbPulseAnim.AnimMode.Handheld, baseScale: 1.04f);
            _handKwakGo.SetActive(false);

            _handGomaGo = TereVFXFactory.SpawnGomaBand(transform, scale: 1.0f);
            _handGomaGo.name = "PROP_Tere_HandGomaBand";
            _handGomaElastic = _handGomaGo.AddComponent<TereGomaElasticAnim>();
            _handGomaGo.SetActive(false);

            _handTrumpoGo = TereVFXFactory.SpawnTrumpo(transform, scale: 0.96f);
            _handTrumpoGo.name = "PROP_Tere_HandTrumpo";
            _handTrumpoGo.SetActive(false);

            _handTansanGo = TereVFXFactory.SpawnTrumpoTansan(transform, scale: 1.15f);
            _handTansanGo.name = "PROP_Tere_HandTrumpoTansan";
            _handTansanGo.SetActive(false);

            _previewLineMat = TereVFXFactory.CreateTerePreviewLineMat();

            // 2. Skill 1 Dr. Kwak-Kwak live curved 1-bounce toss arc + 4.0m tie-dye ground preview ring
            _kwakArcRoot = CreateLineObject(
                "FX_Tere_KwakArcPreview", _previewLineMat,
                TereVFXFactory.ColTieDyeTurq, TereVFXFactory.ColTieDyeLav, TereVFXFactory.ColTieDyeMag,
                0.054f, 0.88f, out _kwakArcLine);
            _kwakArcRoot.SetActive(false);

            _kwakPreviewRing = TereVFXFactory.SpawnGroundPreviewRing(null, kwakTetherRadius);
            _kwakPreviewRing.name = "FX_Tere_KwakPreviewRing_4m";
            _kwakPreviewRing.SetActive(false);

            // 3. Skill 2 Goma Pitikan live 20.0m snappy straight aim-flick line + compact end reticle
            _gomaLineRoot = CreateLineObject(
                "FX_Tere_GomaAimPreview", _previewLineMat,
                TereVFXFactory.ColGomaCoral, TereVFXFactory.ColGomaLav, TereVFXFactory.ColSleepTop,
                0.044f, 0.90f, out _gomaPreviewLine);
            _gomaLineRoot.SetActive(false);

            _gomaEndRing = TereVFXFactory.SpawnGroundPreviewRing(null, 0.55f);
            _gomaEndRing.name = "FX_Tere_GomaReticle";
            _gomaEndRing.SetActive(false);

            // 4. Skill 3 Trumpo live 1.5-6.5m whip drop-spot preview + exact 5.0m dizzy vortex ring!
            _trumpoArcRoot = CreateLineObject(
                "FX_Tere_TrumpoWhipPreview", _previewLineMat,
                TereVFXFactory.ColWoodGold, TereVFXFactory.ColTieDyeTurq, TereVFXFactory.ColTieDyeLav,
                0.048f, 0.86f, out _trumpoArcLine);
            _trumpoArcRoot.SetActive(false);

            _trumpoPreviewRing = TereVFXFactory.SpawnGroundPreviewRing(null, trumpoVortexRadius);
            _trumpoPreviewRing.name = "FX_Tere_TrumpoPreviewRing_5m";
            _trumpoPreviewRing.SetActive(false);

            // 5. Dynamic taut white tyate hemp string LineRenderer for Trumpo_SpinCast 0.35s snap-back!
            _tyateStringRoot = CreateLineObject(
                "FX_Tere_TrumpoTyateSnapString", _previewLineMat,
                Color.white, TereVFXFactory.ColCordHemp, Color.white,
                0.022f, 0.96f, out _tyateStringLine);
            _tyateStringRoot.SetActive(false);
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
                    new GradientAlphaKey(maxAlpha * 0.35f, 0.0f),
                    new GradientAlphaKey(maxAlpha, 0.45f),
                    new GradientAlphaKey(maxAlpha * 0.94f, 1.0f),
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
            _tyateSnapTimer = 0f;
            _fovOffset = 0f;
            ActivePromptBanner = "";

            HideAllHandProps();
            HideAllPreviews();
            if (_tyateStringRoot != null) _tyateStringRoot.SetActive(false);

            for (int i = 0; i < _activeKwakOrbs.Count; i++)
                if (_activeKwakOrbs[i].root != null) Destroy(_activeKwakOrbs[i].root);
            _activeKwakOrbs.Clear();

            for (int i = 0; i < _activeGomaDarts.Count; i++)
                if (_activeGomaDarts[i].root != null) Destroy(_activeGomaDarts[i].root);
            _activeGomaDarts.Clear();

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
            if (_handKwakGo != null) _handKwakGo.SetActive(false);
            if (_handGomaGo != null) _handGomaGo.SetActive(false);
            if (_handTrumpoGo != null) _handTrumpoGo.SetActive(false);
            if (_handTansanGo != null) _handTansanGo.SetActive(false);
        }

        private void HideAllPreviews()
        {
            if (_kwakArcRoot != null) _kwakArcRoot.SetActive(false);
            if (_kwakPreviewRing != null) _kwakPreviewRing.SetActive(false);
            if (_gomaLineRoot != null) _gomaLineRoot.SetActive(false);
            if (_gomaEndRing != null) _gomaEndRing.SetActive(false);
            if (_trumpoArcRoot != null) _trumpoArcRoot.SetActive(false);
            if (_trumpoPreviewRing != null) _trumpoPreviewRing.SetActive(false);
        }

        // =====================================================================
        // IYoungstarSkillController INPUT ENTRY POINTS
        // =====================================================================

        public void TriggerSkillSlot(int slot)
        {
            if (IsFullBodyActionLocked) return;
            if (slot == 1) ToggleEquipKwak();
            else if (slot == 2) ToggleEquipGoma();
            else if (slot == 3) ToggleEquipTrumpo();
        }

        public void FireEquippedSkillPrimary()
        {
            if (IsFullBodyActionLocked) return;
            if (_equippedSkill == EquippedSkill.Kwak)
                CastKwakToss();
            else if (_equippedSkill == EquippedSkill.Goma)
                CastGomaFlick();
            else if (_equippedSkill == EquippedSkill.Trumpo)
                CastTrumpoSpin();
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
                bool equipped = _equippedSkill == EquippedSkill.Kwak;
                bool casting  = _castAction == CastAction.KwakToss;
                bool active   = _activeKwakZone != null || _activeKwakOrbs.Count > 0;
                float cd = Mathf.Max(0f, _kwakReadyAt - Time.time);

                string sub = equipped
                    ? "LMB · TOSS! (4m)"
                    : (active
                        ? "TETHERING (2.0s)"
                        : (cd > 0.05f ? $"{cd:0.0}s" : "Z · 4m KNOT (2s)"));
                string tag = equipped ? "TOSS!" : (active ? "TETHER" : "KNOT");

                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "Z",
                    title = "DR. KWAK-KWAK",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_tere_kwak_knot",
                    accentColor = TereVFXFactory.ColTieDyeTurq,
                    isActiveOrHot = equipped || casting || active,
                    isOnCooldown = cd > 0.05f && !equipped && !casting
                };
            }
            if (slot == 2)
            {
                bool equipped = _equippedSkill == EquippedSkill.Goma;
                bool casting  = _castAction == CastAction.GomaFlick;
                bool flying   = _activeGomaDarts.Count > 0;
                float cd = Mathf.Max(0f, _gomaReadyAt - Time.time);

                string sub = equipped
                    ? "LMB · FLICK! (20m)"
                    : (flying
                        ? "SNAP! (2s SLEEP)"
                        : (cd > 0.05f ? $"{cd:0.0}s" : "C · 20m SLEEP (2s)"));
                string tag = equipped ? "FLICK!" : (flying ? "SLEEP!" : "GOMA");

                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "C",
                    title = "GOMA LULLABY",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_tere_goma_sleep",
                    accentColor = TereVFXFactory.ColGomaCoral,
                    isActiveOrHot = equipped || casting || flying,
                    isOnCooldown = cd > 0.05f && !equipped && !casting
                };
            }
            else
            {
                bool equipped = _equippedSkill == EquippedSkill.Trumpo;
                bool casting  = _castAction == CastAction.TrumpoSpin;
                bool spinning = _activeTrumpoField != null;
                float cd = Mathf.Max(0f, _trumpoReadyAt - Time.time);

                string sub = equipped
                    ? "LMB · SPIN! (5m)"
                    : (spinning
                        ? "SPINNING (5m DAZE)"
                        : (cd > 0.05f ? $"{cd:0.0}s" : "X · 5m TRUMPO (2s)"));
                string tag = equipped ? "SPIN!" : (spinning ? "SPINNING" : "TRUMPO");

                return new YoungstarSkillSlotHUD
                {
                    keyLabel = "X",
                    title = "TRUMPO DAZE",
                    subtitle = sub,
                    mobileTag = tag,
                    iconResource = "HUDIcons/ico_tere_trumpo_daze",
                    accentColor = TereVFXFactory.ColWoodGold,
                    isActiveOrHot = equipped || casting || spinning,
                    isOnCooldown = cd > 0.05f && !equipped && !casting
                };
            }
        }

        public YoungstarMobileActionOverrides GetMobileActionOverrides()
        {
            if (_equippedSkill == EquippedSkill.Kwak)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "TOSS!",
                    fireRingColor = TereVFXFactory.ColTieDyeTurq,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = TereVFXFactory.ColTieDyeMag
                };
            }
            if (_equippedSkill == EquippedSkill.Goma)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "FLICK!",
                    fireRingColor = TereVFXFactory.ColGomaCoral,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = TereVFXFactory.ColTieDyeMag
                };
            }
            if (_equippedSkill == EquippedSkill.Trumpo)
            {
                return new YoungstarMobileActionOverrides
                {
                    overrideFire = true,
                    fireLabel = "SPIN!",
                    fireRingColor = TereVFXFactory.ColWoodGold,
                    overrideSecondaryOnAimBtn = true,
                    secondaryLabel = "CANCEL",
                    secondaryRingColor = TereVFXFactory.ColTieDyeMag
                };
            }
            return default;
        }

        // =====================================================================
        // SKILL 1 [Z]: DOCTOR QUACK'S KNOT (3-18m 1-BOUNCE ARC · 4m TETHER 2s!)
        // =====================================================================

        private void ToggleEquipKwak()
        {
            if (_equippedSkill == EquippedSkill.Kwak)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _kwakReadyAt)
            {
                ShowToast($"DR. KWAK-KWAK RECHARGING ({(_kwakReadyAt - Time.time):0.0}s)!", 1.2f);
                return;
            }

            CancelEquip(false);
            _equippedSkill = EquippedSkill.Kwak;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            HideAllHandProps();
            HideAllPreviews();
            if (_handKwakGo != null) _handKwakGo.SetActive(true);
            if (_kwakArcRoot != null) _kwakArcRoot.SetActive(true);
            if (_kwakPreviewRing != null) _kwakPreviewRing.SetActive(true);

            TereAudioSynth.PlayKwakEquip(_audio);
            TryCrossFade("Kwak_Equip", 0.05f, 0);
            TryCrossFade("Kwak_Equip", 0.05f, 1);
            UpdateKwakPreview();
        }

        private KwakTossPlan ComputeKwakTossPlan(List<Vector3> outArcPts)
        {
            Vector3 startPos = _boneHandR != null
                ? _boneHandR.position + Vector3.up * 0.05f
                : (transform.position + Vector3.up * 0.72f + transform.right * 0.22f + transform.forward * 0.18f);

            Transform camTr = GetActiveCameraTransform();
            Vector3 flatFwd = GetCameraFlatForward();
            Vector3 aimDir = camTr != null ? camTr.forward : flatFwd;

            float pitchT = Mathf.InverseLerp(-0.48f, 0.36f, aimDir.y);
            float desiredDist = Mathf.Lerp(kwakMinRange, kwakMaxRange, pitchT);

            if (camTr != null)
            {
                float skipPast = Mathf.Max(0.75f, Vector3.Dot(transform.position - camTr.position, aimDir) + 0.45f);
                if (Physics.Raycast(camTr.position + aimDir * skipPast, aimDir, out RaycastHit aimHit, kwakMaxRange + 4f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                {
                    if (aimHit.normal.y > 0.55f)
                    {
                        float d = Vector3.Distance(new Vector3(startPos.x, 0f, startPos.z), new Vector3(aimHit.point.x, 0f, aimHit.point.z));
                        if (d >= kwakMinRange && d <= kwakMaxRange)
                            desiredDist = Mathf.Clamp(d, kwakMinRange, kwakMaxRange);
                    }
                }
            }

            // Compute ballistic lob velocity cleanly reaching desiredDist with springy underhand arc!
            float flightEst = Mathf.Lerp(0.46f, 1.18f, Mathf.InverseLerp(kwakMinRange, kwakMaxRange, desiredDist));
            float horizSpeed = Mathf.Clamp(desiredDist / Mathf.Max(0.35f, flightEst), 5.2f, 17.5f);
            float upVel = Mathf.Clamp(0.5f * kwakGravity * flightEst - 0.55f / Mathf.Max(0.35f, flightEst), 2.8f, 8.2f);
            Vector3 launchVel = flatFwd * horizSpeed + Vector3.up * upVel;

            // Step exact 1-wall-bounce ground-landing trajectory so preview == live flight 1:1!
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
                if (StepKwakSimulation(ref simPos, ref simVel, ref bounces, stepDt))
                {
                    outArcPts?.Add(simPos);
                    landed = true;
                    break;
                }
                outArcPts?.Add(simPos);
            }

            Vector3 landPos = landed ? simPos : SnapToGround(simPos);
            return new KwakTossPlan
            {
                startPos = startPos,
                launchVel = launchVel,
                flatDir = flatFwd,
                landPos = landPos
            };
        }

        private bool StepKwakSimulation(ref Vector3 pos, ref Vector3 vel, ref int bounces, float dt)
        {
            vel.y -= kwakGravity * dt;
            Vector3 seg = vel * dt;
            float segDist = seg.magnitude;
            if (segDist <= 0.0004f) return false;

            if (Physics.SphereCast(pos, 0.085f, seg / segDist, out RaycastHit hit, segDist + 0.04f, WallOnlyMask, QueryTriggerInteraction.Ignore))
            {
                if (hit.collider != null && hit.collider.transform.IsChildOf(transform))
                {
                    pos += seg;
                    return false;
                }

                // Walkable ground/floor surface -> immediate tether knot bloom!
                if (hit.normal.y >= 0.55f)
                {
                    pos = hit.point;
                    return true;
                }

                // Crisp 1-wall bounce off vertical BRANCH facades & Escolta pillars!
                if (bounces < 1)
                {
                    bounces++;
                    pos = hit.point + hit.normal * 0.11f;
                    Vector3 refl = Vector3.Reflect(vel, hit.normal);
                    vel = new Vector3(refl.x * 0.62f, Mathf.Clamp(refl.y * 0.65f, -6f, 4.2f), refl.z * 0.62f);
                    return false;
                }

                // Second wall contact -> drop straight down to floor and bloom!
                pos = SnapToGround(hit.point + hit.normal * 0.14f);
                return true;
            }

            pos += seg;
            return false;
        }

        private void UpdateKwakPreview()
        {
            _kwakPreviewPlan = ComputeKwakTossPlan(_kwakArcPts);

            if (_kwakArcLine != null && _kwakArcPts.Count >= 2)
            {
                _kwakArcLine.positionCount = _kwakArcPts.Count;
                for (int i = 0; i < _kwakArcPts.Count; i++)
                    _kwakArcLine.SetPosition(i, _kwakArcPts[i]);
            }

            if (_kwakPreviewRing != null)
                _kwakPreviewRing.transform.position = _kwakPreviewPlan.landPos + Vector3.up * 0.02f;
        }

        private void CastKwakToss()
        {
            UpdateKwakPreview();
            _kwakPendingPlan = _kwakPreviewPlan;

            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            HideAllPreviews();

            transform.rotation = Quaternion.LookRotation(_kwakPendingPlan.flatDir, Vector3.up);
            _kwakReadyAt = Time.time + kwakCooldown;
            StartFullBodyCast(CastAction.KwakToss, kwakCastAnimDuration, "Kwak_TossCast");
            if (_handKwakGo != null) _handKwakGo.SetActive(true);
        }

        private void ExecuteKwakTossRelease()
        {
            if (_handKwakGo != null) _handKwakGo.SetActive(false);

            Vector3 spawnPos = _boneHandR != null
                ? _boneHandR.position + Vector3.up * 0.04f
                : _kwakPendingPlan.startPos;

            var root = new GameObject("FX_Tere_KwakOrbFlight");
            root.transform.position = spawnPos;
            var orbGo = TereVFXFactory.SpawnKwakKnotOrb(root.transform, scale: 1.38f);
            var flightPulse = orbGo.AddComponent<TereKwakOrbPulseAnim>();
            flightPulse.Configure(TereKwakOrbPulseAnim.AnimMode.Flight, baseScale: 1.38f);
            flightPulse.TriggerWallBounceSquish();

            // Soft tie-dye ribbon trail behind the tossing cloth knot orb!
            var tr = root.AddComponent<TrailRenderer>();
            tr.sharedMaterial = _previewLineMat;
            tr.time = 0.24f;
            tr.startWidth = 0.085f;
            tr.endWidth = 0.012f;
            tr.shadowCastingMode = ShadowCastingMode.Off;
            tr.receiveShadows = false;
            var grad = new Gradient();
            grad.SetKeys(
                new[]
                {
                    new GradientColorKey(TereVFXFactory.ColTieDyeTurq, 0.0f),
                    new GradientColorKey(TereVFXFactory.ColTieDyeLav,  0.5f),
                    new GradientColorKey(TereVFXFactory.ColTieDyeMag,  1.0f),
                },
                new[]
                {
                    new GradientAlphaKey(0.86f, 0.0f),
                    new GradientAlphaKey(0.00f, 1.0f),
                });
            tr.colorGradient = grad;

            TereAudioSynth.PlayKwakToss(_audio);

            _activeKwakOrbs.Add(new ActiveKwakOrb
            {
                root = root,
                orbTr = orbGo.transform,
                pulseAnim = flightPulse,
                pos = spawnPos,
                vel = _kwakPendingPlan.launchVel,
                elapsed = 0f,
                bounces = 0
            });
        }

        private void TickActiveKwakOrbs(float dt)
        {
            for (int i = _activeKwakOrbs.Count - 1; i >= 0; i--)
            {
                var orb = _activeKwakOrbs[i];
                orb.elapsed += dt;

                int prevBounces = orb.bounces;
                bool landed = StepKwakSimulation(ref orb.pos, ref orb.vel, ref orb.bounces, dt);
                if (orb.bounces > prevBounces && orb.pulseAnim != null)
                    orb.pulseAnim.TriggerWallBounceSquish();
                if (orb.elapsed >= 2.2f)
                {
                    orb.pos = SnapToGround(orb.pos);
                    landed = true;
                }

                if (orb.root != null)
                {
                    orb.root.transform.position = orb.pos;
                    if (orb.orbTr != null)
                        orb.orbTr.Rotate(540f * dt, 780f * dt, 260f * dt, Space.Self);
                }

                if (landed)
                {
                    Vector3 landPos = SnapToGroundNear(orb.pos, orb.pos.y);
                    if (orb.root != null) Destroy(orb.root);
                    _activeKwakOrbs.RemoveAt(i);
                    DeployKwakTetherZone(landPos);
                }
            }
        }

        private void DeployKwakTetherZone(Vector3 landPos)
        {
            _activeKwakZone = TereVFXFactory.SpawnKwakTetherZone(landPos, kwakTetherRadius, kwakTetherDuration);
            TereAudioSynth.PlayKwakZoneBind(landPos + Vector3.up * 0.35f);

            if (_activeKwakZone != null && _activeKwakZone.InitialCapturedCount > 0)
            {
                PlaytestHitmarker.Trigger(TereVFXFactory.ColTieDyeTurq, false);
                ShowToast("DR. KWAK-KWAK! TETHERED ENEMIES (2.0s)!", 2.4f);
            }
            else
            {
                ShowToast("DR. KWAK-KWAK! KNOT ZONE ACTIVE (4m · 2.0s)!", 2.2f);
            }
        }

        // =====================================================================
        // SKILL 2 [C]: RUBBER BAND LULLABY (20m GOMA PITIKAN · 2.0s SLEEP!)
        // =====================================================================

        private void ToggleEquipGoma()
        {
            if (_equippedSkill == EquippedSkill.Goma)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _gomaReadyAt)
            {
                ShowToast($"GOMA LULLABY RECHARGING ({(_gomaReadyAt - Time.time):0.0}s)!", 1.2f);
                return;
            }

            CancelEquip(false);
            _equippedSkill = EquippedSkill.Goma;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            HideAllHandProps();
            HideAllPreviews();
            if (_handGomaGo != null) _handGomaGo.SetActive(true);
            if (_gomaLineRoot != null) _gomaLineRoot.SetActive(true);
            if (_gomaEndRing != null) _gomaEndRing.SetActive(true);

            TereAudioSynth.PlayGomaEquip(_audio);
            TryCrossFade("Goma_Equip", 0.05f, 0);
            TryCrossFade("Goma_Equip", 0.05f, 1);
            UpdateGomaPreview();
        }

        private Vector3 GetGomaMuzzleWorldPos()
        {
            if (_boneHandL != null)
            {
                Vector3 fwd = GetCameraFlatForward();
                return _boneHandL.position + fwd * 0.07f + Vector3.up * 0.03f;
            }
            return transform.position + Vector3.up * 0.72f + transform.forward * 0.36f;
        }

        private GomaAimPlan ComputeGomaAimPlan()
        {
            Transform camTr = GetActiveCameraTransform();
            Vector3 flatFwd = GetCameraFlatForward();
            Vector3 startPos = GetGomaMuzzleWorldPos();

            // Resolve exact 3D crosshair aim target out to gomaMaxRange (stopping on wall OR enemy bot!)
            Vector3 targetPt = startPos + (camTr != null ? camTr.forward : flatFwd) * gomaMaxRange;
            int combinedMask = WallOnlyMask | (1 << 11);
            if (camTr != null)
            {
                Vector3 camDir = camTr.forward;
                float skipPast = Mathf.Max(0.75f, Vector3.Dot(transform.position - camTr.position, camDir) + 0.45f);
                if (Physics.Raycast(camTr.position + camDir * skipPast, camDir, out RaycastHit camHit, gomaMaxRange + 6f, combinedMask, QueryTriggerInteraction.Ignore))
                {
                    if (camHit.collider == null || !camHit.collider.transform.IsChildOf(transform))
                        targetPt = camHit.point;
                }
            }

            Vector3 aimVec = targetPt - startPos;
            Vector3 aimDir = aimVec.sqrMagnitude > 0.01f ? aimVec.normalized : flatFwd;
            float clearDist = gomaMaxRange;
            bool lockedOnBot = false;

            // 1. Check first solid wall hit along straight 20.0m flick line
            if (Physics.Raycast(startPos, aimDir, out RaycastHit wallHit, gomaMaxRange, WallOnlyMask, QueryTriggerInteraction.Ignore))
            {
                if (wallHit.collider == null || !wallHit.collider.transform.IsChildOf(transform))
                    clearDist = Mathf.Min(clearDist, Mathf.Max(0.35f, wallHit.distance));
            }

            // 2. Check first active BlendTargetBot along the unobstructed line segment!
            if (TryFindBotAlongSegment(startPos, startPos + aimDir * clearDist, gomaHitRadius, out _, out float botDist))
            {
                clearDist = Mathf.Min(clearDist, botDist);
                lockedOnBot = true;
            }

            Vector3 flatAim = new Vector3(aimDir.x, 0f, aimDir.z);
            if (flatAim.sqrMagnitude < 1e-4f) flatAim = flatFwd;
            else flatAim.Normalize();

            return new GomaAimPlan
            {
                startPos = startPos,
                aimDir = aimDir,
                flatDir = flatAim,
                endPos = startPos + aimDir * clearDist,
                clearDist = clearDist,
                lockedOnBot = lockedOnBot
            };
        }

        private void UpdateGomaPreview()
        {
            _gomaPreviewPlan = ComputeGomaAimPlan();

            if (_gomaPreviewLine != null)
            {
                const int segs = 12;
                _gomaPreviewLine.positionCount = segs;
                for (int i = 0; i < segs; i++)
                {
                    float u = i / (float)(segs - 1);
                    _gomaPreviewLine.SetPosition(i, Vector3.Lerp(_gomaPreviewPlan.startPos, _gomaPreviewPlan.endPos, u));
                }

                // Brighten crisp coral-lavender preview beam slightly when aimed directly onto an enemy bot!
                _gomaPreviewLine.startWidth = _gomaPreviewPlan.lockedOnBot ? 0.056f : 0.042f;
                _gomaPreviewLine.endWidth = _gomaPreviewPlan.lockedOnBot ? 0.046f : 0.032f;
            }

            if (_gomaEndRing != null)
            {
                Vector3 gPt = SnapToGroundNear(_gomaPreviewPlan.endPos, _gomaPreviewPlan.endPos.y);
                _gomaEndRing.transform.position = gPt + Vector3.up * 0.025f;
            }
        }

        private void CastGomaFlick()
        {
            UpdateGomaPreview();
            _gomaPendingPlan = _gomaPreviewPlan;

            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            HideAllPreviews();

            transform.rotation = Quaternion.LookRotation(_gomaPendingPlan.flatDir, Vector3.up);
            _gomaReadyAt = Time.time + gomaCooldown;
            StartFullBodyCast(CastAction.GomaFlick, gomaCastAnimDuration, "Goma_FlickCast");
            if (_handGomaGo != null) _handGomaGo.SetActive(true);
        }

        private void ExecuteGomaFlickRelease()
        {
            if (_handGomaGo != null) _handGomaGo.SetActive(false);

            Vector3 spawnPos = GetGomaMuzzleWorldPos();
            Vector3 shotDir = (_gomaPendingPlan.endPos - spawnPos);
            if (shotDir.sqrMagnitude < 0.04f) shotDir = _gomaPendingPlan.aimDir;
            else shotDir.Normalize();

            var root = new GameObject("FX_Tere_GomaBandDart_Live");
            root.transform.position = spawnPos;
            root.transform.rotation = Quaternion.LookRotation(shotDir, Vector3.up);

            var bandGo = TereVFXFactory.SpawnGomaBand(root.transform, scale: 1.48f);
            var dartElastic = bandGo.AddComponent<TereGomaElasticAnim>();
            dartElastic.SetFlightMode();

            // Sleek elastic rubber-band ribbon trail in flight!
            var tr = root.AddComponent<TrailRenderer>();
            tr.sharedMaterial = _previewLineMat;
            tr.time = 0.16f;
            tr.startWidth = 0.052f;
            tr.endWidth = 0.006f;
            tr.shadowCastingMode = ShadowCastingMode.Off;
            tr.receiveShadows = false;
            var grad = new Gradient();
            grad.SetKeys(
                new[]
                {
                    new GradientColorKey(TereVFXFactory.ColGomaCoral, 0.0f),
                    new GradientColorKey(TereVFXFactory.ColGomaLav,   0.55f),
                    new GradientColorKey(TereVFXFactory.ColSleepTop,  1.0f),
                },
                new[]
                {
                    new GradientAlphaKey(0.92f, 0.0f),
                    new GradientAlphaKey(0.00f, 1.0f),
                });
            tr.colorGradient = grad;

            TereAudioSynth.PlayGomaFlick(_audio);

            _activeGomaDarts.Add(new ActiveGomaDart
            {
                root = root,
                bandTr = bandGo.transform,
                elasticAnim = dartElastic,
                pos = spawnPos,
                dir = shotDir,
                speed = gomaSpeed,
                traveled = 0f,
                maxRange = gomaMaxRange,
                elapsed = 0f
            });
        }

        private void TickActiveGomaDarts(float dt)
        {
            for (int i = _activeGomaDarts.Count - 1; i >= 0; i--)
            {
                var d = _activeGomaDarts[i];
                d.elapsed += dt;

                float remaining = Mathf.Max(0f, d.maxRange - d.traveled);
                float stepDist = Mathf.Min(d.speed * dt, remaining);
                Vector3 nextPos = d.pos + d.dir * stepDist;

                // 1. Check wall collision along step
                bool hitWall = false;
                float wallDist = stepDist + 0.05f;
                Vector3 wallPt = nextPos;
                if (stepDist > 0.0005f &&
                    Physics.SphereCast(d.pos, 0.06f, d.dir, out RaycastHit wHit, stepDist + 0.05f, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                    (wHit.collider == null || !wHit.collider.transform.IsChildOf(transform)))
                {
                    hitWall = true;
                    wallDist = wHit.distance;
                    wallPt = wHit.point + wHit.normal * 0.06f;
                }

                // 2. Check BlendTargetBot hit along unobstructed step!
                Vector3 botCheckEnd = hitWall ? (d.pos + d.dir * wallDist) : nextPos;
                if (TryFindBotAlongSegment(d.pos, botCheckEnd, gomaHitRadius, out BlendTargetBot hitBot, out float botDist))
                {
                    Vector3 impactPos = d.pos + d.dir * botDist;
                    hitBot.TriggerGomaSleep(gomaSleepDuration);
                    TereVFXFactory.ApplySleepZzzHalo(hitBot, gomaSleepDuration);
                    TereVFXFactory.SpawnGomaImpactPop(impactPos, isSleepHit: true);
                    TereAudioSynth.PlayGomaSleepHit(impactPos);
                    PlaytestHitmarker.Trigger(TereVFXFactory.ColMistLav, false);
                    ShowToast("GOMA LULLABY! ENEMY ASLEEP (2.0s · WAKES ON DMG)!", 2.4f);

                    if (d.root != null) Destroy(d.root);
                    _activeGomaDarts.RemoveAt(i);
                    continue;
                }

                if (hitWall)
                {
                    TereVFXFactory.SpawnGomaImpactPop(wallPt, isSleepHit: false);
                    if (d.root != null) Destroy(d.root);
                    _activeGomaDarts.RemoveAt(i);
                    continue;
                }

                d.pos = nextPos;
                d.traveled += stepDist;

                if (d.root != null)
                {
                    d.root.transform.position = d.pos;
                    if (d.bandTr != null)
                    {
                        // Fast snappy end-over-end rubber-band spin in flight!
                        d.bandTr.Rotate(1650f * dt, 0f, 840f * dt, Space.Self);
                    }
                }

                if (d.traveled >= d.maxRange - 0.01f || d.elapsed >= 1.4f)
                {
                    if (d.root != null) Destroy(d.root);
                    _activeGomaDarts.RemoveAt(i);
                }
            }
        }

        // =====================================================================
        // SKILL 3 [X]: SPINNING TOP DAZE (TRUMPO · 5m VORTEX · 3.5s · 2.0s DAZE!)
        // =====================================================================

        private void ToggleEquipTrumpo()
        {
            if (_equippedSkill == EquippedSkill.Trumpo)
            {
                CancelEquip(true);
                return;
            }
            if (Time.time < _trumpoReadyAt)
            {
                ShowToast($"TRUMPO DAZE RECHARGING ({(_trumpoReadyAt - Time.time):0.0}s)!", 1.2f);
                return;
            }

            CancelEquip(false);
            _equippedSkill = EquippedSkill.Trumpo;
            _wasUpperBodyEquip = IsMovingOrAirOrCrouch();

            HideAllHandProps();
            HideAllPreviews();
            if (_handTrumpoGo != null) _handTrumpoGo.SetActive(true);
            if (_handTansanGo != null) _handTansanGo.SetActive(true);
            if (_trumpoArcRoot != null) _trumpoArcRoot.SetActive(true);
            if (_trumpoPreviewRing != null) _trumpoPreviewRing.SetActive(true);

            TereAudioSynth.PlayTrumpoEquip(_audio);
            TryCrossFade("Trumpo_Equip", 0.05f, 0);
            TryCrossFade("Trumpo_Equip", 0.05f, 1);
            UpdateTrumpoPreview();
        }

        private TrumpoDropPlan ComputeTrumpoDropPlan()
        {
            Transform camTr = GetActiveCameraTransform();
            Vector3 flatFwd = GetCameraFlatForward();
            Vector3 aimDir = camTr != null ? camTr.forward : flatFwd;

            float pitchT = Mathf.InverseLerp(-0.52f, 0.20f, aimDir.y);
            float dist = Mathf.Lerp(trumpoMinRange, trumpoMaxRange, pitchT);

            if (camTr != null)
            {
                float skipPast = Mathf.Max(0.75f, Vector3.Dot(transform.position - camTr.position, aimDir) + 0.45f);
                if (Physics.Raycast(camTr.position + aimDir * skipPast, aimDir, out RaycastHit hit, trumpoMaxRange + 4.5f, WallOnlyMask, QueryTriggerInteraction.Ignore))
                {
                    if (hit.normal.y > 0.55f)
                    {
                        Vector3 dFlat = hit.point - transform.position;
                        dFlat.y = 0f;
                        dist = Mathf.Clamp(dFlat.magnitude, trumpoMinRange, trumpoMaxRange);
                    }
                }
            }

            // Clamp cleanly before any blocking BRANCH wall along the drop direction!
            Vector3 chestOrigin = transform.position + Vector3.up * 0.55f;
            if (Physics.SphereCast(chestOrigin, 0.24f, flatFwd, out RaycastHit wHit, dist, WallOnlyMask, QueryTriggerInteraction.Ignore) &&
                (wHit.collider == null || !wHit.collider.transform.IsChildOf(transform)) &&
                Mathf.Abs(wHit.normal.y) < 0.60f)
            {
                dist = Mathf.Clamp(wHit.distance - 0.35f, 0.9f, trumpoMaxRange);
            }

            Vector3 landPos = SnapToGroundNear(transform.position + flatFwd * dist, transform.position.y);
            Vector3 handStart = _boneHandR != null
                ? _boneHandR.position
                : (transform.position + Vector3.up * 0.84f + transform.right * 0.22f);

            return new TrumpoDropPlan
            {
                handStart = handStart,
                flatDir = flatFwd,
                landPos = landPos
            };
        }

        private void UpdateTrumpoPreview()
        {
            _trumpoPreviewPlan = ComputeTrumpoDropPlan();

            if (_trumpoPreviewRing != null)
                _trumpoPreviewRing.transform.position = _trumpoPreviewPlan.landPos + Vector3.up * 0.02f;

            if (_trumpoArcLine != null)
            {
                const int pts = 16;
                _trumpoArcLine.positionCount = pts;
                Vector3 p0 = _trumpoPreviewPlan.handStart;
                Vector3 p1 = _trumpoPreviewPlan.landPos + Vector3.up * 0.14f;
                for (int i = 0; i < pts; i++)
                {
                    float u = i / (float)(pts - 1);
                    Vector3 pt = Vector3.Lerp(p0, p1, u);
                    pt.y += Mathf.Sin(u * Mathf.PI) * 0.42f;
                    _trumpoArcLine.SetPosition(i, pt);
                }
            }
        }

        private void CastTrumpoSpin()
        {
            UpdateTrumpoPreview();
            _trumpoPendingPlan = _trumpoPreviewPlan;

            _equippedSkill = EquippedSkill.None;
            _wasUpperBodyEquip = false;
            HideAllPreviews();

            transform.rotation = Quaternion.LookRotation(_trumpoPendingPlan.flatDir, Vector3.up);
            _trumpoReadyAt = Time.time + trumpoCooldown;
            StartFullBodyCast(CastAction.TrumpoSpin, trumpoCastAnimDuration, "Trumpo_SpinCast");
            if (_handTrumpoGo != null) _handTrumpoGo.SetActive(true);
            if (_handTansanGo != null) _handTansanGo.SetActive(true);
        }

        private void ExecuteTrumpoSpinRelease()
        {
            // Wooden Trumpo hits the street spinning matining; flattened Tansan cap stays in Tere's fist for snap-back!
            if (_handTrumpoGo != null) _handTrumpoGo.SetActive(false);

            Vector3 landPos = _trumpoPendingPlan.landPos;
            _activeTrumpoField = TereVFXFactory.SpawnTrumpoSpinningField(landPos, trumpoVortexRadius, trumpoSpinDuration);
            TereAudioSynth.PlayTrumpoWhipSnap(_audio);

            // Launch 0.35s dynamic taut white tyate string snap-back from Tere's right hand to the spinning Trumpo!
            _tyateTargetPos = landPos + Vector3.up * 0.14f;
            _tyateSnapTimer = trumpoStringSnapDuration;
            if (_tyateStringRoot != null) _tyateStringRoot.SetActive(true);

            ShowToast("TRUMPO SPINNING! DIZZY VORTEX (5m · 2.0s DAZE)!", 2.5f);
        }

        private void TickTyateSnapString(float dt)
        {
            if (_tyateSnapTimer <= 0f) return;
            _tyateSnapTimer -= dt;
            if (_tyateSnapTimer <= 0f)
            {
                _tyateSnapTimer = 0f;
                if (_tyateStringRoot != null) _tyateStringRoot.SetActive(false);
                return;
            }

            if (_tyateStringLine == null) return;
            float u = 1f - Mathf.Clamp01(_tyateSnapTimer / Mathf.Max(0.06f, trumpoStringSnapDuration));

            Vector3 handPos = _boneHandR != null
                ? _boneHandR.position
                : (transform.position + Vector3.up * 0.65f + transform.right * 0.25f);

            // Authentic Filipino Trumpo Unspooling Spiraling *Tyate* String Whip!
            // Phase A (u: 0.00..0.46): 1.8 rapidly unspooling helical coils peel dynamically off the spinning
            //   Trumpo's hardwood waist (1750 deg/s!) transitioning seamlessly into a taut chord up to Tere's tansan fist!
            // Phase B (u: 0.46..1.00): Free tip whips sharply off the top in a lively traveling S-curl wave back to fist!
            const int totalPts = 32;
            const int coilPts  = 12;
            _tyateStringLine.positionCount = totalPts;

            Vector3 topBase = _tyateTargetPos;
            Vector3 toHandFlat = handPos - topBase;
            toHandFlat.y = 0f;
            Vector3 fwdDir = toHandFlat.sqrMagnitude > 1e-4f ? toHandFlat.normalized : transform.forward;
            Vector3 sideDir = Vector3.Cross(Vector3.up, fwdDir);
            if (sideDir.sqrMagnitude < 1e-4f) sideDir = transform.right;
            else sideDir.Normalize();

            if (u < 0.46f)
            {
                float unspool01 = u / 0.46f;
                float turnsLeft = Mathf.Lerp(1.85f, 0.08f, unspool01 * unspool01);
                float spinPhase = u * 34f; // blazing unspool rotation matching matining launch!
                float baseR = 0.092f;

                Vector3 peelPt = topBase + Vector3.up * 0.06f;
                for (int i = 0; i < coilPts; i++)
                {
                    float c = i / (float)(coilPts - 1);
                    float ang = spinPhase + c * turnsLeft * Mathf.PI * 2f;
                    // Outermost turn flares smoothly outward as it peels off the Trumpo waist!
                    float rad = baseR * Mathf.Lerp(0.92f, 1.35f + 0.35f * unspool01, c * c);
                    float yOff = Mathf.Lerp(-0.025f, 0.065f + 0.045f * unspool01, c);
                    Vector3 coilPos = topBase
                        + fwdDir  * (Mathf.Cos(ang) * rad)
                        + sideDir * (Mathf.Sin(ang) * rad)
                        + Vector3.up * yOff;
                    _tyateStringLine.SetPosition(i, coilPos);
                    if (i == coilPts - 1) peelPt = coilPos;
                }

                // Taut whip span from the peeling coil straight up to Tere's tansan-gripped fist!
                int spanCount = totalPts - coilPts;
                for (int j = 0; j < spanCount; j++)
                {
                    float s = (j + 1) / (float)spanCount;
                    Vector3 pt = Vector3.Lerp(peelPt, handPos, s);
                    float env = Mathf.Sin(s * Mathf.PI);
                    // High-tension unspooling flutter wave near the peeling Trumpo end
                    float flutter = (1f - s * 0.5f) * 0.032f * Mathf.Sin(s * Mathf.PI * 3.0f - u * 44f) * env;
                    pt += sideDir * flutter + Vector3.up * (0.018f * Mathf.Cos(s * Mathf.PI * 2f + u * 30f) * env);
                    _tyateStringLine.SetPosition(coilPts + j, pt);
                }

                _tyateStringLine.startWidth = 0.022f;
                _tyateStringLine.endWidth   = 0.024f;
            }
            else
            {
                // Phase B: Snapped free! Crisp traveling S-curl whip retracting straight into Tere's tansan fist!
                float retract01 = Mathf.SmoothStep(0.46f, 1.0f, u);
                Vector3 distalPos = Vector3.Lerp(topBase + Vector3.up * 0.08f, handPos, retract01);

                Vector3 span = handPos - distalPos;
                Vector3 whipSide = Vector3.Cross(Vector3.up, span.sqrMagnitude > 1e-4f ? span.normalized : transform.forward);
                if (whipSide.sqrMagnitude < 1e-4f) whipSide = transform.right;
                else whipSide.Normalize();

                float whipAmp = Mathf.Lerp(0.16f, 0.02f, retract01) * Mathf.Sin((1f - retract01 * 0.55f) * Mathf.PI * 0.5f);
                for (int i = 0; i < totalPts; i++)
                {
                    float s = i / (float)(totalPts - 1); // 0 = whipping free tip, 1 = Tere's tansan fist
                    Vector3 pt = Vector3.Lerp(distalPos, handPos, s);
                    // Free tip curls freely while hand end stays anchored in fist!
                    float tipEnv = Mathf.Pow(1f - s, 0.72f) * Mathf.Sin(Mathf.Clamp01(s * 1.15f + 0.08f) * Mathf.PI);
                    float curlX = Mathf.Sin(s * Mathf.PI * 3.2f - u * 36f) * whipAmp * tipEnv;
                    float curlY = Mathf.Cos(s * Mathf.PI * 2.4f - u * 28f) * whipAmp * 0.65f * tipEnv;
                    pt += whipSide * curlX + Vector3.up * curlY;
                    _tyateStringLine.SetPosition(i, pt);
                }

                float widthFade = Mathf.Lerp(0.024f, 0.006f, retract01);
                _tyateStringLine.startWidth = widthFade * 0.75f;
                _tyateStringLine.endWidth   = widthFade;
            }
        }

        // =====================================================================
        // FULL-BODY CAST RUNNER (KWAK TOSS, GOMA FLICK, TRUMPO SPIN)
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
                float triggerAt = _castAction == CastAction.KwakToss ? kwakReleaseDelay
                                : (_castAction == CastAction.GomaFlick ? gomaReleaseDelay : trumpoReleaseDelay);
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
            if (action == CastAction.KwakToss) ExecuteKwakTossRelease();
            else if (action == CastAction.GomaFlick) ExecuteGomaFlickRelease();
            else if (action == CastAction.TrumpoSpin) ExecuteTrumpoSpinRelease();
        }

        // =====================================================================
        // FRAME UPDATE & HAND-LOCKED PROP ANCHORING
        // =====================================================================

        private void Update()
        {
            float dt = Time.deltaTime;

            // Movement-aware standing <-> moving Layer 0/1 handoff + live previews!
            if (_equippedSkill != EquippedSkill.None && !IsFullBodyActionLocked)
            {
                bool nowUpper = IsMovingOrAirOrCrouch();
                if (_wasUpperBodyEquip && !nowUpper)
                {
                    string holdState = _equippedSkill == EquippedSkill.Kwak ? "Kwak_HoldLoop"
                                     : (_equippedSkill == EquippedSkill.Goma ? "Goma_HoldLoop" : "Trumpo_HoldLoop");
                    TryCrossFade(holdState, 0.08f, 0);
                }
                _wasUpperBodyEquip = nowUpper;

                if (_equippedSkill == EquippedSkill.Kwak)
                    UpdateKwakPreview();
                else if (_equippedSkill == EquippedSkill.Goma)
                    UpdateGomaPreview();
                else if (_equippedSkill == EquippedSkill.Trumpo)
                    UpdateTrumpoPreview();
            }

            TickFullBodyCast(dt);
            TickActiveKwakOrbs(dt);
            TickActiveGomaDarts(dt);

            // Subtle tactile FOV punch during casts!
            float wantFov = _castAction == CastAction.TrumpoSpin ? 3.8f
                          : (_castAction == CastAction.GomaFlick ? -2.2f
                          : (_castAction == CastAction.KwakToss ? 2.2f
                          : (_equippedSkill == EquippedSkill.Goma ? -3.0f : 0f)));
            _fovOffset = Mathf.Lerp(_fovOffset, wantFov, dt * 8f);

            // Contextual Desktop + Mobile tactical prompt banner
            if (_equippedSkill == EquippedSkill.Kwak)
            {
                ActivePromptBanner = "DR. KWAK-KWAK (3-18m 1-BOUNCE · 4m TETHER 2.0s) · [LMB] TOSS!  ·  [RMB] CANCEL";
            }
            else if (_equippedSkill == EquippedSkill.Goma)
            {
                ActivePromptBanner = "GOMA PITIKAN (20m LULLABY · 2.0s SLEEP · WAKES ON DMG) · [LMB] FLICK!  ·  [RMB] CANCEL";
            }
            else if (_equippedSkill == EquippedSkill.Trumpo)
            {
                ActivePromptBanner = "TRUMPO SPINNING TOP (5m DIZZY VORTEX · 3.5s · 2.0s DAZE) · [LMB] SPIN!  ·  [RMB] CANCEL";
            }
            else
            {
                ActivePromptBanner = "";
            }
        }

        private void LateUpdate()
        {
            if (_handKwakGo != null && _handKwakGo.activeSelf)
                AnchorKwakOrbToHand();
            if (_handGomaGo != null && _handGomaGo.activeSelf)
                AnchorGomaBandBetweenHands();
            if ((_handTrumpoGo != null && _handTrumpoGo.activeSelf) || (_handTansanGo != null && _handTansanGo.activeSelf))
                AnchorTrumpoPropsToHand();
            if (_tyateSnapTimer > 0f)
                TickTyateSnapString(Time.deltaTime);
        }

        private void AnchorKwakOrbToHand()
        {
            if (_handKwakPulse != null)
                _handKwakPulse.SetAnticipation(_castAction == CastAction.KwakToss && !_castPayloadFired);

            if (_boneHandR != null)
            {
                Vector3 handFwd = _boneHandR.up.sqrMagnitude > 1e-4f ? _boneHandR.up.normalized : transform.forward;
                Vector3 pos = _boneHandR.position + handFwd * 0.048f + Vector3.up * 0.052f;
                _handKwakGo.transform.position = pos;
                _handKwakGo.transform.rotation = _boneHandR.rotation * Quaternion.Euler(0f, Time.time * 90f, 0f);
            }
            else
            {
                _handKwakGo.transform.position = transform.position + Vector3.up * 0.72f + transform.right * 0.22f + transform.forward * 0.18f;
            }
        }

        private void AnchorGomaBandBetweenHands()
        {
            bool isAnticip = _castAction == CastAction.GomaFlick && !_castPayloadFired;
            if (_boneHandL != null && _boneHandR != null)
            {
                Vector3 fwd = transform.forward;
                // Anchor front loop on extended left thumb/index finger-gun tip, rear pinch on right fingers!
                Vector3 pL = _boneHandL.position + (_boneHandL.up.sqrMagnitude > 1e-4f ? _boneHandL.up.normalized * 0.055f : fwd * 0.055f) + Vector3.up * 0.015f;
                Vector3 pR = _boneHandR.position + (_boneHandR.up.sqrMagnitude > 1e-4f ? _boneHandR.up.normalized * 0.040f : fwd * 0.040f);
                Vector3 span = pL - pR;
                float dist = span.magnitude;

                if (dist > 0.03f)
                {
                    _handGomaGo.transform.position = (pL + pR) * 0.5f;
                    _handGomaGo.transform.rotation = Quaternion.LookRotation(span / dist, Vector3.up);
                    float zScale = Mathf.Clamp(dist / TereVFXFactory.NATIVE_GOMA_LEN, 0.72f, 2.65f);
                    // Preserve sleek stretched elastic width/height while live vertex-stretch & micro-tremor run!
                    _handGomaGo.transform.localScale = new Vector3(0.95f, 1.05f, zScale);
                    if (_handGomaElastic != null)
                        _handGomaElastic.SetAimTension(zScale, isAnticip, _gomaPreviewPlan.lockedOnBot);
                    return;
                }
            }

            _handGomaGo.transform.position = transform.position + Vector3.up * 0.72f + transform.forward * 0.24f;
            _handGomaGo.transform.rotation = Quaternion.LookRotation(transform.forward, Vector3.up);
            _handGomaGo.transform.localScale = Vector3.one;
            if (_handGomaElastic != null)
                _handGomaElastic.SetAimTension(1.25f, isAnticip, _gomaPreviewPlan.lockedOnBot);
        }

        private void AnchorTrumpoPropsToHand()
        {
            if (_boneHandR != null)
            {
                Vector3 handFwd = _boneHandR.up.sqrMagnitude > 1e-4f ? _boneHandR.up.normalized : transform.forward;

                if (_handTrumpoGo != null && _handTrumpoGo.activeSelf)
                {
                    // Gripped cleanly in Tere's right palm (nail pointing down/outward ready to whip!)
                    _handTrumpoGo.transform.position = _boneHandR.position + handFwd * 0.045f - Vector3.up * 0.060f;
                    _handTrumpoGo.transform.rotation = _boneHandR.rotation * Quaternion.Euler(15f, 0f, 0f);
                }

                if (_handTansanGo != null && _handTansanGo.activeSelf)
                {
                    // Flattened crimson tansan cap nestled cleanly between right index & middle fingers!
                    _handTansanGo.transform.position = _boneHandR.position + handFwd * 0.025f + _boneHandR.right * 0.016f;
                    _handTansanGo.transform.rotation = _boneHandR.rotation * Quaternion.Euler(90f, 0f, 0f);
                }
            }
            else
            {
                Vector3 basePos = transform.position + Vector3.up * 0.80f + transform.right * 0.24f;
                if (_handTrumpoGo != null && _handTrumpoGo.activeSelf)
                    _handTrumpoGo.transform.position = basePos;
                if (_handTansanGo != null && _handTansanGo.activeSelf)
                    _handTansanGo.transform.position = basePos + Vector3.up * 0.06f;
            }
        }

        // =====================================================================
        // HELPERS (ZERO DEPRECATED API WARNINGS IN UNITY 6.6!)
        // =====================================================================

        private bool TryFindBotAlongSegment(Vector3 segStart, Vector3 segEnd, float hitRadius, out BlendTargetBot hitBot, out float hitDist)
        {
            hitBot = null;
            hitDist = float.MaxValue;

            Vector3 seg = segEnd - segStart;
            float segLen = seg.magnitude;
            if (segLen <= 0.0005f) return false;
            Vector3 segDir = seg / segLen;

            TereVFXFactory.CollectActiveBots(_botQueryBuf);
            float rSq = hitRadius * hitRadius;

            for (int i = 0; i < _botQueryBuf.Count; i++)
            {
                var bot = _botQueryBuf[i];
                if (bot == null || !bot.IsAlive || bot.IsFallen || bot.IsInDuel) continue;

                // Evaluate closest point between shot segment and bot torso vertical capsule [y+0.18 .. y+1.02]
                Vector3 botBase = bot.transform.position;
                Vector3 botCenter = botBase + Vector3.up * 0.60f;
                float proj = Mathf.Clamp(Vector3.Dot(botCenter - segStart, segDir), 0f, segLen);
                Vector3 closestOnRay = segStart + segDir * proj;

                float clampedY = Mathf.Clamp(closestOnRay.y, botBase.y + 0.16f, botBase.y + 1.04f);
                Vector3 closestOnBot = new Vector3(botBase.x, clampedY, botBase.z);

                if ((closestOnRay - closestOnBot).sqrMagnitude <= rSq && proj < hitDist)
                {
                    hitDist = proj;
                    hitBot = bot;
                }
            }
            return hitBot != null;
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
            Vector3 probe = new Vector3(p.x, refY + 1.55f, p.z);
            if (Physics.Raycast(probe, Vector3.down, out RaycastHit hit, 5.0f, WallOnlyMask, QueryTriggerInteraction.Ignore))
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
