using System.Collections.Generic;
using UnityEngine;

namespace Kalyeah.Playtest
{
    public enum KalyeahMatchPhase
    {
        Title = 0,
        HeroSelect = 1,
        Countdown = 2,
        Playing = 3,
        MatchOver = 4,
        FreeRoam = 5,
        Loading = 6
    }

    public enum KalyeahBotDifficulty
    {
        Casual = 0,
        Standard = 1,
        Pro = 2
    }

    /// <summary>
    /// Ground-snapped 3-Lane Tactical Waypoint Graph for Official Map #1 BRANCH
    /// (West Escolta -> Bridge A, Center Mid Arcade, East Avenida LRT -> Bridge B).
    /// Zero NavMesh package dependencies — works 1:1 on Desktop Unity 6.6 & Android Unity 6.3!
    /// </summary>
    public static class KalyeahBranchNavGraph
    {
        private static bool _initialized;
        private static Vector3[][] _lanes; // [lane 0..2][wp 0..N-1], ordered South (Breaker) -> North (Keeper)

        public static Vector3 BreakerSpawnPos { get; private set; } = new Vector3(0.0f, 0.04f, -32.0f);
        public static Vector3 KeeperSpawnPos  { get; private set; } = new Vector3(4.0f, 0.04f,  32.5f);

        private static readonly Vector3[][] RAW_LANES =
        {
            // Lane 0: West — Calle Escolta -> Bridge A (1896 Plaza Fountain) -> North Keeper Flank
            new[]
            {
                new Vector3( -5.0f, 0.00f, -26.5f),
                new Vector3(-16.5f, 0.00f, -18.5f),
                new Vector3(-24.5f, 0.00f,  -4.5f),
                new Vector3(-22.5f, 0.36f,  15.5f),
                new Vector3(-12.0f, 0.00f,  26.5f),
                new Vector3(  1.5f, 0.00f,  30.5f),
            },
            // Lane 1: Center — Sangang-Daan -> Mid Arcade (Time Fork) -> North Center
            new[]
            {
                new Vector3(  0.0f, 0.00f, -24.0f),
                new Vector3(  0.0f, 0.00f, -11.0f),
                new Vector3(  0.0f, 0.00f,   4.5f),
                new Vector3(  0.0f, 0.00f,  18.0f),
                new Vector3(  3.0f, 0.00f,  29.0f),
            },
            // Lane 2: East — Avenida LRT -> Bridge B (Carriedo) -> North Keeper Flank
            new[]
            {
                new Vector3(  6.0f, 0.00f, -26.0f),
                new Vector3( 17.0f, 0.00f, -16.5f),
                new Vector3( 23.0f, 0.00f,  -2.5f),
                new Vector3( 22.1f, 0.36f,  15.2f),
                new Vector3( 14.5f, 0.00f,  26.5f),
                new Vector3(  5.5f, 0.00f,  30.5f),
            }
        };

        public static void EnsureInitialized()
        {
            if (_initialized) return;
            _initialized = true;
            BreakerSpawnPos = SnapGround(new Vector3(0.0f, 0.0f, -32.0f));
            KeeperSpawnPos  = SnapGround(new Vector3(4.0f, 0.0f,  32.5f));

            _lanes = new Vector3[RAW_LANES.Length][];
            for (int l = 0; l < RAW_LANES.Length; l++)
            {
                _lanes[l] = new Vector3[RAW_LANES[l].Length];
                for (int i = 0; i < RAW_LANES[l].Length; i++)
                    _lanes[l][i] = SnapGround(RAW_LANES[l][i]);
            }
        }

        public static Vector3 SnapGround(Vector3 p)
        {
            int groundMask = (1 << 0) | (1 << 8) | (1 << 10) | (1 << 11);
            if (Physics.Raycast(new Vector3(p.x, p.y + 3.0f, p.z), Vector3.down, out RaycastHit hit, 9.0f, groundMask, QueryTriggerInteraction.Ignore))
                return new Vector3(p.x, hit.point.y + 0.04f, p.z);
            return new Vector3(p.x, p.y + 0.04f, p.z);
        }

        public static Vector3 GetNextWaypoint(int teamId, int lane, ref int wpIdx, ref bool reverse, Vector3 curPos)
        {
            EnsureInitialized();
            int l = Mathf.Clamp(lane, 0, _lanes.Length - 1);
            var arr = _lanes[l];
            int count = arr.Length;

            if (wpIdx < 0 || wpIdx >= count)
            {
                // Pick nearest waypoint forward along our team's push direction
                int best = teamId == 0 ? 0 : count - 1;
                float bestD = float.MaxValue;
                for (int i = 0; i < count; i++)
                {
                    float d = Vector3.SqrMagnitude(new Vector3(arr[i].x - curPos.x, 0f, arr[i].z - curPos.z));
                    if (d < bestD) { bestD = d; best = i; }
                }
                wpIdx = best;
                reverse = teamId != 0;
            }

            Vector3 target = arr[wpIdx];
            float flatDistSq = (target.x - curPos.x) * (target.x - curPos.x) + (target.z - curPos.z) * (target.z - curPos.z);
            if (flatDistSq <= 2.2f * 2.2f)
            {
                if (!reverse)
                {
                    wpIdx++;
                    if (wpIdx >= count - 1)
                    {
                        wpIdx = count - 1;
                        reverse = true;
                    }
                }
                else
                {
                    wpIdx--;
                    if (wpIdx <= 0)
                    {
                        wpIdx = 0;
                        reverse = false;
                    }
                }
            }
            return arr[wpIdx];
        }
    }

    /// <summary>
    /// KALYEAH! Milestone 1 Playable Match Director for Official BRANCH:
    /// - Title Screen (live cinematic orbit over BRANCH plaza) -> 3v3 Skirmish OR Free-Roam Sandbox
    /// - 12-Youngstar Hero Select with live 3D showcase camera, role badges, pure-white skill icon cards & Difficulty selector
    /// - 3v3 Breakers vs Keepers Skirmish (First to 15 KOs or 4:00 timer) with live Kill Feed, Scoreboard, Hit-Arc Indicator & Victory/Defeat summary
    /// </summary>
    public class KalyeahMatchManager : MonoBehaviour
    {
        public static KalyeahMatchManager Instance { get; private set; }

        [Header("Match Rules")]
        public int targetScore = 15;
        public float matchDurationSeconds = 240f;
        public KalyeahBotDifficulty difficulty = KalyeahBotDifficulty.Standard;

        public KalyeahMatchPhase Phase { get; private set; } = KalyeahMatchPhase.Title;
        public bool IsInSkirmishMatch => Phase == KalyeahMatchPhase.Countdown || Phase == KalyeahMatchPhase.Playing || Phase == KalyeahMatchPhase.MatchOver;
        public static bool IsGameplayBlocked =>
            Instance != null &&
            (Instance.Phase == KalyeahMatchPhase.Loading ||
             Instance.Phase == KalyeahMatchPhase.Title ||
             Instance.Phase == KalyeahMatchPhase.HeroSelect ||
             Instance.Phase == KalyeahMatchPhase.Countdown ||
             Instance.Phase == KalyeahMatchPhase.MatchOver);

        public static bool ShouldHideGameplayHud =>
            Instance != null &&
            (Instance.Phase == KalyeahMatchPhase.Loading ||
             Instance.Phase == KalyeahMatchPhase.Title ||
             Instance.Phase == KalyeahMatchPhase.HeroSelect ||
             Instance.Phase == KalyeahMatchPhase.MatchOver);

