using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Kalyeah.Playtest
{
    public enum NardaEquippedSkill
    {
        None = 0,
        Piko = 1,
        PitikBulag = 2,
        BatoPik = 3
    }

    public enum RpsChoice
    {
        None = -1,
        Rock = 0,
        Paper = 1,
        Scissors = 2
    }

    public enum DuelCpuMode
    {
        Random = 0,
        ForceNardaWin = 1,
        ForceNardaLose = 2,
        ForceTieFirst = 3
    }

    /// <summary>
    /// Complete Blender-Faithful Skill, VFX, Lighting & Camera Language Controller for C01_Narda:
    /// - Skill 1 [Z]: Hopscotch Blink (Piko) — Equip -> HoldLoop -> Throw skipping SM_Prop_PikoStone -> Recast [Z] Blink!
    /// - Skill 2 [C]: Blindman's Flick (Pitik Bulag) — Equip -> HoldLoop -> LMB Curve Right / RMB Curve Left -> Blinding Flash + Radial Target POV!
    /// - Ultimate [X]: Rock Paper Duel (Bato-Bato-Pik) — Equip -> HoldLoop -> Cast Callout Wave -> Golden Lasso Pull ->
    ///                 Minimalist Pocket-Dimension Forest-Teal Arena + 3-Point Stage Lighting + Interactive RPS (Ties, Narda Wins & Narda Loses!)
    /// </summary>
    public class NardaSkillController : MonoBehaviour
    {
        [Header("Core References (Auto-Wired by SceneBuilder)")]
        public BlendYoungstarTPSController tps;
        public Material pikoStoneMaterial;
        public LayerMask environmentMask = (1 << 8) | (1 << 10) | (1 << 11);

        [Header("Playtest-Friendly Cooldowns")]
        public float pikoCooldown = 6.0f;
        public float pikoBeaconDuration = 18.0f;
        public float pitikCooldown = 5.0f;
        public float ultCooldown = 10.0f;

        // Public HUD Readout Properties
        public NardaEquippedSkill EquippedSkill { get; private set; } = NardaEquippedSkill.None;
        public bool IsPikoInFlight => _pikoFlightRoot != null;
        public bool IsPikoBeaconActive => _pikoBeaconRoot != null && _pikoBeaconTimer > 0f;
        public bool IsPikoBlinkable => IsPikoBeaconActive || IsPikoInFlight;
        public bool IsPikoBoardActive => _pikoBeaconRoot != null && (_pikoBeaconTimer > 0f || _pikoPostArriveTimer > 0f);
        public bool IsNardaBahayBoostActive => _pikoBahayGraceTimer > 0f;
        public float PikoBeaconRemaining => Mathf.Max(0f, _pikoBeaconTimer);
        public float PikoPostArriveRemaining => Mathf.Max(0f, _pikoPostArriveTimer);
        public float PikoCooldownRemaining => Mathf.Max(0f, _pikoReadyAt - Time.time);
        public float PitikCooldownRemaining => Mathf.Max(0f, _pitikReadyAt - Time.time);
        public float UltCooldownRemaining => Mathf.Max(0f, _ultReadyAt - Time.time);
        public bool IsDuelActive => _duelPhase != DuelPhase.None && _duelPhase != DuelPhase.CastWave;
        public bool IsSkillEquipped => EquippedSkill != NardaEquippedSkill.None;
        public bool WantsUpperBodySkillLayer => !IsDuelActive && _blinkPhase == BlinkPhase.None && Time.time >= _fullBodyMoveSkillUntil && (IsSkillEquipped || Time.time < _upperBodySkillUntil);
        public bool IsFullBodyActionLocked => IsDuelActive || _blinkPhase != BlinkPhase.None || Time.time < _fullBodyLockUntil;
        // In Blender (all 3 approved skills), Narda keeps her Tirador slingshot naturally held in her left hand!
        public bool ShouldHideSlingshot => false;
        public string ActivePromptBanner { get; private set; } = "";
        public string CurrentDuelPhaseName => _duelPhase.ToString();

        public void TestSetDuelOptions(bool heroCam, DuelCpuMode cpu)
        {
            _duelHeroCamMode = heroCam;
            _cpuMode = cpu;
        }

        public void TestSelectRps(RpsChoice c)
        {
            _nardaChoice = c;
        }

        public void TestClearCooldowns()
        {
            _pikoReadyAt = 0f;
            _pitikReadyAt = 0f;
            _ultReadyAt = 0f;
        }

        // Private references & cached bones
        private Animator _anim;
        private AudioSource _audio;
        private Transform _boneSpine01, _boneHandL, _boneHandR, _boneThumb3R, _boneIndex2R, _boneMiddle3R, _boneHead;
        private GameObject _slingshotGo;
        private string _activeStandingSkillState;
        private bool _wasMovingWhileSkill;
        private static readonly int HashIsKnockout = Animator.StringToHash("IsKnockout");
        private static readonly int PropPikoPhaseFactor = Shader.PropertyToID("_PikoPhaseFactor");
        private static readonly int PropPikoPhaseOriginY = Shader.PropertyToID("_PikoPhaseOriginY");

        // Cooldowns & timers
        private float _pikoReadyAt;
        private float _pitikReadyAt;
        private float _ultReadyAt;
        private float _upperBodySkillUntil;
        private float _fullBodyMoveSkillUntil;
        private float _fullBodyLockUntil;

        // Spatial-Tear Voronoi Phase Dissolve cache (Narda body + slingshot + ammo pouch!)
        private readonly List<Renderer> _phaseRenderers = new List<Renderer>(12);
        private MaterialPropertyBlock _phaseMpb;
        private float _lastPhaseApplied = -1f;

        // Hand-held equip VFX instances
        private GameObject _handPikoRoot;
        private GameObject _handPikoStoneModel;
        private Transform _handPikoReticle;
        private Transform _handPikoMist;
        private GameObject _handPitikRoot;
        private Transform _handPitikCore, _handPitikRing, _handPitikSnapHalo, _handPitikBubbles, _handPitikMist;
        private GameObject _handUltRoot;
        private Transform _handUltHub, _handUltMist;

        // Valorant Iso-Style Map-Spanning Aim Corridor Indicator (5.6m wide x 28.0m long!)
        private const float UltCorridorWidth = 5.60f;
        private const float UltCorridorLength = 28.0f;
        private const float UltWaveSpeed = 21.5f;
        private const float UltPocketAltitude = 120.0f;
        private GameObject _isoAimRoot;
        private Material _isoChalkNormalMat, _isoChalkXrayMat, _isoLaneNormalMat, _isoLaneXrayMat, _isoLockRingMat;
        private Transform _isoTargetLockRing;
        private BlendTargetBot _isoLockedTarget;
        private float _isoLockedDist;

        // Skill 1 V3: Piko Live Placement Preview, 3-Hop + 1-Wall-Ricochet Flight, Real-Scale Interactive Board & Mid-Skip Blink!
        private struct PikoSkipPlan
        {
            public Vector3 startPos;
            public Vector3 bounce1Pos;
            public Vector3 bounce2Pos;
            public Vector3 ricochetPos;
            public Vector3 ricochetNormal;
            public Vector3 landPos;
            public Vector3 boardFwd;
            public float totalDist;
            public float ricochetT;
            public bool hasRicochet;

            public Vector3 SamplePosition(float t01)
            {
                float t = Mathf.Clamp01(t01);
                Vector3 pos;
                if (hasRicochet && ricochetT > 0.04f && ricochetT < 0.96f)
                {
                    if (t <= ricochetT)
                        pos = Vector3.Lerp(startPos, ricochetPos, t / ricochetT);
                    else
                        pos = Vector3.Lerp(ricochetPos, landPos, (t - ricochetT) / (1f - ricochetT));
                }
                else
                {
                    pos = Vector3.Lerp(startPos, landPos, t);
                }

                float arcY;
                if (t < 0.56f)
                {
                    float u = t / 0.56f;
                    arcY = Mathf.Sin(u * Mathf.PI) * 0.48f + (1f - u) * 0.08f;
                }
                else if (t < 0.82f)
                {
                    float u = (t - 0.56f) / 0.26f;
                    arcY = Mathf.Sin(u * Mathf.PI) * 0.22f;
                }
                else
                {
                    float u = (t - 0.82f) / 0.18f;
                    arcY = Mathf.Sin(u * Mathf.PI) * 0.09f;
                }
                pos.y = Mathf.Lerp(startPos.y, landPos.y, t) + arcY;
                return pos;
            }
        }

        private const float PikoMinRange = 4.0f;
        private const float PikoMaxRange = 18.0f;
        private const float PikoPostArriveDuration = 4.0f;
        private const float PikoTayaBotCooldown = 2.5f;

        private PikoSkipPlan _pikoPreviewPlan;
        private PikoSkipPlan _pikoActivePlan;
        private GameObject _pikoPreviewArcRoot;
        private LineRenderer _pikoPreviewLine;
        private Transform _pikoPreviewBounce1, _pikoPreviewBounce2, _pikoPreviewWallRing;
        private Material _pikoPreviewArcMat, _pikoPreviewWallRingMat;
        private GameObject _pikoPreviewBoardRoot;
        private Transform _pikoPreviewBoardCell, _pikoPreviewBoardMist;
        private Material _pikoPreviewBoardMat, _pikoPreviewCellMat, _pikoPreviewMistMat;

        private GameObject _pikoFlightRoot;
        private Vector3 _pikoThrowFwd = Vector3.forward;
        private float _pikoFlightAge, _pikoFlightDur;
        private bool _pikoSkip1Done, _pikoSkip2Done, _pikoRicochetDone;

        private GameObject _pikoBeaconRoot;
        private Vector3 _pikoBoardPos;
        private Quaternion _pikoBoardRot = Quaternion.identity;
        private Transform _pikoBeaconStone;
        private Transform _pikoBeaconActiveCell, _pikoBeaconPrism, _pikoBeaconGroundMist;
        private Material _pikoBoardMat, _pikoBoardCellMat, _pikoBoardMistMat;
        private float _pikoBeaconTimer;
        private float _pikoPostArriveTimer;
        private float _pikoBahayGraceTimer;
        private float _pikoNextBahayPuffAt;
        private readonly Dictionary<BlendTargetBot, float> _pikoTayaCooldowns = new Dictionary<BlendTargetBot, float>(8);

        private enum BlinkPhase { None, Depart, Arrive }
        private BlinkPhase _blinkPhase = BlinkPhase.None;
        private float _blinkTimer;
        private float _blinkArriveDur = 0.34f;
        private bool _blinkStartedAirborne;
        private bool _blinkStartedMoving;
        private bool _blinkArriveRun;
        private Vector3 _blinkWarpFwd = Vector3.forward;
        private float _blinkFovKick;
        private float _blinkWarpAlpha;

        // Skill 2: Pitik curved orb & blinding flash + Player Blinded POV
        private class ActivePitikOrb
        {
            public GameObject root;
            public Transform core;
            public Transform gyro;
            public GameObject prePinchVfx;
            public Vector3 origin, fwd, right;
            public float curveSign; // +1 right, -1 left
            public float age;
            public float straightDur = 0.24f;
            public float curveDur = 0.26f;
            public float prePinchDur = 0.13f;
            public bool pinched;
        }
        private readonly List<ActivePitikOrb> _activePitiks = new List<ActivePitikOrb>();
        private float _playerBlindAge = 99f;
        private float _playerBlindDur = 2.4f;
        private float _playerBlindRollSeed = 1f;

        // Ultimate: Bato-Bato-Pik Duel State Machine
        private enum DuelPhase
        {
            None,
            CastWave,
            TetherPull,
            ReadyBounce,
            PikReveal,
            ClashUhOh,
            TieBounce,
            ResolutionKO,
            Dissolve
        }
        private DuelPhase _duelPhase = DuelPhase.None;
        private float _duelTimer;
        private int _duelRound = 1;
        private bool _duelHeroCamMode = true; // True = Blender CAM_Showcase_Hero Low-Angle Showdown, False = OTS Caster POV
        private DuelCpuMode _cpuMode = DuelCpuMode.Random;

        private BlendTargetBot _duelBot;
        private Vector3 _preDuelNardaPos, _preDuelBotPos;
        private Quaternion _preDuelNardaRot, _preDuelBotRot;
        private bool _inIsolatedPocket;
        private Vector3 _duelNardaPos, _duelBotStartPos, _duelBotDuelPos, _duelCenter;
        private Quaternion _duelNardaRot, _duelBotRot;
        private Vector3 _duelRightAxis, _duelForwardAxis;

        private RpsChoice _nardaChoice = RpsChoice.None;
        private RpsChoice _botChoice = RpsChoice.None;
        private int _duelOutcome; // +1 Narda wins, -1 Narda loses, 0 tie
        private int _lastBeatStep;
        private bool _koImpactPlayed;

        // V3 Duel VFX & Lighting Objects
        private GameObject _waveObj;
        private Vector3 _waveStart, _waveDir;
        private float _waveTravelled;
        private float _waveNextWakeDist;
        private GameObject _arenaRoot;
        private Transform _arenaFloorTr, _arenaChalkTr, _arenaMistTr, _arenaMonolithsTr, _arenaDomeTr, _arenaEmbersTr;
        private Material _arenaDomeMat;
        private GameObject _tetherRoot;
        private Transform _tetherVortexTr;
        private GameObject _crestNarda, _crestBot;
        private Transform _crestNardaBlL, _crestNardaBlR, _crestBotBlL, _crestBotBlR;
        private GameObject _koHaloNarda, _koHaloBot;
        private GameObject _winMotesRoot;
        private Light _lgtStageKey, _lgtDuelFill, _lgtRimMint, _lgtRimGold, _lgtClashFlash;
        private float _duelAtmosphere01;
        private float _clashFlashIntensity;

        // Cached BLEND map lighting & skybox for 100% clean pocket-dimension dusk transition & restore
        private bool _savedWorldLighting;
        private Light _worldSun;
        private float _origSunIntensity = 1.42f;
        private Color _origAmbSky, _origAmbEq, _origAmbGnd, _origFogCol;
        private float _origFogStart, _origFogEnd;
        private Material _origSkybox;
        private Material _duelSkyboxMat;

        // Silky-Smooth Framerate-Independent Duel Camera State + Damped Sinusoidal Impact Recoil
        private bool _duelCamInit;
        private Vector3 _duelCamPos;
        private Quaternion _duelCamRot;
        private float _duelCamFov = 54f;
        private float _camImpactAge = 99f;
        private float _camImpactDur = 0.28f;
        private float _camImpactAmp;
        private float _camDutchDeg;
        private float _camFlashOverlayAlpha;
        private Color _camFlashOverlayCol = Color.white;

        // OnGUI Shared Styles & Textures
        private Texture2D _whiteTex;
        private Texture2D _radialClearTex;
        private Texture2D _star4Tex;
        private Texture2D _speedRayTex;
        private Texture2D _opticalStreakTex;
        private GUIStyle _pillStyle, _btnStyle, _btnGoldStyle, _btnMintStyle, _bigBannerStyle, _subStyle;

        private void Awake()
        {
            if (tps == null) tps = GetComponent<BlendYoungstarTPSController>();
            _audio = GetComponent<AudioSource>();
            if (_audio == null) _audio = gameObject.AddComponent<AudioSource>();
            CacheBones();
        }

        private void OnEnable()
        {
            CacheBones();
            CaptureWorldLighting();
        }

        private void OnDisable()
        {
            SetPikoSpatialTearPhase(0f);
            CancelEquip(false);
            DestroyPikoPlacementPreview();
            if (_pikoFlightRoot != null) { Destroy(_pikoFlightRoot); _pikoFlightRoot = null; }
            ClearActivePikoBoard();
            _pikoBahayGraceTimer = 0f;
            CleanupDuelImmediate();
        }

        private void CacheBones()
        {
            if (tps != null && tps.animator != null) _anim = tps.animator;
            else _anim = GetComponentInChildren<Animator>(true);

            foreach (var tr in GetComponentsInChildren<Transform>(true))
            {
                string n = tr.name;
                if (n == "spine_01") _boneSpine01 = tr;
                else if (n == "hand_l") _boneHandL = tr;
                else if (n == "hand_r") _boneHandR = tr;
                else if (n == "thumb_03_r" || (n == "thumb_02_r" && _boneThumb3R == null)) _boneThumb3R = tr;
                else if (n == "index_02_r" || (n == "index_03_r" && _boneIndex2R == null)) _boneIndex2R = tr;
                else if (n == "middle_02_r" || (n == "middle_03_r" && _boneMiddle3R == null)) _boneMiddle3R = tr;
                else if (n == "head") _boneHead = tr;
                else if (n == "SK_Prop_Slingshot") _slingshotGo = tr.gameObject;
            }

            _phaseRenderers.Clear();
            foreach (var r in GetComponentsInChildren<Renderer>(true))
            {
                if (r == null) continue;
                bool isFx = false;
                for (Transform p = r.transform; p != null && p != transform; p = p.parent)
                {
                    if (p.name.StartsWith("FX_")) { isFx = true; break; }
                }
                if (!isFx) _phaseRenderers.Add(r);
            }
            if (_phaseMpb == null) _phaseMpb = new MaterialPropertyBlock();
        }

        /// <summary>
        /// 1:1 Blender 5.3 3D Voronoi Spatial-Tear Phase Dissolve across Narda's body, skirt, slingshot & pouch!
        /// </summary>
        private void SetPikoSpatialTearPhase(float phase01)
        {
            float p = Mathf.Clamp01(phase01);
            if (_phaseRenderers.Count == 0) CacheBones();
            if (p <= 0.001f && _lastPhaseApplied <= 0.001f && _lastPhaseApplied >= 0f) return;
            _lastPhaseApplied = p;

            if (_phaseMpb == null) _phaseMpb = new MaterialPropertyBlock();
            _phaseMpb.SetFloat(PropPikoPhaseFactor, p);
            _phaseMpb.SetFloat(PropPikoPhaseOriginY, transform.position.y);

            bool muteShadow = p >= 0.86f;
            for (int i = 0; i < _phaseRenderers.Count; i++)
            {
                var r = _phaseRenderers[i];
                if (r == null) continue;
                var sm = r.sharedMaterial;
                if (sm != null && sm.HasProperty(PropPikoPhaseFactor))
                {
                    r.SetPropertyBlock(p > 0.001f ? _phaseMpb : null);
                    r.shadowCastingMode = muteShadow ? ShadowCastingMode.Off : ShadowCastingMode.On;
                }
                else
                {
                    r.enabled = p < 0.72f;
                }
            }
        }

        private void CaptureWorldLighting()
        {
            if (_savedWorldLighting) return;
            _worldSun = RenderSettings.sun;
            if (_worldSun == null)
            {
                foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.None))
                    if (l.type == LightType.Directional) { _worldSun = l; break; }
            }
            if (_worldSun != null) _origSunIntensity = _worldSun.intensity;
            _origAmbSky = RenderSettings.ambientSkyColor;
            _origAmbEq  = RenderSettings.ambientEquatorColor;
            _origAmbGnd = RenderSettings.ambientGroundColor;
            _origFogCol = RenderSettings.fogColor;
            _origFogStart = RenderSettings.fogStartDistance;
            _origFogEnd   = RenderSettings.fogEndDistance;
            _origSkybox   = RenderSettings.skybox;
            Shader skySh = Shader.Find("Skybox/Procedural");
            if (skySh != null)
            {
                _duelSkyboxMat = new Material(skySh);
                _duelSkyboxMat.SetColor("_SkyTint", new Color(0.003f, 0.044f, 0.038f, 1f));
                _duelSkyboxMat.SetColor("_GroundColor", new Color(0.002f, 0.032f, 0.028f, 1f));
                _duelSkyboxMat.SetFloat("_Exposure", 0.14f);
                _duelSkyboxMat.SetFloat("_AtmosphereThickness", 0.25f);
                _duelSkyboxMat.SetFloat("_SunSize", 0.0f);
                _duelSkyboxMat.SetFloat("_SunSizeConvergence", 10f);
            }
            if (pikoStoneMaterial != null)
            {
                if (pikoStoneMaterial.HasProperty("_EmissionColor"))
                    pikoStoneMaterial.SetColor("_EmissionColor", new Color(0.18f, 0.94f, 0.90f, 1f) * 3.8f);
                if (pikoStoneMaterial.HasProperty("_BaseColor"))
                    pikoStoneMaterial.SetColor("_BaseColor", new Color(1.16f, 1.22f, 1.26f, 1f));
            }
            _savedWorldLighting = true;
        }

        private void SetSlingshotVisible(bool vis)
        {
            // Keep Narda's left-hand slingshot visible (matching Blender approved Piko, Pitik & Bato-Bato-Pik renders!)
            if (_slingshotGo != null && !_slingshotGo.activeSelf)
                _slingshotGo.SetActive(true);
        }

        private void PlayFullBodyState(string stateName, float fade = 0.06f)
        {
            if (_anim == null || !_anim.isActiveAndEnabled) return;
            if (_anim.layerCount > 1)
            {
                _anim.SetLayerWeight(1, 0f);
                _anim.CrossFadeInFixedTime("UpperEmpty", 0.04f, 1, 0f);
            }
            _anim.CrossFadeInFixedTime(stateName, fade, 0, 0f);
        }

        private void PlayUpperBodySkillState(string stateName, float fade = 0.05f)
        {
            if (_anim == null || !_anim.isActiveAndEnabled) return;
            _activeStandingSkillState = stateName;
            // Always keep Layer 1 synced so pressing WASD mid-hold/cast smoothly blends upper-body over legs!
            if (_anim.layerCount > 1)
                _anim.CrossFadeInFixedTime(stateName, fade, 1, 0f);
            // When standing still & grounded & not crouching, ALSO play 100% full-body Blender stance/lunge on Layer 0!
            bool standing = tps == null || (tps.CurrentMoveSpeed < 0.18f && !tps.IsCrouching && !tps.IsSliding);
            _wasMovingWhileSkill = !standing;
            if (standing)
                _anim.CrossFadeInFixedTime(stateName, fade, 0, 0f);
        }

        // =====================================================================
        // PUBLIC SKILL TRIGGER ENTRYPOINTS (Desktop Keys + Mobile Touch!)
        // =====================================================================
        public void TriggerSkillSlot(int slot)
        {
            if (IsFullBodyActionLocked) return;
            // Allow instant Mid-Skip Blink on Slot 1 even during throw follow-through!
            if (slot == 1 && IsPikoInFlight)
            {
                HandlePikoPress();
                return;
            }
            if (Time.time < _upperBodySkillUntil) return;

            if (slot == 1) HandlePikoPress();
            else if (slot == 2) HandlePitikPress();
            else if (slot == 3) HandleUltPress();
        }

        public void TriggerTestPlayerBlindPOV()
        {
            _playerBlindAge = 0f;
            _playerBlindDur = 2.45f;
            _playerBlindRollSeed = Random.value > 0.5f ? 1f : -1f;
            NardaAudioSynth.PlayFlashPop(_audio);
            PlayFullBodyState("Target_PitikBlinded", 0.05f);
            _fullBodyLockUntil = Time.time + 0.60f;
            if (KalyeahVisualStyleSwitcher.Instance != null)
                KalyeahVisualStyleSwitcher.Instance.ShowToast("PITIK BULAG · TARGET BLINDED POV!", 1.8f);
        }

        public void FireEquippedSkillPrimary()
        {
            if (!IsSkillEquipped || IsFullBodyActionLocked) return;
            if (EquippedSkill == NardaEquippedSkill.Piko) LaunchPikoStone();
            else if (EquippedSkill == NardaEquippedSkill.PitikBulag) LaunchPitikFlick(+1f); // Curve Right!
            else if (EquippedSkill == NardaEquippedSkill.BatoPik) LaunchBatoPikWave();
        }

        public void FireEquippedSkillSecondary()
        {
            if (!IsSkillEquipped || IsFullBodyActionLocked) return;
            if (EquippedSkill == NardaEquippedSkill.Piko) DropPikoAtFeet(); // Silent Bahay anchor right under Narda!
            else if (EquippedSkill == NardaEquippedSkill.PitikBulag) LaunchPitikFlick(-1f); // Curve Left!
            else CancelEquip(true);
        }

        public void CancelEquip(bool playReturnIdle)
        {
            if (EquippedSkill == NardaEquippedSkill.None) return;
            EquippedSkill = NardaEquippedSkill.None;
            ActivePromptBanner = "";
            if (_handPikoRoot != null) Destroy(_handPikoRoot);
            if (_handPitikRoot != null) Destroy(_handPitikRoot);
            if (_handUltRoot != null) Destroy(_handUltRoot);
            _handPikoStoneModel = null; _handPikoReticle = null; _handPikoMist = null;
            _handPitikCore = null; _handPitikRing = null; _handPitikSnapHalo = null; _handPitikBubbles = null; _handPitikMist = null;
            _handUltHub = null; _handUltMist = null;
            DestroyPikoPlacementPreview();
            DestroyIsoAimIndicator();
            SetSlingshotVisible(true);
            if (playReturnIdle && _anim != null)
            {
                _activeStandingSkillState = null;
                if (_anim.layerCount > 1)
                    _anim.CrossFadeInFixedTime("UpperEmpty", 0.10f, 1, 0f);
                if (tps == null || (tps.CurrentMoveSpeed < 0.18f && !tps.IsCrouching && !tps.IsSliding))
                    _anim.CrossFadeInFixedTime("Idle", 0.10f, 0, 0f);
            }
        }

        private void HandlePikoPress()
        {
            // Mid-Skip Clutch Blink: pressing [Z] while the pamato is still skipping mid-air blinks immediately to its current spot!
            if (IsPikoInFlight)
            {
                CancelEquip(false);
                TriggerMidSkipPikoBlink();
                return;
            }
            if (IsPikoBeaconActive)
            {
                CancelEquip(false);
                StartPikoBlink();
                return;
            }
            if (EquippedSkill == NardaEquippedSkill.Piko)
            {
                CancelEquip(true);
                return;
            }
            if (PikoCooldownRemaining > 0.05f)
            {
                ShowToast($"PIKO ON COOLDOWN ({PikoCooldownRemaining:F1}s)");
                return;
            }
            CancelEquip(false);
            EquippedSkill = NardaEquippedSkill.Piko;
            SetSlingshotVisible(false);
            PlayUpperBodySkillState("Piko_Equip", 0.05f); // Auto-transitions cleanly into Piko_HoldLoop on Layer 1!
            SpawnHandPikoVisual();
            SpawnPikoPlacementPreview();
            NardaAudioSynth.PlayStoneClack(_audio);
            bool mobile = tps != null && tps.IsMobileMode();
            ActivePromptBanner = mobile
                ? "PIKO PREVIEW · TAP THROW OR DROP AT FEET"
                : "PIKO PREVIEW (4–18m) · [LMB] SKIP THROW · [RMB] DROP AT FEET";
        }

        private void HandlePitikPress()
        {
            if (EquippedSkill == NardaEquippedSkill.PitikBulag)
            {
                CancelEquip(true);
                return;
            }
            if (PitikCooldownRemaining > 0.05f)
            {
                ShowToast($"PITIK BULAG ON COOLDOWN ({PitikCooldownRemaining:F1}s)");
                return;
            }
            CancelEquip(false);
            EquippedSkill = NardaEquippedSkill.PitikBulag;
            SetSlingshotVisible(false);
            PlayUpperBodySkillState("PitikBulag_Equip", 0.05f); // Auto-transitions cleanly into PitikBulag_HoldLoop on Layer 1!
            SpawnHandPitikVisual();
            NardaAudioSynth.PlayPitikSnap(_audio);
            ActivePromptBanner = "PITIK BULAG READY · [LMB] CURVE RIGHT · [RMB] CURVE LEFT";
        }

        private void HandleUltPress()
        {
            if (EquippedSkill == NardaEquippedSkill.BatoPik)
            {
                CancelEquip(true);
                return;
            }
            if (UltCooldownRemaining > 0.05f)
            {
                ShowToast($"BATO-BATO-PIK ON COOLDOWN ({UltCooldownRemaining:F1}s)");
                return;
            }
            CancelEquip(false);
            EquippedSkill = NardaEquippedSkill.BatoPik;
            SetSlingshotVisible(false);
            PlayUpperBodySkillState("Ult_BatoPik_Equip", 0.05f); // Auto-transitions cleanly into Ult_BatoPik_HoldLoop on Layer 1!
            SpawnHandUltVisual();
            SpawnIsoAimIndicator();
            NardaAudioSynth.PlayDuelBeat(_audio, 1.15f);
            ActivePromptBanner = "BATO-BATO PIK READY (5.6m × 28m CORRIDOR) · [LMB] UNLEASH · [RMB] CANCEL";
        }

        // =====================================================================
        // HAND-HELD EQUIP VISUALS (100% REAL BLENDER MESHES, SCALES & SHADERS!)
        // =====================================================================
        private void SpawnHandPikoVisual()
        {
            if (_handPikoRoot != null) Destroy(_handPikoRoot);
            // World-oriented palm root pinned in LateUpdate so parabolic toss-and-catch arcs fly straight UP in world +Y!
            _handPikoRoot = new GameObject("FX_Hand_PikoStone");
            _handPikoStoneModel = NardaVFXFactory.SpawnPikoStone(_handPikoRoot.transform, pikoStoneMaterial);
            _handPikoStoneModel.transform.localScale = Vector3.one * 0.72f;

            // Exact Blender V2 sleek hard-light reticle + 3 micro orbiting prisms + wispy palm mist aura!
            NardaVFXFactory.SpawnPikoV2HandReticle(_handPikoRoot.transform, out _handPikoReticle, out _handPikoMist);
        }

        private void SpawnHandPitikVisual()
        {
            if (_handPitikRoot != null) Destroy(_handPitikRoot);
            // 1:1 Blender V5 Multi-Layer Pixar x Overwatch Chalk Starburst + Twin Mint/Gold Swirl Ribbons + Snap Halo + Iridescent Bubbles!
            _handPitikRoot = NardaVFXFactory.SpawnPitikV5HandStarburst(
                null, out _handPitikCore, out _handPitikRing, out _handPitikSnapHalo, out _handPitikBubbles, out _handPitikMist);
        }

        private void SpawnHandUltVisual()
        {
            if (_handUltRoot != null) Destroy(_handUltRoot);
            // 1:1 Blender Option D Miniature Orbiting Puffy 3D Chalk RPS Trinity cradled cleanly above upturned LEFT palm (_boneHandL)!
            _handUltRoot = NardaVFXFactory.SpawnUltV3HandTrinity(null, out _handUltHub, out _handUltMist);
        }

        private void SpawnIsoAimIndicator()
        {
            DestroyIsoAimIndicator();
            _isoAimRoot = NardaVFXFactory.SpawnUltV3IsoAimIndicator(
                out _isoChalkNormalMat, out _isoChalkXrayMat,
                out _isoLaneNormalMat, out _isoLaneXrayMat,
                out _isoTargetLockRing, out _isoLockRingMat);
            UpdateIsoAimIndicator();
        }

        private void DestroyIsoAimIndicator()
        {
            if (_isoAimRoot != null) { Destroy(_isoAimRoot); _isoAimRoot = null; }
            if (_isoTargetLockRing != null) { Destroy(_isoTargetLockRing.gameObject); _isoTargetLockRing = null; }
            if (_isoChalkNormalMat != null) { Destroy(_isoChalkNormalMat); _isoChalkNormalMat = null; }
            if (_isoChalkXrayMat != null) { Destroy(_isoChalkXrayMat); _isoChalkXrayMat = null; }
            if (_isoLaneNormalMat != null) { Destroy(_isoLaneNormalMat); _isoLaneNormalMat = null; }
            if (_isoLaneXrayMat != null) { Destroy(_isoLaneXrayMat); _isoLaneXrayMat = null; }
            if (_isoLockRingMat != null) { Destroy(_isoLockRingMat); _isoLockRingMat = null; }
            _isoLockedTarget = null;
            _isoLockedDist = 0f;
        }

        private void UpdateIsoAimIndicator()
        {
            if (_isoAimRoot == null) return;
            Vector3 fwd = GetAimForwardPlanar();
            Vector3 origin = new Vector3(transform.position.x, transform.position.y + 0.045f, transform.position.z);
            _isoAimRoot.transform.SetPositionAndRotation(origin, Quaternion.LookRotation(fwd, Vector3.up));

            // Scan ALL alive enemies inside the 5.6m wide x 28.0m long Iso corridor (pierces walls & cover!)
            _isoLockedTarget = FindBotInIsoCorridor(transform.position, fwd, UltCorridorWidth * 0.5f, UltCorridorLength, out _isoLockedDist);
            bool locked = _isoLockedTarget != null;

            Color cLead = locked ? NardaVFXFactory.ColPitikSolarHot : NardaVFXFactory.ColPikoIceCyan;
            Color cRail = locked ? NardaVFXFactory.ColPikoAmberGold : NardaVFXFactory.ColPikoJade;
            if (_isoChalkNormalMat != null)
            {
                _isoChalkNormalMat.SetColor("_ChalkColor", locked ? NardaVFXFactory.ColPitikSolarHot : NardaVFXFactory.ColPikoChalkCream);
                _isoChalkNormalMat.SetColor("_RiftColor", cRail);
                _isoChalkNormalMat.SetFloat("_Strength", locked ? 2.35f : 1.65f);
            }
            if (_isoChalkXrayMat != null)
            {
                _isoChalkXrayMat.SetColor("_ChalkColor", cLead);
                _isoChalkXrayMat.SetColor("_RiftColor", cRail);
            }
            if (_isoLaneNormalMat != null)
            {
                _isoLaneNormalMat.SetColor("_LeadColor", cLead);
                _isoLaneNormalMat.SetColor("_TrailColor", cRail);
                _isoLaneNormalMat.SetFloat("_Strength", locked ? 2.15f : 1.55f);
            }
            if (_isoLaneXrayMat != null)
            {
                _isoLaneXrayMat.SetColor("_LeadColor", cLead);
                _isoLaneXrayMat.SetColor("_TrailColor", locked ? NardaVFXFactory.ColPikoAmberGold : NardaVFXFactory.ColPikoMistDeep);
            }

            if (_isoTargetLockRing != null)
            {
                _isoTargetLockRing.gameObject.SetActive(locked);
                if (locked)
                {
                    _isoTargetLockRing.position = _isoLockedTarget.transform.position + Vector3.up * 0.04f;
                    _isoTargetLockRing.Rotate(0f, 120f * Time.deltaTime, 0f);
                    float p = 1.05f + Mathf.Sin(Time.time * 7.5f) * 0.12f;
                    _isoTargetLockRing.localScale = new Vector3(p, 1f, p);
                }
            }

            ActivePromptBanner = locked
                ? $"ISO CORRIDOR LOCKED: {_isoLockedTarget.BotLabel} ({_isoLockedDist:F1}m) · [LMB] PULL INTO DUEL!"
                : "BATO-BATO PIK READY (5.6m × 28m CORRIDOR) · [LMB] UNLEASH · [RMB] CANCEL";
        }

        private BlendTargetBot FindBotInIsoCorridor(Vector3 origin, Vector3 fwd, float halfWidth, float maxLength, out float hitForwardDist)
        {
            BlendTargetBot closest = null;
            float bestZ = maxLength + 1f;
            Vector3 right = Vector3.Cross(Vector3.up, fwd).normalized;
            for (int i = 0; i < BlendTargetBot.AllActive.Count; i++)
            {
                var b = BlendTargetBot.AllActive[i];
                if (b == null || !b.IsAlive || b.IsInDuel) continue;
                Vector3 rel = b.transform.position - origin;
                float z = Vector3.Dot(rel, fwd);
                if (z < 0.45f || z > maxLength) continue;
                float x = Mathf.Abs(Vector3.Dot(rel, right));
                // Include bot capsule radius (0.30m) for generous, fair Valorant Iso corridor catching!
                if (x > halfWidth + 0.30f) continue;
                if (Mathf.Abs(rel.y) > 4.2f) continue;
                if (z < bestZ) { bestZ = z; closest = b; }
            }
            hitForwardDist = closest != null ? bestZ : maxLength;
            return closest;
        }

        // =====================================================================
        // SKILL 1 V3: HOPSCOTCH BLINK (PIKO) — LIVE PLACEMENT PREVIEW + 1-WALL RICOCHET +
        //             MID-SKIP BLINK + SILENT DROP-AT-FEET + INTERACTIVE REAL-SCALE PIKO BOARD!
        // =====================================================================
        private void SpawnPikoPlacementPreview()
        {
            DestroyPikoPlacementPreview();
            _pikoPreviewArcRoot = NardaVFXFactory.SpawnPikoV3SkipPreviewArc(
                out _pikoPreviewLine, out _pikoPreviewBounce1, out _pikoPreviewBounce2,
                out _pikoPreviewWallRing, out _pikoPreviewArcMat, out _pikoPreviewWallRingMat);

            _pikoPreviewBoardRoot = new GameObject("FX_Piko_V3_PreviewBoardGhost");
            NardaVFXFactory.SpawnPikoV3FullBoard(
                _pikoPreviewBoardRoot.transform,
                isPreviewGhost: true,
                out _pikoPreviewBoardCell,
                out _pikoPreviewBoardMist,
                out _,
                out _pikoPreviewBoardMat,
                out _pikoPreviewCellMat,
                out _pikoPreviewMistMat);

            UpdatePikoPlacementPreview();
        }

        private void DestroyPikoPlacementPreview()
        {
            if (_pikoPreviewArcRoot != null) { Destroy(_pikoPreviewArcRoot); _pikoPreviewArcRoot = null; }
            if (_pikoPreviewBoardRoot != null) { Destroy(_pikoPreviewBoardRoot); _pikoPreviewBoardRoot = null; }
            _pikoPreviewLine = null;
            _pikoPreviewBounce1 = null;
            _pikoPreviewBounce2 = null;
            _pikoPreviewWallRing = null;
            _pikoPreviewArcMat = null;
            _pikoPreviewWallRingMat = null;
            _pikoPreviewBoardCell = null;
            _pikoPreviewBoardMist = null;
            _pikoPreviewBoardMat = null;
            _pikoPreviewCellMat = null;
            _pikoPreviewMistMat = null;
        }

        private Vector3 SnapToWalkableGround(Vector3 pt, float refY)
        {
            if (Physics.Raycast(new Vector3(pt.x, refY + 3.8f, pt.z), Vector3.down, out RaycastHit gHit, 10.5f, environmentMask, QueryTriggerInteraction.Ignore))
                return new Vector3(pt.x, gHit.point.y, pt.z);
            return new Vector3(pt.x, refY, pt.z);
        }

        private PikoSkipPlan ComputePikoSkipPlan()
        {
            Vector3 handOrigin = _boneHandR != null
                ? _boneHandR.position
                : (transform.position + Vector3.up * 0.78f + transform.forward * 0.32f);
            Vector3 fwd = GetAimForwardPlanar();
            Camera cam = Camera.main;

            // Pitch + direct ground-aim distance control (4.0m – 18.0m) for zero blind throwing!
            float desiredDist = 11.5f;
            if (cam != null)
            {
                Vector3 camFwd = cam.transform.forward;
                float pitchDist = Mathf.Lerp(PikoMinRange, PikoMaxRange, Mathf.InverseLerp(-0.58f, 0.30f, camFwd.y));
                desiredDist = pitchDist;

                // If aiming directly down onto street/bridge ground inside [3.5..18m], snap smoothly to where crosshair points!
                Vector3 camPos = cam.transform.position;
                float skipPastPlayer = Mathf.Max(0.8f, Vector3.Dot(transform.position - camPos, camFwd) + 0.65f);
                if (Physics.Raycast(camPos + camFwd * skipPastPlayer, camFwd, out RaycastHit aimHit, 26f, environmentMask, QueryTriggerInteraction.Ignore))
                {
                    if (aimHit.normal.y > 0.62f)
                    {
                        Vector3 dPlanar = aimHit.point - transform.position;
                        dPlanar.y = 0f;
                        float d = dPlanar.magnitude;
                        if (d >= 3.0f && d <= PikoMaxRange)
                            desiredDist = Mathf.Clamp(d, PikoMinRange, PikoMaxRange);
                    }
                }
            }
            desiredDist = Mathf.Clamp(desiredDist, PikoMinRange, PikoMaxRange);

            Vector3 waist = transform.position + Vector3.up * 0.58f;
            var plan = new PikoSkipPlan
            {
                startPos = handOrigin,
                boardFwd = fwd,
                hasRicochet = false,
                ricochetT = 0f
            };

            // 1-Bounce Barangay Wall Ricochet Check!
            Vector3 landXZ;
            if (Physics.Raycast(waist, fwd, out RaycastHit wHit, desiredDist, environmentMask, QueryTriggerInteraction.Ignore) &&
                Mathf.Abs(wHit.normal.y) < 0.58f && wHit.distance > 0.75f)
            {
                Vector3 wallN = new Vector3(wHit.normal.x, 0f, wHit.normal.z);
                if (wallN.sqrMagnitude < 0.001f) wallN = -fwd;
                wallN.Normalize();

                Vector3 ricPt = wHit.point + wallN * 0.28f;
                Vector3 reflDir = Vector3.Reflect(fwd, wallN);
                reflDir.y = 0f;
                if (reflDir.sqrMagnitude < 0.001f) reflDir = wallN;
                reflDir.Normalize();

                float leg1 = Mathf.Max(0.6f, wHit.distance - 0.22f);
                float remDist = Mathf.Clamp((desiredDist - leg1) * 0.85f, 1.8f, 10.5f);
                if (Physics.Raycast(ricPt, reflDir, out RaycastHit wHit2, remDist, environmentMask, QueryTriggerInteraction.Ignore) &&
                    Mathf.Abs(wHit2.normal.y) < 0.58f)
                {
                    remDist = Mathf.Max(0.65f, wHit2.distance - 0.55f);
                }

                landXZ = ricPt + reflDir * remDist;
                plan.hasRicochet = true;
                plan.ricochetNormal = wallN;
                plan.ricochetPos = SnapToWalkableGround(ricPt, transform.position.y) + Vector3.up * 0.36f;
                plan.totalDist = leg1 + remDist;
                plan.ricochetT = Mathf.Clamp(leg1 / Mathf.Max(0.1f, plan.totalDist), 0.14f, 0.88f);
                plan.boardFwd = reflDir;
            }
            else
            {
                landXZ = transform.position + fwd * desiredDist;
                plan.totalDist = desiredDist;
            }

            plan.landPos = SnapToWalkableGround(landXZ, transform.position.y);
            plan.bounce1Pos = SnapToWalkableGround(plan.SamplePosition(0.56f), plan.landPos.y);
            plan.bounce2Pos = SnapToWalkableGround(plan.SamplePosition(0.82f), plan.landPos.y);
            return plan;
        }

        private void UpdatePikoPlacementPreview()
        {
            if (_pikoPreviewLine == null || _pikoPreviewBoardRoot == null) return;
            _pikoPreviewPlan = ComputePikoSkipPlan();

            const int samples = 36;
            _pikoPreviewLine.positionCount = samples;
            for (int i = 0; i < samples; i++)
            {
                float t = i / (float)(samples - 1);
                _pikoPreviewLine.SetPosition(i, _pikoPreviewPlan.SamplePosition(t));
            }

            if (_pikoPreviewArcMat != null)
            {
                _pikoPreviewArcMat.SetColor("_ChalkColor", _pikoPreviewPlan.hasRicochet ? NardaVFXFactory.ColPitikSolarHot : NardaVFXFactory.ColPikoChalkCream);
                _pikoPreviewArcMat.SetColor("_RiftColor", _pikoPreviewPlan.hasRicochet ? NardaVFXFactory.ColPikoAmberGold : NardaVFXFactory.ColPikoIceCyan);
            }

            if (_pikoPreviewBounce1 != null)
            {
                _pikoPreviewBounce1.position = _pikoPreviewPlan.bounce1Pos + Vector3.up * 0.022f;
                _pikoPreviewBounce1.Rotate(0f, 65f * Time.deltaTime, 0f);
            }
            if (_pikoPreviewBounce2 != null)
            {
                _pikoPreviewBounce2.position = _pikoPreviewPlan.bounce2Pos + Vector3.up * 0.022f;
                _pikoPreviewBounce2.Rotate(0f, -85f * Time.deltaTime, 0f);
            }
            if (_pikoPreviewWallRing != null)
            {
                _pikoPreviewWallRing.gameObject.SetActive(_pikoPreviewPlan.hasRicochet);
                if (_pikoPreviewPlan.hasRicochet)
                {
                    _pikoPreviewWallRing.position = _pikoPreviewPlan.ricochetPos;
                    _pikoPreviewWallRing.rotation = Quaternion.LookRotation(_pikoPreviewPlan.ricochetNormal, Vector3.up) * Quaternion.Euler(90f, Time.time * 120f, 0f);
                }
            }

            // Grounded ghosted real-scale 1.88m x 4.56m Filipino Piko board aligned to landing throw/ricochet forward!
            _pikoPreviewBoardRoot.transform.SetPositionAndRotation(
                _pikoPreviewPlan.landPos + Vector3.up * 0.012f,
                Quaternion.LookRotation(_pikoPreviewPlan.boardFwd, Vector3.up));

            if (_pikoPreviewCellMat != null)
            {
                float pulse = 1.45f + 0.35f * Mathf.Sin(Time.time * 5.2f);
                _pikoPreviewCellMat.SetFloat("_Strength", pulse);
            }

            bool mobile = tps != null && tps.IsMobileMode();
            string bankTag = _pikoPreviewPlan.hasRicochet ? " · BANK RICOCHET!" : "";
            ActivePromptBanner = mobile
                ? $"PIKO ({_pikoPreviewPlan.totalDist:F1}m{bankTag}) · TAP THROW OR DROP"
                : $"PIKO ({_pikoPreviewPlan.totalDist:F1}m{bankTag}) · [LMB] SKIP THROW · [RMB] DROP AT FEET";
        }

        private void LaunchPikoStone()
        {
            PikoSkipPlan plan = ComputePikoSkipPlan();
            EquippedSkill = NardaEquippedSkill.None;
            ActivePromptBanner = "";
            if (_handPikoRoot != null) Destroy(_handPikoRoot);
            _handPikoReticle = null;
            _handPikoMist = null;
            DestroyPikoPlacementPreview();

            _pikoActivePlan = plan;
            _pikoThrowFwd = plan.boardFwd;
            Vector3 launchLook = GetAimForwardPlanar();
            transform.rotation = Quaternion.LookRotation(launchLook, Vector3.up);

            // 1:1 Blender V2 Movement-Aware Throw Dispatch (Air / Crouch / Run / Stand — zero locomotion freeze!)
            bool grounded = tps == null || tps.IsGrounded;
            if (!grounded)
            {
                PlayFullBodyState("Piko_AirThrow", 0.04f);
                _fullBodyMoveSkillUntil = Time.time + 0.64f;
            }
            else if (tps != null && tps.IsCrouching)
            {
                PlayFullBodyState("Piko_CrouchThrow", 0.04f);
                _fullBodyMoveSkillUntil = Time.time + 0.64f;
            }
            else if (tps != null && (tps.IsSprinting || tps.CurrentMoveSpeed > 3.2f))
            {
                PlayFullBodyState("Piko_RunThrow", 0.04f);
                _fullBodyMoveSkillUntil = Time.time + 0.64f;
            }
            else
            {
                PlayUpperBodySkillState("Piko_Throw", 0.04f);
                _upperBodySkillUntil = Time.time + 0.72f;
            }
            NardaAudioSynth.PlayStoneClack(_audio);

            // Spawn flying spinning SM_Prop_PikoStone with twin Jade-Cyan/Amber kinetic ribbons + misty vapor sheath!
            if (_pikoFlightRoot != null) Destroy(_pikoFlightRoot);
            ClearActivePikoBoard();
            _pikoFlightRoot = new GameObject("FX_Piko_FlyingStone");
            _pikoFlightRoot.transform.position = plan.startPos;
            var stone = NardaVFXFactory.SpawnPikoStone(_pikoFlightRoot.transform, pikoStoneMaterial);
            stone.transform.localScale = Vector3.one * 1.18f;
            NardaVFXFactory.AddPikoV2KineticTrail(_pikoFlightRoot);

            _pikoFlightAge = 0f;
            _pikoFlightDur = Mathf.Clamp(plan.totalDist / 16.5f, 0.34f, 0.92f);
            _pikoSkip1Done = false;
            _pikoSkip2Done = false;
            _pikoRicochetDone = false;
        }

        private void DropPikoAtFeet()
        {
            EquippedSkill = NardaEquippedSkill.None;
            ActivePromptBanner = "";
            if (_handPikoRoot != null) Destroy(_handPikoRoot);
            _handPikoReticle = null;
            _handPikoMist = null;
            DestroyPikoPlacementPreview();

            if (_pikoFlightRoot != null) { Destroy(_pikoFlightRoot); _pikoFlightRoot = null; }
            _pikoThrowFwd = GetAimForwardPlanar();
            Vector3 dropPos = SnapToWalkableGround(transform.position, transform.position.y);

            // Quick subtle wrist-drop motion + soft silent clack (zero loud broadcast!)
            PlayUpperBodySkillState("Piko_Throw", 0.04f);
            _upperBodySkillUntil = Time.time + 0.28f;
            if (_audio != null) _audio.pitch = 1.18f;
            NardaAudioSynth.PlayStoneClack(_audio);
            if (_audio != null) _audio.pitch = 1.0f;

            SpawnPikoBeacon(dropPos, silentDrop: true);
        }

        private void TriggerMidSkipPikoBlink()
        {
            if (_pikoFlightRoot == null) return;
            Vector3 curr = _pikoFlightRoot.transform.position;
            Destroy(_pikoFlightRoot);
            _pikoFlightRoot = null;

            Vector3 snapPos = SnapToWalkableGround(curr, _pikoActivePlan.landPos.y);
            SpawnPikoBeacon(snapPos, silentDrop: false, silentToast: true);
            ShowToast("MID-SKIP BLINK!", 1.3f);
            StartPikoBlink();
        }

        private void TickPikoFlight()
        {
            if (_pikoFlightRoot == null) return;
            _pikoFlightAge += Time.deltaTime;
            float t = Mathf.Clamp01(_pikoFlightAge / _pikoFlightDur);

            Vector3 pos = _pikoActivePlan.SamplePosition(t);

            if (_pikoActivePlan.hasRicochet && !_pikoRicochetDone && t >= _pikoActivePlan.ricochetT)
            {
                _pikoRicochetDone = true;
                NardaAudioSynth.PlayTieClink(_audio);
                NardaVFXFactory.SpawnPikoV2SkipImpact(_pikoActivePlan.ricochetPos, secondBounce: false);
            }
            if (!_pikoSkip1Done && t >= 0.56f)
            {
                _pikoSkip1Done = true;
                NardaAudioSynth.PlayStoneClack(_audio);
                NardaVFXFactory.SpawnPikoV2SkipImpact(new Vector3(pos.x, _pikoActivePlan.landPos.y + 0.015f, pos.z), secondBounce: false);
            }
            if (!_pikoSkip2Done && t >= 0.82f)
            {
                _pikoSkip2Done = true;
                NardaAudioSynth.PlayStoneClack(_audio);
                NardaVFXFactory.SpawnPikoV2SkipImpact(new Vector3(pos.x, _pikoActivePlan.landPos.y + 0.015f, pos.z), secondBounce: true);
            }

            _pikoFlightRoot.transform.position = pos;
            _pikoFlightRoot.transform.Rotate(0f, 760f * Time.deltaTime, 45f * Time.deltaTime);

            if (t >= 1f)
            {
                Destroy(_pikoFlightRoot);
                _pikoFlightRoot = null;
                SpawnPikoBeacon(_pikoActivePlan.landPos, silentDrop: false);
            }
        }

        private void ClearActivePikoBoard()
        {
            if (_pikoBeaconRoot != null) Destroy(_pikoBeaconRoot);
            _pikoBeaconRoot = null;
            _pikoBeaconStone = null;
            _pikoBeaconActiveCell = null;
            _pikoBeaconPrism = null;
            _pikoBeaconGroundMist = null;
            _pikoBoardMat = null;
            _pikoBoardCellMat = null;
            _pikoBoardMistMat = null;
            _pikoBeaconTimer = 0f;
            _pikoPostArriveTimer = 0f;
            _pikoTayaCooldowns.Clear();
        }

        private void SpawnPikoBeacon(Vector3 pos, bool silentDrop, bool silentToast = false)
        {
            ClearActivePikoBoard();
            _pikoBeaconRoot = new GameObject("FX_Piko_V3_InteractiveBoard");
            _pikoBoardPos = pos + Vector3.up * 0.008f;
            _pikoBoardRot = _pikoThrowFwd.sqrMagnitude > 0.001f
                ? Quaternion.LookRotation(_pikoThrowFwd, Vector3.up)
                : transform.rotation;
            _pikoBeaconRoot.transform.SetPositionAndRotation(_pikoBoardPos, _pikoBoardRot);

            // Real-scale 1.88m x 4.56m Blender 5.3 Filipino Piko Board centered at Square 4 (X)!
            NardaVFXFactory.SpawnPikoV3FullBoard(
                _pikoBeaconRoot.transform,
                isPreviewGhost: false,
                out _pikoBeaconActiveCell,
                out _pikoBeaconGroundMist,
                out _pikoBeaconPrism,
                out _pikoBoardMat,
                out _pikoBoardCellMat,
                out _pikoBoardMistMat);

            // Resting pamato stone cleanly beside Square 4's chalk X!
            var stoneGo = NardaVFXFactory.SpawnPikoStone(_pikoBeaconRoot.transform, pikoStoneMaterial);
            stoneGo.transform.localPosition = new Vector3(-0.18f, 0.026f, -0.14f);
            stoneGo.transform.localScale = Vector3.one * 1.18f;
            _pikoBeaconStone = stoneGo.transform;

            if (!silentDrop)
                NardaVFXFactory.SpawnPikoV2SkipImpact(pos + Vector3.up * 0.015f, secondBounce: false);
            _pikoBeaconTimer = pikoBeaconDuration;
            _pikoPostArriveTimer = 0f;
            SetSlingshotVisible(true);
            if (!silentToast)
            {
                ShowToast(silentDrop
                    ? "BAHAY ANCHOR DROPPED · PRESS [Z] TO SNAP BACK!"
                    : "PIKO BOARD SET · PRESS [Z] TO BLINK!", 1.8f);
            }
        }

        private void StartPikoBlink()
        {
            if (_pikoBeaconRoot == null) return;
            _blinkPhase = BlinkPhase.Depart;
            _blinkTimer = 0f;
            _blinkStartedAirborne = tps != null && !tps.IsGrounded;
            _blinkStartedMoving = tps != null && (tps.IsSprinting || tps.CurrentMoveSpeed > 1.8f);

            Vector3 toBeacon = _pikoBeaconRoot.transform.position - transform.position;
            toBeacon.y = 0f;
            _blinkWarpFwd = toBeacon.sqrMagnitude > 0.01f ? toBeacon.normalized : transform.forward;
            transform.rotation = Quaternion.LookRotation(_blinkWarpFwd, Vector3.up);

            SetSlingshotVisible(false);
            PlayFullBodyState(_blinkStartedAirborne ? "Piko_AirBlinkDepart" : "Piko_BlinkDepart", 0.04f);
            NardaAudioSynth.PlayBlinkWarp(_audio);

            NardaVFXFactory.SpawnPikoV2WarpBurst(transform.position, _blinkWarpFwd, isArrive: false);
        }

        private void TickPikoBeaconAndBlink()
        {
            if (_pikoBahayGraceTimer > 0f)
                _pikoBahayGraceTimer = Mathf.Max(0f, _pikoBahayGraceTimer - Time.deltaTime);

            if (_pikoBeaconRoot != null)
            {
                if (_pikoBeaconPrism != null)
                {
                    _pikoBeaconPrism.localPosition = Vector3.up * (0.30f + Mathf.Sin(Time.time * 3.8f) * 0.045f);
                    _pikoBeaconPrism.Rotate(0f, 125f * Time.deltaTime, 0f);
                }
                if (_pikoBeaconGroundMist != null)
                {
                    float mp = 1f + Mathf.Sin(Time.time * 2.1f) * 0.03f;
                    _pikoBeaconGroundMist.localScale = new Vector3(mp, 1.0f, mp);
                }

                // Active Beacon Countdown (before blink) OR Post-Arrival Persistence (4.0s Bahay playground!)
                if (_pikoBeaconTimer > 0f)
                {
                    _pikoBeaconTimer -= Time.deltaTime;
                    if (_pikoBeaconTimer <= 0f && _blinkPhase == BlinkPhase.None)
                    {
                        ClearActivePikoBoard();
                        _pikoReadyAt = Time.time + pikoCooldown * 0.5f;
                    }
                }
                else if (_pikoPostArriveTimer > 0f)
                {
                    _pikoPostArriveTimer -= Time.deltaTime;
                    float fade = Mathf.Clamp01(_pikoPostArriveTimer / 0.70f);
                    if (_pikoBoardMat != null) _pikoBoardMat.SetFloat("_Alpha", 0.95f * fade);
                    if (_pikoBoardCellMat != null) _pikoBoardCellMat.SetFloat("_Alpha", 0.97f * fade);
                    if (_pikoBoardMistMat != null) _pikoBoardMistMat.SetFloat("_Alpha", 0.82f * fade);
                    if (_pikoPostArriveTimer <= 0f)
                        ClearActivePikoBoard();
                }

                // Interactive Option B Board Gameplay: Narda's Bahay Agility Boost + Enemy "TAYA!" Line-Step Foul!
                if (_pikoBeaconRoot != null)
                    TickPikoBoardZoneEffects();
            }

            if (_blinkPhase == BlinkPhase.Depart)
            {
                _blinkTimer += Time.deltaTime;
                float u = Mathf.Clamp01(_blinkTimer / 0.24f);
                _blinkFovKick = Mathf.Lerp(0f, 13.5f, u);
                _blinkWarpAlpha = Mathf.Sin(u * Mathf.PI) * 0.72f;
                SetPikoSpatialTearPhase(Mathf.SmoothStep(0f, 1f, u));

                if (_blinkTimer >= 0.24f)
                {
                    Vector3 dest = _pikoBeaconRoot != null ? _pikoBoardPos : transform.position;
                    // Pick up pamato + prism on arrival, but KEEP the full 1.88m x 4.56m Piko Board alive for 4.0s!
                    if (_pikoBeaconRoot != null)
                    {
                        if (_pikoBeaconStone != null) { Destroy(_pikoBeaconStone.gameObject); _pikoBeaconStone = null; }
                        if (_pikoBeaconPrism != null) { Destroy(_pikoBeaconPrism.gameObject); _pikoBeaconPrism = null; }
                    }
                    _pikoBeaconTimer = 0f;
                    _pikoPostArriveTimer = PikoPostArriveDuration;
                    _pikoBahayGraceTimer = 0.60f;
                    _pikoReadyAt = Time.time + pikoCooldown;

                    if (tps != null) tps.TeleportTo(dest + Vector3.up * 0.04f, tps.GetCameraYaw());
                    _blinkArriveRun = _blinkStartedMoving || IsPlayerHoldingMoveInput();
                    _blinkArriveDur = _blinkArriveRun ? 0.26f : 0.34f;
                    PlayFullBodyState(_blinkArriveRun ? "Piko_BlinkArriveRun" : "Piko_BlinkArrive", 0.02f);

                    NardaVFXFactory.SpawnPikoV2WarpBurst(dest, _blinkWarpFwd, isArrive: true);
                    _blinkPhase = BlinkPhase.Arrive;
                    _blinkTimer = 0f;
                }
            }
            else if (_blinkPhase == BlinkPhase.Arrive)
            {
                _blinkTimer += Time.deltaTime;
                float u = Mathf.Clamp01(_blinkTimer / _blinkArriveDur);
                _blinkFovKick = Mathf.Lerp(-5.5f, 0f, u);
                _blinkWarpAlpha = Mathf.Lerp(0.38f, 0f, u);
                float reform = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(_blinkTimer / 0.18f));
                SetPikoSpatialTearPhase(1f - reform);

                if (_blinkTimer >= _blinkArriveDur)
                {
                    SetPikoSpatialTearPhase(0f);
                    _blinkPhase = BlinkPhase.None;
                    _blinkFovKick = 0f;
                    _blinkWarpAlpha = 0f;
                    SetSlingshotVisible(true);
                    bool keepMoving = _blinkArriveRun || IsPlayerHoldingMoveInput();
                    PlayFullBodyState(keepMoving ? "Run" : "Idle", 0.08f);
                }
            }
        }

        private bool IsPointInsidePikoBoard(Vector3 worldPos)
        {
            Vector3 local = Quaternion.Inverse(_pikoBoardRot) * (worldPos - _pikoBoardPos);
            // Exact real-scale Blender board bounds mapped to Unity: width [-0.96..+0.96], length Sq1 (-1.84) .. Buwan (+2.72)!
            return Mathf.Abs(local.x) <= 0.98f && local.z >= -1.86f && local.z <= 2.74f && Mathf.Abs(local.y) <= 1.85f;
        }

        private void TickPikoBoardZoneEffects()
        {
            // 1. Narda's Bahay Agility Boost (+28% hop speed & +18% jump height inside her own chalk squares!)
            bool nardaOnBoard = !IsDuelActive && IsPointInsidePikoBoard(transform.position);
            if (nardaOnBoard)
            {
                _pikoBahayGraceTimer = 0.35f;
                if (_pikoBoardCellMat != null)
                    _pikoBoardCellMat.SetFloat("_Strength", 2.35f + 0.45f * Mathf.Sin(Time.time * 8.5f));

                bool movingOrHopping = tps != null && (tps.CurrentMoveSpeed > 0.65f || !tps.IsGrounded);
                if (movingOrHopping && Time.time >= _pikoNextBahayPuffAt)
                {
                    _pikoNextBahayPuffAt = Time.time + 0.28f;
                    NardaVFXFactory.SpawnPikoV3BahayFootPuff(transform.position);
                }
            }
            else if (_pikoBoardCellMat != null)
            {
                _pikoBoardCellMat.SetFloat("_Strength", 1.95f + 0.25f * Mathf.Sin(Time.time * 4.0f));
            }

            // 2. Enemy Line-Step Foul ("TAYA!") — coral-marigold ring + chime + 1.5s reveal + 25% slow (1.2s)!
            float now = Time.time;
            for (int i = 0; i < BlendTargetBot.AllActive.Count; i++)
            {
                var bot = BlendTargetBot.AllActive[i];
                if (bot == null || !bot.IsAlive || bot.IsInDuel) continue;
                if (!IsPointInsidePikoBoard(bot.transform.position)) continue;

                if (_pikoTayaCooldowns.TryGetValue(bot, out float readyAt) && now < readyAt)
                    continue;
                _pikoTayaCooldowns[bot] = now + PikoTayaBotCooldown;

                bot.TriggerPikoTayaFoul(slowDuration: 1.2f, slowMultiplier: 0.75f, revealDuration: 1.5f);
                NardaVFXFactory.SpawnPikoV3TayaFoulBurst(bot.transform.position);
                NardaAudioSynth.PlayTieClink(_audio);
                PlaytestHitmarker.Trigger(NardaVFXFactory.ColPikoTayaCoral, false);
                ShowToast($"TAYA! {bot.BotLabel} STEPPED ON PIKO · REVEALED & SLOWED!", 1.5f);
            }
        }

        // =====================================================================
        // SKILL 2 V2: BLINDMAN'S FLICK (PITIK BULAG) — 1:1 BLENDER V2 IMPLEMENTATION
        // =====================================================================
        private void LaunchPitikFlick(float curveSign)
        {
            EquippedSkill = NardaEquippedSkill.None;
            ActivePromptBanner = "";
            if (_handPitikRoot != null) Destroy(_handPitikRoot);
            _handPitikCore = null;
            _handPitikRing = null;
            _handPitikSnapHalo = null;
            _handPitikBubbles = null;
            _handPitikMist = null;

            Vector3 fwd = GetAimForwardPlanar();
            Vector3 right = Vector3.Cross(Vector3.up, fwd).normalized;
            transform.rotation = Quaternion.LookRotation(fwd, Vector3.up);

            Vector3 origin = _boneThumb3R != null ? _boneThumb3R.position : (transform.position + Vector3.up * 0.78f + fwd * 0.35f);
            string dirTag = curveSign > 0f ? "R" : "L";

            // 1:1 Blender V2 Movement-Aware Flick Dispatch (Air / Crouch / Run / Stand — zero locomotion freeze!)
            bool grounded = tps == null || tps.IsGrounded;
            if (!grounded)
            {
                PlayFullBodyState("PitikBulag_AirFlick" + dirTag, 0.03f);
                _fullBodyMoveSkillUntil = Time.time + 0.62f;
            }
            else if (tps != null && tps.IsCrouching)
            {
                PlayFullBodyState("PitikBulag_CrouchFlick" + dirTag, 0.03f);
                _fullBodyMoveSkillUntil = Time.time + 0.62f;
            }
            else if (tps != null && (tps.IsSprinting || tps.CurrentMoveSpeed > 3.2f))
            {
                PlayFullBodyState("PitikBulag_RunFlick" + dirTag, 0.03f);
                _fullBodyMoveSkillUntil = Time.time + 0.62f;
            }
            else
            {
                PlayUpperBodySkillState("PitikBulag_Flick" + dirTag, 0.03f);
                _upperBodySkillUntil = Time.time + 0.68f;
            }
            _pitikReadyAt = Time.time + pitikCooldown;

            NardaAudioSynth.PlayPitikSnap(_audio);
            // Crisp finger-snap refraction shock ring right at fingertip release (ZERO cartoon bursts!)
            NardaVFXFactory.SpawnPitikV2SnapRing(origin, fwd);

            var orbGo = NardaVFXFactory.SpawnPitikV2FlyingOrb(origin, out Transform core, out Transform gyro);

            _activePitiks.Add(new ActivePitikOrb
            {
                root = orbGo,
                core = core,
                gyro = gyro,
                origin = origin,
                fwd = fwd,
                right = right,
                curveSign = curveSign,
                age = 0f
            });
        }

        private void TickPitikOrbs()
        {
            for (int i = _activePitiks.Count - 1; i >= 0; i--)
            {
                var o = _activePitiks[i];
                o.age += Time.deltaTime;
                float totalTravel = o.straightDur + o.curveDur;
                float totalLife = totalTravel + o.prePinchDur;

                Vector3 prevPos = o.root.transform.position;
                Vector3 nextPos;
                if (o.age <= o.straightDur)
                {
                    float u = o.age / o.straightDur;
                    nextPos = o.origin + o.fwd * (u * 3.8f) + Vector3.up * (Mathf.Sin(u * Mathf.PI) * 0.12f);
                }
                else if (o.age <= totalTravel)
                {
                    float u = (o.age - o.straightDur) / o.curveDur;
                    float ang = u * (Mathf.PI * 0.52f);
                    float radius = 3.2f;
                    Vector3 basePt = o.origin + o.fwd * 3.8f;
                    nextPos = basePt + o.fwd * (Mathf.Sin(ang) * radius) + o.right * (o.curveSign * (1f - Mathf.Cos(ang)) * radius);
                }
                else
                {
                    // 1:1 Blender V2 Pre-Pop Lens-Refraction Implosion (collapsing glassy rings right before detonation!)
                    float u = Mathf.Clamp01((o.age - totalTravel) / o.prePinchDur);
                    nextPos = prevPos;
                    if (!o.pinched)
                    {
                        o.pinched = true;
                        o.prePinchVfx = NardaVFXFactory.SpawnPitikV2PrePopImplosion(o.root.transform);
                        o.prePinchVfx.transform.localScale = Vector3.one * 1.85f;
                    }
                    if (o.prePinchVfx != null)
                    {
                        float pSc = Mathf.Lerp(1.85f, 0.22f, u);
                        o.prePinchVfx.transform.localScale = Vector3.one * pSc;
                        o.prePinchVfx.transform.Rotate(360f * Time.deltaTime, 620f * Time.deltaTime, 480f * Time.deltaTime);
                    }
                    if (o.core != null)
                        o.core.localScale = Vector3.one * Mathf.Lerp(1.05f, 1.55f, u);
                }

                // Stop short cleanly if hitting a BLEND map wall
                Vector3 seg = nextPos - prevPos;
                if (seg.sqrMagnitude > 1e-5f && Physics.Raycast(prevPos, seg.normalized, out RaycastHit hit, seg.magnitude, environmentMask, QueryTriggerInteraction.Ignore))
                {
                    o.root.transform.position = hit.point - seg.normalized * 0.22f;
                    o.age = totalLife;
                }
                else
                {
                    o.root.transform.position = nextPos;
                }
                if (o.core != null) o.core.Rotate(240f * Time.deltaTime, 460f * Time.deltaTime, 180f * Time.deltaTime);
                if (o.gyro != null) o.gyro.Rotate(-180f * Time.deltaTime, 520f * Time.deltaTime, 310f * Time.deltaTime);

                if (o.age >= totalLife)
                {
                    DetonatePitikFlash(o.root.transform.position);
                    Destroy(o.root);
                    _activePitiks.RemoveAt(i);
                }
            }

            if (_playerBlindAge < _playerBlindDur)
                _playerBlindAge += Time.deltaTime;
        }

        private void DetonatePitikFlash(Vector3 pos)
        {
            NardaAudioSynth.PlayFlashPop(_audio);

            // 1:1 Blender V2 Solar-Mist Flash Detonation (Feathered Solar Core + Optical Anamorphic Flare + Shock Ring + Billowing Jade/Gold Mist + 16 Shards!)
            NardaVFXFactory.SpawnPitikV2FlashDetonation(pos);

            // Brief radiant warm solar flash spill PointLight
            var lGo = new GameObject("FX_Pitik_FlashLight");
            lGo.transform.position = pos;
            var l = lGo.AddComponent<Light>();
            l.type = LightType.Point;
            l.color = NardaVFXFactory.ColPikoAmberGold;
            l.range = 11f;
            l.intensity = 13f;
            lGo.AddComponent<NardaLightFadeRunner>().Init(l, 0.30f);

            // Blind every enemy BlendTargetBot within 15m with clear LOS!
            int blindedCount = 0;
            for (int i = 0; i < BlendTargetBot.AllActive.Count; i++)
            {
                var bot = BlendTargetBot.AllActive[i];
                if (bot == null || !bot.IsAlive) continue;
                Vector3 botEye = bot.transform.position + Vector3.up * 0.85f;
                float dist = Vector3.Distance(pos, botEye);
                if (dist > 15.5f) continue;
                if (!Physics.Linecast(pos, botEye, (1 << 8) | (1 << 10), QueryTriggerInteraction.Ignore))
                {
                    bot.TriggerPitikBlinded(2.53f);
                    blindedCount++;
                }
            }
            if (blindedCount > 0)
            {
                PlaytestHitmarker.Trigger(NardaVFXFactory.ColStarGold, false);
                ShowToast($"PITIK BULAG! BLINDED {blindedCount} ENEMY!", 1.5f);
            }

            // Self-blind check if player stares straight into the burst within 72° cone & LOS!
            Camera cam = Camera.main;
            if (cam != null)
            {
                Vector3 toFlash = pos - cam.transform.position;
                float dist = toFlash.magnitude;
                if (dist < 14.0f && Vector3.Dot(cam.transform.forward, toFlash.normalized) > 0.30f)
                {
                    if (!Physics.Linecast(cam.transform.position, pos, (1 << 8) | (1 << 10), QueryTriggerInteraction.Ignore))
                    {
                        _playerBlindAge = 0f;
                        _playerBlindDur = 2.05f;
                        _playerBlindRollSeed = Random.value > 0.5f ? 1f : -1f;
                    }
                }
            }
        }

        // =====================================================================
        // ULTIMATE V3: ROCK PAPER DUEL (BATO-BATO-PIK) — ISO CORRIDOR + RIFT STREET-CHALK DOMAIN!
        // =====================================================================
        private void LaunchBatoPikWave()
        {
            EquippedSkill = NardaEquippedSkill.None;
            ActivePromptBanner = "";
            if (_handUltRoot != null) Destroy(_handUltRoot);
            _handUltHub = null; _handUltMist = null;
            DestroyIsoAimIndicator();

            Vector3 fwd = GetAimForwardPlanar();
            transform.rotation = Quaternion.LookRotation(fwd, Vector3.up);

            // 1:1 Blender V3 Movement-Aware CastWave Dispatch (Air / Run / Stand!)
            bool grounded = tps == null || tps.IsGrounded;
            if (!grounded)
            {
                PlayFullBodyState("Ult_BatoPik_AirCastWave", 0.04f);
                _fullBodyMoveSkillUntil = Time.time + 0.52f;
            }
            else if (tps != null && (tps.IsSprinting || tps.CurrentMoveSpeed > 2.6f))
            {
                PlayFullBodyState("Ult_BatoPik_RunCastWave", 0.04f);
                _fullBodyMoveSkillUntil = Time.time + 0.52f;
            }
            else
            {
                PlayUpperBodySkillState("Ult_BatoPik_CastWave", 0.04f);
                _upperBodySkillUntil = Time.time + 0.44f;
            }

            _duelCamInit = false;
            NardaAudioSynth.PlayCalloutWave(_audio);

            // Spawn Wide 5.6m Iso-Style Map-Spanning V3 Rift Callout Wave + Curling Mist Wake + 8 Splinters!
            if (_waveObj != null) Destroy(_waveObj);
            _waveStart = transform.position + fwd * 0.65f + Vector3.up * 0.04f;
            _waveDir = fwd;
            _waveTravelled = 0f;
            _waveNextWakeDist = 2.6f;
            _waveObj = NardaVFXFactory.SpawnUltV3MapCalloutWave(_waveStart, fwd, UltCorridorWidth);

            _duelBot = null;
            _inIsolatedPocket = false;
            _duelForwardAxis = fwd;
            _duelRightAxis = Vector3.Cross(Vector3.up, fwd).normalized;
            _duelPhase = DuelPhase.CastWave;
            _duelTimer = 0f;
            _duelRound = 1;
            _nardaChoice = RpsChoice.None;
            _botChoice = RpsChoice.None;
            _ultReadyAt = Time.time + ultCooldown;
        }

        private void TeleportNardaDirect(Vector3 pos, Quaternion rot)
        {
            if (tps != null)
            {
                var cc = tps.GetComponent<CharacterController>();
                if (cc != null) cc.enabled = false;
                transform.SetPositionAndRotation(pos, rot);
                if (cc != null) cc.enabled = true;
            }
            else
            {
                transform.SetPositionAndRotation(pos, rot);
            }
        }

        private void PullCaughtBotIntoV3RiftDomain(BlendTargetBot caughtBot)
        {
            if (_waveObj != null) { Destroy(_waveObj); _waveObj = null; }
            _duelBot = caughtBot;

            // Save exact pre-duel world positions so BOTH return cleanly to the BLEND barangay map after the duel!
            _preDuelNardaPos = transform.position;
            _preDuelNardaRot = transform.rotation;
            _preDuelBotPos   = _duelBot.transform.position;
            _preDuelBotRot   = _duelBot.transform.rotation;

            // Isolated High-Altitude Pocket Dimension (Y = +120m -> ZERO map walls/buildings can EVER clip into the Rift Domain!)
            _inIsolatedPocket = true;
            _duelCenter = new Vector3(_preDuelNardaPos.x, _preDuelNardaPos.y + UltPocketAltitude, _preDuelNardaPos.z);
            _duelNardaRot = Quaternion.LookRotation(_duelForwardAxis, Vector3.up);
            _duelBotRot   = Quaternion.LookRotation(-_duelForwardAxis, Vector3.up);

            // Exact Blender V3 spacing: 1.72m face-to-face centered inside the hand-drawn Tisa street-chalk arena!
            _duelNardaPos    = _duelCenter - _duelForwardAxis * 0.86f;
            _duelBotDuelPos  = _duelCenter + _duelForwardAxis * 0.86f;
            _duelBotStartPos = _duelCenter + _duelForwardAxis * 2.25f;

            SpawnV3RiftDomain();

            // Snap Narda & Caught Opponent cleanly onto the isolated V3 Rift Street-Chalk Domain!
            TeleportNardaDirect(_duelNardaPos, _duelNardaRot);
            _duelBot.EnterDuelLock();
            _duelBot.transform.SetPositionAndRotation(_duelBotStartPos, _duelBotRot);

            SpawnV3MistTether();
            // Smoothly hold challenger stance during the 0.55s tether pull (NEVER restart CastWave a second time!)
            PlayFullBodyState("Ult_BatoPik_HoldLoop", 0.14f);
            _duelBot.PlayDuelState("Target_BatoPik_PulledIn");
            NardaAudioSynth.PlayBlinkWarp(_audio);
            PlaytestHitmarker.Trigger(NardaVFXFactory.ColPikoAmberGold, false);
            ShowToast($"BATO-BATO PIK! CAUGHT {_duelBot.BotLabel} INTO RIFT DOMAIN!", 1.8f);

            _duelCamInit = false;
            _duelPhase = DuelPhase.TetherPull;
            _duelTimer = 0f;
        }

        private void SpawnV3RiftDomain()
        {
            if (_arenaRoot != null) Destroy(_arenaRoot);
            _arenaRoot = NardaVFXFactory.SpawnUltV3RiftDomain(
                _duelCenter, _duelForwardAxis,
                out _arenaFloorTr, out _arenaChalkTr, out _arenaMistTr,
                out _arenaMonolithsTr, out _arenaDomeTr, out _arenaDomeMat,
                out _arenaEmbersTr);

            if (_arenaChalkTr != null) _arenaChalkTr.localScale = new Vector3(0.05f, 1f, 0.05f);
            if (_arenaMonolithsTr != null) _arenaMonolithsTr.localPosition = new Vector3(0f, -2.5f, 0f);
            if (_arenaDomeTr != null) _arenaDomeTr.localScale = new Vector3(1f, 0.02f, 1f);

            // Dedicated 1:1 Blender Option A Golden-Hour Sunset Chalk Cloud Amphitheater Lighting + Reactive Clash Flash!
            var keyGo = new GameObject("LGT_Key_DuelSpot");
            keyGo.transform.SetParent(_arenaRoot.transform, false);
            keyGo.transform.localPosition = new Vector3(3.8f, 5.2f, 2.0f);
            keyGo.transform.LookAt(_duelCenter + Vector3.up * 0.55f);
            _lgtStageKey = keyGo.AddComponent<Light>();
            _lgtStageKey.type = LightType.Spot;
            _lgtStageKey.color = new Color(1.00f, 0.88f, 0.70f, 1f);
            _lgtStageKey.spotAngle = 74f;
            _lgtStageKey.range = 16f;
            _lgtStageKey.intensity = 0f;

            var fillGo = new GameObject("LGT_Fill_DuelSoft");
            fillGo.transform.SetParent(_arenaRoot.transform, false);
            fillGo.transform.localPosition = new Vector3(0.0f, 2.8f, 0.0f);
            _lgtDuelFill = fillGo.AddComponent<Light>();
            _lgtDuelFill.type = LightType.Point;
            _lgtDuelFill.color = new Color(1.00f, 0.92f, 0.78f, 1f);
            _lgtDuelFill.range = 10.5f;
            _lgtDuelFill.intensity = 0f;

            var rimMGo = new GameObject("LGT_Rim_DuelJade");
            rimMGo.transform.SetParent(_arenaRoot.transform, false);
            rimMGo.transform.localPosition = new Vector3(-3.8f, 2.6f, 2.2f);
            _lgtRimMint = rimMGo.AddComponent<Light>();
            _lgtRimMint.type = LightType.Point;
            _lgtRimMint.color = new Color(0.45f, 0.96f, 0.90f, 1f);
            _lgtRimMint.range = 11.5f;
            _lgtRimMint.intensity = 0f;

            var rimGGo = new GameObject("LGT_Rim_DuelGold");
            rimGGo.transform.SetParent(_arenaRoot.transform, false);
            rimGGo.transform.localPosition = new Vector3(3.6f, 2.6f, -2.2f);
            _lgtRimGold = rimGGo.AddComponent<Light>();
            _lgtRimGold.type = LightType.Point;
            _lgtRimGold.color = new Color(1.00f, 0.80f, 0.44f, 1f);
            _lgtRimGold.range = 11.5f;
            _lgtRimGold.intensity = 0f;

            var clashGo = new GameObject("LGT_Accent_ClashFlash");
            clashGo.transform.SetParent(_arenaRoot.transform, false);
            clashGo.transform.localPosition = new Vector3(0.35f, 0.92f, 0.35f);
            _lgtClashFlash = clashGo.AddComponent<Light>();
            _lgtClashFlash.type = LightType.Point;
            _lgtClashFlash.color = new Color(0.72f, 0.96f, 1.0f, 1f);
            _lgtClashFlash.range = 7.5f;
            _lgtClashFlash.intensity = 0f;
            _clashFlashIntensity = 0f;
        }

        private void SpawnV3MistTether()
        {
            if (_tetherRoot != null) Destroy(_tetherRoot);
            _tetherRoot = NardaVFXFactory.SpawnUltV3MistTether(null, out _tetherVortexTr);
            _tetherRoot.transform.position = _duelNardaPos;
            _tetherRoot.transform.rotation = _duelNardaRot;
        }

        private void UpdateV3MistTether(Vector3 botPos)
        {
            if (_tetherRoot == null) return;
            float dist = Mathf.Max(0.45f, Vector3.Distance(_duelNardaPos, botPos));
            _tetherRoot.transform.position = _duelNardaPos;
            _tetherRoot.transform.rotation = _duelNardaRot;
            _tetherRoot.transform.localScale = new Vector3(1f, 1f, dist / 2.75f);
            if (_tetherVortexTr != null)
            {
                _tetherVortexTr.position = botPos + Vector3.up * 0.54f;
                _tetherVortexTr.Rotate(0f, 340f * Time.deltaTime, 0f);
            }
        }

        private void SetPocketAtmosphere(float t01)
        {
            _duelAtmosphere01 = Mathf.Clamp01(t01);
            if (!_savedWorldLighting) CaptureWorldLighting();

            // 1:1 Option A Warm Golden-Hour Sunset Pixar Atmosphere (bright sunlit key + pastel peach-mint bounce, ZERO dark abyss fog!)
            if (_worldSun != null)
                _worldSun.intensity = Mathf.Lerp(_origSunIntensity, 1.35f, _duelAtmosphere01);

            RenderSettings.ambientSkyColor     = Color.Lerp(_origAmbSky, new Color(0.84f, 0.86f, 0.80f, 1f), _duelAtmosphere01);
            RenderSettings.ambientEquatorColor = Color.Lerp(_origAmbEq,  new Color(0.96f, 0.78f, 0.62f, 1f), _duelAtmosphere01);
            RenderSettings.ambientGroundColor  = Color.Lerp(_origAmbGnd, new Color(0.62f, 0.44f, 0.34f, 1f), _duelAtmosphere01);
            RenderSettings.fogColor            = Color.Lerp(_origFogCol, new Color(0.98f, 0.76f, 0.58f, 1f), _duelAtmosphere01);
            RenderSettings.fogStartDistance    = Mathf.Lerp(_origFogStart, 28.0f, _duelAtmosphere01);
            RenderSettings.fogEndDistance      = Mathf.Lerp(_origFogEnd, 72.0f, _duelAtmosphere01);
            // Keep bright sunlit skybox for clean reflection probes (opaque 48m Sunset Sky Dome encloses the duel cleanly!)
            if (_origSkybox != null)
                RenderSettings.skybox = _origSkybox;

            if (_lgtStageKey != null) _lgtStageKey.intensity = Mathf.Lerp(0f, 18.0f, _duelAtmosphere01);
            if (_lgtDuelFill != null) _lgtDuelFill.intensity = Mathf.Lerp(0f,  5.5f, _duelAtmosphere01);
            if (_lgtRimMint  != null) _lgtRimMint.intensity  = Mathf.Lerp(0f, 10.5f, _duelAtmosphere01);
            if (_lgtRimGold  != null) _lgtRimGold.intensity  = Mathf.Lerp(0f, 11.5f, _duelAtmosphere01);
            if (_lgtClashFlash != null) _lgtClashFlash.intensity = _clashFlashIntensity;
            if (_arenaDomeMat != null && _arenaDomeMat.HasProperty("_GlobalFade"))
                _arenaDomeMat.SetFloat("_GlobalFade", _duelAtmosphere01);
        }

        private void TickDuelStateMachine()
        {
            if (_duelPhase == DuelPhase.None) return;
            _duelTimer += Time.deltaTime;
            if (_clashFlashIntensity > 0.01f)
            {
                _clashFlashIntensity = Mathf.MoveTowards(_clashFlashIntensity, 0f, Time.deltaTime * 62f);
                if (_lgtClashFlash != null) _lgtClashFlash.intensity = _clashFlashIntensity;
            }

            if (_arenaMistTr != null) _arenaMistTr.Rotate(0f, 14f * Time.deltaTime, 0f);
            // Option A 32 Soap Bubbles self-animate smoothly via NardaUltV5DomainBubblesRunner (zero snap repeat!)
            if (_arenaMonolithsTr != null && _duelPhase != DuelPhase.TetherPull && _duelPhase != DuelPhase.Dissolve)
            {
                // Gentle vertical cumulus breath without spinning so Mint-Left / Honey-Gold-Right stays locked to Hero & Overview cameras!
                _arenaMonolithsTr.localPosition = new Vector3(0f, Mathf.Sin(Time.time * 0.85f) * 0.06f, 0f);
            }

            switch (_duelPhase)
            {
                case DuelPhase.CastWave:
                {
                    // Towering 5.6m x 3.3m 3D Volumetric Iso Rift Wall surging across the barangay map up to 28.0m!
                    // (NardaUltV3IsoWaveRunner drives eruption, rolling mist, 16 shards, twin basalt wake spires & dynamic light!)
                    float prevDist = _waveTravelled;
                    _waveTravelled += UltWaveSpeed * Time.deltaTime;
                    if (_waveObj != null)
                        _waveObj.transform.position = _waveStart + _waveDir * _waveTravelled;

                    // Check LIVE enemy catch inside the 5.6m corridor swept up to _waveTravelled!
                    var hitBot = FindBotInIsoCorridor(_waveStart - _waveDir * 0.65f, _waveDir, UltCorridorWidth * 0.5f, _waveTravelled + 0.9f, out float hitDist);
                    if (hitBot != null && hitDist >= prevDist - 1.2f)
                    {
                        PullCaughtBotIntoV3RiftDomain(hitBot);
                        break;
                    }

                    if (_waveTravelled >= UltCorridorLength)
                    {
                        if (_waveObj != null)
                        {
                            var isoRunner = _waveObj.GetComponent<NardaUltV3IsoWaveRunner>();
                            if (isoRunner != null) isoRunner.BeginFadeOut(0.36f);
                            else _waveObj.AddComponent<NardaPopFadeRunner>().Init(0.28f, 1.0f, 1.15f, flatXZ: false);
                            _waveObj = null;
                        }
                        _duelPhase = DuelPhase.None;
                        _ultReadyAt = Time.time + 2.5f;
                        ShowToast("BATO-BATO PIK MISSED · NO ENEMY IN 28m CORRIDOR (Press [B] to spawn bot)", 2.2f);
                    }
                    break;
                }

                case DuelPhase.TetherPull:
                {
                    float u = Mathf.Clamp01(_duelTimer / 0.55f);
                    float ease = 1f - Mathf.Pow(1f - u, 3f);

                    Vector3 bPos = Vector3.Lerp(_duelBotStartPos, _duelBotDuelPos, ease);
                    bPos.y = _duelCenter.y + Mathf.Sin(u * Mathf.PI) * 0.22f;
                    _duelBot.transform.SetPositionAndRotation(bPos, _duelBotRot);
                    transform.rotation = _duelNardaRot;

                    UpdateV3MistTether(bPos);

                    float openU = Mathf.Clamp01(u * 2.0f);
                    float eOpen = 1f - Mathf.Pow(1f - openU, 3f);
                    if (_arenaChalkTr != null) _arenaChalkTr.localScale = new Vector3(Mathf.Lerp(0.05f, 1.0f, eOpen), 1f, Mathf.Lerp(0.05f, 1.0f, eOpen));
                    if (_arenaMonolithsTr != null) _arenaMonolithsTr.localPosition = new Vector3(0f, Mathf.Lerp(-2.5f, 0f, eOpen), 0f);
                    if (_arenaDomeTr != null) _arenaDomeTr.localScale = new Vector3(1f, Mathf.Lerp(0.02f, 1.0f, eOpen), 1f);
                    SetPocketAtmosphere(openU);

                    if (_duelTimer >= 0.55f)
                    {
                        if (_tetherRoot != null) { Destroy(_tetherRoot); _tetherRoot = null; _tetherVortexTr = null; }
                        _duelBot.transform.SetPositionAndRotation(_duelBotDuelPos, _duelBotRot);
                        StartReadyBounceRound();
                    }
                    break;
                }

                case DuelPhase.ReadyBounce:
                {
                    if (tps != null && !tps.IsMobileMode() && Cursor.lockState == CursorLockMode.Locked)
                        tps.SetCursorLock(false);

                    // Exact 0.40s rhythm matching the original V1 24f @ 30 FPS (0.80s = 2 snappy beats) ReadyBounce clip!
                    int beatStep = Mathf.FloorToInt(_duelTimer / 0.40f);
                    if (beatStep > _lastBeatStep && beatStep <= 5)
                    {
                        _lastBeatStep = beatStep;
                        NardaAudioSynth.PlayDuelBeat(_audio, 0.95f + beatStep * 0.06f);
                    }

                    ReadDuelRpsKeyInput();

                    // Trigger Throw cleanly on the exact V1 beat boundary (1.60s if player picked, 2.40s auto)!
                    bool readyToThrow = (_duelTimer >= 2.40f) || (_nardaChoice != RpsChoice.None && _duelTimer >= 1.60f);
                    if (readyToThrow)
                    {
                        if (_nardaChoice == RpsChoice.None) _nardaChoice = (RpsChoice)Random.Range(0, 3);
                        _botChoice = PickOpponentRps(_nardaChoice);
                        EnterPikReveal();
                    }
                    break;
                }

                case DuelPhase.PikReveal:
                {
                    float u = Mathf.Clamp01(_duelTimer / 0.16f);
                    float sc = Mathf.Lerp(0.15f, 1.38f, 1f - Mathf.Pow(1f - u, 3f));
                    if (_crestNarda != null)
                    {
                        _crestNarda.transform.localScale = Vector3.one * sc;
                        FaceCrestToCamera(_crestNarda.transform);
                    }
                    if (_crestBot != null)
                    {
                        _crestBot.transform.localScale = Vector3.one * sc;
                        FaceCrestToCamera(_crestBot.transform);
                    }

                    if (_duelTimer >= 0.52f)
                    {
                        if (_duelOutcome == 0) EnterTieBounce();
                        else EnterClashUhOh();
                    }
                    break;
                }

                case DuelPhase.ClashUhOh:
                {
                    float u = Mathf.Clamp01(_duelTimer / 0.28f);
                    float ease = u * u * (3f - 2f * u);
                    bool nardaWon = _duelOutcome > 0;
                    GameObject winCrest = nardaWon ? _crestNarda : _crestBot;
                    GameObject loseCrest = nardaWon ? _crestBot : _crestNarda;
                    Transform winBlL = nardaWon ? _crestNardaBlL : _crestBotBlL;
                    Transform winBlR = nardaWon ? _crestNardaBlR : _crestBotBlR;

                    Vector3 startPos = nardaWon
                        ? (_duelNardaPos + _duelForwardAxis * 0.42f + Vector3.up * 1.02f)
                        : (_duelBotDuelPos - _duelForwardAxis * 0.42f + Vector3.up * 1.02f);
                    Vector3 slamPos = (nardaWon ? _duelBotDuelPos : _duelNardaPos) + Vector3.up * 0.90f;

                    if (winCrest != null)
                    {
                        winCrest.transform.position = Vector3.Lerp(startPos, slamPos, ease);
                        winCrest.transform.localScale = Vector3.one * Mathf.Lerp(1.38f, 1.62f, ease);
                        FaceCrestToCamera(winCrest.transform);
                    }
                    // 1:1 Blender V3: Rigged Sapphire Crystal Shears PHYSICALLY SNAP SHUT (±24° -> ±3°) as they strike!
                    if (winBlL != null && winBlR != null)
                    {
                        float snapAng = Mathf.Lerp(26f, 3f, Mathf.SmoothStep(0.35f, 1.0f, u));
                        winBlL.localRotation = Quaternion.Euler(0f, 0f, -snapAng);
                        winBlR.localRotation = Quaternion.Euler(0f, 0f, +snapAng);
                    }
                    if (loseCrest != null)
                    {
                        FaceCrestToCamera(loseCrest.transform);
                    }
                    if (_duelTimer >= 0.28f)
                        EnterResolutionKO();
                    break;
                }

                case DuelPhase.TieBounce:
                {
                    if (_duelTimer >= 0.68f)
                    {
                        _duelRound++;
                        StartReadyBounceRound();
                    }
                    break;
                }

                case DuelPhase.ResolutionKO:
                {
                    float uSlide = Mathf.Clamp01(_duelTimer / 0.48f);
                    float ease = 1f - Mathf.Pow(1f - uSlide, 2.4f);
                    float airArc = Mathf.Sin(uSlide * Mathf.PI) * 0.26f;

                    // 1:1 Blender V3 3D Voronoi cellular fracture pulse peaking at 0.58 then resolving to 0.0!
                    float glitchT = Mathf.Clamp01(_duelTimer / 0.36f);
                    float glitchVal = glitchT < 0.22f
                        ? Mathf.Lerp(0.18f, 0.58f, glitchT / 0.22f)
                        : Mathf.Lerp(0.58f, 0.0f, (glitchT - 0.22f) / 0.78f);

                    if (_duelOutcome > 0)
                    {
                        Vector3 koPos = _duelBotDuelPos + _duelForwardAxis * (0.62f * ease) + Vector3.up * airArc;
                        _duelBot.transform.position = koPos;
                        _duelBot.SetVoronoiGlitchPhase(glitchVal);
                    }
                    else
                    {
                        Vector3 koPos = _duelNardaPos - _duelForwardAxis * (0.62f * ease) + Vector3.up * airArc;
                        TeleportNardaDirect(koPos, _duelNardaRot);
                        SetPikoSpatialTearPhase(glitchVal);
                    }

                    if (_koHaloBot != null) _koHaloBot.transform.Rotate(0f, 180f * Time.deltaTime, 0f);
                    if (_koHaloNarda != null) _koHaloNarda.transform.Rotate(0f, 180f * Time.deltaTime, 0f);

                    if (_duelTimer >= 2.35f)
                    {
                        if (_duelBot != null) _duelBot.SetVoronoiGlitchPhase(0f);
                        SetPikoSpatialTearPhase(0f);
                        _duelPhase = DuelPhase.Dissolve;
                        _duelTimer = 0f;
                        if (_koHaloBot != null) Destroy(_koHaloBot);
                        if (_koHaloNarda != null) Destroy(_koHaloNarda);
                        if (_winMotesRoot != null) Destroy(_winMotesRoot);
                        if (_crestNarda != null) Destroy(_crestNarda);
                        if (_crestBot != null) Destroy(_crestBot);
                    }
                    break;
                }

                case DuelPhase.Dissolve:
                {
                    float u = Mathf.Clamp01(_duelTimer / 0.58f);
                    SetPocketAtmosphere(1f - u);
                    if (_arenaDomeTr != null) _arenaDomeTr.localScale = new Vector3(1f, Mathf.Lerp(1.0f, 0.01f, u), 1f);
                    if (_arenaMonolithsTr != null) _arenaMonolithsTr.localPosition = new Vector3(0f, Mathf.Lerp(0f, -2.5f, u), 0f);
                    if (_arenaChalkTr != null)
                    {
                        float cs = Mathf.Lerp(1f, 0.01f, u);
                        _arenaChalkTr.localScale = new Vector3(cs, 1f, cs);
                    }
                    if (_duelTimer >= 0.58f)
                    {
                        CleanupDuelImmediate();
                    }
                    break;
                }
            }
        }

        private void StartReadyBounceRound()
        {
            _duelPhase = DuelPhase.ReadyBounce;
            _duelTimer = 0f;
            _lastBeatStep = -1;
            _nardaChoice = RpsChoice.None;
            _botChoice = RpsChoice.None;
            _camDutchDeg = 0f;
            if (_crestNarda != null) Destroy(_crestNarda);
            if (_crestBot != null) Destroy(_crestBot);
            _crestNardaBlL = _crestNardaBlR = _crestBotBlL = _crestBotBlR = null;

            PlayFullBodyState("Target_BatoPik_ReadyBounce", 0.12f);
            _duelBot.PlayDuelState("Target_BatoPik_ReadyBounce");
        }

        private static void FaceCrestToCamera(Transform tr)
        {
            if (tr == null || Camera.main == null) return;
            Vector3 toCam = Camera.main.transform.position - tr.position;
            toCam.y = 0f;
            if (toCam.sqrMagnitude > 0.001f)
                tr.rotation = Quaternion.LookRotation(toCam.normalized, Vector3.up);
        }

        private RpsChoice PickOpponentRps(RpsChoice playerChoice)
        {
            if (_cpuMode == DuelCpuMode.ForceTieFirst && _duelRound == 1) return playerChoice;
            if (_cpuMode == DuelCpuMode.ForceNardaWin)
                return (RpsChoice)(((int)playerChoice + 2) % 3);
            if (_cpuMode == DuelCpuMode.ForceNardaLose)
                return (RpsChoice)(((int)playerChoice + 1) % 3);
            return (RpsChoice)Random.Range(0, 3);
        }

        private static int EvaluateRps(RpsChoice a, RpsChoice b)
        {
            if (a == b) return 0;
            if ((a == RpsChoice.Rock && b == RpsChoice.Scissors) ||
                (a == RpsChoice.Paper && b == RpsChoice.Rock) ||
                (a == RpsChoice.Scissors && b == RpsChoice.Paper))
                return +1;
            return -1;
        }

        private string ChoiceAnimName(RpsChoice c)
        {
            return c == RpsChoice.Rock ? "Target_BatoPik_Throw_Rock"
                 : (c == RpsChoice.Paper ? "Target_BatoPik_Throw_Paper" : "Target_BatoPik_Throw_Scissors");
        }

        private void EnterPikReveal()
        {
            _duelOutcome = EvaluateRps(_nardaChoice, _botChoice);
            _duelPhase = DuelPhase.PikReveal;
            _duelTimer = 0f;
            _koImpactPlayed = false;
            _camDutchDeg = _duelRound % 2 == 1 ? 2.6f : -2.8f;

            NardaAudioSynth.PlayDuelBeat(_audio, 1.35f);
            PlayFullBodyState(ChoiceAnimName(_nardaChoice), 0.09f);
            _duelBot.PlayDuelState(ChoiceAnimName(_botChoice));

            if (_crestNarda != null) Destroy(_crestNarda);
            if (_crestBot != null) Destroy(_crestBot);

            _crestNarda = NardaVFXFactory.SpawnUltV3Construct((int)_nardaChoice, _arenaRoot.transform, out _crestNardaBlL, out _crestNardaBlR);
            _crestNarda.transform.position = _duelNardaPos + _duelForwardAxis * 0.42f + Vector3.up * 1.02f;
            _crestNarda.transform.localScale = Vector3.one * 0.15f;

            _crestBot = NardaVFXFactory.SpawnUltV3Construct((int)_botChoice, _arenaRoot.transform, out _crestBotBlL, out _crestBotBlR);
            _crestBot.transform.position = _duelBotDuelPos - _duelForwardAxis * 0.42f + Vector3.up * 1.02f;
            _crestBot.transform.localScale = Vector3.one * 0.15f;
        }

        private void EnterTieBounce()
        {
            _duelPhase = DuelPhase.TieBounce;
            _duelTimer = 0f;
            _camDutchDeg = 0f;
            _camImpactAge = 0f;
            _camImpactDur = 0.22f;
            _camImpactAmp = 0.016f;
            _clashFlashIntensity = 18.0f;
            NardaAudioSynth.PlayTieClink(_audio);

            NardaVFXFactory.SpawnUltV3TieClash(_duelCenter + Vector3.up * 0.98f, _duelCenter);

            PlayFullBodyState("Target_BatoPik_TieBounce", 0.09f);
            _duelBot.PlayDuelState("Target_BatoPik_TieBounce");
        }

        private void EnterClashUhOh()
        {
            _duelPhase = DuelPhase.ClashUhOh;
            _duelTimer = 0f;
            if (_duelOutcome > 0)
                _duelBot.PlayDuelState("Target_BatoPik_LoseUhOh");
            else
                PlayFullBodyState("Target_BatoPik_LoseUhOh", 0.08f);
        }

        private void EnterResolutionKO()
        {
            _duelPhase = DuelPhase.ResolutionKO;
            _duelTimer = 0f;
            _camDutchDeg = 0f;
            _camImpactAge = 0f;
            _camImpactDur = 0.32f;
            _camImpactAmp = 0.038f;
            _clashFlashIntensity = 36.0f;
            NardaAudioSynth.PlayDuelKO(_audio);

            bool nardaWon = _duelOutcome > 0;
            RpsChoice winningChoice = nardaWon ? _nardaChoice : _botChoice;
            RpsChoice losingChoice  = nardaWon ? _botChoice : _nardaChoice;
            Vector3 loserPos = nardaWon ? _duelBotDuelPos : _duelNardaPos;
            Vector3 impactPos = loserPos + Vector3.up * 0.88f;

            GameObject winCrest = nardaWon ? _crestNarda : _crestBot;
            GameObject loseCrest = nardaWon ? _crestBot : _crestNarda;

            // 1:1 Blender V3: When Scissors beats Paper, SLICE THE BANIG TALISMAN SCROLL CLEANLY IN TWO DRIFTING HALVES!
            if (winningChoice == RpsChoice.Scissors && losingChoice == RpsChoice.Paper && loseCrest != null)
            {
                NardaVFXFactory.SpawnUltV3SlicedPaperHalves(loseCrest.transform.position, loseCrest.transform.rotation, loseCrest.transform.localScale.x);
            }
            if (loseCrest != null) Destroy(loseCrest);
            if (winCrest != null)
            {
                winCrest.transform.SetParent(null, true);
                winCrest.transform.position = impactPos;
                winCrest.AddComponent<NardaPopFadeRunner>().Init(0.32f, 1.55f, 1.85f);
            }
            _crestNarda = null; _crestBot = null;
            _crestNardaBlL = _crestNardaBlR = _crestBotBlL = _crestBotBlR = null;

            NardaVFXFactory.SpawnUltV3KOFinisher(impactPos, loserPos, (int)winningChoice);

            _camFlashOverlayCol = nardaWon ? NardaVFXFactory.ColPikoIceCyan : NardaVFXFactory.ColPikoAmberGold;
            _camFlashOverlayAlpha = nardaWon ? 0.18f : 0.48f;

            if (nardaWon)
            {
                PlayFullBodyState("Target_BatoPik_WinCelebrate", 0.10f);
                _duelBot.PlayDuelKnockout();
                _koHaloBot = NardaVFXFactory.SpawnUltV3KOHalo(_duelBot.transform, new Vector3(0f, 0.56f, 0f));
                _winMotesRoot = NardaVFXFactory.SpawnUltV3WinMotes(transform, new Vector3(0f, 0.85f, 0f));
                PlaytestHitmarker.Trigger(NardaVFXFactory.ColPikoAmberGold, true);
            }
            else
            {
                if (_anim != null) _anim.SetBool(HashIsKnockout, true);
                PlayFullBodyState("Knockout", 0.04f);
                _duelBot.PlayDuelState("Target_BatoPik_WinCelebrate");
                _koHaloNarda = NardaVFXFactory.SpawnUltV3KOHalo(transform, new Vector3(0f, 0.56f, 0f));
                _winMotesRoot = NardaVFXFactory.SpawnUltV3WinMotes(_duelBot.transform, new Vector3(0f, 0.85f, 0f));
            }
        }

        private void CleanupDuelImmediate()
        {
            _duelPhase = DuelPhase.None;
            _duelCamInit = false;
            _clashFlashIntensity = 0f;
            SetPocketAtmosphere(0f);
            SetPikoSpatialTearPhase(0f);
            if (_origSkybox != null) RenderSettings.skybox = _origSkybox;
            if (_waveObj != null) { Destroy(_waveObj); _waveObj = null; }
            if (_tetherRoot != null) { Destroy(_tetherRoot); _tetherRoot = null; _tetherVortexTr = null; }
            if (_arenaRoot != null) { Destroy(_arenaRoot); _arenaRoot = null; }
            _arenaFloorTr = _arenaChalkTr = _arenaMistTr = _arenaMonolithsTr = _arenaDomeTr = _arenaEmbersTr = null;
            _arenaDomeMat = null;
            if (_crestNarda != null) { Destroy(_crestNarda); _crestNarda = null; }
            if (_crestBot != null) { Destroy(_crestBot); _crestBot = null; }
            _crestNardaBlL = _crestNardaBlR = _crestBotBlL = _crestBotBlR = null;
            if (_koHaloNarda != null) { Destroy(_koHaloNarda); _koHaloNarda = null; }
            if (_koHaloBot != null) { Destroy(_koHaloBot); _koHaloBot = null; }
            if (_winMotesRoot != null) { Destroy(_winMotesRoot); _winMotesRoot = null; }

            if (_inIsolatedPocket)
            {
                _inIsolatedPocket = false;
                if (tps != null) tps.TeleportTo(_preDuelNardaPos + Vector3.up * 0.04f, _preDuelNardaRot.eulerAngles.y);
                else TeleportNardaDirect(_preDuelNardaPos, _preDuelNardaRot);
                if (_duelBot != null)
                    _duelBot.transform.SetPositionAndRotation(_preDuelBotPos, _preDuelBotRot);
            }
            if (_duelBot != null)
            {
                _duelBot.SetVoronoiGlitchPhase(0f);
                _duelBot.ExitDuelLock(_duelOutcome > 0);
                _duelBot = null;
            }
            _camDutchDeg = 0f;
            SetSlingshotVisible(true);
            if (_anim != null) _anim.SetBool(HashIsKnockout, false);
            PlayFullBodyState("Idle", 0.14f);
            if (tps != null && !tps.IsMobileMode()) tps.SetCursorLock(true);
        }

        // =====================================================================
        // UPDATE, LATEUPDATE PINNING & SILKY-SMOOTH CAMERA LANGUAGE!
        // =====================================================================
        private void Update()
        {
            if (IsSkillEquipped)
            {
                // Seamless Standing Full-Body <-> Moving UpperBody sync!
                if (_anim != null && tps != null && !IsDuelActive && _blinkPhase == BlinkPhase.None)
                {
                    bool movingNow = tps.CurrentMoveSpeed >= 0.18f || tps.IsCrouching || tps.IsSliding;
                    if (_wasMovingWhileSkill && !movingNow)
                    {
                        string holdState = EquippedSkill == NardaEquippedSkill.Piko ? "Piko_HoldLoop"
                                         : (EquippedSkill == NardaEquippedSkill.PitikBulag ? "PitikBulag_HoldLoop" : "Ult_BatoPik_HoldLoop");
                        float l1Nt = _anim.layerCount > 1 ? Mathf.Repeat(_anim.GetCurrentAnimatorStateInfo(1).normalizedTime, 1f) : 0f;
                        _anim.CrossFadeInFixedTime(holdState, 0.10f, 0, l1Nt);
                    }
                    _wasMovingWhileSkill = movingNow;
                }

                if (_handPikoReticle != null) _handPikoReticle.Rotate(0f, 135f * Time.deltaTime, 0f);
                if (_handPikoMist != null) _handPikoMist.Rotate(0f, -85f * Time.deltaTime, 0f);
                if (_handPitikMist != null) _handPitikMist.Rotate(0f, -90f * Time.deltaTime, 0f);
                if (_handUltMist != null) _handUltMist.Rotate(0f, -85f * Time.deltaTime, 0f);
                if (EquippedSkill == NardaEquippedSkill.Piko)
                    UpdatePikoPlacementPreview();
                else if (EquippedSkill == NardaEquippedSkill.BatoPik)
                    UpdateIsoAimIndicator();
            }

            if (!ShouldHideSlingshot)
                SetSlingshotVisible(true);

            if (WasKeyPressed(KeyCode.F3))
                TriggerTestPlayerBlindPOV();

            TickPikoFlight();
            TickPikoBeaconAndBlink();
            TickPitikOrbs();
            TickDuelStateMachine();

            if (_camImpactAge < _camImpactDur) _camImpactAge += Time.deltaTime;
            if (_camFlashOverlayAlpha > 0f) _camFlashOverlayAlpha = Mathf.MoveTowards(_camFlashOverlayAlpha, 0f, Time.deltaTime * 2.2f);
        }

        private void SampleSkillAnimProgress(string equipState, string holdState, out bool isEquip, out float u)
        {
            isEquip = false;
            u = 0f;
            if (_anim == null) return;
            int layer = _anim.layerCount > 1 ? 1 : 0;
            AnimatorStateInfo st = _anim.GetCurrentAnimatorStateInfo(layer);
            if (_anim.IsInTransition(layer))
            {
                AnimatorStateInfo nxt = _anim.GetNextAnimatorStateInfo(layer);
                if (nxt.IsName(holdState))
                {
                    u = Mathf.Repeat(nxt.normalizedTime, 1f);
                    return;
                }
            }
            if (st.IsName(equipState))
            {
                isEquip = true;
                u = Mathf.Clamp01(st.normalizedTime);
                return;
            }
            if (st.IsName(holdState))
            {
                u = Mathf.Repeat(st.normalizedTime, 1f);
                return;
            }
            // Fallback to Layer 0 if standing full-body state is ahead of Layer 1
            if (layer == 1)
            {
                AnimatorStateInfo st0 = _anim.GetCurrentAnimatorStateInfo(0);
                if (st0.IsName(equipState)) { isEquip = true; u = Mathf.Clamp01(st0.normalizedTime); return; }
                if (st0.IsName(holdState))  { u = Mathf.Repeat(st0.normalizedTime, 1f); return; }
            }
            u = Mathf.Repeat(Time.time / 1.6f, 1f);
        }

        private void LateUpdate()
        {
            // 1. Skill 1 [Z] Piko — Playful 2-Beat Parabolic Toss-and-Catch Juggle synced 1:1 to Blender Piko_Equip & Piko_HoldLoop!
            if (EquippedSkill == NardaEquippedSkill.Piko && _handPikoRoot != null)
            {
                SampleSkillAnimProgress("Piko_Equip", "Piko_HoldLoop", out bool inEq, out float u);
                float stoneAir = 0f;
                float spinDeg = Time.time * 55f;
                if (inEq)
                {
                    if (u >= 0.30f && u < 0.72f)
                    {
                        float k = (u - 0.30f) / 0.42f;
                        stoneAir = Mathf.Sin(k * Mathf.PI) * 0.155f;
                    }
                    spinDeg = u * 360f;
                }
                else
                {
                    if (u < 0.52f)
                    {
                        float b = u / 0.52f;
                        if (b >= 0.22f && b < 0.76f)
                        {
                            float k = (b - 0.22f) / 0.54f;
                            stoneAir = Mathf.Sin(k * Mathf.PI) * 0.210f;
                            spinDeg = k * 360f;
                        }
                        else spinDeg = 0f;
                    }
                    else
                    {
                        float b = (u - 0.52f) / 0.48f;
                        if (b >= 0.22f && b < 0.74f)
                        {
                            float k = (b - 0.22f) / 0.52f;
                            stoneAir = Mathf.Sin(k * Mathf.PI) * 0.135f;
                            spinDeg = k * 180f;
                        }
                        else spinDeg = 0f;
                    }
                }
                Vector3 palmBase = _boneHandR != null
                    ? (_boneHandR.position + transform.up * 0.036f + transform.forward * 0.042f + transform.right * 0.008f)
                    : (transform.position + Vector3.up * 0.76f + transform.forward * 0.24f + transform.right * 0.18f);
                _handPikoRoot.transform.SetPositionAndRotation(palmBase, transform.rotation);
                if (_handPikoStoneModel != null)
                {
                    _handPikoStoneModel.transform.localPosition = new Vector3(0f, stoneAir, 0f);
                    _handPikoStoneModel.transform.localRotation = Quaternion.Euler(spinDeg * 0.6f, spinDeg, 15f);
                }
            }

            // 2. Skill 2 [C] Pitik-Bulag — Spark Finger-Snap Groove (Beat 1 fingertip hop-roll + Beat 2 *SNAP!* starburst & chalk halo pop!)
            if (EquippedSkill == NardaEquippedSkill.PitikBulag && _handPitikRoot != null)
            {
                SampleSkillAnimProgress("PitikBulag_Equip", "PitikBulag_HoldLoop", out bool inEq, out float u);
                float sparkHop = 0f;
                float rollBlend = 0f;
                float snapPeak = 0f;
                float snapHaloSc = 0.001f;
                float rootSc = 1f;

                if (inEq)
                {
                    rootSc = 0.25f + 0.85f * u;
                    if (u >= 0.58f)
                    {
                        float sp = u < 0.74f ? Mathf.Clamp01((u - 0.58f) / 0.16f) : Mathf.Clamp01(1f - (u - 0.74f) / 0.20f);
                        snapPeak = sp;
                        snapHaloSc = sp > 0.02f ? (0.35f + 0.95f * sp) : 0.001f;
                    }
                }
                else
                {
                    float hopU = (u - 0.12f) / 0.30f;
                    if (hopU > 0f && hopU < 1f)
                    {
                        rollBlend = Mathf.Sin(hopU * Mathf.PI);
                        sparkHop = 0.052f * rollBlend;
                    }
                    float ds = (u - 0.70f) / 0.075f;
                    snapPeak = Mathf.Exp(-(ds * ds));
                    rootSc = 1.0f + 0.30f * snapPeak + 0.12f * rollBlend;

                    if (u >= 0.66f && u <= 0.84f)
                    {
                        float su = (u - 0.66f) / 0.18f;
                        snapHaloSc = (0.35f + 1.15f * Mathf.Sin(su * Mathf.PI * 0.72f)) * (1f - 0.55f * su * su);
                    }
                }

                Vector3 basePos;
                if (_boneThumb3R != null && _boneMiddle3R != null)
                {
                    Vector3 pinch = (_boneThumb3R.position + _boneMiddle3R.position) * 0.5f;
                    if (_boneIndex2R != null && rollBlend > 0.001f)
                        pinch = Vector3.Lerp(pinch, _boneIndex2R.position, 0.45f * rollBlend);
                    basePos = pinch + transform.up * (0.028f + sparkHop) + transform.forward * 0.024f + transform.right * 0.012f;
                }
                else if (_boneHandR != null)
                {
                    basePos = _boneHandR.position + transform.up * (0.055f + sparkHop) + transform.forward * 0.040f + transform.right * 0.016f;
                }
                else
                {
                    basePos = transform.position + Vector3.up * (0.84f + sparkHop) + transform.forward * 0.22f + transform.right * 0.20f;
                }

                _handPitikRoot.transform.SetPositionAndRotation(basePos, transform.rotation);
                _handPitikRoot.transform.localScale = Vector3.one * rootSc;

                float dt = Time.deltaTime;
                float starSpd = 210f + 540f * snapPeak + 220f * rollBlend;
                float swirlSpd = 270f + 780f * snapPeak + 310f * rollBlend;
                if (_handPitikCore != null) _handPitikCore.Rotate(starSpd * 0.45f * dt, starSpd * dt, starSpd * 0.72f * dt);
                if (_handPitikRing != null) _handPitikRing.Rotate(swirlSpd * 0.35f * dt, -swirlSpd * dt, -swirlSpd * 0.65f * dt);
                if (_handPitikBubbles != null) _handPitikBubbles.Rotate(0f, (140f + 260f * snapPeak) * dt, 65f * dt);
                if (_handPitikSnapHalo != null)
                {
                    _handPitikSnapHalo.localScale = Vector3.one * snapHaloSc;
                    _handPitikSnapHalo.localRotation = Quaternion.Euler(82f, 0f, 0f) * Quaternion.Euler(0f, Time.time * 180f, 0f);
                }
            }

            // 3. Ultimate [X] Bato-Bato Pik — Left-Palm Cradle + Right-Index Orbit Poke & Spin Acceleration (2 pokes per loop!)
            if (EquippedSkill == NardaEquippedSkill.BatoPik && _handUltRoot != null)
            {
                SampleSkillAnimProgress("Ult_BatoPik_Equip", "Ult_BatoPik_HoldLoop", out bool inEq, out float u);
                float poke = 0f;
                float hubSc = 1f;
                if (inEq)
                {
                    if (u < 0.42f)
                    {
                        float k = u / 0.42f;
                        float ease = 1f - Mathf.Pow(1f - k, 2.4f);
                        hubSc = 0.05f + 0.55f * ease;
                    }
                    else
                    {
                        float k = (u - 0.42f) / 0.58f;
                        float ease = k * k * (3f - 2f * k);
                        hubSc = 0.60f + 0.40f * ease + 0.10f * Mathf.Sin(k * Mathf.PI);
                    }
                }
                else
                {
                    float d1 = (u - 0.24f) / 0.095f;
                    float d2 = (u - 0.72f) / 0.095f;
                    poke = Mathf.Max(Mathf.Exp(-(d1 * d1)), Mathf.Exp(-(d2 * d2)));
                    hubSc = 1.0f + 0.07f * poke;
                }

                Transform palmL = _boneHandL != null ? _boneHandL : _boneHandR;
                Vector3 ultPos = palmL != null
                    ? (palmL.position + transform.up * (0.092f + 0.012f * poke) + transform.forward * 0.044f - transform.right * 0.032f)
                    : (transform.position + Vector3.up * 0.86f + transform.forward * 0.20f - transform.right * 0.22f);

                _handUltRoot.transform.SetPositionAndRotation(ultPos, transform.rotation);
                _handUltRoot.transform.localScale = Vector3.one * hubSc;
                if (_handUltHub != null)
                {
                    float spinDegSec = inEq ? 210f : (155f + 500f * poke);
                    _handUltHub.Rotate(0f, spinDegSec * Time.deltaTime, 0f);
                }
            }
        }

        /// <summary>
        /// Runs FIRST in BlendYoungstarTPSController.UpdateTPSCamera — owns camera 100% during duel with ZERO TPS tug-of-war!
        /// </summary>
        public bool TryDriveExclusiveSkillCamera(Transform camTr, Camera cam)
        {
            if (_duelPhase == DuelPhase.None || _duelPhase == DuelPhase.CastWave || camTr == null || cam == null)
            {
                _duelCamInit = false;
                return false;
            }

            if (!_duelCamInit)
            {
                _duelCamInit = true;
                _duelCamPos = camTr.position;
                _duelCamRot = camTr.rotation;
                _duelCamFov = cam.fieldOfView;
            }

            Vector3 wantPos = _duelCamPos;
            Vector3 wantLook = _duelCenter + Vector3.up * 0.74f;
            float wantFov = 48f;
            float rollDeg = _camDutchDeg;

            if (_duelHeroCamMode)
            {
                if (_duelPhase == DuelPhase.TetherPull)
                {
                    float u = Mathf.Clamp01(_duelTimer / 0.55f);
                    wantPos = _duelCenter + _duelRightAxis * 2.55f + _duelForwardAxis * Mathf.Lerp(0.45f, -0.05f, u) + Vector3.up * 1.18f;
                    wantLook = _duelCenter + Vector3.up * 0.58f;
                    wantFov = Mathf.Lerp(56f, 48f, u);
                }
                else if (_duelPhase == DuelPhase.ReadyBounce)
                {
                    float u = Mathf.Clamp01(_duelTimer / 2.15f);
                    float orbit = Mathf.Lerp(-0.14f, 0.12f, u);
                    float beatPulse = Mathf.Abs(Mathf.Sin(_duelTimer * Mathf.PI / 0.65f)) * 1.0f;
                    float dist = (_duelRound > 1 ? 2.28f : 2.42f) - u * 0.14f;
                    wantPos = _duelCenter + _duelRightAxis * dist + _duelForwardAxis * orbit + Vector3.up * 1.18f;
                    wantLook = _duelCenter + Vector3.up * 0.58f;
                    wantFov = (_duelRound > 1 ? 46f : 48f) - u * 2.5f - beatPulse;
                }
                else if (_duelPhase == DuelPhase.PikReveal || _duelPhase == DuelPhase.ClashUhOh)
                {
                    wantPos = _duelCenter + _duelRightAxis * 2.28f + _duelForwardAxis * 0.04f + Vector3.up * 1.02f;
                    wantLook = _duelCenter + Vector3.up * 0.72f;
                    wantFov = _duelPhase == DuelPhase.ClashUhOh ? 42f : 46f;
                }
                else if (_duelPhase == DuelPhase.TieBounce)
                {
                    wantPos = _duelCenter + _duelRightAxis * 2.38f + Vector3.up * 1.04f;
                    wantLook = _duelCenter + Vector3.up * 0.68f;
                    wantFov = 48f;
                }
                else if (_duelPhase == DuelPhase.ResolutionKO || _duelPhase == DuelPhase.Dissolve)
                {
                    float midShift = _duelOutcome > 0 ? 0.22f : -0.22f;
                    wantPos = _duelCenter + _duelRightAxis * 2.42f + _duelForwardAxis * midShift + Vector3.up * 1.06f;
                    wantLook = _duelCenter + _duelForwardAxis * midShift + Vector3.up * 0.66f;
                    wantFov = 50f;
                }
            }
            else
            {
                if (_duelPhase == DuelPhase.ResolutionKO && _duelOutcome < 0)
                {
                    wantPos = _duelNardaPos - _duelForwardAxis * 1.18f + _duelRightAxis * 0.84f + Vector3.up * 0.56f;
                    wantLook = _duelBotDuelPos + Vector3.up * 0.78f;
                    wantFov = 52f;
                    rollDeg = Mathf.Sin(_duelTimer * 3.6f) * 3.8f;
                }
                else
                {
                    wantPos = _duelNardaPos - _duelForwardAxis * 1.15f + _duelRightAxis * 0.68f + Vector3.up * 0.92f;
                    wantLook = _duelBotDuelPos + Vector3.up * (_duelPhase == DuelPhase.PikReveal ? 0.94f : 0.78f);
                    wantFov = _duelPhase == DuelPhase.PikReveal ? 44f : (_duelPhase == DuelPhase.ResolutionKO ? 56f : 50f);
                }
            }

            // Wall safety SphereCast from duel center
            Vector3 fromC = wantPos - wantLook;
            if (Physics.SphereCast(wantLook, 0.16f, fromC.normalized, out RaycastHit hit, fromC.magnitude, environmentMask, QueryTriggerInteraction.Ignore))
                wantPos = wantLook + fromC.normalized * Mathf.Max(0.85f, hit.distance - 0.12f);

            // Framerate-independent silky exponential smoothing (ZERO stutter, ZERO lag!)
            float dt = Mathf.Clamp(Time.deltaTime, 0.0005f, 0.05f);
            float kp = 1f - Mathf.Exp(-6.8f * dt);
            float kr = 1f - Mathf.Exp(-8.5f * dt);
            _duelCamPos = Vector3.Lerp(_duelCamPos, wantPos, kp);
            Quaternion targetRot = Quaternion.LookRotation((wantLook - _duelCamPos).normalized, Vector3.up) * Quaternion.Euler(0f, 0f, rollDeg);
            _duelCamRot = Quaternion.Slerp(_duelCamRot, targetRot, kr);
            _duelCamFov = Mathf.Lerp(_duelCamFov, wantFov, kp);

            // Smooth sinusoidal damped impact punch (ZERO jagged random flicker!)
            Vector3 finalPos = _duelCamPos;
            Quaternion finalRot = _duelCamRot;
            if (_camImpactAge < _camImpactDur)
            {
                float u = _camImpactAge / _camImpactDur;
                float wave = Mathf.Sin(u * Mathf.PI * 3.5f) * Mathf.Exp(-u * 4.5f);
                finalPos += _duelCamRot * new Vector3(wave * _camImpactAmp, Mathf.Abs(wave) * _camImpactAmp * 0.45f, 0f);
                finalRot = finalRot * Quaternion.Euler(0f, 0f, wave * 4.2f);
            }

            camTr.position = finalPos;
            camTr.rotation = finalRot;
            cam.fieldOfView = _duelCamFov;
            return true;
        }

        /// <summary>
        /// Non-exclusive additive FX layered cleanly AFTER normal TPS camera (Piko Blink FOV kick & Pitik Blinded gentle sway).
        /// </summary>
        public void ApplyAdditiveCameraFX(Transform camTr, Camera cam)
        {
            if (camTr == null || cam == null) return;
            if (_blinkPhase != BlinkPhase.None)
            {
                float k = 1f - Mathf.Exp(-14f * Time.deltaTime);
                cam.fieldOfView = Mathf.Lerp(cam.fieldOfView, (tps != null ? tps.normalFov : 64f) + _blinkFovKick, k);
            }
            if (_playerBlindAge < _playerBlindDur)
            {
                float t = _playerBlindAge / _playerBlindDur;
                float env = Mathf.Sin(Mathf.Clamp01(t) * Mathf.PI);
                float roll = Mathf.Sin(_playerBlindAge * 3.8f) * 4.5f * env * _playerBlindRollSeed;
                camTr.rotation = camTr.rotation * Quaternion.Euler(0f, 0f, roll);
            }
        }

        // =====================================================================
        // ONGUI OVERLAYS (BLENDER RADIAL BLIND VEIL, WARP VIGNETTE, RPS PICKER)
        // =====================================================================
        private void EnsureGuiResources(float uiScale)
        {
            if (_whiteTex == null)
            {
                _whiteTex = new Texture2D(1, 1);
                _whiteTex.SetPixel(0, 0, Color.white);
                _whiteTex.Apply();
            }
            if (_radialClearTex == null)
            {
                // Soft radial clearing mask matching Blender Pitik Target Blinded POV!
                int sz = 128;
                _radialClearTex = new Texture2D(sz, sz, TextureFormat.RGBA32, false);
                float half = (sz - 1) * 0.5f;
                for (int y = 0; y < sz; y++)
                    for (int x = 0; x < sz; x++)
                    {
                        float r = Vector2.Distance(new Vector2(x, y), new Vector2(half, half)) / half;
                        // Completely transparent center (r < 0.42), crisp warm halo at screen perimeter!
                        float a = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.42f, 1.05f, r));
                        _radialClearTex.SetPixel(x, y, new Color(1f, 0.94f, 0.72f, a));
                    }
                _radialClearTex.Apply();
            }
            if (_star4Tex == null)
            {
                // Sharp concave graphic 4-point star matching Blender FX_Pitik_TargetBlindStars & FX_S2_NardaKOEdges!
                int sz = 128;
                _star4Tex = new Texture2D(sz, sz, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
                float half = (sz - 1) * 0.5f;
                for (int y = 0; y < sz; y++)
                    for (int x = 0; x < sz; x++)
                    {
                        float ax = Mathf.Abs(x - half) / half;
                        float ay = Mathf.Abs(y - half) / half;
                        // Concave astroid star: x^0.55 + y^0.55 <= 1.0
                        float d = Mathf.Pow(Mathf.Max(0.0001f, ax), 0.52f) + Mathf.Pow(Mathf.Max(0.0001f, ay), 0.52f);
                        float a = Mathf.Clamp01((0.96f - d) * 18f);
                        _star4Tex.SetPixel(x, y, new Color(1f, 1f, 1f, a));
                    }
                _star4Tex.Apply();
            }
            if (_speedRayTex == null)
            {
                // Sharp tapered diagonal corner speed-ray wedge matching Blender Target Blinded & Piko Warp overlays!
                int w = 128, h = 32;
                _speedRayTex = new Texture2D(w, h, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
                for (int y = 0; y < h; y++)
                    for (int x = 0; x < w; x++)
                    {
                        float u = x / (float)(w - 1);
                        float vy = Mathf.Abs((y / (float)(h - 1)) * 2f - 1f);
                        float maxW = Mathf.Pow(1f - u, 0.9f);
                        float a = Mathf.Clamp01((maxW - vy) * 14f) * Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0f, 0.08f, u));
                        _speedRayTex.SetPixel(x, y, new Color(1f, 1f, 1f, a));
                    }
                _speedRayTex.Apply();
            }
            if (_opticalStreakTex == null)
            {
                // Soft silky horizontal optical anamorphic flare gradient (1:1 Blender V2 Target Blinded POV!)
                int w = 256, h = 64;
                _opticalStreakTex = new Texture2D(w, h, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
                for (int y = 0; y < h; y++)
                {
                    float dv = 1f - Mathf.Abs((y / (float)(h - 1)) * 2f - 1f);
                    float vy = Mathf.Pow(Mathf.Clamp01(dv), 2.8f);
                    for (int x = 0; x < w; x++)
                    {
                        float du = 1f - Mathf.Abs((x / (float)(w - 1)) * 2f - 1f);
                        float vx = Mathf.Pow(Mathf.Clamp01(du), 2.2f);
                        _opticalStreakTex.SetPixel(x, y, new Color(1f, 0.94f, 0.74f, vx * vy));
                    }
                }
                _opticalStreakTex.Apply();
            }
            if (_pillStyle == null)
            {
                var dark = new Texture2D(1, 1); dark.SetPixel(0, 0, new Color(0.05f, 0.09f, 0.12f, 0.86f)); dark.Apply();
                var gold = new Texture2D(1, 1); gold.SetPixel(0, 0, new Color(0.98f, 0.76f, 0.18f, 0.96f)); gold.Apply();
                var mint = new Texture2D(1, 1); mint.SetPixel(0, 0, new Color(0.14f, 0.82f, 0.58f, 0.96f)); mint.Apply();

                _pillStyle = new GUIStyle(GUI.skin.box); _pillStyle.normal.background = dark;
                _btnStyle = new GUIStyle(GUI.skin.button) { fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
                _btnStyle.normal.background = dark; _btnStyle.normal.textColor = Color.white;
                _btnGoldStyle = new GUIStyle(_btnStyle); _btnGoldStyle.normal.background = gold; _btnGoldStyle.normal.textColor = new Color(0.06f, 0.06f, 0.04f);
                _btnMintStyle = new GUIStyle(_btnStyle); _btnMintStyle.normal.background = mint; _btnMintStyle.normal.textColor = new Color(0.03f, 0.09f, 0.08f);
                _bigBannerStyle = new GUIStyle(GUI.skin.label) { fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
                _bigBannerStyle.normal.textColor = Color.white;
                _subStyle = new GUIStyle(GUI.skin.label) { fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
                _subStyle.normal.textColor = new Color(0.92f, 0.98f, 0.96f);
            }
            _btnStyle.fontSize = Mathf.RoundToInt(13.5f * uiScale);
            _btnGoldStyle.fontSize = Mathf.RoundToInt(14.0f * uiScale);
            _btnMintStyle.fontSize = Mathf.RoundToInt(13.5f * uiScale);
            _bigBannerStyle.fontSize = Mathf.RoundToInt(18.5f * uiScale);
            _subStyle.fontSize = Mathf.RoundToInt(12.5f * uiScale);
        }

        private void OnGUI()
        {
            float uiScale = Mathf.Clamp(Screen.safeArea.height / 720f, 0.85f, 1.8f);
            EnsureGuiResources(uiScale);

            // 1. Piko V2 Spatial-Tear Blink Edge Vignette (OW2 Jade-Teal + Ice-Cyan + Amber-Gold perimeter refraction!)
            if (_blinkWarpAlpha > 0.01f)
            {
                GUI.color = new Color(0.08f, 0.86f, 0.74f, _blinkWarpAlpha * 0.22f);
                GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), _radialClearTex);
                DrawCornerSpeedRays(_blinkWarpAlpha * 0.65f, NardaVFXFactory.ColPikoIceCyan, NardaVFXFactory.ColPikoAmberGold, uiScale);
                GUI.color = Color.white;
            }

            // 2. Pitik Bulag V2 Misty Solar Refraction Blinded Target POV (1:1 Blender Panel 6:
            //    Smooth radiant Solar-White flash -> radial-clearing warm Amber-Gold + Ethereal Jade-Teal mist haze + horizontal optical lens flare — ZERO comic stars!)
            if (_playerBlindAge < _playerBlindDur)
            {
                float t = _playerBlindAge / _playerBlindDur;
                float flareAlpha;
                if (t < 0.24f)
                {
                    float a = Mathf.Lerp(0.96f, 0.86f, t / 0.24f);
                    GUI.color = new Color(1.00f, 0.96f, 0.82f, a);
                    GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), _whiteTex);
                    flareAlpha = Mathf.SmoothStep(0.0f, 0.95f, t / 0.14f);
                }
                else
                {
                    float u = (t - 0.24f) / 0.76f;
                    float fullA = Mathf.Lerp(0.84f, 0f, Mathf.Pow(u, 0.75f));
                    // Warm golden veil clearing softly from the center
                    GUI.color = new Color(1.00f, 0.92f, 0.68f, fullA * 0.34f);
                    GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), _whiteTex);
                    // Outer Ethereal Jade-Teal + Warm Solar-Gold radial mist perimeter!
                    GUI.color = new Color(0.18f, 0.84f, 0.76f, fullA * 0.52f);
                    GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), _radialClearTex);
                    GUI.color = new Color(1.00f, 0.78f, 0.26f, fullA * 0.72f);
                    GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), _radialClearTex);
                    flareAlpha = Mathf.Clamp01(1f - Mathf.Pow(u, 1.35f));
                }

                // Sleek optical horizontal anamorphic lens-flare glare across eye level!
                if (_opticalStreakTex != null && flareAlpha > 0.01f)
                {
                    float sw = Screen.width * 0.94f;
                    float sh = 140f * uiScale * (0.65f + 0.35f * flareAlpha);
                    GUI.color = new Color(1.00f, 0.94f, 0.72f, flareAlpha * 0.82f);
                    GUI.DrawTexture(new Rect((Screen.width - sw) * 0.5f, Screen.height * 0.46f - sh * 0.5f, sw, sh), _opticalStreakTex);
                }
                GUI.color = Color.white;
            }

            // 3. Duel KO Impact Flash Veil + Sleek Ethereal Vignette when Narda Loses (ZERO comic 4-pt corner stars!)
            if (_camFlashOverlayAlpha > 0.01f)
            {
                GUI.color = new Color(_camFlashOverlayCol.r, _camFlashOverlayCol.g, _camFlashOverlayCol.b, _camFlashOverlayAlpha);
                GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), _whiteTex);
                GUI.color = Color.white;
            }
            if (_duelPhase == DuelPhase.ResolutionKO && _duelOutcome < 0)
            {
                float koA = Mathf.Clamp01(Mathf.Sin(Mathf.Clamp01(_duelTimer / 2.2f) * Mathf.PI) * 1.2f);
                GUI.color = new Color(1.0f, 0.68f, 0.16f, koA * 0.42f);
                GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), _radialClearTex);
                GUI.color = Color.white;
            }

            Rect safe = Screen.safeArea;
            float cx = Screen.width * 0.5f;
            bool mobile = tps != null && tps.IsMobileMode();
            float topY = (Screen.height - safe.yMax) + 8f * uiScale;

            bool recHidden = MobileTouchControls.IsHudHiddenForRecording;

            // 4. Equipped Skill Action Prompt (Mobile actions handled cleanly by transparent circular MobileTouchControls!)
            if (!recHidden && IsSkillEquipped)
            {
                float bw = Mathf.Min(Screen.width * 0.66f, 520f * uiScale);
                float bh = 28f * uiScale;
                float by = mobile ? (topY + 60f * uiScale) : (Screen.height - 156f * uiScale);
                GUI.Box(new Rect(cx - bw * 0.5f, by, bw, bh), GUIContent.none, _pillStyle);
                _subStyle.normal.textColor = NardaVFXFactory.ColStarGold;
                GUI.Label(new Rect(cx - bw * 0.5f, by, bw, bh), ActivePromptBanner, _subStyle);
            }
            else if (!recHidden && IsNardaBahayBoostActive && !IsDuelActive)
            {
                float bw = 230f * uiScale;
                float bh = 26f * uiScale;
                float by = mobile ? (topY + 60f * uiScale) : (Screen.height - 152f * uiScale);
                GUI.Box(new Rect(cx - bw * 0.5f, by, bw, bh), GUIContent.none, _pillStyle);
                _subStyle.normal.textColor = NardaVFXFactory.ColMintBright;
                GUI.Label(new Rect(cx - bw * 0.5f, by, bw, bh), "BAHAY BOOST · +28% HOP SPEED", _subStyle);
            }

            // 5. BATO-BATO-PIK INTERACTIVE DUEL HUD (Only once inside the Rift Domain — not while Iso wave is traveling!)
            if (_duelPhase != DuelPhase.None && _duelPhase != DuelPhase.CastWave)
            {
                DrawBatoPikDuelOverlay(uiScale, cx, recHidden);
            }
        }

        private void DrawScreenStar(float x, float y, float size, Color col)
        {
            if (_star4Tex == null || col.a <= 0.01f) return;
            GUI.color = col;
            GUI.DrawTexture(new Rect(x - size * 0.5f, y - size * 0.5f, size, size), _star4Tex);
        }

        private void DrawCornerSpeedRays(float alpha, Color colA, Color colB, float uiScale)
        {
            if (_speedRayTex == null || alpha <= 0.01f) return;
            Matrix4x4 prev = GUI.matrix;
            float w = Screen.width, h = Screen.height;
            float rayL = 175f * uiScale;
            float rayH = 16f * uiScale;
            void RayAt(float x, float y, float deg, Color c, float lenMul)
            {
                GUI.matrix = prev;
                GUIUtility.RotateAroundPivot(deg, new Vector2(x, y));
                GUI.color = new Color(c.r, c.g, c.b, alpha);
                GUI.DrawTexture(new Rect(x, y - rayH * 0.5f, rayL * lenMul, rayH), _speedRayTex);
            }
            // Top-left, Top-right, Bottom-left, Bottom-right graphic comic speedlines (Blender aaa_tgt_grid.png!)
            RayAt(0f, 0f, 34f, colA, 1.15f);
            RayAt(w * 0.06f, 0f, 44f, colB, 0.85f);
            RayAt(w, 0f, 146f, colA, 1.15f);
            RayAt(w * 0.94f, 0f, 136f, colB, 0.85f);
            RayAt(0f, h, -34f, colA, 1.15f);
            RayAt(w * 0.06f, h, -44f, colB, 0.85f);
            RayAt(w, h, -146f, colA, 1.15f);
            RayAt(w * 0.94f, h, -136f, colB, 0.85f);
            GUI.matrix = prev;
            GUI.color = Color.white;
        }

        private void DrawBatoPikDuelOverlay(float uiScale, float cx, bool recHidden)
        {
            if (!recHidden)
            {
                float topY = 58f * uiScale;
                string phaseTxt = _duelPhase == DuelPhase.ReadyBounce
                    ? $"ROUND {_duelRound}  ·  BA-TO! BA-TO! ..."
                    : ((_duelPhase == DuelPhase.PikReveal || _duelPhase == DuelPhase.ClashUhOh) ? "PIK!!"
                    : (_duelPhase == DuelPhase.TieBounce ? "TIE!  REMATCH!!"
                    : (_duelPhase == DuelPhase.ResolutionKO
                        ? (_duelOutcome > 0 ? $"NARDA WINS!  ({_nardaChoice.ToString().ToUpper()} BEATS {_botChoice.ToString().ToUpper()})"
                                            : $"NARDA KNOCKED OUT!  ({_botChoice.ToString().ToUpper()} BEATS {_nardaChoice.ToString().ToUpper()})")
                        : "BATO-BATO-PIK DUEL")));

                float headW = Mathf.Min(Screen.width * 0.78f, 610f * uiScale);
                float headH = 38f * uiScale;
                GUI.Box(new Rect(cx - headW * 0.5f, topY, headW, headH), GUIContent.none, _pillStyle);
                _bigBannerStyle.normal.textColor = (_duelPhase == DuelPhase.ResolutionKO && _duelOutcome < 0)
                    ? new Color(1.0f, 0.42f, 0.38f)
                    : NardaVFXFactory.ColStarGold;
                GUI.Label(new Rect(cx - headW * 0.5f, topY, headW, headH), phaseTxt, _bigBannerStyle);

                // Live Camera Language & CPU Outcome Test Bar (generous widths — zero text clipping!)
                float subW = 205f * uiScale;
                float subH = 28f * uiScale;
                float subY = topY + headH + 6f * uiScale;
                if (GUI.Button(new Rect(cx - subW - 6f * uiScale, subY, subW, subH),
                    _duelHeroCamMode ? "CAM: HERO SHOWDOWN" : "CAM: OTS CASTER", _btnMintStyle))
                {
                    _duelHeroCamMode = !_duelHeroCamMode;
                }
                string cpuLbl = _cpuMode == DuelCpuMode.Random ? "CPU: RANDOM"
                              : (_cpuMode == DuelCpuMode.ForceNardaWin ? "CPU: NARDA WINS"
                              : (_cpuMode == DuelCpuMode.ForceNardaLose ? "CPU: NARDA LOSES" : "CPU: TIE -> REMATCH"));
                if (GUI.Button(new Rect(cx + 6f * uiScale, subY, subW, subH), cpuLbl, _btnStyle))
                {
                    _cpuMode = (DuelCpuMode)(((int)_cpuMode + 1) % 4);
                }
            }

            // Big Touch & Click Friendly Rock / Paper / Scissors Picker cleanly above the bottom skill dock!
            // In Record Mode, buttons are invisible (GUIStyle.none) yet stay 100% pressable at their exact rects!
            if (_duelPhase == DuelPhase.ReadyBounce)
            {
                float bw = 136f * uiScale;
                float bh = 50f * uiScale;
                float gap = 14f * uiScale;
                float totalW = bw * 3f + gap * 2f;
                float bx = cx - totalW * 0.5f;
                float by = Screen.height - bh - 120f * uiScale;

                if (GUI.Button(new Rect(bx, by, bw, bh), recHidden ? "" : "[1] ROCK\nBATO", recHidden ? GUIStyle.none : (_nardaChoice == RpsChoice.Rock ? _btnGoldStyle : _btnStyle)))
                    _nardaChoice = RpsChoice.Rock;
                if (GUI.Button(new Rect(bx + bw + gap, by, bw, bh), recHidden ? "" : "[2] PAPER\nPAPEL", recHidden ? GUIStyle.none : (_nardaChoice == RpsChoice.Paper ? _btnGoldStyle : _btnStyle)))
                    _nardaChoice = RpsChoice.Paper;
                if (GUI.Button(new Rect(bx + (bw + gap) * 2f, by, bw, bh), recHidden ? "" : "[3] SCISSORS\nGUNTING", recHidden ? GUIStyle.none : (_nardaChoice == RpsChoice.Scissors ? _btnMintStyle : _btnStyle)))
                    _nardaChoice = RpsChoice.Scissors;
            }
        }

        private void ReadDuelRpsKeyInput()
        {
#if ENABLE_INPUT_SYSTEM
            var kb = Keyboard.current;
            if (kb != null)
            {
                if (kb.digit1Key.wasPressedThisFrame) _nardaChoice = RpsChoice.Rock;
                else if (kb.digit2Key.wasPressedThisFrame) _nardaChoice = RpsChoice.Paper;
                else if (kb.digit3Key.wasPressedThisFrame) _nardaChoice = RpsChoice.Scissors;
                return;
            }
#endif
#if ENABLE_LEGACY_INPUT_MANAGER
            if (Input.GetKeyDown(KeyCode.Alpha1)) _nardaChoice = RpsChoice.Rock;
            else if (Input.GetKeyDown(KeyCode.Alpha2)) _nardaChoice = RpsChoice.Paper;
            else if (Input.GetKeyDown(KeyCode.Alpha3)) _nardaChoice = RpsChoice.Scissors;
#endif
        }

        private bool IsPlayerHoldingMoveInput()
        {
            if (tps != null && tps.mobileControls != null && tps.mobileControls.IsActive && tps.mobileControls.MoveInput.sqrMagnitude > 0.05f)
                return true;
#if ENABLE_INPUT_SYSTEM
            var kb = Keyboard.current;
            if (kb != null)
                return kb.wKey.isPressed || kb.aKey.isPressed || kb.sKey.isPressed || kb.dKey.isPressed || kb.leftShiftKey.isPressed;
#endif
#if ENABLE_LEGACY_INPUT_MANAGER
            return Input.GetKey(KeyCode.W) || Input.GetKey(KeyCode.A) || Input.GetKey(KeyCode.S) || Input.GetKey(KeyCode.D) || Input.GetKey(KeyCode.LeftShift);
#else
            return false;
#endif
        }

        private static bool WasKeyPressed(KeyCode code)
        {
#if ENABLE_INPUT_SYSTEM
            var kb = Keyboard.current;
            if (kb != null && code == KeyCode.F3) return kb.f3Key.wasPressedThisFrame;
#endif
#if ENABLE_LEGACY_INPUT_MANAGER
            return Input.GetKeyDown(code);
#else
            return false;
#endif
        }

        private Vector3 GetAimForwardPlanar()
        {
            Vector3 fwd = Camera.main != null ? Camera.main.transform.forward : transform.forward;
            fwd.y = 0f;
            return fwd.sqrMagnitude > 0.001f ? fwd.normalized : transform.forward;
        }

        private Vector3 FindSafeGroundPoint(Vector3 desired, Vector3 origin, Vector3 dir, float maxDist)
        {
            Vector3 p = desired;
            // Wall check at waist height so stone/duel never clips inside buildings
            if (Physics.Raycast(origin + Vector3.up * 0.65f, dir, out RaycastHit wHit, maxDist, environmentMask, QueryTriggerInteraction.Ignore))
                p = wHit.point - dir * 0.55f;
            if (Physics.Raycast(new Vector3(p.x, origin.y + 3.5f, p.z), Vector3.down, out RaycastHit gHit, 10f, environmentMask, QueryTriggerInteraction.Ignore))
                p.y = gHit.point.y;
            else
                p.y = origin.y;
            return p;
        }

        private void SpawnTempExpandingRing(Vector3 pos, float startR, float endR, float life, Color core, Color rim)
        {
            var r = NardaVFXFactory.CreateRing("FX_TempRing", null, 0.84f, 1.0f, core, rim, 2.0f, true);
            r.transform.position = pos;
            var pop = r.AddComponent<NardaPopFadeRunner>();
            pop.Init(life, startR, endR, flatXZ: true);
        }

        private static void ShowToast(string msg, float dur = 1.6f)
        {
            if (KalyeahVisualStyleSwitcher.Instance != null)
                KalyeahVisualStyleSwitcher.Instance.ShowToast(msg, dur);
        }
    }

    public class NardaPopFadeRunner : MonoBehaviour
    {
        private static readonly int PropAlpha = Shader.PropertyToID("_Alpha");
        private float _age, _life, _s0, _s1;
        private bool _flatXZ;
        private Renderer[] _rends;
        private MaterialPropertyBlock _mpb;

        public void Init(float life, float startScale, float endScale, bool flatXZ = false)
        {
            _life = Mathf.Max(0.08f, life);
            _s0 = startScale; _s1 = endScale; _flatXZ = flatXZ;
            _rends = GetComponentsInChildren<Renderer>(true);
            _mpb = new MaterialPropertyBlock();
            ApplyScale(_s0);
        }

        private void ApplyScale(float s)
        {
            transform.localScale = _flatXZ ? new Vector3(s, 1f, s) : Vector3.one * s;
        }

        private void Update()
        {
            _age += Time.deltaTime;
            float t = Mathf.Clamp01(_age / _life);
            if (t >= 1f) { Destroy(gameObject); return; }
            float ease = 1f - Mathf.Pow(1f - t, 2.4f);
            ApplyScale(Mathf.Lerp(_s0, _s1, ease));
            float alpha = 1f - Mathf.Pow(t, 1.6f);
            if (_rends != null)
            {
                _mpb.SetFloat(PropAlpha, alpha * 0.94f);
                for (int i = 0; i < _rends.Length; i++)
                {
                    if (_rends[i] != null) _rends[i].SetPropertyBlock(_mpb);
                }
            }
        }
    }

    public class NardaLightFadeRunner : MonoBehaviour
    {
        private Light _l;
        private float _initI, _age, _life;

        public void Init(Light l, float life)
        {
            _l = l; _initI = l.intensity; _life = Mathf.Max(0.08f, life);
        }

        private void Update()
        {
            _age += Time.deltaTime;
            float t = Mathf.Clamp01(_age / _life);
            if (t >= 1f || _l == null) { Destroy(gameObject); return; }
            _l.intensity = _initI * (1f - t) * (1f - t);
        }
    }
}
