#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Kalyeah.Playtest;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

namespace Kalyeah.Editor
{
    /// <summary>
    /// Fully Automated Unity 6 URP Scene Builder for KALYEAH! BLEND Playtest:
    /// - Configures all 232 map textures + 12 character texture sets + prop textures + Valorant minimap
    /// - Wires BLEND_Master_PixarOW_Overhaul LOD0 / MobileLOD1 / LOD2 + all 146 convex UCX_* colliders
    /// - Converts opaque map materials to "KALYEAH/BLEND Soft Toon URP" (preserving transparent water/glass/chalk & emissive Berry Bushes)
    /// - Imports all 12 Final Characters (C01_Narda..C12_Domeng) + SK_Prop_Slingshot (19 synced anims) + SM_Prop_AmmoPouch
    /// - Builds clean Generic AnimatorControllers for all 12 kids & SK_Prop_Slingshot + per-kid LODGroups
    /// - Attaches Slingshot into SOCKET_Slingshot_L and AmmoPouch into SOCKET_AmmoPouch_R
    /// - Places all 12 kids under Blend12HeroSwitcher + copies existing HUD + Valorant Minimap + Target Bots + Golden Pixar Lighting
    /// </summary>
    public static class BlendPlaytestSceneBuilder
    {
        internal const int LAYER_ENVIRONMENT = 8;
        internal const int LAYER_PLAYER = 9;
        internal const int LAYER_MAP_BOUNDARY = 10;
        internal const int LAYER_PROP_COLLIDER = 11;

        private const string MAP_DIR = "Assets/Maps/BLEND";
        private const string MAP_FBX_LOD0 = "Assets/Maps/BLEND/BLEND_Master_PixarOW_Overhaul_Unity.fbx";
        private const string MAP_FBX_LOD1 = "Assets/Maps/BLEND/BLEND_Master_PixarOW_Overhaul_MobileLOD1.fbx";
        private const string MAP_FBX_LOD2 = "Assets/Maps/BLEND/BLEND_Master_PixarOW_Overhaul_LOD2.fbx";
        private const string MAP_MATS_DIR = "Assets/Maps/BLEND/Materials";

        internal const string SLINGSHOT_FBX = "Assets/Props/SM_Prop_Slingshot/SK_Prop_Slingshot_Unity.fbx";
        internal const string SLINGSHOT_ANIMS_DIR = "Assets/Props/SM_Prop_Slingshot/Animations";
        internal const string SLINGSHOT_TEX_DIR = "Assets/Props/SM_Prop_Slingshot/Textures";
        internal const string POUCH_FBX = "Assets/Props/SM_Prop_AmmoPouch/SM_Prop_AmmoPouch_Unity.fbx";
        internal const string POUCH_TEX_DIR = "Assets/Props/SM_Prop_AmmoPouch/Textures";
        internal const string PIKO_TEX_DIR = "Assets/Props/SM_Prop_PikoStone/Textures";

        internal const string CHAR_MATS_DIR = "Assets/Characters/Materials";
        internal const string CHAR_ANIM_CTRL_DIR = "Assets/Characters/Animators";
        private const string SCENE_PATH = "Assets/Scenes/BLEND_Playtest.unity";

        private static readonly string[] LOOPING_CLIP_KEYS =
        {
            "_Idle", "_Walk", "_Run", "_CrouchIdle", "_CrouchWalk", "_FallLoop", "_SlideLoop",
            "_ShootHold", "_ShootLoop", "_KnockoutLoop", "Dance_DinorobongTubo",
            "_Walk_ShootHold", "_Run_ShootHold", "_Crouch_ShootHold", "_CrouchWalk_ShootHold",
            "_Walk_Reload", "_Run_Reload", "_Crouch_Reload", "_CrouchWalk_Reload",
            "_WalkBack", "_StrafeL", "_StrafeR",
            "_WalkBack_ShootHold", "_StrafeL_ShootHold", "_StrafeR_ShootHold",
            "_CrouchWalkBack", "_CrouchStrafeL", "_CrouchStrafeR",
            "_Piko_HoldLoop", "_PitikBulag_HoldLoop", "_Ult_BatoPik_HoldLoop",
            "_Target_BatoPik_ReadyBounce",
            "_Salagubang_HoldLoop", "_Salagubang_PilotLoop", "_TaguTaguan_HideLoop",
            "_Salagubang_ShoulderPerch", "_Salagubang_PalmReady", "_Salagubang_FlyLoop",
            "_SackRace_PrimeIdle", "_LuksongLubid_HoldLoop", "_LuksongLubid_RunHoldLoop",
            "_LuksongBaka_AirAimLoop", "_Sako_PrimeIdle",
            "_Target_LuksongLubid_SnaredSlowLoop", "_Target_LuksongLubid_SnaredHobbleWalk",
            "_Target_LuksongBaka_StunLoop",
            "_PaperPlane_HoldLoop", "_KiteGlide_Loop", "_KiteGlide_BankL", "_KiteGlide_BankR", "_KiteSoar_Loop",
            "_WaterRescue_ChannelLoop", "_WaterSplash_HoldLoop", "_PepperTag_HoldLoop", "_Target_Sili_Frozen",
            "_Jackstone_HoldLoop", "_Kadang_HoldLoop", "_LangitLupa_ChannelLoop", "_Target_Jackstone_OuchSlow",
            "_Gagamba_HoldLoop", "_Tsinelas_HoldLoop", "_Bahay_HoldLoop",
            "_Pog_HoldLoop", "_Plane_HoldLoop", "_Garter_HoldLoop", "_Target_Garter_Tripped",
            "_Racer_HoldLoop", "_Kariling_HoldLoop",
            "_Kwak_HoldLoop", "_Goma_HoldLoop", "_Trumpo_HoldLoop",
            "_Target_Kwak_Tethered", "_Target_Goma_Sleep", "_Target_Trumpo_Dizzy",
            "_Holens_HoldLoop", "_Patintero_HoldLoop", "_Boat_SteerLoop",
            "_Lubid_HoldLoop", "_Kabayo_HoldLoop", "_Kabayo_ChargeLoop",
            "_Target_Lubid_HookedPull", "_Target_Pulbos_Cough"
        };

        [MenuItem("KALYEAH/Build BLEND 12-Kid Playtest Scene")]
        public static void BuildFromMenu()
        {
            BuildSceneInternal();
        }

        public static void BuildFromCLI()
        {
            try
            {
                BuildSceneInternal();
                Debug.Log("[BLEND PLAYTEST BUILDER] === CLI BUILD SUCCEEDED WITH ZERO ERRORS ===");
            }
            catch (Exception ex)
            {
                Debug.LogError($"[BLEND PLAYTEST BUILDER] FATAL ERROR: {ex}");
                EditorApplication.Exit(1);
            }
        }

        private static void BuildSceneInternal()
        {
            Debug.Log("[BLEND PLAYTEST BUILDER] Step 1/7: Configuring Texture Importers...");
            ConfigureAllTextureImporters();

            Debug.Log("[BLEND PLAYTEST BUILDER] Step 2/7: Configuring Map, Character & Prop FBX Importers...");
            ConfigureMapFbxImporters();
            var slingAvatar = ConfigureRigAndAnimFbx(SLINGSHOT_FBX, SLINGSHOT_ANIMS_DIR, "AN_Prop_Slingshot_");
            ConfigureRigAndAnimFbx("Assets/Resources/KardingVFX/SK_Prop_Salagubang.fbx", "Assets/Props/SK_Prop_Salagubang/Animations", "AN_Prop_Salagubang_");
            var charAvatars = new Dictionary<string, Avatar>();
            foreach (var meta in YoungstarRoster.All)
            {
                string fbx = $"Assets/Characters/{meta.folderName}/{meta.folderName}_Unity.fbx";
                string animDir = $"Assets/Characters/{meta.folderName}/Animations";
                charAvatars[meta.folderName] = ConfigureRigAndAnimFbx(fbx, animDir, $"AN_{meta.folderName}_");
            }
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();

            Debug.Log("[BLEND PLAYTEST BUILDER] Step 3/7: Building Character, Prop & Map Materials...");
            EnsureFolder(CHAR_MATS_DIR);
            EnsureFolder(CHAR_ANIM_CTRL_DIR);
            EnsureFolder(MAP_MATS_DIR);

            Material matSlingshot = CreateToonPropMaterial("MAT_Prop_Slingshot", SLINGSHOT_TEX_DIR, "T_Slingshot");
            Material matAmmoPouch = CreateToonPropMaterial("MAT_Prop_AmmoPouch", POUCH_TEX_DIR, "T_AmmoPouch");
            Material matPikoStone = CreatePikoStoneMaterial();
            ConfigureNardaVfxImporters();
            EnsureAlwaysIncludedVfxShaders();
            var charMaterials = new Dictionary<string, Material>();
            foreach (var meta in YoungstarRoster.All)
            {
                charMaterials[meta.folderName] = CreateToonCharMaterial(meta.folderName);
            }

            Debug.Log("[BLEND PLAYTEST BUILDER] Step 4/7: Building UpperBody AvatarMasks & Layered Animator Controllers (Slingshot + Salagubang + All 12 Youngstars)...");
            var slingCtrl = BuildGenericAnimatorController("AC_Prop_Slingshot", SLINGSHOT_ANIMS_DIR, "AN_Prop_Slingshot_", null);
            BuildSalagubangAnimatorController();
            BuildSakoAnimatorController();
            var charCtrls = new Dictionary<string, AnimatorController>();
            foreach (var meta in YoungstarRoster.All)
            {
                string fbxPath = $"Assets/Characters/{meta.folderName}/{meta.folderName}_Unity.fbx";
                GameObject charPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(fbxPath);
                AvatarMask upperMask = BuildUpperBodyMask($"MASK_{meta.folderName}_UpperBody", charPrefab);
                charCtrls[meta.folderName] = BuildGenericAnimatorController(
                    $"AC_{meta.folderName}",
                    $"Assets/Characters/{meta.folderName}/Animations",
                    $"AN_{meta.folderName}_",
                    upperMask);
            }
            AssetDatabase.SaveAssets();

            Debug.Log("[BLEND PLAYTEST BUILDER] Step 5/7: Creating BLEND_Playtest Scene & Wiring Map LOD0/1/2 + 146 UCX Colliders...");
            Scene scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            GameObject mapRoot = BuildBlendMapHierarchy(out Dictionary<string, Vector3> liveAnchors, out float signX, out float signZ);

            // Sync Physics transforms so ground raycasts immediately hit all 146 UCX colliders!
            Physics.SyncTransforms();

            Debug.Log("[BLEND PLAYTEST BUILDER] Step 6/7: Spawning All 12 Youngstars (w/ Slingshot & AmmoPouch) + HUD + Camera + Bots...");
            Vector3 spawnPos = liveAnchors.TryGetValue("ANC_Spawn_Breaker_03", out Vector3 sp)
                ? sp
                : new Vector3(0f, 0f, -35f * signZ);
            Vector3 keeperPos = liveAnchors.TryGetValue("ANC_Spawn_Keeper_03", out Vector3 kp)
                ? kp
                : new Vector3(0f, 0f, 36.6f * signZ);
            Vector3 spawnLook = keeperPos - spawnPos;
            spawnLook.y = 0f;
            float spawnYaw = spawnLook.sqrMagnitude > 0.01f ? Quaternion.LookRotation(spawnLook.normalized, Vector3.up).eulerAngles.y : 0f;

            // Main TPS Camera + AudioListener + URP Additional Camera Data
            GameObject camGo = new GameObject("Main Camera");
            camGo.tag = "MainCamera";
            var cam = camGo.AddComponent<Camera>();
            cam.fieldOfView = 64f;
            cam.nearClipPlane = 0.08f;
            cam.farClipPlane = 950f;
            camGo.AddComponent<AudioListener>();
            var urpCam = camGo.AddComponent<UniversalAdditionalCameraData>();
            urpCam.renderPostProcessing = true;
            urpCam.antialiasing = AntialiasingMode.FastApproximateAntialiasing;

            // Playtest Systems Root (HUD, Minimap, GraphicsManager, VisualStyleSwitcher, MobileControls, HeroSwitcher, BotManager)
            GameObject sysGo = new GameObject("KALYEAH_PlaytestSystems");
            var gfxMgr = sysGo.AddComponent<KalyeahGraphicsSettingsManager>();
            var styleSw = sysGo.AddComponent<KalyeahVisualStyleSwitcher>();
            var minimap = sysGo.AddComponent<KalyeahValorantMinimap>();
            var mobileCtrl = sysGo.AddComponent<MobileTouchControls>();
            var hud = sysGo.AddComponent<PlaytestSceneHUD>();
            var switcher = sysGo.AddComponent<Blend12HeroSwitcher>();
            var botMgr = sysGo.AddComponent<BlendTargetBotManager>();

            hud.mapDisplayName = "BLEND";
            hud.mapSubtitle = "1990s Philippine Barangay · Pixar x Overwatch";
            hud.graphicsManager = gfxMgr;
            hud.visualStyleSwitcher = styleSw;
            hud.valorantMinimap = minimap;

            switcher.hud = hud;
            switcher.minimap = minimap;
            switcher.mobileControls = mobileCtrl;
            switcher.graphicsManager = gfxMgr;
            switcher.heroes = new BlendYoungstarTPSController[12];

            // Build all 12 Playable Youngstars under Youngstars_Roster!
            GameObject rosterRoot = new GameObject("Youngstars_Roster_12");
            GameObject slingPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(SLINGSHOT_FBX);
            GameObject pouchPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(POUCH_FBX);

            for (int i = 0; i < YoungstarRoster.All.Length; i++)
            {
                var meta = YoungstarRoster.All[i];
                var ctrl = SpawnPlayableYoungstar(
                    meta,
                    rosterRoot.transform,
                    spawnPos,
                    spawnYaw,
                    camGo.transform,
                    mobileCtrl,
                    charMaterials[meta.folderName],
                    charCtrls[meta.folderName],
                    slingPrefab,
                    slingCtrl,
                    matSlingshot,
                    pouchPrefab,
                    matAmmoPouch);
                ctrl.gameObject.SetActive(i == 0); // Start with C01_Narda active!
                if (meta.id == YoungstarHeroId.C01_Narda)
                {
                    var nsk = ctrl.gameObject.AddComponent<NardaSkillController>();
                    nsk.tps = ctrl;
                    nsk.pikoStoneMaterial = matPikoStone;
                    ctrl.nardaSkills = nsk;
                }
                else if (meta.id == YoungstarHeroId.C08_Karding)
                {
                    var ksk = ctrl.gameObject.AddComponent<KardingSkillController>();
                    ksk.tps = ctrl;
                    ctrl.kardingSkills = ksk;
                }
                else if (meta.id == YoungstarHeroId.C02_Jumong)
                {
                    var jsk = ctrl.gameObject.AddComponent<JumongSkillController>();
                    jsk.tps = ctrl;
                    ctrl.jumongSkills = jsk;
                }
                else if (meta.id == YoungstarHeroId.C03_Inggo)
                {
                    var isk = ctrl.gameObject.AddComponent<InggoSkillController>();
                    isk.tps = ctrl;
                    ctrl.customSkills = isk;
                }
                else if (meta.id == YoungstarHeroId.C04_Jopay)
                {
                    var jopSk = ctrl.gameObject.AddComponent<JopaySkillController>();
                    jopSk.tps = ctrl;
                    ctrl.customSkills = jopSk;
                }
                else if (meta.id == YoungstarHeroId.C05_Oriang)
                {
                    var oriSk = ctrl.gameObject.AddComponent<OriangSkillController>();
                    oriSk.tps = ctrl;
                    ctrl.customSkills = oriSk;
                }
                else if (meta.id == YoungstarHeroId.C06_Paeng)
                {
                    var paengSk = ctrl.gameObject.AddComponent<PaengSkillController>();
                    paengSk.tps = ctrl;
                    ctrl.customSkills = paengSk;
                }
                else if (meta.id == YoungstarHeroId.C07_Kikay)
                {
                    var kikaySk = ctrl.gameObject.AddComponent<KikaySkillController>();
                    kikaySk.tps = ctrl;
                    ctrl.customSkills = kikaySk;
                }
                else if (meta.id == YoungstarHeroId.C09_Manoy)
                {
                    var manoySk = ctrl.gameObject.AddComponent<ManoySkillController>();
                    manoySk.tps = ctrl;
                    ctrl.customSkills = manoySk;
                }
                else if (meta.id == YoungstarHeroId.C10_Tere)
                {
                    var tereSk = ctrl.gameObject.AddComponent<TereSkillController>();
                    tereSk.tps = ctrl;
                    ctrl.customSkills = tereSk;
                }
                else if (meta.id == YoungstarHeroId.C11_Pamela)
                {
                    var pamelaSk = ctrl.gameObject.AddComponent<PamelaSkillController>();
                    pamelaSk.tps = ctrl;
                    ctrl.customSkills = pamelaSk;
                }
                else if (meta.id == YoungstarHeroId.C12_Domeng)
                {
                    var domengSk = ctrl.gameObject.AddComponent<DomengSkillController>();
                    domengSk.tps = ctrl;
                    ctrl.customSkills = domengSk;
                }
                switcher.heroes[i] = ctrl;
            }

            hud.playerController = switcher.heroes[0];
            minimap.playerController = switcher.heroes[0];
            mobileCtrl.tpsController = switcher.heroes[0];

            // Wire 8 Accurate BLEND Tactical Site Teleports!
            Vector3 B2U(float bx, float by, float bz)
            {
                Vector3 raw = new Vector3(bx * signX, bz, by * signZ);
                if (Physics.Raycast(new Vector3(raw.x, bz + 2.2f, raw.z), Vector3.down, out RaycastHit hit, 5.5f, (1 << LAYER_ENVIRONMENT) | (1 << LAYER_PROP_COLLIDER)))
                    raw.y = hit.point.y + 0.04f;
                return raw;
            }
            float YawToward(Vector3 from, Vector3 to)
            {
                Vector3 d = to - from; d.y = 0f;
                return d.sqrMagnitude > 0.01f ? Quaternion.LookRotation(d.normalized, Vector3.up).eulerAngles.y : 0f;
            }

            Vector3 pMid = B2U(0f, 5.0f, 0.0f);
            Vector3 pBridgeA = liveAnchors.TryGetValue("ANC_Bridge_A_Palengke", out Vector3 ba) ? ba + Vector3.up * 0.05f : B2U(-26.2f, 19.8f, 0f);
            Vector3 pBridgeB = liveAnchors.TryGetValue("ANC_Bridge_B_Plaza94", out Vector3 bb) ? bb + Vector3.up * 0.05f : B2U(26.8f, 19.8f, 0f);
            Vector3 pARafters = B2U(-35.2f, 20.0f, 3.05f);
            Vector3 pBilyaran = B2U(3.2f, -15.5f, 0.0f);
            Vector3 pBHeaven = B2U(18.5f, 22.0f, 3.05f);

            hud.teleports = new[]
            {
                new SpawnWaypoint { label = "Breaker Spawn (South)",   position = spawnPos + Vector3.up * 0.05f, yawDegrees = spawnYaw },
                new SpawnWaypoint { label = "Bridge A · Palengke",     position = pBridgeA, yawDegrees = YawToward(pBridgeA, pMid) },
                new SpawnWaypoint { label = "A-Rafters (2F Overlook)", position = pARafters, yawDegrees = YawToward(pARafters, pBridgeA) },
                new SpawnWaypoint { label = "Mid · Liga '94 Court",    position = pMid, yawDegrees = YawToward(pMid, keeperPos) },
                new SpawnWaypoint { label = "Mid · Bilyaran Strip",    position = pBilyaran, yawDegrees = YawToward(pBilyaran, pMid) },
                new SpawnWaypoint { label = "Bridge B · Plaza '94",    position = pBridgeB, yawDegrees = YawToward(pBridgeB, pMid) },
                new SpawnWaypoint { label = "B-Heaven (2F Balcony)",   position = pBHeaven, yawDegrees = YawToward(pBHeaven, pBridgeB) },
                new SpawnWaypoint { label = "Keeper Spawn (Brgy Hall)",position = keeperPos + Vector3.up * 0.05f, yawDegrees = YawToward(keeperPos, spawnPos) },
            };

            // Pre-spawn 4 Animated Youngstar Target Bots (C02 Jumong right down Breaker Spawn street + Bridge A, Mid, Bridge B!)
            GameObject botsParent = new GameObject("Practice_TargetBots");
            void PlaceBot(Vector3 pos, Vector3 lookAt, YoungstarHeroId heroId, string lbl)
            {
                Vector3 dir = lookAt - pos; dir.y = 0f;
                Quaternion rot = dir.sqrMagnitude > 0.01f ? Quaternion.LookRotation(dir.normalized, Vector3.up) : Quaternion.identity;
                var b = botMgr.SpawnBotAt(pos, rot, lbl);
                b.botHeroId = heroId;
                b.transform.SetParent(botsParent.transform, true);
            }
            Vector3 spawnFwd = (keeperPos - spawnPos); spawnFwd.y = 0f;
            spawnFwd = spawnFwd.sqrMagnitude > 0.01f ? spawnFwd.normalized : Vector3.forward;
            Vector3 spawnBotPos = spawnPos + spawnFwd * 7.2f;
            if (Physics.Raycast(spawnBotPos + Vector3.up * 3.0f, Vector3.down, out RaycastHit sbHit, 8f, (1 << LAYER_ENVIRONMENT) | (1 << LAYER_PROP_COLLIDER)))
                spawnBotPos.y = sbHit.point.y;
            PlaceBot(spawnBotPos, spawnPos, YoungstarHeroId.C02_Jumong, "C02 JUMONG");
            PlaceBot(B2U(-26.2f, 23.0f, 0f), pBridgeA, YoungstarHeroId.C03_Inggo, "C03 INGGO · A");
            PlaceBot(B2U(0.0f, 8.5f, 0f), spawnPos, YoungstarHeroId.C04_Jopay, "C04 JOPAY · MID");
            PlaceBot(B2U(26.8f, 23.0f, 0f), pBridgeB, YoungstarHeroId.C08_Karding, "C08 KARDING · B");

            Debug.Log("[BLEND PLAYTEST BUILDER] Step 7/7: Applying Pixar x Overwatch Golden-Afternoon Lighting & Saving Scene...");
            SetupPixarOWLightingAndVolume();

            EnsureFolder("Assets/Scenes");
            EditorSceneManager.SaveScene(scene, SCENE_PATH);
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(SCENE_PATH, true) };
            AssetDatabase.SaveAssets();

            Debug.Log($"[BLEND PLAYTEST BUILDER] DONE! Saved {SCENE_PATH} with 12 playable Youngstars, BLEND LOD0/1/2, 146 UCX colliders, & copied HUD!");
        }

        internal static void EnsureFolder(string folderPath)
        {
            string[] parts = folderPath.Split('/');
            string cur = parts[0];
            for (int i = 1; i < parts.Length; i++)
            {
                string next = $"{cur}/{parts[i]}";
                if (!AssetDatabase.IsValidFolder(next))
                    AssetDatabase.CreateFolder(cur, parts[i]);
                cur = next;
            }
        }

        internal static void ConfigureAllTextureImporters()
        {
            AssetDatabase.StartAssetEditing();
            try
            {
                string[] guids = AssetDatabase.FindAssets("t:Texture2D", new[] { "Assets/Maps", "Assets/Characters", "Assets/Props", "Assets/Resources" });
                int normCount = 0, linCount = 0, uiCount = 0;
                foreach (string guid in guids)
                {
                    string path = AssetDatabase.GUIDToAssetPath(guid);
                    var imp = AssetImporter.GetAtPath(path) as TextureImporter;
                    if (imp == null) continue;
                    string fn = Path.GetFileNameWithoutExtension(path);
                    bool dirty = false;

                    if (path.StartsWith("Assets/Resources/Minimaps/", StringComparison.OrdinalIgnoreCase) ||
                        path.StartsWith("Assets/Resources/HUDIcons/", StringComparison.OrdinalIgnoreCase))
                    {
                        if (imp.textureType != TextureImporterType.Default) { imp.textureType = TextureImporterType.Default; dirty = true; }
                        if (!imp.alphaIsTransparency) { imp.alphaIsTransparency = true; dirty = true; }
                        if (imp.mipmapEnabled) { imp.mipmapEnabled = false; dirty = true; }
                        if (imp.wrapMode != TextureWrapMode.Clamp) { imp.wrapMode = TextureWrapMode.Clamp; dirty = true; }
                        if (imp.textureCompression != TextureImporterCompression.Uncompressed) { imp.textureCompression = TextureImporterCompression.Uncompressed; dirty = true; }
                        uiCount++;
                    }
                    else if (path.StartsWith("Assets/Resources/UI/", StringComparison.OrdinalIgnoreCase))
                    {
                        if (imp.textureType != TextureImporterType.Default) { imp.textureType = TextureImporterType.Default; dirty = true; }
                        if (imp.mipmapEnabled) { imp.mipmapEnabled = false; dirty = true; }
                        if (imp.npotScale != TextureImporterNPOTScale.None) { imp.npotScale = TextureImporterNPOTScale.None; dirty = true; }
                        if (imp.wrapMode != TextureWrapMode.Clamp) { imp.wrapMode = TextureWrapMode.Clamp; dirty = true; }
                        if (imp.maxTextureSize < 2048) { imp.maxTextureSize = 2048; dirty = true; }
                        uiCount++;
                    }
                    else if (fn.IndexOf("PulboMistPuff", StringComparison.OrdinalIgnoreCase) >= 0)
                    {
                        if (imp.textureType != TextureImporterType.Default) { imp.textureType = TextureImporterType.Default; dirty = true; }
                        if (!imp.alphaIsTransparency) { imp.alphaIsTransparency = true; dirty = true; }
                        if (imp.wrapMode != TextureWrapMode.Clamp) { imp.wrapMode = TextureWrapMode.Clamp; dirty = true; }
                        uiCount++;
                    }
                    else if (fn.EndsWith("_N", StringComparison.OrdinalIgnoreCase) || fn.EndsWith("_Normal", StringComparison.OrdinalIgnoreCase))
                    {
                        if (imp.textureType != TextureImporterType.NormalMap) { imp.textureType = TextureImporterType.NormalMap; dirty = true; }
                        if (imp.sRGBTexture) { imp.sRGBTexture = false; dirty = true; }
                        normCount++;
                    }
                    else if (fn.EndsWith("_R", StringComparison.OrdinalIgnoreCase) ||
                             fn.EndsWith("_AO", StringComparison.OrdinalIgnoreCase) ||
                             fn.EndsWith("_MetallicSmoothness", StringComparison.OrdinalIgnoreCase) ||
                             fn.EndsWith("_ORM", StringComparison.OrdinalIgnoreCase))
                    {
                        if (imp.sRGBTexture) { imp.sRGBTexture = false; dirty = true; }
                        linCount++;
                    }

                    if (dirty) imp.SaveAndReimport();
                }
                Debug.Log($"[BLEND PLAYTEST BUILDER] Configured textures: {normCount} NormalMaps, {linCount} Linear R/AO/MS, {uiCount} HUD/Minimap UI.");
            }
            finally
            {
                AssetDatabase.StopAssetEditing();
            }
        }