        public int BreakersScore { get; private set; }
        public int KeepersScore { get; private set; }
        public float MatchTimeRemaining { get; private set; }
        public int PlayerKills { get; private set; }
        public int PlayerDeaths { get; private set; }
        public float PlayerDamageDealt { get; private set; }

        private float _countdownTimer;
        private float _menuOrbitAngle;
        private YoungstarHeroId _selectedHero = YoungstarHeroId.C01_Narda;

        private struct KillFeedEntry
        {
            public string killer;
            public string victim;
            public int killerTeam;
            public float expiresAt;
        }
        private readonly List<KillFeedEntry> _killFeed = new List<KillFeedEntry>(8);
        private readonly Dictionary<string, Texture2D> _iconCache = new Dictionary<string, Texture2D>(40);

        // Loading Screen State (KALYEAH! Custom Key Art + Smooth Dissolve)
        private Texture2D _loadingScreenTex;
        private float _loadingElapsed;
        private float _loadingDuration = 2.3f;
        private float _loadingProgress;
        private float _loadingFadeOutAlpha;
        private bool _loadingMidpointExecuted;
        private string _loadingStatusText = "LOADING OFFICIAL MAP: BRANCH...";
        private string _loadingTipText = "";
        private System.Action _loadingMidpointAction;
        private KalyeahMatchPhase _loadingTargetPhase = KalyeahMatchPhase.Title;

        private static readonly string[] LOADING_TIPS =
        {
            "TIP: Tap REC (or Settings -> Hide HUD) to hide all mobile buttons for clean recording — every button stays 100% pressable!",
            "TIP: Swipe the right half of your screen while piloting Karding's Salagubang to steer smoothly around Escolta corners!",
            "TIP: Hold AIM while Narda has Piko equipped to drop your Bahay anchor right under your feet for instant escape blinks!",
            "TIP: Toggle 4F / 2F at the top-right to switch between 4-Finger Claw and 2-Thumb mobile layouts anytime!",
            "TIP: Switch between Valorant Tactical (walk/sprint ring) and CODM Always-Sprint joysticks inside Settings!",
            "TIP: Aim down sights or swipe while firing to track moving Keepers across Bridge A (1896 Escolta) and Bridge B (Avenida LRT)!"
        };

        // Clean Glass GUI Resources
        private Texture2D _whiteTex, _glassDarkTex, _glassCardTex, _glassSelTex, _goldTex, _tealTex, _crimsonTex, _vignetteTex;
        private GUIStyle _heroTitleStyle, _titleSubStyle, _cardTitleStyle, _cardSubStyle, _btnGlassStyle, _btnGoldStyle, _btnTealStyle, _btnCrimsonStyle, _centerBoldStyle, _feedStyle, _countStyle, _loadStatusStyle, _loadTipStyle;
        private float _lastScale = -1f;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void AutoEnsureInBranchPlaytest()
        {
            if (Instance != null) return;
            var switcher = FindAnyObjectByType<Blend12HeroSwitcher>();
            if (switcher == null) return;
            var existing = FindAnyObjectByType<KalyeahMatchManager>();
            if (existing != null) { Instance = existing; return; }
            switcher.gameObject.AddComponent<KalyeahMatchManager>();
        }

        private void Awake()
        {
            Instance = this;
        }

        private void Start()
        {
            KalyeahBranchNavGraph.EnsureInitialized();
            _loadingScreenTex = Resources.Load<Texture2D>("UI/KALYEAH_LoadingScreen");
            if (Blend12HeroSwitcher.Instance != null)
                _selectedHero = Blend12HeroSwitcher.Instance.ActiveHero;
            BeginLoadingTransition(KalyeahMatchPhase.Title, "LOADING OFFICIAL MAP: BRANCH...", 2.4f, PrepareTitleSceneSilent);
        }

        private void PrepareTitleSceneSilent()
        {
            UnlockCursorIfDesktop();
            var botMgr = BlendTargetBotManager.EnsureInstance();
            botMgr.ClearAllBots();
        }

        public void BeginLoadingTransition(KalyeahMatchPhase targetPhase, string statusText, float durationSeconds, System.Action midpointSetup)
        {
            if (_loadingScreenTex == null)
                _loadingScreenTex = Resources.Load<Texture2D>("UI/KALYEAH_LoadingScreen");
            Phase = KalyeahMatchPhase.Loading;
            _loadingTargetPhase = targetPhase;
            _loadingStatusText = string.IsNullOrEmpty(statusText) ? "LOADING BRANCH..." : statusText;
            _loadingDuration = Mathf.Max(0.65f, durationSeconds);
            _loadingElapsed = 0f;
            _loadingProgress = 0f;
            _loadingFadeOutAlpha = 1f;
            _loadingMidpointExecuted = false;
            _loadingMidpointAction = midpointSetup;
            _loadingTipText = LOADING_TIPS[Random.Range(0, LOADING_TIPS.Length)];
            UnlockCursorIfDesktop();
        }

        private void Update()
        {
            _menuOrbitAngle += Time.unscaledDeltaTime * 7.5f;

            // Handle smooth post-load dissolve fade
            if (Phase != KalyeahMatchPhase.Loading && _loadingFadeOutAlpha > 0.001f)
            {
                _loadingFadeOutAlpha = Mathf.MoveTowards(_loadingFadeOutAlpha, 0f, Time.unscaledDeltaTime * 2.8f);
            }

            if (Phase == KalyeahMatchPhase.Loading)
            {
                _loadingElapsed += Mathf.Min(Time.unscaledDeltaTime, 0.05f);
                float rawT = Mathf.Clamp01(_loadingElapsed / _loadingDuration);
                // Smooth eased progress bar that pauses slightly near 58% while bots/hero initialize, then finishes briskly!
                _loadingProgress = Mathf.SmoothStep(0f, 1f, rawT);

                if (!_loadingMidpointExecuted && rawT >= 0.52f)
                {
                    _loadingMidpointExecuted = true;
                    _loadingMidpointAction?.Invoke();
                    _loadingMidpointAction = null;
                }

                if (rawT >= 1f)
                {
                    if (!_loadingMidpointExecuted)
                    {
                        _loadingMidpointExecuted = true;
                        _loadingMidpointAction?.Invoke();
                        _loadingMidpointAction = null;
                    }
                    Phase = _loadingTargetPhase;
                    _loadingFadeOutAlpha = 1f;
                    if (Phase == KalyeahMatchPhase.FreeRoam)
                    {
                        var sw = Blend12HeroSwitcher.Instance;
                        if (sw != null && sw.ActiveController != null && !sw.ActiveController.IsMobileMode())
                            sw.ActiveController.SetCursorLock(true);
                    }
                }
                return;
            }

            // Prune expired kill feed rows
            for (int i = _killFeed.Count - 1; i >= 0; i--)
            {
                if (Time.time >= _killFeed[i].expiresAt)
                    _killFeed.RemoveAt(i);
            }

            if (Phase == KalyeahMatchPhase.Countdown)
            {
                _countdownTimer -= Time.deltaTime;
                if (_countdownTimer <= 0f)
                {
                    Phase = KalyeahMatchPhase.Playing;
                    var switcher = Blend12HeroSwitcher.Instance;
                    if (switcher != null && switcher.ActiveController != null && !switcher.ActiveController.IsMobileMode())
                        switcher.ActiveController.SetCursorLock(true);
                }
            }
            else if (Phase == KalyeahMatchPhase.Playing)
            {
                MatchTimeRemaining = Mathf.Max(0f, MatchTimeRemaining - Time.deltaTime);
                if (MatchTimeRemaining <= 0f)
                {
                    EndMatch();
                }
            }
        }

