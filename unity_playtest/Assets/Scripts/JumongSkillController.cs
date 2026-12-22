using System.Collections.Generic;
using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Kalyeah.Playtest
{
    public enum JumongEquippedSkill
    {
        None = 0,
        JumpRope = 2,
        LeapfrogBakaPreview = 3
    }

    /// <summary>
    /// Complete 1:1 Blender-Faithful 3-Skill, Prop, VFX & Abrams-Style Camera Controller for C02_Jumong:
    /// - Skill 1 [Z]: Sack Race Dash (Karera ng Sako) — Instant 1-Press 4-way directional hop-dash (6.8m)
    ///                inside rigged burlap SK_Prop_Sako with synced animations, burlap dust, palay straw & chalk bounce!
    /// - Skill 2 [C]: Jump Rope Snare (Luksong Lubid — Option D) — Movement-aware personal jump rope
    ///                (HoldLoop standing / RunHoldLoop sprinting) -> LMB rockets two Self-Turning Double-Dutch Handles
    ///                straight from Jumong's palms -> dual counter-rotating heavy abaca ropes slapping asphalt,
    ///                dealing 28 dmg + 55% slow + shared SnaredHit/HobbleWalk + live Figure-8 ankle knot!
    /// - Ultimate [X]: Leapfrog Slam (Luksong Baka) — Abrams' Seismic Impact style: Straddle Vault Takeoff ->
    ///                 Elevated Tactical Air-Aim Hover (15m max leap, 5.0m powdery street-chalk circle, FOV 60->72) ->
    ///                 LMB/X Meteor Dive (FOV 72->81, sunlit wind-veil & swirling leaves) -> 0.04s hit-stop Seismic Slam
    ///                 with Voronoi cracked earth & honey-gold hairlines, counter-swirling ground mist, golden-hour
    ///                 aura sunbeams, 36 swirling leaves/palay, real golden point lights & 1.5s multi-target stun!
    /// </summary>
    public class JumongSkillController : MonoBehaviour
    {
        [Header("Core References (Auto-Wired by SceneBuilder)")]
        public BlendYoungstarTPSController tps;
        public LayerMask environmentMask = (1 << 8) | (1 << 10) | (1 << 11);

        [Header("Playtest Cooldowns & Tuning")]
        public float sackDashCooldown = 6.0f;
        public float sackDashDistance = 5.6f;
        public float sackDashMoveDuration = 0.92f;
        public float sackDashTotalDuration = 1.12f;
        public float sackDashAnimSpeed = 0.77f;

        public float jumpRopeCooldown = 9.0f;
        public float jumpRopeCastRange = 16.0f;
        public float jumpRopeWallHalfWidth = 2.70f;
        public float jumpRopeWallDuration = 4.5f;
        public float jumpRopeDamage = 28f;
        public float jumpRopeSnareDuration = 3.0f;

        public float ultCooldown = 14.0f;
        public float ultMaxLeapRange = 15.0f;
        public float ultStunRadius = 5.0f;
        public float ultStunDuration = 1.5f;
        public float ultDamage = 65f;
        public float ultApexHeight = 4.55f;
        public float ultMaxAirAimTime = 2.25f;
        public float ultBakaMinPlaceDist = 3.0f;
        public float ultBakaMaxPlaceDist = 8.0f;
        public float ultBakaLifetime = 8.0f;
        public float ultBakaTriggerRadius = 1.30f;

        // Public HUD Readout Properties
        public JumongEquippedSkill EquippedSkill { get; private set; } = JumongEquippedSkill.None;
        public bool IsSkillEquipped => EquippedSkill != JumongEquippedSkill.None;
        public bool IsSackDashing => _dashActive;
        public bool IsBakaPreviewing => EquippedSkill == JumongEquippedSkill.LeapfrogBakaPreview;
        public bool HasPlacedBaka => _bakaPlacedActive;
        public float PlacedBakaRemaining => _bakaPlacedActive ? Mathf.Max(0f, _bakaPlacedExpiresAt - Time.time) : 0f;
        public bool IsUltActive => _ultPhase != UltPhase.None;
        public bool IsUltAiming => _ultPhase == UltPhase.AirAimHover;

        public float SackDashCooldownRemaining => Mathf.Max(0f, _s1ReadyAt - Time.time);
        public float JumpRopeCooldownRemaining => Mathf.Max(0f, _s2ReadyAt - Time.time);
        public float UltCooldownRemaining      => Mathf.Max(0f, _ultReadyAt - Time.time);

        public bool WantsUpperBodySkillLayer =>
            !IsFullBodyActionLocked &&
            EquippedSkill == JumongEquippedSkill.JumpRope;

        public bool IsFullBodyActionLocked =>
            _dashActive ||
            _ultPhase != UltPhase.None ||
            Time.time < _fullBodyLockUntil;

        public bool ShouldHideSlingshot =>
            _dashActive ||
            EquippedSkill == JumongEquippedSkill.JumpRope ||
            EquippedSkill == JumongEquippedSkill.LeapfrogBakaPreview ||
            _ultPhase != UltPhase.None ||
            Time.time < _hideSlingshotUntil;

        public string ActivePromptBanner { get; private set; } = "";

        private enum UltPhase { None, VaultLaunch, AirAimHover, MeteorDive, SlamRecover }

        // Cached Rig & Controller Refs
        private Animator _anim;
        private CharacterController _cc;
        private Transform _modelRoot;
        private Transform _boneHandL;
        private Transform _boneHandR;

        private float _s1ReadyAt, _s2ReadyAt, _ultReadyAt;
        private float _fullBodyLockUntil;
        private float _hideSlingshotUntil;

        // --- SKILL 1: SACK RACE DASH ---
        private bool _dashActive;
        private float _dashElapsed;
        private float _dashPrevProgress;
        private Vector3 _dashDirWorld;
        private float _dashBaseY;
        private bool _dashMidFxFired;
        private bool _dashLandFxFired;
        private GameObject _sakoGo;
        private Animator _sakoAnim;

        // --- SKILL 2: JUMP ROPE SNARE (OPTION D) ---
        private GameObject _heldHandleL;
        private GameObject _heldHandleR;
        private LineRenderer _heldCordLR;
        private readonly Vector3[] _heldCordPts = new Vector3[18];
        private bool _ropeWallRotated;
        private bool _isRunningRopeLoop;
        private bool _ropeCastPending;
        private float _ropeCastTimer;
        private Vector3 _ropePendingCenter;
        private Vector3 _ropePendingRight;
        private GameObject _ropePreviewRoot;
        private LineRenderer _ropePreviewLine;
        private GameObject _ropePreviewDotL;
        private GameObject _ropePreviewDotR;

        private class ActiveDoubleDutchWall
        {
            public GameObject root;
            public GameObject handleL;
            public GameObject handleR;
            public LineRenderer ropeA;
            public LineRenderer ropeB;
            public LineRenderer chalkSlapLine;
            public Vector3 startHandL;
            public Vector3 startHandR;
            public Vector3 endPosL;
            public Vector3 endPosR;
            public Vector3 center;
            public Vector3 rightDir;
            public float elapsed;
            public float flyDuration = 0.34f;
            public float activeDuration;
            public bool landed;
            public float lastSlapA = -1f;
            public float lastSlapB = -1f;
            public readonly HashSet<BlendTargetBot> snaredBots = new HashSet<BlendTargetBot>();
        }
        private readonly List<ActiveDoubleDutchWall> _activeWalls = new List<ActiveDoubleDutchWall>(3);

        // --- ULTIMATE: LEAPFROG SLAM (LUKSONG BAKA — PLACE CHALK BAKA + SPRINT BUWELO VAULT!) ---
        private UltPhase _ultPhase = UltPhase.None;
        private float _ultPhaseTimer;
        private Vector3 _ultStartPos;
        private Vector3 _ultVaultPalmPos;
        private Vector3 _ultApexPos;
        private Vector3 _ultDiveStartPos;
        private Vector3 _ultTargetPos;
        private Vector3 _ultAimWorldPos;
        private float _ultCamBlend;
        private float _ultFovCurrent = 60f;
        private float _hitStopTimer;
        private bool _ultPalmPopFired;
        private bool _ultVaultBakaSquashing;

        // Tactical Chalk Baka Placement Preview & Live 8s Springboard
        private GameObject _bakaPreviewRoot;
        private GameObject _bakaPreviewMesh;
        private GameObject _bakaPreviewRing;
        private Vector3 _bakaPreviewPos;
        private float _bakaPreviewYaw;

        private GameObject _bakaLiveRoot;
        private GameObject _bakaLiveMesh;
        private Material _bakaLiveMat;
        private GameObject _bakaLivePadRing;
        private GameObject _bakaLiveTimerRing;
        private Light _bakaLiveLight;
        private bool _bakaPlacedActive;
        private float _bakaPlacedExpiresAt;
        private Vector3 _bakaPlacedPos;
        private float _bakaPlacedYaw;

        private GameObject _ultAimRoot;
        private GameObject _ultAimOuterRing;
        private GameObject _ultAimInnerRing;
        private GameObject _ultAimCowGlyph;

        private GameObject _ultAirAuraRoot;
        private readonly List<Transform> _ultAirMotes = new List<Transform>(4);
        private Light _ultAirLight;

        private GameObject _ultDiveVeilIvory;
        private GameObject _ultDiveVeilGold;
        private float _ultDiveRingNextAt;
        private float _ultDiveLeafNextAt;

        // Active Slam Crater Scenes (Voronoi Earth + Swirling Mist + Golden Aura Sunbeams + Leaves + Lights!)
        private class ActiveSlamCrater
        {
            public GameObject root;
            public Vector3 origin;
            public float elapsed;
            public float duration = 3.45f;
            public Material earthMat;
            public Material floorGlowMat;
            public Material ripOuterMat;
            public Material ripGoldMat;
            public Material perimMat;
            public Material domeMat;
            public Material mistLowMat;
            public Material mistHiMat;
            public Material auraInMat;
            public Material auraOutMat;
            public Material breezeMat;
            public Material dustMat;
            public Material mistWispMat;

            public Transform ripOuterTr;
            public Transform ripGoldTr;
            public Transform perimTr;
            public Transform domeTr;
            public Transform mistLowTr;
            public Transform mistHiTr;
            public Transform auraInTr;
            public Transform auraOutTr;
            public Light coreLight;
            public Light rimLight;

            public readonly List<(Transform tr, float ang0)> breezeCurls = new List<(Transform, float)>(6);
            public readonly List<(Transform tr, float th0, float r0, float rMid, float rEnd, float zPeak, float sc, float delay, Vector3 rot0)> leaves = new List<(Transform, float, float, float, float, float, float, float, Vector3)>(40);
            public readonly List<(Transform tr, float th, float r0, float r1, float zH, float sc)> dusts = new List<(Transform, float, float, float, float, float)>(20);
            public readonly List<(Transform tr, float th, float r0, float r1, float sc)> mistWisps = new List<(Transform, float, float, float, float)>(10);
            public readonly List<(Transform tr, float th, float r0, float rEnd, float zPeak, float sc, Vector3 rot0)> pebbles = new List<(Transform, float, float, float, float, float, Vector3)>(18);
            public readonly List<(Transform tr, Vector3 basePos, Vector3 drift, float zTop, float sc, float delay)> motes = new List<(Transform, Vector3, Vector3, float, float, float)>(24);
        }
        private readonly List<ActiveSlamCrater> _activeCraters = new List<ActiveSlamCrater>(2);

        // Lightweight transient bursts (takeoff breeze/leaves, dash burlap puffs, dive rings, slap puffs)
        private struct SimpleTransientFX
        {
            public GameObject go;
            public Material mat;
            public Light light;
            public float peakLight;
            public Vector3 vel;
            public Vector3 rotSpeed;
            public float gravity;
            public float elapsed;
            public float duration;
            public float baseAlpha;
            public Vector3 startScale;
            public Vector3 endScale;
        }
        private readonly List<SimpleTransientFX> _transients = new List<SimpleTransientFX>(96);

        // Additive Camera FX (Dash FOV punch + Slam micro-shake)
        private float _addFovOffset;
        private float _camShakeTime;
        private float _camShakeDur = 0.35f;
        private float _camShakeMag;
        private float _camDipPunch;
        private readonly RaycastHit[] _ultCamHitBuf = new RaycastHit[8];

        private void Awake()
        {
            if (tps == null) tps = GetComponent<BlendYoungstarTPSController>();
            _cc = GetComponent<CharacterController>();
            // Enforce readable 2-hop Sack Race pacing even over older serialized scene values!
            sackDashDistance = 5.6f;
            sackDashMoveDuration = 0.92f;
            sackDashTotalDuration = 1.12f;
            sackDashAnimSpeed = 0.77f;
        }

        private void Start()
        {
            JumongVFXFactory.EnsureLoaded();
            CacheRig();
            BuildPersistentProps();
        }

        private void OnDisable()
        {
            ForceResetAllSkills();
        }

        private void OnDestroy()
        {
            ForceResetAllSkills();
            if (_ropePreviewRoot != null) Destroy(_ropePreviewRoot);
            if (_bakaPreviewRoot != null) Destroy(_bakaPreviewRoot);
            if (_bakaLiveRoot != null) Destroy(_bakaLiveRoot);
            if (_ultAimRoot != null) Destroy(_ultAimRoot);
            if (_ultAirAuraRoot != null) Destroy(_ultAirAuraRoot);
            if (_ultDiveVeilIvory != null) Destroy(_ultDiveVeilIvory);
            if (_ultDiveVeilGold != null) Destroy(_ultDiveVeilGold);
        }

        private void CacheRig()
        {
            _modelRoot = transform.Find("Model");
            _anim = _modelRoot != null ? _modelRoot.GetComponent<Animator>() : GetComponentInChildren<Animator>();
            if (_modelRoot == null) return;
            foreach (var tr in _modelRoot.GetComponentsInChildren<Transform>(true))
            {
                if (tr.name == "hand_l") _boneHandL = tr;
                else if (tr.name == "hand_r") _boneHandR = tr;
            }
        }

        private void BuildPersistentProps()
        {
            // 1. Rigged Burlap Sako (parented to Model root, hidden until Sack Race Dash!)
            Transform sakoParent = _modelRoot != null ? _modelRoot : transform;
            _sakoGo = JumongVFXFactory.SpawnRiggedSako(sakoParent);
            _sakoGo.transform.localPosition = Vector3.zero;
            _sakoGo.transform.localRotation = Quaternion.identity;
            _sakoGo.transform.localScale = Vector3.one;
            _sakoAnim = _sakoGo.GetComponent<Animator>();
            _sakoGo.SetActive(false);

            // 2. Personal Jump Rope Wooden Handles (attached to hand_l & hand_r) + Live Catenary Abaca Cord!
            if (_boneHandL != null)
            {
                _heldHandleL = JumongVFXFactory.SpawnJumpHandle(_boneHandL, false);
                _heldHandleL.transform.localPosition = new Vector3(0.0f, 0.045f, 0.01f);
                _heldHandleL.transform.localRotation = Quaternion.Euler(0f, 0f, 90f);
                _heldHandleL.SetActive(false);
            }
            if (_boneHandR != null)
            {
                _heldHandleR = JumongVFXFactory.SpawnJumpHandle(_boneHandR, false);
                _heldHandleR.transform.localPosition = new Vector3(0.0f, 0.045f, 0.01f);
                _heldHandleR.transform.localRotation = Quaternion.Euler(0f, 0f, -90f);
                _heldHandleR.SetActive(false);
            }
            var cordGo = new GameObject("FX_Jumong_HeldJumpRopeCord");
            cordGo.transform.SetParent(transform, false);
            _heldCordLR = cordGo.AddComponent<LineRenderer>();
            _heldCordLR.useWorldSpace = true;
            _heldCordLR.positionCount = _heldCordPts.Length;
            _heldCordLR.startWidth = 0.018f;
            _heldCordLR.endWidth = 0.018f;
            _heldCordLR.numCapVertices = 4;
            _heldCordLR.material = JumongVFXFactory.CreateBraidedRopeMat(new Color(0.94f, 0.80f, 0.50f, 1f));
            _heldCordLR.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            _heldCordLR.enabled = false;

            // 3. Skill 2 Ground Wall Preview Strip
            _ropePreviewRoot = new GameObject("FX_Jumong_JumpRopePreview");
            _ropePreviewLine = _ropePreviewRoot.AddComponent<LineRenderer>();
            _ropePreviewLine.useWorldSpace = true;
            _ropePreviewLine.positionCount = 2;
            _ropePreviewLine.startWidth = 0.24f;
            _ropePreviewLine.endWidth = 0.24f;
            _ropePreviewLine.material = JumongVFXFactory.CreateMistAuraMat(0f, new Color(1.00f, 0.86f, 0.36f), new Color(0.98f, 0.94f, 0.80f), 1.35f, 0.78f);
            _ropePreviewLine.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            _ropePreviewDotL = JumongVFXFactory.SpawnChalkRing(_ropePreviewRoot.transform, 0.38f, true, new Color(1.00f, 0.82f, 0.30f), new Color(0.98f, 0.94f, 0.80f), 1.35f, 0.85f, out _);
            _ropePreviewDotR = JumongVFXFactory.SpawnChalkRing(_ropePreviewRoot.transform, 0.38f, true, new Color(1.00f, 0.82f, 0.30f), new Color(0.98f, 0.94f, 0.80f), 1.35f, 0.85f, out _);
            _ropePreviewRoot.SetActive(false);

            // 4. Ultimate Crouching Chalk Baka Placement Preview + Live 8s Springboard!
            _bakaPreviewRoot = new GameObject("FX_Jumong_BakaPlacePreview");
            _bakaPreviewMesh = JumongVFXFactory.SpawnChalkBakaSilhouette(_bakaPreviewRoot.transform,
                new Color(1.00f, 0.72f, 0.22f), new Color(1.00f, 0.96f, 0.86f), 1.35f, 0.58f, out _);
            _bakaPreviewRing = JumongVFXFactory.SpawnChalkRing(_bakaPreviewRoot.transform, 1.25f, true,
                new Color(1.00f, 0.86f, 0.42f), new Color(0.98f, 0.95f, 0.84f), 1.25f, 0.72f, out _);
            _bakaPreviewRing.transform.localPosition = new Vector3(0f, 0.035f, 0f);
            _bakaPreviewRoot.SetActive(false);

            _bakaLiveRoot = new GameObject("FX_Jumong_BakaSpringboard_Live");
            _bakaLiveMesh = JumongVFXFactory.SpawnChalkBakaSilhouette(_bakaLiveRoot.transform,
                new Color(0.98f, 0.66f, 0.16f), new Color(1.00f, 0.98f, 0.88f), 1.75f, 0.95f, out _bakaLiveMat);
            _bakaLivePadRing = JumongVFXFactory.SpawnChalkRing(_bakaLiveRoot.transform, 1.32f, false,
                new Color(0.98f, 0.95f, 0.86f), new Color(0.94f, 0.84f, 0.60f), 1.25f, 0.84f, out _);
            _bakaLivePadRing.transform.localPosition = new Vector3(0f, 0.030f, 0f);
            _bakaLiveTimerRing = JumongVFXFactory.SpawnChalkRing(_bakaLiveRoot.transform, 1.38f, true,
                new Color(1.00f, 0.78f, 0.24f), new Color(1.00f, 0.94f, 0.72f), 1.45f, 0.88f, out _);
            _bakaLiveTimerRing.transform.localPosition = new Vector3(0f, 0.038f, 0f);
            var liveCowGlyph = JumongVFXFactory.SpawnCowChalkGlyph(_bakaLiveRoot.transform, out _);
            liveCowGlyph.transform.localPosition = new Vector3(0f, 0.042f, 0f);
            var blGo = new GameObject("LGT_FX_Baka_SpringboardAura");
            blGo.transform.SetParent(_bakaLiveRoot.transform, false);
            blGo.transform.localPosition = new Vector3(0f, 0.75f, 0f);
            _bakaLiveLight = blGo.AddComponent<Light>();
            _bakaLiveLight.type = LightType.Point;
            _bakaLiveLight.color = new Color(1.00f, 0.74f, 0.22f);
            _bakaLiveLight.range = 7.5f;
            _bakaLiveLight.intensity = 4.2f;
            _bakaLiveRoot.SetActive(false);

            // 5. Ultimate 5.0m Powdery Street-Chalk Aim Circle + Carabao Horn Glyph
            _ultAimRoot = new GameObject("FX_Jumong_UltChalkAim_5m");
            _ultAimOuterRing = JumongVFXFactory.SpawnChalkRing(_ultAimRoot.transform, ultStunRadius, true, new Color(0.98f, 0.95f, 0.86f), new Color(0.92f, 0.86f, 0.72f), 1.25f, 0.88f, out _);
            _ultAimInnerRing = JumongVFXFactory.SpawnChalkRing(_ultAimRoot.transform, ultStunRadius * 0.54f, true, new Color(1.00f, 0.80f, 0.32f), new Color(0.98f, 0.92f, 0.70f), 1.35f, 0.84f, out _);
            _ultAimCowGlyph  = JumongVFXFactory.SpawnCowChalkGlyph(_ultAimRoot.transform, out _);
            _ultAimCowGlyph.transform.localScale = Vector3.one * 1.15f;
            _ultAimOuterRing.transform.localPosition = new Vector3(0f, 0.04f, 0f);
            _ultAimInnerRing.transform.localPosition = new Vector3(0f, 0.045f, 0f);
            _ultAimCowGlyph.transform.localPosition  = new Vector3(0f, 0.05f, 0f);
            _ultAimRoot.SetActive(false);

            // 5. Ultimate Mid-Air Golden Aura Ribbons + 4 Orbiting Sun-Motes + Dynamic Golden Light (100% crisp silhouette!)
            _ultAirAuraRoot = new GameObject("FX_Jumong_UltAirAura");
            var w0 = JumongVFXFactory.SpawnBreezeCurl(_ultAirAuraRoot.transform, new Color(1.00f, 0.72f, 0.20f), new Color(1.00f, 0.94f, 0.66f), 1.35f, 0.44f, out _);
            w0.transform.localScale = Vector3.one * 0.24f;
            var w1 = JumongVFXFactory.SpawnBreezeCurl(_ultAirAuraRoot.transform, new Color(0.99f, 0.92f, 0.74f), new Color(1.00f, 0.98f, 0.90f), 1.20f, 0.38f, out _);
            w1.transform.localScale = Vector3.one * 0.24f;
            w1.transform.localRotation = Quaternion.Euler(0f, 180f, 0f);
            for (int i = 0; i < 4; i++)
                _ultAirMotes.Add(JumongVFXFactory.SpawnSoftMote(_ultAirAuraRoot.transform, i % 2 == 0, 0.052f).transform);
            var lGo = new GameObject("LGT_FX_Baka_JumongAirAura");
            lGo.transform.SetParent(_ultAirAuraRoot.transform, false);
            lGo.transform.localPosition = new Vector3(0f, 0.55f, 0f);
            _ultAirLight = lGo.AddComponent<Light>();
            _ultAirLight.type = LightType.Point;
            _ultAirLight.color = new Color(1.00f, 0.76f, 0.22f);
            _ultAirLight.range = 8.5f;
            _ultAirLight.intensity = 4.2f;
            _ultAirAuraRoot.SetActive(false);

            // 6. Ultimate Meteor Dive Silky Sunlit Wind-Veil Comet Tail
            _ultDiveVeilIvory = JumongVFXFactory.SpawnDiveWindVeil(null, new Color(0.98f, 0.88f, 0.64f), new Color(1.00f, 0.97f, 0.88f), 1.25f, 0.46f, out _);
            _ultDiveVeilGold  = JumongVFXFactory.SpawnDiveWindVeil(null, new Color(1.00f, 0.72f, 0.18f), new Color(1.00f, 0.92f, 0.58f), 1.40f, 0.48f, out _);
            _ultDiveVeilGold.transform.localScale = new Vector3(0.62f, 0.62f, 0.86f);
            _ultDiveVeilIvory.SetActive(false);
            _ultDiveVeilGold.SetActive(false);
        }

        public void ForceResetAllSkills()
        {
            _dashActive = false;
            _ropeCastPending = false;
            EquippedSkill = JumongEquippedSkill.None;
            _ultPhase = UltPhase.None;
            _bakaPlacedActive = false;
            _ultVaultBakaSquashing = false;
            _ultPalmPopFired = false;
            _ultCamBlend = 0f;
            _hitStopTimer = 0f;
            _addFovOffset = 0f;
            _camDipPunch = 0f;
            ActivePromptBanner = "";

            if (_sakoGo != null) _sakoGo.SetActive(false);
            if (_anim != null) _anim.speed = 1f;
            if (_sakoAnim != null) _sakoAnim.speed = 1f;
            SetHeldJumpRopeVisible(false);
            if (_ropePreviewRoot != null) _ropePreviewRoot.SetActive(false);
            if (_bakaPreviewRoot != null) _bakaPreviewRoot.SetActive(false);
            if (_bakaLiveRoot != null) _bakaLiveRoot.SetActive(false);
            if (_ultAimRoot != null) _ultAimRoot.SetActive(false);
            if (_ultAirAuraRoot != null) _ultAirAuraRoot.SetActive(false);
            if (_ultDiveVeilIvory != null) _ultDiveVeilIvory.SetActive(false);
            if (_ultDiveVeilGold != null) _ultDiveVeilGold.SetActive(false);

            for (int i = _activeWalls.Count - 1; i >= 0; i--)
                if (_activeWalls[i].root != null) Destroy(_activeWalls[i].root);
            _activeWalls.Clear();

            for (int i = _activeCraters.Count - 1; i >= 0; i--)
                if (_activeCraters[i].root != null) Destroy(_activeCraters[i].root);
            _activeCraters.Clear();

            for (int i = _transients.Count - 1; i >= 0; i--)
                if (_transients[i].go != null) Destroy(_transients[i].go);
            _transients.Clear();
        }

        // =====================================================================
        // SKILL INPUT ENTRY POINTS (Z=1, C=2, X=3 + LMB / RMB)
        // =====================================================================
        public void TriggerSkillSlot(int slot)
        {
            if (slot == 1) TryCastSackRaceDash();
            else if (slot == 2) ToggleEquipJumpRope();
            else if (slot == 3) TryTriggerLeapfrogSlam();
        }

        public void FireEquippedSkillPrimary()
        {
            if (_ultPhase == UltPhase.AirAimHover)
            {
                BeginUltMeteorDive();
                return;
            }
            if (EquippedSkill == JumongEquippedSkill.LeapfrogBakaPreview && !IsFullBodyActionLocked)
            {
                PlaceChalkBakaOnStreet();
                return;
            }
            if (EquippedSkill == JumongEquippedSkill.JumpRope && !IsFullBodyActionLocked)
                CastJumpRopeWall();
        }

        public void FireEquippedSkillSecondary()
        {
            if (EquippedSkill == JumongEquippedSkill.LeapfrogBakaPreview)
            {
                CancelBakaPreview();
                return;
            }
            if (EquippedSkill == JumongEquippedSkill.JumpRope)
            {
                _ropeWallRotated = !_ropeWallRotated;
                return;
            }
        }

        // =====================================================================
        // SKILL 1 [Z]: SACK RACE DASH (INSTANT 1-PRESS 4-WAY BURST!)
        // =====================================================================
        private void TryCastSackRaceDash()
        {
            if (IsFullBodyActionLocked || Time.time < _s1ReadyAt) return;
            if (EquippedSkill == JumongEquippedSkill.JumpRope) UnequipJumpRope();
            else if (EquippedSkill == JumongEquippedSkill.LeapfrogBakaPreview) CancelBakaPreview();

            // Determine 4-way dash direction relative to camera yaw from live WASD / mobile input!
            Vector2 mv = ReadRawMoveInput();
            float yaw = tps != null ? tps.CurrentYaw : transform.eulerAngles.y;
            Quaternion yawQ = Quaternion.Euler(0f, yaw, 0f);
            Vector3 fwd = yawQ * Vector3.forward;
            Vector3 right = yawQ * Vector3.right;

            string stateName = "SackRace_DashFwd";
            string sakoState = "DashFwd";
            Vector3 dashDir = fwd;
            if (mv.sqrMagnitude > 0.04f)
            {
                if (Mathf.Abs(mv.x) > Mathf.Abs(mv.y) * 1.05f)
                {
                    if (mv.x < 0f) { stateName = "SackRace_DashLeft";  sakoState = "DashLeft";  dashDir = -right; }
                    else           { stateName = "SackRace_DashRight"; sakoState = "DashRight"; dashDir = right; }
                }
                else if (mv.y < -0.15f)
                {
                    stateName = "SackRace_DashBack"; sakoState = "DashBack"; dashDir = -fwd;
                }
            }

            transform.rotation = Quaternion.Euler(0f, yaw, 0f);
            _dashActive = true;
            _dashElapsed = 0f;
            _dashPrevProgress = 0f;
            _dashDirWorld = dashDir.normalized;
            _dashBaseY = transform.position.y;
            _dashMidFxFired = false;
            _dashLandFxFired = false;
            _s1ReadyAt = Time.time + sackDashCooldown;
            _fullBodyLockUntil = Time.time + sackDashTotalDuration;
            _hideSlingshotUntil = Time.time + sackDashTotalDuration;
            _addFovOffset = 5.5f;
            TriggerCameraShake(0.14f, 0.040f);

            if (_anim != null)
            {
                _anim.speed = sackDashAnimSpeed;
                _anim.SetLayerWeight(1, 0f);
                _anim.CrossFadeInFixedTime(stateName, 0.04f, 0, 0f);
            }
            if (_sakoGo != null)
            {
                _sakoGo.SetActive(true);
                if (_sakoAnim != null)
                {
                    _sakoAnim.speed = sackDashAnimSpeed;
                    _sakoAnim.CrossFadeInFixedTime(sakoState, 0.02f, 0, 0f);
                }
            }

            SpawnSackBounceVFX(transform.position, 0.90f);
        }

        private static float EvalSackDashProgress(float u)
        {
            // Synced 1:1 to the 5 expressive beats of AN_C02_Jumong_SackRace_Dash*:
            //   0.00..0.20: Whip open sack & leap in (0 -> 0.06)
            //   0.20..0.48: Playful Hop #1 (0.06 -> 0.52)
            //   0.48..0.58: Elastic mid-dash ground bounce squash (0.52 -> 0.57)
            //   0.58..0.82: Joyful Hop #2 (0.57 -> 0.96)
            //   0.82..1.00: Hop-out sack eject & landing settle (0.96 -> 1.00)
            u = Mathf.Clamp01(u);
            if (u < 0.20f)
                return Mathf.SmoothStep(0f, 0.06f, u / 0.20f);
            if (u < 0.48f)
                return Mathf.SmoothStep(0.06f, 0.52f, (u - 0.20f) / 0.28f);
            if (u < 0.58f)
                return Mathf.Lerp(0.52f, 0.57f, (u - 0.48f) / 0.10f);
            if (u < 0.82f)
                return Mathf.SmoothStep(0.57f, 0.96f, (u - 0.58f) / 0.24f);
            return Mathf.SmoothStep(0.96f, 1.00f, (u - 0.82f) / 0.18f);
        }

        private static float EvalSackHopLift(float u)
        {
            // Subtle two-hop root bounce complementing the animation's own pelvis arcs!
            if (u >= 0.20f && u <= 0.48f)
                return Mathf.Sin(((u - 0.20f) / 0.28f) * Mathf.PI) * 0.18f;
            if (u >= 0.58f && u <= 0.82f)
                return Mathf.Sin(((u - 0.58f) / 0.24f) * Mathf.PI) * 0.15f;
            return 0f;
        }

        private void TickSackRaceDash(float dt)
        {
            if (!_dashActive) return;
            _dashElapsed += dt;

            float u = Mathf.Clamp01(_dashElapsed / Mathf.Max(0.2f, sackDashTotalDuration));
            float prog = EvalSackDashProgress(u);
            float horizStep = (prog - _dashPrevProgress) * sackDashDistance;
            _dashPrevProgress = prog;

            float hopY = EvalSackHopLift(u);
            Vector3 moveVec;
            if (hopY > 0.001f)
            {
                float wantY = _dashBaseY + hopY;
                moveVec = _dashDirWorld * horizStep + Vector3.up * (wantY - transform.position.y);
            }
            else
            {
                // Keep grounded cleanly during leap-in, mid-bounce squash, and hop-out landing (tracks slopes/stairs!)
                float downPull = (_cc != null && _cc.isGrounded) ? -2.2f * dt : -14f * dt;
                moveVec = _dashDirWorld * horizStep + Vector3.up * downPull;
            }

            if (_cc != null) _cc.Move(moveVec);
            else transform.position += moveVec;

            if (_cc != null && _cc.isGrounded && hopY <= 0.001f)
                _dashBaseY = transform.position.y;

            if (!_dashMidFxFired && u >= 0.50f)
            {
                _dashMidFxFired = true;
                SpawnSackBounceVFX(transform.position, 0.85f);
            }
            if (!_dashLandFxFired && u >= 0.82f)
            {
                _dashLandFxFired = true;
                SpawnSackBounceVFX(transform.position, 1.05f);
            }

            if (_dashElapsed >= sackDashTotalDuration)
            {
                _dashActive = false;
                if (_sakoGo != null) _sakoGo.SetActive(false);
                if (_anim != null)
                {
                    _anim.speed = 1f;
                    _anim.CrossFadeInFixedTime("Idle", 0.12f, 0, 0f);
                }
                if (_sakoAnim != null) _sakoAnim.speed = 1f;
            }
        }

        private void SpawnSackBounceVFX(Vector3 pos, float power)
        {
            // Powdery chalk ring + burlap dust puffs + fluttering golden palay straw!
            var ring = JumongVFXFactory.SpawnChalkRing(null, 0.72f * power, true,
                new Color(0.98f, 0.93f, 0.80f), new Color(0.95f, 0.80f, 0.36f), 1.25f, 0.75f, out Material rMat);
            ring.transform.position = pos + Vector3.up * 0.03f;
            _transients.Add(new SimpleTransientFX
            {
                go = ring, mat = rMat, duration = 0.42f, baseAlpha = 0.75f,
                startScale = new Vector3(0.45f * power, 1f, 0.45f * power),
                endScale   = new Vector3(1.55f * power, 1f, 1.55f * power),
                rotSpeed   = new Vector3(0f, 65f, 0f)
            });

            for (int i = 0; i < 6; i++)
            {
                float a = (i / 6f) * Mathf.PI * 2f + Random.Range(-0.2f, 0.2f);
                var pf = JumongVFXFactory.SpawnDustCloud(null, new Color(0.86f, 0.74f, 0.54f), new Color(0.95f, 0.88f, 0.74f), 0.36f, out Material dMat);
                pf.transform.position = pos + new Vector3(Mathf.Cos(a) * 0.22f, 0.12f, Mathf.Sin(a) * 0.22f);
                _transients.Add(new SimpleTransientFX
                {
                    go = pf, mat = dMat, duration = 0.55f, baseAlpha = 0.36f,
                    vel = new Vector3(Mathf.Cos(a) * 1.4f, Random.Range(0.4f, 1.0f), Mathf.Sin(a) * 1.4f),
                    rotSpeed = new Vector3(30f, 70f, -20f),
                    startScale = Vector3.one * (0.28f * power),
                    endScale   = Vector3.one * (0.78f * power)
                });
            }

            for (int i = 0; i < 7; i++)
            {
                float a = Random.Range(0f, Mathf.PI * 2f);
                var straw = JumongVFXFactory.SpawnLeafOrPalay(null, i % 3 == 0 ? 1 : 0); // Mostly golden palay!
                straw.transform.position = pos + new Vector3(Mathf.Cos(a) * 0.28f, Random.Range(0.18f, 0.55f), Mathf.Sin(a) * 0.28f);
                float sc = Random.Range(0.65f, 1.05f);
                _transients.Add(new SimpleTransientFX
                {
                    go = straw, duration = 0.78f, gravity = 3.2f,
                    vel = new Vector3(Mathf.Cos(a) * Random.Range(1.4f, 2.8f), Random.Range(1.4f, 2.6f), Mathf.Sin(a) * Random.Range(1.4f, 2.8f)),
                    rotSpeed = new Vector3(Random.Range(180f, 360f), Random.Range(160f, 340f), Random.Range(120f, 280f)),
                    startScale = Vector3.one * sc,
                    endScale   = Vector3.one * (sc * 0.15f)
                });
            }
        }

        // =====================================================================
        // SKILL 2 [C]: JUMP ROPE SNARE (OPTION D SELF-TURNING DOUBLE-DUTCH WALL!)
        // =====================================================================
        private void ToggleEquipJumpRope()
        {
            if (IsFullBodyActionLocked) return;
            if (EquippedSkill == JumongEquippedSkill.JumpRope)
            {
                UnequipJumpRope();
                return;
            }
            if (Time.time < _s2ReadyAt) return;
            if (EquippedSkill == JumongEquippedSkill.LeapfrogBakaPreview) CancelBakaPreview();

            EquippedSkill = JumongEquippedSkill.JumpRope;
            _ropeWallRotated = false;
            _isRunningRopeLoop = false;
            SetHeldJumpRopeVisible(true);
            if (_ropePreviewRoot != null) _ropePreviewRoot.SetActive(true);

            if (_anim != null)
            {
                _anim.CrossFadeInFixedTime("LuksongLubid_Equip", 0.06f, 0, 0f);
                _anim.CrossFadeInFixedTime("LuksongLubid_Equip", 0.06f, 1, 0f);
            }
        }

        private void UnequipJumpRope()
        {
            EquippedSkill = JumongEquippedSkill.None;
            SetHeldJumpRopeVisible(false);
            if (_ropePreviewRoot != null) _ropePreviewRoot.SetActive(false);
            if (_anim != null)
            {
                _anim.CrossFadeInFixedTime("UpperEmpty", 0.08f, 1, 0f);
                if (!IsFullBodyActionLocked)
                    _anim.CrossFadeInFixedTime("Idle", 0.10f, 0, 0f);
            }
        }

        private void SetHeldJumpRopeVisible(bool visible)
        {
            if (_heldHandleL != null) _heldHandleL.SetActive(visible);
            if (_heldHandleR != null) _heldHandleR.SetActive(visible);
            if (_heldCordLR != null)  _heldCordLR.enabled = visible;
        }

        private void ComputeJumpRopePreviewPose(out Vector3 center, out Vector3 rightDir)
        {
            Camera cam = tps != null && tps.cameraTransform != null ? tps.cameraTransform.GetComponent<Camera>() : Camera.main;
            Vector3 flatFwd = transform.forward;
            if (cam != null)
            {
                flatFwd = Vector3.ProjectOnPlane(cam.transform.forward, Vector3.up);
                if (flatFwd.sqrMagnitude < 1e-4f) flatFwd = transform.forward;
                flatFwd.Normalize();
            }

            Vector3 fallbackPos = transform.position + flatFwd * 7.2f;
            if (cam != null)
            {
                // Start ray past Jumong's depth so walls/props behind him never pull the cast behind his back!
                float startDist = Mathf.Max(0f, Vector3.Dot(transform.position - cam.transform.position, cam.transform.forward)) + 0.45f;
                Ray ray = new Ray(cam.transform.position + cam.transform.forward * startDist, cam.transform.forward);
                if (Physics.Raycast(ray, out RaycastHit hit, jumpRopeCastRange + 5f, environmentMask, QueryTriggerInteraction.Ignore))
                {
                    Vector3 flatDelta = Vector3.ProjectOnPlane(hit.point - transform.position, Vector3.up);
                    if (Vector3.Dot(flatDelta, flatFwd) < 1.2f)
                        fallbackPos = transform.position + flatFwd * 3.5f;
                    else if (flatDelta.magnitude > jumpRopeCastRange)
                        fallbackPos = transform.position + flatDelta.normalized * jumpRopeCastRange;
                    else
                        fallbackPos = hit.point;
                }
                else
                {
                    fallbackPos = transform.position + flatFwd * Mathf.Min(jumpRopeCastRange, 10.5f);
                }
            }

            center = SnapPointToGround(fallbackPos);
            rightDir = _ropeWallRotated ? flatFwd : Vector3.Cross(Vector3.up, flatFwd).normalized;
        }

        private void CastJumpRopeWall()
        {
            ComputeJumpRopePreviewPose(out _ropePendingCenter, out _ropePendingRight);
            EquippedSkill = JumongEquippedSkill.None;
            if (_ropePreviewRoot != null) _ropePreviewRoot.SetActive(false);

            _s2ReadyAt = Time.time + jumpRopeCooldown;
            _ropeCastPending = true;
            _ropeCastTimer = 0f;
            _hideSlingshotUntil = Time.time + 0.82f;
            _fullBodyLockUntil = Time.time + 0.42f; // Crisp snap commit, then immediately free to run!

            // Face cast center cleanly
            Vector3 look = Vector3.ProjectOnPlane(_ropePendingCenter - transform.position, Vector3.up);
            if (look.sqrMagnitude > 0.01f)
                transform.rotation = Quaternion.LookRotation(look.normalized, Vector3.up);

            if (_anim != null)
            {
                _anim.CrossFadeInFixedTime("LuksongLubid_Cast", 0.05f, 0, 0f);
                _anim.CrossFadeInFixedTime("LuksongLubid_Cast", 0.05f, 1, 0f);
            }
        }

        private void LaunchOptionDDoubleDutchWall(Vector3 center, Vector3 rightDir)
        {
            // Hide personal rope on the exact handoff beat (f66 parity!)
            SetHeldJumpRopeVisible(false);
            TriggerCameraShake(0.14f, 0.04f);

            var w = new ActiveDoubleDutchWall
            {
                root = new GameObject("FX_Jumong_DoubleDutchWall"),
                center = center,
                rightDir = rightDir,
                startHandL = _boneHandL != null ? _boneHandL.position : (transform.position + Vector3.up * 0.65f - transform.right * 0.28f),
                startHandR = _boneHandR != null ? _boneHandR.position : (transform.position + Vector3.up * 0.65f + transform.right * 0.28f),
                endPosL = center - rightDir * jumpRopeWallHalfWidth + Vector3.up * 0.72f,
                endPosR = center + rightDir * jumpRopeWallHalfWidth + Vector3.up * 0.72f,
                activeDuration = jumpRopeWallDuration
            };

            w.handleL = JumongVFXFactory.SpawnJumpHandle(w.root.transform, true);
            w.handleR = JumongVFXFactory.SpawnJumpHandle(w.root.transform, true);
            w.handleL.transform.position = w.startHandL;
            w.handleR.transform.position = w.startHandR;
            w.handleL.transform.localScale = Vector3.one * 1.45f;
            w.handleR.transform.localScale = Vector3.one * 1.45f;

            Material ropeMatA = JumongVFXFactory.CreateBraidedRopeMat(new Color(0.95f, 0.78f, 0.44f, 1f));
            Material ropeMatB = JumongVFXFactory.CreateBraidedRopeMat(new Color(0.84f, 0.62f, 0.34f, 1f));

            w.ropeA = MakeWallLine(w.root.transform, "FX_DD_RopeA", 28, 0.042f, ropeMatA);
            w.ropeB = MakeWallLine(w.root.transform, "FX_DD_RopeB", 28, 0.042f, ropeMatB);
            w.ropeA.enabled = false;
            w.ropeB.enabled = false;

            Material chalkMat = JumongVFXFactory.CreateMistAuraMat(0f, new Color(0.99f, 0.94f, 0.82f), new Color(1.00f, 0.82f, 0.34f), 1.25f, 0.80f);
            w.chalkSlapLine = MakeWallLine(w.root.transform, "FX_DD_ChalkSlapLine", 2, 0.26f, chalkMat);
            w.chalkSlapLine.SetPosition(0, center - rightDir * jumpRopeWallHalfWidth + Vector3.up * 0.03f);
            w.chalkSlapLine.SetPosition(1, center + rightDir * jumpRopeWallHalfWidth + Vector3.up * 0.03f);
            w.chalkSlapLine.enabled = false;

            _activeWalls.Add(w);
        }

        private static LineRenderer MakeWallLine(Transform parent, string name, int count, float width, Material mat)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var lr = go.AddComponent<LineRenderer>();
            lr.useWorldSpace = true;
            lr.positionCount = count;
            lr.startWidth = width;
            lr.endWidth = width;
            lr.numCapVertices = 4;
            lr.numCornerVertices = 4;
            lr.material = mat;
            lr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            lr.receiveShadows = false;
            return lr;
        }

        private void TickJumpRopeAndWalls(float dt)
        {
            // Movement-aware HoldLoop <-> RunHoldLoop when holding jump rope!
            if (EquippedSkill == JumongEquippedSkill.JumpRope && !IsFullBodyActionLocked)
            {
                bool moving = tps != null && tps.CurrentPlanarSpeed > 0.35f;
                if (moving != _isRunningRopeLoop && _anim != null)
                {
                    _isRunningRopeLoop = moving;
                    string tgt = moving ? "LuksongLubid_RunHoldLoop" : "LuksongLubid_HoldLoop";
                    _anim.CrossFadeInFixedTime(tgt, 0.10f, 1, 0f);
                    if (!moving) _anim.CrossFadeInFixedTime("LuksongLubid_HoldLoop", 0.10f, 0, 0f);
                }

                // Update live catenary braided abaca rope swinging gently between Jumong's two handles!
                if (_heldCordLR != null && _heldCordLR.enabled && _boneHandL != null && _boneHandR != null)
                {
                    Vector3 pL = _boneHandL.position;
                    Vector3 pR = _boneHandR.position;
                    float sway = Mathf.Sin(Time.time * (moving ? 9.5f : 5.2f)) * (moving ? 0.05f : 0.10f);
                    float sag  = moving ? 0.32f : 0.48f;
                    for (int i = 0; i < _heldCordPts.Length; i++)
                    {
                        float u = i / (float)(_heldCordPts.Length - 1);
                        Vector3 p = Vector3.Lerp(pL, pR, u);
                        float arc = Mathf.Sin(u * Mathf.PI);
                        p += Vector3.down * (sag * arc) + transform.forward * ((moving ? 0.24f : 0.16f) * arc + sway * arc);
                        p.y = Mathf.Max(transform.position.y + 0.04f, p.y);
                        _heldCordPts[i] = p;
                    }
                    _heldCordLR.SetPositions(_heldCordPts);
                }

                // Update live ground wall preview
                if (_ropePreviewRoot != null && _ropePreviewRoot.activeSelf)
                {
                    ComputeJumpRopePreviewPose(out Vector3 pCenter, out Vector3 pRight);
                    Vector3 a = pCenter - pRight * jumpRopeWallHalfWidth + Vector3.up * 0.04f;
                    Vector3 b = pCenter + pRight * jumpRopeWallHalfWidth + Vector3.up * 0.04f;
                    _ropePreviewLine.SetPosition(0, a);
                    _ropePreviewLine.SetPosition(1, b);
                    _ropePreviewDotL.transform.position = a;
                    _ropePreviewDotR.transform.position = b;
                    _ropePreviewDotL.transform.Rotate(0f, 120f * dt, 0f);
                    _ropePreviewDotR.transform.Rotate(0f, -120f * dt, 0f);
                }
            }

            // Cast handoff beat (0.26s after pressing LMB -> rockets Option D Double-Dutch handles from palms!)
            if (_ropeCastPending)
            {
                _ropeCastTimer += dt;
                if (_ropeCastTimer >= 0.26f)
                {
                    _ropeCastPending = false;
                    LaunchOptionDDoubleDutchWall(_ropePendingCenter, _ropePendingRight);
                }
            }

            // Update deployed Option D Self-Turning Double-Dutch Walls!
            for (int i = _activeWalls.Count - 1; i >= 0; i--)
            {
                var w = _activeWalls[i];
                w.elapsed += dt;
                float totalDur = w.flyDuration + w.activeDuration;
                if (w.elapsed >= totalDur)
                {
                    if (w.root != null) Destroy(w.root);
                    _activeWalls.RemoveAt(i);
                    continue;
                }

                if (w.elapsed < w.flyDuration)
                {
                    float u = Mathf.Clamp01(w.elapsed / w.flyDuration);
                    float ease = 1f - Mathf.Pow(1f - u, 3f);
                    float arcY = Mathf.Sin(u * Mathf.PI) * 0.65f;
                    w.handleL.transform.position = Vector3.Lerp(w.startHandL, w.endPosL, ease) + Vector3.up * arcY;
                    w.handleR.transform.position = Vector3.Lerp(w.startHandR, w.endPosR, ease) + Vector3.up * arcY;
                    w.handleL.transform.Rotate(540f * dt, 720f * dt, 0f);
                    w.handleR.transform.Rotate(-540f * dt, -720f * dt, 0f);
                }
                else
                {
                    float activeT = w.elapsed - w.flyDuration;
                    if (!w.landed)
                    {
                        w.landed = true;
                        w.ropeA.enabled = true;
                        w.ropeB.enabled = true;
                        w.chalkSlapLine.enabled = true;
                        SpawnHandleAirBrakeRing(w.endPosL);
                        SpawnHandleAirBrakeRing(w.endPosR);
                    }

                    // Self-turning Double-Dutch handles orbiting in place!
                    float omega = 13.5f; // ~2.15 turns/sec energetic Double-Dutch rhythm!
                    float angA = activeT * omega;
                    float angB = -activeT * omega + Mathf.PI;
                    Vector3 perp = Vector3.Cross(Vector3.up, w.rightDir).normalized;

                    w.handleL.transform.position = w.endPosL + (perp * Mathf.Cos(angA) + Vector3.up * Mathf.Sin(angA)) * 0.08f;
                    w.handleR.transform.position = w.endPosR + (perp * Mathf.Cos(angB) + Vector3.up * Mathf.Sin(angB)) * 0.08f;
                    w.handleL.transform.rotation = Quaternion.LookRotation(w.rightDir, Vector3.up) * Quaternion.Euler(0f, 0f, angA * Mathf.Rad2Deg);
                    w.handleR.transform.rotation = Quaternion.LookRotation(-w.rightDir, Vector3.up) * Quaternion.Euler(0f, 0f, angB * Mathf.Rad2Deg);

                    UpdateDoubleDutchRope(w.ropeA, w.endPosL, w.endPosR, perp, w.center.y, angA);
                    UpdateDoubleDutchRope(w.ropeB, w.endPosL, w.endPosR, perp, w.center.y, angB);

                    // Asphalt slap dust bursts whenever a rope swings through bottom (sin(ang) ~ -1)!
                    if (Mathf.Sin(angA) < -0.92f && activeT - w.lastSlapA > 0.30f)
                    {
                        w.lastSlapA = activeT;
                        SpawnAsphaltSlapDust(w.center, w.rightDir);
                    }
                    if (Mathf.Sin(angB) < -0.92f && activeT - w.lastSlapB > 0.30f)
                    {
                        w.lastSlapB = activeT;
                        SpawnAsphaltSlapDust(w.center, w.rightDir);
                    }

                    // Check BlendTargetBots crossing the 5.4m Double-Dutch snare barrier!
                    Vector3 segA = w.center - w.rightDir * jumpRopeWallHalfWidth;
                    Vector3 segB = w.center + w.rightDir * jumpRopeWallHalfWidth;
                    var bots = BlendTargetBot.AllActive;
                    for (int b = 0; b < bots.Count; b++)
                    {
                        var bot = bots[b];
                        if (bot == null || !bot.IsAlive || bot.IsInDuel || w.snaredBots.Contains(bot)) continue;
                        if (Mathf.Abs(bot.transform.position.y - w.center.y) > 1.8f) continue;
                        float d = DistancePointToSegmentXZ(bot.transform.position, segA, segB);
                        if (d <= 0.85f)
                        {
                            w.snaredBots.Add(bot);
                            bot.ApplyDamage(jumpRopeDamage, bot.transform.position + Vector3.up * 0.45f, perp);
                            bot.TriggerLuksongLubidSnare(jumpRopeSnareDuration, 0.45f);
                            SpawnAsphaltSlapDust(bot.transform.position, w.rightDir);
                        }
                    }

                    // Gentle shrink-out on final 0.35s
                    float remain = totalDur - w.elapsed;
                    if (remain < 0.35f)
                    {
                        float f01 = Mathf.Clamp01(remain / 0.35f);
                        w.handleL.transform.localScale = Vector3.one * (1.45f * f01);
                        w.handleR.transform.localScale = Vector3.one * (1.45f * f01);
                        w.ropeA.widthMultiplier = f01;
                        w.ropeB.widthMultiplier = f01;
                    }
                }
            }
        }

        private static void UpdateDoubleDutchRope(LineRenderer lr, Vector3 pL, Vector3 pR, Vector3 perp, float groundY, float phase)
        {
            int n = lr.positionCount;
            float sinP = Mathf.Sin(phase);
            float cosP = Mathf.Cos(phase);
            for (int i = 0; i < n; i++)
            {
                float u = i / (float)(n - 1);
                float env = Mathf.Sin(u * Mathf.PI);
                Vector3 p = Vector3.Lerp(pL, pR, u);
                // Clears kid torso nicely at apex (0.72 + 0.68 = 1.40m) and slaps flat on asphalt at bottom!
                float dy = sinP * 0.72f * env;
                float dp = cosP * 0.64f * env;
                p += Vector3.up * dy + perp * dp;
                p.y = Mathf.Max(groundY + 0.035f, p.y);
                lr.SetPosition(i, p);
            }
        }

        private void SpawnHandleAirBrakeRing(Vector3 pos)
        {
            var r = JumongVFXFactory.SpawnChalkRing(null, 0.42f, true, new Color(1.00f, 0.82f, 0.30f), new Color(0.98f, 0.94f, 0.82f), 1.35f, 0.86f, out Material m);
            r.transform.position = pos;
            r.transform.rotation = Quaternion.Euler(90f, 0f, 0f);
            _transients.Add(new SimpleTransientFX
            {
                go = r, mat = m, duration = 0.36f, baseAlpha = 0.86f,
                startScale = Vector3.one * 0.25f, endScale = Vector3.one * 1.15f
            });
        }

        private void SpawnAsphaltSlapDust(Vector3 center, Vector3 rightDir)
        {
            for (int k = 0; k < 3; k++)
            {
                float along = Random.Range(-jumpRopeWallHalfWidth * 0.75f, jumpRopeWallHalfWidth * 0.75f);
                var pf = JumongVFXFactory.SpawnDustCloud(null, new Color(0.90f, 0.80f, 0.60f), new Color(0.98f, 0.94f, 0.84f), 0.34f, out Material m);
                pf.transform.position = center + rightDir * along + Vector3.up * 0.08f;
                _transients.Add(new SimpleTransientFX
                {
                    go = pf, mat = m, duration = 0.42f, baseAlpha = 0.34f,
                    vel = Vector3.up * Random.Range(0.45f, 0.95f) + rightDir * Random.Range(-0.4f, 0.4f),
                    startScale = Vector3.one * 0.22f, endScale = Vector3.one * 0.68f
                });
            }
        }

        // =====================================================================
        // ULTIMATE [X]: LEAPFROG SLAM (LUKSONG BAKA — PLACE CHALK BAKA + SPRINT BUWELO VAULT!)
        // =====================================================================
        private void TryTriggerLeapfrogSlam()
        {
            if (_ultPhase == UltPhase.AirAimHover)
            {
                BeginUltMeteorDive();
                return;
            }
            if (IsFullBodyActionLocked) return;

            if (EquippedSkill == JumongEquippedSkill.LeapfrogBakaPreview)
            {
                CancelBakaPreview();
                return;
            }
            if (_bakaPlacedActive || Time.time < _ultReadyAt) return;
            if (EquippedSkill == JumongEquippedSkill.JumpRope) UnequipJumpRope();

            EquippedSkill = JumongEquippedSkill.LeapfrogBakaPreview;
            ComputeBakaPlacePreviewPose(out _bakaPreviewPos, out _bakaPreviewYaw);
            if (_bakaPreviewRoot != null)
            {
                _bakaPreviewRoot.transform.SetPositionAndRotation(_bakaPreviewPos, Quaternion.Euler(0f, _bakaPreviewYaw, 0f));
                _bakaPreviewRoot.SetActive(true);
            }
        }

        private void CancelBakaPreview()
        {
            if (EquippedSkill == JumongEquippedSkill.LeapfrogBakaPreview)
                EquippedSkill = JumongEquippedSkill.None;
            if (_bakaPreviewRoot != null)
                _bakaPreviewRoot.SetActive(false);
        }

        private void ComputeBakaPlacePreviewPose(out Vector3 pos, out float yawDeg)
        {
            Camera cam = tps != null && tps.cameraTransform != null ? tps.cameraTransform.GetComponent<Camera>() : Camera.main;
            yawDeg = tps != null ? tps.CurrentYaw : transform.eulerAngles.y;
            Vector3 flatFwd = Quaternion.Euler(0f, yawDeg, 0f) * Vector3.forward;
            Vector3 desired = transform.position + flatFwd * 4.8f;

            if (cam != null)
            {
                Vector3 camFlat = Vector3.ProjectOnPlane(cam.transform.forward, Vector3.up);
                if (camFlat.sqrMagnitude > 1e-4f) flatFwd = camFlat.normalized;

                // Start ray past Jumong so walls/roofs behind him never snap placement behind his back!
                float startDist = Mathf.Max(0f, Vector3.Dot(transform.position - cam.transform.position, cam.transform.forward)) + 0.55f;
                Ray ray = new Ray(cam.transform.position + cam.transform.forward * startDist, cam.transform.forward);
                if (Physics.Raycast(ray, out RaycastHit hit, ultBakaMaxPlaceDist + 8f, environmentMask, QueryTriggerInteraction.Ignore))
                    desired = hit.point;
                else
                    desired = transform.position + flatFwd * 5.2f;
            }

            Vector3 flatDelta = Vector3.ProjectOnPlane(desired - transform.position, Vector3.up);
            float fwdProj = Vector3.Dot(flatDelta, flatFwd);
            if (fwdProj < ultBakaMinPlaceDist)
            {
                desired = transform.position + flatFwd * ultBakaMinPlaceDist;
                flatDelta = flatFwd * ultBakaMinPlaceDist;
            }
            float dist = flatDelta.magnitude;
            if (dist > ultBakaMaxPlaceDist)
                desired = transform.position + flatDelta.normalized * ultBakaMaxPlaceDist;
            else if (dist < ultBakaMinPlaceDist)
                desired = transform.position + flatFwd * ultBakaMinPlaceDist;

            pos = SnapPointToGround(desired);
        }

        private void PlaceChalkBakaOnStreet()
        {
            ComputeBakaPlacePreviewPose(out _bakaPlacedPos, out _bakaPlacedYaw);
            EquippedSkill = JumongEquippedSkill.None;
            if (_bakaPreviewRoot != null) _bakaPreviewRoot.SetActive(false);

            // Commit full Ultimate cooldown on placement (8.0s tactical springboard window!)
            _ultReadyAt = Time.time + ultCooldown;
            _bakaPlacedActive = true;
            _bakaPlacedExpiresAt = Time.time + ultBakaLifetime;
            _ultVaultBakaSquashing = false;

            if (_bakaLiveRoot != null)
            {
                _bakaLiveRoot.transform.SetPositionAndRotation(_bakaPlacedPos, Quaternion.Euler(0f, _bakaPlacedYaw, 0f));
                if (_bakaLiveMesh != null)
                {
                    _bakaLiveMesh.transform.localPosition = Vector3.zero;
                    _bakaLiveMesh.transform.localScale = Vector3.one;
                }
                if (_bakaLiveMat != null)
                {
                    if (_bakaLiveMat.HasProperty("_Alpha")) _bakaLiveMat.SetFloat("_Alpha", 0.95f);
                    if (_bakaLiveMat.HasProperty("_Strength")) _bakaLiveMat.SetFloat("_Strength", 1.75f);
                }
                if (_bakaLiveLight != null) _bakaLiveLight.intensity = 4.2f;
                if (_bakaLiveTimerRing != null) _bakaLiveTimerRing.transform.localScale = Vector3.one;
                _bakaLiveRoot.SetActive(true);
            }

            // Crisp chalk materialize pop!
            var popRing = JumongVFXFactory.SpawnChalkRing(null, 1.15f, true,
                new Color(1.00f, 0.84f, 0.34f), new Color(1.00f, 0.96f, 0.86f), 1.35f, 0.86f, out Material pm);
            popRing.transform.position = _bakaPlacedPos + Vector3.up * 0.04f;
            _transients.Add(new SimpleTransientFX
            {
                go = popRing, mat = pm, duration = 0.45f, baseAlpha = 0.86f,
                startScale = new Vector3(0.45f, 1f, 0.45f), endScale = new Vector3(1.50f, 1f, 1.50f),
                rotSpeed = new Vector3(0f, 55f, 0f)
            });
            for (int i = 0; i < 4; i++)
            {
                float a = i * Mathf.PI * 0.5f + 0.3f;
                var pf = JumongVFXFactory.SpawnDustCloud(null, new Color(0.96f, 0.90f, 0.74f), new Color(1.00f, 0.97f, 0.88f), 0.36f, out Material dm);
                pf.transform.position = _bakaPlacedPos + new Vector3(Mathf.Cos(a) * 0.40f, 0.14f, Mathf.Sin(a) * 0.40f);
                _transients.Add(new SimpleTransientFX
                {
                    go = pf, mat = dm, duration = 0.52f, baseAlpha = 0.36f,
                    vel = new Vector3(Mathf.Cos(a) * 0.85f, 0.65f, Mathf.Sin(a) * 0.85f),
                    startScale = Vector3.one * 0.26f, endScale = Vector3.one * 0.72f
                });
            }
            TriggerCameraShake(0.10f, 0.03f);
        }

        private void DespawnPlacedBaka()
        {
            _bakaPlacedActive = false;
            if (_bakaLiveRoot != null) _bakaLiveRoot.SetActive(false);
            for (int i = 0; i < 6; i++)
            {
                float a = (i / 6f) * Mathf.PI * 2f;
                var pf = JumongVFXFactory.SpawnDustCloud(null, new Color(0.96f, 0.90f, 0.74f), new Color(0.88f, 0.92f, 0.96f), 0.34f, out Material dm);
                pf.transform.position = _bakaPlacedPos + new Vector3(Mathf.Cos(a) * 0.35f, 0.28f, Mathf.Sin(a) * 0.35f);
                _transients.Add(new SimpleTransientFX
                {
                    go = pf, mat = dm, duration = 0.62f, baseAlpha = 0.34f,
                    vel = new Vector3(Mathf.Cos(a) * 0.9f, 0.85f, Mathf.Sin(a) * 0.9f),
                    startScale = Vector3.one * 0.30f, endScale = Vector3.one * 0.82f
                });
            }
        }

        private void TickBakaPreviewAndPlaced(float dt)
        {
            // 1. Live aim preview while [X] Placement Mode is equipped
            if (EquippedSkill == JumongEquippedSkill.LeapfrogBakaPreview && !IsFullBodyActionLocked)
            {
                ComputeBakaPlacePreviewPose(out Vector3 wantPos, out float wantYaw);
                _bakaPreviewPos = Vector3.Lerp(_bakaPreviewPos, wantPos, Mathf.Clamp01(dt * 20f));
                _bakaPreviewYaw = wantYaw;
                if (_bakaPreviewRoot != null)
                {
                    _bakaPreviewRoot.transform.SetPositionAndRotation(_bakaPreviewPos, Quaternion.Euler(0f, _bakaPreviewYaw, 0f));
                    if (_bakaPreviewMesh != null)
                    {
                        float bob = 1f + Mathf.Sin(Time.time * 5.2f) * 0.035f;
                        _bakaPreviewMesh.transform.localScale = new Vector3(1f, bob, 1f);
                    }
                    if (_bakaPreviewRing != null)
                        _bakaPreviewRing.transform.Rotate(0f, 36f * dt, 0f);
                }
            }

            // 2. Live 8.0s Tactical Chalk Baka waiting on the street -> SPRINT INTO IT TO ACTIVATE VAULT!
            if (_bakaPlacedActive && !IsFullBodyActionLocked)
            {
                float remain = _bakaPlacedExpiresAt - Time.time;
                if (remain <= 0f)
                {
                    DespawnPlacedBaka();
                    return;
                }

                bool sprinting = tps != null && tps.IsSprinting;
                if (_bakaLiveRoot != null && _bakaLiveRoot.activeSelf)
                {
                    float t01 = Mathf.Clamp01(remain / Mathf.Max(0.1f, ultBakaLifetime));
                    if (_bakaLivePadRing != null)
                        _bakaLivePadRing.transform.Rotate(0f, (sprinting ? 65f : 26f) * dt, 0f);
                    if (_bakaLiveTimerRing != null)
                    {
                        float rSc = Mathf.Lerp(0.32f, 1.04f, t01);
                        _bakaLiveTimerRing.transform.localScale = new Vector3(rSc, 1f, rSc);
                        _bakaLiveTimerRing.transform.Rotate(0f, -40f * dt, 0f);
                    }
                    if (_bakaLiveMesh != null)
                    {
                        float freq = sprinting ? 9.5f : 4.2f;
                        float amp = sprinting ? 0.055f : 0.025f;
                        float sy = 1f + Mathf.Sin(Time.time * freq) * amp;
                        float sxz = 1f / Mathf.Sqrt(sy);
                        _bakaLiveMesh.transform.localScale = new Vector3(sxz, sy, sxz);
                    }
                    if (_bakaLiveLight != null)
                        _bakaLiveLight.intensity = sprinting ? (6.4f + 1.0f * Mathf.Sin(Time.time * 12f)) : 3.8f;
                    if (_bakaLiveMat != null && _bakaLiveMat.HasProperty("_Strength"))
                        _bakaLiveMat.SetFloat("_Strength", sprinting ? 2.15f : 1.65f);
                }

                // Pure authentic buwelo trigger: Jumong must be SPRINTING toward the crouching Chalk Baka!
                Vector3 toBaka = _bakaPlacedPos - transform.position;
                float distXZ = new Vector2(toBaka.x, toBaka.z).magnitude;
                float dy = Mathf.Abs(toBaka.y);
                Vector3 toBakaXZ = distXZ > 0.02f ? new Vector3(toBaka.x, 0f, toBaka.z) / distXZ : transform.forward;
                bool approaching = Vector3.Dot(transform.forward, toBakaXZ) > 0.15f;

                if (sprinting && distXZ <= ultBakaTriggerRadius && dy <= 1.35f && approaching)
                {
                    ActivateVaultFromPlacedBaka();
                }
            }
        }

        private void ActivateVaultFromPlacedBaka()
        {
            if (EquippedSkill == JumongEquippedSkill.JumpRope) UnequipJumpRope();
            if (EquippedSkill == JumongEquippedSkill.LeapfrogBakaPreview) CancelBakaPreview();

            _bakaPlacedActive = false;
            _ultVaultBakaSquashing = true;
            _ultPalmPopFired = false;

            _ultPhase = UltPhase.VaultLaunch;
            _ultPhaseTimer = 0f;
            _ultStartPos = transform.position;

            float yaw = tps != null ? tps.CurrentYaw : transform.eulerAngles.y;
            Vector3 fwd = Quaternion.Euler(0f, yaw, 0f) * Vector3.forward;

            // Align the crouching Chalk Baka cleanly along Jumong's sprint vault direction so both palms slap squarely onto its arched back!
            if (_bakaLiveRoot != null)
            {
                _bakaLiveRoot.transform.SetPositionAndRotation(_bakaPlacedPos, Quaternion.Euler(0f, yaw, 0f));
                _bakaLiveRoot.SetActive(true);
            }

            _ultVaultPalmPos = _bakaPlacedPos - fwd * 0.24f + Vector3.up * 0.08f;
            _ultApexPos      = _bakaPlacedPos + fwd * 2.55f + Vector3.up * ultApexHeight;
            _ultAimWorldPos  = SnapPointToGround(_bakaPlacedPos + fwd * 9.5f);
            _ultCamBlend = 0f;
            _ultFovCurrent = 64f;

            transform.rotation = Quaternion.Euler(0f, yaw, 0f);
            if (_anim != null)
            {
                _anim.SetLayerWeight(1, 0f);
                _anim.CrossFadeInFixedTime("LuksongBaka_VaultLaunch", 0.03f, 0, 0f);
            }
            if (_ultAirAuraRoot != null)
            {
                _ultAirAuraRoot.SetActive(true);
                _ultAirAuraRoot.transform.position = transform.position + Vector3.up * 0.2f;
            }
            TriggerCameraShake(0.14f, 0.045f);
        }

        private void BeginUltMeteorDive()
        {
            if (_ultPhase != UltPhase.AirAimHover) return;
            _ultPhase = UltPhase.MeteorDive;
            _ultPhaseTimer = 0f;
            _ultDiveStartPos = transform.position;
            _ultTargetPos = _ultAimWorldPos;
            _ultDiveRingNextAt = 0.04f;
            _ultDiveLeafNextAt = 0.03f;

            float yaw = tps != null ? tps.CurrentYaw : transform.eulerAngles.y;
            Vector3 camFlatFwd = Quaternion.Euler(0f, yaw, 0f) * Vector3.forward;
            Vector3 flatLook = Vector3.ProjectOnPlane(_ultTargetPos - _ultDiveStartPos, Vector3.up);
            // Guarantee Jumong ALWAYS faces forward away from the camera while diving (never spins 180° toward screen!)
            if (flatLook.sqrMagnitude > 0.04f && Vector3.Dot(flatLook.normalized, camFlatFwd) > 0.15f)
                transform.rotation = Quaternion.LookRotation(flatLook.normalized, Vector3.up);
            else
                transform.rotation = Quaternion.Euler(0f, yaw, 0f);

            if (_anim != null)
                _anim.CrossFadeInFixedTime("LuksongBaka_MeteorDive", 0.04f, 0, 0f);
            if (_ultDiveVeilIvory != null) _ultDiveVeilIvory.SetActive(true);
            if (_ultDiveVeilGold != null)  _ultDiveVeilGold.SetActive(true);
        }

        private void ExecuteUltSeismicSlam()
        {
            _ultPhase = UltPhase.SlamRecover;
            _ultPhaseTimer = 0f;
            _hitStopTimer = 0.042f; // Crisp 0.04s Abrams-style impact hit-stop!

            if (_ultAimRoot != null) _ultAimRoot.SetActive(false);
            if (_ultAirAuraRoot != null) _ultAirAuraRoot.SetActive(false);
            if (_ultDiveVeilIvory != null) _ultDiveVeilIvory.SetActive(false);
            if (_ultDiveVeilGold != null)  _ultDiveVeilGold.SetActive(false);

            // Snap safely onto ground at impact point
            Vector3 landed = SnapPointToGround(_ultTargetPos);
            TeleportPlayerSafe(landed);

            if (_anim != null)
                _anim.CrossFadeInFixedTime("LuksongBaka_SlamImpact", 0.03f, 0, 0f);

            // Heavy damped downward/rotational seismic camera punch!
            _camDipPunch = 0.42f;
            TriggerCameraShake(0.42f, 0.22f);

            // Spawn the FULL 1:1 Blender Street-Chalk + Organic Voronoi Earth + Swirling Mist + Golden Aura Sunbeams + Leaves Crater!
            SpawnUltSlamCrater(landed);

            // Multi-target 5.0m radius stun (1.5s) + 65 damage!
            var bots = BlendTargetBot.AllActive;
            for (int i = 0; i < bots.Count; i++)
            {
                var bot = bots[i];
                if (bot == null || !bot.IsAlive || bot.IsInDuel) continue;
                Vector3 delta = bot.transform.position - landed;
                float distXZ = new Vector2(delta.x, delta.z).magnitude;
                if (distXZ <= ultStunRadius && Mathf.Abs(delta.y) <= 2.6f)
                {
                    Vector3 pushDir = distXZ > 0.05f ? new Vector3(delta.x, 0f, delta.z).normalized : transform.forward;
                    bot.ApplyDamage(ultDamage, bot.transform.position + Vector3.up * 0.55f, pushDir);
                    bot.TriggerLuksongBakaStun(ultStunDuration);
                }
            }
        }

        private void TickUlt(float dt)
        {
            if (_ultPhase == UltPhase.None) return;

            if (_hitStopTimer > 0f)
            {
                _hitStopTimer -= dt;
                return;
            }

            _ultPhaseTimer += dt;

            if (_ultPhase == UltPhase.VaultLaunch)
            {
                // Authentic 2-Stage Luksong Baka Springboard Vault (0.56s matching 22f animation):
                //   0.00..0.18s: Two-foot punch into palms-down slap on the Chalk Baka's back (springboard squash!)
                //   0.18..0.56s: Chalk Baka bursts into chalk dust & leaves -> HUGE Wide Straddle V-Split sky-pop!
                const float palmBeat = 0.18f;
                const float dur = 0.56f;
                float u = Mathf.Clamp01(_ultPhaseTimer / dur);

                if (_ultPhaseTimer <= palmBeat)
                {
                    float t1 = Mathf.Clamp01(_ultPhaseTimer / palmBeat);
                    float s1 = t1 * t1 * (3f - 2f * t1);
                    TeleportPlayerSafe(Vector3.Lerp(_ultStartPos, _ultVaultPalmPos, s1));

                    // Dynamic springboard squash on the crouching Chalk Baka right under Jumong's palms!
                    if (_ultVaultBakaSquashing && _bakaLiveMesh != null)
                    {
                        float sqXZ = Mathf.Lerp(1.00f, 1.24f, s1);
                        float sqY  = Mathf.Lerp(1.00f, 0.72f, s1);
                        _bakaLiveMesh.transform.localScale = new Vector3(sqXZ, sqY, sqXZ);
                    }
                }
                else
                {
                    if (!_ultPalmPopFired)
                    {
                        _ultPalmPopFired = true;
                        SpawnUltTakeoffVFX(_bakaPlacedPos, Quaternion.Euler(0f, tps != null ? tps.CurrentYaw : transform.eulerAngles.y, 0f));
                        TriggerCameraShake(0.18f, 0.065f);
                    }

                    float t2 = Mathf.Clamp01((_ultPhaseTimer - palmBeat) / (dur - palmBeat));
                    float ease2 = 1f - Mathf.Pow(1f - t2, 3f);
                    TeleportPlayerSafe(Vector3.Lerp(_ultVaultPalmPos, _ultApexPos, ease2));

                    // Rebound stretch & chalk-poof dissolve of the crouching Chalk Baka underneath Jumong's wide straddle!
                    if (_ultVaultBakaSquashing && _bakaLiveRoot != null && _bakaLiveRoot.activeSelf)
                    {
                        float pFade = Mathf.Clamp01(t2 / 0.52f);
                        if (pFade >= 1f)
                        {
                            _bakaLiveRoot.SetActive(false);
                            _ultVaultBakaSquashing = false;
                        }
                        else if (_bakaLiveMesh != null)
                        {
                            float sxz = Mathf.Lerp(1.24f, 1.38f, pFade);
                            float sy  = Mathf.Lerp(0.72f, 1.32f, Mathf.Sin(pFade * Mathf.PI * 0.7f));
                            _bakaLiveMesh.transform.localScale = new Vector3(sxz, sy, sxz);
                            _bakaLiveMesh.transform.localPosition = new Vector3(0f, pFade * 0.28f, 0f);
                            if (_bakaLiveMat != null && _bakaLiveMat.HasProperty("_Alpha"))
                                _bakaLiveMat.SetFloat("_Alpha", (1f - pFade) * 0.95f);
                            if (_bakaLiveLight != null)
                                _bakaLiveLight.intensity = (1f - pFade) * 6.5f;
                        }
                    }
                }

                float launchYaw = tps != null ? tps.CurrentYaw : transform.eulerAngles.y;
                transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.Euler(0f, launchYaw, 0f), Mathf.Clamp01(dt * 18f));
                _ultCamBlend = Mathf.Clamp01(u * 1.15f);
                UpdateUltAirAuraVisuals(dt, 1.0f);

                if (_ultPhaseTimer >= dur)
                {
                    if (_bakaLiveRoot != null) _bakaLiveRoot.SetActive(false);
                    _ultVaultBakaSquashing = false;
                    _ultPhase = UltPhase.AirAimHover;
                    _ultPhaseTimer = 0f;
                    transform.rotation = Quaternion.Euler(0f, launchYaw, 0f);
                    UpdateUltGroundAimTarget(snapInstant: true);
                    if (_anim != null) _anim.CrossFadeInFixedTime("LuksongBaka_AirAimLoop", 0.08f, 0, 0f);
                    if (_ultAimRoot != null)
                    {
                        _ultAimRoot.transform.position = _ultAimWorldPos;
                        _ultAimRoot.SetActive(true);
                    }
                }
            }
            else if (_ultPhase == UltPhase.AirAimHover)
            {
                _ultCamBlend = Mathf.MoveTowards(_ultCamBlend, 1f, dt * 4.5f);

                // Gentle Abrams-style air drift + bob!
                Vector2 mv = ReadRawMoveInput();
                float yaw = tps != null ? tps.CurrentYaw : transform.eulerAngles.y;
                Quaternion yawQ = Quaternion.Euler(0f, yaw, 0f);
                Vector3 drift = (yawQ * Vector3.forward * mv.y + yawQ * Vector3.right * mv.x) * 1.85f * dt;
                Vector3 nextPos = transform.position + drift;
                nextPos.y = _ultApexPos.y + Mathf.Sin(_ultPhaseTimer * 3.8f) * 0.16f;
                TeleportPlayerSafe(nextPos);
                transform.rotation = Quaternion.Slerp(transform.rotation, yawQ, Mathf.Clamp01(dt * 18f));

                // Live 5.0m Street-Chalk ground aim circle raycast clamped to 15.0m horizontal leap range!
                UpdateUltGroundAimTarget(snapInstant: false);
                if (_ultAimRoot != null)
                {
                    _ultAimRoot.transform.position = _ultAimWorldPos;
                    _ultAimOuterRing.transform.Rotate(0f, 24f * dt, 0f);
                    _ultAimInnerRing.transform.Rotate(0f, -32f * dt, 0f);
                    _ultAimCowGlyph.transform.rotation = Quaternion.Euler(0f, yaw, 0f);
                }
                UpdateUltAirAuraVisuals(dt, 1.0f);

                if (_ultPhaseTimer >= ultMaxAirAimTime)
                    BeginUltMeteorDive();
            }
            else if (_ultPhase == UltPhase.MeteorDive)
            {
                const float dur = 0.36f;
                float u = Mathf.Clamp01(_ultPhaseTimer / dur);
                Vector3 prev = transform.position;
                Vector3 next = new Vector3(
                    Mathf.Lerp(_ultDiveStartPos.x, _ultTargetPos.x, Mathf.Pow(u, 1.25f)),
                    Mathf.Lerp(_ultDiveStartPos.y, _ultTargetPos.y, Mathf.Pow(u, 1.48f)) + Mathf.Sin(u * Mathf.PI) * 0.38f,
                    Mathf.Lerp(_ultDiveStartPos.z, _ultTargetPos.z, Mathf.Pow(u, 1.25f)));
                TeleportPlayerSafe(next);

                Vector3 vel = next - prev;
                if (vel.sqrMagnitude > 1e-6f)
                {
                    Quaternion diveRot = Quaternion.LookRotation(vel.normalized, Vector3.up);
                    Vector3 veilPos = next + Vector3.up * 0.42f;
                    if (_ultDiveVeilIvory != null)
                    {
                        _ultDiveVeilIvory.transform.position = veilPos;
                        _ultDiveVeilIvory.transform.rotation = diveRot * Quaternion.Euler(0f, 0f, _ultPhaseTimer * 520f);
                    }
                    if (_ultDiveVeilGold != null)
                    {
                        _ultDiveVeilGold.transform.position = veilPos;
                        _ultDiveVeilGold.transform.rotation = diveRot * Quaternion.Euler(0f, 0f, -_ultPhaseTimer * 640f);
                    }

                    // Soft airy sunlit dive rings (vanishing cleanly right at impact!)
                    if (_ultPhaseTimer >= _ultDiveRingNextAt && u < 0.78f)
                    {
                        _ultDiveRingNextAt += 0.10f;
                        var sr = JumongVFXFactory.SpawnChalkRing(null, 0.56f, true,
                            new Color(1.00f, 0.88f, 0.58f), new Color(1.00f, 0.97f, 0.88f), 1.15f, 0.42f, out Material sm);
                        sr.transform.position = veilPos;
                        sr.transform.rotation = diveRot * Quaternion.Euler(90f, 0f, 0f);
                        _transients.Add(new SimpleTransientFX
                        {
                            go = sr, mat = sm, duration = 0.22f, baseAlpha = 0.42f,
                            startScale = Vector3.one * 0.55f, endScale = Vector3.one * 1.95f
                        });
                    }
                    // Trailing swirling leaves & golden sun-motes in dive slipstream!
                    if (_ultPhaseTimer >= _ultDiveLeafNextAt)
                    {
                        _ultDiveLeafNextAt += 0.032f;
                        for (int k = 0; k < 2; k++)
                        {
                            bool isMote = (k == 1 && Random.value > 0.45f);
                            var go = isMote ? JumongVFXFactory.SpawnSoftMote(null, true, 0.055f) : JumongVFXFactory.SpawnLeafOrPalay(null, Random.Range(0, 4));
                            go.transform.position = veilPos + Random.insideUnitSphere * 0.45f;
                            float sc = Random.Range(0.75f, 1.15f);
                            _transients.Add(new SimpleTransientFX
                            {
                                go = go, duration = 0.45f,
                                vel = -vel.normalized * Random.Range(1.2f, 2.8f) + Vector3.up * Random.Range(0.4f, 1.2f),
                                rotSpeed = new Vector3(240f, 190f, 210f),
                                startScale = Vector3.one * sc, endScale = Vector3.one * 0.05f
                            });
                        }
                    }
                }
                UpdateUltAirAuraVisuals(dt, 1.35f);

                if (_ultPhaseTimer >= dur)
                    ExecuteUltSeismicSlam();
            }
            else if (_ultPhase == UltPhase.SlamRecover)
            {
                _ultCamBlend = Mathf.MoveTowards(_ultCamBlend, 0f, dt * 2.4f);
                if (_ultPhaseTimer >= 0.88f)
                {
                    _ultPhase = UltPhase.None;
                    _ultCamBlend = 0f;
                    if (_anim != null) _anim.CrossFadeInFixedTime("Idle", 0.14f, 0, 0f);
                }
            }
        }

        private void UpdateUltGroundAimTarget(bool snapInstant = false)
        {
            Camera cam = tps != null && tps.cameraTransform != null ? tps.cameraTransform.GetComponent<Camera>() : Camera.main;
            float yaw = tps != null ? tps.CurrentYaw : transform.eulerAngles.y;
            Vector3 flatFwd = Quaternion.Euler(0f, yaw, 0f) * Vector3.forward;
            Vector3 desired = transform.position + flatFwd * 7.5f;

            if (cam != null)
            {
                Vector3 camFlat = Vector3.ProjectOnPlane(cam.transform.forward, Vector3.up);
                if (camFlat.sqrMagnitude > 1e-4f) flatFwd = camFlat.normalized;

                // Start the aim ray PAST Jumong's depth along the camera sightline so roofs, balconies, awnings,
                // and street arches BEHIND Jumong NEVER catch the ray and spin him 180° toward the screen!
                float passPlayerDist = Mathf.Max(0f, Vector3.Dot(transform.position - cam.transform.position, cam.transform.forward)) + 0.65f;
                Ray ray = new Ray(cam.transform.position + cam.transform.forward * passPlayerDist, cam.transform.forward);
                if (Physics.Raycast(ray, out RaycastHit hit, ultMaxLeapRange + 14f, environmentMask, QueryTriggerInteraction.Ignore))
                {
                    desired = hit.point;
                }
                else
                {
                    // Project forward along downward aim angle to player base ground plane
                    float pitchSin = Mathf.Clamp(-cam.transform.forward.y, 0.20f, 0.95f);
                    float dist = Mathf.Clamp((transform.position.y - _ultStartPos.y) / pitchSin, 2.5f, ultMaxLeapRange);
                    desired = transform.position + flatFwd * dist;
                }
            }

            // Guarantee landing aim circle ALWAYS stays in front of Jumong's airborne position (>= 2.0m forward)
            // so MeteorDive NEVER flips backward toward the camera!
            Vector3 fromAirXZ = Vector3.ProjectOnPlane(desired - transform.position, Vector3.up);
            float fwdProj = Vector3.Dot(fromAirXZ, flatFwd);
            if (fwdProj < 2.0f)
                desired += flatFwd * (2.0f - fwdProj);

            Vector3 flatDelta = Vector3.ProjectOnPlane(desired - _ultStartPos, Vector3.up);
            if (flatDelta.magnitude > ultMaxLeapRange)
                desired = _ultStartPos + flatDelta.normalized * ultMaxLeapRange;

            Vector3 snapped = SnapPointToGround(desired);
            _ultAimWorldPos = snapInstant ? snapped : Vector3.Lerp(_ultAimWorldPos, snapped, Mathf.Clamp01(Time.deltaTime * 18f));
        }

        private void UpdateUltAirAuraVisuals(float dt, float lightMul)
        {
            if (_ultAirAuraRoot == null) return;
            _ultAirAuraRoot.transform.position = transform.position + Vector3.up * 0.18f;
            _ultAirAuraRoot.transform.Rotate(0f, 240f * dt, 0f);
            for (int i = 0; i < _ultAirMotes.Count; i++)
            {
                float a = Time.time * 4.2f + i * Mathf.PI * 0.5f;
                _ultAirMotes[i].localPosition = new Vector3(Mathf.Cos(a) * 0.62f, 0.25f + 0.14f * i + 0.10f * Mathf.Sin(a * 2f), Mathf.Sin(a) * 0.62f);
            }
            if (_ultAirLight != null)
                _ultAirLight.intensity = (3.8f + 0.6f * Mathf.Sin(Time.time * 8f)) * lightMul;
        }

        private void SpawnUltTakeoffVFX(Vector3 pos, Quaternion rot)
        {
            // Palm-height springboard slap chalk shock ripple + 6 powdery chalk poof puffs off the baka's back!
            var palmRing = JumongVFXFactory.SpawnChalkRing(null, 0.56f, false, new Color(1.00f, 0.82f, 0.28f), new Color(1.00f, 0.96f, 0.86f), 1.45f, 0.90f, out Material prMat);
            palmRing.transform.position = pos + Vector3.up * 0.52f;
            _transients.Add(new SimpleTransientFX { go = palmRing, mat = prMat, duration = 0.44f, baseAlpha = 0.90f, vel = Vector3.up * 0.45f, startScale = new Vector3(0.65f, 1f, 0.65f), endScale = new Vector3(2.45f, 1f, 2.45f), rotSpeed = new Vector3(0f, 95f, 0f) });

            for (int p = 0; p < 6; p++)
            {
                float a = (p / 6f) * Mathf.PI * 2f + 0.35f;
                var poof = JumongVFXFactory.SpawnDustCloud(null, new Color(0.98f, 0.94f, 0.84f), new Color(1.00f, 0.98f, 0.92f), 0.40f, out Material dMat);
                poof.transform.position = pos + new Vector3(Mathf.Cos(a) * 0.26f, 0.38f, Mathf.Sin(a) * 0.26f);
                _transients.Add(new SimpleTransientFX { go = poof, mat = dMat, duration = 0.62f, baseAlpha = 0.40f, vel = new Vector3(Mathf.Cos(a) * 1.45f, 1.05f, Mathf.Sin(a) * 1.45f), rotSpeed = new Vector3(28f, 60f, -20f), startScale = Vector3.one * 0.32f, endScale = Vector3.one * 0.92f });
            }

            // Powdery chalk takeoff circle + carabao horn glyph + launch mist + 4 breeze curls + 12 leaves + golden light!
            var pad = JumongVFXFactory.SpawnChalkRing(null, 1.35f, false, new Color(0.98f, 0.95f, 0.86f), new Color(0.94f, 0.84f, 0.60f), 1.2f, 0.84f, out Material pMat);
            pad.transform.position = pos + Vector3.up * 0.03f;
            _transients.Add(new SimpleTransientFX { go = pad, mat = pMat, duration = 0.95f, baseAlpha = 0.84f, startScale = new Vector3(0.6f, 1f, 0.6f), endScale = new Vector3(1.45f, 1f, 1.45f), rotSpeed = new Vector3(0f, 35f, 0f) });

            var horn = JumongVFXFactory.SpawnCowChalkGlyph(null, out Material hMat);
            horn.transform.position = pos + Vector3.up * 0.035f;
            horn.transform.rotation = rot;
            _transients.Add(new SimpleTransientFX { go = horn, mat = hMat, duration = 0.95f, baseAlpha = 0.84f, startScale = Vector3.one * 0.95f, endScale = Vector3.one * 1.15f });

            var lMist = JumongVFXFactory.SpawnMistSaucer(null, new Color(1.00f, 0.86f, 0.52f), new Color(0.86f, 0.90f, 0.95f), 1.15f, 0.34f, false, out Material lmMat);
            lMist.transform.position = pos + Vector3.up * 0.10f;
            _transients.Add(new SimpleTransientFX { go = lMist, mat = lmMat, duration = 0.92f, baseAlpha = 0.34f, startScale = Vector3.one * 0.25f, endScale = Vector3.one * 0.52f, rotSpeed = new Vector3(0f, 45f, 0f) });

            var lGo = new GameObject("LGT_FX_Baka_LaunchAura");
            lGo.transform.position = pos + Vector3.up * 1.0f;
            var lt = lGo.AddComponent<Light>();
            lt.type = LightType.Point; lt.color = new Color(1.00f, 0.74f, 0.20f); lt.range = 8f; lt.intensity = 5.5f;
            _transients.Add(new SimpleTransientFX { go = lGo, light = lt, peakLight = 5.5f, duration = 0.75f, startScale = Vector3.one, endScale = Vector3.one });

            for (int c = 0; c < 4; c++)
            {
                var curl = JumongVFXFactory.SpawnBreezeCurl(null, c % 2 == 0 ? new Color(0.99f, 0.90f, 0.68f) : new Color(1.00f, 0.74f, 0.22f), new Color(1.00f, 0.97f, 0.88f), 1.25f, 0.44f, out Material cMat);
                curl.transform.position = pos + Vector3.up * 0.05f;
                curl.transform.rotation = Quaternion.Euler(0f, c * 90f, 0f);
                _transients.Add(new SimpleTransientFX { go = curl, mat = cMat, duration = 0.72f, baseAlpha = 0.44f, vel = Vector3.up * 0.8f, rotSpeed = new Vector3(0f, 180f, 0f), startScale = Vector3.one * 0.32f, endScale = Vector3.one * 0.58f });
            }

            for (int i = 0; i < 12; i++)
            {
                float a = (i / 12f) * Mathf.PI * 2f;
                var lf = JumongVFXFactory.SpawnLeafOrPalay(null, i);
                lf.transform.position = pos + new Vector3(Mathf.Cos(a) * 0.55f, 0.15f, Mathf.Sin(a) * 0.55f);
                float sc = Random.Range(0.75f, 1.15f);
                _transients.Add(new SimpleTransientFX
                {
                    go = lf, duration = 0.95f, gravity = 1.6f,
                    vel = new Vector3(Mathf.Cos(a) * 1.8f, Random.Range(2.2f, 3.6f), Mathf.Sin(a) * 1.8f),
                    rotSpeed = new Vector3(220f, 180f, 260f),
                    startScale = Vector3.one * sc, endScale = Vector3.one * (sc * 0.2f)
                });
            }
        }

        private void SpawnUltSlamCrater(Vector3 origin)
        {
            var c = new ActiveSlamCrater
            {
                root = new GameObject("FX_Jumong_UltSlamCrater_5m"),
                origin = origin
            };
            c.root.transform.position = origin;

            // 1. Procedural Voronoi Cracked Manila Earth + Hairline Warm Honey-Gold Glow (5.0m radius!)
            var earthGo = JumongVFXFactory.SpawnEarthChalkRift(c.root.transform, ultStunRadius, out c.earthMat);
            earthGo.transform.localPosition = new Vector3(0f, 0.032f, 0f);

            // 2. Warm Golden Floor Aura Halo tucked directly under cracks
            var floorHalo = JumongVFXFactory.SpawnGroundAuraHalo(c.root.transform, ultStunRadius * 0.96f, out c.floorGlowMat);
            floorHalo.transform.localPosition = new Vector3(0f, 0.025f, 0f);

            // 3. Powdery Street-Chalk Shock Ripples + 5.0m Chalk Court Perimeter!
            var ripOut = JumongVFXFactory.SpawnChalkRing(c.root.transform, 1.0f, false, new Color(0.98f, 0.95f, 0.86f), new Color(0.94f, 0.86f, 0.64f), 1.30f, 0.86f, out c.ripOuterMat);
            ripOut.transform.localPosition = new Vector3(0f, 0.042f, 0f);
            c.ripOuterTr = ripOut.transform;

            var ripGold = JumongVFXFactory.SpawnChalkRing(c.root.transform, 1.0f, false, new Color(1.00f, 0.78f, 0.26f), new Color(1.00f, 0.92f, 0.64f), 1.40f, 0.82f, out c.ripGoldMat);
            ripGold.transform.localPosition = new Vector3(0f, 0.046f, 0f);
            c.ripGoldTr = ripGold.transform;

            var perim = JumongVFXFactory.SpawnChalkRing(c.root.transform, ultStunRadius, true, new Color(0.98f, 0.95f, 0.86f), new Color(0.94f, 0.88f, 0.72f), 1.20f, 0.82f, out c.perimMat);
            perim.transform.localPosition = new Vector3(0f, 0.038f, 0f);
            c.perimTr = perim.transform;

            // 4. Whisper-Soft Sunbeam Air-Shimmer Dome
            var dome = JumongVFXFactory.SpawnSunbeamDome(c.root.transform, out c.domeMat);
            dome.transform.localPosition = Vector3.zero;
            c.domeTr = dome.transform;

            // 5. TWO Counter-Swirling Center-Clear Ground Mist Blankets (warm golden aura inner -> cool afternoon mist outer!)
            var mLow = JumongVFXFactory.SpawnMistSaucer(c.root.transform, new Color(1.00f, 0.80f, 0.38f), new Color(0.80f, 0.88f, 0.96f), 1.15f, 0.36f, true, out c.mistLowMat);
            mLow.transform.localPosition = new Vector3(0f, 0.12f, 0f);
            c.mistLowTr = mLow.transform;

            var mHi = JumongVFXFactory.SpawnMistSaucer(c.root.transform, new Color(1.00f, 0.88f, 0.54f), new Color(0.84f, 0.90f, 0.97f), 1.08f, 0.24f, true, out c.mistHiMat);
            mHi.transform.localPosition = new Vector3(0f, 0.30f, 0f);
            mHi.transform.localRotation = Quaternion.Euler(0f, 52f, 0f);
            c.mistHiTr = mHi.transform;

            // 6. TWO Feathered Upward Golden-Hour Aura Sunbeam Veils (inverted Fresnel -> zero cone edges, zero top line!)
            var aIn = JumongVFXFactory.SpawnAuraCurtain(c.root.transform, new Color(1.00f, 0.70f, 0.14f), new Color(1.00f, 0.94f, 0.68f), 1.65f, 0.32f, out c.auraInMat);
            aIn.transform.localPosition = Vector3.zero;
            c.auraInTr = aIn.transform;

            var aOut = JumongVFXFactory.SpawnAuraCurtain(c.root.transform, new Color(1.00f, 0.80f, 0.32f), new Color(0.86f, 0.92f, 0.98f), 1.25f, 0.24f, out c.auraOutMat);
            aOut.transform.localPosition = Vector3.zero;
            c.auraOutTr = aOut.transform;

            // 7. 6 Flowing Ivory-Gold Breeze Curls
            c.breezeMat = JumongVFXFactory.CreateMistAuraMat(3f, new Color(1.00f, 0.84f, 0.44f), new Color(1.00f, 0.97f, 0.88f), 1.25f, 0.44f, 4.0f, 1.1f, false);
            for (int i = 0; i < 6; i++)
            {
                var bc = JumongVFXFactory.SpawnBreezeCurl(c.root.transform, new Color(1.00f, 0.84f, 0.44f), new Color(1.00f, 0.97f, 0.88f), 1.25f, 0.44f, out _);
                foreach (var r in bc.GetComponentsInChildren<Renderer>(true)) r.sharedMaterial = c.breezeMat;
                c.breezeCurls.Add((bc.transform, i * 60f + 18f));
            }

            // 8. 36 Swirling Tropical Mango/Talisay/Terracotta Leaves & Golden Palay Straw Blades!
            for (int i = 0; i < 36; i++)
            {
                var lf = JumongVFXFactory.SpawnLeafOrPalay(c.root.transform, i);
                c.leaves.Add((
                    lf.transform,
                    (i / 36f) * Mathf.PI * 2f + Random.Range(-0.18f, 0.18f),
                    Random.Range(1.1f, 2.5f),
                    Random.Range(2.8f, 4.85f),
                    Random.Range(3.4f, 5.75f),
                    Random.Range(1.05f, 2.85f),
                    Random.Range(0.75f, 1.22f),
                    (i % 8) * 0.03f,
                    new Vector3(Random.Range(0f, 360f), Random.Range(0f, 360f), Random.Range(0f, 360f))
                ));
            }

            // 9. 20 Wispy Radial Manila Dust Clouds + 10 Drifting Perimeter Mist Wisps
            c.dustMat = JumongVFXFactory.CreateMistAuraMat(4f, new Color(0.84f, 0.72f, 0.54f), new Color(0.94f, 0.88f, 0.74f), 1.05f, 0.34f, 2.4f, 0.6f, false);
            for (int i = 0; i < 20; i++)
            {
                var pf = JumongVFXFactory.SpawnDustCloud(c.root.transform, new Color(0.84f, 0.72f, 0.54f), new Color(0.94f, 0.88f, 0.74f), 0.34f, out _);
                foreach (var r in pf.GetComponentsInChildren<Renderer>(true)) r.sharedMaterial = c.dustMat;
                c.dusts.Add((pf.transform, (i / 20f) * Mathf.PI * 2f + Random.Range(-0.14f, 0.14f), Random.Range(1.7f, 2.6f), Random.Range(4.1f, 5.7f), Random.Range(0.45f, 1.15f), Random.Range(0.80f, 1.30f)));
            }

            c.mistWispMat = JumongVFXFactory.CreateMistAuraMat(4f, new Color(0.96f, 0.90f, 0.76f), new Color(0.86f, 0.92f, 0.97f), 1.05f, 0.25f, 2.0f, 0.35f, false);
            for (int i = 0; i < 10; i++)
            {
                var mw = JumongVFXFactory.SpawnDustCloud(c.root.transform, new Color(0.96f, 0.90f, 0.76f), new Color(0.86f, 0.92f, 0.97f), 0.25f, out _);
                foreach (var r in mw.GetComponentsInChildren<Renderer>(true)) r.sharedMaterial = c.mistWispMat;
                float r0 = Random.Range(2.7f, 4.4f);
                c.mistWisps.Add((mw.transform, (i / 10f) * Mathf.PI * 2f + 0.25f, r0, r0 + Random.Range(0.9f, 1.7f), Random.Range(1.45f, 2.15f)));
            }

            // 10. 18 Tumbling Smooth Street Pebbles / Earth Clods
            for (int i = 0; i < 18; i++)
            {
                var pb = JumongVFXFactory.SpawnEarthClod(c.root.transform);
                c.pebbles.Add((pb.transform, (i / 18f) * Mathf.PI * 2f + Random.Range(-0.2f, 0.2f), Random.Range(0.6f, 2.1f), Random.Range(2.6f, 5.2f), Random.Range(0.95f, 2.15f), Random.Range(0.55f, 1.10f), Random.insideUnitSphere * 360f));
            }

            // 11. 24 Lazily Rising Warm Alitaptap Sun-Dust Motes
            for (int i = 0; i < 24; i++)
            {
                float a = Random.Range(0f, Mathf.PI * 2f);
                float r = Random.Range(0.5f, 4.4f);
                var mt = JumongVFXFactory.SpawnSoftMote(c.root.transform, i % 2 == 0, 0.062f);
                c.motes.Add((mt.transform, new Vector3(Mathf.Cos(a) * r, 0.05f, Mathf.Sin(a) * r), new Vector3(Random.Range(-0.45f, 0.45f), 0f, Random.Range(-0.45f, 0.45f)), Random.Range(1.1f, 2.5f), Random.Range(0.55f, 1.20f), (i % 12) * 0.08f));
            }

            // 12. TWO Real Dynamic URP Golden-Hour Point Lights (Core Aura + Mist Rim Glow!)
            var lcGo = new GameObject("LGT_FX_Baka_SlamCoreAura");
            lcGo.transform.SetParent(c.root.transform, false);
            lcGo.transform.localPosition = new Vector3(0f, 1.15f, 0f);
            c.coreLight = lcGo.AddComponent<Light>();
            c.coreLight.type = LightType.Point;
            c.coreLight.color = new Color(1.00f, 0.62f, 0.12f);
            c.coreLight.range = 12.0f;
            c.coreLight.intensity = 10.5f;

            var lrGo = new GameObject("LGT_FX_Baka_SlamMistGlow");
            lrGo.transform.SetParent(c.root.transform, false);
            lrGo.transform.localPosition = new Vector3(0f, 2.60f, 0f);
            c.rimLight = lrGo.AddComponent<Light>();
            c.rimLight.type = LightType.Point;
            c.rimLight.color = new Color(1.00f, 0.80f, 0.34f);
            c.rimLight.range = 15.0f;
            c.rimLight.intensity = 6.2f;

            _activeCraters.Add(c);
        }

        private void TickSlamCraters(float dt)
        {
            for (int i = _activeCraters.Count - 1; i >= 0; i--)
            {
                var c = _activeCraters[i];
                c.elapsed += dt;
                float t = c.elapsed;
                if (t >= c.duration)
                {
                    if (c.root != null) Destroy(c.root);
                    _activeCraters.RemoveAt(i);
                    continue;
                }

                float uAll = Mathf.Clamp01(t / c.duration);
                float endFade = t > c.duration - 0.65f ? Mathf.Clamp01((c.duration - t) / 0.65f) : 1f;

                // Voronoi Earth Crack rapid radial blossom (0..0.14s) + long lingering fade
                float reveal = Mathf.Clamp01(t / 0.14f);
                if (c.earthMat != null)
                {
                    c.earthMat.SetFloat("_CrackReveal", 0.18f + 0.82f * (1f - Mathf.Pow(1f - reveal, 3f)));
                    c.earthMat.SetFloat("_Alpha", endFade);
                }
                if (c.floorGlowMat != null)
                    c.floorGlowMat.SetFloat("_Alpha", 0.26f * endFade * Mathf.Lerp(1.25f, 0.70f, uAll));

                // Powdery Chalk Shock Ripples (0..0.85s) + 5.0m Stun Perimeter (0..2.7s)
                float uRip = Mathf.Clamp01(t / 0.82f);
                float ripScOut = Mathf.Lerp(1.6f, ultStunRadius * 1.12f, 1f - Mathf.Pow(1f - uRip, 3f));
                c.ripOuterTr.localScale = new Vector3(ripScOut, 1f, ripScOut);
                c.ripOuterTr.localRotation = Quaternion.Euler(0f, t * 48f, 0f);
                c.ripOuterMat.SetFloat("_Alpha", (1f - uRip) * 0.86f);

                float uRipG = Mathf.Clamp01(t / 0.95f);
                float ripScG = Mathf.Lerp(1.0f, 3.65f, 1f - Mathf.Pow(1f - uRipG, 3f));
                c.ripGoldTr.localScale = new Vector3(ripScG, 1f, ripScG);
                c.ripGoldTr.localRotation = Quaternion.Euler(0f, -t * 42f, 0f);
                c.ripGoldMat.SetFloat("_Alpha", (1f - uRipG) * 0.82f);

                float pAlpha = Mathf.Clamp01(t / 0.22f) * endFade * 0.82f;
                c.perimTr.localRotation = Quaternion.Euler(0f, t * 14f, 0f);
                c.perimMat.SetFloat("_Alpha", pAlpha);

                // Sunbeam Air-Shimmer Dome (0..0.58s)
                float uDome = Mathf.Clamp01(t / 0.58f);
                float domeR = Mathf.Lerp(2.2f, ultStunRadius * 1.10f, 1f - Mathf.Pow(1f - uDome, 3f));
                c.domeTr.localScale = new Vector3(domeR, Mathf.Lerp(2.1f, 3.0f, uDome) * (1f - uDome * 0.5f), domeR);
                c.domeMat.SetFloat("_Alpha", (1f - uDome) * 0.24f);

                // Counter-Swirling Low Ground Mist Blankets
                float mistIn = Mathf.Clamp01(t / 0.22f);
                float mistOut = t > c.duration - 0.80f ? Mathf.Clamp01((c.duration - t) / 0.80f) : 1f;
                c.mistLowTr.localScale = Vector3.one * Mathf.Lerp(0.86f, 1.12f, uAll);
                c.mistLowTr.localRotation = Quaternion.Euler(0f, t * 11f, 0f);
                c.mistLowTr.localPosition = new Vector3(0f, Mathf.Lerp(0.10f, 0.26f, uAll), 0f);
                c.mistLowMat.SetFloat("_Alpha", 0.36f * mistIn * mistOut);

                c.mistHiTr.localScale = Vector3.one * Mathf.Lerp(0.82f, 1.06f, uAll);
                c.mistHiTr.localRotation = Quaternion.Euler(0f, 52f - t * 10f, 0f);
                c.mistHiTr.localPosition = new Vector3(0f, Mathf.Lerp(0.26f, 0.52f, uAll), 0f);
                c.mistHiMat.SetFloat("_Alpha", 0.24f * mistIn * mistOut);

                // Feathered Golden-Hour Aura Sunbeam Veils
                float aurFade = Mathf.Clamp01(t / 0.16f) * (t > 2.2f ? Mathf.Clamp01((2.85f - t) / 0.65f) : 1f);
                c.auraInTr.localScale = new Vector3(Mathf.Lerp(0.92f, 1.14f, uAll), Mathf.Lerp(1.0f, 1.18f, Mathf.Sin(Mathf.Clamp01(t / 2.2f) * Mathf.PI)), Mathf.Lerp(0.92f, 1.14f, uAll));
                c.auraInTr.localRotation = Quaternion.Euler(0f, t * 32f, 0f);
                c.auraInMat.SetFloat("_Alpha", 0.32f * aurFade);

                c.auraOutTr.localScale = new Vector3(Mathf.Lerp(1.88f, 2.08f, uAll), Mathf.Lerp(0.85f, 1.02f, Mathf.Sin(Mathf.Clamp01(t / 2.6f) * Mathf.PI)), Mathf.Lerp(1.88f, 2.08f, uAll));
                c.auraOutTr.localRotation = Quaternion.Euler(0f, -t * 24f, 0f);
                c.auraOutMat.SetFloat("_Alpha", 0.24f * aurFade);

                // Flowing Breeze Curls (0..0.72s)
                float uBr = Mathf.Clamp01(t / 0.72f);
                c.breezeMat.SetFloat("_Alpha", Mathf.Sin(uBr * Mathf.PI) * 0.44f);
                for (int b = 0; b < c.breezeCurls.Count; b++)
                {
                    var (tr, ang0) = c.breezeCurls[b];
                    tr.localPosition = new Vector3(0f, uBr * 0.55f, 0f);
                    tr.localRotation = Quaternion.Euler(0f, ang0 + uBr * 145f, 0f);
                    tr.localScale = Vector3.one * Mathf.Lerp(0.85f, 1.32f, uBr);
                }

                // Swirling Tropical Leaves & Palay Straw Blades (spiral up, flutter gently down!)
                for (int l = 0; l < c.leaves.Count; l++)
                {
                    var lf = c.leaves[l];
                    float lt = t - lf.delay;
                    if (lt <= 0f || lt >= 2.25f) { lf.tr.localScale = Vector3.zero; continue; }
                    float ul = lt / 2.25f;
                    float th = lf.th0 + ul * 2.85f;
                    float rad = ul < 0.35f ? Mathf.Lerp(lf.r0, lf.rMid, ul / 0.35f) : Mathf.Lerp(lf.rMid, lf.rEnd, (ul - 0.35f) / 0.65f);
                    float z = ul < 0.42f ? Mathf.Lerp(0.06f, lf.zPeak, Mathf.Sin((ul / 0.42f) * Mathf.PI * 0.5f)) : Mathf.Lerp(lf.zPeak, 0.08f, Mathf.Pow((ul - 0.42f) / 0.58f, 1.25f));
                    float sc = lf.sc * Mathf.Clamp01(lt / 0.14f) * (ul > 0.85f ? Mathf.Clamp01((1f - ul) / 0.15f) : 1f);
                    lf.tr.localPosition = new Vector3(Mathf.Cos(th) * rad, z, Mathf.Sin(th) * rad);
                    lf.tr.localRotation = Quaternion.Euler(lf.rot0.x + lt * 260f, lf.rot0.y + lt * 195f, lf.rot0.z + lt * 240f);
                    lf.tr.localScale = Vector3.one * sc;
                }

                // Wispy Radial Manila Dust Clouds (0..1.10s)
                float uDust = Mathf.Clamp01(t / 1.10f);
                c.dustMat.SetFloat("_Alpha", Mathf.Sin(Mathf.Clamp01(uDust * 1.1f) * Mathf.PI) * 0.34f);
                for (int d = 0; d < c.dusts.Count; d++)
                {
                    var df = c.dusts[d];
                    float rad = Mathf.Lerp(df.r0, df.r1, 1f - Mathf.Pow(1f - uDust, 2.2f));
                    df.tr.localPosition = new Vector3(Mathf.Cos(df.th) * rad, Mathf.Lerp(0.12f, df.zH, uDust), Mathf.Sin(df.th) * rad);
                    df.tr.localRotation = Quaternion.Euler(uDust * 56f, d * 29f + uDust * 90f, -uDust * 40f);
                    float sc = df.sc * Mathf.Lerp(0.45f, 1.30f, uDust) * (uDust > 0.99f ? 0f : 1f);
                    df.tr.localScale = new Vector3(sc, sc * 0.80f, sc);
                }

                // Drifting Outer Perimeter Mist Wisps
                float uMw = Mathf.Clamp01(t / 2.60f);
                c.mistWispMat.SetFloat("_Alpha", Mathf.Sin(uMw * Mathf.PI) * 0.25f);
                for (int m = 0; m < c.mistWisps.Count; m++)
                {
                    var mw = c.mistWisps[m];
                    float th = mw.th + uMw * 0.72f;
                    float rad = Mathf.Lerp(mw.r0, mw.r1, uMw);
                    mw.tr.localPosition = new Vector3(Mathf.Cos(th) * rad, Mathf.Lerp(0.16f, 0.92f, uMw), Mathf.Sin(th) * rad);
                    mw.tr.localScale = new Vector3(mw.sc, mw.sc * 0.36f, mw.sc);
                }

                // Tumbling Street Pebbles / Clods (0..0.95s)
                float uPb = Mathf.Clamp01(t / 0.95f);
                for (int p = 0; p < c.pebbles.Count; p++)
                {
                    var pb = c.pebbles[p];
                    if (uPb >= 0.99f) { pb.tr.localScale = Vector3.zero; continue; }
                    float arc = uPb < 0.62f ? Mathf.Sin((uPb / 0.62f) * Mathf.PI) * pb.zPeak : 0.04f;
                    float rad = Mathf.Lerp(pb.r0, pb.rEnd, Mathf.Min(1f, uPb * 1.15f));
                    pb.tr.localPosition = new Vector3(Mathf.Cos(pb.th) * rad, 0.04f + arc, Mathf.Sin(pb.th) * rad);
                    pb.tr.localRotation = Quaternion.Euler(pb.rot0 + Vector3.one * (t * 420f));
                    float sc = pb.sc * (uPb > 0.80f ? Mathf.Clamp01((1f - uPb) / 0.20f) : 1f);
                    pb.tr.localScale = Vector3.one * sc;
                }

                // Rising Warm Alitaptap Sun-Dust Motes
                for (int m = 0; m < c.motes.Count; m++)
                {
                    var mt = c.motes[m];
                    float mtT = t - mt.delay;
                    if (mtT <= 0f || mtT >= 1.55f) { mt.tr.localScale = Vector3.zero; continue; }
                    float um = mtT / 1.55f;
                    mt.tr.localPosition = mt.basePos + mt.drift * um + Vector3.up * (mt.zTop * um);
                    float sc = mt.sc * 0.13f * Mathf.Sin(um * Mathf.PI);
                    mt.tr.localScale = Vector3.one * sc;
                }

                // Dynamic Real Golden-Hour Point Lights
                if (c.coreLight != null)
                    c.coreLight.intensity = Mathf.Lerp(10.5f, 3.6f, Mathf.Clamp01(t / 0.55f)) * endFade;
                if (c.rimLight != null)
                    c.rimLight.intensity = Mathf.Lerp(6.2f, 2.4f, Mathf.Clamp01(t / 0.90f)) * endFade;
            }
        }

        // =====================================================================
        // ABRAMS-STYLE ULT TACTICAL CAMERA + ADDITIVE DASH/SLAM CAMERA FX!
        // =====================================================================
        public bool TryDriveExclusiveSkillCamera(Transform camTr, Camera cam)
        {
            if (_ultPhase == UltPhase.None || camTr == null) return false;
            if (_ultPhase == UltPhase.SlamRecover && _ultCamBlend <= 0.01f) return false;

            float yaw = tps != null ? tps.CurrentYaw : transform.eulerAngles.y;
            float pitch = tps != null ? tps.CurrentPitch : 22f;

            // Smooth Abrams-style elevated tactical view during Vault & Air-Aim, tight momentum lock during Meteor Dive!
            float wantFov = _ultPhase == UltPhase.MeteorDive ? 81f
                          : (_ultPhase == UltPhase.SlamRecover ? Mathf.Lerp(60f, 74f, _ultCamBlend) : 72f);
            _ultFovCurrent = Mathf.Lerp(_ultFovCurrent, wantFov, Mathf.Clamp01(Time.deltaTime * 11f));
            if (cam != null) cam.fieldOfView = _ultFovCurrent;

            float camPitch = _ultPhase == UltPhase.AirAimHover
                ? Mathf.Clamp(pitch + 14f, 12f, 68f)
                : Mathf.Clamp(pitch + 10f, 6f, 62f);

            Quaternion rot = Quaternion.Euler(camPitch, yaw, 0f);
            float dist = _ultPhase == UltPhase.MeteorDive ? 4.35f : 4.95f;
            float lift = _ultPhase == UltPhase.AirAimHover ? 1.85f : 1.45f;
            Vector3 pivot = transform.position + Vector3.up * lift + rot * new Vector3(0.45f, 0f, 0f);
            Vector3 back = rot * Vector3.back;

            // Wall-safe SphereCast (ignoring Target Bots!) so tactical Ult camera never clips into Barangay buildings!
            float safeDist = dist;
            int nHit = Physics.SphereCastNonAlloc(pivot, 0.16f, back, _ultCamHitBuf, dist, environmentMask, QueryTriggerInteraction.Ignore);
            for (int i = 0; i < nHit; i++)
            {
                var col = _ultCamHitBuf[i].collider;
                if (col == null || col.GetComponentInParent<BlendTargetBot>() != null) continue;
                float d = Mathf.Max(0.85f, _ultCamHitBuf[i].distance - 0.10f);
                if (d < safeDist) safeDist = d;
            }

            Vector3 camPos = pivot + back * safeDist + Vector3.down * _camDipPunch;
            camTr.position = Vector3.Lerp(camTr.position, camPos, Mathf.Clamp01(Time.deltaTime * 16f));
            camTr.rotation = Quaternion.Slerp(camTr.rotation, rot, Mathf.Clamp01(Time.deltaTime * 16f));

            ApplyCameraShakeOnly(camTr);
            return true;
        }

        public void ApplyAdditiveCameraFX(Transform camTr, Camera cam)
        {
            if (camTr == null) return;
            if (cam != null && Mathf.Abs(_addFovOffset) > 0.05f)
                cam.fieldOfView += _addFovOffset;
            if (_camDipPunch > 0.001f)
                camTr.position += Vector3.down * _camDipPunch;
            ApplyCameraShakeOnly(camTr);
        }

        private void ApplyCameraShakeOnly(Transform camTr)
        {
            if (_camShakeTime <= 0f) return;
            float n = _camShakeTime / Mathf.Max(0.01f, _camShakeDur);
            float amp = _camShakeMag * n * n;
            camTr.position += camTr.right * Mathf.Sin(Time.time * 58f) * amp + camTr.up * Mathf.Cos(Time.time * 66f) * amp;
            camTr.rotation *= Quaternion.Euler(Mathf.Sin(Time.time * 48f) * amp * 16f, 0f, Mathf.Cos(Time.time * 44f) * amp * 14f);
        }

        private void TriggerCameraShake(float dur, float mag)
        {
            _camShakeDur = Mathf.Max(0.05f, dur);
            _camShakeTime = Mathf.Max(_camShakeTime, dur);
            _camShakeMag = Mathf.Max(_camShakeMag, mag);
        }

        // =====================================================================
        // MAIN UPDATE LOOP
        // =====================================================================
        private void Update()
        {
            float dt = Time.deltaTime;
            _addFovOffset = Mathf.MoveTowards(_addFovOffset, 0f, dt * 28f);
            _camDipPunch  = Mathf.MoveTowards(_camDipPunch, 0f, dt * 2.6f);
            if (_camShakeTime > 0f) _camShakeTime = Mathf.Max(0f, _camShakeTime - dt);

            TickSackRaceDash(dt);
            TickJumpRopeAndWalls(dt);
            TickBakaPreviewAndPlaced(dt);
            TickUlt(dt);
            TickSlamCraters(dt);
            TickTransients(dt);

            // Live contextual HUD prompt banner!
            if (_ultPhase == UltPhase.AirAimHover)
                ActivePromptBanner = "[LMB / X] TWO-FOOT STOMP SLAM!  ·  [WASD] DRIFT  ·  5m STUN";
            else if (EquippedSkill == JumongEquippedSkill.LeapfrogBakaPreview)
                ActivePromptBanner = "[LMB] PLACE CHALK BAKA (3–8m)  ·  [RMB / X] CANCEL";
            else if (_bakaPlacedActive)
            {
                float rem = PlacedBakaRemaining;
                bool spr = tps != null && tps.IsSprinting;
                ActivePromptBanner = spr
                    ? $"BUWELO SPRINT!  ·  HIT THE CHALK BAKA TO VAULT!  ({rem:F1}s)"
                    : $"[SHIFT] SPRINT INTO THE CHALK BAKA TO VAULT!  ({rem:F1}s)";
            }
            else if (EquippedSkill == JumongEquippedSkill.JumpRope)
                ActivePromptBanner = "[LMB] CAST DOUBLE-DUTCH WALL  ·  [RMB] ROTATE  ·  [C] STOW";
            else
                ActivePromptBanner = "";
        }

        private void TickTransients(float dt)
        {
            for (int i = _transients.Count - 1; i >= 0; i--)
            {
                var fx = _transients[i];
                fx.elapsed += dt;
                if (fx.elapsed >= fx.duration)
                {
                    if (fx.go != null) Destroy(fx.go);
                    _transients.RemoveAt(i);
                    continue;
                }
                float u = Mathf.Clamp01(fx.elapsed / fx.duration);
                if (fx.go != null)
                {
                    if (fx.gravity > 0f) fx.vel += Vector3.down * (fx.gravity * dt);
                    fx.go.transform.position += fx.vel * dt;
                    if (fx.rotSpeed.sqrMagnitude > 0.01f) fx.go.transform.Rotate(fx.rotSpeed * dt);
                    fx.go.transform.localScale = Vector3.Lerp(fx.startScale, fx.endScale, u);
                }
                if (fx.mat != null && fx.mat.HasProperty("_Alpha"))
                    fx.mat.SetFloat("_Alpha", fx.baseAlpha * (1f - u));
                if (fx.light != null)
                    fx.light.intensity = fx.peakLight * (1f - u);
                _transients[i] = fx;
            }
        }

        // =====================================================================
        // HELPERS
        // =====================================================================
        private Vector3 SnapPointToGround(Vector3 p)
        {
            if (Physics.Raycast(p + Vector3.up * 6f, Vector3.down, out RaycastHit hit, 18f, environmentMask, QueryTriggerInteraction.Ignore))
                return hit.point;
            return new Vector3(p.x, _ultStartPos.y, p.z);
        }

        private void TeleportPlayerSafe(Vector3 worldPos)
        {
            if (_cc != null)
            {
                bool was = _cc.enabled;
                _cc.enabled = false;
                transform.position = worldPos;
                _cc.enabled = was;
            }
            else
            {
                transform.position = worldPos;
            }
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

        private static float DistancePointToSegmentXZ(Vector3 p, Vector3 a, Vector3 b)
        {
            Vector2 p2 = new Vector2(p.x, p.z);
            Vector2 a2 = new Vector2(a.x, a.z);
            Vector2 b2 = new Vector2(b.x, b.z);
            Vector2 ab = b2 - a2;
            float lenSq = ab.sqrMagnitude;
            if (lenSq < 1e-5f) return Vector2.Distance(p2, a2);
            float t = Mathf.Clamp01(Vector2.Dot(p2 - a2, ab) / lenSq);
            return Vector2.Distance(p2, a2 + ab * t);
        }

        private GUIStyle _bannerStyle;
        private Texture2D _bannerTex;

        private void OnGUI()
        {
            if (MobileTouchControls.IsHudHiddenForRecording) return;
            if (string.IsNullOrEmpty(ActivePromptBanner)) return;
            float uiScale = Mathf.Clamp(Screen.safeArea.height / 720f, 0.85f, 1.80f);
            if (_bannerTex == null)
            {
                _bannerTex = new Texture2D(1, 1);
                _bannerTex.SetPixel(0, 0, new Color(0.05f, 0.07f, 0.11f, 0.84f));
                _bannerTex.Apply();
            }
            if (_bannerStyle == null)
            {
                _bannerStyle = new GUIStyle(GUI.skin.label) { fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
                _bannerStyle.normal.textColor = new Color(1.00f, 0.90f, 0.44f, 1f);
            }
            _bannerStyle.fontSize = Mathf.RoundToInt(12.5f * uiScale);
            Rect safe = Screen.safeArea;
            bool mobile = tps != null && tps.IsMobileMode();
            float bw = Mathf.Min(Screen.width * 0.72f, 520f * uiScale);
            float bh = 28f * uiScale;
            float cx = Screen.width * 0.5f;
            float topY = (Screen.height - safe.yMax) + 8f * uiScale;
            float by = mobile ? (topY + 60f * uiScale) : (Screen.height - 134f * uiScale);
            GUI.DrawTexture(new Rect(cx - bw * 0.5f, by, bw, bh), _bannerTex);
            GUI.Label(new Rect(cx - bw * 0.5f, by, bw, bh), ActivePromptBanner, _bannerStyle);
        }
    }
}
