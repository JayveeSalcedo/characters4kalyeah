using System;
using System.Collections;
using System.IO;
using UnityEngine;

namespace Kalyeah.Playtest
{
    /// <summary>
    /// Deterministic 1920x1080 @ 30 FPS Real-Engine Cinematic Spotlight Recorder for C01 Narda!
    /// Reload-Domain-disabled SAFE (zero C# `??` on UnityEngine.Object, explicit SubsystemRegistration reset,
    /// Application.runInBackground = true, clean 1920x1080 RenderTexture capture with zero OnGUI/HUD in frames,
    /// while drawing a lightweight live progress indicator in the Game View only!).
    /// </summary>
    public class NardaSpotlightDirector : MonoBehaviour
    {
        public static bool IsRecording { get; private set; }
        public static bool CaptureFinished { get; private set; }
        public static string OutputRootDir = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/narda_hero_spotlight/assets/raw_unity_frames";

        private const int Width = 1920;
        private const int Height = 1080;
        private const int Fps = 30;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStatics()
        {
            IsRecording = false;
            CaptureFinished = false;
        }

        private BlendYoungstarTPSController _nardaTps;
        private NardaSkillController _nardaSkills;
        private Animator _nardaAnim;
        private Camera _cam;
        private RenderTexture _rt;
        private Texture2D _tex;

        private bool _camOverrideActive;
        private Vector3 _camPos;
        private Quaternion _camRot;
        private float _camFov = 45f;

        private float _savedAudioVol = 1f;
        private int _savedCaptureFps;
        private bool _savedRunInBg;

        private string _statusLine = "Preparing capture...";
        private int _capturedFramesTotal;
        private const int EstTotalFrames = 1480;

        private BlendTargetBot _botJumong;
        private BlendTargetBot _botJopay;
        private BlendTargetBot _botKarding;

        public void BeginCapture()
        {
            if (IsRecording) return;
            IsRecording = true;
            CaptureFinished = false;
            _capturedFramesTotal = 0;
            _statusLine = "Initializing Narda 1080p Spotlight Capture...";
            StartCoroutine(RunFullSpotlightSequence());
        }

        private void OnGUI()
        {
            // Drawn ONLY on the Editor Game View so you can watch progress live — NEVER rendered into _rt (1080p footage stays 100% UI-free!).
            if (!IsRecording) return;
            float pct = Mathf.Clamp01(_capturedFramesTotal / (float)EstTotalFrames);
            Rect box = new Rect(20, 20, 560, 68);
            GUI.color = new Color(0.04f, 0.16f, 0.17f, 0.90f);
            GUI.Box(box, "");
            GUI.color = Color.white;
            GUI.Label(new Rect(34, 28, 530, 24), $"KALYEAH! NARDA SPOTLIGHT CAPTURE (1920x1080 @ 30fps) — {pct * 100f:F0}%");
            GUI.Label(new Rect(34, 52, 530, 24), $"{_statusLine}  ({_capturedFramesTotal} frames saved)");
        }

        private void LateUpdate()
        {
            if (_camOverrideActive && _cam != null)
            {
                _cam.transform.SetPositionAndRotation(_camPos, _camRot);
                _cam.fieldOfView = _camFov;
            }
        }

        private void OnDestroy()
        {
            if (IsRecording)
                RestoreState();
        }