        private static void ConfigureMapFbxImporters()
        {
            string[] mapFbxs = { MAP_FBX_LOD0, MAP_FBX_LOD1, MAP_FBX_LOD2 };
            foreach (string path in mapFbxs)
            {
                var imp = AssetImporter.GetAtPath(path) as ModelImporter;
                if (imp == null) continue;
                bool dirty = imp.materialImportMode != ModelImporterMaterialImportMode.ImportStandard ||
                             imp.materialLocation != ModelImporterMaterialLocation.InPrefab ||
                             imp.materialSearch != ModelImporterMaterialSearch.Everywhere ||
                             imp.importAnimation || imp.animationType != ModelImporterAnimationType.None ||
                             imp.importCameras || imp.importLights || !imp.isReadable;
                if (!dirty) continue;
                imp.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
                imp.materialLocation = ModelImporterMaterialLocation.InPrefab;
                imp.materialSearch = ModelImporterMaterialSearch.Everywhere;
                imp.importAnimation = false;
                imp.animationType = ModelImporterAnimationType.None;
                imp.importCameras = false;
                imp.importLights = false;
                imp.isReadable = true;
                imp.SaveAndReimport();
            }

            // Extract LOD0 materials cleanly into Assets/Maps/BLEND/Materials!
            EnsureFolder(MAP_MATS_DIR);
            var subAssets = AssetDatabase.LoadAllAssetsAtPath(MAP_FBX_LOD0);
            var lod0Imp = AssetImporter.GetAtPath(MAP_FBX_LOD0) as ModelImporter;
            var lod1Imp = AssetImporter.GetAtPath(MAP_FBX_LOD1) as ModelImporter;
            var lod2Imp = AssetImporter.GetAtPath(MAP_FBX_LOD2) as ModelImporter;

            var existingRemaps0 = lod0Imp != null ? lod0Imp.GetExternalObjectMap() : new Dictionary<AssetImporter.SourceAssetIdentifier, UnityEngine.Object>();
            bool remapsChanged = false;
            var extractedByName = new Dictionary<string, Material>(StringComparer.OrdinalIgnoreCase);
            foreach (var asset in subAssets)
            {
                if (asset is Material mat)
                {
                    string safeName = string.Join("_", mat.name.Split(Path.GetInvalidFileNameChars()));
                    string matPath = $"{MAP_MATS_DIR}/{safeName}.mat";
                    Material existing = AssetDatabase.LoadAssetAtPath<Material>(matPath);
                    if (existing == null)
                    {
                        Material copy = new Material(mat);
                        AssetDatabase.CreateAsset(copy, matPath);
                        existing = copy;
                        remapsChanged = true;
                    }
                    extractedByName[mat.name] = existing;
                    var id = new AssetImporter.SourceAssetIdentifier(typeof(Material), mat.name);
                    if (!existingRemaps0.TryGetValue(id, out var mapped) || mapped != existing)
                    {
                        lod0Imp?.AddRemap(id, existing);
                        lod1Imp?.AddRemap(id, existing);
                        lod2Imp?.AddRemap(id, existing);
                        remapsChanged = true;
                    }
                }
            }
            if (remapsChanged)
            {
                lod0Imp?.SaveAndReimport();
                lod1Imp?.SaveAndReimport();
                lod2Imp?.SaveAndReimport();
            }

            ConvertExtractedMapMaterials(extractedByName.Values);
        }

        [Serializable]
        private class BlendMatManifestRoot
        {
            public BlendMatManifestEntry[] materials;
        }

        [Serializable]
        private class BlendMatManifestEntry
        {
            public string name;
            public string baseMap;
            public string normalMap;
            public string roughnessMap;
            public string emissionMap;
            public float[] baseColor;
            public float[] emissionColor;
            public float emissionStrength;
            public float metallic;
            public float roughness;
            public float alpha;
            public bool transparent;
            public bool doubleSided;
        }

        private const string MAP_MANIFEST_JSON = "Assets/Maps/BLEND/blend_material_manifest.json";

        private static void ConvertExtractedMapMaterials(IEnumerable<Material> _)
        {
            Shader softToon = Shader.Find("KALYEAH/BLEND Soft Toon URP");
            Shader stylizedWater = Shader.Find("KALYEAH/BLEND Stylized Water URP");
            Shader urpLit = Shader.Find("Universal Render Pipeline/Lit");

            // Load exact Blender shader-graph manifest (409 materials: 208 textured + 201 solid/emissive!)
            var manifestByName = new Dictionary<string, BlendMatManifestEntry>(StringComparer.OrdinalIgnoreCase);
            if (File.Exists(MAP_MANIFEST_JSON))
            {
                var root = JsonUtility.FromJson<BlendMatManifestRoot>(File.ReadAllText(MAP_MANIFEST_JSON));
                if (root != null && root.materials != null)
                {
                    foreach (var e in root.materials)
                    {
                        if (!string.IsNullOrEmpty(e.name))
                            manifestByName[e.name] = e;
                    }
                }
            }

            // Build lookup of all map textures by BOTH filename (with .png) AND stem (without .png)
            var texByFile = new Dictionary<string, Texture2D>(StringComparer.OrdinalIgnoreCase);
            var texByStem = new Dictionary<string, Texture2D>(StringComparer.OrdinalIgnoreCase);
            foreach (string g in AssetDatabase.FindAssets("t:Texture2D", new[] { $"{MAP_DIR}/Textures" }))
            {
                string p = AssetDatabase.GUIDToAssetPath(g);
                var t = AssetDatabase.LoadAssetAtPath<Texture2D>(p);
                if (t == null) continue;
                texByFile[Path.GetFileName(p)] = t;
                texByStem[Path.GetFileNameWithoutExtension(p)] = t;
            }

            Texture2D ResolveTex(string fileName)
            {
                if (string.IsNullOrEmpty(fileName)) return null;
                if (texByFile.TryGetValue(fileName, out var exact)) return exact;
                string stem = Path.GetFileNameWithoutExtension(fileName);
                if (texByStem.TryGetValue(stem, out var byStem)) return byStem;
                return null;
            }

            Texture2D FindPaired(Texture baseTex, string suffix)
            {
                if (baseTex == null) return null;
                string nm = baseTex.name;
                string[] trims = { "_A", "_D", "_C", "_BC", "_Albedo", "_BaseColor" };
                foreach (var tr in trims)
                {
                    if (nm.EndsWith(tr, StringComparison.OrdinalIgnoreCase))
                    {
                        string stem = nm.Substring(0, nm.Length - tr.Length);
                        if (texByStem.TryGetValue(stem + suffix, out var found)) return found;
                    }
                }
                return null;
            }

            // Iterate ALL extracted .mat assets in Assets/Maps/BLEND/Materials!
            int toonCnt = 0, transCnt = 0, texBoundCnt = 0;
            foreach (string g in AssetDatabase.FindAssets("t:Material", new[] { MAP_MATS_DIR }))
            {
                string mp = AssetDatabase.GUIDToAssetPath(g);
                var mat = AssetDatabase.LoadAssetAtPath<Material>(mp);
                if (mat == null) continue;
                string mn = mat.name.ToLowerInvariant();
                if (mn.Contains("ucx_") || mn.Contains("pixarsky")) continue;

                manifestByName.TryGetValue(mat.name, out var entry);

                Texture baseTex = entry != null ? ResolveTex(entry.baseMap) : null;
                if (baseTex == null)
                    baseTex = mat.HasProperty("_BaseMap") ? mat.GetTexture("_BaseMap") : (mat.HasProperty("_MainTex") ? mat.GetTexture("_MainTex") : null);

                Color baseCol = Color.white;
                if (entry != null && entry.baseColor != null && entry.baseColor.Length >= 3)
                {
                    float a = entry.baseColor.Length >= 4 ? entry.baseColor[3] : entry.alpha;
                    baseCol = new Color(entry.baseColor[0], entry.baseColor[1], entry.baseColor[2], Mathf.Clamp01(a));
                }
                else
                {
                    baseCol = mat.HasProperty("_BaseColor") ? mat.GetColor("_BaseColor") : (mat.HasProperty("_Color") ? mat.GetColor("_Color") : Color.white);
                }

                Texture bumpTex = entry != null ? ResolveTex(entry.normalMap) : null;
                if (bumpTex == null) bumpTex = FindPaired(baseTex, "_N");
                if (bumpTex == null && mat.HasProperty("_BumpMap")) bumpTex = mat.GetTexture("_BumpMap");

                Texture roughTex = entry != null ? ResolveTex(entry.roughnessMap) : null;
                if (roughTex == null) roughTex = FindPaired(baseTex, "_R");

                Texture emisTex = entry != null ? ResolveTex(entry.emissionMap) : null;
                if (emisTex == null) emisTex = FindPaired(baseTex, "_E");

                Color emisCol = Color.black;
                if (entry != null && entry.emissionStrength > 0.01f && entry.emissionColor != null && entry.emissionColor.Length >= 3)
                {
                    float s = Mathf.Min(entry.emissionStrength, 3.2f);
                    emisCol = new Color(entry.emissionColor[0] * s, entry.emissionColor[1] * s, entry.emissionColor[2] * s, 1f);
                }

                bool isBerryBush = mn.Contains("berrybush") || mn.Contains("berry_bush");
                if (isBerryBush)
                {
                    if (baseTex == null && texByStem.TryGetValue("T_BerryBush_BC", out var bc)) baseTex = bc;
                    if (bumpTex == null && texByStem.TryGetValue("T_BerryBush_N", out var bn)) bumpTex = bn;
                    if (roughTex == null && texByStem.TryGetValue("T_BerryBush_R", out var br)) roughTex = br;
                    if (emisTex == null && texByStem.TryGetValue("T_BerryBush_E", out var be)) emisTex = be;
                    baseCol = Color.white;
                    emisCol = new Color(2.2f, 1.3f, 2.5f, 1f);
                }

                if (baseTex != null) texBoundCnt++;

                bool isWaterMat = mn.Contains("estero_water") || mn.Contains("fountain_water") ||
                                  mn.Contains("basin_water") || mn.Contains("water_streams");
                if (isWaterMat && stylizedWater != null)
                {
                    mat.shader = stylizedWater;
                    bool isEstero = mn.Contains("estero");
                    bool isStream = mn.Contains("stream");
                    mat.SetColor("_ShallowColor", isEstero
                        ? new Color(0.20f, 0.72f, 0.66f, 0.80f)
                        : (isStream ? new Color(0.55f, 0.94f, 0.98f, 0.72f) : new Color(0.26f, 0.84f, 0.90f, 0.74f)));
                    mat.SetColor("_DeepColor", isEstero
                        ? new Color(0.08f, 0.36f, 0.40f, 0.92f)
                        : new Color(0.10f, 0.48f, 0.66f, 0.88f));
                    mat.SetColor("_FoamColor", new Color(0.94f, 0.99f, 1.0f, 0.96f));
                    mat.SetColor("_SpecColor", new Color(1.0f, 0.95f, 0.82f, 1.0f));
                    mat.SetVector("_FlowDir", isEstero ? new Vector4(0f, 1f, 0f, 0f) : new Vector4(0.35f, 0.85f, 0f, 0f));
                    mat.SetFloat("_WaveSpeed", isStream ? 2.6f : (isEstero ? 1.25f : 1.55f));
                    mat.SetFloat("_WaveAmp", isStream ? 0.008f : (isEstero ? 0.016f : 0.012f));
                    mat.SetFloat("_WaveFreq", isEstero ? 2.1f : 3.2f);
                    mat.SetFloat("_CausticScale", isEstero ? 1.55f : 2.1f);
                    mat.SetFloat("_FoamStrength", isStream ? 0.95f : 0.62f);
                    mat.SetFloat("_SpecPower", 88f);
                    mat.SetFloat("_SpecIntensity", 1.25f);
                    mat.SetFloat("_FresnelPower", 2.4f);
                    EditorUtility.SetDirty(mat);
                    transCnt++;
                    continue;
                }

                bool wantsTrans = (entry != null && entry.transparent) ||
                                  mn.Contains("glass") || mn.Contains("water") || mn.Contains("stream") ||
                                  mn.Contains("estero_water") || mn.Contains("spawn_breaker") ||
                                  mn.Contains("spawn_keeper") || mn.Contains("chalk");

                if (wantsTrans && urpLit != null)
                {
                    mat.shader = urpLit;
                    mat.SetTexture("_BaseMap", baseTex);
                    if (entry != null && entry.alpha < 0.98f) baseCol.a = entry.alpha;
                    mat.SetColor("_BaseColor", baseCol);
                    mat.SetTexture("_BumpMap", bumpTex);
                    mat.SetFloat("_Surface", 1f);
                    mat.SetFloat("_Blend", 0f);
                    mat.SetInt("_SrcBlend", (int)BlendMode.SrcAlpha);
                    mat.SetInt("_DstBlend", (int)BlendMode.OneMinusSrcAlpha);
                    mat.SetInt("_ZWrite", 0);
                    mat.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
                    mat.renderQueue = (int)RenderQueue.Transparent;
                    EditorUtility.SetDirty(mat);
                    transCnt++;
                    continue;
                }

                if (softToon != null)
                {
                    mat.shader = softToon;
                    mat.SetTexture("_BaseMap", baseTex);
                    mat.SetColor("_BaseColor", baseCol);
                    mat.SetTexture("_BumpMap", bumpTex);
                    mat.SetFloat("_BumpScale", bumpTex != null ? 0.34f : 0.0f);
                    mat.SetTexture("_RoughnessMap", roughTex);
                    float smooth = entry != null ? Mathf.Clamp(1.0f - entry.roughness, 0.15f, 0.82f) : 0.40f;
                    mat.SetFloat("_Smoothness", roughTex != null ? 0.84f : smooth);

                    bool isCloud = mn.Contains("cloud");
                    mat.SetFloat("_RampMin", -0.06f);
                    mat.SetFloat("_RampMax", 0.28f);
                    mat.SetColor("_ShadowTint", isCloud ? new Color(0.76f, 0.74f, 0.90f, 1f) : new Color(0.46f, 0.54f, 0.78f, 1f));
                    mat.SetFloat("_AmbientInfluence", 0.42f);
                    mat.SetColor("_SpecColor", new Color(1.0f, 0.95f, 0.86f, 1f));
                    mat.SetFloat("_SpecThreshold", 0.80f);
                    mat.SetFloat("_SpecSmoothness", 0.12f);
                    mat.SetFloat("_SpecIntensity", 0.28f);
                    mat.SetColor("_RimColor", new Color(1.0f, 0.902f, 0.722f, 1f));
                    mat.SetFloat("_RimPower", 3.6f);
                    mat.SetFloat("_RimStrength", isCloud ? 0.08f : 0.18f);
                    mat.SetColor("_GroundBounceColor", new Color(0.72f, 0.62f, 0.66f, 1f));
                    mat.SetFloat("_GroundHeight", 1.6f);
                    mat.SetFloat("_GroundBounceStrength", isCloud ? 0.0f : 0.10f);

                    bool hasEmis = emisTex != null || emisCol.maxColorComponent > 0.01f;
                    if (hasEmis)
                    {
                        mat.SetTexture("_EmissionMap", emisTex);
                        mat.SetColor("_EmissionColor", emisCol.maxColorComponent > 0.01f ? emisCol : Color.white);
                    }
                    else
                    {
                        mat.SetTexture("_EmissionMap", null);
                        mat.SetColor("_EmissionColor", Color.black);
                    }

                    bool doubleSided = isBerryBush || (entry != null && entry.doubleSided) ||
                                       mn.Contains("banderita") || mn.Contains("bunting") ||
                                       mn.Contains("frond") || mn.Contains("palm") || mn.Contains("leaf") ||
                                       mn.Contains("leaves") || mn.Contains("foliage") || mn.Contains("tarp") ||
                                       mn.Contains("banner") || mn.Contains("flag");
                    if (mat.HasProperty("_Cull")) mat.SetFloat("_Cull", doubleSided ? 0f : 2f);

                    EditorUtility.SetDirty(mat);
                    toonCnt++;
                }
            }
            Debug.Log($"[BLEND PLAYTEST BUILDER] Map Materials wired from manifest ({manifestByName.Count} entries): {toonCnt} Soft-Toon URP, {transCnt} Transparent URP Lit, {texBoundCnt} with textures!");
        }

        internal static Avatar ConfigureRigAndAnimFbx(string mainFbxPath, string animDir, string animPrefix)
        {
            // CRITICAL: preserveHierarchy = true on BOTH character & single-root animation FBXs so
            // Unity never collapses C0X_Name_Armature (-90 X) onto the prefab root and lays characters on their backs!
            var mainImp = AssetImporter.GetAtPath(mainFbxPath) as ModelImporter;
            if (mainImp != null)
            {
                bool mainDirty = mainImp.animationType != ModelImporterAnimationType.Generic ||
                                 mainImp.avatarSetup != ModelImporterAvatarSetup.CreateFromThisModel ||
                                 !mainImp.preserveHierarchy ||
                                 mainImp.importAnimation || mainImp.importCameras || mainImp.importLights;
                if (mainDirty)
                {
                    mainImp.animationType = ModelImporterAnimationType.Generic;
                    mainImp.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
                    mainImp.preserveHierarchy = true;
                    mainImp.importAnimation = false;
                    mainImp.importCameras = false;
                    mainImp.importLights = false;
                    mainImp.SaveAndReimport();
                }
            }

            Avatar avatar = AssetDatabase.LoadAllAssetsAtPath(mainFbxPath).OfType<Avatar>().FirstOrDefault();

            if (Directory.Exists(animDir))
            {
                foreach (string file in Directory.GetFiles(animDir, "*.fbx"))
                {
                    string assetPath = file.Replace('\\', '/');
                    var aimp = AssetImporter.GetAtPath(assetPath) as ModelImporter;
                    if (aimp == null) continue;

                    string fn = Path.GetFileNameWithoutExtension(assetPath);
                    bool shouldLoop = LOOPING_CLIP_KEYS.Any(k => fn.EndsWith(k, StringComparison.OrdinalIgnoreCase));

                    var existingClips = aimp.clipAnimations;
                    var defClips = aimp.defaultClipAnimations;
                    bool rangeOk = defClips == null || defClips.Length == 0 ||
                                   (existingClips != null && existingClips.Length > 0 &&
                                    Mathf.Abs(existingClips[0].lastFrame - defClips[0].lastFrame) < 0.5f);
                    bool clipReady = existingClips != null && existingClips.Length > 0 &&
                                     existingClips[0].name == fn && existingClips[0].loopTime == shouldLoop && rangeOk;
                    bool animDirty = aimp.animationType != ModelImporterAnimationType.Generic ||
                                     !aimp.preserveHierarchy ||
                                     (avatar != null && (aimp.avatarSetup != ModelImporterAvatarSetup.CopyFromOther || aimp.sourceAvatar != avatar)) ||
                                     !aimp.importAnimation || !clipReady;
                    if (!animDirty) continue;

                    aimp.animationType = ModelImporterAnimationType.Generic;
                    aimp.preserveHierarchy = true;
                    aimp.avatarSetup = avatar != null ? ModelImporterAvatarSetup.CopyFromOther : ModelImporterAvatarSetup.CreateFromThisModel;
                    if (avatar != null) aimp.sourceAvatar = avatar;
                    aimp.importAnimation = true;
                    aimp.importCameras = false;
                    aimp.importLights = false;

                    var clips = aimp.defaultClipAnimations;
                    if (clips != null && clips.Length > 0)
                    {
                        for (int c = 0; c < clips.Length; c++)
                        {
                            clips[c].name = fn;
                            clips[c].loopTime = shouldLoop;
                            clips[c].lockRootRotation = false;
                            clips[c].lockRootHeightY = false;
                            clips[c].lockRootPositionXZ = false;
                        }
                        aimp.clipAnimations = clips;
                    }
                    aimp.SaveAndReimport();
                }
            }
            return avatar;
        }

        internal static Material CreateToonCharMaterial(string charFolder)
        {
            string matPath = $"{CHAR_MATS_DIR}/MAT_{charFolder}.mat";
            string texDir = $"Assets/Characters/{charFolder}/Textures";
            return CreateToonMaterialCommon(matPath, texDir, $"T_{charFolder}");
        }

        internal static Material CreateToonPropMaterial(string matName, string texDir, string texPrefix)
        {
            string matPath = $"{CHAR_MATS_DIR}/{matName}.mat";
            return CreateToonMaterialCommon(matPath, texDir, texPrefix);
        }

        internal static Material CreatePikoStoneMaterial()
        {
            string matPath = $"{CHAR_MATS_DIR}/MAT_Prop_PikoStone.mat";
            Shader urpLit = Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("KALYEAH/ToonCharacterURP");
            Material mat = AssetDatabase.LoadAssetAtPath<Material>(matPath);
            if (mat == null)
            {
                mat = new Material(urpLit);
                AssetDatabase.CreateAsset(mat, matPath);
            }
            else mat.shader = urpLit;

            Texture2D bc = AssetDatabase.LoadAssetAtPath<Texture2D>($"{PIKO_TEX_DIR}/T_PikoStone_BC.png");
            Texture2D n  = AssetDatabase.LoadAssetAtPath<Texture2D>($"{PIKO_TEX_DIR}/T_PikoStone_N.png");
            Texture2D ao = AssetDatabase.LoadAssetAtPath<Texture2D>($"{PIKO_TEX_DIR}/T_PikoStone_AO.png");
            Texture2D em = AssetDatabase.LoadAssetAtPath<Texture2D>($"{PIKO_TEX_DIR}/T_PikoStone_E.png");
            if (bc != null) mat.SetTexture("_BaseMap", bc);
            // Bright vibrant Cobalt-Blue & Gold readability matching Blender tps_hold_v3_grid.png!
            mat.SetColor("_BaseColor", new Color(1.28f, 1.30f, 1.36f, 1f));
            if (n != null) { mat.SetTexture("_BumpMap", n); mat.SetFloat("_BumpScale", 0.85f); mat.EnableKeyword("_NORMALMAP"); }
            if (ao != null) { mat.SetTexture("_OcclusionMap", ao); mat.SetFloat("_OcclusionStrength", 0.45f); }
            if (em != null)
            {
                mat.SetTexture("_EmissionMap", em);
                mat.SetColor("_EmissionColor", new Color(0.18f, 0.94f, 0.90f, 1f) * 3.8f);
                mat.EnableKeyword("_EMISSION");
            }
            mat.SetFloat("_Smoothness", 0.52f);
            EditorUtility.SetDirty(mat);
            return mat;
        }