        // =====================================================================
        // MATCH FLOW TRANSITIONS
        // =====================================================================

        public void EnterTitleScreen()
        {
            Phase = KalyeahMatchPhase.Title;
            UnlockCursorIfDesktop();
            var botMgr = BlendTargetBotManager.EnsureInstance();
            botMgr.ClearAllBots();
        }

        public void EnterHeroSelect()
        {
            Phase = KalyeahMatchPhase.HeroSelect;
            UnlockCursorIfDesktop();
            var switcher = Blend12HeroSwitcher.Instance;
            if (switcher != null)
            {
                _selectedHero = switcher.ActiveHero;
                PositionHeroForShowcase(switcher);
            }
        }

        public void EnterFreeRoamWithLoading()
        {
            BeginLoadingTransition(KalyeahMatchPhase.FreeRoam, "ENTERING BRANCH SANDBOX...", 1.15f, SetupFreeRoamSandboxInternal);
        }

        public void EnterFreeRoamSandbox()
        {
            SetupFreeRoamSandboxInternal();
            Phase = KalyeahMatchPhase.FreeRoam;
            var switcher = Blend12HeroSwitcher.Instance;
            if (switcher != null && switcher.ActiveController != null && !switcher.ActiveController.IsMobileMode())
                switcher.ActiveController.SetCursorLock(true);
        }

        private void SetupFreeRoamSandboxInternal()
        {
            BreakersScore = 0;
            KeepersScore = 0;
            _killFeed.Clear();

            var botMgr = BlendTargetBotManager.EnsureInstance();
            botMgr.ClearAllBots();
            botMgr.DefaultMoveMode = TargetBotMoveMode.StrafePatrol;

            // Spawn classic 5 practice target bots across BRANCH sightlines
            Vector3 sp = KalyeahBranchNavGraph.BreakerSpawnPos;
            SpawnPracticeBot(botMgr, KalyeahBranchNavGraph.SnapGround(new Vector3(0.0f, 0f, -23.5f)), sp, YoungstarHeroId.C02_Jumong, "C02 JUMONG · FORK");
            SpawnPracticeBot(botMgr, KalyeahBranchNavGraph.SnapGround(new Vector3(-23.0f, 0.36f, 20.5f)), sp, YoungstarHeroId.C03_Inggo, "C03 INGGO · A");
            SpawnPracticeBot(botMgr, KalyeahBranchNavGraph.SnapGround(new Vector3(0.0f, 0f, 8.0f)), sp, YoungstarHeroId.C04_Jopay, "C04 JOPAY · MID");
            SpawnPracticeBot(botMgr, KalyeahBranchNavGraph.SnapGround(new Vector3(22.5f, 0.36f, 19.0f)), sp, YoungstarHeroId.C08_Karding, "C08 KARDING · B");
            SpawnPracticeBot(botMgr, KalyeahBranchNavGraph.SnapGround(new Vector3(-25.0f, 0f, -4.0f)), sp, YoungstarHeroId.C05_Oriang, "C05 ORIANG · ESCOLTA");

            var switcher = Blend12HeroSwitcher.Instance;
            if (switcher != null && switcher.ActiveController != null)
            {
                switcher.ActiveController.ResetCombatStateForMatch(sp, 0f);
            }
        }

        public void StartSkirmishWithLoading(YoungstarHeroId playerHero)
        {
            _selectedHero = playerHero;
            string heroName = YoungstarRoster.Get(playerHero).displayName;
            BeginLoadingTransition(KalyeahMatchPhase.Countdown, $"DEPLOYING {heroName} · 3v3 SKIRMISH ON BRANCH...", 1.25f, () => SetupSkirmishMatchInternal(playerHero));
        }

        public void StartSkirmishMatch(YoungstarHeroId playerHero)
        {
            SetupSkirmishMatchInternal(playerHero);
            Phase = KalyeahMatchPhase.Countdown;
        }

        private void SetupSkirmishMatchInternal(YoungstarHeroId playerHero)
        {
            _selectedHero = playerHero;
            BreakersScore = 0;
            KeepersScore = 0;
            PlayerKills = 0;
            PlayerDeaths = 0;
            PlayerDamageDealt = 0f;
            MatchTimeRemaining = matchDurationSeconds;
            _countdownTimer = 2.4f;
            _killFeed.Clear();

            var switcher = Blend12HeroSwitcher.Instance;
            if (switcher != null)
            {
                switcher.SetHero(playerHero, preserveTransform: false, showToast: false);
                if (switcher.ActiveController != null)
                {
                    GetPlayerRespawnPose(out Vector3 pPos, out float pYaw);
                    switcher.ActiveController.ResetCombatStateForMatch(pPos, pYaw);
                }
            }

            // Spawn 2 Friendly Breaker Allies + 3 Enemy Keeper AI Youngstars across the 3 BRANCH lanes!
            var botMgr = BlendTargetBotManager.EnsureInstance();
            botMgr.ClearAllBots();

            var heroPool = new List<YoungstarHeroId>(12);
            for (int i = 0; i < 12; i++)
            {
                var h = (YoungstarHeroId)i;
                if (h != playerHero) heroPool.Add(h);
            }
            // Shuffle pool cleanly
            for (int i = heroPool.Count - 1; i > 0; i--)
            {
                int j = Random.Range(0, i + 1);
                var tmp = heroPool[i]; heroPool[i] = heroPool[j]; heroPool[j] = tmp;
            }

            // 2 Friendly Breakers (Team 0) flanking West & East lanes
            Vector3 brkBase = KalyeahBranchNavGraph.BreakerSpawnPos;
            Vector3[] allyOffsets = { new Vector3(-3.2f, 0f, 1.5f), new Vector3(3.2f, 0f, 1.5f) };
            int[] allyLanes = { 0, 2 };
            for (int a = 0; a < 2; a++)
            {
                Vector3 pos = KalyeahBranchNavGraph.SnapGround(brkBase + allyOffsets[a]);
                YoungstarHeroId hid = heroPool[a];
                var meta = YoungstarRoster.Get(hid);
                var b = botMgr.SpawnKidBotAt(pos, Quaternion.Euler(0f, 0f, 0f), hid, meta.displayName);
                b.teamId = 0;
                b.isMatchBot = true;
                b.moveMode = TargetBotMoveMode.MatchCombatAI;
                b.assignedLane = allyLanes[a];
                b.matchSpawnPos = pos;
                b.matchSpawnYaw = 0f;
            }

            // 3 Enemy Keepers (Team 1) covering West Escolta, Mid Arcade & East Carriedo
            Vector3 kprBase = KalyeahBranchNavGraph.KeeperSpawnPos;
            Vector3[] enemyOffsets = { new Vector3(-3.8f, 0f, -1.6f), new Vector3(0.0f, 0f, -2.4f), new Vector3(3.8f, 0f, -1.6f) };
            for (int e = 0; e < 3; e++)
            {
                Vector3 pos = KalyeahBranchNavGraph.SnapGround(kprBase + enemyOffsets[e]);
                YoungstarHeroId hid = heroPool[2 + e];
                var meta = YoungstarRoster.Get(hid);
                var b = botMgr.SpawnKidBotAt(pos, Quaternion.Euler(0f, 180f, 0f), hid, meta.displayName);
                b.teamId = 1;
                b.isMatchBot = true;
                b.moveMode = TargetBotMoveMode.MatchCombatAI;
                b.assignedLane = e;
                b.matchSpawnPos = pos;
                b.matchSpawnYaw = 180f;
            }
        }