        private IEnumerator RunFullSpotlightSequence()
        {
            _savedAudioVol = AudioListener.volume;
            _savedCaptureFps = Time.captureFramerate;
            _savedRunInBg = Application.runInBackground;

            // Mute ALL procedural synth sounds, lock deterministic 30 FPS, keep running even if Editor loses focus!
            AudioListener.volume = 0f;
            Time.captureFramerate = Fps;
            Time.timeScale = 1f;
            Application.runInBackground = true;

            foreach (var hud in FindObjectsByType<PlaytestSceneHUD>(FindObjectsSortMode.None)) hud.enabled = false;
            foreach (var mm in FindObjectsByType<KalyeahValorantMinimap>(FindObjectsSortMode.None)) mm.enabled = false;
            foreach (var mc in FindObjectsByType<MobileTouchControls>(FindObjectsSortMode.None)) mc.enabled = false;

            // Create output dir immediately so we can verify start on disk right away
            Directory.CreateDirectory(OutputRootDir);
            string doneFlag = Path.Combine(OutputRootDir, "CAPTURE_DONE.txt");
            if (File.Exists(doneFlag)) File.Delete(doneFlag);

            // Safe Unity null checks (NEVER use `??` on UnityEngine.Object when Reload Domain is disabled!)
            Blend12HeroSwitcher switcher = FindAnyObjectByType<Blend12HeroSwitcher>();
            if (switcher != null && switcher.heroes != null && switcher.heroes.Length > 0)
            {
                for (int i = 0; i < switcher.heroes.Length; i++)
                {
                    if (switcher.heroes[i] != null)
                        switcher.heroes[i].gameObject.SetActive(i == 0);
                }
                _nardaTps = switcher.heroes[0];
            }
            if (_nardaTps == null) _nardaTps = FindAnyObjectByType<BlendYoungstarTPSController>();
            if (_nardaTps != null)
            {
                _nardaSkills = _nardaTps.nardaSkills != null ? _nardaTps.nardaSkills : _nardaTps.GetComponent<NardaSkillController>();
                _nardaAnim = _nardaTps.animator != null ? _nardaTps.animator : _nardaTps.GetComponentInChildren<Animator>(true);
                _nardaTps.SetCursorLock(false);
            }

            _cam = Camera.main;
            if (_cam == null) _cam = FindAnyObjectByType<Camera>();
            if (_cam == null || _nardaTps == null || _nardaSkills == null)
            {
                string err = $"[NardaSpotlightDirector] Missing refs: cam={_cam != null}, narda={_nardaTps != null}, skills={_nardaSkills != null}";
                Debug.LogError(err);
                File.WriteAllText(Path.Combine(OutputRootDir, "CAPTURE_ERROR.txt"), err);
                FinishCleanup(false);
                yield break;
            }

            QualitySettings.lodBias = 4.0f;
            QualitySettings.shadowDistance = 120f;

            foreach (var bot in FindObjectsByType<BlendTargetBot>(FindObjectsSortMode.None))
            {
                if (bot.botHeroId == YoungstarHeroId.C02_Jumong) _botJumong = bot;
                else if (bot.botHeroId == YoungstarHeroId.C04_Jopay) _botJopay = bot;
                else if (bot.botHeroId == YoungstarHeroId.C08_Karding) _botKarding = bot;
            }

            _rt = new RenderTexture(Width, Height, 24, RenderTextureFormat.ARGB32);
            _rt.antiAliasing = 4;
            _rt.Create();
            _tex = new Texture2D(Width, Height, TextureFormat.RGB24, false);

            // Warm up 6 frames for URP lighting / shaders / character rig settle
            for (int w = 0; w < 6; w++) yield return null;

            Vector3 midCourt  = GroundAt(new Vector3(0.0f, 0f, -5.0f));
            Vector3 breakerSt = _nardaTps.transform.position;
            Vector3 keeperPos = GroundAt(new Vector3(0.0f, 0f, -36.0f));
            Vector3 bridgeB   = GroundAt(new Vector3(26.8f, 0f, -19.8f));
            PlaytestSceneHUD hudRef = FindAnyObjectByType<PlaytestSceneHUD>();
            if (hudRef != null && hudRef.teleports != null)
            {
                foreach (var wp in hudRef.teleports)
                {
                    if (wp.label != null && wp.label.Contains("Breaker")) breakerSt = wp.position;
                    else if (wp.label != null && wp.label.Contains("Keeper")) keeperPos = wp.position;
                    else if (wp.label != null && wp.label.Contains("Liga")) midCourt = wp.position;
                    else if (wp.label != null && wp.label.Contains("Bridge B")) bridgeB = wp.position;
                }
            }
            // Compute TRUE map axes directly from live scene waypoints (NEVER guess +/-Z!)
            Vector3 mapNorth = keeperPos - breakerSt; mapNorth.y = 0f;
            if (mapNorth.sqrMagnitude < 1f) mapNorth = -Vector3.forward;
            mapNorth.Normalize();
            Vector3 mapEast = Vector3.Cross(Vector3.up, mapNorth).normalized;

            Debug.Log($"[NardaSpotlightDirector] Live BLEND Axes: mapNorth={mapNorth}, mapEast={mapEast}, mid={midCourt}, breaker={breakerSt}, bridgeB={bridgeB}");

            // Keep Shot 01 & Shot 07 if already captured cleanly; re-capture if missing!
            if (!Directory.Exists(Path.Combine(OutputRootDir, "shot01_hook_pato")) ||
                Directory.GetFiles(Path.Combine(OutputRootDir, "shot01_hook_pato"), "f_*.jpg").Length < 150)
            {
                yield return RecordShot01_HookPatoHero(midCourt);
            }
            yield return RecordShot02_SprintTirador(midCourt, mapNorth, mapEast);
            yield return RecordShot03_Skill1PikoBlink(breakerSt, mapNorth, mapEast);
            yield return RecordShot04_Skill2PitikBulag(bridgeB, mapNorth, mapEast);
            yield return RecordShot05And06_UltWallAndArenaDuel(midCourt, mapNorth, mapEast);
            if (!Directory.Exists(Path.Combine(OutputRootDir, "shot07_outro_hero")) ||
                Directory.GetFiles(Path.Combine(OutputRootDir, "shot07_outro_hero"), "f_*.jpg").Length < 120)
            {
                yield return RecordShot07_OutroHeroPoise(midCourt);
            }

            File.WriteAllText(doneFlag, $"OK {DateTime.Now:yyyy-MM-dd HH:mm:ss}\nShots=7\nFrames={_capturedFramesTotal}\nRes={Width}x{Height}@{Fps}fps\n");
            Debug.Log($"[NardaSpotlightDirector] ALL 7 REAL UNITY SHOTS CAPTURED ({_capturedFramesTotal} frames)!");
            FinishCleanup(true);
        }

