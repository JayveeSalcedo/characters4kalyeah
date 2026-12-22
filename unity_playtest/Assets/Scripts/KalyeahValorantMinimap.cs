using System.Collections.Generic;
using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Kalyeah.Playtest
{
    /// <summary>
    /// Authentic Riot Valorant Frameless Tactical Minimap & Tap-to-Expand Megamap (copied from KALYEAH_Playtest_Unity).
    /// Auto-aligns Blender->Unity axis signs from live ANC_Bridge_A_Palengke anchor so blips & vision cone match 1:1!
    /// </summary>
    public class KalyeahValorantMinimap : MonoBehaviour
    {
        public BlendYoungstarTPSController playerController;

        [Header("Map Config (Defaults = BLEND; Auto-Configured for BRANCH)")]
        public string mapTitle = "BLEND // 1990s PHILIPPINE BARANGAY (PIXAR x OW)";
        public string minimapResourcePath = "Minimaps/T_Minimap_BLEND_Valorant";
        public float worldHalfExtent = 50.0f;
        public bool useBranchCallouts = false;
        public float overrideSignX = 0f;
        public float overrideSignZ = 0f;

        public bool IsMegamapOpen { get; private set; }
        public Rect MinimapScreenRectTopDown { get; private set; }

        private struct CalloutEntry
        {
            public string label;
            public float u;
            public float v;
        }

        private const float B_CENTER_X = 0.0f;
        private const float B_CENTER_Y = 0.0f;
        private float HalfExtent => Mathf.Max(10f, worldHalfExtent);
        private float WorldSpan => HalfExtent * 2.0f;

        private float _mapSignX = -1f;
        private float _mapSignZ = -1f;

        private Texture2D _mapTex;
        private Texture2D _visionConeTex;
        private Texture2D _ringTex;
        private Texture2D _filledCircleTex;
        private Texture2D _chevronTex;
        private Texture2D _whiteTex;
        private PlaytestSceneHUD _cachedHud;

        private readonly List<CalloutEntry> _callouts = new List<CalloutEntry>(10);
        private GUIStyle _calloutStyle;
        private GUIStyle _headerStyle;
        private GUIStyle _pillStyle;
        private GUIStyle _pillOnStyle;
        private float _lastScale = -1f;

        private void Start()
        {
            if (playerController == null) playerController = FindFirstObjectByType<BlendYoungstarTPSController>();
            _cachedHud = FindFirstObjectByType<PlaytestSceneHUD>();
            string resPath = string.IsNullOrEmpty(minimapResourcePath) ? "Minimaps/T_Minimap_BLEND_Valorant" : minimapResourcePath;
            _mapTex = Resources.Load<Texture2D>(resPath);
            if (_mapTex == null) _mapTex = Resources.Load<Texture2D>("Minimaps/T_Minimap_BLEND_Valorant");

            AutoCalibrateAxisSigns();
            SetupCallouts();
            BuildProceduralOverlayTextures();
        }

        private void AutoCalibrateAxisSigns()
        {
            if (Mathf.Abs(overrideSignX) > 0.5f && Mathf.Abs(overrideSignZ) > 0.5f)
            {
                _mapSignX = Mathf.Sign(overrideSignX);
                _mapSignZ = Mathf.Sign(overrideSignZ);
                return;
            }

            // Blender ANC_Bridge_A_Palengke = (-26.2, +19.8, 0.0)
            // Find it in the live scene to determine exact FBX axis signs with 100% certainty!
            var bridgeA = GameObject.Find("ANC_Bridge_A_Palengke");
            if (bridgeA != null)
            {
                Vector3 p = bridgeA.transform.position;
                _mapSignX = p.x < 0f ? 1f : -1f;
                _mapSignZ = p.z > 0f ? 1f : -1f;
            }
            else if (useBranchCallouts)
            {
                _mapSignX = 1f;
                _mapSignZ = 1f;
            }
            else
            {
                _mapSignX = -1f;
                _mapSignZ = -1f;
            }
        }

        private void SetupCallouts()
        {
            _callouts.Clear();
            void AddB(string lbl, float bx, float by)
            {
                float u = (bx - (B_CENTER_X - HalfExtent)) / WorldSpan;
                float v = ((B_CENTER_Y + HalfExtent) - by) / WorldSpan;
                _callouts.Add(new CalloutEntry { label = lbl, u = u, v = v });
            }
            if (useBranchCallouts)
            {
                AddB("BREAKER SPAWN",       0.0f, -32.0f);
                AddB("SANGANG-DAAN",       -1.0f, -20.2f);
                AddB("CALLE ESCOLTA",     -25.1f,  -4.2f);
                AddB("BRIDGE A · PLAZA",  -22.1f,  16.2f);
                AddB("A AZOTEA",          -12.2f,  16.1f);
                AddB("IMPRENTA",          -15.7f,   3.1f);
                AddB("MID ARCADE",         -0.9f,   6.4f);
                AddB("MID FOOTBRIDGE",      0.0f,  14.9f);
                AddB("KARINDERYA",         10.9f,  -3.8f);
                AddB("B AVENIDA",          22.7f,  -4.2f);
                AddB("BRIDGE B · CARRIEDO",22.1f,  15.2f);
                AddB("B UNDERPASS",        34.4f,  16.0f);
                AddB("KEEPER SPAWN",        4.0f,  33.0f);
                return;
            }
            AddB("BREAKER SPAWN",  0.0f, -36.5f);
            AddB("KEEPER SPAWN",   0.0f,  37.5f);
            AddB("BRIDGE A · PALENGKE", -26.2f, 28.5f);
            AddB("BRIDGE B · PLAZA '94", 26.8f, 28.5f);
            AddB("ESTERO CANAL",  -12.5f,  4.0f);
            AddB("LIGA '94 COURT",  0.0f,  7.0f);
            AddB("BILYARAN MID",    2.0f, -5.0f);
            AddB("SUBD GATE",      31.0f, -13.5f);
            AddB("PANADERIA",     -24.0f, -15.5f);
        }

        private void Update()
        {
#if ENABLE_INPUT_SYSTEM
            var kb = Keyboard.current;
            if (kb != null && kb.tabKey.wasPressedThisFrame)
                IsMegamapOpen = !IsMegamapOpen;
#elif ENABLE_LEGACY_INPUT_MANAGER
            if (Input.GetKeyDown(KeyCode.Tab))
                IsMegamapOpen = !IsMegamapOpen;
#endif
        }

        public bool ContainsScreenPointBottomUp(Vector2 screenPosBottomUp)
        {
            if (IsMegamapOpen) return true;
            Vector2 topDown = new Vector2(screenPosBottomUp.x, Screen.height - screenPosBottomUp.y);
            return MinimapScreenRectTopDown.Contains(topDown);
        }

        private Vector2 WorldToMapUV(Vector3 worldPos)
        {
            float bx = worldPos.x * _mapSignX;
            float by = worldPos.z * _mapSignZ;
            float u = (bx - (B_CENTER_X - HalfExtent)) / WorldSpan;
            float v = ((B_CENTER_Y + HalfExtent) - by) / WorldSpan;
            return new Vector2(u, v);
        }

        private float WorldYawToScreenDeg(float camYawDeg)
        {
            // Project camera forward vector onto minimap UV space so rotation is ALWAYS mathematically exact!
            Vector3 fwd = Quaternion.Euler(0f, camYawDeg, 0f) * Vector3.forward;
            float du = (fwd.x * _mapSignX);
            float dv = -(fwd.z * _mapSignZ); // top of minimap = -v
            // Straight UP on screen is (du=0, dv=-1) -> angle 0 deg, clockwise positive!
            return Mathf.Atan2(du, -dv) * Mathf.Rad2Deg;
        }

        private void BuildProceduralOverlayTextures()
        {
            _whiteTex = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            _whiteTex.SetPixels(new[] { Color.white, Color.white, Color.white, Color.white });
            _whiteTex.Apply();

            int cs = 128;
            _visionConeTex = new Texture2D(cs, cs, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
            float half = cs * 0.5f;
            for (int y = 0; y < cs; y++)
            {
                for (int x = 0; x < cs; x++)
                {
                    float dx = (x - half) / half;
                    float dy = (y - half) / half;
                    float dist = Mathf.Sqrt(dx * dx + dy * dy);
                    float angDeg = Mathf.Atan2(dx, dy) * Mathf.Rad2Deg;
                    float a = 0f;
                    if (dist >= 0.05f && dist <= 1.0f && Mathf.Abs(angDeg) <= 40f)
                        a = Mathf.Pow(1f - dist, 1.15f) * Mathf.Clamp01((40f - Mathf.Abs(angDeg)) / 6f) * 0.48f;
                    _visionConeTex.SetPixel(x, y, new Color(0.76f, 0.98f, 1.0f, a));
                }
            }
            _visionConeTex.Apply();

            int rs = 128;
            _ringTex = new Texture2D(rs, rs, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
            float rh = rs * 0.5f;
            for (int y = 0; y < rs; y++)
                for (int x = 0; x < rs; x++)
                {
                    float d = Vector2.Distance(new Vector2(x, y), new Vector2(rh, rh)) / rh;
                    _ringTex.SetPixel(x, y, new Color(1f, 1f, 1f, Mathf.Clamp01(1f - Mathf.Abs(d - 0.94f) / 0.045f)));
                }
            _ringTex.Apply();

            int ds = 64;
            _filledCircleTex = new Texture2D(ds, ds, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
            float dh = ds * 0.5f;
            for (int y = 0; y < ds; y++)
                for (int x = 0; x < ds; x++)
                {
                    float d = Vector2.Distance(new Vector2(x, y), new Vector2(dh, dh)) / dh;
                    _filledCircleTex.SetPixel(x, y, new Color(1f, 1f, 1f, Mathf.Clamp01((0.94f - d) * 14f)));
                }
            _filledCircleTex.Apply();

            int ps = 64;
            _chevronTex = new Texture2D(ps, ps, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
            float ph = ps * 0.5f;
            for (int y = 0; y < ps; y++)
                for (int x = 0; x < ps; x++)
                {
                    float rx = (x - ph) / ph;
                    float ry = (y - ph) / ph;
                    float lat = Mathf.Abs(rx);
                    bool outer = ry <= 0.86f && ry >= -0.62f && lat <= (0.86f - ry) * 0.52f && (ry >= -0.24f || lat >= (-ry - 0.24f) * 0.90f);
                    bool inner = ry <= 0.68f && ry >= -0.45f && lat <= (0.68f - ry) * 0.45f && (ry >= -0.14f || lat >= (-ry - 0.14f) * 0.90f);
                    if (inner) _chevronTex.SetPixel(x, y, new Color(1.0f, 0.99f, 0.95f, 1f));
                    else if (outer) _chevronTex.SetPixel(x, y, new Color(0.14f, 0.94f, 0.88f, 1f));
                    else _chevronTex.SetPixel(x, y, Color.clear);
                }
            _chevronTex.Apply();
        }

        private void EnsureStyles(float uiScale)
        {
            if (Mathf.Abs(uiScale - _lastScale) < 0.02f && _calloutStyle != null) return;
            _lastScale = uiScale;

            _calloutStyle = new GUIStyle(GUI.skin.label)
            {
                fontSize = Mathf.RoundToInt(11f * uiScale),
                fontStyle = FontStyle.Bold,
                alignment = TextAnchor.MiddleCenter
            };
            _calloutStyle.normal.textColor = new Color(0.92f, 0.97f, 1.0f, 0.96f);

            _headerStyle = new GUIStyle(GUI.skin.label)
            {
                fontSize = Mathf.RoundToInt(14f * uiScale),
                fontStyle = FontStyle.Bold,
                alignment = TextAnchor.MiddleLeft
            };
            _headerStyle.normal.textColor = new Color(1.0f, 0.88f, 0.46f, 1f);

            _pillStyle = new GUIStyle(GUI.skin.button)
            {
                fontSize = Mathf.RoundToInt(12f * uiScale),
                fontStyle = FontStyle.Bold,
                alignment = TextAnchor.MiddleCenter
            };
            _pillStyle.normal.textColor = Color.white;

            _pillOnStyle = new GUIStyle(_pillStyle);
            _pillOnStyle.normal.textColor = new Color(0.32f, 0.98f, 0.92f, 1f);
        }

        private void OnGUI()
        {
            if (_mapTex == null) return;
            if (KalyeahMatchManager.ShouldHideGameplayHud) return;
            if (MobileTouchControls.IsHudHiddenForRecording && !IsMegamapOpen) return;
            if (_cachedHud != null && _cachedHud.IsSettingsDrawerOpen) return;
            if (playerController != null && playerController.nardaSkills != null && playerController.nardaSkills.IsDuelActive) return;

            Rect safe = Screen.safeArea;
            float uiScale = Mathf.Clamp(safe.height / 720f, 0.85f, 1.85f);
            EnsureStyles(uiScale);

            bool mobileMode = playerController != null && playerController.IsMobileMode();
            float leftX = safe.xMin + 10f * uiScale;
            float topY = (Screen.height - safe.yMax) + (mobileMode ? 44f : 72f) * uiScale;

            float mapSz = Mathf.Clamp(safe.height * (mobileMode ? 0.295f : 0.265f), 148f, 260f);
            MinimapScreenRectTopDown = new Rect(leftX, topY, mapSz, mapSz);

            GUI.depth = -5;
            if (!IsMegamapOpen)
            {
                DrawMinimapViewport(MinimapScreenRectTopDown, false, uiScale);
                if (GUI.Button(MinimapScreenRectTopDown, GUIContent.none, GUIStyle.none))
                    IsMegamapOpen = true;

                Rect cueR = new Rect(MinimapScreenRectTopDown.xMax - 46f * uiScale, MinimapScreenRectTopDown.yMax - 18f * uiScale, 44f * uiScale, 16f * uiScale);
                GUI.color = new Color(0.05f, 0.09f, 0.14f, 0.58f);
                GUI.DrawTexture(cueR, _whiteTex);
                GUI.color = new Color(0.88f, 0.95f, 1.0f, 0.85f);
                GUI.Label(cueR, mobileMode ? "MAP +" : "TAB", _calloutStyle);
                GUI.color = Color.white;
            }
            else
            {
                DrawMegamapOverlay(safe, uiScale);
            }
        }

        private void DrawMegamapOverlay(Rect safe, float uiScale)
        {
            GUI.depth = -25;
            GUI.color = new Color(0.03f, 0.06f, 0.10f, 0.84f);
            GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), _whiteTex);
            GUI.color = Color.white;

            float topY = (Screen.height - safe.yMax) + 14f * uiScale;
            float leftX = safe.xMin + 18f * uiScale;
            float rightX = safe.xMax - 18f * uiScale;

            GUI.Label(new Rect(leftX, topY, 560f * uiScale, 28f * uiScale), $"{mapTitle}  //  TACTICAL MEGAMAP", _headerStyle);

            var cfg = KalyeahGraphicsSettingsManager.Instance;
            float bw = 96f * uiScale;
            float bh = 32f * uiScale;
            if (GUI.Button(new Rect(rightX - bw, topY, bw, bh), "✕ CLOSE", _pillStyle))
            {
                IsMegamapOpen = false;
                return;
            }
            if (cfg != null)
            {
                if (GUI.Button(new Rect(rightX - bw * 2.12f, topY, bw * 1.05f, bh), cfg.MinimapRotate ? "ROTATE" : "FIXED", cfg.MinimapRotate ? _pillOnStyle : _pillStyle))
                    cfg.ToggleMinimapRotate();
                if (GUI.Button(new Rect(rightX - bw * 3.24f, topY, bw * 1.05f, bh), cfg.MinimapVisionCones ? "CONES ON" : "CONES OFF", cfg.MinimapVisionCones ? _pillOnStyle : _pillStyle))
                    cfg.ToggleMinimapVisionCones();
            }

            float megaSz = Mathf.Min(safe.height * 0.78f, safe.width * 0.62f);
            Rect megaRect = new Rect(Screen.width * 0.5f - megaSz * 0.5f, Screen.height * 0.5f - megaSz * 0.5f + 10f * uiScale, megaSz, megaSz);
            DrawMinimapViewport(megaRect, true, uiScale);

            Rect legR = new Rect(0, megaRect.yMax + 6f * uiScale, Screen.width, 22f * uiScale);
            GUI.Label(legR, "▲ YOU + VISION CONE    ·    ○ SPRINT SOUND RING (SILENT ON WALK)    ·    ◆ BRIDGE A / B    ·    ● BERRY BUSHES", _calloutStyle);

            if (GUI.Button(megaRect, GUIContent.none, GUIStyle.none))
                IsMegamapOpen = false;
        }

        private void DrawMinimapViewport(Rect rect, bool isMega, float uiScale)
        {
            var cfg = KalyeahGraphicsSettingsManager.Instance;
            bool rotateMap = !isMega && (cfg == null || cfg.MinimapRotate);
            bool keepCentered = !isMega && (cfg != null && cfg.MinimapKeepCentered);
            bool showCones = cfg == null || cfg.MinimapVisionCones;

            Vector3 pPos = playerController != null ? playerController.transform.position : Vector3.zero;
            float camYaw = playerController != null && playerController.cameraTransform != null
                ? playerController.cameraTransform.eulerAngles.y
                : (playerController != null ? playerController.transform.eulerAngles.y : 0f);
            Vector2 pUV = WorldToMapUV(pPos);

            GUI.BeginGroup(rect);
            Matrix4x4 prevMat = GUI.matrix;

            float sz = rect.width;
            float zoom = isMega ? 1.0f : (keepCentered ? 1.38f : 1.04f);
            float drawSz = sz * zoom;

            Vector2 pivot = new Vector2(sz * 0.5f, sz * 0.5f);
            float ox = (rotateMap || keepCentered) ? (pivot.x - pUV.x * drawSz) : ((sz - drawSz) * 0.5f);
            float oy = (rotateMap || keepCentered) ? (pivot.y - pUV.y * drawSz) : ((sz - drawSz) * 0.5f);

            float screenYaw = WorldYawToScreenDeg(camYaw);
            if (rotateMap)
                GUIUtility.RotateAroundPivot(-screenYaw, pivot);

            GUI.color = Color.white;
            GUI.DrawTexture(new Rect(ox, oy, drawSz, drawSz), _mapTex);

            float pxPerMeter = drawSz / WorldSpan;

            // Team-Colored Match & Practice Bots (Friendly Breakers = Sky-Cyan, Enemy Keepers = Coral-Red!)
            var bots = BlendTargetBot.AllActive;
            for (int bi = 0; bi < bots.Count; bi++)
            {
                var bot = bots[bi];
                if (bot == null || !bot.IsAlive) continue;
                bool isAlly = bot.isMatchBot && bot.teamId == 0;
                Vector2 euv = WorldToMapUV(bot.transform.position);
                float ex = ox + euv.x * drawSz;
                float ey = oy + euv.y * drawSz;
                float er = (isMega ? 5.8f : 4.0f) * uiScale;
                GUI.color = new Color(0.05f, 0.06f, 0.09f, 0.92f);
                GUI.DrawTexture(new Rect(ex - er - 1.5f, ey - er - 1.5f, (er + 1.5f) * 2f, (er + 1.5f) * 2f), _filledCircleTex);
                GUI.color = isAlly ? new Color(0.24f, 0.96f, 0.88f, 0.98f) : new Color(0.96f, 0.20f, 0.22f, 0.98f);
                GUI.DrawTexture(new Rect(ex - er, ey - er, er * 2f, er * 2f), _filledCircleTex);
            }

            // Player Position + Vision Cone + Sound Ring + Chevron
            float px = ox + pUV.x * drawSz;
            float py = oy + pUV.y * drawSz;

            if (playerController != null && playerController.IsMakingFootstepNoise)
            {
                float soundR = 16.0f * pxPerMeter;
                GUI.color = new Color(1.0f, 1.0f, 1.0f, 0.78f);
                GUI.DrawTexture(new Rect(px - soundR, py - soundR, soundR * 2f, soundR * 2f), _ringTex);
            }

            Matrix4x4 pSave = GUI.matrix;
            GUIUtility.RotateAroundPivot(screenYaw, new Vector2(px, py));
            if (showCones)
            {
                float coneR = (isMega ? 78f : 44f) * uiScale;
                GUI.color = Color.white;
                GUI.DrawTexture(new Rect(px - coneR, py - coneR, coneR * 2f, coneR * 2f), _visionConeTex);
            }
            float chevSz = (isMega ? 20f : 15f) * uiScale;
            GUI.color = Color.white;
            GUI.DrawTexture(new Rect(px - chevSz * 0.5f, py - chevSz * 0.5f, chevSz, chevSz), _chevronTex);
            GUI.matrix = pSave;

            // Callout Labels on Expanded Megamap
            if (isMega)
            {
                for (int i = 0; i < _callouts.Count; i++)
                {
                    var co = _callouts[i];
                    float cx = ox + co.u * drawSz;
                    float cy = oy + co.v * drawSz;
                    float lw = Mathf.Max(78f, co.label.Length * 7.6f) * uiScale;
                    float lh = 17f * uiScale;
                    Rect cr = new Rect(cx - lw * 0.5f, cy - lh * 0.5f, lw, lh);
                    GUI.color = new Color(0.04f, 0.08f, 0.14f, 0.74f);
                    GUI.DrawTexture(cr, _whiteTex);
                    GUI.color = Color.white;
                    GUI.Label(cr, co.label, _calloutStyle);
                }
            }

            GUI.color = Color.white;
            GUI.matrix = prevMat;
            GUI.EndGroup();
        }
    }
}