        private void EndMatch()
        {
            Phase = KalyeahMatchPhase.MatchOver;
            UnlockCursorIfDesktop();
        }

        private static void SpawnPracticeBot(BlendTargetBotManager mgr, Vector3 pos, Vector3 lookAt, YoungstarHeroId hid, string lbl)
        {
            Vector3 d = lookAt - pos; d.y = 0f;
            Quaternion rot = d.sqrMagnitude > 0.01f ? Quaternion.LookRotation(d.normalized, Vector3.up) : Quaternion.identity;
            var b = mgr.SpawnKidBotAt(pos, rot, hid, lbl);
            b.teamId = 1;
            b.isMatchBot = false;
            b.moveMode = TargetBotMoveMode.StrafePatrol;
        }

        private void PositionHeroForShowcase(Blend12HeroSwitcher switcher)
        {
            Vector3 sp = KalyeahBranchNavGraph.BreakerSpawnPos;
            switcher.SetHero(_selectedHero, preserveTransform: false, showToast: false);
            if (switcher.ActiveController != null)
            {
                switcher.ActiveController.TeleportTo(sp, 0f);
            }
        }

        private static void UnlockCursorIfDesktop()
        {
            if (!Application.isMobilePlatform)
            {
                Cursor.lockState = CursorLockMode.None;
                Cursor.visible = true;
            }
        }

        // =====================================================================
        // COMBAT EVENTS & TUNING HOOKS
        // =====================================================================

        public void GetPlayerRespawnPose(out Vector3 pos, out float yaw)
        {
            KalyeahBranchNavGraph.EnsureInitialized();
            pos = KalyeahBranchNavGraph.BreakerSpawnPos;
            yaw = 0f;
        }

        public void GetBotCombatTuning(out float fireInterval, out float spreadDeg, out float shotDmg)
        {
            switch (difficulty)
            {
                case KalyeahBotDifficulty.Casual:
                    fireInterval = 1.65f; spreadDeg = 5.2f; shotDmg = 8f; break;
                case KalyeahBotDifficulty.Pro:
                    fireInterval = 0.88f; spreadDeg = 1.9f; shotDmg = 14f; break;
                default:
                    fireInterval = 1.22f; spreadDeg = 3.2f; shotDmg = 11f; break;
            }
        }

        public void RecordPlayerDamage(float dmg)
        {
            if (Phase == KalyeahMatchPhase.Playing && dmg > 0f)
                PlayerDamageDealt += dmg;
        }

        public void NotifyBotEliminated(BlendTargetBot victim, int killerTeam, string killerName, YoungstarHeroId killerHero)
        {
            if (Phase != KalyeahMatchPhase.Playing || victim == null) return;

            bool playerScored = killerTeam == 0 && (string.IsNullOrEmpty(killerName) || killerName.StartsWith("YOU"));
            if (playerScored) PlayerKills++;

            if (victim.teamId == 1) BreakersScore++;
            else KeepersScore++;

            PushKillFeed(killerName, victim.BotLabel, killerTeam);

            if (BreakersScore >= targetScore || KeepersScore >= targetScore)
                EndMatch();
        }

        public void NotifyPlayerEliminated(string killerName, YoungstarHeroId killerHero)
        {
            if (Phase != KalyeahMatchPhase.Playing) return;
            PlayerDeaths++;
            KeepersScore++;

            string myTag = Blend12HeroSwitcher.Instance != null
                ? $"YOU ({YoungstarRoster.Get(Blend12HeroSwitcher.Instance.ActiveHero).displayName})"
                : "YOU";
            PushKillFeed(killerName, myTag, 1);

            if (KeepersScore >= targetScore)
                EndMatch();
        }

        private void PushKillFeed(string killer, string victim, int killerTeam)
        {
            _killFeed.Add(new KillFeedEntry
            {
                killer = killer,
                victim = victim,
                killerTeam = killerTeam,
                expiresAt = Time.time + 4.8f
            });
            while (_killFeed.Count > 4)
                _killFeed.RemoveAt(0);
        }

        // =====================================================================
        // CINEMATIC MENU / HERO SELECT CAMERA TAKEOVER
        // =====================================================================

        public static bool TryDriveMenuCamera(Transform camTr, Camera cam)
        {
            if (Instance == null || camTr == null) return false;
            var ph = Instance.Phase;
            if (ph != KalyeahMatchPhase.Loading && ph != KalyeahMatchPhase.Title && ph != KalyeahMatchPhase.HeroSelect && ph != KalyeahMatchPhase.MatchOver)
                return false;

            if (ph == KalyeahMatchPhase.HeroSelect)
            {
                var ctrl = Blend12HeroSwitcher.Instance != null ? Blend12HeroSwitcher.Instance.ActiveController : null;
                Vector3 heroPos = ctrl != null ? ctrl.transform.position : KalyeahBranchNavGraph.BreakerSpawnPos;
                Vector3 fwd = ctrl != null ? ctrl.transform.forward : Vector3.forward;
                Vector3 right = ctrl != null ? ctrl.transform.right : Vector3.right;

                // Frame hero cleanly on left third while Hero Select cards occupy the right two-thirds!
                Vector3 camPos = heroPos + fwd * 2.15f - right * 0.55f + Vector3.up * 0.72f;
                Vector3 lookPt = heroPos - right * 0.62f + Vector3.up * 0.58f;
                camTr.position = Vector3.Lerp(camTr.position, camPos, 1f - Mathf.Exp(-8f * Time.unscaledDeltaTime));
                camTr.rotation = Quaternion.Slerp(camTr.rotation, Quaternion.LookRotation((lookPt - camPos).normalized, Vector3.up), 1f - Mathf.Exp(-8f * Time.unscaledDeltaTime));
                if (cam != null) cam.fieldOfView = Mathf.Lerp(cam.fieldOfView, 44f, 1f - Mathf.Exp(-6f * Time.unscaledDeltaTime));
                return true;
            }

            // Title & Match Over: Slow golden-hour sweeping aerial orbit over BRANCH Mid Arcade & Bridges!
            float rad = Instance._menuOrbitAngle * Mathf.Deg2Rad;
            Vector3 center = new Vector3(0.0f, 3.2f, 4.0f);
            Vector3 orbitPos = center + new Vector3(Mathf.Sin(rad) * 26.0f, 9.5f, Mathf.Cos(rad) * 24.0f);
            camTr.position = orbitPos;
            camTr.rotation = Quaternion.LookRotation((center - orbitPos).normalized, Vector3.up);
            if (cam != null) cam.fieldOfView = 58f;
            return true;
        }

        // =====================================================================
        // ONGUI — TITLE, HERO SELECT, COUNTDOWN, KILL FEED, HIT ARC & MATCH OVER
        // =====================================================================

        private Texture2D GetIcon(string resPath)
        {
            if (string.IsNullOrEmpty(resPath)) return null;
            if (_iconCache.TryGetValue(resPath, out Texture2D t)) return t;
            t = Resources.Load<Texture2D>(resPath);
            _iconCache[resPath] = t;
            return t;
        }