        private Vector3 GroundAt(Vector3 p)
        {
            if (Physics.Raycast(new Vector3(p.x, p.y + 8f, p.z), Vector3.down, out RaycastHit hit, 20f, (1 << 8) | (1 << 10)))
                return hit.point + Vector3.up * 0.04f;
            return p;
        }

        private void ResetNardaClean(Vector3 pos, float yawDeg)
        {
            _nardaTps.SetAutomatedTestInput(false, Vector2.zero);
            _nardaSkills.CancelEquip(true);
            _nardaSkills.TestClearCooldowns();
            _nardaTps.TeleportTo(pos, yawDeg);
            if (_nardaAnim != null)
            {
                _nardaAnim.SetFloat("Speed", 0f);
                _nardaAnim.SetBool("IsGrounded", true);
                _nardaAnim.SetBool("IsCrouching", false);
                _nardaAnim.SetBool("IsSliding", false);
                _nardaAnim.SetBool("IsCharging", false);
                _nardaAnim.SetBool("IsAiming", false);
                _nardaAnim.CrossFadeInFixedTime("Idle", 0.02f, 0, 0f);
                if (_nardaAnim.layerCount > 1)
                {
                    _nardaAnim.SetLayerWeight(1, 0f);
                    _nardaAnim.CrossFadeInFixedTime("UpperEmpty", 0.02f, 1, 0f);
                }
            }
        }

        private void PlaceBotAt(BlendTargetBot bot, Vector3 pos, Vector3 lookAt)
        {
            if (bot == null) return;
            Vector3 g = GroundAt(pos);
            Vector3 d = lookAt - g; d.y = 0f;
            Quaternion rot = d.sqrMagnitude > 0.001f ? Quaternion.LookRotation(d.normalized, Vector3.up) : Quaternion.identity;
            bot.gameObject.SetActive(true);
            bot.ExitDuelLock(false);
            bot.transform.SetPositionAndRotation(g, rot);
        }

        private void SetCameraLookAt(Vector3 pos, Vector3 target, float fov, float dutchDeg = 0f, bool wallGuard = true)
        {
            if (wallGuard && Physics.Linecast(target, pos, out RaycastHit camHit, (1 << 8) | (1 << 10)))
                pos = Vector3.Lerp(target, camHit.point, 0.84f);
            _camOverrideActive = true;
            _camPos = pos;
            Vector3 dir = target - pos;
            if (dir.sqrMagnitude < 0.0001f) dir = Vector3.forward;
            _camRot = Quaternion.LookRotation(dir.normalized, Vector3.up) * Quaternion.Euler(0f, 0f, dutchDeg);
            _camFov = fov;
        }

        private IEnumerator CaptureFrame(string shotDir, int frameIdx)
        {
            // Advance one deterministic 30fps tick (works reliably even when Unity Editor is in the background!)
            yield return null;
            if (_cam == null || _rt == null || _tex == null) yield break;
            if (_camOverrideActive)
            {
                _cam.transform.SetPositionAndRotation(_camPos, _camRot);
                _cam.fieldOfView = _camFov;
            }
            var prevTarget = _cam.targetTexture;
            var prevActive = RenderTexture.active;
            _cam.targetTexture = _rt;
            _cam.Render();
            RenderTexture.active = _rt;
            _tex.ReadPixels(new Rect(0, 0, Width, Height), 0, 0, false);
            _tex.Apply(false, false);
            _cam.targetTexture = prevTarget;
            RenderTexture.active = prevActive;

            byte[] jpg = _tex.EncodeToJPG(94);
            File.WriteAllBytes(Path.Combine(shotDir, $"f_{frameIdx:D4}.jpg"), jpg);
            _capturedFramesTotal++;
        }