        internal static void ConfigureNardaVfxImporters()
        {
            string[] dirs =
            {
                "Assets/Resources/NardaVFX",
                "Assets/Resources/KardingVFX",
                "Assets/Resources/JumongVFX",
                "Assets/Resources/InggoVFX",
                "Assets/Resources/JopayVFX",
                "Assets/Resources/OriangVFX",
                "Assets/Resources/PaengVFX",
                "Assets/Resources/KikayVFX",
                "Assets/Resources/ManoyVFX",
                "Assets/Resources/TereVFX",
                "Assets/Resources/PamelaVFX",
                "Assets/Resources/DomengVFX",
                "Assets/Props/Narda_Skills/VFX_Meshes",
                "Assets/Props/SM_Prop_PikoStone"
            };
            foreach (string d in dirs)
            {
                if (!Directory.Exists(d)) continue;
                foreach (string f in Directory.GetFiles(d, "*.fbx"))
                {
                    string assetPath = f.Replace('\\', '/');
                    var imp = AssetImporter.GetAtPath(assetPath) as ModelImporter;
                    if (imp == null) continue;

                    // Preserve full SkinnedMesh hierarchy on rigged SK_* props (Salagubang, Sako, InflatableHorse)!
                    // Keep embedded animation intact on reused SK_Prop_InflatableHorse.fbx!
                    string fbxStem = Path.GetFileNameWithoutExtension(assetPath);
                    bool isRiggedProp = fbxStem.StartsWith("SK_", StringComparison.OrdinalIgnoreCase);
                    bool keepEmbeddedAnim = fbxStem.Equals("SK_Prop_InflatableHorse", StringComparison.OrdinalIgnoreCase);
                    var wantAnimType = isRiggedProp ? ModelImporterAnimationType.Generic : ModelImporterAnimationType.None;
                    bool wantImportAnim = keepEmbeddedAnim;
                    bool dirty = imp.importAnimation != wantImportAnim || imp.animationType != wantAnimType ||
                                 (isRiggedProp && !imp.preserveHierarchy) ||
                                 imp.importCameras || imp.importLights || !imp.isReadable;
                    if (!dirty) continue;
                    imp.importAnimation = wantImportAnim;
                    imp.animationType = wantAnimType;
                    if (isRiggedProp)
                    {
                        imp.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
                        imp.preserveHierarchy = true;
                    }
                    imp.importCameras = false;
                    imp.importLights = false;
                    imp.isReadable = true;
                    imp.SaveAndReimport();
                }
            }
        }

        internal static void EnsureAlwaysIncludedVfxShaders()
        {
            var gs = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/GraphicsSettings.asset").FirstOrDefault();
            if (gs == null) return;
            var so = new SerializedObject(gs);
            var arr = so.FindProperty("m_AlwaysIncludedShaders");
            if (arr == null || !arr.isArray) return;
            string[] req =
            {
                "KALYEAH/NardaCelVFXURP",
                "KALYEAH/NardaArenaVeilURP",
                "KALYEAH/NardaWispyMistURP",
                "KALYEAH/NardaChalkStrokeURP",
                "KALYEAH/NardaHardLightPrismURP",
                "KALYEAH/NardaSolarBloomURP",
                "KALYEAH/NardaOpticalFlareURP",
                "KALYEAH/NardaV3CrystalVoronoiURP",
                "KALYEAH/NardaV3BanigScrollURP",
                "KALYEAH/NardaV3AstralDomeURP",
                "KALYEAH/NardaV3StreakWaveURP",
                "KALYEAH/NardaV3RiftWallURP",
                "KALYEAH/NardaV5FluffyCloudURP",
                "KALYEAH/NardaV5SoapBubbleURP",
                "KALYEAH/NardaV5DomainStoneURP",
                "KALYEAH/NardaV5DomainCloudURP",
                "KALYEAH/NardaV5DomainSunsetSkyURP",
                "KALYEAH/NardaV5DoodleChalkFillURP",
                "KALYEAH/NardaV5DoodleChalkOutlineURP",
                "KALYEAH/KardingWallRevealURP",
                "KALYEAH/KardingStealthCamoURP",
                "KALYEAH/KardingNaturalVFXURP",
                "KALYEAH/JumongEarthChalkRiftURP",
                "KALYEAH/JumongNaturalMistAuraURP",
                "KALYEAH/PulboToonSmokeURP",
                "KALYEAH/ToonCharacterURP",
                "KALYEAH/BLEND Soft Toon URP",
                "KALYEAH/BLEND Stylized Water URP",
                "BRANCH/Env/StylizedLit",
                "BRANCH/Env/DuskSkybox",
                "BRANCH/Env/Water_V3",
                "BRANCH/Env/Foliage",
                "BRANCH/Env/FakeInteriorWindow",
                "BRANCH/Env/LightShaft",
                "BRANCH/Env/MeshDecal",
                "BRANCH/Env/BridgeRiftSeal_V7",
                "BRANCH/Env/BridgeUnderGlow_V7",
                "BRANCH/Env/RiftBerry_V7",
                "BRANCH/VFX/FountainJet",
                "BRANCH/VFX/BuyBarrier",
                "BRANCH/VFX/BuyBarrier_FloorCrack",
                "Universal Render Pipeline/Lit",
                "Universal Render Pipeline/Unlit",
                "Universal Render Pipeline/Particles/Unlit",
                "Skybox/Procedural",
                "Sprites/Default"
            };
            foreach (string sn in req)
            {
                Shader sh = Shader.Find(sn);
                if (sh == null) continue;
                bool exists = false;
                for (int i = 0; i < arr.arraySize; i++)
                    if (arr.GetArrayElementAtIndex(i).objectReferenceValue == sh) { exists = true; break; }
                if (!exists)
                {
                    int idx = arr.arraySize;
                    arr.InsertArrayElementAtIndex(idx);
                    arr.GetArrayElementAtIndex(idx).objectReferenceValue = sh;
                }
            }
            so.ApplyModifiedProperties();
        }

        private static Material CreateToonMaterialCommon(string matPath, string texDir, string texPrefix)
        {
            Shader toonChar = Shader.Find("KALYEAH/ToonCharacterURP");
            if (toonChar == null) toonChar = Shader.Find("Universal Render Pipeline/Lit");
            Material mat = AssetDatabase.LoadAssetAtPath<Material>(matPath);
            if (mat == null)
            {
                mat = new Material(toonChar);
                AssetDatabase.CreateAsset(mat, matPath);
            }
            else
            {
                mat.shader = toonChar;
            }

            Texture2D albedo = AssetDatabase.LoadAssetAtPath<Texture2D>($"{texDir}/{texPrefix}_Albedo.png");
            Texture2D normal = AssetDatabase.LoadAssetAtPath<Texture2D>($"{texDir}/{texPrefix}_Normal.png");
            Texture2D ao     = AssetDatabase.LoadAssetAtPath<Texture2D>($"{texDir}/{texPrefix}_AO.png");
            Texture2D ms     = AssetDatabase.LoadAssetAtPath<Texture2D>($"{texDir}/{texPrefix}_MetallicSmoothness.png");

            if (albedo != null) mat.SetTexture("_BaseMap", albedo);
            mat.SetColor("_BaseColor", Color.white);

            if (ms != null)
            {
                mat.SetTexture("_MetallicGlossMap", ms);
                if (mat.HasProperty("_UseMetallicGlossMap")) mat.SetFloat("_UseMetallicGlossMap", 1f);
                mat.EnableKeyword("_METALLICSPECGLOSSMAP");
            }
            if (normal != null)
            {
                mat.SetTexture("_BumpMap", normal);
                if (mat.HasProperty("_UseNormalMap")) mat.SetFloat("_UseNormalMap", 1f);
                mat.SetFloat("_BumpScale", 0.72f);
                mat.EnableKeyword("_NORMALMAP");
            }
            if (ao != null)
            {
                mat.SetTexture("_OcclusionMap", ao);
                if (mat.HasProperty("_UseOcclusionMap")) mat.SetFloat("_UseOcclusionMap", 1f);
                mat.SetFloat("_OcclusionStrength", 0.65f);
                mat.EnableKeyword("_OCCLUSIONMAP");
            }

            // Soft Pixar x Overwatch character toon tuning
            if (mat.HasProperty("_CelThreshold")) mat.SetFloat("_CelThreshold", 0.04f);
            if (mat.HasProperty("_CelSmoothness")) mat.SetFloat("_CelSmoothness", 0.055f);
            if (mat.HasProperty("_ShadowTint")) mat.SetColor("_ShadowTint", new Color(0.50f, 0.56f, 0.78f, 1f));
            if (mat.HasProperty("_ShadowStrength")) mat.SetFloat("_ShadowStrength", 0.50f);
            if (mat.HasProperty("_SpecStrength")) mat.SetFloat("_SpecStrength", 0.55f);
            if (mat.HasProperty("_RimColor")) mat.SetColor("_RimColor", new Color(1.0f, 0.94f, 0.78f, 1f));
            if (mat.HasProperty("_RimStrength")) mat.SetFloat("_RimStrength", 0.50f);
            if (mat.HasProperty("_OutlineWidth")) mat.SetFloat("_OutlineWidth", 0.0018f);
            if (mat.HasProperty("_OutlineColor")) mat.SetColor("_OutlineColor", new Color(0.14f, 0.10f, 0.12f, 1f));

            EditorUtility.SetDirty(mat);
            return mat;
        }

        private static AnimationClip LoadClip(string animDir, string prefix, string suffix)
        {
            string path = $"{animDir}/{prefix}{suffix}.fbx";
            if (!File.Exists(path)) return null;
            return AssetDatabase.LoadAllAssetsAtPath(path)
                .OfType<AnimationClip>()
                .FirstOrDefault(c => !c.name.StartsWith("__preview__"));
        }

        internal static AvatarMask BuildUpperBodyMask(string maskName, GameObject modelPrefab)
        {
            string maskPath = $"{CHAR_ANIM_CTRL_DIR}/{maskName}.mask";
            if (AssetDatabase.LoadAssetAtPath<AvatarMask>(maskPath) != null)
                AssetDatabase.DeleteAsset(maskPath);

            var mask = new AvatarMask();
            for (int p = 0; p < (int)AvatarMaskBodyPart.LastBodyPart; p++)
                mask.SetHumanoidBodyPartActive((AvatarMaskBodyPart)p, false);

            var paths = new List<(string path, bool active)>();
            int activeCount = 0;

            void Collect(Transform tr, string prefix, bool underUpperSpine)
            {
                string path = string.IsNullOrEmpty(prefix) ? tr.name : $"{prefix}/{tr.name}";
                string n = tr.name;

                // Keep lower body + secondary cloth/hair/pigtail/cape/bag/skirt/pouch on Base Layer 0
                // so running/walking/crouching keeps its full leg drive and floor-safe cloth/hair drape!
                bool isSecondary =
                    n.StartsWith("cape_", StringComparison.OrdinalIgnoreCase) ||
                    n.StartsWith("hair_", StringComparison.OrdinalIgnoreCase) ||
                    n.StartsWith("pigtail_", StringComparison.OrdinalIgnoreCase) ||
                    n.StartsWith("skirt_", StringComparison.OrdinalIgnoreCase) ||
                    n.StartsWith("bag_", StringComparison.OrdinalIgnoreCase) ||
                    n.Equals("pouch_swing", StringComparison.OrdinalIgnoreCase) ||
                    n.Equals("SOCKET_AmmoPouch_R", StringComparison.OrdinalIgnoreCase);

                bool startsUpper = n.Equals("spine_01", StringComparison.OrdinalIgnoreCase);
                bool inUpper = (underUpperSpine || startsUpper) && !isSecondary;

                paths.Add((path, inUpper));
                if (inUpper) activeCount++;

                for (int i = 0; i < tr.childCount; i++)
                    Collect(tr.GetChild(i), path, inUpper);
            }

            if (modelPrefab != null)
            {
                for (int i = 0; i < modelPrefab.transform.childCount; i++)
                    Collect(modelPrefab.transform.GetChild(i), "", false);
            }

            mask.transformCount = paths.Count;
            for (int i = 0; i < paths.Count; i++)
            {
                mask.SetTransformPath(i, paths[i].path);
                mask.SetTransformActive(i, paths[i].active);
            }

            AssetDatabase.CreateAsset(mask, maskPath);
            EditorUtility.SetDirty(mask);
            Debug.Log($"[BLEND PLAYTEST BUILDER] Built Generic UpperBody Mask {maskName}: {activeCount}/{paths.Count} upper-body bones masked.");
            return mask;
        }