        private void EnsureStyles(float uiScale)
        {
            if (_whiteTex == null)
            {
                _whiteTex    = MakeTex(Color.white);
                _glassDarkTex = MakeTex(new Color(0.04f, 0.07f, 0.12f, 0.84f));
                _glassCardTex = MakeTex(new Color(0.07f, 0.11f, 0.18f, 0.78f));
                _glassSelTex  = MakeTex(new Color(0.12f, 0.24f, 0.34f, 0.90f));
                _goldTex      = MakeTex(new Color(0.96f, 0.78f, 0.24f, 0.96f));
                _tealTex      = MakeTex(new Color(0.14f, 0.82f, 0.76f, 0.96f));
                _crimsonTex   = MakeTex(new Color(0.90f, 0.24f, 0.26f, 0.94f));
                _vignetteTex  = MakeRadialEdgeTex(96);
            }
            if (_heroTitleStyle == null || Mathf.Abs(uiScale - _lastScale) > 0.02f)
            {
                _lastScale = uiScale;
                _heroTitleStyle = new GUIStyle(GUI.skin.label) { fontSize = Mathf.RoundToInt(42f * uiScale), fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
                _heroTitleStyle.normal.textColor = new Color(1.0f, 0.92f, 0.56f);

                _titleSubStyle = new GUIStyle(GUI.skin.label) { fontSize = Mathf.RoundToInt(14f * uiScale), fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
                _titleSubStyle.normal.textColor = new Color(0.86f, 0.94f, 1.0f);

                _cardTitleStyle = new GUIStyle(GUI.skin.label) { fontSize = Mathf.RoundToInt(16f * uiScale), fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleLeft };
                _cardTitleStyle.normal.textColor = Color.white;

                _cardSubStyle = new GUIStyle(GUI.skin.label) { fontSize = Mathf.RoundToInt(11.5f * uiScale), alignment = TextAnchor.MiddleLeft, wordWrap = true };
                _cardSubStyle.normal.textColor = new Color(0.80f, 0.88f, 0.96f);

                _btnGlassStyle = new GUIStyle(GUI.skin.button) { fontSize = Mathf.RoundToInt(13f * uiScale), fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
                _btnGlassStyle.normal.background = _glassCardTex;
                _btnGlassStyle.normal.textColor = Color.white;

                _btnGoldStyle = new GUIStyle(_btnGlassStyle);
                _btnGoldStyle.normal.background = _goldTex;
                _btnGoldStyle.normal.textColor = new Color(0.06f, 0.05f, 0.02f);

                _btnTealStyle = new GUIStyle(_btnGlassStyle);
                _btnTealStyle.normal.background = _tealTex;
                _btnTealStyle.normal.textColor = new Color(0.03f, 0.08f, 0.10f);

                _btnCrimsonStyle = new GUIStyle(_btnGlassStyle);
                _btnCrimsonStyle.normal.background = _crimsonTex;
                _btnCrimsonStyle.normal.textColor = Color.white;

                _centerBoldStyle = new GUIStyle(GUI.skin.label) { fontSize = Mathf.RoundToInt(13.5f * uiScale), fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
                _centerBoldStyle.normal.textColor = Color.white;

                _feedStyle = new GUIStyle(GUI.skin.label) { fontSize = Mathf.RoundToInt(11.5f * uiScale), fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleRight };
                _feedStyle.normal.textColor = Color.white;

                _countStyle = new GUIStyle(GUI.skin.label) { fontSize = Mathf.RoundToInt(54f * uiScale), fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
                _countStyle.normal.textColor = new Color(1.0f, 0.88f, 0.32f);

                _loadStatusStyle = new GUIStyle(GUI.skin.label) { fontSize = Mathf.RoundToInt(12.5f * uiScale), fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleLeft };
                _loadStatusStyle.normal.textColor = new Color(1.0f, 0.92f, 0.58f);

                _loadTipStyle = new GUIStyle(GUI.skin.label) { fontSize = Mathf.RoundToInt(11.5f * uiScale), fontStyle = FontStyle.Normal, alignment = TextAnchor.MiddleCenter, wordWrap = true };
                _loadTipStyle.normal.textColor = new Color(0.92f, 0.96f, 1.0f);
            }
        }

        private static Texture2D MakeTex(Color col)
        {
            var t = new Texture2D(1, 1, TextureFormat.RGBA32, false);
            t.SetPixel(0, 0, col);
            t.Apply();
            return t;
        }

        private static Texture2D MakeRadialEdgeTex(int sz)
        {
            var t = new Texture2D(sz, sz, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
            float h = (sz - 1) * 0.5f;
            for (int y = 0; y < sz; y++)
                for (int x = 0; x < sz; x++)
                {
                    float dx = (x - h) / h, dy = (y - h) / h;
                    float r = Mathf.Sqrt(dx * dx + dy * dy);
                    float a = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.50f, 1.10f, r));
                    t.SetPixel(x, y, new Color(1f, 1f, 1f, a));
                }
            t.Apply();
            return t;
        }

        private void OnGUI()
        {
            Rect safe = Screen.safeArea;
            float uiScale = Mathf.Clamp(safe.height / 720f, 0.82f, 1.75f);
            EnsureStyles(uiScale);

            if (Phase == KalyeahMatchPhase.Loading)
            {
                DrawLoadingOverlay(safe, uiScale, 1f);
                return;
            }

            if (Phase == KalyeahMatchPhase.Title)
            {
                DrawTitleOverlay(safe, uiScale);
            }
            else if (Phase == KalyeahMatchPhase.HeroSelect)
            {
                DrawHeroSelectOverlay(safe, uiScale);
            }
            else if (Phase == KalyeahMatchPhase.MatchOver)
            {
                DrawMatchOverOverlay(safe, uiScale);
            }
            else if (!MobileTouchControls.IsHudHiddenForRecording)
            {
                // Live Gameplay Overlays (hidden cleanly in spotless Record Mode!)
                DrawCombatFeedbackOverlays(safe, uiScale);
                if (Phase == KalyeahMatchPhase.Countdown)
                    DrawCountdownOverlay(uiScale);
                if (Phase == KalyeahMatchPhase.Playing && _killFeed.Count > 0)
                    DrawKillFeed(safe, uiScale);
            }

            // Smooth crossfade dissolve out from loading screen into live 3D scene!
            if (_loadingFadeOutAlpha > 0.01f)
            {
                DrawLoadingOverlay(safe, uiScale, _loadingFadeOutAlpha);
            }
        }

        private void DrawLoadingOverlay(Rect safe, float uiScale, float alpha)
        {
            GUI.depth = -100;
            Color prevCol = GUI.color;

            // Dark base behind key art
            GUI.color = new Color(0.03f, 0.04f, 0.07f, alpha);
            GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), _whiteTex);

            // Aspect-preserving edge-to-edge full-bleed key art (zero stretch & zero black bars on 20:9 phones or 16:9 monitors!)
            if (_loadingScreenTex != null)
            {
                float screenAspect = Screen.width / Mathf.Max(1f, (float)Screen.height);
                float texAspect = _loadingScreenTex.width / Mathf.Max(1f, (float)_loadingScreenTex.height);
                Rect uv = new Rect(0f, 0f, 1f, 1f);
                if (screenAspect > texAspect)
                {
                    float hFrac = texAspect / screenAspect;
                    // Anchor slightly higher so the KALYEAH! title + all 6 kids stay perfectly framed on ultra-wide 20:9 phones!
                    uv.y = (1f - hFrac) * 0.42f;
                    uv.height = hFrac;
                }
                else
                {
                    float wFrac = screenAspect / texAspect;
                    uv.x = (1f - wFrac) * 0.5f;
                    uv.width = wFrac;
                }
                GUI.color = new Color(1f, 1f, 1f, alpha);
                GUI.DrawTextureWithTexCoords(new Rect(0, 0, Screen.width, Screen.height), _loadingScreenTex, uv);
            }

            // Sleek bottom translucent progress dock tucked cleanly into lower concrete breathing room
            float dockH = 68f * uiScale;
            float dockY = (Screen.height - safe.yMin) - dockH - 8f * uiScale;
            float dockW = Mathf.Min(safe.width - 28f * uiScale, 760f * uiScale);
            float dockX = safe.center.x - dockW * 0.5f;

            GUI.color = new Color(0.03f, 0.05f, 0.09f, 0.78f * alpha);
            GUI.DrawTexture(new Rect(dockX, dockY, dockW, dockH), _whiteTex);
            GUI.color = new Color(1.0f, 0.84f, 0.28f, 0.55f * alpha);
            GUI.DrawTexture(new Rect(dockX, dockY, dockW, 2f * uiScale), _whiteTex);

            float padX = 16f * uiScale;
            float innerW = dockW - padX * 2f;
            float barY = dockY + 26f * uiScale;
            float barH = 8f * uiScale;
            float pct = Mathf.Clamp01(_loadingProgress);

            // Status text + percentage
            GUI.color = new Color(1f, 1f, 1f, alpha);
            GUI.Label(new Rect(dockX + padX, dockY + 5f * uiScale, innerW - 60f * uiScale, 18f * uiScale), _loadingStatusText, _loadStatusStyle);
            _feedStyle.normal.textColor = new Color(1.0f, 0.92f, 0.56f, alpha);
            GUI.Label(new Rect(dockX + dockW - padX - 64f * uiScale, dockY + 5f * uiScale, 64f * uiScale, 18f * uiScale),
                $"{Mathf.RoundToInt(pct * 100f)}%", _feedStyle);
            _feedStyle.normal.textColor = Color.white;

            // Progress track + golden fill + bright shimmer tip
            GUI.color = new Color(0.14f, 0.19f, 0.27f, 0.90f * alpha);
            GUI.DrawTexture(new Rect(dockX + padX, barY, innerW, barH), _whiteTex);
            float fillW = innerW * pct;
            GUI.color = new Color(0.98f, 0.80f, 0.24f, 0.98f * alpha);
            GUI.DrawTexture(new Rect(dockX + padX, barY, fillW, barH), _whiteTex);
            if (fillW > 4f)
            {
                GUI.color = new Color(1.0f, 0.97f, 0.82f, 0.98f * alpha);
                GUI.DrawTexture(new Rect(dockX + padX + fillW - 6f * uiScale, barY - 1f, 6f * uiScale, barH + 2f), _whiteTex);
            }

            // Rotating KALYEAH! gameplay tip
            GUI.color = new Color(1f, 1f, 1f, alpha * 0.95f);
            GUI.Label(new Rect(dockX + padX, barY + barH + 5f * uiScale, innerW, 24f * uiScale), _loadingTipText, _loadTipStyle);

            GUI.color = prevCol;
        }

        private void DrawTitleOverlay(Rect safe, float uiScale)
        {
            GUI.depth = -40;
            // Subtle bottom-to-top atmospheric scrim so text pops crisply over BRANCH plaza
            GUI.color = new Color(0.03f, 0.05f, 0.09f, 0.42f);
            GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), _whiteTex);
            GUI.color = Color.white;

            float cx = safe.center.x;
            float topY = (Screen.height - safe.yMax) + safe.height * 0.14f;

            GUI.Label(new Rect(cx - 320f * uiScale, topY, 640f * uiScale, 56f * uiScale), "KALYEAH!", _heroTitleStyle);
            GUI.Label(new Rect(cx - 340f * uiScale, topY + 52f * uiScale, 680f * uiScale, 26f * uiScale),
                "OFFICIAL MAP: BRANCH  ·  1896 ESCOLTA × 2026 AVENIDA LRT", _titleSubStyle);

            float cardW = Mathf.Min(safe.width * 0.39f, 340f * uiScale);
            float cardH = 128f * uiScale;
            float gap = 18f * uiScale;
            float rowY = topY + 116f * uiScale;

            // Mode 1: Play 3v3 Skirmish (Hero Select -> Match!)
            Rect rSkirmish = new Rect(cx - cardW - gap * 0.5f, rowY, cardW, cardH);
            GUI.DrawTexture(rSkirmish, _glassDarkTex);
            GUI.color = new Color(0.98f, 0.80f, 0.26f, 0.96f);
            GUI.DrawTexture(new Rect(rSkirmish.x, rSkirmish.y, rSkirmish.width, 4f * uiScale), _whiteTex);
            GUI.color = Color.white;
            GUI.Label(new Rect(rSkirmish.x + 16f * uiScale, rSkirmish.y + 14f * uiScale, cardW - 32f * uiScale, 24f * uiScale), "PLAY 3v3 SKIRMISH", _cardTitleStyle);
            GUI.Label(new Rect(rSkirmish.x + 16f * uiScale, rSkirmish.y + 38f * uiScale, cardW - 32f * uiScale, 36f * uiScale),
                "Pick from 12 Youngstars · Team up with 2 AI allies vs 3 Keepers · First to 15 KOs!", _cardSubStyle);
            if (GUI.Button(new Rect(rSkirmish.x + 16f * uiScale, rSkirmish.yMax - 44f * uiScale, cardW - 32f * uiScale, 32f * uiScale), "SELECT YOUNGSTAR  ▶", _btnGoldStyle))
            {
                EnterHeroSelect();
                return;
            }

            // Mode 2: Free-Roam Sandbox
            Rect rSandbox = new Rect(cx + gap * 0.5f, rowY, cardW, cardH);
            GUI.DrawTexture(rSandbox, _glassDarkTex);
            GUI.color = new Color(0.18f, 0.88f, 0.84f, 0.96f);
            GUI.DrawTexture(new Rect(rSandbox.x, rSandbox.y, rSandbox.width, 4f * uiScale), _whiteTex);
            GUI.color = Color.white;
            GUI.Label(new Rect(rSandbox.x + 16f * uiScale, rSandbox.y + 14f * uiScale, cardW - 32f * uiScale, 24f * uiScale), "FREE-ROAM SANDBOX", _cardTitleStyle);
            GUI.Label(new Rect(rSandbox.x + 16f * uiScale, rSandbox.y + 38f * uiScale, cardW - 32f * uiScale, 36f * uiScale),
                "Instant 12-kid switching, practice bots & site teleports to test every skill freely.", _cardSubStyle);
            if (GUI.Button(new Rect(rSandbox.x + 16f * uiScale, rSandbox.yMax - 44f * uiScale, cardW - 32f * uiScale, 32f * uiScale), "ENTER SANDBOX", _btnTealStyle))
            {
                EnterFreeRoamWithLoading();
                return;
            }

            float footY = (Screen.height - safe.yMin) - 36f * uiScale;
            _centerBoldStyle.normal.textColor = new Color(0.84f, 0.92f, 1f, 0.86f);
            GUI.Label(new Rect(safe.xMin, footY, safe.width, 24f * uiScale),
                "12 PLAYABLE YOUNGSTARS · 36 AUTHENTIC FILIPINO STREET-GAME SKILLS · MOBILE & DESKTOP READY", _centerBoldStyle);
        }