        private string PrepareShotDir(string name)
        {
            string dir = Path.Combine(OutputRootDir, name);
            if (Directory.Exists(dir)) Directory.Delete(dir, true);
            Directory.CreateDirectory(dir);
            return dir;
        }

        // SHOT 01: HOOK — Sunlit Hero Orbit of Narda's Piko Toss-and-Catch Juggle (6.0s = 180f)
        private IEnumerator RecordShot01_HookPatoHero(Vector3 midCourt)
        {
            _statusLine = "Shot 1/7: Hook — Sunlit Pato Toss-and-Catch Hero Orbit";
            string dir = PrepareShotDir("shot01_hook_pato");
            float yaw = 148f;
            ResetNardaClean(midCourt, yaw);
            if (_botJopay != null) _botJopay.transform.position = midCourt + new Vector3(14f, 0f, 14f);
            for (int w = 0; w < 4; w++) yield return null;

            _nardaSkills.TriggerSkillSlot(1);
            Vector3 root = _nardaTps.transform.position;
            Vector3 fwd  = _nardaTps.transform.forward;
            Vector3 rgt  = _nardaTps.transform.right;

            int total = 180;
            for (int f = 0; f < total; f++)
            {
                float u = f / (float)(total - 1);
                float sm = u * u * (3f - 2f * u);
                float ang = Mathf.Lerp(-26f, +16f, sm) * Mathf.Deg2Rad;
                float dist = Mathf.Lerp(1.52f, 2.05f, sm);
                Vector3 camDir = (fwd * Mathf.Cos(ang) + rgt * Mathf.Sin(ang)).normalized;
                Vector3 cPos = root + camDir * dist + Vector3.up * Mathf.Lerp(0.62f, 0.86f, sm);
                Vector3 cTgt = root + Vector3.up * Mathf.Lerp(0.84f, 0.72f, sm) + rgt * Mathf.Lerp(0.06f, 0.0f, sm);
                SetCameraLookAt(cPos, cTgt, Mathf.Lerp(32f, 36f, sm));
                yield return CaptureFrame(dir, f);
            }
            _nardaSkills.CancelEquip(true);
            Debug.Log("[NardaSpotlightDirector] Shot 01 complete (180f)");
        }

        // SHOT 02: SKIRMISH — Wide-Open Liga '94 Basketball Court Sprint + Tirador Slingshot Double-Hit (6.0s = 180f)
        private IEnumerator RecordShot02_SprintTirador(Vector3 midCourt, Vector3 mapNorth, Vector3 mapEast)
        {
            _statusLine = "Shot 2/7: Wide-Open Liga '94 Court Sprint & Tirador Slingshot Skirmish";
            string dir = PrepareShotDir("shot02_sprint_tirador");
            // Open East-West diagonal straight across Liga '94 Court — ZERO walls or pillars in path!
            Vector3 startPos = GroundAt(midCourt - mapEast * 5.2f + mapNorth * 0.8f);
            Vector3 botPos   = GroundAt(midCourt + mapEast * 6.0f + mapNorth * 1.4f);
            Vector3 runDir   = (botPos - startPos); runDir.y = 0f; runDir.Normalize();
            Vector3 rgtAxis  = Vector3.Cross(Vector3.up, runDir).normalized;
            float yaw = Quaternion.LookRotation(runDir, Vector3.up).eulerAngles.y;

            ResetNardaClean(startPos, yaw);
            PlaceBotAt(_botJopay, botPos, startPos);
            SetCameraLookAt(startPos - runDir * 2.0f + Vector3.up * 1.1f, botPos + Vector3.up * 0.7f, 46f);
            for (int w = 0; w < 4; w++) yield return null;

            int total = 180;
            for (int f = 0; f < total; f++)
            {
                float t = f / (float)Fps;
                Vector3 curPos = _nardaTps.transform.position;

                if (t < 2.2f)
                {
                    _nardaTps.SetAutomatedTestInput(true, new Vector2(0f, 1f), sprint: true, aim: false, fire: false);
                    float k = t / 2.2f;
                    float sk = k * k * (3f - 2f * k);
                    // Stay on the open sunny South-East court side (-rgtAxis / +rgtAxis checked by wallGuard!)
                    Vector3 offset = Vector3.Lerp(rgtAxis * 2.15f + runDir * 0.85f + Vector3.up * 0.82f,
                                                  -runDir * 1.95f + rgtAxis * 0.65f + Vector3.up * 1.05f, sk);
                    SetCameraLookAt(curPos + offset, curPos + Vector3.up * 0.72f + runDir * 1.5f, Mathf.Lerp(42f, 46f, sk));
                }
                else
                {
                    bool fire1 = (f >= 74 && f < 98);
                    bool fire2 = (f >= 118 && f < 142);
                    _nardaTps.SetAutomatedTestInput(true, Vector2.zero, sprint: false, aim: true, fire: (fire1 || fire2));
                    Vector3 cPos = curPos - runDir * 1.75f + rgtAxis * 0.56f + Vector3.up * 1.02f;
                    Vector3 cTgt = botPos + Vector3.up * 0.68f;
                    SetCameraLookAt(cPos, cTgt, 44f);
                }
                yield return CaptureFrame(dir, f);
            }
            _nardaTps.SetAutomatedTestInput(false, Vector2.zero);
            Debug.Log("[NardaSpotlightDirector] Shot 02 complete (180f)");
        }