        internal static AnimatorController BuildGenericAnimatorController(string ctrlName, string animDir, string prefix, AvatarMask upperBodyMask)
        {
            string ctrlPath = $"{CHAR_ANIM_CTRL_DIR}/{ctrlName}.controller";
            if (AssetDatabase.LoadAssetAtPath<AnimatorController>(ctrlPath) != null)
                AssetDatabase.DeleteAsset(ctrlPath);

            var ctrl = AnimatorController.CreateAnimatorControllerAtPath(ctrlPath);
            ctrl.AddParameter("Speed", AnimatorControllerParameterType.Float);
            ctrl.AddParameter("MoveX", AnimatorControllerParameterType.Float);
            ctrl.AddParameter("MoveY", AnimatorControllerParameterType.Float);
            ctrl.AddParameter("IsGrounded", AnimatorControllerParameterType.Bool);
            ctrl.AddParameter("IsCrouching", AnimatorControllerParameterType.Bool);
            ctrl.AddParameter("IsCombatReady", AnimatorControllerParameterType.Bool);
            ctrl.AddParameter("IsSliding", AnimatorControllerParameterType.Bool);
            ctrl.AddParameter("IsCharging", AnimatorControllerParameterType.Bool);
            ctrl.AddParameter("IsReloading", AnimatorControllerParameterType.Bool);
            ctrl.AddParameter("IsKnockout", AnimatorControllerParameterType.Bool);
            ctrl.AddParameter("Jump", AnimatorControllerParameterType.Trigger);
            ctrl.AddParameter("SlideJump", AnimatorControllerParameterType.Trigger);
            ctrl.AddParameter("Shoot", AnimatorControllerParameterType.Trigger);
            ctrl.AddParameter("CancelCharge", AnimatorControllerParameterType.Trigger);
            ctrl.AddParameter("Emote", AnimatorControllerParameterType.Trigger);

            var sm = ctrl.layers[0].stateMachine;

            AnimationClip cIdle         = LoadClip(animDir, prefix, "Idle");
            AnimationClip cWalk         = LoadClip(animDir, prefix, "Walk") ?? cIdle;
            AnimationClip cRun          = LoadClip(animDir, prefix, "Run") ?? cWalk;
            AnimationClip cCrouchStart  = LoadClip(animDir, prefix, "CrouchStart") ?? cIdle;
            AnimationClip cCrouchIdle   = LoadClip(animDir, prefix, "CrouchIdle") ?? cIdle;
            AnimationClip cCrouchWalk   = LoadClip(animDir, prefix, "CrouchWalk") ?? cCrouchIdle;
            AnimationClip cCrouchEnd    = LoadClip(animDir, prefix, "CrouchEnd") ?? cIdle;
            AnimationClip cJumpStart    = LoadClip(animDir, prefix, "JumpStart") ?? LoadClip(animDir, prefix, "Jump") ?? cIdle;
            AnimationClip cFallLoop     = LoadClip(animDir, prefix, "FallLoop") ?? cJumpStart;
            AnimationClip cLand         = LoadClip(animDir, prefix, "Land") ?? cIdle;
            AnimationClip cSlideStart   = LoadClip(animDir, prefix, "SlideStart") ?? LoadClip(animDir, prefix, "Slide") ?? cIdle;
            AnimationClip cSlideLoop    = LoadClip(animDir, prefix, "SlideLoop") ?? cSlideStart;
            AnimationClip cSlideEnd     = LoadClip(animDir, prefix, "SlideEnd") ?? cIdle;
            AnimationClip cSlideJump    = LoadClip(animDir, prefix, "SlideJump") ?? cJumpStart;
            AnimationClip cShootCharge  = LoadClip(animDir, prefix, "ShootCharge") ?? cIdle;
            AnimationClip cShootHold    = LoadClip(animDir, prefix, "ShootHold") ?? cShootCharge;
            AnimationClip cShootRelease = LoadClip(animDir, prefix, "ShootRelease") ?? cIdle;
            AnimationClip cReload       = LoadClip(animDir, prefix, "Reload") ?? cIdle;
            AnimationClip cKnockout     = LoadClip(animDir, prefix, "Knockout") ?? cIdle;
            AnimationClip cKnockoutLoop = LoadClip(animDir, prefix, "KnockoutLoop") ?? cKnockout;
            AnimationClip cEmote        = LoadClip(animDir, prefix, "Dance_DinorobongTubo") ?? LoadClip(animDir, prefix, "ShootLoop") ?? cIdle;

            // Bespoke Full-Body Combat-Locomotion Clips (authored in Blender for all 12 kids!)
            AnimationClip cWalkShootCharge   = LoadClip(animDir, prefix, "Walk_ShootCharge") ?? cShootCharge;
            AnimationClip cWalkShootHold     = LoadClip(animDir, prefix, "Walk_ShootHold") ?? cShootHold;
            AnimationClip cWalkShootRelease  = LoadClip(animDir, prefix, "Walk_ShootRelease") ?? cShootRelease;
            AnimationClip cWalkReload        = LoadClip(animDir, prefix, "Walk_Reload") ?? cReload;
            AnimationClip cRunShootCharge    = LoadClip(animDir, prefix, "Run_ShootCharge") ?? cWalkShootCharge;
            AnimationClip cRunShootHold      = LoadClip(animDir, prefix, "Run_ShootHold") ?? cWalkShootHold;
            AnimationClip cRunShootRelease   = LoadClip(animDir, prefix, "Run_ShootRelease") ?? cWalkShootRelease;
            AnimationClip cRunReload         = LoadClip(animDir, prefix, "Run_Reload") ?? cWalkReload;
            AnimationClip cCrouchShootCharge = LoadClip(animDir, prefix, "Crouch_ShootCharge") ?? cShootCharge;
            AnimationClip cCrouchShootHold   = LoadClip(animDir, prefix, "Crouch_ShootHold") ?? cShootHold;
            AnimationClip cCrouchShootRel    = LoadClip(animDir, prefix, "Crouch_ShootRelease") ?? cShootRelease;
            AnimationClip cCrouchReload      = LoadClip(animDir, prefix, "Crouch_Reload") ?? cReload;
            AnimationClip cCrouchWalkHold    = LoadClip(animDir, prefix, "CrouchWalk_ShootHold") ?? cCrouchShootHold;
            AnimationClip cCrouchWalkReload  = LoadClip(animDir, prefix, "CrouchWalk_Reload") ?? cCrouchReload;

            // True 8-Way Aim & Crouch Directional Strafe Clips (phase-locked to Walk & CrouchWalk!)
            AnimationClip cWalkBack          = LoadClip(animDir, prefix, "WalkBack") ?? cWalk;
            AnimationClip cStrafeL           = LoadClip(animDir, prefix, "StrafeL") ?? cWalk;
            AnimationClip cStrafeR           = LoadClip(animDir, prefix, "StrafeR") ?? cWalk;
            AnimationClip cWalkBackHold      = LoadClip(animDir, prefix, "WalkBack_ShootHold") ?? cWalkShootHold;
            AnimationClip cStrafeLHold       = LoadClip(animDir, prefix, "StrafeL_ShootHold") ?? cWalkShootHold;
            AnimationClip cStrafeRHold       = LoadClip(animDir, prefix, "StrafeR_ShootHold") ?? cWalkShootHold;
            AnimationClip cCrouchWalkBack    = LoadClip(animDir, prefix, "CrouchWalkBack") ?? cCrouchWalk;
            AnimationClip cCrouchStrafeL     = LoadClip(animDir, prefix, "CrouchStrafeL") ?? cCrouchWalk;
            AnimationClip cCrouchStrafeR     = LoadClip(animDir, prefix, "CrouchStrafeR") ?? cCrouchWalk;

            BlendTree Make2DDirectionalBlendTree(string btName, (AnimationClip clip, Vector2 pos, float timeScale)[] entries)
            {
                var bt = new BlendTree
                {
                    name = btName,
                    blendType = BlendTreeType.FreeformDirectional2D,
                    blendParameter = "MoveX",
                    blendParameterY = "MoveY",
                    useAutomaticThresholds = false,
                    hideFlags = HideFlags.HideInHierarchy
                };
                AssetDatabase.AddObjectToAsset(bt, ctrl);
                var children = new ChildMotion[entries.Length];
                for (int i = 0; i < entries.Length; i++)
                {
                    children[i] = new ChildMotion
                    {
                        motion = entries[i].clip,
                        position = entries[i].pos,
                        timeScale = entries[i].timeScale,
                        cycleOffset = 0f,
                        mirror = false
                    };
                }
                bt.children = children;
                return bt;
            }

            BlendTree Make1DSpeedBlendTree(string btName, (AnimationClip clip, float threshold, float timeScale)[] entries)
            {
                var bt = new BlendTree
                {
                    name = btName,
                    blendType = BlendTreeType.Simple1D,
                    blendParameter = "Speed",
                    useAutomaticThresholds = false,
                    hideFlags = HideFlags.HideInHierarchy
                };
                AssetDatabase.AddObjectToAsset(bt, ctrl);
                var children = new ChildMotion[entries.Length];
                for (int i = 0; i < entries.Length; i++)
                {
                    children[i] = new ChildMotion
                    {
                        motion = entries[i].clip,
                        threshold = entries[i].threshold,
                        timeScale = entries[i].timeScale,
                        cycleOffset = 0f,
                        mirror = false
                    };
                }
                bt.children = children;
                return bt;
            }

            var sIdle         = sm.AddState("Idle",         new Vector3(240, 0, 0));   sIdle.motion = cIdle;
            var sWalk         = sm.AddState("Walk",         new Vector3(500, -40, 0)); sWalk.motion = cWalk;
            var sAimWalk      = sm.AddState("AimWalk",      new Vector3(500, 15, 0));
            var sRun          = sm.AddState("Run",          new Vector3(740, -40, 0)); sRun.motion = cRun;
            var sCrouchStart  = sm.AddState("CrouchStart",  new Vector3(240, 60, 0));  sCrouchStart.motion = cCrouchStart;
            var sCrouchIdle   = sm.AddState("CrouchIdle",   new Vector3(480, 60, 0));  sCrouchIdle.motion = cCrouchIdle;
            var sCrouchWalk   = sm.AddState("CrouchWalk",   new Vector3(720, 60, 0));
            var sCrouchEnd    = sm.AddState("CrouchEnd",    new Vector3(960, 60, 0));  sCrouchEnd.motion = cCrouchEnd;

            if (upperBodyMask != null)
            {
                sAimWalk.motion = Make2DDirectionalBlendTree("BT_AimStrafe_Stand", new[]
                {
                    (cIdle,     new Vector2( 0f,  0f), 1.0f),
                    (cWalk,     new Vector2( 0f,  1f), 1.0f),
                    (cWalkBack, new Vector2( 0f, -1f), 1.0f),
                    (cStrafeL,  new Vector2(-1f,  0f), 1.0f),
                    (cStrafeR,  new Vector2( 1f,  0f), 1.0f),
                });
                sCrouchWalk.motion = Make2DDirectionalBlendTree("BT_CrouchWalk_2D", new[]
                {
                    (cCrouchIdle,     new Vector2( 0f,  0f), 1.0f),
                    (cCrouchWalk,     new Vector2( 0f,  1f), 1.0f),
                    (cCrouchWalkBack, new Vector2( 0f, -1f), 1.0f),
                    (cCrouchStrafeL,  new Vector2(-1f,  0f), 1.0f),
                    (cCrouchStrafeR,  new Vector2( 1f,  0f), 1.0f),
                });
            }
            else
            {
                sAimWalk.motion = cWalk;
                sCrouchWalk.motion = cCrouchWalk;
            }
            var sJumpStart    = sm.AddState("JumpStart",    new Vector3(240, 140, 0)); sJumpStart.motion = cJumpStart;
            var sFallLoop     = sm.AddState("FallLoop",     new Vector3(480, 140, 0)); sFallLoop.motion = cFallLoop;
            var sLand         = sm.AddState("Land",         new Vector3(720, 140, 0)); sLand.motion = cLand;
            var sSlideStart   = sm.AddState("SlideStart",   new Vector3(240, 240, 0)); sSlideStart.motion = cSlideStart;
            var sSlideLoop    = sm.AddState("SlideLoop",    new Vector3(480, 240, 0)); sSlideLoop.motion = cSlideLoop;
            var sSlideEnd     = sm.AddState("SlideEnd",     new Vector3(720, 240, 0)); sSlideEnd.motion = cSlideEnd;
            var sSlideJump    = sm.AddState("SlideJump",    new Vector3(480, 320, 0)); sSlideJump.motion = cSlideJump;
            var sKnockout     = sm.AddState("Knockout",     new Vector3(240, -340, 0)); sKnockout.motion = cKnockout;
            var sKnockoutLoop = sm.AddState("KnockoutLoop", new Vector3(480, -340, 0)); sKnockoutLoop.motion = cKnockoutLoop;
            var sEmote        = sm.AddState("Emote",        new Vector3(240, -430, 0)); sEmote.motion = cEmote;

            sm.defaultState = sIdle;

            // Base Layer 0: Full-Body Locomotion + True 8-Way Aim Strafe (Idle / Walk / AimWalk / Run / Crouch)
            var t = sIdle.AddTransition(sRun);  t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.Greater, 4.1f, "Speed");
            t = sIdle.AddTransition(sAimWalk);  t.hasExitTime = false; t.duration = 0.10f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCombatReady"); t.AddCondition(AnimatorConditionMode.Greater, 0.22f, "Speed");
            t = sIdle.AddTransition(sWalk);     t.hasExitTime = false; t.duration = 0.12f; t.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");
            t = sWalk.AddTransition(sAimWalk);  t.hasExitTime = false; t.duration = 0.10f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCombatReady");
            t = sWalk.AddTransition(sIdle);     t.hasExitTime = false; t.duration = 0.14f; t.AddCondition(AnimatorConditionMode.Less, 0.20f, "Speed");
            t = sWalk.AddTransition(sRun);      t.hasExitTime = false; t.duration = 0.10f; t.AddCondition(AnimatorConditionMode.Greater, 4.1f, "Speed");
            t = sAimWalk.AddTransition(sRun);   t.hasExitTime = false; t.duration = 0.10f; t.AddCondition(AnimatorConditionMode.Greater, 4.1f, "Speed");
            t = sAimWalk.AddTransition(sWalk);  t.hasExitTime = false; t.duration = 0.12f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsCombatReady"); t.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");
            t = sAimWalk.AddTransition(sIdle);  t.hasExitTime = false; t.duration = 0.12f; t.AddCondition(AnimatorConditionMode.Less, 0.18f, "Speed");
            t = sRun.AddTransition(sAimWalk);   t.hasExitTime = false; t.duration = 0.12f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCombatReady"); t.AddCondition(AnimatorConditionMode.Less, 3.8f, "Speed");
            t = sRun.AddTransition(sWalk);      t.hasExitTime = false; t.duration = 0.14f; t.AddCondition(AnimatorConditionMode.Less, 3.8f, "Speed");
            t = sRun.AddTransition(sIdle);      t.hasExitTime = false; t.duration = 0.14f; t.AddCondition(AnimatorConditionMode.Less, 0.20f, "Speed");

            // Tactical Crouch State Machine (CrouchStart -> CrouchIdle <-> CrouchWalk 2D -> CrouchEnd)
            t = sIdle.AddTransition(sCrouchStart);        t.hasExitTime = false; t.duration = 0.05f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCrouching");
            t = sWalk.AddTransition(sCrouchStart);        t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCrouching");
            t = sAimWalk.AddTransition(sCrouchStart);     t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCrouching");
            t = sRun.AddTransition(sCrouchStart);         t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCrouching"); t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsSliding");
            t = sCrouchStart.AddTransition(sCrouchEnd);   t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsCrouching");
            t = sCrouchStart.AddTransition(sCrouchWalk);  t.hasExitTime = true;  t.exitTime = 0.85f; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");
            t = sCrouchStart.AddTransition(sCrouchIdle);  t.hasExitTime = true;  t.exitTime = 0.85f; t.duration = 0.08f;
            t = sCrouchIdle.AddTransition(sCrouchWalk);   t.hasExitTime = false; t.duration = 0.12f; t.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");
            t = sCrouchWalk.AddTransition(sCrouchIdle);   t.hasExitTime = false; t.duration = 0.14f; t.AddCondition(AnimatorConditionMode.Less, 0.20f, "Speed");
            t = sCrouchIdle.AddTransition(sCrouchEnd);    t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsCrouching");
            t = sCrouchWalk.AddTransition(sCrouchEnd);    t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsCrouching");
            t = sCrouchEnd.AddTransition(sRun);           t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.Greater, 4.1f, "Speed");
            t = sCrouchEnd.AddTransition(sWalk);          t.hasExitTime = true;  t.exitTime = 0.80f; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");
            t = sCrouchEnd.AddTransition(sIdle);          t.hasExitTime = true;  t.exitTime = 0.85f; t.duration = 0.08f;

            // Jump & Fall (including direct Land -> Run / Walk / CrouchWalk momentum recovery!)
            t = sm.AddAnyStateTransition(sJumpStart); t.hasExitTime = false; t.duration = 0.06f; t.canTransitionToSelf = false; t.AddCondition(AnimatorConditionMode.If, 0, "Jump");
            t = sCrouchIdle.AddTransition(sFallLoop); t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsGrounded");
            t = sCrouchWalk.AddTransition(sFallLoop); t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsGrounded");
            t = sJumpStart.AddTransition(sFallLoop);  t.hasExitTime = true;  t.exitTime = 0.72f; t.duration = 0.10f;
            t = sFallLoop.AddTransition(sLand);       t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsGrounded");
            t = sLand.AddTransition(sCrouchWalk);     t.hasExitTime = true;  t.exitTime = 0.65f; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCrouching"); t.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");
            t = sLand.AddTransition(sCrouchIdle);     t.hasExitTime = true;  t.exitTime = 0.75f; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCrouching");
            t = sLand.AddTransition(sRun);            t.hasExitTime = true;  t.exitTime = 0.60f; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.Greater, 4.1f, "Speed");
            t = sLand.AddTransition(sWalk);           t.hasExitTime = true;  t.exitTime = 0.65f; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");
            t = sLand.AddTransition(sIdle);           t.hasExitTime = true;  t.exitTime = 0.78f; t.duration = 0.10f;

            // Tactical Slide & SlideJump (including direct SlideEnd -> Run / Walk!)
            t = sRun.AddTransition(sSlideStart);      t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsSliding");
            t = sWalk.AddTransition(sSlideStart);     t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsSliding");
            t = sAimWalk.AddTransition(sSlideStart);  t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsSliding");
            t = sSlideStart.AddTransition(sSlideLoop);t.hasExitTime = true;  t.exitTime = 0.75f; t.duration = 0.08f;
            t = sSlideLoop.AddTransition(sSlideEnd);  t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsSliding");
            t = sSlideStart.AddTransition(sSlideEnd); t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsSliding");
            t = sSlideEnd.AddTransition(sRun);        t.hasExitTime = true;  t.exitTime = 0.72f; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.Greater, 4.1f, "Speed");
            t = sSlideEnd.AddTransition(sWalk);       t.hasExitTime = true;  t.exitTime = 0.75f; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");
            t = sSlideEnd.AddTransition(sIdle);       t.hasExitTime = true;  t.exitTime = 0.80f; t.duration = 0.10f;
            t = sm.AddAnyStateTransition(sSlideJump); t.hasExitTime = false; t.duration = 0.05f; t.canTransitionToSelf = false; t.AddCondition(AnimatorConditionMode.If, 0, "SlideJump");
            t = sSlideJump.AddTransition(sFallLoop);  t.hasExitTime = true;  t.exitTime = 0.75f; t.duration = 0.10f;

            // Knockout Preview [N]
            t = sIdle.AddTransition(sKnockout);       t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsKnockout");
            t = sWalk.AddTransition(sKnockout);       t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsKnockout");
            t = sAimWalk.AddTransition(sKnockout);    t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsKnockout");
            t = sRun.AddTransition(sKnockout);        t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsKnockout");
            t = sCrouchIdle.AddTransition(sKnockout); t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsKnockout");
            t = sCrouchWalk.AddTransition(sKnockout); t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsKnockout");
            t = sKnockout.AddTransition(sKnockoutLoop); t.hasExitTime = true; t.exitTime = 0.85f; t.duration = 0.08f;
            t = sKnockoutLoop.AddTransition(sIdle);   t.hasExitTime = false; t.duration = 0.14f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsKnockout");
            t = sKnockout.AddTransition(sIdle);       t.hasExitTime = false; t.duration = 0.14f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsKnockout");

            // Emote [H]
            t = sm.AddAnyStateTransition(sEmote);     t.hasExitTime = false; t.duration = 0.10f; t.canTransitionToSelf = false; t.AddCondition(AnimatorConditionMode.If, 0, "Emote");
            t = sEmote.AddTransition(sIdle);          t.hasExitTime = false; t.duration = 0.14f; t.AddCondition(AnimatorConditionMode.Greater, 0.35f, "Speed");
            t = sEmote.AddTransition(sIdle);          t.hasExitTime = true;  t.exitTime = 0.96f; t.duration = 0.14f;

            // =========================================================================
            // Shared Target Skill Reaction States (All 12 Kids) + C01_Narda Caster Skill States!
            // =========================================================================
            if (upperBodyMask != null)
            {
                string[] targetStateNames =
                {
                    "Target_PitikBlinded",
                    "Target_BatoPik_PulledIn",
                    "Target_BatoPik_ReadyBounce",
                    "Target_BatoPik_Throw_Rock",
                    "Target_BatoPik_Throw_Paper",
                    "Target_BatoPik_Throw_Scissors",
                    "Target_BatoPik_TieBounce",
                    "Target_BatoPik_LoseUhOh",
                    "Target_BatoPik_WinCelebrate",
                    "Target_LuksongLubid_SnaredHit",
                    "Target_LuksongLubid_SnaredSlowLoop",
                    "Target_LuksongLubid_SnaredHobbleWalk",
                    "Target_LuksongBaka_StunHit",
                    "Target_LuksongBaka_StunLoop",
                    "Target_Saranggola_MarkedHit",
                    "Target_Sili_Frozen",
                    "Target_Sili_ReviveRise",
                    "Target_Jackstone_OuchSlow",
                    "Target_LangitLupa_LiftRevive",
                    "Target_TumbangPreso_Knockback",
                    "Target_Garter_Tripped",
                    "Target_Kariling_Knockdown",
                    "Target_Kwak_Tethered",
                    "Target_Goma_Sleep",
                    "Target_Trumpo_Dizzy",
                    "Target_Holens_Trip",
                    "Target_Lubid_HookedPull",
                    "Target_Kabayo_SlamKnockback",
                    "Target_Pulbos_Cough",
                };
                for (int i = 0; i < targetStateNames.Length; i++)
                {
                    string sn = targetStateNames[i];
                    AnimationClip cl = LoadClip(animDir, prefix, sn);
                    if (cl == null) continue;
                    var st = sm.AddState(sn, new Vector3(240 + (i % 3) * 230, 440 + (i / 3) * 65, 0));
                    st.motion = cl;
                    if (sn == "Target_PitikBlinded" || sn == "Target_Saranggola_MarkedHit" ||
                        sn == "Target_Sili_ReviveRise" || sn == "Target_LangitLupa_LiftRevive" ||
                        sn == "Target_TumbangPreso_Knockback" || sn == "Target_Kariling_Knockdown" ||
                        sn == "Target_Holens_Trip" || sn == "Target_Kabayo_SlamKnockback")
                    {
                        var trEnd = st.AddTransition(sIdle);
                        trEnd.hasExitTime = true; trEnd.exitTime = 0.96f; trEnd.duration = 0.14f;
                    }
                }

                // Narda V2 Full-Body Movement-Aware Piko & Pitik Bulag States on Layer 0 (100% Blender 2D PBD skirt + legs + hips!)
                string[] nardaFullBodyNames =
                {
                    "Piko_BlinkDepart", "Piko_AirBlinkDepart",
                    "Piko_BlinkArrive", "Piko_BlinkArriveRun",
                    "Piko_RunThrow", "Piko_CrouchThrow", "Piko_AirThrow",
                    "PitikBulag_RunFlickR", "PitikBulag_RunFlickL",
                    "PitikBulag_CrouchFlickR", "PitikBulag_CrouchFlickL",
                    "PitikBulag_AirFlickR", "PitikBulag_AirFlickL",
                    "Ult_BatoPik_RunCastWave", "Ult_BatoPik_AirCastWave"
                };
                for (int i = 0; i < nardaFullBodyNames.Length; i++)
                {
                    string sn = nardaFullBodyNames[i];
                    AnimationClip cl = LoadClip(animDir, prefix, sn);
                    if (cl == null) continue;
                    var st = sm.AddState(sn, new Vector3(240 + (i % 4) * 230, 620 + (i / 4) * 65, 0));
                    st.motion = cl;
                    if (sn == "Piko_BlinkArrive")
                    {
                        var trRun = st.AddTransition(sRun);
                        trRun.hasExitTime = true; trRun.exitTime = 0.85f; trRun.duration = 0.08f; trRun.AddCondition(AnimatorConditionMode.Greater, 3.6f, "Speed");
                        var trWlk = st.AddTransition(sWalk);
                        trWlk.hasExitTime = true; trWlk.exitTime = 0.85f; trWlk.duration = 0.08f; trWlk.AddCondition(AnimatorConditionMode.Greater, 0.20f, "Speed");
                        var trEnd = st.AddTransition(sIdle);
                        trEnd.hasExitTime = true; trEnd.exitTime = 0.92f; trEnd.duration = 0.10f;
                    }
                    else if (sn == "Piko_BlinkArriveRun")
                    {
                        var trRun = st.AddTransition(sRun);
                        trRun.hasExitTime = true; trRun.exitTime = 0.85f; trRun.duration = 0.08f; trRun.AddCondition(AnimatorConditionMode.Greater, 2.2f, "Speed");
                        var trWlk = st.AddTransition(sWalk);
                        trWlk.hasExitTime = true; trWlk.exitTime = 0.85f; trWlk.duration = 0.08f; trWlk.AddCondition(AnimatorConditionMode.Greater, 0.20f, "Speed");
                        var trEnd = st.AddTransition(sIdle);
                        trEnd.hasExitTime = true; trEnd.exitTime = 0.92f; trEnd.duration = 0.10f;
                    }
                    else if (sn == "Piko_RunThrow" || sn == "PitikBulag_RunFlickR" || sn == "PitikBulag_RunFlickL" || sn == "Ult_BatoPik_RunCastWave")
                    {
                        var trRun = st.AddTransition(sRun);
                        trRun.hasExitTime = true; trRun.exitTime = 0.90f; trRun.duration = 0.08f; trRun.AddCondition(AnimatorConditionMode.Greater, 3.6f, "Speed");
                        var trWlk = st.AddTransition(sWalk);
                        trWlk.hasExitTime = true; trWlk.exitTime = 0.90f; trWlk.duration = 0.08f; trWlk.AddCondition(AnimatorConditionMode.Greater, 0.20f, "Speed");
                        var trIdl = st.AddTransition(sIdle);
                        trIdl.hasExitTime = true; trIdl.exitTime = 0.92f; trIdl.duration = 0.10f;
                    }
                    else if (sn == "Piko_CrouchThrow" || sn == "PitikBulag_CrouchFlickR" || sn == "PitikBulag_CrouchFlickL")
                    {
                        var trCw = st.AddTransition(sCrouchWalk);
                        trCw.hasExitTime = true; trCw.exitTime = 0.90f; trCw.duration = 0.08f; trCw.AddCondition(AnimatorConditionMode.If, 0, "IsCrouching"); trCw.AddCondition(AnimatorConditionMode.Greater, 0.20f, "Speed");
                        var trCi = st.AddTransition(sCrouchIdle);
                        trCi.hasExitTime = true; trCi.exitTime = 0.92f; trCi.duration = 0.10f; trCi.AddCondition(AnimatorConditionMode.If, 0, "IsCrouching");
                        var trId = st.AddTransition(sIdle);
                        trId.hasExitTime = true; trId.exitTime = 0.92f; trId.duration = 0.10f;
                    }
                    else if (sn == "Piko_AirThrow" || sn == "PitikBulag_AirFlickR" || sn == "PitikBulag_AirFlickL" || sn == "Ult_BatoPik_AirCastWave")
                    {
                        var trFl = st.AddTransition(sFallLoop);
                        trFl.hasExitTime = true; trFl.exitTime = 0.90f; trFl.duration = 0.08f; trFl.AddCondition(AnimatorConditionMode.IfNot, 0, "IsGrounded");
                        var trLd = st.AddTransition(sLand);
                        trLd.hasExitTime = false; trLd.duration = 0.06f; trLd.AddCondition(AnimatorConditionMode.If, 0, "IsGrounded");
                        var trId = st.AddTransition(sIdle);
                        trId.hasExitTime = true; trId.exitTime = 0.94f; trId.duration = 0.10f;
                    }
                }

                // Standing Full-Body Blender Skill Loops & Casts on Base Layer 0 (with instant Speed > 0.20 exit to Walk/Run while Layer 1 takes over upper body!)
                void WireFullBodyStandingSkill(string eqName, string hdName, string[] castNames, float rowY)
                {
                    var cEq = LoadClip(animDir, prefix, eqName);
                    var cHd = LoadClip(animDir, prefix, hdName);
                    if (cEq == null || cHd == null) return;
                    var stEq = sm.AddState(eqName, new Vector3(240, rowY, 0)); stEq.motion = cEq;
                    var stHd = sm.AddState(hdName, new Vector3(470, rowY, 0)); stHd.motion = cHd;
                    var tr0 = stEq.AddTransition(stHd); tr0.hasExitTime = true; tr0.exitTime = 0.90f; tr0.duration = 0.06f;
                    var trM1 = stEq.AddTransition(sWalk); trM1.hasExitTime = false; trM1.duration = 0.08f; trM1.AddCondition(AnimatorConditionMode.Greater, 0.20f, "Speed");
                    var trM2 = stHd.AddTransition(sRun);  trM2.hasExitTime = false; trM2.duration = 0.08f; trM2.AddCondition(AnimatorConditionMode.Greater, 4.1f, "Speed");
                    var trM3 = stHd.AddTransition(sWalk); trM3.hasExitTime = false; trM3.duration = 0.08f; trM3.AddCondition(AnimatorConditionMode.Greater, 0.20f, "Speed");
                    var trM4 = stHd.AddTransition(sCrouchStart); trM4.hasExitTime = false; trM4.duration = 0.06f; trM4.AddCondition(AnimatorConditionMode.If, 0, "IsCrouching");
                    for (int ci = 0; ci < castNames.Length; ci++)
                    {
                        var cCs = LoadClip(animDir, prefix, castNames[ci]);
                        if (cCs == null) continue;
                        var stCs = sm.AddState(castNames[ci], new Vector3(700 + ci * 220, rowY, 0)); stCs.motion = cCs;
                        var trC1 = stCs.AddTransition(sWalk); trC1.hasExitTime = false; trC1.duration = 0.08f; trC1.AddCondition(AnimatorConditionMode.Greater, 0.20f, "Speed");
                        var trC2 = stCs.AddTransition(sIdle); trC2.hasExitTime = true;  trC2.exitTime = 0.94f; trC2.duration = 0.10f;
                    }
                }
                WireFullBodyStandingSkill("Piko_Equip", "Piko_HoldLoop", new[] { "Piko_Throw" }, 760);
                WireFullBodyStandingSkill("PitikBulag_Equip", "PitikBulag_HoldLoop", new[] { "PitikBulag_FlickR", "PitikBulag_FlickL" }, 830);
                WireFullBodyStandingSkill("Ult_BatoPik_Equip", "Ult_BatoPik_HoldLoop", new[] { "Ult_BatoPik_CastWave" }, 900);

                // =====================================================================
                // C08_Karding Full-Body Skill States on Base Layer 0 (All 18 Blender Clips!)
                // =====================================================================
                WireFullBodyStandingSkill("Salagubang_Equip", "Salagubang_HoldLoop", Array.Empty<string>(), 980);

                var cSalLaunch = LoadClip(animDir, prefix, "Salagubang_Launch");
                var cSalPilot  = LoadClip(animDir, prefix, "Salagubang_PilotLoop");
                var cSalTug    = LoadClip(animDir, prefix, "Salagubang_TugDart");
                var cSalRecall = LoadClip(animDir, prefix, "Salagubang_Recall");
                if (cSalLaunch != null && cSalPilot != null)
                {
                    var stSalLn = sm.AddState("Salagubang_Launch",    new Vector3(240, 1050, 0)); stSalLn.motion = cSalLaunch;
                    var stSalPl = sm.AddState("Salagubang_PilotLoop", new Vector3(470, 1050, 0)); stSalPl.motion = cSalPilot;
                    var trLp = stSalLn.AddTransition(stSalPl); trLp.hasExitTime = true; trLp.exitTime = 0.90f; trLp.duration = 0.08f;
                    if (cSalTug != null)
                    {
                        var stSalTg = sm.AddState("Salagubang_TugDart", new Vector3(700, 1050, 0)); stSalTg.motion = cSalTug;
                        var trTg = stSalTg.AddTransition(stSalPl); trTg.hasExitTime = true; trTg.exitTime = 0.90f; trTg.duration = 0.08f;
                    }
                    if (cSalRecall != null)
                    {
                        var stSalRc = sm.AddState("Salagubang_Recall", new Vector3(930, 1050, 0)); stSalRc.motion = cSalRecall;
                        var trRc = stSalRc.AddTransition(sIdle); trRc.hasExitTime = true; trRc.exitTime = 0.94f; trRc.duration = 0.10f;
                    }
                }

                // Skill 2: Tagu-Taguan Hiding Spot (4 Contextual Wraps -> HideLoop + 5 Reveals!)
                var cHideLoop = LoadClip(animDir, prefix, "TaguTaguan_HideLoop");
                if (cHideLoop != null)
                {
                    var stHideLoop = sm.AddState("TaguTaguan_HideLoop", new Vector3(700, 1130, 0)); stHideLoop.motion = cHideLoop;
                    var trHlRun = stHideLoop.AddTransition(sRun);        trHlRun.hasExitTime = false; trHlRun.duration = 0.10f; trHlRun.AddCondition(AnimatorConditionMode.Greater, 4.1f, "Speed");
                    var trHlWlk = stHideLoop.AddTransition(sWalk);       trHlWlk.hasExitTime = false; trHlWlk.duration = 0.10f; trHlWlk.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");
                    var trHlAir = stHideLoop.AddTransition(sFallLoop);   trHlAir.hasExitTime = false; trHlAir.duration = 0.08f; trHlAir.AddCondition(AnimatorConditionMode.IfNot, 0, "IsGrounded");
                    var trHlSld = stHideLoop.AddTransition(sSlideStart); trHlSld.hasExitTime = false; trHlSld.duration = 0.06f; trHlSld.AddCondition(AnimatorConditionMode.If, 0, "IsSliding");
                    var trHlKo  = stHideLoop.AddTransition(sKnockout);   trHlKo.hasExitTime  = false; trHlKo.duration  = 0.08f; trHlKo.AddCondition(AnimatorConditionMode.If, 0, "IsKnockout");

                    string[] wrapNames = { "TaguTaguan_Wrap", "TaguTaguan_RunBrakeWrap", "TaguTaguan_CrouchWrap", "TaguTaguan_AirLandWrap" };
                    for (int wi = 0; wi < wrapNames.Length; wi++)
                    {
                        var cW = LoadClip(animDir, prefix, wrapNames[wi]);
                        if (cW == null) continue;
                        var stW = sm.AddState(wrapNames[wi], new Vector3(240 + (wi % 2) * 220, 1120 + (wi / 2) * 65, 0));
                        stW.motion = cW;
                        var trW0 = stW.AddTransition(stHideLoop); trW0.hasExitTime = true;  trW0.exitTime = 0.90f; trW0.duration = 0.08f;
                        var trW1 = stW.AddTransition(sWalk);      trW1.hasExitTime = false; trW1.duration = 0.08f; trW1.AddCondition(AnimatorConditionMode.Greater, 0.28f, "Speed");
                        var trW2 = stW.AddTransition(sKnockout);  trW2.hasExitTime = false; trW2.duration = 0.08f; trW2.AddCondition(AnimatorConditionMode.If, 0, "IsKnockout");
                    }

                    string[] revealNames = { "TaguTaguan_RevealMove", "TaguTaguan_RevealWalk", "TaguTaguan_RevealRun", "TaguTaguan_RevealJump", "TaguTaguan_RevealShoot" };
                    for (int ri = 0; ri < revealNames.Length; ri++)
                    {
                        var cR = LoadClip(animDir, prefix, revealNames[ri]);
                        if (cR == null) continue;
                        var stR = sm.AddState(revealNames[ri], new Vector3(240 + ri * 220, 1260, 0));
                        stR.motion = cR;
                        var trR1 = stR.AddTransition(sRun);  trR1.hasExitTime = true; trR1.exitTime = 0.85f; trR1.duration = 0.08f; trR1.AddCondition(AnimatorConditionMode.Greater, 4.1f, "Speed");
                        var trR2 = stR.AddTransition(sWalk); trR2.hasExitTime = true; trR2.exitTime = 0.85f; trR2.duration = 0.08f; trR2.AddCondition(AnimatorConditionMode.Greater, 0.20f, "Speed");
                        var trR3 = stR.AddTransition(sIdle); trR3.hasExitTime = true; trR3.exitTime = 0.92f; trR3.duration = 0.10f;
                    }
                }

                // Ultimate: Seeker's Count (CountAndStomp -> Recover -> Idle!)
                var cUltCount = LoadClip(animDir, prefix, "Ult_SeekersCount_CountAndStomp");
                var cUltRecov = LoadClip(animDir, prefix, "Ult_SeekersCount_Recover");
                if (cUltCount != null)
                {
                    var stUltC = sm.AddState("Ult_SeekersCount_CountAndStomp", new Vector3(240, 1340, 0)); stUltC.motion = cUltCount;
                    if (cUltRecov != null)
                    {
                        var stUltR = sm.AddState("Ult_SeekersCount_Recover", new Vector3(520, 1340, 0)); stUltR.motion = cUltRecov;
                        var trUc = stUltC.AddTransition(stUltR); trUc.hasExitTime = true; trUc.exitTime = 0.94f; trUc.duration = 0.08f;
                        var trUr = stUltR.AddTransition(sIdle);  trUr.hasExitTime = true; trUr.exitTime = 0.92f; trUr.duration = 0.10f;
                    }
                    else
                    {
                        var trUc = stUltC.AddTransition(sIdle); trUc.hasExitTime = true; trUc.exitTime = 0.95f; trUc.duration = 0.10f;
                    }
                }

                // =====================================================================
                // C02_Jumong Full-Body Skill States on Base Layer 0 (All 14 Blender Clips!)
                // =====================================================================
                string[] jumongDashNames = { "SackRace_DashFwd", "SackRace_DashBack", "SackRace_DashLeft", "SackRace_DashRight", "SackRace_Prime", "SackRace_PrimeIdle" };
                for (int ji = 0; ji < jumongDashNames.Length; ji++)
                {
                    var cJd = LoadClip(animDir, prefix, jumongDashNames[ji]);
                    if (cJd == null) continue;
                    var stJd = sm.AddState(jumongDashNames[ji], new Vector3(240 + (ji % 3) * 230, 1430 + (ji / 3) * 65, 0));
                    stJd.motion = cJd;
                }

                WireFullBodyStandingSkill("LuksongLubid_Equip", "LuksongLubid_HoldLoop", new[] { "LuksongLubid_Cast" }, 1570);
                var cRopeRun = LoadClip(animDir, prefix, "LuksongLubid_RunHoldLoop");
                if (cRopeRun != null)
                {
                    var stRopeRun = sm.AddState("LuksongLubid_RunHoldLoop", new Vector3(930, 1570, 0));
                    stRopeRun.motion = cRopeRun;
                }

                string[] jumongUltNames = { "LuksongBaka_VaultLaunch", "LuksongBaka_AirAimLoop", "LuksongBaka_MeteorDive", "LuksongBaka_SlamImpact" };
                for (int ui = 0; ui < jumongUltNames.Length; ui++)
                {
                    var cJu = LoadClip(animDir, prefix, jumongUltNames[ui]);
                    if (cJu == null) continue;
                    var stJu = sm.AddState(jumongUltNames[ui], new Vector3(240 + ui * 230, 1650, 0));
                    stJu.motion = cJu;
                }

                // =====================================================================
                // C03_Inggo Full-Body Skill States on Base Layer 0 (All 13 Blender Clips!)
                // =====================================================================
                WireFullBodyStandingSkill("PaperPlane_Equip", "PaperPlane_HoldLoop", Array.Empty<string>(), 1730);
                var cPpRecoil = LoadClip(animDir, prefix, "PaperPlane_ThrowRecoil");
                if (cPpRecoil != null)
                {
                    var stPpRec = sm.AddState("PaperPlane_ThrowRecoil", new Vector3(700, 1730, 0));
                    stPpRec.motion = cPpRecoil;
                    var trPrEnd = stPpRec.AddTransition(sIdle);
                    trPrEnd.hasExitTime = true; trPrEnd.exitTime = 0.94f; trPrEnd.duration = 0.10f;
                }

                var cKgLaunch = LoadClip(animDir, prefix, "KiteGlide_Launch");
                var cKgLoop   = LoadClip(animDir, prefix, "KiteGlide_Loop");
                var cKgBankL  = LoadClip(animDir, prefix, "KiteGlide_BankL");
                var cKgBankR  = LoadClip(animDir, prefix, "KiteGlide_BankR");
                var cKgLand   = LoadClip(animDir, prefix, "KiteGlide_Land");
                if (cKgLoop != null)
                {
                    var stKgLp = sm.AddState("KiteGlide_Loop", new Vector3(470, 1810, 0)); stKgLp.motion = cKgLoop;
                    if (cKgLaunch != null)
                    {
                        var stKgLn = sm.AddState("KiteGlide_Launch", new Vector3(240, 1810, 0)); stKgLn.motion = cKgLaunch;
                        var trKg = stKgLn.AddTransition(stKgLp); trKg.hasExitTime = true; trKg.exitTime = 0.92f; trKg.duration = 0.08f;
                    }
                    if (cKgBankL != null)
                    {
                        var stKgL = sm.AddState("KiteGlide_BankL", new Vector3(700, 1810, 0)); stKgL.motion = cKgBankL;
                    }
                    if (cKgBankR != null)
                    {
                        var stKgR = sm.AddState("KiteGlide_BankR", new Vector3(930, 1810, 0)); stKgR.motion = cKgBankR;
                    }
                    if (cKgLand != null)
                    {
                        var stKgLd = sm.AddState("KiteGlide_Land", new Vector3(1160, 1810, 0)); stKgLd.motion = cKgLand;
                        var trKgEnd = stKgLd.AddTransition(sIdle); trKgEnd.hasExitTime = true; trKgEnd.exitTime = 0.94f; trKgEnd.duration = 0.10f;
                    }
                }

                var cKsAsc  = LoadClip(animDir, prefix, "KiteSoar_Ascent");
                var cKsLoop = LoadClip(animDir, prefix, "KiteSoar_Loop");
                var cKsThR  = LoadClip(animDir, prefix, "KiteSoar_ThrowR");
                var cKsThF  = LoadClip(animDir, prefix, "KiteSoar_ThrowFinale");
                var cKsLand = LoadClip(animDir, prefix, "KiteSoar_Land");
                if (cKsLoop != null)
                {
                    var stKsLp = sm.AddState("KiteSoar_Loop", new Vector3(470, 1890, 0)); stKsLp.motion = cKsLoop;
                    if (cKsAsc != null)
                    {
                        var stKsAs = sm.AddState("KiteSoar_Ascent", new Vector3(240, 1890, 0)); stKsAs.motion = cKsAsc;
                        var trKs = stKsAs.AddTransition(stKsLp); trKs.hasExitTime = true; trKs.exitTime = 0.92f; trKs.duration = 0.08f;
                    }
                    if (cKsThR != null)
                    {
                        var stKsTr = sm.AddState("KiteSoar_ThrowR", new Vector3(700, 1890, 0)); stKsTr.motion = cKsThR;
                        var trKt = stKsTr.AddTransition(stKsLp); trKt.hasExitTime = true; trKt.exitTime = 0.92f; trKt.duration = 0.08f;
                    }
                    if (cKsThF != null)
                    {
                        var stKsTf = sm.AddState("KiteSoar_ThrowFinale", new Vector3(930, 1890, 0)); stKsTf.motion = cKsThF;
                    }
                    if (cKsLand != null)
                    {
                        var stKsLd = sm.AddState("KiteSoar_Land", new Vector3(1160, 1890, 0)); stKsLd.motion = cKsLand;
                        var trKsEnd = stKsLd.AddTransition(sIdle); trKsEnd.hasExitTime = true; trKsEnd.exitTime = 0.94f; trKsEnd.duration = 0.10f;
                    }
                }

                // =====================================================================
                // C04_Jopay Full-Body Skill States on Base Layer 0 (All 9 Blender Clips!)
                // =====================================================================
                var cWrKneel   = LoadClip(animDir, prefix, "WaterRescue_KneelStart");
                var cWrChannel = LoadClip(animDir, prefix, "WaterRescue_ChannelLoop");
                var cWrFinish  = LoadClip(animDir, prefix, "WaterRescue_FinishRise");
                if (cWrChannel != null)
                {
                    var stWrCh = sm.AddState("WaterRescue_ChannelLoop", new Vector3(470, 1970, 0)); stWrCh.motion = cWrChannel;
                    if (cWrKneel != null)
                    {
                        var stWrKn = sm.AddState("WaterRescue_KneelStart", new Vector3(240, 1970, 0)); stWrKn.motion = cWrKneel;
                        var trWr = stWrKn.AddTransition(stWrCh); trWr.hasExitTime = true; trWr.exitTime = 0.92f; trWr.duration = 0.08f;
                    }
                    if (cWrFinish != null)
                    {
                        var stWrFn = sm.AddState("WaterRescue_FinishRise", new Vector3(700, 1970, 0)); stWrFn.motion = cWrFinish;
                        var trWrEnd = stWrFn.AddTransition(sIdle); trWrEnd.hasExitTime = true; trWrEnd.exitTime = 0.94f; trWrEnd.duration = 0.10f;
                    }
                }

                WireFullBodyStandingSkill("WaterSplash_Equip", "WaterSplash_HoldLoop", new[] { "WaterSplash_Cast" }, 2050);

                WireFullBodyStandingSkill("PepperTag_Equip", "PepperTag_HoldLoop", Array.Empty<string>(), 2130);
                var cPtLunge = LoadClip(animDir, prefix, "PepperTag_LungeTag");
                if (cPtLunge != null)
                {
                    var stPtLn = sm.AddState("PepperTag_LungeTag", new Vector3(700, 2130, 0));
                    stPtLn.motion = cPtLunge;
                    var trPtEnd = stPtLn.AddTransition(sIdle);
                    trPtEnd.hasExitTime = true; trPtEnd.exitTime = 0.94f; trPtEnd.duration = 0.10f;
                }

                // =====================================================================
                // C05_Oriang Full-Body Skill States on Base Layer 0 (All 9 Blender Clips!)
                // =====================================================================
                WireFullBodyStandingSkill("Jackstone_Equip", "Jackstone_HoldLoop", new[] { "Jackstone_Cast" }, 2210);
                WireFullBodyStandingSkill("Kadang_Equip", "Kadang_HoldLoop", new[] { "Kadang_ClapCast" }, 2290);

                var cLlStart   = LoadClip(animDir, prefix, "LangitLupa_Start");
                var cLlChannel = LoadClip(animDir, prefix, "LangitLupa_ChannelLoop");
                var cLlFinish  = LoadClip(animDir, prefix, "LangitLupa_Finish");
                if (cLlChannel != null)
                {
                    var stLlCh = sm.AddState("LangitLupa_ChannelLoop", new Vector3(470, 2370, 0)); stLlCh.motion = cLlChannel;
                    if (cLlStart != null)
                    {
                        var stLlSt = sm.AddState("LangitLupa_Start", new Vector3(240, 2370, 0)); stLlSt.motion = cLlStart;
                        var trLl = stLlSt.AddTransition(stLlCh); trLl.hasExitTime = true; trLl.exitTime = 0.92f; trLl.duration = 0.08f;
                    }
                    if (cLlFinish != null)
                    {
                        var stLlFn = sm.AddState("LangitLupa_Finish", new Vector3(700, 2370, 0)); stLlFn.motion = cLlFinish;
                        var trLlEnd = stLlFn.AddTransition(sIdle); trLlEnd.hasExitTime = true; trLlEnd.exitTime = 0.94f; trLlEnd.duration = 0.10f;
                    }
                }

                // =====================================================================
                // C06_Paeng Full-Body Skill States on Base Layer 0 (All 9 Blender Clips!)
                // =====================================================================
                WireFullBodyStandingSkill("Gagamba_Equip",  "Gagamba_HoldLoop",  Array.Empty<string>(), 2450);
                var cGgPlace = LoadClip(animDir, prefix, "Gagamba_Place");
                if (cGgPlace != null)
                {
                    var stGgPl = sm.AddState("Gagamba_Place", new Vector3(700, 2450, 0));
                    stGgPl.motion = cGgPlace;
                    var trGgEnd = stGgPl.AddTransition(sIdle);
                    trGgEnd.hasExitTime = true; trGgEnd.exitTime = 0.94f; trGgEnd.duration = 0.10f;
                }

                WireFullBodyStandingSkill("Tsinelas_Equip", "Tsinelas_HoldLoop", Array.Empty<string>(), 2530);
                var cTsThrow = LoadClip(animDir, prefix, "Tsinelas_Throw");
                if (cTsThrow != null)
                {
                    var stTsTh = sm.AddState("Tsinelas_Throw", new Vector3(700, 2530, 0));
                    stTsTh.motion = cTsThrow;
                    var trTsEnd = stTsTh.AddTransition(sIdle);
                    trTsEnd.hasExitTime = true; trTsEnd.exitTime = 0.94f; trTsEnd.duration = 0.10f;
                }

                WireFullBodyStandingSkill("Bahay_Equip",    "Bahay_HoldLoop",    Array.Empty<string>(), 2610);
                var cBhBuild = LoadClip(animDir, prefix, "Bahay_BuildCast");
                if (cBhBuild != null)
                {
                    var stBhBd = sm.AddState("Bahay_BuildCast", new Vector3(700, 2610, 0));
                    stBhBd.motion = cBhBuild;
                    var trBhEnd = stBhBd.AddTransition(sIdle);
                    trBhEnd.hasExitTime = true; trBhEnd.exitTime = 0.94f; trBhEnd.duration = 0.10f;
                }

                // =====================================================================
                // C07_Kikay Full-Body Skill States on Base Layer 0 (All 9 Blender Clips!)
                // =====================================================================
                WireFullBodyStandingSkill("Pog_Equip",    "Pog_HoldLoop",    Array.Empty<string>(), 2690);
                var cPogFlip = LoadClip(animDir, prefix, "Pog_FlipCast");
                if (cPogFlip != null)
                {
                    var stPogFl = sm.AddState("Pog_FlipCast", new Vector3(700, 2690, 0));
                    stPogFl.motion = cPogFlip;
                    var trPogEnd = stPogFl.AddTransition(sIdle);
                    trPogEnd.hasExitTime = true; trPogEnd.exitTime = 0.94f; trPogEnd.duration = 0.10f;
                }

                WireFullBodyStandingSkill("Plane_Equip",  "Plane_HoldLoop",  Array.Empty<string>(), 2770);
                var cPlnThrow = LoadClip(animDir, prefix, "Plane_Throw");
                if (cPlnThrow != null)
                {
                    var stPlnTh = sm.AddState("Plane_Throw", new Vector3(700, 2770, 0));
                    stPlnTh.motion = cPlnThrow;
                    var trPlnEnd = stPlnTh.AddTransition(sIdle);
                    trPlnEnd.hasExitTime = true; trPlnEnd.exitTime = 0.94f; trPlnEnd.duration = 0.10f;
                }

                WireFullBodyStandingSkill("Garter_Equip", "Garter_HoldLoop", Array.Empty<string>(), 2850);
                var cGrtPlant = LoadClip(animDir, prefix, "Garter_PlantCast");
                if (cGrtPlant != null)
                {
                    var stGrtPl = sm.AddState("Garter_PlantCast", new Vector3(700, 2850, 0));
                    stGrtPl.motion = cGrtPlant;
                    var trGrtEnd = stGrtPl.AddTransition(sIdle);
                    trGrtEnd.hasExitTime = true; trGrtEnd.exitTime = 0.94f; trGrtEnd.duration = 0.10f;
                }

                // =====================================================================
                // C09_Manoy Full-Body Skill States on Base Layer 0 (All 7 Blender Clips!)
                // =====================================================================
                WireFullBodyStandingSkill("Racer_Equip", "Racer_HoldLoop", Array.Empty<string>(), 2930);
                var cRcrLaunch = LoadClip(animDir, prefix, "Racer_Launch");
                if (cRcrLaunch != null)
                {
                    var stRcrLn = sm.AddState("Racer_Launch", new Vector3(700, 2930, 0));
                    stRcrLn.motion = cRcrLaunch;
                    var trRcrEnd = stRcrLn.AddTransition(sIdle);
                    trRcrEnd.hasExitTime = true; trRcrEnd.exitTime = 0.94f; trRcrEnd.duration = 0.10f;
                }

                var cTayaCast = LoadClip(animDir, prefix, "TayaBuff_Cast");
                if (cTayaCast != null)
                {
                    var stTaya = sm.AddState("TayaBuff_Cast", new Vector3(240, 3010, 0));
                    stTaya.motion = cTayaCast;
                    var trTayaRun = stTaya.AddTransition(sRun);
                    trTayaRun.hasExitTime = false; trTayaRun.duration = 0.08f; trTayaRun.AddCondition(AnimatorConditionMode.Greater, 4.1f, "Speed");
                    var trTayaWlk = stTaya.AddTransition(sWalk);
                    trTayaWlk.hasExitTime = false; trTayaWlk.duration = 0.08f; trTayaWlk.AddCondition(AnimatorConditionMode.Greater, 0.20f, "Speed");
                    var trTayaCr = stTaya.AddTransition(sCrouchStart);
                    trTayaCr.hasExitTime = false; trTayaCr.duration = 0.06f; trTayaCr.AddCondition(AnimatorConditionMode.If, 0, "IsCrouching");
                    var trTayaEnd = stTaya.AddTransition(sIdle);
                    trTayaEnd.hasExitTime = true; trTayaEnd.exitTime = 0.94f; trTayaEnd.duration = 0.10f;
                }

                WireFullBodyStandingSkill("Kariling_Equip", "Kariling_HoldLoop", Array.Empty<string>(), 3090);
                var cKarPush = LoadClip(animDir, prefix, "Kariling_PushCast");
                if (cKarPush != null)
                {
                    var stKarPs = sm.AddState("Kariling_PushCast", new Vector3(700, 3090, 0));
                    stKarPs.motion = cKarPush;
                    var trKarEnd = stKarPs.AddTransition(sIdle);
                    trKarEnd.hasExitTime = true; trKarEnd.exitTime = 0.94f; trKarEnd.duration = 0.10f;
                }

                // =====================================================================
                // C10_Tere Full-Body Skill States on Base Layer 0 (All 9 Blender Clips!)
                // =====================================================================
                WireFullBodyStandingSkill("Kwak_Equip", "Kwak_HoldLoop", Array.Empty<string>(), 3170);
                var cKwakToss = LoadClip(animDir, prefix, "Kwak_TossCast");
                if (cKwakToss != null)
                {
                    var stKwakTs = sm.AddState("Kwak_TossCast", new Vector3(700, 3170, 0));
                    stKwakTs.motion = cKwakToss;
                    var trKwakEnd = stKwakTs.AddTransition(sIdle);
                    trKwakEnd.hasExitTime = true; trKwakEnd.exitTime = 0.94f; trKwakEnd.duration = 0.10f;
                }

                WireFullBodyStandingSkill("Goma_Equip", "Goma_HoldLoop", Array.Empty<string>(), 3250);
                var cGomaFlick = LoadClip(animDir, prefix, "Goma_FlickCast");
                if (cGomaFlick != null)
                {
                    var stGomaFl = sm.AddState("Goma_FlickCast", new Vector3(700, 3250, 0));
                    stGomaFl.motion = cGomaFlick;
                    var trGomaEnd = stGomaFl.AddTransition(sIdle);
                    trGomaEnd.hasExitTime = true; trGomaEnd.exitTime = 0.94f; trGomaEnd.duration = 0.10f;
                }

                WireFullBodyStandingSkill("Trumpo_Equip", "Trumpo_HoldLoop", Array.Empty<string>(), 3330);
                var cTrumpoSpin = LoadClip(animDir, prefix, "Trumpo_SpinCast");
                if (cTrumpoSpin != null)
                {
                    var stTrumpoSp = sm.AddState("Trumpo_SpinCast", new Vector3(700, 3330, 0));
                    stTrumpoSp.motion = cTrumpoSpin;
                    var trTrumpoEnd = stTrumpoSp.AddTransition(sIdle);
                    trTrumpoEnd.hasExitTime = true; trTrumpoEnd.exitTime = 0.94f; trTrumpoEnd.duration = 0.10f;
                }

                // =====================================================================
                // C11_Pamela Full-Body Skill States on Base Layer 0 (All 9 Blender Clips!)
                // =====================================================================
                WireFullBodyStandingSkill("Holens_Equip", "Holens_HoldLoop", Array.Empty<string>(), 3410);
                var cHolensSpill = LoadClip(animDir, prefix, "Holens_SpillCast");
                if (cHolensSpill != null)
                {
                    var stHolensSp = sm.AddState("Holens_SpillCast", new Vector3(700, 3410, 0));
                    stHolensSp.motion = cHolensSpill;
                    var trHolensEnd = stHolensSp.AddTransition(sIdle);
                    trHolensEnd.hasExitTime = true; trHolensEnd.exitTime = 0.94f; trHolensEnd.duration = 0.10f;
                }

                WireFullBodyStandingSkill("Patintero_Equip", "Patintero_HoldLoop", Array.Empty<string>(), 3490);
                var cPatDraw = LoadClip(animDir, prefix, "Patintero_DrawCast");
                if (cPatDraw != null)
                {
                    var stPatDr = sm.AddState("Patintero_DrawCast", new Vector3(700, 3490, 0));
                    stPatDr.motion = cPatDraw;
                    var trPatEnd = stPatDr.AddTransition(sIdle);
                    trPatEnd.hasExitTime = true; trPatEnd.exitTime = 0.94f; trPatEnd.duration = 0.10f;
                }

                var cBoatEquip  = LoadClip(animDir, prefix, "Boat_Equip");
                var cBoatLaunch = LoadClip(animDir, prefix, "Boat_Launch");
                var cBoatSteer  = LoadClip(animDir, prefix, "Boat_SteerLoop");
                if (cBoatEquip != null)
                {
                    var stBtEq = sm.AddState("Boat_Equip", new Vector3(240, 3570, 0));
                    stBtEq.motion = cBoatEquip;
                    var trBtRun = stBtEq.AddTransition(sRun);
                    trBtRun.hasExitTime = false; trBtRun.duration = 0.08f; trBtRun.AddCondition(AnimatorConditionMode.Greater, 4.1f, "Speed");
                    var trBtWlk = stBtEq.AddTransition(sWalk);
                    trBtWlk.hasExitTime = false; trBtWlk.duration = 0.08f; trBtWlk.AddCondition(AnimatorConditionMode.Greater, 0.20f, "Speed");
                    var trBtCr = stBtEq.AddTransition(sCrouchStart);
                    trBtCr.hasExitTime = false; trBtCr.duration = 0.06f; trBtCr.AddCondition(AnimatorConditionMode.If, 0, "IsCrouching");
                }
                if (cBoatSteer != null)
                {
                    var stBtSt = sm.AddState("Boat_SteerLoop", new Vector3(700, 3570, 0));
                    stBtSt.motion = cBoatSteer;
                    if (cBoatLaunch != null)
                    {
                        var stBtLn = sm.AddState("Boat_Launch", new Vector3(470, 3570, 0));
                        stBtLn.motion = cBoatLaunch;
                        var trBtToSteer = stBtLn.AddTransition(stBtSt);
                        trBtToSteer.hasExitTime = true; trBtToSteer.exitTime = 0.90f; trBtToSteer.duration = 0.08f;
                    }
                }
                else if (cBoatLaunch != null)
                {
                    var stBtLn = sm.AddState("Boat_Launch", new Vector3(470, 3570, 0));
                    stBtLn.motion = cBoatLaunch;
                    var trBtEnd = stBtLn.AddTransition(sIdle);
                    trBtEnd.hasExitTime = true; trBtEnd.exitTime = 0.94f; trBtEnd.duration = 0.10f;
                }

                // =====================================================================
                // C12_Domeng Full-Body Skill States on Base Layer 0 (All 9 Blender Clips!)
                // =====================================================================
                WireFullBodyStandingSkill("Lubid_Equip", "Lubid_HoldLoop", Array.Empty<string>(), 3650);
                var cLubidThrow = LoadClip(animDir, prefix, "Lubid_ThrowPull");
                if (cLubidThrow != null)
                {
                    var stLubTh = sm.AddState("Lubid_ThrowPull", new Vector3(700, 3650, 0));
                    stLubTh.motion = cLubidThrow;
                    var trLubEnd = stLubTh.AddTransition(sIdle);
                    trLubEnd.hasExitTime = true; trLubEnd.exitTime = 0.94f; trLubEnd.duration = 0.10f;
                }

                // Skill 2 Kabayo-Kabayuhan: mounted straddle states stay on Layer 0 (no Walk override through horse belly!)
                var cKabEq     = LoadClip(animDir, prefix, "Kabayo_Equip");
                var cKabHold   = LoadClip(animDir, prefix, "Kabayo_HoldLoop");
                var cKabCharge = LoadClip(animDir, prefix, "Kabayo_ChargeLoop");
                var cKabSlam   = LoadClip(animDir, prefix, "Kabayo_SlamImpact");
                if (cKabEq != null && cKabHold != null)
                {
                    var stKabEq = sm.AddState("Kabayo_Equip",    new Vector3(240, 3730, 0)); stKabEq.motion = cKabEq;
                    var stKabHd = sm.AddState("Kabayo_HoldLoop", new Vector3(470, 3730, 0)); stKabHd.motion = cKabHold;
                    var trKabHold = stKabEq.AddTransition(stKabHd);
                    trKabHold.hasExitTime = true; trKabHold.exitTime = 0.90f; trKabHold.duration = 0.06f;
                }
                if (cKabCharge != null)
                {
                    var stKabCh = sm.AddState("Kabayo_ChargeLoop", new Vector3(700, 3730, 0));
                    stKabCh.motion = cKabCharge;
                }
                if (cKabSlam != null)
                {
                    var stKabSl = sm.AddState("Kabayo_SlamImpact", new Vector3(930, 3730, 0));
                    stKabSl.motion = cKabSlam;
                    var trKabSlEnd = stKabSl.AddTransition(sIdle);
                    trKabSlEnd.hasExitTime = true; trKabSlEnd.exitTime = 0.94f; trKabSlEnd.duration = 0.10f;
                }

                // Ultimate Pulbos: movement-aware Equip + full-body overhead UltShakeCast!
                var cPulEq   = LoadClip(animDir, prefix, "Pulbos_Equip");
                var cPulCast = LoadClip(animDir, prefix, "Pulbos_UltShakeCast");
                if (cPulEq != null)
                {
                    var stPulEq = sm.AddState("Pulbos_Equip", new Vector3(240, 3810, 0));
                    stPulEq.motion = cPulEq;
                    var trPulRun = stPulEq.AddTransition(sRun);
                    trPulRun.hasExitTime = false; trPulRun.duration = 0.08f; trPulRun.AddCondition(AnimatorConditionMode.Greater, 4.1f, "Speed");
                    var trPulWlk = stPulEq.AddTransition(sWalk);
                    trPulWlk.hasExitTime = false; trPulWlk.duration = 0.08f; trPulWlk.AddCondition(AnimatorConditionMode.Greater, 0.20f, "Speed");
                    var trPulCr = stPulEq.AddTransition(sCrouchStart);
                    trPulCr.hasExitTime = false; trPulCr.duration = 0.06f; trPulCr.AddCondition(AnimatorConditionMode.If, 0, "IsCrouching");
                }
                if (cPulCast != null)
                {
                    var stPulCs = sm.AddState("Pulbos_UltShakeCast", new Vector3(470, 3810, 0));
                    stPulCs.motion = cPulCast;
                    var trPulEnd = stPulCs.AddTransition(sIdle);
                    trPulEnd.hasExitTime = true; trPulEnd.exitTime = 0.94f; trPulEnd.duration = 0.10f;
                }
            }

            // =========================================================================
            // Base Layer 0 Full-Body Combat-Locomotion BlendTrees (Standing / Walk / Run / Crouch / CrouchWalk)
            // 100% bespoke Blender full-body clips — zero frozen legs, zero stiff torso!
            // =========================================================================
            if (upperBodyMask != null)
            {
                var btShootChargeStand = Make1DSpeedBlendTree("BT_ShootCharge_Stand", new[]
                {
                    (cShootCharge,     0.0f, 1.15f),
                    (cWalkShootCharge, 2.5f, 1.50f),
                    (cRunShootCharge,  5.0f, 1.35f),
                });
                var btShootHoldStand2D = Make2DDirectionalBlendTree("BT_ShootHold_Stand_2D", new[]
                {
                    (cShootHold,     new Vector2( 0f,  0f), 1.00f),
                    (cWalkShootHold, new Vector2( 0f,  1f), 1.00f),
                    (cWalkBackHold,  new Vector2( 0f, -1f), 1.00f),
                    (cStrafeLHold,   new Vector2(-1f,  0f), 1.00f),
                    (cStrafeRHold,   new Vector2( 1f,  0f), 1.00f),
                });
                var btShootReleaseStand = Make1DSpeedBlendTree("BT_ShootRelease_Stand", new[]
                {
                    (cShootRelease,     0.0f, 1.25f),
                    (cWalkShootRelease, 2.5f, 1.65f),
                    (cRunShootRelease,  5.0f, 1.45f),
                });
                // Phase-locked to EXACT 2.00s across Idle (3.00s@1.50x), Walk (2.40s@1.20x), Run (2.00s@1.00x)!
                var btReloadStand = Make1DSpeedBlendTree("BT_Reload_Stand", new[]
                {
                    (cReload,     0.0f, 1.50f),
                    (cWalkReload, 2.5f, 1.20f),
                    (cRunReload,  5.0f, 1.00f),
                });
                var btShootHoldCrouch = Make1DSpeedBlendTree("BT_ShootHold_Crouch", new[]
                {
                    (cCrouchShootHold, 0.0f, 1.00f),
                    (cCrouchWalkHold,  1.8f, 1.00f),
                });
                var btReloadCrouch = Make1DSpeedBlendTree("BT_Reload_Crouch", new[]
                {
                    (cCrouchReload,     0.0f, 1.00f),
                    (cCrouchWalkReload, 1.8f, 1.00f),
                });

                var sShootChargeS  = sm.AddState("ShootCharge_Stand",   new Vector3(240, -150, 0)); sShootChargeS.motion = btShootChargeStand;
                var sShootHoldS    = sm.AddState("ShootHold_Stand",     new Vector3(480, -150, 0)); sShootHoldS.motion = btShootHoldStand2D;
                var sShootHoldRun  = sm.AddState("ShootHold_Run",       new Vector3(480, -90, 0));  sShootHoldRun.motion = cRunShootHold;
                var sShootReleaseS = sm.AddState("ShootRelease_Stand",  new Vector3(720, -150, 0)); sShootReleaseS.motion = btShootReleaseStand;
                var sReloadS       = sm.AddState("Reload_Stand",        new Vector3(960, -150, 0)); sReloadS.motion = btReloadStand;

                var sShootChargeC  = sm.AddState("ShootCharge_Crouch",  new Vector3(240, -240, 0)); sShootChargeC.motion = cCrouchShootCharge; sShootChargeC.speed = 1.15f;
                var sShootHoldC    = sm.AddState("ShootHold_Crouch",    new Vector3(480, -240, 0)); sShootHoldC.motion = btShootHoldCrouch;
                var sShootReleaseC = sm.AddState("ShootRelease_Crouch", new Vector3(720, -240, 0)); sShootReleaseC.motion = cCrouchShootRel; sShootReleaseC.speed = 1.25f;
                var sReloadC       = sm.AddState("Reload_Crouch",       new Vector3(960, -240, 0)); sReloadC.motion = btReloadCrouch;

                // Standing / Walking / AimStrafing / Running -> Full-Body Shoot (with 8-Way 2D Hold + Sprint Hold!)
                t = sIdle.AddTransition(sShootChargeS);          t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                // Allow Manoy's instant TayaBuff_Cast to interrupt cleanly into ShootCharge_Stand as soon as player fires Tirador!
                var stTayaForShoot = sm.states.Select(cs => cs.state).FirstOrDefault(st => st != null && st.name == "TayaBuff_Cast");
                if (stTayaForShoot != null)
                {
                    t = stTayaForShoot.AddTransition(sShootChargeS); t.hasExitTime = false; t.duration = 0.05f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                }
                t = sWalk.AddTransition(sShootChargeS);          t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                t = sAimWalk.AddTransition(sShootChargeS);       t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                t = sRun.AddTransition(sShootChargeS);           t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                t = sShootChargeS.AddTransition(sShootHoldRun);  t.hasExitTime = true;  t.exitTime = 0.88f; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging"); t.AddCondition(AnimatorConditionMode.Greater, 4.1f, "Speed");
                t = sShootChargeS.AddTransition(sShootHoldS);    t.hasExitTime = true;  t.exitTime = 0.88f; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                t = sShootHoldS.AddTransition(sShootHoldRun);    t.hasExitTime = false; t.duration = 0.10f; t.AddCondition(AnimatorConditionMode.Greater, 4.1f, "Speed");
                t = sShootHoldRun.AddTransition(sShootHoldS);    t.hasExitTime = false; t.duration = 0.12f; t.AddCondition(AnimatorConditionMode.Less, 3.8f, "Speed");
                t = sShootChargeS.AddTransition(sShootReleaseS); t.hasExitTime = false; t.duration = 0.03f; t.AddCondition(AnimatorConditionMode.If, 0, "Shoot");
                t = sShootHoldS.AddTransition(sShootReleaseS);   t.hasExitTime = false; t.duration = 0.03f; t.AddCondition(AnimatorConditionMode.If, 0, "Shoot");
                t = sShootHoldRun.AddTransition(sShootReleaseS); t.hasExitTime = false; t.duration = 0.03f; t.AddCondition(AnimatorConditionMode.If, 0, "Shoot");
                t = sShootChargeS.AddTransition(sIdle);          t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "CancelCharge");
                t = sShootHoldS.AddTransition(sIdle);            t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "CancelCharge");
                t = sShootHoldRun.AddTransition(sIdle);          t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "CancelCharge");
                t = sShootHoldS.AddTransition(sShootHoldC);      t.hasExitTime = false; t.duration = 0.12f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCrouching");
                t = sShootHoldRun.AddTransition(sSlideStart);    t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsSliding");
                t = sShootHoldRun.AddTransition(sKnockout);      t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsKnockout");
                t = sShootReleaseS.AddTransition(sShootChargeS); t.hasExitTime = false; t.duration = 0.05f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                t = sShootReleaseS.AddTransition(sReloadS);      t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsReloading");
                t = sShootReleaseS.AddTransition(sSlideStart);   t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsSliding");
                t = sShootReleaseS.AddTransition(sRun);          t.hasExitTime = true;  t.exitTime = 0.76f; t.duration = 0.10f; t.AddCondition(AnimatorConditionMode.Greater, 4.1f, "Speed");
                t = sShootReleaseS.AddTransition(sAimWalk);      t.hasExitTime = true;  t.exitTime = 0.76f; t.duration = 0.10f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCombatReady"); t.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");
                t = sShootReleaseS.AddTransition(sWalk);         t.hasExitTime = true;  t.exitTime = 0.76f; t.duration = 0.10f; t.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");
                t = sShootReleaseS.AddTransition(sIdle);         t.hasExitTime = true;  t.exitTime = 0.85f; t.duration = 0.10f;

                // Crouching / CrouchWalking -> Full-Body Crouch Shoot
                t = sCrouchStart.AddTransition(sShootChargeC);   t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                t = sCrouchIdle.AddTransition(sShootChargeC);    t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                t = sCrouchWalk.AddTransition(sShootChargeC);    t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                t = sShootChargeC.AddTransition(sShootHoldC);    t.hasExitTime = true;  t.exitTime = 0.88f; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                t = sShootChargeC.AddTransition(sShootReleaseC); t.hasExitTime = false; t.duration = 0.03f; t.AddCondition(AnimatorConditionMode.If, 0, "Shoot");
                t = sShootHoldC.AddTransition(sShootReleaseC);   t.hasExitTime = false; t.duration = 0.03f; t.AddCondition(AnimatorConditionMode.If, 0, "Shoot");
                t = sShootChargeC.AddTransition(sCrouchIdle);    t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "CancelCharge");
                t = sShootHoldC.AddTransition(sCrouchIdle);      t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "CancelCharge");
                t = sShootHoldC.AddTransition(sShootHoldS);      t.hasExitTime = false; t.duration = 0.12f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsCrouching");
                t = sShootReleaseC.AddTransition(sShootChargeC); t.hasExitTime = false; t.duration = 0.05f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                t = sShootReleaseC.AddTransition(sReloadC);      t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsReloading");
                t = sShootReleaseC.AddTransition(sCrouchWalk);   t.hasExitTime = true;  t.exitTime = 0.76f; t.duration = 0.10f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCrouching"); t.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");
                t = sShootReleaseC.AddTransition(sCrouchIdle);   t.hasExitTime = true;  t.exitTime = 0.85f; t.duration = 0.10f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCrouching");
                t = sShootReleaseC.AddTransition(sRun);          t.hasExitTime = true;  t.exitTime = 0.76f; t.duration = 0.10f; t.AddCondition(AnimatorConditionMode.Greater, 4.1f, "Speed");
                t = sShootReleaseC.AddTransition(sWalk);         t.hasExitTime = true;  t.exitTime = 0.76f; t.duration = 0.10f; t.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");
                t = sShootReleaseC.AddTransition(sIdle);         t.hasExitTime = true;  t.exitTime = 0.85f; t.duration = 0.10f;

                // Standing / Walking / AimStrafing / Running -> Full-Body Phase-Locked 2.00s Reload!
                t = sIdle.AddTransition(sReloadS);         t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsReloading");
                t = sWalk.AddTransition(sReloadS);         t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsReloading");
                t = sAimWalk.AddTransition(sReloadS);      t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsReloading");
                t = sRun.AddTransition(sReloadS);          t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsReloading");
                t = sReloadS.AddTransition(sReloadC);      t.hasExitTime = false; t.duration = 0.12f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCrouching");
                t = sReloadS.AddTransition(sShootChargeS); t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                t = sReloadS.AddTransition(sSlideStart);   t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsSliding");
                t = sReloadS.AddTransition(sKnockout);     t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsKnockout");
                t = sReloadS.AddTransition(sRun);          t.hasExitTime = false; t.duration = 0.10f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsReloading"); t.AddCondition(AnimatorConditionMode.Greater, 4.1f, "Speed");
                t = sReloadS.AddTransition(sWalk);         t.hasExitTime = false; t.duration = 0.10f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsReloading"); t.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");
                t = sReloadS.AddTransition(sIdle);         t.hasExitTime = false; t.duration = 0.12f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsReloading");

                // Crouching / CrouchWalking -> Full-Body Phase-Locked 2.00s Crouch Reload!
                t = sCrouchStart.AddTransition(sReloadC);  t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsReloading");
                t = sCrouchIdle.AddTransition(sReloadC);   t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsReloading");
                t = sCrouchWalk.AddTransition(sReloadC);   t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsReloading");
                t = sReloadC.AddTransition(sReloadS);      t.hasExitTime = false; t.duration = 0.12f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsCrouching");
                t = sReloadC.AddTransition(sShootChargeC); t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                t = sReloadC.AddTransition(sKnockout);     t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsKnockout");
                t = sReloadC.AddTransition(sCrouchWalk);   t.hasExitTime = false; t.duration = 0.10f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsReloading"); t.AddCondition(AnimatorConditionMode.If, 0, "IsCrouching"); t.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");
                t = sReloadC.AddTransition(sCrouchIdle);   t.hasExitTime = false; t.duration = 0.12f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsReloading"); t.AddCondition(AnimatorConditionMode.If, 0, "IsCrouching");
                t = sReloadC.AddTransition(sRun);          t.hasExitTime = false; t.duration = 0.10f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsReloading"); t.AddCondition(AnimatorConditionMode.Greater, 4.1f, "Speed");
                t = sReloadC.AddTransition(sWalk);         t.hasExitTime = false; t.duration = 0.10f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsReloading"); t.AddCondition(AnimatorConditionMode.Greater, 0.25f, "Speed");
                t = sReloadC.AddTransition(sIdle);         t.hasExitTime = false; t.duration = 0.12f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsReloading");

                // Allow immediate Slide / Knockout out of ShootHold & ShootCharge
                t = sShootChargeS.AddTransition(sSlideStart); t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsSliding");
                t = sShootHoldS.AddTransition(sSlideStart);   t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "IsSliding");
                t = sShootHoldS.AddTransition(sKnockout);     t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsKnockout");
                t = sShootHoldC.AddTransition(sKnockout);     t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsKnockout");

                // Layer 1: UpperBody_AirCombat (ONLY activates when !IsGrounded for mid-air jump-shooting!)
                ctrl.AddLayer("UpperBody_AirCombat");
                var layers = ctrl.layers;
                var upperLayer = layers[1];
                upperLayer.avatarMask = upperBodyMask;
                upperLayer.blendingMode = AnimatorLayerBlendingMode.Override;
                upperLayer.defaultWeight = 0f;
                upperLayer.syncedLayerIndex = -1;
                ctrl.layers = layers;

                var usm = ctrl.layers[1].stateMachine;
                var sUpperEmpty   = usm.AddState("UpperEmpty",   new Vector3(240, 0, 0));    sUpperEmpty.motion = null;           sUpperEmpty.writeDefaultValues = false;
                var sAirCharge    = usm.AddState("ShootCharge",  new Vector3(240, -140, 0)); sAirCharge.motion = cShootCharge;    sAirCharge.speed = 1.15f; sAirCharge.writeDefaultValues = false;
                var sAirHold      = usm.AddState("ShootHold",    new Vector3(480, -140, 0)); sAirHold.motion = cShootHold;        sAirHold.writeDefaultValues = false;
                var sAirRelease   = usm.AddState("ShootRelease", new Vector3(720, -140, 0)); sAirRelease.motion = cShootRelease;  sAirRelease.speed = 1.25f; sAirRelease.writeDefaultValues = false;

                usm.defaultState = sUpperEmpty;

                t = sUpperEmpty.AddTransition(sAirCharge);   t.hasExitTime = false; t.duration = 0.04f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsGrounded"); t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                t = sAirCharge.AddTransition(sAirHold);      t.hasExitTime = true;  t.exitTime = 0.90f; t.duration = 0.05f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                t = sAirCharge.AddTransition(sAirRelease);   t.hasExitTime = false; t.duration = 0.03f; t.AddCondition(AnimatorConditionMode.If, 0, "Shoot");
                t = sAirHold.AddTransition(sAirRelease);     t.hasExitTime = false; t.duration = 0.03f; t.AddCondition(AnimatorConditionMode.If, 0, "Shoot");
                t = sAirCharge.AddTransition(sUpperEmpty);   t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "CancelCharge");
                t = sAirHold.AddTransition(sUpperEmpty);     t.hasExitTime = false; t.duration = 0.06f; t.AddCondition(AnimatorConditionMode.If, 0, "CancelCharge");
                t = sAirRelease.AddTransition(sAirCharge);   t.hasExitTime = false; t.duration = 0.04f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsGrounded"); t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                t = sAirRelease.AddTransition(sUpperEmpty);  t.hasExitTime = true;  t.exitTime = 0.92f; t.duration = 0.08f;

                // Narda Upper-Body Skill States on Layer 1 (MASK_C01_Narda_UpperBody)
                // Allows 100% natural walking, strafing, running, crouching & jumping on Layer 0 while holding/casting skills!
                AnimationClip cPikoEquip = LoadClip(animDir, prefix, "Piko_Equip");
                AnimationClip cPikoHold  = LoadClip(animDir, prefix, "Piko_HoldLoop");
                AnimationClip cPikoThrow = LoadClip(animDir, prefix, "Piko_Throw");
                AnimationClip cPitEquip  = LoadClip(animDir, prefix, "PitikBulag_Equip");
                AnimationClip cPitHold   = LoadClip(animDir, prefix, "PitikBulag_HoldLoop");
                AnimationClip cPitFlickR = LoadClip(animDir, prefix, "PitikBulag_FlickR");
                AnimationClip cPitFlickL = LoadClip(animDir, prefix, "PitikBulag_FlickL");
                AnimationClip cUltEquip  = LoadClip(animDir, prefix, "Ult_BatoPik_Equip");
                AnimationClip cUltHold   = LoadClip(animDir, prefix, "Ult_BatoPik_HoldLoop");
                AnimationClip cUltWave   = LoadClip(animDir, prefix, "Ult_BatoPik_CastWave");

                if (cPikoEquip != null && cPikoHold != null)
                {
                    var uPikoEq = usm.AddState("Piko_Equip",    new Vector3(240, 120, 0)); uPikoEq.motion = cPikoEquip; uPikoEq.writeDefaultValues = false;
                    var uPikoHd = usm.AddState("Piko_HoldLoop", new Vector3(480, 120, 0)); uPikoHd.motion = cPikoHold;  uPikoHd.writeDefaultValues = false;
                    var uPikoTh = usm.AddState("Piko_Throw",    new Vector3(720, 120, 0)); uPikoTh.motion = cPikoThrow ?? cPikoHold; uPikoTh.writeDefaultValues = false;
                    t = uPikoEq.AddTransition(uPikoHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                    t = uPikoTh.AddTransition(sUpperEmpty); t.hasExitTime = true; t.exitTime = 0.94f; t.duration = 0.08f;
                }
                if (cPitEquip != null && cPitHold != null)
                {
                    var uPitEq = usm.AddState("PitikBulag_Equip",    new Vector3(240, 200, 0)); uPitEq.motion = cPitEquip; uPitEq.writeDefaultValues = false;
                    var uPitHd = usm.AddState("PitikBulag_HoldLoop", new Vector3(480, 200, 0)); uPitHd.motion = cPitHold;  uPitHd.writeDefaultValues = false;
                    var uPitFR = usm.AddState("PitikBulag_FlickR",   new Vector3(720, 180, 0)); uPitFR.motion = cPitFlickR ?? cPitHold; uPitFR.writeDefaultValues = false;
                    var uPitFL = usm.AddState("PitikBulag_FlickL",   new Vector3(720, 230, 0)); uPitFL.motion = cPitFlickL ?? cPitHold; uPitFL.writeDefaultValues = false;
                    t = uPitEq.AddTransition(uPitHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                    t = uPitFR.AddTransition(sUpperEmpty); t.hasExitTime = true; t.exitTime = 0.94f; t.duration = 0.08f;
                    t = uPitFL.AddTransition(sUpperEmpty); t.hasExitTime = true; t.exitTime = 0.94f; t.duration = 0.08f;
                }
                if (cUltEquip != null && cUltHold != null)
                {
                    var uUltEq = usm.AddState("Ult_BatoPik_Equip",    new Vector3(240, 290, 0)); uUltEq.motion = cUltEquip; uUltEq.writeDefaultValues = false;
                    var uUltHd = usm.AddState("Ult_BatoPik_HoldLoop", new Vector3(480, 290, 0)); uUltHd.motion = cUltHold;  uUltHd.writeDefaultValues = false;
                    var uUltWv = usm.AddState("Ult_BatoPik_CastWave", new Vector3(720, 290, 0)); uUltWv.motion = cUltWave ?? cUltHold; uUltWv.writeDefaultValues = false;
                    t = uUltEq.AddTransition(uUltHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                    t = uUltWv.AddTransition(sUpperEmpty); t.hasExitTime = true; t.exitTime = 0.94f; t.duration = 0.08f;
                }

                // C08_Karding Upper-Body Skill States on Layer 1 (Salagubang Equip & HoldLoop while moving/strafing!)
                AnimationClip cSalEq = LoadClip(animDir, prefix, "Salagubang_Equip");
                AnimationClip cSalHd = LoadClip(animDir, prefix, "Salagubang_HoldLoop");
                if (cSalEq != null && cSalHd != null)
                {
                    var uSalEq = usm.AddState("Salagubang_Equip",    new Vector3(240, 380, 0)); uSalEq.motion = cSalEq; uSalEq.writeDefaultValues = false;
                    var uSalHd = usm.AddState("Salagubang_HoldLoop", new Vector3(480, 380, 0)); uSalHd.motion = cSalHd; uSalHd.writeDefaultValues = false;
                    t = uSalEq.AddTransition(uSalHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                }

                // C02_Jumong Upper-Body Skill States on Layer 1 (Movement-aware Luksong Lubid Equip / Hold / RunHold / Cast!)
                AnimationClip cLubEq  = LoadClip(animDir, prefix, "LuksongLubid_Equip");
                AnimationClip cLubHd  = LoadClip(animDir, prefix, "LuksongLubid_HoldLoop");
                AnimationClip cLubRun = LoadClip(animDir, prefix, "LuksongLubid_RunHoldLoop");
                AnimationClip cLubCs  = LoadClip(animDir, prefix, "LuksongLubid_Cast");
                if (cLubEq != null && cLubHd != null)
                {
                    var uLubEq  = usm.AddState("LuksongLubid_Equip",       new Vector3(240, 460, 0)); uLubEq.motion  = cLubEq;  uLubEq.writeDefaultValues  = false;
                    var uLubHd  = usm.AddState("LuksongLubid_HoldLoop",    new Vector3(480, 460, 0)); uLubHd.motion  = cLubHd;  uLubHd.writeDefaultValues  = false;
                    var uLubRun = usm.AddState("LuksongLubid_RunHoldLoop", new Vector3(720, 460, 0)); uLubRun.motion = cLubRun ?? cLubHd; uLubRun.writeDefaultValues = false;
                    var uLubCs  = usm.AddState("LuksongLubid_Cast",        new Vector3(960, 460, 0)); uLubCs.motion  = cLubCs  ?? cLubHd; uLubCs.writeDefaultValues  = false;
                    t = uLubEq.AddTransition(uLubHd);      t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                    t = uLubCs.AddTransition(sUpperEmpty); t.hasExitTime = true; t.exitTime = 0.94f; t.duration = 0.08f;
                }

                // C03_Inggo Upper-Body Skill States on Layer 1 (Movement-aware Paper Plane Equip / Hold / ThrowRecoil!)
                AnimationClip cPpEq  = LoadClip(animDir, prefix, "PaperPlane_Equip");
                AnimationClip cPpHd  = LoadClip(animDir, prefix, "PaperPlane_HoldLoop");
                AnimationClip cPpRec = LoadClip(animDir, prefix, "PaperPlane_ThrowRecoil");
                if (cPpEq != null && cPpHd != null)
                {
                    var uPpEq  = usm.AddState("PaperPlane_Equip",       new Vector3(240, 540, 0)); uPpEq.motion  = cPpEq;            uPpEq.writeDefaultValues  = false;
                    var uPpHd  = usm.AddState("PaperPlane_HoldLoop",    new Vector3(480, 540, 0)); uPpHd.motion  = cPpHd;            uPpHd.writeDefaultValues  = false;
                    var uPpRec = usm.AddState("PaperPlane_ThrowRecoil", new Vector3(720, 540, 0)); uPpRec.motion = cPpRec ?? cPpHd;  uPpRec.writeDefaultValues = false;
                    t = uPpEq.AddTransition(uPpHd);        t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                    t = uPpRec.AddTransition(sUpperEmpty); t.hasExitTime = true; t.exitTime = 0.94f; t.duration = 0.08f;
                }

                // C04_Jopay Upper-Body Skill States on Layer 1 (Movement-aware Water Splash & Pepper Tag!)
                AnimationClip cWsEq = LoadClip(animDir, prefix, "WaterSplash_Equip");
                AnimationClip cWsHd = LoadClip(animDir, prefix, "WaterSplash_HoldLoop");
                AnimationClip cWsCs = LoadClip(animDir, prefix, "WaterSplash_Cast");
                if (cWsEq != null && cWsHd != null)
                {
                    var uWsEq = usm.AddState("WaterSplash_Equip",    new Vector3(240, 620, 0)); uWsEq.motion = cWsEq;           uWsEq.writeDefaultValues = false;
                    var uWsHd = usm.AddState("WaterSplash_HoldLoop", new Vector3(480, 620, 0)); uWsHd.motion = cWsHd;           uWsHd.writeDefaultValues = false;
                    var uWsCs = usm.AddState("WaterSplash_Cast",     new Vector3(720, 620, 0)); uWsCs.motion = cWsCs ?? cWsHd;  uWsCs.writeDefaultValues = false;
                    t = uWsEq.AddTransition(uWsHd);       t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                    t = uWsCs.AddTransition(sUpperEmpty); t.hasExitTime = true; t.exitTime = 0.94f; t.duration = 0.08f;
                }

                AnimationClip cPtEq = LoadClip(animDir, prefix, "PepperTag_Equip");
                AnimationClip cPtHd = LoadClip(animDir, prefix, "PepperTag_HoldLoop");
                if (cPtEq != null && cPtHd != null)
                {
                    var uPtEq = usm.AddState("PepperTag_Equip",    new Vector3(240, 700, 0)); uPtEq.motion = cPtEq; uPtEq.writeDefaultValues = false;
                    var uPtHd = usm.AddState("PepperTag_HoldLoop", new Vector3(480, 700, 0)); uPtHd.motion = cPtHd; uPtHd.writeDefaultValues = false;
                    t = uPtEq.AddTransition(uPtHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                }

                // C05_Oriang Upper-Body Skill States on Layer 1 (Movement-aware Jackstone Scatter & Kadang-Kadang Echo!)
                AnimationClip cJsEq = LoadClip(animDir, prefix, "Jackstone_Equip");
                AnimationClip cJsHd = LoadClip(animDir, prefix, "Jackstone_HoldLoop");
                AnimationClip cJsCs = LoadClip(animDir, prefix, "Jackstone_Cast");
                if (cJsEq != null && cJsHd != null)
                {
                    var uJsEq = usm.AddState("Jackstone_Equip",    new Vector3(240, 780, 0)); uJsEq.motion = cJsEq;          uJsEq.writeDefaultValues = false;
                    var uJsHd = usm.AddState("Jackstone_HoldLoop", new Vector3(480, 780, 0)); uJsHd.motion = cJsHd;          uJsHd.writeDefaultValues = false;
                    var uJsCs = usm.AddState("Jackstone_Cast",     new Vector3(720, 780, 0)); uJsCs.motion = cJsCs ?? cJsHd; uJsCs.writeDefaultValues = false;
                    t = uJsEq.AddTransition(uJsHd);       t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                    t = uJsCs.AddTransition(sUpperEmpty); t.hasExitTime = true; t.exitTime = 0.94f; t.duration = 0.08f;
                }

                AnimationClip cKdEq = LoadClip(animDir, prefix, "Kadang_Equip");
                AnimationClip cKdHd = LoadClip(animDir, prefix, "Kadang_HoldLoop");
                AnimationClip cKdCs = LoadClip(animDir, prefix, "Kadang_ClapCast");
                if (cKdEq != null && cKdHd != null)
                {
                    var uKdEq = usm.AddState("Kadang_Equip",    new Vector3(240, 860, 0)); uKdEq.motion = cKdEq;          uKdEq.writeDefaultValues = false;
                    var uKdHd = usm.AddState("Kadang_HoldLoop", new Vector3(480, 860, 0)); uKdHd.motion = cKdHd;          uKdHd.writeDefaultValues = false;
                    var uKdCs = usm.AddState("Kadang_ClapCast", new Vector3(720, 860, 0)); uKdCs.motion = cKdCs ?? cKdHd; uKdCs.writeDefaultValues = false;
                    t = uKdEq.AddTransition(uKdHd);       t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                    t = uKdCs.AddTransition(sUpperEmpty); t.hasExitTime = true; t.exitTime = 0.94f; t.duration = 0.08f;
                }

                // C06_Paeng Upper-Body Skill States on Layer 1 (Movement-aware Gagamba, Tsinelas & Bahay Equip/HoldLoop!)
                AnimationClip cGgEq = LoadClip(animDir, prefix, "Gagamba_Equip");
                AnimationClip cGgHd = LoadClip(animDir, prefix, "Gagamba_HoldLoop");
                if (cGgEq != null && cGgHd != null)
                {
                    var uGgEq = usm.AddState("Gagamba_Equip",    new Vector3(240, 940, 0)); uGgEq.motion = cGgEq; uGgEq.writeDefaultValues = false;
                    var uGgHd = usm.AddState("Gagamba_HoldLoop", new Vector3(480, 940, 0)); uGgHd.motion = cGgHd; uGgHd.writeDefaultValues = false;
                    t = uGgEq.AddTransition(uGgHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                }

                AnimationClip cTsEq = LoadClip(animDir, prefix, "Tsinelas_Equip");
                AnimationClip cTsHd = LoadClip(animDir, prefix, "Tsinelas_HoldLoop");
                if (cTsEq != null && cTsHd != null)
                {
                    var uTsEq = usm.AddState("Tsinelas_Equip",    new Vector3(240, 1020, 0)); uTsEq.motion = cTsEq; uTsEq.writeDefaultValues = false;
                    var uTsHd = usm.AddState("Tsinelas_HoldLoop", new Vector3(480, 1020, 0)); uTsHd.motion = cTsHd; uTsHd.writeDefaultValues = false;
                    t = uTsEq.AddTransition(uTsHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                }

                AnimationClip cBhEq = LoadClip(animDir, prefix, "Bahay_Equip");
                AnimationClip cBhHd = LoadClip(animDir, prefix, "Bahay_HoldLoop");
                if (cBhEq != null && cBhHd != null)
                {
                    var uBhEq = usm.AddState("Bahay_Equip",    new Vector3(240, 1100, 0)); uBhEq.motion = cBhEq; uBhEq.writeDefaultValues = false;
                    var uBhHd = usm.AddState("Bahay_HoldLoop", new Vector3(480, 1100, 0)); uBhHd.motion = cBhHd; uBhHd.writeDefaultValues = false;
                    t = uBhEq.AddTransition(uBhHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                }

                // C07_Kikay Upper-Body Skill States on Layer 1 (Movement-aware Pog, Plane & Garter Equip/HoldLoop!)
                AnimationClip cPgEq = LoadClip(animDir, prefix, "Pog_Equip");
                AnimationClip cPgHd = LoadClip(animDir, prefix, "Pog_HoldLoop");
                if (cPgEq != null && cPgHd != null)
                {
                    var uPgEq = usm.AddState("Pog_Equip",    new Vector3(240, 1180, 0)); uPgEq.motion = cPgEq; uPgEq.writeDefaultValues = false;
                    var uPgHd = usm.AddState("Pog_HoldLoop", new Vector3(480, 1180, 0)); uPgHd.motion = cPgHd; uPgHd.writeDefaultValues = false;
                    t = uPgEq.AddTransition(uPgHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                }

                AnimationClip cPlEq = LoadClip(animDir, prefix, "Plane_Equip");
                AnimationClip cPlHd = LoadClip(animDir, prefix, "Plane_HoldLoop");
                if (cPlEq != null && cPlHd != null)
                {
                    var uPlEq = usm.AddState("Plane_Equip",    new Vector3(240, 1260, 0)); uPlEq.motion = cPlEq; uPlEq.writeDefaultValues = false;
                    var uPlHd = usm.AddState("Plane_HoldLoop", new Vector3(480, 1260, 0)); uPlHd.motion = cPlHd; uPlHd.writeDefaultValues = false;
                    t = uPlEq.AddTransition(uPlHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                }

                AnimationClip cGrEq = LoadClip(animDir, prefix, "Garter_Equip");
                AnimationClip cGrHd = LoadClip(animDir, prefix, "Garter_HoldLoop");
                if (cGrEq != null && cGrHd != null)
                {
                    var uGrEq = usm.AddState("Garter_Equip",    new Vector3(240, 1340, 0)); uGrEq.motion = cGrEq; uGrEq.writeDefaultValues = false;
                    var uGrHd = usm.AddState("Garter_HoldLoop", new Vector3(480, 1340, 0)); uGrHd.motion = cGrHd; uGrHd.writeDefaultValues = false;
                    t = uGrEq.AddTransition(uGrHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                }

                // C09_Manoy Upper-Body Skill States on Layer 1 (Movement-aware Racer, TayaBuff & Kariling!)
                AnimationClip cRcEq = LoadClip(animDir, prefix, "Racer_Equip");
                AnimationClip cRcHd = LoadClip(animDir, prefix, "Racer_HoldLoop");
                if (cRcEq != null && cRcHd != null)
                {
                    var uRcEq = usm.AddState("Racer_Equip",    new Vector3(240, 1420, 0)); uRcEq.motion = cRcEq; uRcEq.writeDefaultValues = false;
                    var uRcHd = usm.AddState("Racer_HoldLoop", new Vector3(480, 1420, 0)); uRcHd.motion = cRcHd; uRcHd.writeDefaultValues = false;
                    t = uRcEq.AddTransition(uRcHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                }

                AnimationClip cTbCs = LoadClip(animDir, prefix, "TayaBuff_Cast");
                if (cTbCs != null)
                {
                    var uTbCs = usm.AddState("TayaBuff_Cast", new Vector3(240, 1500, 0)); uTbCs.motion = cTbCs; uTbCs.writeDefaultValues = false;
                    t = uTbCs.AddTransition(sUpperEmpty); t.hasExitTime = true; t.exitTime = 0.94f; t.duration = 0.08f;
                }

                AnimationClip cKrEq = LoadClip(animDir, prefix, "Kariling_Equip");
                AnimationClip cKrHd = LoadClip(animDir, prefix, "Kariling_HoldLoop");
                if (cKrEq != null && cKrHd != null)
                {
                    var uKrEq = usm.AddState("Kariling_Equip",    new Vector3(240, 1580, 0)); uKrEq.motion = cKrEq; uKrEq.writeDefaultValues = false;
                    var uKrHd = usm.AddState("Kariling_HoldLoop", new Vector3(480, 1580, 0)); uKrHd.motion = cKrHd; uKrHd.writeDefaultValues = false;
                    t = uKrEq.AddTransition(uKrHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                }

                // C10_Tere Upper-Body Skill States on Layer 1 (Movement-aware Kwak, Goma & Trumpo Equip/HoldLoop!)
                AnimationClip cKwEq = LoadClip(animDir, prefix, "Kwak_Equip");
                AnimationClip cKwHd = LoadClip(animDir, prefix, "Kwak_HoldLoop");
                if (cKwEq != null && cKwHd != null)
                {
                    var uKwEq = usm.AddState("Kwak_Equip",    new Vector3(240, 1660, 0)); uKwEq.motion = cKwEq; uKwEq.writeDefaultValues = false;
                    var uKwHd = usm.AddState("Kwak_HoldLoop", new Vector3(480, 1660, 0)); uKwHd.motion = cKwHd; uKwHd.writeDefaultValues = false;
                    t = uKwEq.AddTransition(uKwHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                }

                AnimationClip cGmEq = LoadClip(animDir, prefix, "Goma_Equip");
                AnimationClip cGmHd = LoadClip(animDir, prefix, "Goma_HoldLoop");
                if (cGmEq != null && cGmHd != null)
                {
                    var uGmEq = usm.AddState("Goma_Equip",    new Vector3(240, 1740, 0)); uGmEq.motion = cGmEq; uGmEq.writeDefaultValues = false;
                    var uGmHd = usm.AddState("Goma_HoldLoop", new Vector3(480, 1740, 0)); uGmHd.motion = cGmHd; uGmHd.writeDefaultValues = false;
                    t = uGmEq.AddTransition(uGmHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                }

                AnimationClip cTrEq = LoadClip(animDir, prefix, "Trumpo_Equip");
                AnimationClip cTrHd = LoadClip(animDir, prefix, "Trumpo_HoldLoop");
                if (cTrEq != null && cTrHd != null)
                {
                    var uTrEq = usm.AddState("Trumpo_Equip",    new Vector3(240, 1820, 0)); uTrEq.motion = cTrEq; uTrEq.writeDefaultValues = false;
                    var uTrHd = usm.AddState("Trumpo_HoldLoop", new Vector3(480, 1820, 0)); uTrHd.motion = cTrHd; uTrHd.writeDefaultValues = false;
                    t = uTrEq.AddTransition(uTrHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                }

                // C11_Pamela Upper-Body Skill States on Layer 1 (Movement-aware Holens, Patintero & Boat Equip!)
                AnimationClip cHlEq = LoadClip(animDir, prefix, "Holens_Equip");
                AnimationClip cHlHd = LoadClip(animDir, prefix, "Holens_HoldLoop");
                if (cHlEq != null && cHlHd != null)
                {
                    var uHlEq = usm.AddState("Holens_Equip",    new Vector3(240, 1900, 0)); uHlEq.motion = cHlEq; uHlEq.writeDefaultValues = false;
                    var uHlHd = usm.AddState("Holens_HoldLoop", new Vector3(480, 1900, 0)); uHlHd.motion = cHlHd; uHlHd.writeDefaultValues = false;
                    t = uHlEq.AddTransition(uHlHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                }

                AnimationClip cPaEq = LoadClip(animDir, prefix, "Patintero_Equip");
                AnimationClip cPaHd = LoadClip(animDir, prefix, "Patintero_HoldLoop");
                if (cPaEq != null && cPaHd != null)
                {
                    var uPaEq = usm.AddState("Patintero_Equip",    new Vector3(240, 1980, 0)); uPaEq.motion = cPaEq; uPaEq.writeDefaultValues = false;
                    var uPaHd = usm.AddState("Patintero_HoldLoop", new Vector3(480, 1980, 0)); uPaHd.motion = cPaHd; uPaHd.writeDefaultValues = false;
                    t = uPaEq.AddTransition(uPaHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                }

                AnimationClip cBtEq = LoadClip(animDir, prefix, "Boat_Equip");
                if (cBtEq != null)
                {
                    var uBtEq = usm.AddState("Boat_Equip", new Vector3(240, 2060, 0)); uBtEq.motion = cBtEq; uBtEq.writeDefaultValues = false;
                }

                // C12_Domeng Upper-Body Skill States on Layer 1 (Movement-aware Lubid Equip/HoldLoop & Pulbos Equip!)
                AnimationClip cDmLubEq = LoadClip(animDir, prefix, "Lubid_Equip");
                AnimationClip cDmLubHd = LoadClip(animDir, prefix, "Lubid_HoldLoop");
                if (cDmLubEq != null && cDmLubHd != null)
                {
                    var uDmLubEq = usm.AddState("Lubid_Equip",    new Vector3(240, 2140, 0)); uDmLubEq.motion = cDmLubEq; uDmLubEq.writeDefaultValues = false;
                    var uDmLubHd = usm.AddState("Lubid_HoldLoop", new Vector3(480, 2140, 0)); uDmLubHd.motion = cDmLubHd; uDmLubHd.writeDefaultValues = false;
                    t = uDmLubEq.AddTransition(uDmLubHd); t.hasExitTime = true; t.exitTime = 0.90f; t.duration = 0.06f;
                }

                AnimationClip cDmPulEq = LoadClip(animDir, prefix, "Pulbos_Equip");
                if (cDmPulEq != null)
                {
                    var uDmPulEq = usm.AddState("Pulbos_Equip", new Vector3(240, 2220, 0)); uDmPulEq.motion = cDmPulEq; uDmPulEq.writeDefaultValues = false;
                }
            }
            else
            {
                // Fallback single-layer combat for prop controller (AC_Prop_Slingshot)
                var sShootCharge  = sm.AddState("ShootCharge",  new Vector3(240, -160, 0)); sShootCharge.motion = cShootCharge; sShootCharge.speed = 1.15f;
                var sShootHold    = sm.AddState("ShootHold",    new Vector3(480, -160, 0)); sShootHold.motion = cShootHold;
                var sShootRelease = sm.AddState("ShootRelease", new Vector3(720, -160, 0)); sShootRelease.motion = cShootRelease; sShootRelease.speed = 1.25f;
                var sReload       = sm.AddState("Reload",       new Vector3(240, -250, 0)); sReload.motion = cReload; sReload.speed = 1.50f;
                t = sIdle.AddTransition(sShootCharge);         t.hasExitTime = false; t.duration = 0.05f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                t = sShootCharge.AddTransition(sShootHold);    t.hasExitTime = true;  t.exitTime = 0.90f; t.duration = 0.05f; t.AddCondition(AnimatorConditionMode.If, 0, "IsCharging");
                t = sShootCharge.AddTransition(sShootRelease); t.hasExitTime = false; t.duration = 0.03f; t.AddCondition(AnimatorConditionMode.If, 0, "Shoot");
                t = sShootHold.AddTransition(sShootRelease);   t.hasExitTime = false; t.duration = 0.03f; t.AddCondition(AnimatorConditionMode.If, 0, "Shoot");
                t = sShootRelease.AddTransition(sIdle);        t.hasExitTime = true;  t.exitTime = 0.85f; t.duration = 0.10f;
                t = sIdle.AddTransition(sReload);              t.hasExitTime = false; t.duration = 0.08f; t.AddCondition(AnimatorConditionMode.If, 0, "IsReloading");
                t = sReload.AddTransition(sIdle);              t.hasExitTime = false; t.duration = 0.12f; t.AddCondition(AnimatorConditionMode.IfNot, 0, "IsReloading");
            }

            EditorUtility.SetDirty(ctrl);
            return ctrl;
        }

        internal static AnimatorController BuildSalagubangAnimatorController()
        {
            const string ctrlPath = "Assets/Resources/KardingVFX/AC_Prop_Salagubang.controller";
            const string animDir  = "Assets/Props/SK_Prop_Salagubang/Animations";
            const string prefix   = "AN_Prop_Salagubang_";
            if (File.Exists(ctrlPath)) AssetDatabase.DeleteAsset(ctrlPath);
            var ctrl = AnimatorController.CreateAnimatorControllerAtPath(ctrlPath);
            var sm = ctrl.layers[0].stateMachine;

            var cPerch = LoadClip(animDir, prefix, "ShoulderPerch");
            var cPalm  = LoadClip(animDir, prefix, "PalmReady");
            var cFly   = LoadClip(animDir, prefix, "FlyLoop");
            var cFire  = LoadClip(animDir, prefix, "PollenFire");

            var sPerch = sm.AddState("ShoulderPerch", new Vector3(240, 0, 0));   sPerch.motion = cPerch;
            var sPalm  = sm.AddState("PalmReady",     new Vector3(240, 90, 0));  sPalm.motion  = cPalm ?? cFly;
            var sFly   = sm.AddState("FlyLoop",       new Vector3(240, 180, 0)); sFly.motion   = cFly;
            var sFire  = sm.AddState("PollenFire",    new Vector3(500, 180, 0)); sFire.motion  = cFire ?? cFly;

            sm.defaultState = sPerch;
            var trBack = sFire.AddTransition(sFly);
            trBack.hasExitTime = true;
            trBack.exitTime = 0.90f;
            trBack.duration = 0.06f;

            EditorUtility.SetDirty(ctrl);
            Debug.Log($"[BLEND PLAYTEST BUILDER] Built AC_Prop_Salagubang: Perch={cPerch != null}, Palm={cPalm != null}, Fly={cFly != null}, Fire={cFire != null}");
            return ctrl;
        }

        internal static AnimatorController BuildSakoAnimatorController()
        {
            const string sakoFbx  = "Assets/Resources/JumongVFX/SK_Prop_Sako.fbx";
            const string ctrlPath = "Assets/Resources/JumongVFX/AC_Prop_Sako.controller";
            const string animDir  = "Assets/Props/SK_Prop_Sako/Animations";
            const string prefix   = "AN_Prop_Sako_";

            ConfigureRigAndAnimFbx(sakoFbx, animDir, prefix);
            if (File.Exists(ctrlPath)) AssetDatabase.DeleteAsset(ctrlPath);
            var ctrl = AnimatorController.CreateAnimatorControllerAtPath(ctrlPath);
            var sm = ctrl.layers[0].stateMachine;

            var cFwd   = LoadClip(animDir, prefix, "DashFwd");
            var cBack  = LoadClip(animDir, prefix, "DashBack");
            var cLeft  = LoadClip(animDir, prefix, "DashLeft");
            var cRight = LoadClip(animDir, prefix, "DashRight");
            var cPrime = LoadClip(animDir, prefix, "Prime");
            var cIdle  = LoadClip(animDir, prefix, "PrimeIdle");

            var sFwd   = sm.AddState("DashFwd",   new Vector3(240,   0, 0)); sFwd.motion   = cFwd;
            var sBack  = sm.AddState("DashBack",  new Vector3(240,  70, 0)); sBack.motion  = cBack ?? cFwd;
            var sLeft  = sm.AddState("DashLeft",  new Vector3(240, 140, 0)); sLeft.motion  = cLeft ?? cFwd;
            var sRight = sm.AddState("DashRight", new Vector3(240, 210, 0)); sRight.motion = cRight ?? cFwd;
            var sPrime = sm.AddState("Prime",     new Vector3(480,   0, 0)); sPrime.motion = cPrime ?? cFwd;
            var sIdle  = sm.AddState("PrimeIdle", new Vector3(480,  70, 0)); sIdle.motion  = cIdle ?? cFwd;
            sm.defaultState = sFwd;

            EditorUtility.SetDirty(ctrl);
            Debug.Log($"[BLEND PLAYTEST BUILDER] Built AC_Prop_Sako: Fwd={cFwd != null}, Back={cBack != null}, L={cLeft != null}, R={cRight != null}");
            return ctrl;
        }

        private static GameObject BuildBlendMapHierarchy(out Dictionary<string, Vector3> liveAnchors, out float signX, out float signZ)
        {
            liveAnchors = new Dictionary<string, Vector3>(StringComparer.OrdinalIgnoreCase);
            GameObject mapRoot = new GameObject("BLEND_Map_Root");

            GameObject p0 = AssetDatabase.LoadAssetAtPath<GameObject>(MAP_FBX_LOD0);
            GameObject p1 = AssetDatabase.LoadAssetAtPath<GameObject>(MAP_FBX_LOD1);
            GameObject p2 = AssetDatabase.LoadAssetAtPath<GameObject>(MAP_FBX_LOD2);

            GameObject inst0 = (GameObject)PrefabUtility.InstantiatePrefab(p0, mapRoot.transform);
            inst0.name = "BLEND_LOD0_Master";
            GameObject inst1 = p1 != null ? (GameObject)PrefabUtility.InstantiatePrefab(p1, mapRoot.transform) : null;
            if (inst1 != null) inst1.name = "BLEND_LOD1_Mobile";
            GameObject inst2 = p2 != null ? (GameObject)PrefabUtility.InstantiatePrefab(p2, mapRoot.transform) : null;
            if (inst2 != null) inst2.name = "BLEND_LOD2_Far";

            var lod0Rends = new List<Renderer>(256);
            var lod1Rends = new List<Renderer>(256);
            var lod2Rends = new List<Renderer>(256);
            int ucxWired = 0;

            Renderer esteroWaterRend = null;
            Renderer fountainWaterRend = null;
            Renderer posoWaterRend = null;
            Bounds? esteroBedBounds = null;
            Bounds? fountainBasinBounds = null;

            // Raise Estero WaterSurface +0.13m across LOD0/1/2 so canal water is crisp 20cm shin-deep (vs 7cm)!
            void RaiseEsteroWaterInLod(GameObject inst)
            {
                if (inst == null) return;
                foreach (Transform tr in inst.GetComponentsInChildren<Transform>(true))
                {
                    if (tr.name.Equals("SM_P5_Estero_WaterSurface", StringComparison.OrdinalIgnoreCase))
                        tr.position += Vector3.up * 0.13f;
                }
            }
            RaiseEsteroWaterInLod(inst0);
            RaiseEsteroWaterInLod(inst1);
            RaiseEsteroWaterInLod(inst2);

            // Process LOD0: Wire 146 UCX colliders, read 16 ANC_* anchors, optimize vista/clouds/chalk, & detect Water Bodies!
            foreach (Transform tr in inst0.GetComponentsInChildren<Transform>(true))
            {
                GameObject go = tr.gameObject;
                string nm = go.name;
                string nml = nm.ToLowerInvariant();

                if (nm.StartsWith("ANC_", StringComparison.OrdinalIgnoreCase))
                {
                    liveAnchors[nm] = tr.position;
                    continue;
                }
                if (nm.StartsWith("SM_Ref_Agent", StringComparison.OrdinalIgnoreCase))
                {
                    go.SetActive(false);
                    continue;
                }
                if (nm.StartsWith("UCX_", StringComparison.OrdinalIgnoreCase))
                {
                    bool isBoundary = nml.Contains("boundary");
                    bool isProp = nm.StartsWith("UCX_Prop_", StringComparison.OrdinalIgnoreCase);
                    go.layer = isBoundary ? LAYER_MAP_BOUNDARY : (isProp ? LAYER_PROP_COLLIDER : LAYER_ENVIRONMENT);
                    go.isStatic = true;

                    var mr = go.GetComponent<MeshRenderer>();
                    if (mr != null) mr.enabled = false;
                    var mf = go.GetComponent<MeshFilter>();
                    if (mf != null && mf.sharedMesh != null)
                    {
                        var mc = go.GetComponent<MeshCollider>();
                        if (mc == null) mc = go.AddComponent<MeshCollider>();
                        mc.sharedMesh = mf.sharedMesh;
                        mc.convex = true;

                        // Replace solid lid UCX_Cover_Fountain_Basin with a recessed walkable splash pool + 4 perimeter rims!
                        if (nm.Equals("UCX_Cover_Fountain_Basin", StringComparison.OrdinalIgnoreCase))
                        {
                            mc.enabled = true;
                            Physics.SyncTransforms();
                            fountainBasinBounds = mc.bounds;
                            mc.enabled = false;
                            continue;
                        }

                        mc.enabled = true;
                        if (nm.Equals("UCX_Floor_Floor_EsteroCanal", StringComparison.OrdinalIgnoreCase))
                        {
                            Physics.SyncTransforms();
                            esteroBedBounds = mc.bounds;
                        }
                        ucxWired++;
                    }
                    continue;
                }

                // Strip any accidental colliders on visual meshes
                foreach (var c in go.GetComponents<Collider>()) UnityEngine.Object.DestroyImmediate(c);

                var rend = go.GetComponent<MeshRenderer>();
                if (rend != null)
                {
                    go.layer = 0;
                    go.isStatic = true;
                    if (nm.Equals("SM_P5_Estero_WaterSurface", StringComparison.OrdinalIgnoreCase))
                    {
                        esteroWaterRend = rend;
                        rend.shadowCastingMode = ShadowCastingMode.Off;
                    }
                    else if (nm.Equals("SM_P6_Fountain_WaterPool", StringComparison.OrdinalIgnoreCase))
                    {
                        fountainWaterRend = rend;
                        rend.shadowCastingMode = ShadowCastingMode.Off;
                    }
                    else if (nm.Equals("SM_P2_Poso_BasinWater", StringComparison.OrdinalIgnoreCase))
                    {
                        posoWaterRend = rend;
                        rend.shadowCastingMode = ShadowCastingMode.Off;
                    }
                    else if (nml.StartsWith("sm_vista_") || nml.Contains("pixarcloud"))
                    {
                        rend.shadowCastingMode = ShadowCastingMode.Off;
                        rend.receiveShadows = false;
                    }
                    else if (nml.Contains("chalk") || nml.Contains("floor") || nml.Contains("road") ||
                             nml.Contains("asphalt") || nml.Contains("sidewalk") || nml.Contains("curb") ||
                             nml.Contains("stripe") || nml.Contains("decal") || nml.Contains("sign") ||
                             nml.Contains("bottle") || nml.Contains("crate") || nml.Contains("can") ||
                             rend.bounds.size.y < 0.55f || rend.bounds.size.magnitude < 1.35f)
                    {
                        rend.shadowCastingMode = ShadowCastingMode.Off;
                    }
                    lod0Rends.Add(rend);
                }
            }

            // Build Interactive Water Zones (Estero Canal, Plaza '94 Fountain, Panaderia Poso) + Hollow Walkable Fountain Pool!
            GameObject waterRoot = new GameObject("WaterZones_Physics");
            waterRoot.transform.SetParent(mapRoot.transform, false);
            int waterZonesCount = 0;

            void AddWaterZone(string zName, Renderer wRend, float bedY, Vector3 flowVel, float shallowMul, float deepMul)
            {
                if (wRend == null) return;
                Bounds wb = wRend.bounds;
                GameObject zGo = new GameObject($"WaterZone_{zName}");
                zGo.transform.SetParent(waterRoot.transform, false);
                zGo.transform.position = wb.center;
                var wz = zGo.AddComponent<BlendWaterZone>();
                wz.zoneName = zName;
                wz.boundsCenter = wb.center;
                wz.boundsSize = new Vector3(wb.size.x, Mathf.Max(0.8f, wb.max.y - bedY + 0.5f), wb.size.z);
                wz.surfaceY = wb.max.y;
                wz.bedY = bedY;
                wz.flowVelocity = flowVel;
                wz.shallowMoveMultiplier = shallowMul;
                wz.deepMoveMultiplier = deepMul;
                wz.waterSurfaceRenderer = wRend;
                waterZonesCount++;
                Debug.Log($"[BLEND PLAYTEST BUILDER] WaterZone wired ({zName}): center={wb.center}, size=({wb.size.x:F2}x{wb.size.z:F2}), surfaceY={wz.surfaceY:F3}m, bedY={bedY:F3}m (depth={(wz.surfaceY - bedY):F2}m)");
            }

            if (esteroWaterRend != null)
            {
                float eBed = esteroBedBounds.HasValue ? esteroBedBounds.Value.max.y : (esteroWaterRend.bounds.max.y - 0.20f);
                AddWaterZone("EsteroCanal", esteroWaterRend, eBed, new Vector3(0f, 0f, 0.45f), 0.72f, 0.56f);
            }
            if (fountainWaterRend != null)
            {
                float fPoolY = fountainWaterRend.bounds.max.y;
                float fBedY = fPoolY - 0.21f; // Crisp 21cm shin-deep splashable fountain pool!
                AddWaterZone("Plaza94Fountain", fountainWaterRend, fBedY, Vector3.zero, 0.74f, 0.60f);

                // Hollow walkable basin floor + 4 low perimeter stone curb rims so players jump INTO the fountain!
                if (fountainBasinBounds.HasValue)
                {
                    Bounds fb = fountainBasinBounds.Value;
                    void AddPoolBox(string bName, Vector3 ctr, Vector3 sz)
                    {
                        var bGo = new GameObject(bName);
                        bGo.transform.SetParent(waterRoot.transform, false);
                        bGo.transform.position = ctr;
                        bGo.layer = LAYER_ENVIRONMENT;
                        bGo.isStatic = true;
                        var bc = bGo.AddComponent<BoxCollider>();
                        bc.size = sz;
                        ucxWired++;
                    }
                    // Recessed walkable basin floor (top = fBedY)
                    AddPoolBox("UCX_Fountain_PoolFloor", new Vector3(fb.center.x, fBedY - 0.12f, fb.center.z), new Vector3(fb.size.x, 0.24f, fb.size.z));
                    // 4 perimeter low curbs (height = fb.max.y, 0.24m thick)
                    float rimT = 0.24f;
                    float rimH = Mathf.Max(0.32f, fb.size.y);
                    float rimY = fb.min.y + rimH * 0.5f;
                    AddPoolBox("UCX_Fountain_RimN", new Vector3(fb.center.x, rimY, fb.max.z - rimT * 0.5f), new Vector3(fb.size.x, rimH, rimT));
                    AddPoolBox("UCX_Fountain_RimS", new Vector3(fb.center.x, rimY, fb.min.z + rimT * 0.5f), new Vector3(fb.size.x, rimH, rimT));
                    AddPoolBox("UCX_Fountain_RimE", new Vector3(fb.max.x - rimT * 0.5f, rimY, fb.center.z), new Vector3(rimT, rimH, fb.size.z - rimT * 2f));
                    AddPoolBox("UCX_Fountain_RimW", new Vector3(fb.min.x + rimT * 0.5f, rimY, fb.center.z), new Vector3(rimT, rimH, fb.size.z - rimT * 2f));
                }
            }
            if (posoWaterRend != null)
            {
                float pBed = posoWaterRend.bounds.min.y - 0.05f;
                AddWaterZone("PanaderiaPoso", posoWaterRend, pBed, Vector3.zero, 0.78f, 0.65f);
            }
            Debug.Log($"[BLEND PLAYTEST BUILDER] Interactive Water Physics active on {waterZonesCount} water zones!");

            // Process LOD1 & LOD2: Strip all UCX/ANC/Ref objects so ONLY visual meshes remain!
            void CollectVisualOnlyLod(GameObject inst, List<Renderer> list)
            {
                if (inst == null) return;
                foreach (Transform tr in inst.GetComponentsInChildren<Transform>(true))
                {
                    GameObject go = tr.gameObject;
                    string nm = go.name;
                    string nml = nm.ToLowerInvariant();
                    if (nm.StartsWith("UCX_", StringComparison.OrdinalIgnoreCase) ||
                        nm.StartsWith("SM_Ref_Agent", StringComparison.OrdinalIgnoreCase) ||
                        nm.StartsWith("ANC_", StringComparison.OrdinalIgnoreCase))
                    {
                        go.SetActive(false);
                        continue;
                    }
                    foreach (var c in go.GetComponents<Collider>()) UnityEngine.Object.DestroyImmediate(c);
                    var rend = go.GetComponent<MeshRenderer>();
                    if (rend != null)
                    {
                        go.layer = 0;
                        go.isStatic = true;
                        if (nml.StartsWith("sm_vista_") || nml.Contains("pixarcloud"))
                        {
                            rend.shadowCastingMode = ShadowCastingMode.Off;
                            rend.receiveShadows = false;
                        }
                        else if (nml.Contains("chalk") || nml.Contains("floor") || nml.Contains("road") ||
                                 nml.Contains("asphalt") || nml.Contains("sidewalk") || nml.Contains("curb") ||
                                 nml.Contains("stripe") || nml.Contains("decal") || nml.Contains("sign") ||
                                 nml.Contains("bottle") || nml.Contains("crate") || nml.Contains("can") ||
                                 rend.bounds.size.y < 0.55f || rend.bounds.size.magnitude < 1.35f)
                        {
                            rend.shadowCastingMode = ShadowCastingMode.Off;
                        }
                        list.Add(rend);
                    }
                }
            }
            CollectVisualOnlyLod(inst1, lod1Rends);
            CollectVisualOnlyLod(inst2, lod2Rends);

            // Wire Map-level LODGroup (supports [F1] AUTO / LOD0 / LOD1 / LOD2!)
            var mapLod = mapRoot.AddComponent<LODGroup>();
            var lodList = new List<LOD>();
            lodList.Add(new LOD(0.25f, lod0Rends.ToArray()));
            if (lod1Rends.Count > 0) lodList.Add(new LOD(0.08f, lod1Rends.ToArray()));
            if (lod2Rends.Count > 0) lodList.Add(new LOD(0.001f, lod2Rends.ToArray()));
            mapLod.SetLODs(lodList.ToArray());
            mapLod.RecalculateBounds();

            // Determine exact Blender->Unity X/Z axis signs from live ANC_Bridge_A_Palengke (Blender: -26.2, +19.8)
            if (liveAnchors.TryGetValue("ANC_Bridge_A_Palengke", out Vector3 ba))
            {
                signX = ba.x < 0f ? 1f : -1f;
                signZ = ba.z > 0f ? 1f : -1f;
            }
            else
            {
                signX = -1f;
                signZ = -1f;
            }

            Debug.Log($"[BLEND PLAYTEST BUILDER] Map wired: {ucxWired} convex UCX colliders, {liveAnchors.Count} ANC anchors, LOD0={lod0Rends.Count}/LOD1={lod1Rends.Count}/LOD2={lod2Rends.Count} renderers, AxisSigns=({signX}, {signZ}).");
            return mapRoot;
        }

        internal static BlendYoungstarTPSController SpawnPlayableYoungstar(
            YoungstarHeroMeta meta,
            Transform parent,
            Vector3 spawnPos,
            float spawnYaw,
            Transform camTransform,
            MobileTouchControls mobileCtrl,
            Material charMat,
            AnimatorController charCtrl,
            GameObject slingPrefab,
            AnimatorController slingCtrl,
            Material slingMat,
            GameObject pouchPrefab,
            Material pouchMat)
        {
            GameObject root = new GameObject($"Player_{meta.folderName}");
            root.transform.SetParent(parent, false);
            root.transform.SetPositionAndRotation(spawnPos + Vector3.up * 0.05f, Quaternion.Euler(0f, spawnYaw, 0f));
            root.layer = LAYER_PLAYER;

            var cc = root.AddComponent<CharacterController>();
            cc.radius = 0.26f;
            cc.height = 1.00f;
            cc.center = new Vector3(0f, 0.50f, 0f);
            cc.stepOffset = 0.36f;
            cc.slopeLimit = 48f;
            cc.skinWidth = 0.04f;

            var tps = root.AddComponent<BlendYoungstarTPSController>();
            tps.heroId = meta.id;
            tps.cameraTransform = camTransform;
            tps.mobileControls = mobileCtrl;

            // Instantiate character FBX
            string charFbxPath = $"Assets/Characters/{meta.folderName}/{meta.folderName}_Unity.fbx";
            GameObject charPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(charFbxPath);
            GameObject model = (GameObject)PrefabUtility.InstantiatePrefab(charPrefab, root.transform);
            model.name = "Model";
            model.transform.localPosition = Vector3.zero;
            model.transform.localRotation = Quaternion.identity;
            model.transform.localScale = Vector3.one;

            // Auto-verify character forward axis (+Z in Unity) from foot_l -> ball_l!
            Transform bFoot = FindDeepChild(model.transform, "foot_l");
            Transform bBall = FindDeepChild(model.transform, "ball_l");
            if (bFoot != null && bBall != null)
            {
                Vector3 footToToe = bBall.position - bFoot.position;
                footToToe.y = 0f;
                if (Vector3.Dot(footToToe.normalized, root.transform.forward) < 0f)
                {
                    model.transform.localRotation = Quaternion.Euler(0f, 180f, 0f);
                    Debug.Log($"[BLEND PLAYTEST BUILDER] Auto-flipped {meta.folderName} Model Y+180° to face Unity +Z forward.");
                }
            }

            var anim = model.GetComponent<Animator>();
            if (anim == null) anim = model.AddComponent<Animator>();
            anim.runtimeAnimatorController = charCtrl;
            anim.applyRootMotion = false;
            anim.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            tps.animator = anim;

            // Assign clean ToonCharacterURP materials on Body + WaistRope and guarantee zero frustum pop-out invisibility!
            foreach (var r in model.GetComponentsInChildren<Renderer>(true))
            {
                r.gameObject.layer = LAYER_PLAYER;
                if (r is SkinnedMeshRenderer smr) smr.updateWhenOffscreen = true;
                bool isRope = r.name.IndexOf("WaistRope", StringComparison.OrdinalIgnoreCase) >= 0;
                Material targetMat = isRope ? pouchMat : charMat;
                var mats = new Material[r.sharedMaterials.Length];
                for (int m = 0; m < mats.Length; m++) mats[m] = targetMat;
                r.sharedMaterials = mats;
            }

            // Attach rigged SK_Prop_Slingshot to SOCKET_Slingshot_L (+90 X cancels FBX -90 X inside Z-up socket!)
            Transform sockSling = FindDeepChild(model.transform, "SOCKET_Slingshot_L");
            if (sockSling != null && slingPrefab != null)
            {
                GameObject sling = (GameObject)PrefabUtility.InstantiatePrefab(slingPrefab, sockSling);
                sling.name = "SK_Prop_Slingshot";
                sling.transform.localPosition = Vector3.zero;
                sling.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
                sling.transform.localScale = Vector3.one;

                // Disable baked Spline-IK Animator; BlendYoungstarTPSController drives real-time 2-hand elastic physics!
                var sAnim = sling.GetComponent<Animator>();
                if (sAnim != null) sAnim.enabled = false;
                tps.slingshotAnimator = null;

                foreach (var r in sling.GetComponentsInChildren<Renderer>(true))
                {
                    r.gameObject.layer = LAYER_PLAYER;
                    var mats = new Material[r.sharedMaterials.Length];
                    for (int m = 0; m < mats.Length; m++) mats[m] = slingMat;
                    r.sharedMaterials = mats;
                }
            }

            // Attach SM_Prop_AmmoPouch to SOCKET_AmmoPouch_R (+90 X cancels FBX -90 X inside Z-up socket!)
            Transform sockPouch = FindDeepChild(model.transform, "SOCKET_AmmoPouch_R");
            if (sockPouch != null && pouchPrefab != null)
            {
                GameObject pouch = (GameObject)PrefabUtility.InstantiatePrefab(pouchPrefab, sockPouch);
                pouch.name = "SM_Prop_AmmoPouch";
                pouch.transform.localPosition = Vector3.zero;
                pouch.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
                pouch.transform.localScale = Vector3.one;

                foreach (var r in pouch.GetComponentsInChildren<Renderer>(true))
                {
                    r.gameObject.layer = LAYER_PLAYER;
                    var mats = new Material[r.sharedMaterials.Length];
                    for (int m = 0; m < mats.Length; m++) mats[m] = pouchMat;
                    r.sharedMaterials = mats;
                }
            }

            if (meta.id == YoungstarHeroId.C01_Narda)
            {
                var bHandL = FindDeepChild(model.transform, "hand_l");
                var bSlingRoot = FindDeepChild(model.transform, "sling_root");
                var bBandL1 = FindDeepChild(model.transform, "band_l_01");
                var bBandR1 = FindDeepChild(model.transform, "band_r_01");
                if (bHandL != null && bSlingRoot != null && bBandL1 != null && bBandR1 != null)
                {
                    float dGrip = Vector3.Distance(bHandL.position, bSlingRoot.position);
                    Vector3 forkMid = (bBandL1.position + bBandR1.position) * 0.5f;
                    Vector3 forkAxis = (forkMid - bSlingRoot.position).normalized;
                    Debug.Log($"[BLEND PLAYTEST BUILDER] SOCKET AUDIT (C01_Narda): dist(hand_l, sling_root)={dGrip:F4}m (target ~0.050m), forkUpWorld={forkAxis}");
                }
            }

            if (meta.id == YoungstarHeroId.C01_Narda)
            {
                // Live Idle animation upright verification on a temp clone so we guarantee zero lying-down rigs!
                var probe = (GameObject)PrefabUtility.InstantiatePrefab(charPrefab);
                probe.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
                var idleClip = LoadClip($"Assets/Characters/{meta.folderName}/Animations", $"AN_{meta.folderName}_", "Idle");
                if (idleClip != null)
                {
                    idleClip.SampleAnimation(probe, 0.25f);
                    var pHead = FindDeepChild(probe.transform, "head");
                    var pPelvis = FindDeepChild(probe.transform, "pelvis");
                    var pFoot = FindDeepChild(probe.transform, "foot_l");
                    var pArm = FindDeepChild(probe.transform, $"{meta.folderName}_Armature");
                    var binds = AnimationUtility.GetCurveBindings(idleClip);
                    string samplePaths = string.Join(", ", binds.Select(b => b.path).Distinct().Take(6));
                    Debug.Log($"[BLEND PLAYTEST BUILDER] IDLE POSE AUDIT (C01_Narda): head={pHead?.position} pelvis={pPelvis?.position} foot={pFoot?.position} armLocalRot={pArm?.localEulerAngles} armScale={pArm?.localScale} clipPaths=[{samplePaths}]");
                }
                foreach (string skName in new[] { "Piko_HoldLoop", "PitikBulag_HoldLoop", "PitikBulag_FlickR", "Ult_BatoPik_HoldLoop", "Target_BatoPik_Throw_Rock" })
                {
                    var skClip = LoadClip($"Assets/Characters/{meta.folderName}/Animations", $"AN_{meta.folderName}_", skName);
                    if (skClip != null)
                    {
                        skClip.SampleAnimation(probe, 0.25f);
                        var pHead = FindDeepChild(probe.transform, "head");
                        var pHandR = FindDeepChild(probe.transform, "hand_r");
                        var pArm = FindDeepChild(probe.transform, $"{meta.folderName}_Armature");
                        Debug.Log($"[BLEND PLAYTEST BUILDER] SKILL POSE AUDIT ({skName}): head={pHead?.position} hand_r={pHandR?.position} armScale={pArm?.localScale}");
                        if (pArm != null && pArm.localScale.magnitude > 3f)
                            throw new Exception($"100x SCALE BUG DETECTED in {skName}: armScale={pArm.localScale}");
                    }
                }
                UnityEngine.Object.DestroyImmediate(probe);
            }

            // Unpack model PrefabInstance completely so removing the FBX auto-LODGroup is permanent (ZERO duplicate LODGroup warnings or cull conflicts!)
            if (PrefabUtility.IsPartOfPrefabInstance(model))
                PrefabUtility.UnpackPrefabInstance(model, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);

            // Strip any nested FBX LODGroups (from Model, Slingshot, AmmoPouch) so renderers belong ONLY to the unified root LODGroup!
            foreach (var oldLg in model.GetComponentsInChildren<LODGroup>(true))
                UnityEngine.Object.DestroyImmediate(oldLg);

            // Build unified LODGroup collecting all _LOD0, _LOD1, _LOD2 renderers across Body + WaistRope + Slingshot + AmmoPouch!
            // Keep Slingshot & AmmoPouch visible across all LODs and set LOD2 cutoff to 0.0001f so kids NEVER cull invisible!
            var l0 = new List<Renderer>();
            var l1 = new List<Renderer>();
            var l2 = new List<Renderer>();
            foreach (var r in root.GetComponentsInChildren<Renderer>(true))
            {
                if (r is SkinnedMeshRenderer smr) smr.updateWhenOffscreen = true;
                if (r.name.EndsWith("_LOD2", StringComparison.OrdinalIgnoreCase)) l2.Add(r);
                else if (r.name.EndsWith("_LOD1", StringComparison.OrdinalIgnoreCase)) l1.Add(r);
                else if (r.name.EndsWith("_LOD0", StringComparison.OrdinalIgnoreCase)) l0.Add(r);
                else { l0.Add(r); l1.Add(r); l2.Add(r); }
            }
            var lodGroup = root.AddComponent<LODGroup>();
            var lods = new List<LOD> { new LOD(0.25f, l0.ToArray()) };
            if (l1.Count > 0) lods.Add(new LOD(0.08f, l1.ToArray()));
            if (l2.Count > 0) lods.Add(new LOD(0.0001f, l2.ToArray()));
            lodGroup.SetLODs(lods.ToArray());
            lodGroup.RecalculateBounds();

            return tps;
        }

        private static Transform FindDeepChild(Transform parent, string name)
        {
            foreach (Transform tr in parent.GetComponentsInChildren<Transform>(true))
                if (tr.name.Equals(name, StringComparison.OrdinalIgnoreCase))
                    return tr;
            return null;
        }

        private static void SetupPixarOWLightingAndVolume()
        {
            // Calibrated Golden-Afternoon Cavite Directional Sun (warm honey-apricot, zero whiteout!)
            GameObject sunGo = new GameObject("SUN_PixarOW_GoldenAfternoon");
            var sun = sunGo.AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.color = new Color(1.0f, 0.89f, 0.68f, 1f);
            sun.intensity = 1.42f;
            sun.shadows = LightShadows.Soft;
            sun.shadowStrength = 0.72f;
            sunGo.transform.rotation = Quaternion.Euler(26f, 138f, 0f);
            RenderSettings.sun = sun;

            // Balanced Cerulean-Lavender Trilight Ambient (rich chromatic Pixar shadows!)
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor     = new Color(0.38f, 0.56f, 0.76f, 1f);
            RenderSettings.ambientEquatorColor = new Color(0.64f, 0.56f, 0.48f, 1f);
            RenderSettings.ambientGroundColor  = new Color(0.28f, 0.24f, 0.34f, 1f);

            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogColor = new Color(0.82f, 0.79f, 0.86f, 1f);
            RenderSettings.fogStartDistance = 95f;
            RenderSettings.fogEndDistance = 520f;

            // Procedural Golden-Cerulean Skybox Material
            Shader skyShader = Shader.Find("Skybox/Procedural");
            if (skyShader != null)
            {
                string skyPath = "Assets/Maps/BLEND/Materials/MAT_BLEND_PixarSky.mat";
                Material skyMat = AssetDatabase.LoadAssetAtPath<Material>(skyPath);
                if (skyMat == null)
                {
                    skyMat = new Material(skyShader);
                    AssetDatabase.CreateAsset(skyMat, skyPath);
                }
                skyMat.SetFloat("_SunSize", 0.045f);
                skyMat.SetFloat("_AtmosphereThickness", 1.10f);
                skyMat.SetColor("_SkyTint", new Color(0.42f, 0.66f, 0.92f, 1f));
                skyMat.SetColor("_GroundColor", new Color(0.66f, 0.58f, 0.56f, 1f));
                skyMat.SetFloat("_Exposure", 1.05f);
                EditorUtility.SetDirty(skyMat);
                RenderSettings.skybox = skyMat;
            }

            // URP Global Volume (ACES Tonemapping + Controlled Pixar Bloom)
            GameObject volGo = new GameObject("GlobalVolume_PixarOW");
            var vol = volGo.AddComponent<Volume>();
            vol.isGlobal = true;
            string profPath = "Assets/Settings/BLEND_PixarOW_VolumeProfile.asset";
            VolumeProfile prof = AssetDatabase.LoadAssetAtPath<VolumeProfile>(profPath);
            if (prof == null)
            {
                prof = ScriptableObject.CreateInstance<VolumeProfile>();
                AssetDatabase.CreateAsset(prof, profPath);
            }
            if (!prof.TryGet<Tonemapping>(out var tm)) tm = prof.Add<Tonemapping>(true);
            tm.mode.Override(TonemappingMode.ACES);

            if (!prof.TryGet<Bloom>(out var bloom)) bloom = prof.Add<Bloom>(true);
            bloom.threshold.Override(1.15f);
            bloom.intensity.Override(0.22f);
            bloom.scatter.Override(0.60f);

            if (!prof.TryGet<ColorAdjustments>(out var ca)) ca = prof.Add<ColorAdjustments>(true);
            ca.postExposure.Override(-0.12f);
            ca.saturation.Override(10f);
            ca.contrast.Override(8f);

            vol.sharedProfile = prof;
            EditorUtility.SetDirty(prof);
        }
    }
}
#endif