        private void DrawHeroSelectOverlay(Rect safe, float uiScale)
        {
            GUI.depth = -40;
            float pad = 14f * uiScale;
            float topY = (Screen.height - safe.yMax) + pad;
            float botY = (Screen.height - safe.yMin) - pad;

            // Top bar
            if (GUI.Button(new Rect(safe.xMin + pad, topY, 96f * uiScale, 32f * uiScale), "◀ MENU", _btnGlassStyle))
            {
                EnterTitleScreen();
                return;
            }

            var meta = YoungstarRoster.Get(_selectedHero);

            // Bottom-left selected hero plate (below live 3D character showcase!)
            float leftW = Mathf.Min(safe.width * 0.36f, 340f * uiScale);
            float plateH = 88f * uiScale;
            Rect plateR = new Rect(safe.xMin + pad, botY - plateH, leftW, plateH);
            GUI.DrawTexture(plateR, _glassDarkTex);
            GUI.color = meta.accentColor;
            GUI.DrawTexture(new Rect(plateR.x, plateR.y, plateR.width, 3.5f * uiScale), _whiteTex);
            GUI.color = Color.white;
            GUI.Label(new Rect(plateR.x + 12f * uiScale, plateR.y + 8f * uiScale, leftW - 24f * uiScale, 24f * uiScale),
                $"{meta.shortName}   ·   {meta.role}", _cardTitleStyle);
            GUI.Label(new Rect(plateR.x + 12f * uiScale, plateR.y + 34f * uiScale, leftW - 24f * uiScale, 44f * uiScale),
                meta.tagline, _cardSubStyle);

            // Right panel: 4x3 Youngstar Selector + 3 Skill Cards + Difficulty + LOCK IN button
            float panelW = Mathf.Min(safe.width * 0.56f, 540f * uiScale);
            float panelX = safe.xMax - pad - panelW;
            float panelH = botY - topY;
            Rect panelR = new Rect(panelX, topY, panelW, panelH);
            GUI.DrawTexture(panelR, _glassDarkTex);

            float ix = panelR.x + 14f * uiScale;
            float iw = panelR.width - 28f * uiScale;
            float y = panelR.y + 10f * uiScale;

            GUI.Label(new Rect(ix, y, iw, 24f * uiScale), "CHOOSE YOUR YOUNGSTAR (3v3 SKIRMISH)", _cardTitleStyle);
            y += 28f * uiScale;

            // 4x3 Roster Grid
            float gap = 6f * uiScale;
            float cw = (iw - gap * 2f) / 3f;
            float ch = Mathf.Clamp((panelH - 210f * uiScale) / 4f, 30f * uiScale, 42f * uiScale);
            for (int i = 0; i < 12; i++)
            {
                int col = i % 3;
                int row = i / 3;
                var m = YoungstarRoster.All[i];
                Rect br = new Rect(ix + col * (cw + gap), y + row * (ch + gap), cw, ch);
                bool sel = m.id == _selectedHero;
                if (GUI.Button(br, m.shortName, sel ? _btnGoldStyle : _btnGlassStyle))
                {
                    _selectedHero = m.id;
                    if (Blend12HeroSwitcher.Instance != null)
                        PositionHeroForShowcase(Blend12HeroSwitcher.Instance);
                }
            }
            y += 4f * (ch + gap) + 8f * uiScale;

            // 3 Skill Preview Cards with Pure-White Custom Icons!
            float skW = (iw - gap * 2f) / 3f;
            float skH = 52f * uiScale;
            DrawHeroSelectSkillPill(new Rect(ix, y, skW, skH), "Z", meta.skill1Name, GetIcon(meta.skill1Icon), meta.accentColor, uiScale);
            DrawHeroSelectSkillPill(new Rect(ix + (skW + gap), y, skW, skH), "C", meta.skill2Name, GetIcon(meta.skill2Icon), meta.accentColor, uiScale);
            DrawHeroSelectSkillPill(new Rect(ix + (skW + gap) * 2f, y, skW, skH), "X", meta.ultName, GetIcon(meta.ultIcon), new Color(1.0f, 0.84f, 0.28f), uiScale);
            y += skH + 10f * uiScale;

            // Bot Difficulty Row + LOCK IN button anchored cleanly at panel bottom!
            float lockH = 40f * uiScale;
            float diffH = 30f * uiScale;
            float lockY = panelR.yMax - 12f * uiScale - lockH;
            float diffY = lockY - diffH - 8f * uiScale;

            float dw = (iw - gap * 2f) / 3f;
            if (GUI.Button(new Rect(ix, diffY, dw, diffH), "AI: CASUAL", difficulty == KalyeahBotDifficulty.Casual ? _btnTealStyle : _btnGlassStyle))
                difficulty = KalyeahBotDifficulty.Casual;
            if (GUI.Button(new Rect(ix + (dw + gap), diffY, dw, diffH), "AI: STANDARD", difficulty == KalyeahBotDifficulty.Standard ? _btnTealStyle : _btnGlassStyle))
                difficulty = KalyeahBotDifficulty.Standard;
            if (GUI.Button(new Rect(ix + (dw + gap) * 2f, diffY, dw, diffH), "AI: PRO", difficulty == KalyeahBotDifficulty.Pro ? _btnCrimsonStyle : _btnGlassStyle))
                difficulty = KalyeahBotDifficulty.Pro;

            if (GUI.Button(new Rect(ix, lockY, iw, lockH), $"LOCK IN {meta.displayName}  ·  PLAY 3v3!", _btnGoldStyle))
            {
                StartSkirmishWithLoading(_selectedHero);
                return;
            }
        }