        // SHOT 03: SKILL 1 [Z] PIKO BLINK — Open Breaker Street Facing TRUE North (Jeepney Vista) -> Throw -> Chalk Grid -> Voronoi Blink (10.5s = 315f)
        private IEnumerator RecordShot03_Skill1PikoBlink(Vector3 breakerSt, Vector3 mapNorth, Vector3 mapEast)
        {
            _statusLine = "Shot 3/7: Skill 1 [Z] Piko Blink — Stone Toss, Chalk Grid & Spatial Tear";
            string dir = PrepareShotDir("shot03_skill1_piko");
            // TRUE mapNorth faces straight down sunlit Breaker Street toward Mid Jeepney & Bilyaran!
            Vector3 startPos = GroundAt(breakerSt + mapNorth * 2.5f);
            Vector3 botPos   = GroundAt(breakerSt + mapNorth * 13.5f + mapEast * 0.6f);
            Vector3 fwd      = (botPos - startPos); fwd.y = 0f; fwd.Normalize();
            Vector3 rgt      = Vector3.Cross(Vector3.up, fwd).normalized;
            float yaw = Quaternion.LookRotation(fwd, Vector3.up).eulerAngles.y;

            ResetNardaClean(startPos, yaw);
            PlaceBotAt(_botJumong, botPos, startPos);
            SetCameraLookAt(startPos - fwd * 2.0f + Vector3.up * 1.2f, botPos + Vector3.up * 0.6f, 46f);
            for (int w = 0; w < 4; w++) yield return null;

            _nardaSkills.TriggerSkillSlot(1);

            int total = 315;
            for (int f = 0; f < total; f++)
            {
                Vector3 nPos = _nardaTps.transform.position;

                if (f < 84)
                {
                    float u = f / 84f;
                    Vector3 cPos = nPos - fwd * Mathf.Lerp(1.65f, 1.98f, u) + rgt * Mathf.Lerp(0.76f, 0.56f, u) + Vector3.up * Mathf.Lerp(1.02f, 1.18f, u);
                    Vector3 cTgt = nPos + Vector3.up * 0.80f + fwd * Mathf.Lerp(0.5f, 6.5f, u);
                    SetCameraLookAt(cPos, cTgt, Mathf.Lerp(40f, 46f, u));
                }
                else if (f == 84)
                {
                    // Aim dead straight down sunlit Breaker Street past Jumong so Piko Chalk Grid lands cleanly in frame!
                    SetCameraLookAt(nPos - fwd * 1.98f + rgt * 0.56f + Vector3.up * 1.18f, botPos + Vector3.up * 0.45f, 46f);
                    _cam.transform.SetPositionAndRotation(_camPos, _camRot);
                    _nardaSkills.FireEquippedSkillPrimary();
                }
                else if (f < 204)
                {
                    float u = (f - 84f) / 120f;
                    float sm = u * u * (3f - 2f * u);
                    Vector3 cPos = Vector3.Lerp(
                        startPos - fwd * 1.98f + rgt * 0.56f + Vector3.up * 1.22f,
                        startPos + fwd * 8.2f + rgt * 2.65f + Vector3.up * 2.45f, sm);
                    Vector3 cTgt = Vector3.Lerp(startPos + fwd * 5.0f + Vector3.up * 0.55f,
                        startPos + fwd * 13.0f + Vector3.up * 0.25f, sm);
                    SetCameraLookAt(cPos, cTgt, Mathf.Lerp(46f, 42f, sm));
                }
                else if (f == 204)
                {
                    _nardaSkills.TriggerSkillSlot(1); // Voronoi Spatial-Tear Blink onto the Piko chalk grid!
                }
                else
                {
                    float u = (f - 204f) / (float)(total - 204);
                    float sm = u * u * (3f - 2f * u);
                    Vector3 anchorFocus = _nardaTps.transform.position;
                    Vector3 cPos = Vector3.Lerp(
                        startPos + fwd * 8.2f + rgt * 2.65f + Vector3.up * 2.45f,
                        anchorFocus - fwd * 2.35f + rgt * 1.15f + Vector3.up * 1.15f, sm);
                    Vector3 cTgt = Vector3.Lerp(startPos + fwd * 13.0f + Vector3.up * 0.45f,
                        anchorFocus + Vector3.up * 0.72f, sm);
                    SetCameraLookAt(cPos, cTgt, Mathf.Lerp(42f, 41f, sm));
                }
                yield return CaptureFrame(dir, f);
            }
            Debug.Log("[NardaSpotlightDirector] Shot 03 complete (315f)");
        }

