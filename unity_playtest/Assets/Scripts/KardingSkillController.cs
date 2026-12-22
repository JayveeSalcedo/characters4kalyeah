using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Kalyeah.Playtest
{
    public enum KardingEquippedSkill
    {
        None = 0,
        Salagubang = 1
    }

    /// <summary>
    /// Complete 1:1 Blender-Faithful Skill, VFX, Verlet Rope & Camera Controller for C08_Karding:
    /// - Skill 1 [Z]: Beetle Scout (Salagubang) — Live shoulder perch -> Palm Equip + Wooden Karete Spool ->
    ///                Full Beetle POV (WASD + Mouse + Space/Ctrl) tethered by live 20-node Verlet sinulid rope
    ///                wrapping around walls (14.5m range) -> LMB Pollen Tag Dart + 3x Thermal Through-Wall Reveal!
    /// - Skill 2 [C]: Hiding Spot (Tagu-Taguan) — Akshan-style floral kumot cape stealth w/ RE-CLOAK!
    ///                Standing still wraps cape & cloaks (~0.4s); moving reveals; stopping re-cloaks until duration
    ///                ends or Karding shoots / casts / cancels [C]!
    /// - Ultimate [X]: Seeker's Count (Tagu-Taguan) — INSTANT CAST! Eyes-covered 3-2-1 + real eyeBlink cheeky peek ->
    ///                 Hero Stomp (14 feathered concrete dust clouds + 18 real-gravity bouncing gravel pebbles +
    ///                 6 curved wind ribbons) -> 3x organic atmospheric mist recon waves (24m) lighting up EVERY
    ///                 enemy in range through walls with Sunset-Amber Heat-Shimmer, Dusk Shafts & Chalk Mask Crests!
    /// </summary>
    public class KardingSkillController : MonoBehaviour
    {
        [Header("Core References (Auto-Wired by SceneBuilder)")]
        public BlendYoungstarTPSController tps;
        public LayerMask environmentMask = (1 << 8) | (1 << 10) | (1 << 11);

        [Header("Playtest Cooldowns & Tuning")]
        public float salagubangCooldown = 8.0f;
        public float salagubangMaxFlightDuration = 7.5f;
        public float salagubangMaxRopeLength = 14.5f;
        public float salagubangFlightSpeed = 7.8f;

        public float hideDuration = 12.0f;
        public float hideCooldown = 7.0f;
        public float hideRecloakDelay = 0.40f;

        public float ultCooldown = 12.0f;
        public float ultRevealRadius = 72.0f;
        public float ultRevealDuration = 5.5f;

        // Public HUD Readout Properties
        public KardingEquippedSkill EquippedSkill { get; private set; } = KardingEquippedSkill.None;
        public bool IsSkillEquipped => EquippedSkill != KardingEquippedSkill.None;
        public bool IsBeetlePiloting => _beetlePhase == BeetlePhase.Launching || _beetlePhase == BeetlePhase.Piloting || _beetlePhase == BeetlePhase.Recalling;
        public bool IsBeetleDartReady => _beetlePhase == BeetlePhase.Piloting && !_beetleDartFired;
        public float BeetleFlightRemaining => _beetlePhase == BeetlePhase.Piloting ? Mathf.Max(0f, _beetleFlightTimer) : 0f;
        public float SalagubangCooldownRemaining => Mathf.Max(0f, _s1ReadyAt - Time.time);

        public bool IsHideSkillActive => _hideActive;
        public bool IsCloaked => _hideActive && _cloakFactor > 0.65f;
        public float HideRemaining => _hideActive ? Mathf.Max(0f, _hideEndAt - Time.time) : 0f;
        public float HideCooldownRemaining => Mathf.Max(0f, _s2ReadyAt - Time.time);

        public bool IsUltCasting => _ultPhase == UltPhase.Counting || _ultPhase == UltPhase.StompLock;
        public float UltCooldownRemaining => Mathf.Max(0f, _ultReadyAt - Time.time);

        public bool WantsUpperBodySkillLayer =>
            !IsFullBodyActionLocked &&
            EquippedSkill == KardingEquippedSkill.Salagubang &&
            _beetlePhase == BeetlePhase.Equipped;

        public bool IsFullBodyActionLocked =>
            IsBeetlePiloting ||
            IsUltCasting ||
            Time.time < _fullBodyLockUntil;

        // Hide slingshot when holding Karete Spool, wrapped in Hiding Spot cape, or doing Ult Count & Stomp!
        public bool ShouldHideSlingshot =>
            EquippedSkill == KardingEquippedSkill.Salagubang ||
            IsBeetlePiloting ||
            (_hideActive && _hideWrapped) ||
            IsUltCasting;

        public string ActivePromptBanner { get; private set; } = "";

        private enum BeetlePhase { Shoulder, Equipped, Launching, Piloting, Recalling }
        private enum UltPhase { None, Counting, StompLock }

        // Cached Rig & Mesh Refs
        private Animator _anim;
        private Transform _boneSpine03, _boneNeck, _boneClavicleL, _boneUpperArmL, _boneUpperArmR, _boneHandL, _boneHandR, _boneIndex3R, _boneThumb3R, _boneHead;
        private SkinnedMeshRenderer _kardingBodySmr;
        private int _idxBlinkL = -1, _idxBlinkR = -1;

        // Cooldowns & Locks
        private float _s1ReadyAt, _s2ReadyAt, _ultReadyAt;
        private float _fullBodyLockUntil;

        // --- SKILL 1: SALAGUBANG STATE ---
        private BeetlePhase _beetlePhase = BeetlePhase.Shoulder;
        private GameObject _beetleMountPivot;
        private GameObject _beetleGo;
        private Animator _beetleAnim;
        private string _lastBeetleAnimState = "";
        private float _equipOrbitElapsed;
        private Transform _bBoneRoot, _bBoneBody, _bBoneElytronL, _bBoneElytronR, _bBoneWingL, _bBoneWingR, _bBoneKnot, _bBoneMuzzle;
        private GameObject _spoolGo;
        private LineRenderer _sinulidLine;
        private Material _sinulidMat;
        private const int RopeNodes = 20;
        private Vector3[] _ropeCurr = new Vector3[RopeNodes];
        private Vector3[] _ropePrev = new Vector3[RopeNodes];

        private Vector3 _beetlePos;
        private Vector3 _beetleVel;
        private float _beetleYaw;
        private float _beetlePitch;
        private float _beetleBank;
        private float _preBeetleTpsYaw;
        private float _preBeetleTpsPitch;
        private float _beetleFlightTimer;
        private float _beetlePhaseTimer;
        private bool _beetleDartFired;
        private float _spoolSpinDeg;
        private TrailRenderer _beetlePollenTrail;

        // Active Pollen Dart + Signal Beads
        private struct ActiveDart
        {
            public GameObject go;
            public Vector3 vel;
            public float life;
        }
        private readonly List<ActiveDart> _activeDarts = new List<ActiveDart>(2);

        private struct SignalBead
        {
            public GameObject go;
            public float u;
        }
        private readonly List<SignalBead> _signalBeads = new List<SignalBead>(4);

        // --- SKILL 2: TAGU-TAGUAN HIDING SPOT (RE-CLOAK) STATE ---
        private bool _hideActive;
        private bool _hideWrapped;
        private float _hideEndAt;
        private float _stillTimer;
        private float _cloakFactor;
        private GameObject _stealthProxRing;
        private Material _stealthProxMat;
        private readonly List<Renderer> _kardingRenderers = new List<Renderer>(8);
        private readonly List<Material[]> _origMaterials = new List<Material[]>(8);
        private readonly List<Material[]> _stealthMaterials = new List<Material[]>(8);
        private bool _usingStealthMats;

        // --- ULTIMATE: SEEKER'S COUNT STATE ---
        private UltPhase _ultPhase = UltPhase.None;
        private float _ultTimer;
        private bool _ultStompFired;
        private Vector3 _ultBaseOrigin;
        private GameObject _chalk3, _chalk2, _chalk1;
        private GameObject _ultGroundEddy;
        private Material _ultGroundEddyMat;

        private class ActivePulseWave
        {
            public Vector3 origin;
            public float delay;
            public float elapsed;
            public bool started;
            public int waveIndex;
            public GameObject wallGo;
            public Material wallMat;
            public GameObject wallXrayGo;
            public Material wallXrayMat;
            public GameObject canopyGo;
            public Material canopyMat;
            public GameObject groundGo;
            public Material groundMat;
            public readonly HashSet<BlendTargetBot> hitBots = new HashSet<BlendTargetBot>();
        }
        private readonly List<ActivePulseWave> _activePulses = new List<ActivePulseWave>(4);

        private class StompBurstFX
        {
            public GameObject root;
            public float elapsed;
            public Material dustMat;
            public Material windMat;
            public Material shockRingMat;
            public GameObject shockRingGo;
            public List<(Transform tr, Vector3 dir, float rMax, float zMax, float sz, float delay)> dusts = new List<(Transform, Vector3, float, float, float, float)>();
            public List<(Transform tr, Vector3 origin, float ang, float vRad, float vZ, Vector3 spin, float sc)> pebbles = new List<(Transform, Vector3, float, float, float, Vector3, float)>();
            public List<(Transform tr, float ang0, float z0, float rEnd, float hScale, int idx)> winds = new List<(Transform, float, float, float, float, int)>();
        }
        private readonly List<StompBurstFX> _stompBursts = new List<StompBurstFX>(2);

        private struct TimedSimpleFX
        {
            public GameObject go;
            public Material mat;
            public float elapsed;
            public float duration;
            public float startScale;
            public float endScale;
        }
        private readonly List<TimedSimpleFX> _timedFx = new List<TimedSimpleFX>(8);

        // Camera & Map-Wide Atmospheric Feel
        private float _camShakeTime;
        private float _camShakeMaxDur = 0.35f;
        private float _camShakeMag;
        private float _ultFovBoost;
        private float _ultDuskPulseAlpha;
        private int _ultLastChalkBeat;

        // --- MAP-WIDE TWILIGHT SKY-DARKENING ECLIPSE ("Tagu-Taguan, Maliwanag ang Buwan!") ---
        private bool _eclipseActive;
        private float _eclipseElapsed;
        private float _eclipseFactor;
        private bool _origSkyCaptured;
        private Light _sceneSun;
        private float _origSunIntensity;
        private Color _origSunColor;
        private Color _origAmbSky, _origAmbEq, _origAmbGnd;
        private Color _origFogColor;
        private float _origFogStart, _origFogEnd;
        private Material _origSkyboxAsset;
        private Material _runtimeSkybox;
        private float _origSkyExposure = 1.05f, _origSkyAtmos = 1.10f, _origSkySunSize = 0.045f, _origSkyHaloIntensity = 0.18f;
        private Color _origSkyTint = new Color(0.42f, 0.66f, 0.92f, 1f);
        private Color _origSkyGround = new Color(0.66f, 0.58f, 0.56f, 1f);
        private Color _origBranchSkyTint = Color.white;
        private Color _origBranchFogHorizon = new Color(0.806f, 0.462f, 0.296f, 1f);
        private Color _origBranchFogZenith  = new Color(0.205f, 0.184f, 0.344f, 1f);
        private bool _hasBranchFog;
        private Volume _eclipseVolume;
        private Light _stompPointLight;
        private float _stompLightIntensity;

        private void Awake()
        {
            if (tps == null) tps = GetComponent<BlendYoungstarTPSController>();
            // Enforce full map-wide Ult reach even on already-serialized scene instances!
            if (ultRevealRadius < 65f) ultRevealRadius = 72.0f;
            if (ultRevealDuration < 5.0f) ultRevealDuration = 5.5f;
        }

        private void Start()
        {
            KardingVFXFactory.EnsureLoaded();
            CacheRigAndMaterials();
            BuildPersistentProps();
        }

        private void OnDisable()
        {
            ForceResetAllSkills();
            RestoreAfternoonSkyImmediate();
        }

        private void OnDestroy()
        {
            RestoreAfternoonSkyImmediate();
            if (_beetleMountPivot != null) Destroy(_beetleMountPivot);
            if (_eclipseVolume != null) Destroy(_eclipseVolume.gameObject);
            if (_stompPointLight != null) Destroy(_stompPointLight.gameObject);
            if (_runtimeSkybox != null) Destroy(_runtimeSkybox);
        }

        private void CacheRigAndMaterials()
        {
            _anim = GetComponentInChildren<Animator>(true);
            Transform modelRoot = transform.Find("Model") ?? transform;

            _boneSpine03   = FindBoneDeep(modelRoot, "spine_03");
            _boneNeck      = FindBoneDeep(modelRoot, "neck_01");
            _boneClavicleL = FindBoneDeep(modelRoot, "clavicle_l");
            _boneUpperArmL = FindBoneDeep(modelRoot, "upperarm_l");
            _boneUpperArmR = FindBoneDeep(modelRoot, "upperarm_r");
            _boneHandL     = FindBoneDeep(modelRoot, "hand_l");
            _boneHandR     = FindBoneDeep(modelRoot, "hand_r");
            _boneIndex3R   = FindBoneDeep(modelRoot, "index_03_r");
            _boneThumb3R   = FindBoneDeep(modelRoot, "thumb_03_r");
            _boneHead      = FindBoneDeep(modelRoot, "head");

            _kardingRenderers.Clear();
            _origMaterials.Clear();
            _stealthMaterials.Clear();

            foreach (var r in modelRoot.GetComponentsInChildren<Renderer>(true))
            {
                if (r == null) continue;
                if (r.name.Contains("Salagubang") || r.name.Contains("KareteSpool") || r.name.Contains("FX_")) continue;

                if (r is SkinnedMeshRenderer smr && smr.sharedMesh != null && smr.sharedMesh.blendShapeCount > 0 && _kardingBodySmr == null)
                {
                    _kardingBodySmr = smr;
                    _idxBlinkL = smr.sharedMesh.GetBlendShapeIndex("eyeBlinkLeft");
                    _idxBlinkR = smr.sharedMesh.GetBlendShapeIndex("eyeBlinkRight");
                }

                var origs = r.sharedMaterials;
                var stealths = new Material[origs.Length];
                for (int i = 0; i < origs.Length; i++)
                {
                    Texture tex = null;
                    if (origs[i] != null)
                    {
                        if (origs[i].HasProperty("_BaseMap")) tex = origs[i].GetTexture("_BaseMap");
                        else if (origs[i].HasProperty("_MainTex")) tex = origs[i].GetTexture("_MainTex");
                    }
                    stealths[i] = KardingVFXFactory.CreateStealthCamoMat(tex);
                }
                _kardingRenderers.Add(r);
                _origMaterials.Add(origs);
                _stealthMaterials.Add(stealths);
            }
        }

        private void BuildPersistentProps()
        {
            // 1. Live Glossy Black Salagubang Pet wrapped in a self-calibrating MountPivot (+Z forward, +Y up, feet at Y=0!)
            _beetleMountPivot = new GameObject("Salagubang_MountPivot");
            _beetleGo = KardingVFXFactory.SpawnRiggedSalagubang(_beetleMountPivot.transform);
            _beetleGo.transform.localPosition = new Vector3(0f, 0.011f, 0f); // Seats all 6 leg tips flush at pivot Y = 0!
            _beetleGo.transform.localRotation = Quaternion.identity;
            _beetleGo.transform.localScale = Vector3.one;
            _beetleAnim = _beetleGo.GetComponentInChildren<Animator>(true);

            _bBoneRoot     = FindBoneDeep(_beetleGo.transform, "root") ?? _beetleGo.transform;
            _bBoneBody     = FindBoneDeep(_beetleGo.transform, "body");
            _bBoneElytronL = FindBoneDeep(_beetleGo.transform, "elytron_l");
            _bBoneElytronR = FindBoneDeep(_beetleGo.transform, "elytron_r");
            _bBoneWingL    = FindBoneDeep(_beetleGo.transform, "wing_l");
            _bBoneWingR    = FindBoneDeep(_beetleGo.transform, "wing_r");
            _bBoneKnot     = FindBoneDeep(_beetleGo.transform, "socket_string_knot");
            _bBoneMuzzle   = FindBoneDeep(_beetleGo.transform, "socket_pollen_muzzle");

            // Auto-verify beetle nose forward axis (+Z in pivot space!) so Blender -Y FBX NEVER mounts backwards!
            if (_bBoneMuzzle != null && _bBoneBody != null)
            {
                Vector3 noseLocal = _beetleMountPivot.transform.InverseTransformPoint(_bBoneMuzzle.position)
                                  - _beetleMountPivot.transform.InverseTransformPoint(_bBoneBody.position);
                noseLocal.y = 0f;
                if (noseLocal.sqrMagnitude > 1e-6f && noseLocal.z < 0f)
                    _beetleGo.transform.localRotation = Quaternion.Euler(0f, 180f, 0f);
            }

            PlayBeetleAnim("ShoulderPerch", 0.0f);

            // Golden-Mint Flight Pollen Trail attached to Salagubang
            var trailGo = new GameObject("FX_Salagubang_PollenTrail");
            trailGo.transform.SetParent(_beetleMountPivot.transform, false);
            _beetlePollenTrail = trailGo.AddComponent<TrailRenderer>();
            _beetlePollenTrail.time = 0.42f;
            _beetlePollenTrail.startWidth = 0.048f;
            _beetlePollenTrail.endWidth = 0.004f;
            _beetlePollenTrail.minVertexDistance = 0.04f;
            _beetlePollenTrail.material = KardingVFXFactory.CreateNaturalMat(
                new Color(0.28f, 0.94f, 0.80f), new Color(1.0f, 0.84f, 0.24f), 2.6f, 0.72f, 3f);
            _beetlePollenTrail.emitting = false;

            // 2. Turned Wooden Karete Spool nestled cleanly inside Karding's left palm (`hand_l`)!
            if (_boneHandL != null)
            {
                var sock = new GameObject("SOCKET_KareteSpool_L");
                sock.transform.SetParent(_boneHandL, false);
                // Calibrated to Blender hand_l palm hollow (Unity axis converted from Blender Y-along-bone!)
                sock.transform.localPosition = new Vector3(0.005f, 0.068f, 0.028f);
                sock.transform.localEulerAngles = new Vector3(0f, 0f, 90f);
                _spoolGo = KardingVFXFactory.SpawnKareteSpool(sock.transform);
                _spoolGo.SetActive(false);
            }

            // 3. Live 20-Node Verlet Cotton Sinulid Rope LineRenderer
            var ropeGo = new GameObject("FX_Karding_SinulidVerletRope");
            _sinulidLine = ropeGo.AddComponent<LineRenderer>();
            _sinulidLine.positionCount = RopeNodes;
            _sinulidLine.useWorldSpace = true;
            _sinulidLine.startWidth = 0.0085f;
            _sinulidLine.endWidth = 0.0065f;
            _sinulidLine.numCapVertices = 4;
            _sinulidLine.numCornerVertices = 3;
            _sinulidMat = new Material(Shader.Find("Universal Render Pipeline/Unlit") ?? Shader.Find("Sprites/Default"));
            if (_sinulidMat.HasProperty("_BaseColor")) _sinulidMat.SetColor("_BaseColor", new Color(0.97f, 0.93f, 0.82f, 1f));
            _sinulidLine.sharedMaterial = _sinulidMat;
            _sinulidLine.enabled = false;

            // 4. Akshan-Style Stealth Proximity Detection Ring (4.5m soft ground circle visible while cloaked)
            _stealthProxMat = KardingVFXFactory.CreateNaturalMat(
                new Color(0.32f, 0.86f, 1.0f), new Color(0.75f, 0.96f, 1.0f), 1.6f, 0.0f, 1f, 3.0f, 0.45f);
            _stealthProxRing = KardingVFXFactory.SpawnGroundDisk("FX_Karding_StealthProxRing", transform, _stealthProxMat);
            _stealthProxRing.transform.localPosition = new Vector3(0f, 0.03f, 0f);
            _stealthProxRing.transform.localScale = new Vector3(4.5f, 1f, 4.5f);
            _stealthProxRing.SetActive(false);

            // 5. Ultimate Powdery Street-Chalk Numerals 3, 2, 1 & Ground Eddy
            _chalk3 = KardingVFXFactory.SpawnChalkNumeral(3, transform);
            _chalk2 = KardingVFXFactory.SpawnChalkNumeral(2, transform);
            _chalk1 = KardingVFXFactory.SpawnChalkNumeral(1, transform);
            _chalk3.SetActive(false);
            _chalk2.SetActive(false);
            _chalk1.SetActive(false);

            _ultGroundEddyMat = KardingVFXFactory.CreateNaturalMat(
                new Color(0.96f, 0.56f, 0.14f), new Color(0.64f, 0.78f, 0.92f), 1.8f, 0.0f, 1f, 4.2f, 0.65f);
            _ultGroundEddy = KardingVFXFactory.SpawnGroundDisk("FX_Karding_UltGroundEddy", transform, _ultGroundEddyMat);
            _ultGroundEddy.transform.localPosition = new Vector3(0f, 0.025f, 0f);
            _ultGroundEddy.SetActive(false);
        }

        // =========================================================================
        // PUBLIC INPUT API (Mirrors NardaSkillController cleanly!)
        // =========================================================================

        public void TriggerSkillSlot(int slot)
        {
            if (slot == 1) HandleSkill1SalagubangPress();
            else if (slot == 2) HandleSkill2HidePress();
            else if (slot == 3) HandleUltimatePress();
        }

        public void FireEquippedSkillPrimary()
        {
            if (_beetlePhase == BeetlePhase.Equipped)
            {
                LaunchSalagubang();
            }
            else if (_beetlePhase == BeetlePhase.Piloting)
            {
                FirePollenDart();
            }
        }

        public void FireEquippedSkillSecondary()
        {
            if (_beetlePhase == BeetlePhase.Equipped)
            {
                CancelSalagubangEquip();
            }
            else if (_beetlePhase == BeetlePhase.Piloting)
            {
                BeginSalagubangRecall();
            }
        }

        public void NotifyShotFired()
        {
            // Shooting Tirador breaks Tagu-Taguan stealth immediately!
            if (_hideActive)
                ExitHidingSpot(playShootReveal: true);
        }

        public void TestClearCooldowns()
        {
            _s1ReadyAt = 0f;
            _s2ReadyAt = 0f;
            _ultReadyAt = 0f;
        }

        private void ForceResetAllSkills()
        {
            EquippedSkill = KardingEquippedSkill.None;
            _beetlePhase = BeetlePhase.Shoulder;
            if (_beetleMountPivot != null) _beetleMountPivot.SetActive(false);
            if (_spoolGo != null) _spoolGo.SetActive(false);
            if (_sinulidLine != null) _sinulidLine.enabled = false;
            if (_beetlePollenTrail != null) _beetlePollenTrail.emitting = false;
            if (_hideActive) ExitHidingSpot(false);
            _ultPhase = UltPhase.None;
            SetEyeBlinks(0f, 0f);
            if (_chalk3 != null) _chalk3.SetActive(false);
            if (_chalk2 != null) _chalk2.SetActive(false);
            if (_chalk1 != null) _chalk1.SetActive(false);
            if (_ultGroundEddy != null) _ultGroundEddy.SetActive(false);
            ActivePromptBanner = "";
        }

        // =========================================================================
        // SKILL 1 [Z]: BEETLE SCOUT (SALAGUBANG)
        // =========================================================================

        private void HandleSkill1SalagubangPress()
        {
            if (IsUltCasting) return;

            if (_beetlePhase == BeetlePhase.Piloting)
            {
                BeginSalagubangRecall();
                return;
            }
            if (_beetlePhase == BeetlePhase.Equipped)
            {
                CancelSalagubangEquip();
                return;
            }
            if (_beetlePhase != BeetlePhase.Shoulder) return;
            if (SalagubangCooldownRemaining > 0.01f) return;

            // Equip Salagubang hovering playfully on its live cotton sinulid string above Karding's right hand + wooden Karete spool in left hand!
            // Syncs BOTH Layer 0 AND Layer 1 so walking, running, strafing, crouching & jumping keep the equip animation 100% live!
            EquippedSkill = KardingEquippedSkill.Salagubang;
            _beetlePhase = BeetlePhase.Equipped;
            _equipOrbitElapsed = 0f;
            if (_spoolGo != null) _spoolGo.SetActive(true);

            // Seed Verlet cotton sinulid tether immediately from spool -> beetle!
            Vector3 spPos = GetSpoolWorldPos();
            Vector3 startB = GetShoulderPerchWorldPos();
            for (int i = 0; i < RopeNodes; i++)
            {
                Vector3 p = Vector3.Lerp(spPos, startB, (float)i / (RopeNodes - 1));
                _ropeCurr[i] = p;
                _ropePrev[i] = p;
            }
            if (_sinulidLine != null) _sinulidLine.enabled = true;
            if (_beetlePollenTrail != null) { _beetlePollenTrail.Clear(); _beetlePollenTrail.emitting = true; }

            PlayBeetleAnim("FlyLoop", 0.08f);
            CrossFadeSkillStateDualLayer("Salagubang_Equip", 0.08f);
            ActivePromptBanner = "SALAGUBANG READY  |  [LMB] LAUNCH  ·  [RMB / Z] CANCEL";
        }

        private void CancelSalagubangEquip()
        {
            EquippedSkill = KardingEquippedSkill.None;
            _beetlePhase = BeetlePhase.Shoulder;
            if (_spoolGo != null) _spoolGo.SetActive(false);
            if (_sinulidLine != null) _sinulidLine.enabled = false;
            if (_beetlePollenTrail != null) _beetlePollenTrail.emitting = false;
            PlayBeetleAnim("ShoulderPerch", 0.12f);
            ReturnToLocomotion();
            ActivePromptBanner = "";
        }

        private void LaunchSalagubang()
        {
            // Launching breaks Tagu-Taguan stealth cleanly!
            if (_hideActive) ExitHidingSpot(false);

            _beetlePhase = BeetlePhase.Launching;
            _beetlePhaseTimer = 0.45f;
            _beetleFlightTimer = salagubangMaxFlightDuration;
            _beetleDartFired = false;
            _preBeetleTpsYaw = tps != null ? tps.CurrentYaw : transform.eulerAngles.y;
            _preBeetleTpsPitch = tps != null ? tps.CurrentPitch : 10f;
            _beetleYaw = _preBeetleTpsYaw;
            _beetlePitch = Mathf.Clamp(_preBeetleTpsPitch * 0.45f, -24f, 24f);
            _beetleBank = 0f;

            Vector3 launchFwd = Quaternion.Euler(0f, _beetleYaw, 0f) * Vector3.forward;
            Vector3 handR = _boneHandR != null ? _boneHandR.position : transform.position + Vector3.up * 0.65f + launchFwd * 0.35f;
            _beetlePos = handR + Vector3.up * 0.14f + launchFwd * 0.18f;
            _beetleVel = launchFwd * 4.8f + Vector3.up * 1.4f;

            // Initialize 20-node Verlet sinulid rope cleanly from spool to beetle!
            Vector3 spoolPos = GetSpoolWorldPos();
            for (int i = 0; i < RopeNodes; i++)
            {
                Vector3 p = Vector3.Lerp(spoolPos, _beetlePos, (float)i / (RopeNodes - 1));
                _ropeCurr[i] = p;
                _ropePrev[i] = p;
            }
            if (_sinulidLine != null) _sinulidLine.enabled = true;
            if (_beetlePollenTrail != null) { _beetlePollenTrail.Clear(); _beetlePollenTrail.emitting = true; }

            // Open-air golden pollen takeoff ring!
            SpawnTimedMistBurst(_beetlePos, new Color(0.28f, 0.94f, 0.78f), new Color(1.0f, 0.84f, 0.24f), 0.12f, 0.65f, 0.42f);

            CrossFadeFullBody("Salagubang_Launch", 0.08f);
            bool mobile = tps != null && tps.IsMobileMode();
            ActivePromptBanner = mobile
                ? "BEETLE POV  |  SWIPE TO TURN · UP/DOWN ALT · [DART!] TAG · [RECALL] EXIT"
                : "BEETLE POV  |  WASD FLY · MOUSE TURN · SPACE/CTRL ALT · [LMB] POLLEN DART · [RMB/Z] RECALL";
        }

        private void FirePollenDart()
        {
            if (_beetleDartFired) return;
            _beetleDartFired = true;

            CrossFadeFullBody("Salagubang_TugDart", 0.05f);
            PlayBeetleAnim("PollenFire", 0.04f, forceRestart: true);

            // Spawn 3 glowing golden signal beads zipping along the live Verlet sinulid rope!
            for (int k = 0; k < 3; k++)
            {
                var bead = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                Destroy(bead.GetComponent<Collider>());
                bead.name = "FX_Salagubang_SignalBead";
                bead.transform.localScale = new Vector3(0.024f, 0.024f, 0.068f);
                var mat = KardingVFXFactory.CreateNaturalMat(new Color(1.0f, 0.68f, 0.12f), new Color(1.0f, 0.94f, 0.48f), 3.6f, 0.95f, 3f);
                KardingVFXFactory.ApplyMaterialAll(bead, mat);
                _signalBeads.Add(new SignalBead { go = bead, u = -k * 0.11f });
            }

            // Fire spiraling golden Pollen Tag Dart forward from Beetle POV!
            Vector3 muzzle = _bBoneMuzzle != null ? _bBoneMuzzle.position : _beetlePos + Quaternion.Euler(_beetlePitch, _beetleYaw, 0f) * Vector3.forward * 0.15f;
            Vector3 dir = Quaternion.Euler(_beetlePitch, _beetleYaw, 0f) * Vector3.forward;

            var dart = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            Destroy(dart.GetComponent<Collider>());
            dart.name = "FX_Salagubang_PollenDart";
            dart.transform.position = muzzle;
            dart.transform.rotation = Quaternion.LookRotation(dir) * Quaternion.Euler(90f, 0f, 0f);
            dart.transform.localScale = new Vector3(0.036f, 0.095f, 0.036f);
            var dMat = KardingVFXFactory.CreateNaturalMat(new Color(1.0f, 0.56f, 0.04f), new Color(1.0f, 0.94f, 0.42f), 4.0f, 0.96f, 3f);
            KardingVFXFactory.ApplyMaterialAll(dart, dMat);

            var tr = dart.AddComponent<TrailRenderer>();
            tr.time = 0.22f;
            tr.startWidth = 0.055f;
            tr.endWidth = 0.005f;
            tr.material = dMat;

            _activeDarts.Add(new ActiveDart { go = dart, vel = dir * 32.0f, life = 1.6f });

            // Recoil kick on beetle!
            _beetleVel -= dir * 2.4f;
            _camShakeTime = 0.16f;
            _camShakeMag = 0.04f;
        }

        private void BeginSalagubangRecall()
        {
            if (_beetlePhase == BeetlePhase.Recalling) return;
            _beetlePhase = BeetlePhase.Recalling;
            _beetlePhaseTimer = 0.95f;
            CrossFadeFullBody("Salagubang_Recall", 0.08f);
            ActivePromptBanner = "REELING IN SALAGUBANG...";
        }

        private void FinishSalagubangRecall()
        {
            _beetlePhase = BeetlePhase.Shoulder;
            EquippedSkill = KardingEquippedSkill.None;
            _s1ReadyAt = Time.time + salagubangCooldown;
            if (tps != null) tps.SyncCameraAngles(_preBeetleTpsYaw, _preBeetleTpsPitch);
            if (_spoolGo != null) _spoolGo.SetActive(false);
            if (_sinulidLine != null) _sinulidLine.enabled = false;
            if (_beetlePollenTrail != null) _beetlePollenTrail.emitting = false;
            PlayBeetleAnim("ShoulderPerch", 0.12f);
            ReturnToLocomotion();
            ActivePromptBanner = "";
        }

        // =========================================================================
        // SKILL 2 [C]: HIDING SPOT (TAGU-TAGUAN — AKSHAN STEALTH W/ RE-CLOAK!)
        // =========================================================================

        private void HandleSkill2HidePress()
        {
            if (IsUltCasting || IsBeetlePiloting) return;

            if (_hideActive)
            {
                ExitHidingSpot(playShootReveal: false);
                return;
            }
            if (HideCooldownRemaining > 0.01f) return;

            if (EquippedSkill == KardingEquippedSkill.Salagubang)
                CancelSalagubangEquip();

            _hideActive = true;
            _hideWrapped = false;
            _hideEndAt = Time.time + hideDuration;
            bool movingNow = tps != null && (tps.CurrentMoveSpeed > 0.25f || !tps.IsGrounded);
            if (movingNow)
            {
                _stillTimer = 0f;
                ActivePromptBanner = $"TAGU-TAGUAN ({hideDuration:F1}s)  |  STOP STILL TO CLOAK  ·  [C] CANCEL";
            }
            else
            {
                _stillTimer = hideRecloakDelay; // Instant initial wrap on press when standing still!
                TryEnterCapeWrap();
            }
        }

        private void TryEnterCapeWrap()
        {
            if (_hideWrapped) return;
            _hideWrapped = true;

            float spd = tps != null ? tps.CurrentMoveSpeed : 0f;
            bool crouching = tps != null && tps.IsCrouching;
            bool grounded = tps == null || tps.IsGrounded;

            if (!grounded) CrossFadeFullBody("TaguTaguan_AirLandWrap", 0.08f);
            else if (crouching) CrossFadeFullBody("TaguTaguan_CrouchWrap", 0.08f);
            else if (spd > 2.2f) CrossFadeFullBody("TaguTaguan_RunBrakeWrap", 0.08f);
            else CrossFadeFullBody("TaguTaguan_Wrap", 0.08f);

            if (_stealthProxRing != null) _stealthProxRing.SetActive(true);
        }

        private void ExitHidingSpot(bool playShootReveal)
        {
            if (!_hideActive) return;
            _hideActive = false;
            _hideWrapped = false;
            _stillTimer = 0f;
            _s2ReadyAt = Time.time + hideCooldown;
            SetCloakAmount(0f);
            if (_stealthProxRing != null) _stealthProxRing.SetActive(false);

            if (playShootReveal)
                CrossFadeFullBody("TaguTaguan_RevealShoot", 0.06f);
            else
                ReturnToLocomotion();

            if (!IsBeetlePiloting && !IsUltCasting) ActivePromptBanner = "";
        }

        private void SetCloakAmount(float factor)
        {
            _cloakFactor = Mathf.Clamp01(factor);
            bool wantStealth = _cloakFactor > 0.015f;
            if (wantStealth != _usingStealthMats)
            {
                _usingStealthMats = wantStealth;
                for (int i = 0; i < _kardingRenderers.Count; i++)
                {
                    if (_kardingRenderers[i] != null)
                        _kardingRenderers[i].sharedMaterials = wantStealth ? _stealthMaterials[i] : _origMaterials[i];
                }
            }
            if (wantStealth)
            {
                for (int i = 0; i < _stealthMaterials.Count; i++)
                {
                    var mats = _stealthMaterials[i];
                    for (int m = 0; m < mats.Length; m++)
                        if (mats[m] != null) mats[m].SetFloat("_CloakFactor", _cloakFactor);
                }
            }
            if (_stealthProxMat != null)
                _stealthProxMat.SetFloat("_Alpha", _cloakFactor * 0.42f);
        }

        // =========================================================================
        // ULTIMATE [X]: SEEKER'S COUNT (TAGU-TAGUAN — INSTANT CAST!)
        // =========================================================================

        private void HandleUltimatePress()
        {
            if (IsUltCasting || IsBeetlePiloting) return;
            if (UltCooldownRemaining > 0.01f) return;

            if (EquippedSkill == KardingEquippedSkill.Salagubang)
                CancelSalagubangEquip();
            if (_hideActive)
                ExitHidingSpot(false);

            _ultPhase = UltPhase.Counting;
            _ultTimer = 0f;
            _ultStompFired = false;
            _ultLastChalkBeat = 0;
            _ultBaseOrigin = transform.position;
            _ultReadyAt = Time.time + ultCooldown;

            // Begin Map-Wide Twilight Sky Eclipse so golden recon waves & reveals blaze against dark night sky!
            BeginTwilightSkyEclipse();

            // Clean, subtle countdown — zero ground eddy or extra VFX before the Hero Stomp!
            if (_ultGroundEddy != null) _ultGroundEddy.SetActive(false);

            // Play 118-frame Blender CountAndStomp clip at 1.85x gameplay speed (~2.12s total, F100 stomp @ 1.80s!)
            CrossFadeFullBody("Ult_SeekersCount_CountAndStomp", 0.08f, speed: 1.85f);
            ActivePromptBanner = "TAGU-TAGUAN!  3... 2... 1...";
        }

        private void TriggerHeroStompAndPulses()
        {
            _ultStompFired = true;
            _ultPhase = UltPhase.StompLock;
            _ultBaseOrigin = transform.position;
            SetEyeBlinks(0f, 0f);
            if (_chalk3 != null) _chalk3.SetActive(false);
            if (_chalk2 != null) _chalk2.SetActive(false);
            if (_chalk1 != null) _chalk1.SetActive(false);

            // 1. Explosive Uncompressed Hero Stomp Physical Burst (18 tall billowing concrete dust clouds + 28 gravel pebbles + 10 sweeping wind arcs + ground shock!)
            SpawnHeroStompPhysicalBurst(_ultBaseOrigin + transform.forward * 0.20f);

            // 2. Heavy Map-Wide Camera Shockwave + Dusk Horizon Atmospheric Pulse + Refined Streetlamp-Gold Stomp Light!
            _camShakeTime = 0.48f;
            _camShakeMaxDur = 0.48f;
            _camShakeMag = 0.19f;
            _ultFovBoost = 10.5f;
            _ultDuskPulseAlpha = 0.85f;
            TriggerStompPointLight(_ultBaseOrigin + Vector3.up * 0.9f, 18f);

            // 3. Queue 3 Massive Map-Wide Atmospheric Dusk-Mist Recon Pulses sweeping 72m across the entire BLEND barangay!
            for (int k = 0; k < 3; k++)
            {
                _activePulses.Add(new ActivePulseWave
                {
                    origin = _ultBaseOrigin,
                    delay = k * 1.35f,
                    elapsed = 0f,
                    started = false,
                    waveIndex = k
                });
            }

            ActivePromptBanner = "HULI KA!!  SEEKER'S COUNT SWEEPING ACROSS THE BARANGAY!";
        }

        private void SpawnHeroStompPhysicalBurst(Vector3 origin)
        {
            var burst = new StompBurstFX();
            burst.root = new GameObject("FX_Karding_HeroStompBurst");
            burst.root.transform.position = origin;

            // Option A ("Maliwanag ang Buwan"):
            // 18 Dust Plumes: Midnight-slate body (#1B2338) + cool moon-silver rim (#8FB2DB) + warm streetlamp-gold base bounce (#E8A654)
            burst.dustMat = KardingVFXFactory.CreateNaturalMat(
                new Color(0.106f, 0.137f, 0.220f),
                new Color(0.561f, 0.698f, 0.859f),
                1.28f, 0.0f, 0f, 2.2f, 0.42f,
                warmCol: new Color(0.910f, 0.651f, 0.329f));

            // 10 Sweeping Wind-Gust Arcs: Pale moon-silver & frost-periwinkle wisps (#6394CE -> #DCEBFF) w/ whisper-thin gold core (#FFC96B)
            burst.windMat = KardingVFXFactory.CreateNaturalMat(
                new Color(0.388f, 0.580f, 0.808f),
                new Color(0.863f, 0.922f, 1.000f),
                1.55f, 0.0f, 3f, 1.9f, 0.95f,
                warmCol: new Color(1.000f, 0.788f, 0.420f));

            // 22m Ground Shockwave Ring: Deep moonlit indigo mist wake (#213863 -> #7DA6D8) led by crisp warm honey-gold frontier (#FFBE55)
            burst.shockRingMat = KardingVFXFactory.CreateNaturalMat(
                new Color(0.129f, 0.220f, 0.388f),
                new Color(0.490f, 0.651f, 0.847f),
                1.65f, 0.0f, 1f, 1.8f, 0.85f,
                warmCol: new Color(1.000f, 0.745f, 0.333f));
            burst.shockRingGo = KardingVFXFactory.SpawnGroundDisk("FX_Karding_StompShockRing", burst.root.transform, burst.shockRingMat);
            burst.shockRingGo.transform.localPosition = new Vector3(0f, 0.05f, 0f);
            var pebMat = KardingVFXFactory.CreatePebbleMat();

            // 18 Towering Billowing Night Dust Plumes (3.6-7.2m spread, 1.25-2.65m tall!)
            for (int i = 0; i < 18; i++)
            {
                var go = KardingVFXFactory.SpawnDustCloud(burst.root.transform, burst.dustMat);
                float ang = (2f * Mathf.PI * i) / 18f + Random.Range(-0.14f, 0.14f);
                Vector3 dir = new Vector3(Mathf.Cos(ang), 0f, Mathf.Sin(ang));
                burst.dusts.Add((go.transform, dir, Random.Range(3.6f, 7.2f), Random.Range(1.25f, 2.65f), Random.Range(3.1f, 5.1f), Random.Range(0f, 0.08f)));
            }

            // 28 Higher-Arcing Wet-Asphalt Gravel Chunks catching crisp silver moon-glints!
            for (int i = 0; i < 28; i++)
            {
                var go = KardingVFXFactory.SpawnPebble(burst.root.transform, pebMat);
                float ang = Random.Range(0f, Mathf.PI * 2f);
                burst.pebbles.Add((go.transform, origin, ang, Random.Range(2.0f, 5.4f), Random.Range(2.6f, 5.1f),
                    new Vector3(Random.Range(-360f, 360f), Random.Range(-360f, 360f), Random.Range(-360f, 360f)), Random.Range(1.45f, 2.55f)));
            }

            // 10 Tall Upright Sweeping Wind-Gust Arcs (7.5-13.5m wide, up to 3.2m tall!)
            for (int i = 0; i < 10; i++)
            {
                var go = KardingVFXFactory.SpawnSweepingWindArc(burst.root.transform, burst.windMat);
                burst.winds.Add((go.transform, (360f * i) / 10f + Random.Range(-12f, 12f), 0.14f + (i % 4) * 0.40f, Random.Range(7.5f, 13.5f), Random.Range(1.7f, 3.2f), i));
            }

            _stompBursts.Add(burst);
        }

        // =========================================================================
        // MAIN UPDATE & LATE UPDATE LOOPS
        // =========================================================================

        private void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0f) return;

            UpdateSalagubang(dt);
            UpdateHidingSpot(dt);
            UpdateUltimate(dt);
            UpdateTwilightSkyEclipse(dt);
            UpdateActiveDartsAndSignals(dt);
            UpdateActivePulsesAndBursts(dt);
            UpdateTimedFx(dt);

            if (_camShakeTime > 0f) _camShakeTime = Mathf.Max(0f, _camShakeTime - dt);
            if (Mathf.Abs(_ultFovBoost) > 0.01f)
            {
                float targetFov = _ultPhase == UltPhase.Counting ? -4.5f : 0f;
                _ultFovBoost = Mathf.Lerp(_ultFovBoost, targetFov, 1f - Mathf.Exp(-(_ultPhase == UltPhase.Counting ? 3.5f : 4.2f) * dt));
            }
            else if (_ultPhase == UltPhase.Counting)
            {
                _ultFovBoost = Mathf.Lerp(_ultFovBoost, -4.5f, 1f - Mathf.Exp(-3.5f * dt));
            }
            if (_ultDuskPulseAlpha > 0.005f)
                _ultDuskPulseAlpha = Mathf.MoveTowards(_ultDuskPulseAlpha, 0f, dt * 1.35f);
        }

        private void LateUpdate()
        {
            // Keep Salagubang & Sinulid synced cleanly AFTER Animator updates Karding's bones!
            UpdateSalagubangBoneAttachment();
            UpdateVerletRopeVisual();
        }

        private Vector2 ReadBeetleLookInput()
        {
            Vector2 look = Vector2.zero;
            bool mobileActive = tps != null && tps.mobileControls != null && tps.mobileControls.IsActive;
            if (mobileActive)
            {
                // Mobile LookDelta is ALREADY scaled to full degrees (matching BlendYoungstarTPSController 1:1)!
                look += tps.mobileControls.LookDelta;
            }
            else
            {
                float sens = tps != null ? tps.mouseSensitivity : 0.16f;
                bool locked = Cursor.lockState == CursorLockMode.Locked;
#if ENABLE_INPUT_SYSTEM
                var mouse = Mouse.current;
                if (mouse != null && (locked || mouse.rightButton.isPressed))
                {
                    Vector2 d = mouse.delta.ReadValue();
                    look += new Vector2(d.x * sens, d.y * sens);
                }
#endif
#if ENABLE_LEGACY_INPUT_MANAGER
                if (look.sqrMagnitude < 1e-6f && locked)
                {
                    look += new Vector2(Input.GetAxis("Mouse X") * 12f * sens, Input.GetAxis("Mouse Y") * 12f * sens);
                }
#endif
            }
            return look;
        }

        private void UpdateSalagubang(float dt)
        {
            if (_beetlePhase == BeetlePhase.Launching)
            {
                Vector2 launchLook = ReadBeetleLookInput();
                _beetleYaw += launchLook.x;
                _beetlePitch = Mathf.Clamp(_beetlePitch - launchLook.y, -48f, 48f);

                _beetlePhaseTimer -= dt;
                _beetlePos += _beetleVel * dt;
                Vector3 yawFwd = Quaternion.Euler(0f, _beetleYaw, 0f) * Vector3.forward;
                _beetleVel = Vector3.Lerp(_beetleVel, yawFwd * 2.5f + Vector3.up * 0.35f, dt * 4.5f);
                if (_beetlePhaseTimer <= 0f)
                {
                    _beetlePhase = BeetlePhase.Piloting;
                    CrossFadeFullBody("Salagubang_PilotLoop", 0.10f);
                }
            }
            else if (_beetlePhase == BeetlePhase.Piloting)
            {
                _beetleFlightTimer -= dt;
                if (_beetleFlightTimer <= 0f)
                {
                    BeginSalagubangRecall();
                    return;
                }

                // Read mouse/touch look + WASD/joystick + Space/Ctrl / Mobile JumpHeld/CrouchHeld altitude!
                Vector2 move = Vector2.zero;
                Vector2 look = ReadBeetleLookInput();
                float vert = 0f;

                #if ENABLE_INPUT_SYSTEM
                var kb = Keyboard.current;
                if (kb != null)
                {
                    if (kb.wKey.isPressed || kb.upArrowKey.isPressed) move.y += 1f;
                    if (kb.sKey.isPressed || kb.downArrowKey.isPressed) move.y -= 1f;
                    if (kb.dKey.isPressed || kb.rightArrowKey.isPressed) move.x += 1f;
                    if (kb.aKey.isPressed || kb.leftArrowKey.isPressed) move.x -= 1f;
                    if (kb.spaceKey.isPressed) vert += 1f;
                    if (kb.leftCtrlKey.isPressed || kb.cKey.isPressed) vert -= 1f;
                }
                #endif
                #if ENABLE_LEGACY_INPUT_MANAGER
                if (move.sqrMagnitude < 1e-4f)
                    move = new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical"));
                if (Input.GetKey(KeyCode.Space)) vert += 1f;
                if (Input.GetKey(KeyCode.LeftControl) || Input.GetKey(KeyCode.C)) vert -= 1f;
                #endif

                if (tps != null && tps.mobileControls != null && tps.mobileControls.IsActive)
                {
                    move += tps.mobileControls.MoveInput;
                    if (tps.mobileControls.JumpHeld) vert += 1f;
                    if (tps.mobileControls.CrouchHeld) vert -= 1f;
                }
                vert = Mathf.Clamp(vert, -1f, 1f);

                _beetleYaw += look.x;
                _beetlePitch = Mathf.Clamp(_beetlePitch - look.y, -48f, 48f);

                Quaternion yawRot = Quaternion.Euler(0f, _beetleYaw, 0f);
                Vector3 wishDir = (yawRot * new Vector3(move.x, 0f, move.y));
                if (wishDir.sqrMagnitude > 1f) wishDir.Normalize();
                Vector3 targetVel = wishDir * salagubangFlightSpeed + Vector3.up * (vert * 4.6f);

                // Heavy organic June-beetle air inertia + subtle natural hover bob!
                _beetleVel = Vector3.Lerp(_beetleVel, targetVel, 1f - Mathf.Exp(-6.5f * dt));
                _beetleBank = Mathf.Lerp(_beetleBank, -move.x * 38f, 1f - Mathf.Exp(-8.0f * dt));

                Vector3 nextPos = _beetlePos + _beetleVel * dt;
                // Keep above ground & collide cleanly against solid barangay walls!
                Vector3 seg = nextPos - _beetlePos;
                if (seg.magnitude > 0.001f && Physics.SphereCast(_beetlePos, 0.14f, seg.normalized, out RaycastHit hit, seg.magnitude + 0.05f, environmentMask))
                {
                    nextPos = _beetlePos + Vector3.ProjectOnPlane(seg, hit.normal);
                    _beetleVel = Vector3.ProjectOnPlane(_beetleVel, hit.normal);
                }
                if (Physics.Raycast(nextPos + Vector3.up * 0.5f, Vector3.down, out RaycastHit gHit, 2.0f, environmentMask))
                    nextPos.y = Mathf.Max(nextPos.y, gHit.point.y + 0.35f);
                else
                    nextPos.y = Mathf.Max(nextPos.y, transform.position.y + 0.35f);

                // Elastic Short-Range Sinulid String Leash!
                Vector3 spoolPos = GetSpoolWorldPos();
                Vector3 fromSpool = nextPos - spoolPos;
                if (fromSpool.magnitude > salagubangMaxRopeLength)
                {
                    nextPos = spoolPos + fromSpool.normalized * salagubangMaxRopeLength;
                    _beetleVel = Vector3.Lerp(_beetleVel, -fromSpool.normalized * 1.6f, dt * 8f);
                }
                _beetlePos = nextPos;
                _spoolSpinDeg += Mathf.Clamp(_beetleVel.magnitude * 65f, 12f, 260f) * dt;
            }
            else if (_beetlePhase == BeetlePhase.Recalling)
            {
                _beetlePhaseTimer -= dt;
                Vector3 shoulderPos = GetShoulderPerchWorldPos();
                _beetlePos = Vector3.Lerp(_beetlePos, shoulderPos, 1f - Mathf.Exp(-8.5f * dt));
                _spoolSpinDeg -= 480f * dt;
                if (_beetlePhaseTimer <= 0f || Vector3.Distance(_beetlePos, shoulderPos) < 0.18f)
                    FinishSalagubangRecall();
            }
        }

        private void UpdateSalagubangBoneAttachment()
        {
            if (_beetleMountPivot == null) return;
            float t = Time.time;

            if (_beetlePhase == BeetlePhase.Shoulder)
            {
                bool ready = SalagubangCooldownRemaining <= 0.01f;
                _beetleMountPivot.SetActive(ready && !_hideActive);
                if (!_beetleMountPivot.activeSelf) return;

                GetShoulderPerchPose(out Vector3 perchPos, out Quaternion perchRot);
                _beetleMountPivot.transform.position = perchPos;
                _beetleMountPivot.transform.rotation = perchRot;
                _beetleMountPivot.transform.localScale = Vector3.one * 0.55f;
                PlayBeetleAnim("ShoulderPerch", 0.10f);
            }
            else if (_beetlePhase == BeetlePhase.Equipped)
            {
                // 1:1 Blender EquipHoldLoop (F056..F089): Salagubang lifts off shoulder & playfully orbits above Karding's moving right hand on the live cotton sinulid tether!
                _beetleMountPivot.SetActive(true);
                _equipOrbitElapsed += Time.deltaTime;
                float blend = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(_equipOrbitElapsed / 0.34f));

                Vector3 orbitCenter = _boneHandR != null
                    ? _boneHandR.position + transform.up * 0.18f + transform.forward * 0.08f
                    : transform.position + transform.up * 0.72f + transform.forward * 0.42f;
                float ang = _equipOrbitElapsed * 3.1f;
                float rx = 0.13f;
                float rz = 0.10f;
                Vector3 localOff = transform.right * (Mathf.Cos(ang) * rx)
                                 + transform.forward * (Mathf.Sin(ang) * rz)
                                 + transform.up * (Mathf.Sin(ang * 2f) * 0.028f);
                Vector3 orbitPos = orbitCenter + localOff;
                Vector3 shoulderPos = GetShoulderPerchWorldPos();
                _beetlePos = Vector3.Lerp(shoulderPos, orbitPos, blend);

                // Face forward-tangent along playful orbit with organic June-beetle helicopter pitch-up & bank!
                Vector3 tangent = (-transform.right * Mathf.Sin(ang) * rx + transform.forward * Mathf.Cos(ang) * rz);
                Vector3 lookDir = Vector3.Lerp(transform.forward, tangent.sqrMagnitude > 1e-5f ? tangent.normalized : transform.forward, 0.55f).normalized;
                Quaternion orbitRot = Quaternion.LookRotation(lookDir, Vector3.up) * Quaternion.Euler(-24f, 0f, -14f);

                _beetleMountPivot.transform.position = _beetlePos;
                _beetleMountPivot.transform.rotation = orbitRot;
                _beetleMountPivot.transform.localScale = Vector3.one * Mathf.Lerp(0.55f, 0.72f, blend);
                _spoolSpinDeg += 85f * Time.deltaTime;
                PlayBeetleAnim("FlyLoop", 0.08f);
            }
            else
            {
                _beetleMountPivot.SetActive(true);
                // Authentic heavy nose-up June-beetle helicopter posture (~22 deg nose-up + centripetal bank!)
                float hoverBob = Mathf.Sin(t * 9.5f) * 0.025f;
                _beetleMountPivot.transform.position = _beetlePos + Vector3.up * hoverBob;
                _beetleMountPivot.transform.rotation = Quaternion.Euler(_beetlePitch - 22f, _beetleYaw, _beetleBank);
                _beetleMountPivot.transform.localScale = Vector3.one * 0.88f;
                if (_lastBeetleAnimState != "PollenFire")
                    PlayBeetleAnim("FlyLoop", 0.08f);
            }

            if (_spoolGo != null && _spoolGo.activeSelf)
                _spoolGo.transform.localRotation = Quaternion.Euler(0f, 0f, _spoolSpinDeg);
        }

        private void PlayBeetleAnim(string stateName, float fade, bool forceRestart = false)
        {
            if (_beetleAnim == null || !_beetleAnim.isActiveAndEnabled || _beetleAnim.runtimeAnimatorController == null) return;
            if (!forceRestart && _lastBeetleAnimState == stateName) return;
            int hash = Animator.StringToHash(stateName);
            if (_beetleAnim.HasState(0, hash))
            {
                _lastBeetleAnimState = stateName;
                if (fade <= 0.001f) _beetleAnim.Play(hash, 0, 0f);
                else _beetleAnim.CrossFadeInFixedTime(hash, fade, 0);
            }
        }

        private void UpdateVerletRopeVisual()
        {
            if (_sinulidLine == null || !_sinulidLine.enabled) return;

            Vector3 pSpool = GetSpoolWorldPos();
            Vector3 pPinch = GetRightPinchWorldPos();
            Vector3 pKnot = _bBoneKnot != null ? _bBoneKnot.position : _beetlePos - Vector3.up * 0.04f;

            float totalDist = Vector3.Distance(pSpool, pKnot);
            float segLen = Mathf.Max(0.05f, (totalDist * 1.045f) / (RopeNodes - 1));
            float dt = Mathf.Min(Time.deltaTime, 0.033f);
            Vector3 grav = new Vector3(0f, -9.81f, 0f) * (dt * dt);

            for (int i = 1; i < RopeNodes - 1; i++)
            {
                Vector3 vel = (_ropeCurr[i] - _ropePrev[i]) * 0.96f;
                _ropePrev[i] = _ropeCurr[i];
                _ropeCurr[i] += vel + grav;
            }

            bool guidePinch = _beetlePhase == BeetlePhase.Equipped || _beetlePhase == BeetlePhase.Piloting || _beetlePhase == BeetlePhase.Recalling;
            for (int it = 0; it < 10; it++)
            {
                _ropeCurr[0] = pSpool;
                _ropeCurr[RopeNodes - 1] = pKnot;
                if (guidePinch) _ropeCurr[1] = pPinch;

                for (int i = 0; i < RopeNodes - 1; i++)
                {
                    Vector3 d = _ropeCurr[i + 1] - _ropeCurr[i];
                    float len = d.magnitude;
                    if (len < 0.0001f) continue;
                    float diff = (len - segLen) / len;
                    if (i == 0 || (guidePinch && i == 1))
                        _ropeCurr[i + 1] -= d * diff;
                    else if (i == RopeNodes - 2)
                        _ropeCurr[i] += d * diff;
                    else
                    {
                        _ropeCurr[i] += d * (diff * 0.5f);
                        _ropeCurr[i + 1] -= d * (diff * 0.5f);
                    }
                }
            }

            // Wall-wrap collision push so the cotton sinulid bends around real barangay corners!
            for (int i = 2; i < RopeNodes - 1; i++)
            {
                if (Physics.Linecast(_ropeCurr[i - 1], _ropeCurr[i], out RaycastHit wHit, environmentMask))
                    _ropeCurr[i] = wHit.point + wHit.normal * 0.05f;
                _ropeCurr[i].y = Mathf.Max(_ropeCurr[i].y, transform.position.y + 0.04f);
            }
            _ropeCurr[0] = pSpool;
            if (guidePinch) _ropeCurr[1] = pPinch;
            _ropeCurr[RopeNodes - 1] = pKnot;

            _sinulidLine.SetPositions(_ropeCurr);
        }

        private void UpdateHidingSpot(float dt)
        {
            if (!_hideActive)
            {
                if (_cloakFactor > 0.001f) SetCloakAmount(Mathf.MoveTowards(_cloakFactor, 0f, dt * 5f));
                return;
            }

            if (Time.time >= _hideEndAt)
            {
                ExitHidingSpot(false);
                return;
            }

            float horizSpd = tps != null ? tps.CurrentMoveSpeed : 0f;
            bool moving = horizSpd > 0.25f || (tps != null && !tps.IsGrounded);

            if (moving)
            {
                // Moving reveals Karding smoothly, keeping Hiding Spot active so stopping will RE-CLOAK!
                _stillTimer = 0f;
                if (_hideWrapped)
                {
                    _hideWrapped = false;
                    ReturnToLocomotion();
                }
                SetCloakAmount(Mathf.MoveTowards(_cloakFactor, 0f, dt * 4.8f));
                ActivePromptBanner = $"TAGU-TAGUAN ({HideRemaining:F1}s)  |  STOP STILL TO RE-CLOAK  ·  [C] CANCEL";
            }
            else
            {
                // Standing still -> auto-wrap floral cape & smoothly enter Akshan stealth!
                _stillTimer += dt;
                if (!_hideWrapped && _stillTimer >= 0.14f)
                    TryEnterCapeWrap();

                if (_stillTimer >= hideRecloakDelay)
                {
                    SetCloakAmount(Mathf.MoveTowards(_cloakFactor, 1f, dt * 3.2f));
                    ActivePromptBanner = $"HIDDEN IN CAPE ({HideRemaining:F1}s)  |  MOVE TO REVEAL · SHOOT TO AMBUSH";
                }
                else
                {
                    ActivePromptBanner = $"WRAPPING CAPE... ({HideRemaining:F1}s)";
                }
            }
        }

        private void UpdateUltimate(float dt)
        {
            if (_ultPhase == UltPhase.None) return;

            _ultTimer += dt;
            // Animation runs at 1.85x speed: F001..F100 = 1.80s, F100..F118 = 0.32s!
            const float stompTime = 1.80f;
            const float endLockTime = 2.15f;

            if (_ultPhase == UltPhase.Counting)
            {
                // Drive real Blender eyeBlinkLeft / eyeBlinkRight blendshapes (eyes shut on 3 & 2 -> right eye cheeky peek on 1!)
                if (_ultTimer < 0.32f)
                {
                    float u = _ultTimer / 0.32f;
                    SetEyeBlinks(u, u);
                }
                else if (_ultTimer < 1.38f)
                {
                    SetEyeBlinks(1f, 1f);
                }
                else if (_ultTimer < 1.72f)
                {
                    // CHEEKY ONE-EYED PEEK RIGHT BEFORE STOMP!
                    float peek = Mathf.Clamp01((_ultTimer - 1.38f) / 0.08f);
                    SetEyeBlinks(1f, 1f - peek);
                }
                else
                {
                    SetEyeBlinks(0f, 0f);
                }

                // Subtle, slender powdery chalk numerals (zero extra VFX during countdown — clean tension before stomp!)
                UpdateChalkBeat(_chalk3, _ultTimer, 0.36f, 0.82f, new Vector3(-0.28f, 1.18f, 0.10f), 3);
                UpdateChalkBeat(_chalk2, _ultTimer, 0.84f, 1.24f, new Vector3( 0.28f, 1.21f, 0.10f), 2);
                UpdateChalkBeat(_chalk1, _ultTimer, 1.26f, 1.72f, new Vector3( 0.00f, 1.26f, 0.12f), 1);

                if (_ultTimer >= stompTime && !_ultStompFired)
                    TriggerHeroStompAndPulses();
            }
            else if (_ultPhase == UltPhase.StompLock)
            {
                if (_ultTimer >= endLockTime)
                {
                    _ultPhase = UltPhase.None;
                    if (_ultGroundEddy != null) _ultGroundEddy.SetActive(false);
                    ReturnToLocomotion();
                    ActivePromptBanner = "";
                }
            }
        }

        private void UpdateChalkBeat(GameObject go, float t, float t0, float t1, Vector3 localPos, int beatNum)
        {
            if (go == null) return;
            bool vis = t >= t0 && t <= t1;
            go.SetActive(vis);
            if (!vis) return;
            _ultLastChalkBeat = beatNum;

            float age = t - t0;
            float dur = Mathf.Max(0.1f, t1 - t0);
            float u = Mathf.Clamp01(age / dur);
            float fadeIn = Mathf.Clamp01(age / 0.09f);
            float fadeOut = 1f - Mathf.Clamp01((t - (t1 - 0.12f)) / 0.12f);
            float alpha = fadeIn * fadeOut * 0.78f;

            // Slender, thin chalk stroke (never chunky!) drifting gently upward ~4cm
            float sc = Mathf.Lerp(0.76f, 0.90f, fadeIn);
            go.transform.localPosition = localPos + Vector3.up * (u * 0.045f);
            Camera cam = Camera.main;
            if (cam != null)
            {
                Vector3 toCam = cam.transform.position - go.transform.position;
                toCam.y = 0f;
                if (toCam.sqrMagnitude > 0.001f)
                    go.transform.rotation = Quaternion.LookRotation(-toCam.normalized, Vector3.up);
            }
            go.transform.localScale = new Vector3(sc, sc, sc * 0.24f);

            var rend = go.GetComponentInChildren<Renderer>();
            if (rend != null && rend.sharedMaterial != null && rend.sharedMaterial.HasProperty("_Alpha"))
                rend.sharedMaterial.SetFloat("_Alpha", alpha);
        }

        private void SetEyeBlinks(float left01, float right01)
        {
            if (_kardingBodySmr == null) return;
            if (_idxBlinkL >= 0) _kardingBodySmr.SetBlendShapeWeight(_idxBlinkL, Mathf.Clamp01(left01) * 100f);
            if (_idxBlinkR >= 0) _kardingBodySmr.SetBlendShapeWeight(_idxBlinkR, Mathf.Clamp01(right01) * 100f);
        }

        private void UpdateActiveDartsAndSignals(float dt)
        {
            // Animate signal beads racing along live Verlet rope!
            for (int i = _signalBeads.Count - 1; i >= 0; i--)
            {
                var sb = _signalBeads[i];
                sb.u += dt * 3.8f;
                if (sb.u > 1.0f || !_sinulidLine.enabled)
                {
                    if (sb.go != null) Destroy(sb.go);
                    _signalBeads.RemoveAt(i);
                    continue;
                }
                if (sb.u >= 0f && sb.go != null)
                {
                    float fIdx = sb.u * (RopeNodes - 1);
                    int i0 = Mathf.Clamp(Mathf.FloorToInt(fIdx), 0, RopeNodes - 2);
                    float frac = fIdx - i0;
                    Vector3 p = Vector3.Lerp(_ropeCurr[i0], _ropeCurr[i0 + 1], frac);
                    Vector3 tang = (_ropeCurr[i0 + 1] - _ropeCurr[i0]).normalized;
                    sb.go.transform.position = p;
                    if (tang.sqrMagnitude > 0.001f) sb.go.transform.rotation = Quaternion.LookRotation(tang);
                }
                _signalBeads[i] = sb;
            }

            // Advance fired Pollen Tag Darts & test hits against BlendTargetBot + walls!
            for (int i = _activeDarts.Count - 1; i >= 0; i--)
            {
                var d = _activeDarts[i];
                d.life -= dt;
                if (d.life <= 0f || d.go == null)
                {
                    if (d.go != null) Destroy(d.go);
                    _activeDarts.RemoveAt(i);
                    continue;
                }
                Vector3 p0 = d.go.transform.position;
                Vector3 step = d.vel * dt;
                bool hitAnything = false;

                // Check generous hit against every living BlendTargetBot!
                BlendTargetBot hitBot = null;
                foreach (var bot in BlendTargetBot.AllActive)
                {
                    if (bot == null || !bot.IsAlive) continue;
                    Vector3 botCenter = bot.transform.position + Vector3.up * 0.58f;
                    if (DistancePointToSegment(botCenter, p0, p0 + step) <= 0.48f)
                    {
                        hitBot = bot;
                        break;
                    }
                }

                if (hitBot != null)
                {
                    hitAnything = true;
                    Vector3 hitPos = hitBot.transform.position + Vector3.up * 0.62f;
                    // Hollow Golden Pollen Impact Shock-Dome + Thermal See-Through-Wall Reveal!
                    SpawnTimedMistBurst(hitPos, new Color(1.0f, 0.56f, 0.06f), new Color(1.0f, 0.90f, 0.36f), 0.25f, 1.35f, 0.55f);
                    KardingVFXFactory.AttachThroughWallReveal(hitBot, isThermalSkill1: true, duration: 4.5f);
                    ActivePromptBanner = $"TAGGED {hitBot.BotLabel}! THERMAL REVEAL ACTIVE (4.5s)";
                }
                else if (Physics.Raycast(p0, step.normalized, out RaycastHit wHit, step.magnitude, environmentMask))
                {
                    hitAnything = true;
                    SpawnTimedMistBurst(wHit.point, new Color(1.0f, 0.64f, 0.14f), new Color(1.0f, 0.92f, 0.45f), 0.15f, 0.85f, 0.45f);
                }

                if (hitAnything)
                {
                    Destroy(d.go);
                    _activeDarts.RemoveAt(i);
                }
                else
                {
                    d.go.transform.position = p0 + step;
                    _activeDarts[i] = d;
                }
            }
        }

        private void UpdateActivePulsesAndBursts(float dt)
        {
            // 1. Update 3 MASSIVE Map-Wide Organic Atmospheric Dusk-Mist Recon Waves (72m across the entire barangay!)
            for (int i = _activePulses.Count - 1; i >= 0; i--)
            {
                var pw = _activePulses[i];
                if (pw.delay > 0f)
                {
                    pw.delay -= dt;
                    continue;
                }
                if (!pw.started)
                {
                    pw.started = true;
                    // Pulse subsequent waves with a lighter atmospheric screen, stomp light & camera feel!
                    if (pw.waveIndex > 0)
                    {
                        _ultDuskPulseAlpha = Mathf.Max(_ultDuskPulseAlpha, 0.45f);
                        _camShakeTime = Mathf.Max(_camShakeTime, 0.20f);
                        _camShakeMaxDur = 0.20f;
                        _camShakeMag = Mathf.Max(_camShakeMag, 0.06f);
                        TriggerStompPointLight(pw.origin + Vector3.up * 1.1f, 10f);
                    }

                    // A) Towering 20m "Maliwanag ang Buwan" Night Recon Curtain (Cerulean-Indigo Mist + Moon-Silver Wisps + Honey-Gold Frontier!)
                    pw.wallMat = KardingVFXFactory.CreateNaturalMat(
                        new Color(0.141f, 0.243f, 0.420f),
                        new Color(0.580f, 0.725f, 0.890f),
                        1.65f, 0.0f, 4f, 1.0f, 0.82f,
                        warmCol: new Color(1.000f, 0.722f, 0.302f));
                    pw.wallGo = KardingVFXFactory.SpawnMapWaveWall($"FX_Karding_MapWaveWall_{pw.waveIndex}", null, pw.wallMat);
                    pw.wallGo.transform.position = pw.origin;

                    // B) Refined Through-Wall Honey-Gold & Moon-Silver Frontier Sweep (ZTest Always — glides cleanly through houses!)
                    pw.wallXrayMat = KardingVFXFactory.CreateWallRevealMat(
                        new Color(0.32f, 0.50f, 0.78f), new Color(1.0f, 0.78f, 0.34f), 1.85f, 0.0f, 4f);
                    pw.wallXrayGo = KardingVFXFactory.SpawnMapWaveWall($"FX_Karding_MapWaveFrontier_{pw.waveIndex}", null, pw.wallXrayMat);
                    pw.wallXrayGo.transform.position = pw.origin;

                    // C) Overhead Moonlit Silver-Indigo Atmospheric Wind Canopy sweeping across the dark night sky!
                    pw.canopyMat = KardingVFXFactory.CreateNaturalMat(
                        new Color(0.153f, 0.255f, 0.440f),
                        new Color(0.620f, 0.765f, 0.920f),
                        1.45f, 0.0f, 5f, 1.0f, 0.65f);
                    pw.canopyGo = KardingVFXFactory.SpawnHorizonCanopy($"FX_Karding_MapWaveCanopy_{pw.waveIndex}", null, pw.canopyMat);
                    pw.canopyGo.transform.position = pw.origin;

                    // D) Silky Wide Street-Level Nocturnal Acoustic Mist-Ring
                    pw.groundMat = KardingVFXFactory.CreateNaturalMat(
                        new Color(0.141f, 0.243f, 0.420f),
                        new Color(0.550f, 0.710f, 0.890f),
                        1.65f, 0.0f, 1f, 1.6f, 0.85f,
                        warmCol: new Color(1.000f, 0.740f, 0.320f));
                    pw.groundGo = KardingVFXFactory.SpawnGroundDisk($"FX_Karding_UltWaveGround_{pw.waveIndex}", null, pw.groundMat);
                    pw.groundGo.transform.position = pw.origin + Vector3.up * 0.08f;
                }

                pw.elapsed += dt;
                const float dur = 2.15f;
                if (pw.elapsed >= dur)
                {
                    if (pw.wallGo != null) Destroy(pw.wallGo);
                    if (pw.wallXrayGo != null) Destroy(pw.wallXrayGo);
                    if (pw.canopyGo != null) Destroy(pw.canopyGo);
                    if (pw.groundGo != null) Destroy(pw.groundGo);
                    _activePulses.RemoveAt(i);
                    continue;
                }

                float u = pw.elapsed / dur;
                // Explosive initial expansion that smoothly cruises all the way across the 72m map!
                float ease = 1f - Mathf.Pow(1f - u, 1.65f);
                float radius = Mathf.Lerp(1.2f, ultRevealRadius, ease);
                float wallHeight = Mathf.Lerp(4.5f, 20.0f, Mathf.Pow(u, 0.55f));
                float fade = Mathf.Clamp01(u / 0.08f) * (1f - Mathf.Clamp01((u - 0.62f) / 0.38f));
                float waveWeight = pw.waveIndex == 0 ? 1.0f : (pw.waveIndex == 1 ? 0.84f : 0.72f);

                pw.wallGo.transform.localScale = new Vector3(radius, wallHeight, radius);
                pw.wallGo.transform.Rotate(0f, 10f * dt, 0f, Space.Self);
                pw.wallMat.SetFloat("_Alpha", fade * 0.92f * waveWeight);

                pw.wallXrayGo.transform.localScale = new Vector3(radius, wallHeight * 0.75f, radius);
                pw.wallXrayGo.transform.Rotate(0f, -8f * dt, 0f, Space.Self);
                pw.wallXrayMat.SetFloat("_Alpha", fade * 0.78f * waveWeight);

                pw.canopyGo.transform.localScale = new Vector3(radius, Mathf.Lerp(5f, 34f, ease), radius);
                pw.canopyGo.transform.Rotate(0f, 12f * dt, 0f, Space.Self);
                pw.canopyMat.SetFloat("_Alpha", fade * 0.68f * waveWeight);

                float gRad = Mathf.Min(radius, 52f);
                pw.groundGo.transform.localScale = new Vector3(gRad, 1f, gRad);
                pw.groundGo.transform.Rotate(0f, 16f * dt, 0f, Space.Self);
                pw.groundMat.SetFloat("_Alpha", fade * 0.88f * waveWeight);

                // Tag EVERY enemy across the entire map as the recon wave physically sweeps over them!
                foreach (var bot in BlendTargetBot.AllActive)
                {
                    if (bot == null || !bot.IsAlive || pw.hitBots.Contains(bot)) continue;
                    float dist = Vector3.Distance(pw.origin, bot.transform.position);
                    if (dist <= radius)
                    {
                        pw.hitBots.Add(bot);
                        KardingVFXFactory.AttachThroughWallReveal(bot, isThermalSkill1: false, duration: ultRevealDuration);
                    }
                }
            }

            // 2. Update Premium Silky-Smooth Hero Stomp Physical Bursts (18 Dust Plumes + 28 Pebbles + 10 Wind Arcs + 22m Shockwave!)
            for (int i = _stompBursts.Count - 1; i >= 0; i--)
            {
                var b = _stompBursts[i];
                b.elapsed += dt;
                if (b.elapsed >= 2.15f)
                {
                    if (b.root != null) Destroy(b.root);
                    _stompBursts.RemoveAt(i);
                    continue;
                }

                // 22m Ground Shockwave Ring: silky cubic-out glide (0.8m -> 22m over 1.20s) w/ Hermite fade!
                if (b.shockRingGo != null && b.shockRingMat != null)
                {
                    float uSr = Mathf.Clamp01(b.elapsed / 1.20f);
                    float srEase = 1f - Mathf.Pow(1f - uSr, 2.6f);
                    float srRad = Mathf.Lerp(0.8f, 22.0f, srEase);
                    float srIn  = Mathf.SmoothStep(0f, 1f, uSr / 0.12f);
                    float srOut = 1f - Mathf.SmoothStep(0f, 1f, (uSr - 0.36f) / 0.64f);
                    float srOp = uSr < 1f ? srIn * srOut * 0.88f : 0f;
                    b.shockRingGo.transform.localScale = new Vector3(srRad, 1f, srRad);
                    b.shockRingGo.transform.Rotate(0f, 24f * dt, 0f, Space.Self);
                    b.shockRingMat.SetFloat("_Alpha", srOp);
                }

                // 18 Towering Moonlit Concrete Dust Plumes: velvety quartic-out billow & smooth 1.85s dissipation!
                float uDust = Mathf.Clamp01(b.elapsed / 1.85f);
                float dIn  = Mathf.SmoothStep(0f, 1f, uDust / 0.14f);
                float dOut = 1f - Mathf.SmoothStep(0f, 1f, (uDust - 0.32f) / 0.68f);
                float dOp = uDust < 1f ? dIn * dOut * 0.84f : 0f;
                b.dustMat.SetFloat("_Alpha", dOp);
                foreach (var d in b.dusts)
                {
                    float ul = Mathf.Clamp01((b.elapsed - d.delay) / 1.72f);
                    if (ul <= 0.005f || dOp <= 0.004f) { d.tr.localScale = Vector3.zero; continue; }
                    float drag = 1f - Mathf.Pow(1f - ul, 3.0f);
                    float rise = 1f - Mathf.Pow(1f - ul, 1.9f);
                    Vector3 p = d.dir * Mathf.Lerp(0.32f, d.rMax, drag) + Vector3.up * Mathf.Lerp(0.14f, d.zMax, rise);
                    d.tr.localPosition = p;
                    float sc = Mathf.Lerp(0.46f, 1.46f, 1f - Mathf.Pow(1f - ul, 1.7f)) * d.sz;
                    d.tr.localScale = new Vector3(sc, sc * 1.18f, sc);
                    d.tr.Rotate(d.dir.z * 36f * dt, 10f * dt, -d.dir.x * 36f * dt, Space.World);
                }

                // 28 Wet-Asphalt Gravel Chunks: smooth ballistic gravity + natural double bounce + air drag!
                foreach (var p in b.pebbles)
                {
                    float tHit1 = (2f * p.vZ) / 9.81f;
                    float vz2 = p.vZ * 0.44f;
                    float tHit2 = tHit1 + (2f * vz2) / 9.81f;
                    float y;
                    if (b.elapsed <= tHit1)
                    {
                        y = 0.03f + p.vZ * b.elapsed - 0.5f * 9.81f * b.elapsed * b.elapsed;
                    }
                    else if (b.elapsed <= tHit2)
                    {
                        float dt2 = b.elapsed - tHit1;
                        y = Mathf.Max(0.022f, 0.022f + vz2 * dt2 - 0.5f * 9.81f * dt2 * dt2);
                    }
                    else
                    {
                        float dt3 = b.elapsed - tHit2;
                        float vz3 = vz2 * 0.45f;
                        y = Mathf.Max(0.020f, 0.020f + vz3 * dt3 - 0.5f * 9.81f * dt3 * dt3);
                    }
                    // Smooth natural air-drag radial trajectory (no sudden velocity kink at bounce!)
                    float r = 0.24f + (p.vRad / 0.55f) * (1f - Mathf.Exp(-0.55f * Mathf.Min(b.elapsed, tHit2 + 0.25f)));
                    float fadeOutPeb = 1f - Mathf.SmoothStep(0f, 1f, (b.elapsed - 1.55f) / 0.52f);
                    p.tr.position = p.origin + new Vector3(Mathf.Cos(p.ang) * r, y, Mathf.Sin(p.ang) * r);
                    p.tr.Rotate(p.spin * (dt * Mathf.Lerp(1.0f, 0.25f, Mathf.Clamp01(b.elapsed / 1.4f))), Space.Self);
                    p.tr.localScale = Vector3.one * (p.sc * fadeOutPeb);
                }

                // 10 Tall Upright Sweeping Moon-Silver Wind-Gust Arcs: silky 1.35s helical glide!
                float uWind = Mathf.Clamp01(b.elapsed / 1.35f);
                float wIn  = Mathf.SmoothStep(0f, 1f, uWind / 0.16f);
                float wOut = 1f - Mathf.SmoothStep(0f, 1f, (uWind - 0.36f) / 0.64f);
                float wOp = uWind < 1f ? wIn * wOut * 0.82f : 0f;
                b.windMat.SetFloat("_Alpha", wOp);
                foreach (var w in b.winds)
                {
                    if (wOp <= 0.004f) { w.tr.localScale = Vector3.zero; continue; }
                    float wEase = 1f - Mathf.Pow(1f - uWind, 2.4f);
                    float rSc = Mathf.Lerp(1.0f, w.rEnd, wEase);
                    float hSc = w.hScale * Mathf.Lerp(0.68f, 1.28f, wEase);
                    w.tr.localPosition = new Vector3(0f, w.z0 + wEase * 1.75f, 0f);
                    w.tr.localRotation = Quaternion.Euler(0f, w.ang0 + wEase * 96f, (w.idx % 2 == 0 ? 7f : -7f));
                    w.tr.localScale = new Vector3(rSc, hSc, rSc);
                }
            }
        }

        private void UpdateTimedFx(float dt)
        {
            for (int i = _timedFx.Count - 1; i >= 0; i--)
            {
                var fx = _timedFx[i];
                fx.elapsed += dt;
                if (fx.elapsed >= fx.duration || fx.go == null)
                {
                    if (fx.go != null) Destroy(fx.go);
                    _timedFx.RemoveAt(i);
                    continue;
                }
                float u = fx.elapsed / fx.duration;
                float sc = Mathf.Lerp(fx.startScale, fx.endScale, 1f - Mathf.Pow(1f - u, 2f));
                fx.go.transform.localScale = Vector3.one * sc;
                if (fx.mat != null) fx.mat.SetFloat("_Alpha", Mathf.Sin(u * Mathf.PI) * 0.85f);
                _timedFx[i] = fx;
            }
        }

        private void SpawnTimedMistBurst(Vector3 pos, Color colA, Color colB, float s0, float s1, float dur)
        {
            var mat = KardingVFXFactory.CreateNaturalMat(colA, colB, 2.8f, 0.85f, 2f, 4.0f, 1.2f);
            var go = KardingVFXFactory.SpawnWaveDome(null, mat);
            go.transform.position = pos;
            go.transform.localScale = Vector3.one * s0;
            _timedFx.Add(new TimedSimpleFX { go = go, mat = mat, elapsed = 0f, duration = dur, startScale = s0, endScale = s1 });
        }

        // =========================================================================
        // MAP-WIDE TWILIGHT SKY-DARKENING ECLIPSE ("Tagu-Taguan, Maliwanag ang Buwan!")
        // =========================================================================

        private void EnsureEclipseRigCaptured()
        {
            if (!_origSkyCaptured)
            {
                _origSkyCaptured = true;
                _sceneSun = RenderSettings.sun;
                if (_sceneSun == null)
                {
                    foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.None))
                    {
                        if (l != null && l.type == LightType.Directional && l.isActiveAndEnabled)
                        {
                            _sceneSun = l;
                            break;
                        }
                    }
                }
                if (_sceneSun != null)
                {
                    _origSunIntensity = _sceneSun.intensity;
                    _origSunColor = _sceneSun.color;
                }
                _origAmbSky = RenderSettings.ambientSkyColor;
                _origAmbEq  = RenderSettings.ambientEquatorColor;
                _origAmbGnd = RenderSettings.ambientGroundColor;
                _origFogColor = RenderSettings.fogColor;
                _origFogStart = RenderSettings.fogStartDistance;
                _origFogEnd   = RenderSettings.fogEndDistance;

                _origSkyboxAsset = RenderSettings.skybox;
                if (_origSkyboxAsset != null)
                {
                    _runtimeSkybox = new Material(_origSkyboxAsset);
                    if (_runtimeSkybox.HasProperty("_Exposure")) _origSkyExposure = _runtimeSkybox.GetFloat("_Exposure");
                    if (_runtimeSkybox.HasProperty("_AtmosphereThickness")) _origSkyAtmos = _runtimeSkybox.GetFloat("_AtmosphereThickness");
                    if (_runtimeSkybox.HasProperty("_SunSize")) _origSkySunSize = _runtimeSkybox.GetFloat("_SunSize");
                    if (_runtimeSkybox.HasProperty("_SkyTint")) _origSkyTint = _runtimeSkybox.GetColor("_SkyTint");
                    if (_runtimeSkybox.HasProperty("_GroundColor")) _origSkyGround = _runtimeSkybox.GetColor("_GroundColor");
                    if (_runtimeSkybox.HasProperty("_Tint")) _origBranchSkyTint = _runtimeSkybox.GetColor("_Tint");
                    if (_runtimeSkybox.HasProperty("_SunHaloIntensity")) _origSkyHaloIntensity = _runtimeSkybox.GetFloat("_SunHaloIntensity");
                }

                var brBoot = Branch.Gameplay.BranchSceneBootstrap.ActiveInstance;
                if (brBoot != null)
                {
                    _hasBranchFog = true;
                    _origBranchFogHorizon = brBoot.fogHorizonColor.linear;
                    _origBranchFogZenith  = brBoot.fogZenithColor.linear;
                }
            }

            if (_eclipseVolume == null)
            {
                var vGo = new GameObject("FX_Karding_UltTwilightVolume");
                _eclipseVolume = vGo.AddComponent<Volume>();
                _eclipseVolume.isGlobal = true;
                _eclipseVolume.priority = 55f;
                _eclipseVolume.weight = 0f;

                var prof = ScriptableObject.CreateInstance<VolumeProfile>();
                var bloom = prof.Add<Bloom>(true);
                bloom.threshold.Override(0.88f);
                bloom.intensity.Override(0.68f);
                bloom.scatter.Override(0.64f);

                var ca = prof.Add<ColorAdjustments>(true);
                ca.postExposure.Override(-0.62f);
                ca.contrast.Override(14f);
                ca.saturation.Override(10f);
                ca.colorFilter.Override(new Color(0.76f, 0.84f, 1.0f, 1f));

                var vig = prof.Add<Vignette>(true);
                vig.intensity.Override(0.32f);
                vig.smoothness.Override(0.50f);
                vig.color.Override(new Color(0.02f, 0.04f, 0.13f, 1f));

                _eclipseVolume.profile = prof;
            }

            if (_stompPointLight == null)
            {
                var lGo = new GameObject("FX_Karding_UltStompLight");
                _stompPointLight = lGo.AddComponent<Light>();
                _stompPointLight.type = LightType.Point;
                _stompPointLight.color = new Color(1.0f, 0.72f, 0.30f, 1f);
                _stompPointLight.range = 38f;
                _stompPointLight.intensity = 0f;
                _stompPointLight.shadows = LightShadows.None;
                _stompPointLight.enabled = false;
            }
        }

        private void BeginTwilightSkyEclipse()
        {
            EnsureEclipseRigCaptured();
            _eclipseActive = true;
            _eclipseElapsed = 0f;
            if (_runtimeSkybox != null) RenderSettings.skybox = _runtimeSkybox;
        }

        private void TriggerStompPointLight(Vector3 worldPos, float intensity)
        {
            EnsureEclipseRigCaptured();
            if (_stompPointLight == null) return;
            _stompPointLight.transform.position = worldPos;
            _stompLightIntensity = Mathf.Max(_stompLightIntensity, intensity);
            _stompPointLight.intensity = _stompLightIntensity;
            _stompPointLight.enabled = true;
        }

        private void UpdateTwilightSkyEclipse(float dt)
        {
            // Decay warm streetlamp-gold stomp point light smoothly!
            if (_stompLightIntensity > 0.02f && _stompPointLight != null)
            {
                _stompLightIntensity = Mathf.Lerp(_stompLightIntensity, 0f, 1f - Mathf.Exp(-2.3f * dt));
                _stompPointLight.intensity = _stompLightIntensity;
                if (_stompLightIntensity <= 0.05f)
                {
                    _stompLightIntensity = 0f;
                    _stompPointLight.intensity = 0f;
                    _stompPointLight.enabled = false;
                }
            }

            if (!_eclipseActive && _eclipseFactor <= 0.001f) return;

            if (_eclipseActive)
            {
                _eclipseElapsed += dt;
                // 0.00..0.90s: rapid dramatic twilight eclipse as Karding covers eyes counting 3-2-1!
                // 0.90..7.20s: full dark twilight sky throughout stomp + 3 map-wide waves + enemy reveal window!
                // 7.20..8.80s: smooth graceful return back to golden Cavite afternoon!
                const float fadeInDur = 0.90f;
                const float holdEnd   = 7.20f;
                const float totalEnd  = 8.80f;

                if (_eclipseElapsed < fadeInDur)
                {
                    float u = _eclipseElapsed / fadeInDur;
                    _eclipseFactor = u * u * (3f - 2f * u);
                }
                else if (_eclipseElapsed < holdEnd)
                {
                    _eclipseFactor = 1.0f;
                }
                else if (_eclipseElapsed < totalEnd)
                {
                    float u = (_eclipseElapsed - holdEnd) / (totalEnd - holdEnd);
                    _eclipseFactor = 1.0f - (u * u * (3f - 2f * u));
                }
                else
                {
                    _eclipseFactor = 0f;
                    _eclipseActive = false;
                    RestoreAfternoonSkyImmediate();
                    return;
                }
            }
            else
            {
                _eclipseFactor = Mathf.MoveTowards(_eclipseFactor, 0f, dt * 1.4f);
            }

            ApplyTwilightSkyFactor(_eclipseFactor);
        }

        private void ApplyTwilightSkyFactor(float f)
        {
            f = Mathf.Clamp01(f);
            if (!_origSkyCaptured) return;

            if (_sceneSun != null)
            {
                _sceneSun.intensity = Mathf.Lerp(_origSunIntensity, 0.20f, f);
                _sceneSun.color = Color.Lerp(_origSunColor, new Color(0.28f, 0.42f, 0.80f, 1f), f);
            }

            RenderSettings.ambientSkyColor     = Color.Lerp(_origAmbSky, new Color(0.04f, 0.07f, 0.19f, 1f), f);
            RenderSettings.ambientEquatorColor = Color.Lerp(_origAmbEq,  new Color(0.06f, 0.07f, 0.16f, 1f), f);
            RenderSettings.ambientGroundColor  = Color.Lerp(_origAmbGnd, new Color(0.025f, 0.03f, 0.07f, 1f), f);

            RenderSettings.fogColor = Color.Lerp(_origFogColor, new Color(0.035f, 0.055f, 0.14f, 1f), f);
            RenderSettings.fogStartDistance = Mathf.Lerp(_origFogStart, 36f, f);
            RenderSettings.fogEndDistance   = Mathf.Lerp(_origFogEnd, 210f, f);

            if (_runtimeSkybox != null)
            {
                if (_runtimeSkybox.HasProperty("_Exposure"))
                    _runtimeSkybox.SetFloat("_Exposure", Mathf.Lerp(_origSkyExposure, 0.08f, f));
                if (_runtimeSkybox.HasProperty("_AtmosphereThickness"))
                    _runtimeSkybox.SetFloat("_AtmosphereThickness", Mathf.Lerp(_origSkyAtmos, 0.36f, f));
                if (_runtimeSkybox.HasProperty("_SunSize"))
                    _runtimeSkybox.SetFloat("_SunSize", Mathf.Lerp(_origSkySunSize, 0.0f, f));
                if (_runtimeSkybox.HasProperty("_SkyTint"))
                    _runtimeSkybox.SetColor("_SkyTint", Color.Lerp(_origSkyTint, new Color(0.025f, 0.045f, 0.16f, 1f), f));
                if (_runtimeSkybox.HasProperty("_GroundColor"))
                    _runtimeSkybox.SetColor("_GroundColor", Color.Lerp(_origSkyGround, new Color(0.015f, 0.02f, 0.06f, 1f), f));
                if (_runtimeSkybox.HasProperty("_Tint"))
                    _runtimeSkybox.SetColor("_Tint", Color.Lerp(_origBranchSkyTint, new Color(0.14f, 0.20f, 0.42f, 1f), f));
                if (_runtimeSkybox.HasProperty("_SunHaloIntensity"))
                    _runtimeSkybox.SetFloat("_SunHaloIntensity", Mathf.Lerp(_origSkyHaloIntensity, 0.0f, f));
            }

            if (_hasBranchFog)
            {
                Color nightHor = new Color(0.018f, 0.028f, 0.075f, 1f);
                Color nightZen = new Color(0.008f, 0.014f, 0.045f, 1f);
                Shader.SetGlobalColor("_BranchFogHorizonColor", Color.Lerp(_origBranchFogHorizon, nightHor, f));
                Shader.SetGlobalColor("_BranchFogZenithColor",  Color.Lerp(_origBranchFogZenith,  nightZen, f));
            }

            if (_eclipseVolume != null)
                _eclipseVolume.weight = f;
        }

        private void RestoreAfternoonSkyImmediate()
        {
            _eclipseActive = false;
            _eclipseFactor = 0f;
            _stompLightIntensity = 0f;
            if (_stompPointLight != null)
            {
                _stompPointLight.intensity = 0f;
                _stompPointLight.enabled = false;
            }
            if (!_origSkyCaptured) return;
            ApplyTwilightSkyFactor(0f);
            if (_origSkyboxAsset != null)
                RenderSettings.skybox = _origSkyboxAsset;
        }

        // =========================================================================
        // CAMERA HOOKS (Called by BlendYoungstarTPSController!)
        // =========================================================================

        public bool TryDriveExclusiveSkillCamera(Transform camTransform, Camera cam)
        {
            if (_beetlePhase != BeetlePhase.Launching && _beetlePhase != BeetlePhase.Piloting)
                return false;

            // Smooth Sova Owl Drone / Salagubang Over-the-Beetle POV!
            Quaternion lookRot = Quaternion.Euler(_beetlePitch, _beetleYaw, _beetleBank * 0.15f);
            Vector3 desiredPos = _beetlePos - lookRot * Vector3.forward * 0.72f + Vector3.up * 0.22f;
            if (Physics.Linecast(_beetlePos, desiredPos, out RaycastHit hit, environmentMask))
                desiredPos = hit.point + hit.normal * 0.12f;

            camTransform.position = Vector3.Lerp(camTransform.position, desiredPos, 1f - Mathf.Exp(-14f * Time.deltaTime));
            camTransform.rotation = Quaternion.Slerp(camTransform.rotation, lookRot, 1f - Mathf.Exp(-14f * Time.deltaTime));
            if (cam != null) cam.fieldOfView = Mathf.Lerp(cam.fieldOfView, 72f, 1f - Mathf.Exp(-8f * Time.deltaTime));
            return true;
        }

        public void ApplyAdditiveCameraFX(Transform camTransform, Camera cam)
        {
            if (_camShakeTime > 0f && camTransform != null)
            {
                float env = Mathf.Clamp01(_camShakeTime / Mathf.Max(0.05f, _camShakeMaxDur));
                float mag = _camShakeMag * env * env;
                camTransform.position += new Vector3(
                    (Mathf.PerlinNoise(Time.time * 48f, 1f) - 0.5f) * mag,
                    (Mathf.PerlinNoise(1f, Time.time * 48f) - 0.5f) * mag,
                    0f);
            }
            if (cam != null && Mathf.Abs(_ultFovBoost) > 0.05f)
            {
                float baseFov = tps != null ? tps.normalFov : 64f;
                cam.fieldOfView = Mathf.Clamp(baseFov + _ultFovBoost, 50f, 80f);
            }
        }

        // =========================================================================
        // ANIMATOR & SOCKET HELPERS
        // =========================================================================

        private void CrossFadeFullBody(string stateName, float fade, float speed = 1.0f)
        {
            if (_anim == null) return;
            _anim.speed = speed;
            int hash = Animator.StringToHash(stateName);
            if (_anim.HasState(0, hash))
                _anim.CrossFadeInFixedTime(hash, fade, 0);
        }

        private void CrossFadeSkillStateDualLayer(string stateName, float fade)
        {
            if (_anim == null) return;
            _anim.speed = 1.0f;
            int hash = Animator.StringToHash(stateName);
            bool moving = tps != null && tps.CurrentMoveSpeed > 0.20f;
            // ALWAYS sync Layer 1 upper-body so moving/running/stopping NEVER drops the wooden spool or teasing hand!
            if (_anim.layerCount > 1 && _anim.HasState(1, hash))
                _anim.CrossFadeInFixedTime(hash, fade, 1);
            if (!moving && _anim.HasState(0, hash))
                _anim.CrossFadeInFixedTime(hash, fade, 0);
        }

        private void ReturnToLocomotion()
        {
            if (_anim == null) return;
            _anim.speed = 1.0f;
            if (_anim.HasState(0, Animator.StringToHash("Idle")))
                _anim.CrossFadeInFixedTime("Idle", 0.14f, 0);
            if (_anim.layerCount > 1 && _anim.HasState(1, Animator.StringToHash("UpperEmpty")))
                _anim.CrossFadeInFixedTime("UpperEmpty", 0.12f, 1);
        }

        private void GetShoulderPerchPose(out Vector3 pos, out Quaternion rot)
        {
            if (_boneUpperArmL != null && _boneUpperArmR != null)
            {
                // Live anatomical torso frame tracking Karding's exact shoulder slope, walk sway, lean & crouch!
                Vector3 shoulderLeft = (_boneUpperArmL.position - _boneUpperArmR.position).normalized;
                Vector3 torsoUp = (_boneNeck != null && _boneSpine03 != null)
                    ? (_boneNeck.position - _boneSpine03.position).normalized
                    : transform.up;
                Vector3 torsoFwd = Vector3.Cross(torsoUp, shoulderLeft);
                if (torsoFwd.sqrMagnitude < 1e-4f) torsoFwd = transform.forward;
                else torsoFwd.Normalize();
                // Re-orthogonalize up so roll stays crisp
                torsoUp = Vector3.Cross(shoulderLeft, torsoFwd).normalized;

                // Exact 1:1 Blender-verified shoulder strap contact (C08_Karding_Skill1_Salagubang.blend SOCKET_Salagubang_Shoulder_L):
                // All 6 legs sit flush on Karding's left floral cape strap, +26 deg outward roll hugging deltoid slope, 100% clear of ear & hair!
                pos = _boneUpperArmL.position + torsoUp * 0.046f + shoulderLeft * 0.010f + torsoFwd * 0.004f;
                rot = Quaternion.LookRotation(torsoFwd, torsoUp) * Quaternion.Euler(6f, -12f, 26f);
                return;
            }
            pos = GetShoulderPerchWorldPos();
            rot = transform.rotation * Quaternion.Euler(6f, -12f, 26f);
        }

        private Vector3 GetShoulderPerchWorldPos()
        {
            if (_boneUpperArmL != null && _boneUpperArmR != null)
            {
                GetShoulderPerchPose(out Vector3 p, out _);
                return p;
            }
            if (_boneUpperArmL != null)
                return _boneUpperArmL.position + transform.up * 0.046f - transform.right * 0.010f + transform.forward * 0.004f;
            if (_boneSpine03 != null)
                return _boneSpine03.position + transform.up * 0.145f - transform.right * 0.105f;
            return transform.position + Vector3.up * 0.713f - transform.right * 0.105f;
        }

        private Vector3 GetSpoolWorldPos()
        {
            if (_spoolGo != null && _spoolGo.activeInHierarchy) return _spoolGo.transform.position;
            if (_boneHandL != null) return _boneHandL.position;
            return transform.position + Vector3.up * 0.55f + transform.forward * 0.25f;
        }

        private Vector3 GetRightPinchWorldPos()
        {
            if (_boneIndex3R != null && _boneThumb3R != null)
                return Vector3.Lerp(_boneIndex3R.position, _boneThumb3R.position, 0.5f);
            if (_boneHandR != null) return _boneHandR.position;
            return GetSpoolWorldPos() + transform.forward * 0.12f;
        }

        // =========================================================================
        // PLAYTEST HUD OVERLAY (Stealth Veil, Prompt Banner, Beetle POV Telemetry & Mobile Cast)
        // =========================================================================

        private GUIStyle _pillStyle, _bannerStyle, _btnAmberStyle, _btnTealStyle;
        private Texture2D _texPill, _texWhite, _texAmber, _texTeal, _texStealthVignette;
        private float _lastGuiScale = -1f;

        private void EnsureGuiAssets(float uiScale)
        {
            if (_texWhite == null)
            {
                _texWhite = MakeSolidTex(Color.white);
                _texPill  = MakeSolidTex(new Color(0.05f, 0.08f, 0.13f, 0.84f));
                _texAmber = MakeSolidTex(new Color(0.96f, 0.62f, 0.14f, 0.96f));
                _texTeal  = MakeSolidTex(new Color(0.14f, 0.78f, 0.68f, 0.96f));
                _texStealthVignette = MakeRadialVignetteTex(96);
            }
            if (_pillStyle == null || Mathf.Abs(uiScale - _lastGuiScale) > 0.02f)
            {
                _lastGuiScale = uiScale;
                _pillStyle = new GUIStyle(GUI.skin.box);
                _pillStyle.normal.background = _texPill;
                _bannerStyle = new GUIStyle(GUI.skin.label)
                {
                    fontStyle = FontStyle.Bold,
                    alignment = TextAnchor.MiddleCenter,
                    fontSize = Mathf.RoundToInt(12.2f * uiScale)
                };
                _bannerStyle.normal.textColor = new Color(1.0f, 0.88f, 0.44f);

                _btnAmberStyle = new GUIStyle(GUI.skin.button)
                {
                    fontStyle = FontStyle.Bold,
                    alignment = TextAnchor.MiddleCenter,
                    fontSize = Mathf.RoundToInt(12.0f * uiScale)
                };
                _btnAmberStyle.normal.background = _texAmber;
                _btnAmberStyle.normal.textColor = new Color(0.07f, 0.05f, 0.02f);

                _btnTealStyle = new GUIStyle(GUI.skin.button)
                {
                    fontStyle = FontStyle.Bold,
                    alignment = TextAnchor.MiddleCenter,
                    fontSize = Mathf.RoundToInt(12.0f * uiScale)
                };
                _btnTealStyle.normal.background = _texTeal;
                _btnTealStyle.normal.textColor = new Color(0.03f, 0.08f, 0.10f);
            }
        }

        private static Texture2D MakeSolidTex(Color c)
        {
            var t = new Texture2D(1, 1);
            t.SetPixel(0, 0, c);
            t.Apply();
            return t;
        }

        private static Texture2D MakeRadialVignetteTex(int sz)
        {
            var t = new Texture2D(sz, sz, TextureFormat.RGBA32, false);
            float h = (sz - 1) * 0.5f;
            for (int y = 0; y < sz; y++)
            {
                for (int x = 0; x < sz; x++)
                {
                    float dx = (x - h) / h;
                    float dy = (y - h) / h;
                    float r = Mathf.Sqrt(dx * dx + dy * dy);
                    float a = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.55f, 1.15f, r));
                    t.SetPixel(x, y, new Color(1f, 1f, 1f, a));
                }
            }
            t.Apply();
            return t;
        }

        private void OnGUI()
        {
            bool showBanner = !string.IsNullOrEmpty(ActivePromptBanner);
            if (!showBanner && _cloakFactor <= 0.02f && !IsBeetlePiloting && _ultDuskPulseAlpha <= 0.01f) return;

            float uiScale = Mathf.Clamp(Screen.safeArea.height / 720f, 0.85f, 1.8f);
            EnsureGuiAssets(uiScale);

            // 1. Subtle Akshan-style cool-mist edge veil while hidden in Tagu-Taguan cape
            if (_cloakFactor > 0.02f && _texStealthVignette != null)
            {
                GUI.color = new Color(0.28f, 0.82f, 0.96f, _cloakFactor * 0.24f);
                GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), _texStealthVignette);
                GUI.color = Color.white;
            }

            // 1B. Refined Option A Moonlit-Gold Atmospheric Pulse Vignette (tasteful, never overpowering!)
            if (_ultDuskPulseAlpha > 0.01f && _texStealthVignette != null)
            {
                GUI.color = new Color(0.95f, 0.72f, 0.34f, _ultDuskPulseAlpha * 0.22f);
                GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), _texStealthVignette);
                GUI.color = Color.white;
            }

            if (MobileTouchControls.IsHudHiddenForRecording) return;

            Rect safe = Screen.safeArea;
            float cx = Screen.width * 0.5f;
            bool mobile = tps != null && tps.IsMobileMode();
            float topY = (Screen.height - safe.yMax) + 8f * uiScale;

            // 2. Beetle POV Flight Timer & Sinulid Rope Range Bar (lifted cleanly to top-center on mobile!)
            if (_beetlePhase == BeetlePhase.Piloting)
            {
                float barW = 280f * uiScale;
                float barH = 8f * uiScale;
                float barY = mobile ? (topY + 114f * uiScale) : (Screen.height - 196f * uiScale);
                float frac = Mathf.Clamp01(_beetleFlightTimer / Mathf.Max(0.1f, salagubangMaxFlightDuration));
                float ropeDist = Vector3.Distance(GetSpoolWorldPos(), _beetlePos);
                bool nearMax = ropeDist >= salagubangMaxRopeLength * 0.86f;

                GUI.color = new Color(0.04f, 0.07f, 0.11f, 0.80f);
                GUI.DrawTexture(new Rect(cx - barW * 0.5f - 2f, barY - 2f, barW + 4f, barH + 4f), _texWhite);
                GUI.color = nearMax ? new Color(1.0f, 0.44f, 0.16f, 0.96f) : new Color(0.26f, 0.94f, 0.80f, 0.96f);
                GUI.DrawTexture(new Rect(cx - barW * 0.5f, barY, barW * frac, barH), _texWhite);
                GUI.color = Color.white;

                string dartTxt = _beetleDartFired ? "DART FIRED" : (mobile ? "DART READY [FIRE]" : "POLLEN DART READY [LMB]");
                _bannerStyle.normal.textColor = nearMax ? new Color(1.0f, 0.72f, 0.36f) : new Color(0.76f, 0.98f, 0.92f);
                GUI.Label(new Rect(cx - 220f * uiScale, barY - 22f * uiScale, 440f * uiScale, 20f * uiScale),
                    $"SINULID {ropeDist:F1}m / {salagubangMaxRopeLength:F1}m  ·  {_beetleFlightTimer:F1}s  ·  {dartTxt}", _bannerStyle);
            }

            // 3. Action Prompt Banner (Mobile launch/dart/recall/cancel handled cleanly by transparent circular MobileTouchControls!)
            if (showBanner)
            {
                float bw = Mathf.Min(Screen.width * 0.70f, 560f * uiScale);
                float bh = 28f * uiScale;
                float by = mobile ? (topY + 60f * uiScale) : (Screen.height - 156f * uiScale);
                GUI.Box(new Rect(cx - bw * 0.5f, by, bw, bh), GUIContent.none, _pillStyle);
                _bannerStyle.normal.textColor = IsUltCasting
                    ? new Color(1.0f, 0.76f, 0.32f)
                    : (IsHideSkillActive ? new Color(0.46f, 0.94f, 1.0f) : new Color(1.0f, 0.88f, 0.44f));
                GUI.Label(new Rect(cx - bw * 0.5f, by, bw, bh), ActivePromptBanner, _bannerStyle);
            }
        }

        private static Transform FindBoneDeep(Transform root, string boneName)
        {
            if (root == null) return null;
            if (root.name == boneName) return root;
            for (int i = 0; i < root.childCount; i++)
            {
                var found = FindBoneDeep(root.GetChild(i), boneName);
                if (found != null) return found;
            }
            return null;
        }

        private static float DistancePointToSegment(Vector3 p, Vector3 a, Vector3 b)
        {
            Vector3 ab = b - a;
            float l2 = ab.sqrMagnitude;
            if (l2 < 1e-6f) return Vector3.Distance(p, a);
            float t = Mathf.Clamp01(Vector3.Dot(p - a, ab) / l2);
            return Vector3.Distance(p, a + ab * t);
        }
    }
}