        private void DrawHeroSelectSkillPill(Rect r, string key, string name, Texture2D icon, Color accent, float uiScale)
        {
            GUI.DrawTexture(r, _glassCardTex);
            GUI.color = accent;
            GUI.DrawTexture(new Rect(r.x, r.y, r.width, 2.5f * uiScale), _whiteTex);
            GUI.color = Color.white;

            float isz = 32f * uiScale;
            Rect ir = new Rect(r.x + 8f * uiScale, r.y + (r.height - isz) * 0.5f + 1f, isz, isz);
            if (icon != null)
                GUI.DrawTexture(ir, icon, ScaleMode.ScaleToFit);
            else
                GUI.Label(ir, key, _centerBoldStyle);

            float tx = ir.xMax + 6f * uiScale;
            GUI.Label(new Rect(tx, r.y + 6f * uiScale, r.xMax - tx - 4f * uiScale, r.height - 10f * uiScale), name, _cardSubStyle);
        }

        private void DrawCountdownOverlay(float uiScale)
        {
            GUI.depth = -35;
            float cx = Screen.width * 0.5f;
            float cy = Screen.height * 0.42f;
            string txt = _countdownTimer > 1.6f ? "3" : (_countdownTimer > 0.8f ? "2" : (_countdownTimer > 0.25f ? "1" : "LABAN!!"));
            GUI.Label(new Rect(cx - 180f * uiScale, cy - 45f * uiScale, 360f * uiScale, 90f * uiScale), txt, _countStyle);
            _centerBoldStyle.normal.textColor = new Color(0.90f, 0.96f, 1f);
            GUI.Label(new Rect(cx - 240f * uiScale, cy + 44f * uiScale, 480f * uiScale, 26f * uiScale),
                $"3v3 SKIRMISH ON BRANCH  ·  FIRST TO {targetScore} KOs", _centerBoldStyle);
        }

        private void DrawKillFeed(Rect safe, float uiScale)
        {
            GUI.depth = -10;
            float topY = (Screen.height - safe.yMax) + 50f * uiScale;
            float rightX = safe.xMax - 12f * uiScale;
            float rowW = 248f * uiScale;
            float rowH = 22f * uiScale;

            for (int i = 0; i < _killFeed.Count; i++)
            {
                var k = _killFeed[i];
                float alpha = Mathf.Clamp01((k.expiresAt - Time.time) * 1.4f);
                Rect r = new Rect(rightX - rowW, topY + i * (rowH + 3f * uiScale), rowW, rowH);
                GUI.color = new Color(0.04f, 0.07f, 0.12f, 0.72f * alpha);
                GUI.DrawTexture(r, _whiteTex);
                GUI.color = k.killerTeam == 0 ? new Color(0.22f, 0.94f, 0.88f, 0.95f * alpha) : new Color(0.98f, 0.30f, 0.30f, 0.95f * alpha);
                GUI.DrawTexture(new Rect(r.xMax - 3f * uiScale, r.y, 3f * uiScale, r.height), _whiteTex);
                GUI.color = new Color(1f, 1f, 1f, alpha);
                GUI.Label(new Rect(r.x + 6f * uiScale, r.y, r.width - 14f * uiScale, r.height), $"{k.killer}  ⚡  {k.victim}", _feedStyle);
            }
            GUI.color = Color.white;
        }