        // SHOT 04: SKILL 2 [C] PITIK BULAG — Sunlit Bridge B Plaza '94 Open Apron (Fountain in Background, ZERO pillar blocking!) (10.5s = 315f)
        private IEnumerator RecordShot04_Skill2PitikBulag(Vector3 bridgeB, Vector3 mapNorth, Vector3 mapEast)
        {
            _statusLine = "Shot 4/7: Skill 2 [C] Pitik-Bulag — 4-Layer Starburst, Curved Flick & Blind";
            string dir = PrepareShotDir("shot04_skill2_pitik");
            // Open sunlit South-West plaza apron of Bridge B with Fountain gleaming cleanly to the left background!
            Vector3 startPos = GroundAt(bridgeB - mapNorth * 5.8f - mapEast * 3.8f);
            Vector3 botPos   = GroundAt(bridgeB - mapNorth * 5.2f + mapEast * 4.5f);
            Vector3 fwd      = (botPos - startPos); fwd.y = 0f; fwd.Normalize();
            Vector3 rgt      = Vector3.Cross(Vector3.up, fwd).normalized;
            float yaw = Quaternion.LookRotation(fwd, Vector3.up).eulerAngles.y;

            ResetNardaClean(startPos, yaw);
            PlaceBotAt(_botKarding, botPos, startPos);
            for (int w = 0; w < 4; w++) yield return null;

            _nardaSkills.TriggerSkillSlot(2);

            int total = 315;
            for (int f = 0; f < total; f++)
            {
                Vector3 nPos = _nardaTps.transform.position;

                if (f < 108)
                {
                    // Front-right 3/4 portrait showcasing Narda's joyful face & brand-new 4-Layer Chalk Starburst + Snap Halo!
                    float u = f / 108f;
                    float sm = u * u * (3f - 2f * u);
                    float ang = Mathf.Lerp(26f, -14f, sm) * Mathf.Deg2Rad;
                    Vector3 cDir = (fwd * Mathf.Cos(ang) + rgt * Mathf.Sin(ang)).normalized;
                    Vector3 cPos = nPos + cDir * Mathf.Lerp(1.38f, 1.56f, sm) + Vector3.up * Mathf.Lerp(0.84f, 0.92f, sm);
                    Vector3 cTgt = nPos + Vector3.up * 0.80f + rgt * 0.10f;
                    SetCameraLookAt(cPos, cTgt, 35f);
                }
                else if (f < 150)
                {
                    float u = (f - 108f) / 42f;
                    float sm = u * u * (3f - 2f * u);
                    Vector3 cPos = Vector3.Lerp(
                        nPos + (fwd * 0.97f - rgt * 0.24f) * 1.56f + Vector3.up * 0.92f,
                        nPos - fwd * 1.85f + rgt * 0.72f + Vector3.up * 1.15f, sm);
                    Vector3 cTgt = Vector3.Lerp(nPos + Vector3.up * 0.80f, botPos + Vector3.up * 0.72f, sm);
                    SetCameraLookAt(cPos, cTgt, Mathf.Lerp(35f, 46f, sm));
                }
                else if (f == 150)
                {
                    // Aim straight toward Karding so the curving solar flash arcs around and detonates RIGHT in Karding's face!
                    SetCameraLookAt(nPos - fwd * 1.85f + rgt * 0.72f + Vector3.up * 1.15f, botPos + Vector3.up * 0.72f, 46f);
                    _cam.transform.SetPositionAndRotation(_camPos, _camRot);
                    _nardaSkills.FireEquippedSkillPrimary();
                }
                else
                {
                    float u = (f - 150f) / (float)(total - 150);
                    float sm = u * u * (3f - 2f * u);
                    Vector3 cPos = Vector3.Lerp(
                        nPos - fwd * 1.85f + rgt * 0.72f + Vector3.up * 1.15f,
                        botPos - fwd * 2.55f + rgt * 1.45f + Vector3.up * 1.18f, Mathf.Min(1f, sm * 1.35f));
                    Vector3 cTgt = Vector3.Lerp(Vector3.Lerp(nPos, botPos, 0.5f) + Vector3.up * 0.82f,
                        botPos + Vector3.up * 0.72f, sm);
                    SetCameraLookAt(cPos, cTgt, Mathf.Lerp(46f, 39f, sm));
                }
                yield return CaptureFrame(dir, f);
            }
            Debug.Log("[NardaSpotlightDirector] Shot 04 complete (315f)");
        }