        private void DrawCombatFeedbackOverlays(Rect safe, float uiScale)
        {
            var ctrl = Blend12HeroSwitcher.Instance != null ? Blend12HeroSwitcher.Instance.ActiveController : null;
            if (ctrl == null) return;

            // 1. Subtle crimson screen-edge damage vignette (also pulses gently below 30 HP)
            float lowHpPulse = (ctrl.IsAlive && ctrl.CurrentHp <= 30f) ? (0.18f + 0.10f * Mathf.Sin(Time.time * 6.5f)) : 0f;
            float edgeAlpha = Mathf.Max(ctrl.DamageFlashAlpha * 0.55f, lowHpPulse);
            if (edgeAlpha > 0.01f && _vignetteTex != null)
            {
                GUI.depth = -15;
                GUI.color = new Color(0.92f, 0.14f, 0.16f, edgeAlpha);
                GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), _vignetteTex);
                GUI.color = Color.white;
            }

            // 2. Directional Red Hit-Arc Pointer around center crosshair!
            if (ctrl.HitIndicatorAlpha > 0.02f && ctrl.cameraTransform != null)
            {
                Vector3 toAtk = ctrl.LastHitAttackerPos - ctrl.transform.position;
                toAtk.y = 0f;
                if (toAtk.sqrMagnitude > 0.01f)
                {
                    Vector3 camFwd = ctrl.cameraTransform.forward; camFwd.y = 0f; camFwd.Normalize();
                    Vector3 camRight = ctrl.cameraTransform.right; camRight.y = 0f; camRight.Normalize();
                    float fDot = Vector3.Dot(camFwd, toAtk.normalized);
                    float rDot = Vector3.Dot(camRight, toAtk.normalized);
                    float angDeg = Mathf.Atan2(rDot, fDot) * Mathf.Rad2Deg;

                    float cx = Screen.width * 0.5f;
                    float cy = Screen.height * 0.5f;
                    float rad = 64f * uiScale;
                    Matrix4x4 prevM = GUI.matrix;
                    GUIUtility.RotateAroundPivot(angDeg, new Vector2(cx, cy));
                    GUI.color = new Color(1.0f, 0.22f, 0.22f, ctrl.HitIndicatorAlpha * 0.92f);
                    GUI.DrawTexture(new Rect(cx - 18f * uiScale, cy - rad - 5f * uiScale, 36f * uiScale, 6f * uiScale), _whiteTex);
                    GUI.matrix = prevM;
                    GUI.color = Color.white;
                }
            }

            // 3. Player KO & Respawn Banner
            if (ctrl.IsMatchKnockedOut)
            {
                GUI.depth = -20;
                float cx = Screen.width * 0.5f;
                float cy = Screen.height * 0.44f;
                float bw = 380f * uiScale;
                float bh = 68f * uiScale;
                GUI.DrawTexture(new Rect(cx - bw * 0.5f, cy - bh * 0.5f, bw, bh), _glassDarkTex);
                GUI.color = new Color(0.96f, 0.28f, 0.28f, 0.96f);
                GUI.DrawTexture(new Rect(cx - bw * 0.5f, cy - bh * 0.5f, bw, 3.5f * uiScale), _whiteTex);
                GUI.color = Color.white;
                _centerBoldStyle.normal.textColor = new Color(1.0f, 0.46f, 0.42f);
                GUI.Label(new Rect(cx - bw * 0.5f, cy - bh * 0.5f + 10f * uiScale, bw, 24f * uiScale),
                    $"KNOCKED OUT BY {ctrl.LastEliminatedByLabel}", _centerBoldStyle);
                _centerBoldStyle.normal.textColor = Color.white;
                GUI.Label(new Rect(cx - bw * 0.5f, cy - bh * 0.5f + 36f * uiScale, bw, 22f * uiScale),
                    $"RESPAWNING AT BREAKER SPAWN IN {ctrl.RespawnRemaining:F1}s...", _centerBoldStyle);
            }
        }

        private void DrawMatchOverOverlay(Rect safe, float uiScale)
        {
            GUI.depth = -40;
            GUI.color = new Color(0.03f, 0.05f, 0.09f, 0.62f);
            GUI.DrawTexture(new Rect(0, 0, Screen.width, Screen.height), _whiteTex);
            GUI.color = Color.white;

            bool win = BreakersScore >= KeepersScore;
            float cx = safe.center.x;
            float cy = (Screen.height - safe.center.y);
            float bw = Mathf.Min(safe.width * 0.72f, 520f * uiScale);
            float bh = 270f * uiScale;
            Rect box = new Rect(cx - bw * 0.5f, cy - bh * 0.5f, bw, bh);

            GUI.DrawTexture(box, _glassDarkTex);
            GUI.color = win ? new Color(0.98f, 0.80f, 0.24f, 0.98f) : new Color(0.94f, 0.28f, 0.30f, 0.98f);
            GUI.DrawTexture(new Rect(box.x, box.y, box.width, 5f * uiScale), _whiteTex);
            GUI.color = Color.white;

            _heroTitleStyle.normal.textColor = win ? new Color(1.0f, 0.88f, 0.34f) : new Color(1.0f, 0.44f, 0.42f);
            GUI.Label(new Rect(box.x, box.y + 18f * uiScale, box.width, 52f * uiScale),
                win ? "VICTORY!" : "DEFEAT", _heroTitleStyle);
            _heroTitleStyle.normal.textColor = new Color(1.0f, 0.92f, 0.56f);

            GUI.Label(new Rect(box.x, box.y + 72f * uiScale, box.width, 28f * uiScale),
                $"BREAKERS  {BreakersScore}   —   {KeepersScore}  KEEPERS", _titleSubStyle);

            _centerBoldStyle.normal.textColor = new Color(0.86f, 0.94f, 1f);
            GUI.Label(new Rect(box.x, box.y + 114f * uiScale, box.width, 26f * uiScale),
                $"YOUR STATS:   {PlayerKills} KOs   ·   {PlayerDeaths} DEATHS   ·   {Mathf.RoundToInt(PlayerDamageDealt)} DAMAGE", _centerBoldStyle);

            float pad = 16f * uiScale;
            float gap = 10f * uiScale;
            float btnW = (box.width - pad * 2f - gap * 2f) / 3f;
            float btnH = 42f * uiScale;
            float btnY = box.yMax - pad - btnH;

            if (GUI.Button(new Rect(box.x + pad, btnY, btnW, btnH), "PLAY AGAIN", _btnGoldStyle))
            {
                StartSkirmishWithLoading(_selectedHero);
                return;
            }
            if (GUI.Button(new Rect(box.x + pad + (btnW + gap), btnY, btnW, btnH), "CHANGE HERO", _btnTealStyle))
            {
                EnterHeroSelect();
                return;
            }
            if (GUI.Button(new Rect(box.x + pad + (btnW + gap) * 2f, btnY, btnW, btnH), "SANDBOX", _btnGlassStyle))
            {
                EnterFreeRoamWithLoading();
                return;
            }
        }
    }
}