        // SHOT 05 + 06: ULTIMATE [X] BATO-BATO PIK — Wide-Open Liga '94 Court Orbit Poke + Chalk Bubble Mist Wall -> Sunset Cloud Arena 1v1 KO!
        private IEnumerator RecordShot05And06_UltWallAndArenaDuel(Vector3 midCourt, Vector3 mapNorth, Vector3 mapEast)
        {
            _statusLine = "Shot 5/7: Ultimate [X] Bato-Bato Pik — Orbit Poke & Chalk Bubble Mist Wall";
            string dir5 = PrepareShotDir("shot05_ult_bubble_wall");
            string dir6 = PrepareShotDir("shot06_ult_sunset_duel");

            // 100% wide-open sunlit Liga '94 basketball court East-West (12.8m clear air -> GUARANTEED HIT ON JUMONG!)
            Vector3 startPos = GroundAt(midCourt - mapEast * 5.8f + mapNorth * 1.2f);
            Vector3 botPos   = GroundAt(midCourt + mapEast * 7.0f + mapNorth * 1.2f);
            Vector3 fwd      = (botPos - startPos); fwd.y = 0f; fwd.Normalize();
            Vector3 rgt      = Vector3.Cross(Vector3.up, fwd).normalized;
            float yaw = Quaternion.LookRotation(fwd, Vector3.up).eulerAngles.y;

            ResetNardaClean(startPos, yaw);
            // Move other bots away so Jumong is the crisp clean 1v1 rival!
            if (_botJopay != null) _botJopay.transform.position = midCourt + mapNorth * 18f;
            PlaceBotAt(_botJumong, botPos, startPos);
            _nardaSkills.TestSetDuelOptions(heroCam: true, DuelCpuMode.ForceNardaWin);
            for (int w = 0; w < 4; w++) yield return null;

            // Align camera forward along fwd BEFORE equipping so the Iso chalk corridor snaps right onto Jumong!
            SetCameraLookAt(startPos - fwd * 2.0f + Vector3.up * 1.2f, botPos + Vector3.up * 0.7f, 46f);
            _cam.transform.SetPositionAndRotation(_camPos, _camRot);
            _nardaSkills.TriggerSkillSlot(3);

            int f5 = 0;
            int f6 = 0;
            bool waveLaunched = false;
            bool inArena = false;
            bool choicePicked = false;

            for (int step = 0; step < 580; step++)
            {
                Vector3 nPos = _nardaTps.transform.position;

                if (!inArena)
                {
                    if (f5 < 88)
                    {
                        // Hero close-up on Narda's Left-Palm Orbit Poke & Spin of Option D Chalk RPS -> pulls back showing street-chalk corridor!
                        float u = f5 / 88f;
                        float sm = u * u * (3f - 2f * u);
                        Vector3 cPos = Vector3.Lerp(
                            nPos + fwd * 1.52f - rgt * 0.44f + Vector3.up * 0.90f,
                            nPos - fwd * 2.55f - rgt * 0.95f + Vector3.up * 1.58f, sm);
                        Vector3 cTgt = Vector3.Lerp(nPos + Vector3.up * 0.80f - rgt * 0.14f,
                            botPos + Vector3.up * 0.70f, sm);
                        SetCameraLookAt(cPos, cTgt, Mathf.Lerp(36f, 48f, sm));
                    }
                    else
                    {
                        if (!waveLaunched)
                        {
                            // Lock camera forward EXACTLY along fwd -> botPos so FindBotInIsoCorridor is 100% guaranteed to catch Jumong!
                            Vector3 castCamPos = startPos - fwd * 2.60f + Vector3.up * 1.55f;
                            SetCameraLookAt(castCamPos, botPos + Vector3.up * 0.70f, 48f, wallGuard: false);
                            _cam.transform.SetPositionAndRotation(_camPos, _camRot);
                            _nardaSkills.FireEquippedSkillPrimary();
                            waveLaunched = true;
                        }
                        // Sweeping dramatic side-3/4 ride beside the surging Option C Chalk Bubble Mist Cloud Wall!
                        float k = Mathf.Clamp01((f5 - 88f) / 22f);
                        Vector3 cPos = Vector3.Lerp(
                            startPos - fwd * 2.60f - rgt * 0.95f + Vector3.up * 1.58f,
                            startPos + fwd * 5.8f + rgt * 4.4f + Vector3.up * 2.15f, k);
                        Vector3 cTgt = Vector3.Lerp(startPos + fwd * 4.2f + Vector3.up * 1.15f,
                            botPos + Vector3.up * 1.05f, k);
                        SetCameraLookAt(cPos, cTgt, 50f);
                    }

                    if (_nardaSkills.IsDuelActive)
                    {
                        inArena = true;
                        _camOverrideActive = false;
                        _statusLine = "Shot 6/7: Sunset Chalk Cloud Amphitheater — 1v1 RPS Clash & KO!";
                        Debug.Log($"[NardaSpotlightDirector] Shot 05 complete ({f5}f) — ENTERED SUNSET CLOUD ARENA!");
                    }
                    else
                    {
                        yield return CaptureFrame(dir5, f5++);
                        if (f5 > 180) break;
                        continue;
                    }
                }

                if (!choicePicked && _nardaSkills.CurrentDuelPhaseName == "Choosing")
                {
                    _nardaSkills.TestSelectRps(RpsChoice.Rock);
                    choicePicked = true;
                }
                yield return CaptureFrame(dir6, f6++);

                if (!_nardaSkills.IsDuelActive && f6 > 45) break;
                if (f6 >= 325) break;
            }
            Debug.Log($"[NardaSpotlightDirector] Shot 06 complete ({f6}f)");
        }

        // SHOT 07: OUTRO HERO POISE — Sunlit Barangay Triumph Orbit for End Card (5.0s = 150f)
        private IEnumerator RecordShot07_OutroHeroPoise(Vector3 midCourt)
        {
            _statusLine = "Shot 7/7: Outro Hero Poise — Sunlit Barangay End Card";
            string dir = PrepareShotDir("shot07_outro_hero");
            float yaw = 160f;
            ResetNardaClean(midCourt, yaw);
            for (int w = 0; w < 4; w++) yield return null;

            _nardaSkills.TriggerSkillSlot(2);
            Vector3 root = _nardaTps.transform.position;
            Vector3 fwd  = _nardaTps.transform.forward;
            Vector3 rgt  = _nardaTps.transform.right;

            int total = 150;
            for (int f = 0; f < total; f++)
            {
                float u = f / (float)(total - 1);
                float sm = u * u * (3f - 2f * u);
                float ang = Mathf.Lerp(-12f, +10f, sm) * Mathf.Deg2Rad;
                Vector3 cDir = (fwd * Mathf.Cos(ang) + rgt * Mathf.Sin(ang)).normalized;
                Vector3 cPos = root + cDir * Mathf.Lerp(1.85f, 2.05f, sm) + Vector3.up * 0.86f;
                Vector3 cTgt = root + Vector3.up * 0.74f - rgt * 0.42f;
                SetCameraLookAt(cPos, cTgt, 36f);
                yield return CaptureFrame(dir, f);
            }
            _nardaSkills.CancelEquip(true);
            Debug.Log("[NardaSpotlightDirector] Shot 07 complete (150f)");
        }

        private void RestoreState()
        {
            if (_nardaTps != null) _nardaTps.SetAutomatedTestInput(false, Vector2.zero);
            _camOverrideActive = false;
            Time.captureFramerate = _savedCaptureFps;
            AudioListener.volume = _savedAudioVol;
            Application.runInBackground = _savedRunInBg;
            if (_rt != null) { _rt.Release(); Destroy(_rt); _rt = null; }
            if (_tex != null) { Destroy(_tex); _tex = null; }
            foreach (var hud in FindObjectsByType<PlaytestSceneHUD>(FindObjectsSortMode.None)) hud.enabled = true;
            foreach (var mm in FindObjectsByType<KalyeahValorantMinimap>(FindObjectsSortMode.None)) mm.enabled = true;
            IsRecording = false;
        }

        private void FinishCleanup(bool success)
        {
            RestoreState();
            CaptureFinished = success;
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#endif
        }
    }
}
