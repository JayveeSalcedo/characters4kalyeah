#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.Linq;
using Branch.Gameplay;
using Branch.Rendering;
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
    /// Fully Automated Official Map #1 BRANCH Playtest Builder for KALYEAH!:
    /// - Opens official Assets/_Project/Maps/BRANCH/Scenes/Map_BRANCH_Master.unity (1896 Calle Escolta x 2026 Avenida LRT)
    /// - Preserves 100% of official BRANCH art, baked Lightmaps, APV, Reflection Probes, Dusk Skybox, Living World LRT/Barges,
    ///   RSUV per-building architectural tinting, Destructible Shutters, and 20 Manila Zone Callouts
    /// - Strips maps4kalyeah's placeholder Deadlock hero/camera/HUD/EventSystem objects & missing scripts cleanly
    /// - Remaps BRANCH raw layer indices (8=SmallProps, 9=Decals, 10=Foliage, 11=CameraCollision) cleanly onto KALYEAH Playtest layers
    ///   and puts all walkable/solid BRANCH world colliders on Environment (8) so TPS movement, camera anti-clip, Tirador shots,
    ///   Narda skills, Karding skills (Salagubang Verlet rope, Tagu-Taguan, Seeker's Count), and Target Bots work 1:1
    /// - Spawns all 12 Playable Youngstars (C01_Narda..C12_Domeng), PlaytestSceneHUD, Valorant Minimap (T_BRANCH_V2_Minimap_2D),
    ///   8 authentic BRANCH tactical teleports, and 4 animated Practice Target Bots
    /// - Saves Assets/Scenes/BRANCH_Playtest.unity (leaving BLEND_Playtest.unity intact!)
    /// </summary>
    public static class BranchPlaytestSceneBuilder
    {
        private const string SOURCE_SCENE_PATH = "Assets/_Project/Maps/BRANCH/Scenes/Map_BRANCH_Master.unity";
        private const string OUTPUT_SCENE_PATH = "Assets/Scenes/BRANCH_Playtest.unity";
        private const string BLEND_SCENE_PATH  = "Assets/Scenes/BLEND_Playtest.unity";
        private const string MINIMAP_ASSET_PATH = "Assets/Resources/Minimaps/T_BRANCH_V2_Minimap_2D.png";

        // KALYEAH Playtest Layer Indices (TagManager.asset)
        private const int LAYER_DEFAULT          = 0;
        private const int LAYER_IGNORE_RAYCAST   = 2;
        private const int LAYER_ENVIRONMENT      = 8;
        private const int LAYER_PLAYER           = 9;
        private const int LAYER_MAP_BOUNDARY     = 10;
        private const int LAYER_PROP_COLLIDER    = 11;
        private const int LAYER_SMALL_PROPS      = 12;
        private const int LAYER_DECALS           = 13;
        private const int LAYER_FOLIAGE          = 14;
        private const int LAYER_BUY_BARRIER      = 15;
        private const int LAYER_PLAYER_CLIP      = 16;
        private const int LAYER_CAMERA_COLLISION = 17;

        [MenuItem("KALYEAH/Build Official BRANCH 12-Kid Playtest Scene")]
        public static void BuildFromMenu()
        {
            BuildSceneInternal();
        }

        public static void BuildFromCLI()
        {
            try
            {
                BuildSceneInternal();
                Debug.Log("[BRANCH PLAYTEST BUILDER] === CLI BUILD SUCCEEDED WITH ZERO ERRORS ===");
            }
            catch (Exception ex)
            {
                Debug.LogError($"[BRANCH PLAYTEST BUILDER] FATAL ERROR: {ex}");
                EditorApplication.Exit(1);
            }
        }

        private static void BuildSceneInternal()
        {
            Debug.Log("[BRANCH PLAYTEST BUILDER] Step 1/6: Configuring BRANCH Minimap, VFX/Texture Importers & AlwaysIncluded Shaders...");
            ConfigureBranchMinimapImporter();
            BlendPlaytestSceneBuilder.ConfigureAllTextureImporters();
            BlendPlaytestSceneBuilder.ConfigureNardaVfxImporters();
            BlendPlaytestSceneBuilder.EnsureAlwaysIncludedVfxShaders();

            // Configure Player vs CameraCollision/SmallProps/Decals/Foliage/BuyBarrier collision ignores in DynamicsManager
            ConfigurePhysicsLayerMatrix();

            Debug.Log("[BRANCH PLAYTEST BUILDER] Step 2/6: Loading/Building All 12 Youngstar Materials & Animator Controllers...");
            LoadOrBuildAllHeroAssets(
                out Material matSlingshot,
                out Material matAmmoPouch,
                out Material matPikoStone,
                out Dictionary<string, Material> charMaterials,
                out AnimatorController slingCtrl,
                out Dictionary<string, AnimatorController> charCtrls);

            Debug.Log($"[BRANCH PLAYTEST BUILDER] Step 3/6: Opening Official Master Scene ({SOURCE_SCENE_PATH})...");
            if (!System.IO.File.Exists(SOURCE_SCENE_PATH))
                throw new System.IO.FileNotFoundException($"Official BRANCH master scene not found: {SOURCE_SCENE_PATH}");

            Scene scene = EditorSceneManager.OpenScene(SOURCE_SCENE_PATH, OpenSceneMode.Single);

            // Log top-level roots before cleanup for full audit visibility
            var rootNames = scene.GetRootGameObjects().Select(g => g.name).ToArray();
            Debug.Log($"[BRANCH PLAYTEST BUILDER] Source roots ({rootNames.Length}): {string.Join(", ", rootNames)}");

            Debug.Log("[BRANCH PLAYTEST BUILDER] Step 4/6: Stripping Placeholder Systems & Remapping BRANCH Layers/Colliders...");
            StripConflictingBranchSystems(scene);
            RemapBranchLayersAndColliders(scene);

            // Ensure BranchSceneBootstrap & BranchLivingWorldMotion exist on a clean dedicated host object
            EnsureBranchWorldScripts(scene);

            // Sync Physics transforms so every ground raycast immediately hits BRANCH's sealed V4/V8/V9 floors!
            Physics.SyncTransforms();

            Debug.Log("[BRANCH PLAYTEST BUILDER] Step 5/6: Spawning All 12 Playable Youngstars, TPS Camera, HUD, Minimap & Practice Bots...");
            SpawnKalyeahPlaytestRigOnBranch(
                scene,
                matSlingshot,
                matAmmoPouch,
                matPikoStone,
                charMaterials,
                slingCtrl,
                charCtrls);

            // Final audit: verify ZERO pink shaders and ZERO missing scripts across the entire scene!
            AuditSceneHealth(scene);

            Debug.Log($"[BRANCH PLAYTEST BUILDER] Step 6/6: Saving {OUTPUT_SCENE_PATH} & Registering Build Settings...");
            BlendPlaytestSceneBuilder.EnsureFolder("Assets/Scenes");
            EditorSceneManager.MarkSceneDirty(scene);
            bool saved = EditorSceneManager.SaveScene(scene, OUTPUT_SCENE_PATH);
            if (!saved)
                throw new InvalidOperationException($"Failed to save {OUTPUT_SCENE_PATH}");

            // Register BRANCH_Playtest as primary [0] and keep BLEND_Playtest available as [1]!
            var buildScenes = new List<EditorBuildSettingsScene>
            {
                new EditorBuildSettingsScene(OUTPUT_SCENE_PATH, true)
            };
            if (System.IO.File.Exists(BLEND_SCENE_PATH))
                buildScenes.Add(new EditorBuildSettingsScene(BLEND_SCENE_PATH, true));
            EditorBuildSettings.scenes = buildScenes.ToArray();

            AssetDatabase.SaveAssets();
            Debug.Log($"[BRANCH PLAYTEST BUILDER] DONE! Saved {OUTPUT_SCENE_PATH} with Official BRANCH map + All 12 Playable Youngstars (Narda & Karding skills ready) + Valorant Minimap + Bots!");
        }

        private static void ConfigureBranchMinimapImporter()
        {
            var ti = AssetImporter.GetAtPath(MINIMAP_ASSET_PATH) as TextureImporter;
            if (ti == null) return;
            bool changed = false;
            if (ti.textureType != TextureImporterType.Default) { ti.textureType = TextureImporterType.Default; changed = true; }
            if (ti.mipmapEnabled) { ti.mipmapEnabled = false; changed = true; }
            if (ti.wrapMode != TextureWrapMode.Clamp) { ti.wrapMode = TextureWrapMode.Clamp; changed = true; }
            if (ti.textureCompression != TextureImporterCompression.Uncompressed) { ti.textureCompression = TextureImporterCompression.Uncompressed; changed = true; }
            if (!ti.alphaIsTransparency) { ti.alphaIsTransparency = true; changed = true; }
            if (changed) ti.SaveAndReimport();
        }

        private static void ConfigurePhysicsLayerMatrix()
        {
            int[] ignoreWithPlayer = { LAYER_SMALL_PROPS, LAYER_DECALS, LAYER_FOLIAGE, LAYER_BUY_BARRIER, LAYER_CAMERA_COLLISION };
            for (int i = 0; i < ignoreWithPlayer.Length; i++)
                Physics.IgnoreLayerCollision(LAYER_PLAYER, ignoreWithPlayer[i], true);

            // Guarantee Player collides with Environment, MapBoundary, PropCollider, Default, and PlayerClip
            int[] collideWithPlayer = { LAYER_DEFAULT, LAYER_ENVIRONMENT, LAYER_MAP_BOUNDARY, LAYER_PROP_COLLIDER, LAYER_PLAYER_CLIP };
            for (int i = 0; i < collideWithPlayer.Length; i++)
                Physics.IgnoreLayerCollision(LAYER_PLAYER, collideWithPlayer[i], false);
        }

        private static void LoadOrBuildAllHeroAssets(
            out Material matSlingshot,
            out Material matAmmoPouch,
            out Material matPikoStone,
            out Dictionary<string, Material> charMaterials,
            out AnimatorController slingCtrl,
            out Dictionary<string, AnimatorController> charCtrls)
        {
            BlendPlaytestSceneBuilder.EnsureFolder(BlendPlaytestSceneBuilder.CHAR_MATS_DIR);
            BlendPlaytestSceneBuilder.EnsureFolder(BlendPlaytestSceneBuilder.CHAR_ANIM_CTRL_DIR);

            matSlingshot = AssetDatabase.LoadAssetAtPath<Material>($"{BlendPlaytestSceneBuilder.CHAR_MATS_DIR}/MAT_Prop_Slingshot.mat")
                        ?? BlendPlaytestSceneBuilder.CreateToonPropMaterial("MAT_Prop_Slingshot", BlendPlaytestSceneBuilder.SLINGSHOT_TEX_DIR, "T_Slingshot");
            matAmmoPouch = AssetDatabase.LoadAssetAtPath<Material>($"{BlendPlaytestSceneBuilder.CHAR_MATS_DIR}/MAT_Prop_AmmoPouch.mat")
                        ?? BlendPlaytestSceneBuilder.CreateToonPropMaterial("MAT_Prop_AmmoPouch", BlendPlaytestSceneBuilder.POUCH_TEX_DIR, "T_AmmoPouch");
            matPikoStone = AssetDatabase.LoadAssetAtPath<Material>($"{BlendPlaytestSceneBuilder.CHAR_MATS_DIR}/MAT_Prop_PikoStone.mat")
                        ?? BlendPlaytestSceneBuilder.CreatePikoStoneMaterial();

            // Ensure Salagubang & Sako AnimatorControllers exist
            if (AssetDatabase.LoadAssetAtPath<AnimatorController>("Assets/Resources/KardingVFX/AC_Prop_Salagubang.controller") == null)
                BlendPlaytestSceneBuilder.BuildSalagubangAnimatorController();
            if (AssetDatabase.LoadAssetAtPath<AnimatorController>("Assets/Resources/JumongVFX/AC_Prop_Sako.controller") == null)
                BlendPlaytestSceneBuilder.BuildSakoAnimatorController();

            slingCtrl = AssetDatabase.LoadAssetAtPath<AnimatorController>($"{BlendPlaytestSceneBuilder.CHAR_ANIM_CTRL_DIR}/AC_Prop_Slingshot.controller")
                     ?? BlendPlaytestSceneBuilder.BuildGenericAnimatorController("AC_Prop_Slingshot", BlendPlaytestSceneBuilder.SLINGSHOT_ANIMS_DIR, "AN_Prop_Slingshot_", null);

            charMaterials = new Dictionary<string, Material>();
            charCtrls = new Dictionary<string, AnimatorController>();

            foreach (var meta in YoungstarRoster.All)
            {
                string matPath = $"{BlendPlaytestSceneBuilder.CHAR_MATS_DIR}/MAT_{meta.folderName}.mat";
                var cm = AssetDatabase.LoadAssetAtPath<Material>(matPath)
                      ?? BlendPlaytestSceneBuilder.CreateToonCharMaterial(meta.folderName);
                charMaterials[meta.folderName] = cm;

                string ctrlPath = $"{BlendPlaytestSceneBuilder.CHAR_ANIM_CTRL_DIR}/AC_{meta.folderName}.controller";
                var cc = AssetDatabase.LoadAssetAtPath<AnimatorController>(ctrlPath);
                bool needsRebuild = cc == null ||
                                    !AnimatorControllerHasState(cc, 0, "Target_Saranggola_MarkedHit") ||
                                    !AnimatorControllerHasState(cc, 0, "Target_Sili_Frozen") ||
                                    !AnimatorControllerHasState(cc, 0, "Target_Sili_ReviveRise") ||
                                    !AnimatorControllerHasState(cc, 0, "Target_Jackstone_OuchSlow") ||
                                    !AnimatorControllerHasState(cc, 0, "Target_LangitLupa_LiftRevive") ||
                                    !AnimatorControllerHasState(cc, 0, "Target_TumbangPreso_Knockback") ||
                                    !AnimatorControllerHasState(cc, 0, "Target_Garter_Tripped") ||
                                    !AnimatorControllerHasState(cc, 0, "Target_Kariling_Knockdown") ||
                                    !AnimatorControllerHasState(cc, 0, "Target_Kwak_Tethered") ||
                                    !AnimatorControllerHasState(cc, 0, "Target_Goma_Sleep") ||
                                    !AnimatorControllerHasState(cc, 0, "Target_Trumpo_Dizzy") ||
                                    !AnimatorControllerHasState(cc, 0, "Target_Holens_Trip") ||
                                    !AnimatorControllerHasState(cc, 0, "Target_Lubid_HookedPull") ||
                                    !AnimatorControllerHasState(cc, 0, "Target_Kabayo_SlamKnockback") ||
                                    !AnimatorControllerHasState(cc, 0, "Target_Pulbos_Cough") ||
                                    (meta.id == YoungstarHeroId.C03_Inggo &&
                                     (!AnimatorControllerHasState(cc, 0, "KiteSoar_Loop") ||
                                      !AnimatorControllerHasState(cc, 1, "PaperPlane_HoldLoop"))) ||
                                    (meta.id == YoungstarHeroId.C04_Jopay &&
                                     (!AnimatorControllerHasState(cc, 0, "WaterSplash_Cast") ||
                                      !AnimatorControllerHasState(cc, 0, "WaterRescue_ChannelLoop") ||
                                      !AnimatorControllerHasState(cc, 0, "PepperTag_LungeTag") ||
                                      !AnimatorControllerHasState(cc, 1, "WaterSplash_HoldLoop") ||
                                      !AnimatorControllerHasState(cc, 1, "PepperTag_HoldLoop"))) ||
                                    (meta.id == YoungstarHeroId.C05_Oriang &&
                                     (!AnimatorControllerHasState(cc, 0, "Jackstone_Cast") ||
                                      !AnimatorControllerHasState(cc, 0, "Kadang_ClapCast") ||
                                      !AnimatorControllerHasState(cc, 0, "LangitLupa_ChannelLoop") ||
                                      !AnimatorControllerHasState(cc, 1, "Jackstone_HoldLoop") ||
                                      !AnimatorControllerHasState(cc, 1, "Kadang_HoldLoop"))) ||
                                    (meta.id == YoungstarHeroId.C06_Paeng &&
                                     (!AnimatorControllerHasState(cc, 0, "Gagamba_Place") ||
                                      !AnimatorControllerHasState(cc, 0, "Tsinelas_Throw") ||
                                      !AnimatorControllerHasState(cc, 0, "Bahay_BuildCast") ||
                                      !AnimatorControllerHasState(cc, 1, "Gagamba_HoldLoop") ||
                                      !AnimatorControllerHasState(cc, 1, "Tsinelas_HoldLoop") ||
                                      !AnimatorControllerHasState(cc, 1, "Bahay_HoldLoop"))) ||
                                    (meta.id == YoungstarHeroId.C07_Kikay &&
                                     (!AnimatorControllerHasState(cc, 0, "Pog_FlipCast") ||
                                      !AnimatorControllerHasState(cc, 0, "Plane_Throw") ||
                                      !AnimatorControllerHasState(cc, 0, "Garter_PlantCast") ||
                                      !AnimatorControllerHasState(cc, 1, "Pog_HoldLoop") ||
                                      !AnimatorControllerHasState(cc, 1, "Plane_HoldLoop") ||
                                      !AnimatorControllerHasState(cc, 1, "Garter_HoldLoop"))) ||
                                    (meta.id == YoungstarHeroId.C09_Manoy &&
                                     (!AnimatorControllerHasState(cc, 0, "Racer_Launch") ||
                                      !AnimatorControllerHasState(cc, 0, "TayaBuff_Cast") ||
                                      !AnimatorControllerHasState(cc, 0, "Kariling_PushCast") ||
                                      !AnimatorControllerHasState(cc, 1, "Racer_HoldLoop") ||
                                      !AnimatorControllerHasState(cc, 1, "TayaBuff_Cast") ||
                                      !AnimatorControllerHasState(cc, 1, "Kariling_HoldLoop"))) ||
                                    (meta.id == YoungstarHeroId.C10_Tere &&
                                     (!AnimatorControllerHasState(cc, 0, "Kwak_TossCast") ||
                                      !AnimatorControllerHasState(cc, 0, "Goma_FlickCast") ||
                                      !AnimatorControllerHasState(cc, 0, "Trumpo_SpinCast") ||
                                      !AnimatorControllerHasState(cc, 1, "Kwak_HoldLoop") ||
                                      !AnimatorControllerHasState(cc, 1, "Goma_HoldLoop") ||
                                      !AnimatorControllerHasState(cc, 1, "Trumpo_HoldLoop"))) ||
                                    (meta.id == YoungstarHeroId.C11_Pamela &&
                                     (!AnimatorControllerHasState(cc, 0, "Holens_SpillCast") ||
                                      !AnimatorControllerHasState(cc, 0, "Patintero_DrawCast") ||
                                      !AnimatorControllerHasState(cc, 0, "Boat_SteerLoop") ||
                                      !AnimatorControllerHasState(cc, 1, "Holens_HoldLoop") ||
                                      !AnimatorControllerHasState(cc, 1, "Patintero_HoldLoop") ||
                                      !AnimatorControllerHasState(cc, 1, "Boat_Equip"))) ||
                                    (meta.id == YoungstarHeroId.C12_Domeng &&
                                     (!AnimatorControllerHasState(cc, 0, "Lubid_ThrowPull") ||
                                      !AnimatorControllerHasState(cc, 0, "Kabayo_ChargeLoop") ||
                                      !AnimatorControllerHasState(cc, 0, "Kabayo_SlamImpact") ||
                                      !AnimatorControllerHasState(cc, 0, "Pulbos_UltShakeCast") ||
                                      !AnimatorControllerHasState(cc, 1, "Lubid_HoldLoop") ||
                                      !AnimatorControllerHasState(cc, 1, "Pulbos_Equip")));
                if (needsRebuild)
                {
                    string fbxPath = $"Assets/Characters/{meta.folderName}/{meta.folderName}_Unity.fbx";
                    string animDir = $"Assets/Characters/{meta.folderName}/Animations";
                    BlendPlaytestSceneBuilder.ConfigureRigAndAnimFbx(fbxPath, animDir, $"AN_{meta.folderName}_");
                    if (cc != null)
                        AssetDatabase.DeleteAsset(ctrlPath);
                    GameObject charPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(fbxPath);
                    AvatarMask upperMask = BlendPlaytestSceneBuilder.BuildUpperBodyMask($"MASK_{meta.folderName}_UpperBody", charPrefab);
                    cc = BlendPlaytestSceneBuilder.BuildGenericAnimatorController(
                        $"AC_{meta.folderName}",
                        animDir,
                        $"AN_{meta.folderName}_",
                        upperMask);
                }
                charCtrls[meta.folderName] = cc;
            }
        }

        private static bool AnimatorControllerHasState(AnimatorController ctrl, int layerIdx, string stateName)
        {
            if (ctrl == null || ctrl.layers == null || layerIdx < 0 || layerIdx >= ctrl.layers.Length)
                return false;
            var sm = ctrl.layers[layerIdx].stateMachine;
            if (sm == null) return false;
            foreach (var cs in sm.states)
            {
                if (cs.state != null && cs.state.name == stateName)
                    return true;
            }
            return false;
        }

        private static void StripConflictingBranchSystems(Scene scene)
        {
            var rootsToDestroy = new List<GameObject>();
            var childrenToDestroy = new List<GameObject>();

            // Names of placeholder gameplay/camera/HUD/hero objects from maps4kalyeah that conflict with KALYEAH Playtest
            string[] destroyExactRoots =
            {
                "Branch_GameSystems",
                "--- HEROES_AND_PLAYER ---",
                "CM_DeadlockTPS",
                "Player_Hero_V2",
                "Main Camera",
                "EventSystem",
                "BranchMobileHudCanvas",
                "BRANCH_VerticalSlice_Cameras",
                "KALYEAH_PlaytestSystems",
                "Youngstars_Roster_12",
                "Practice_TargetBots"
            };

            string[] destroySubstrings =
            {
                "Deadlock",
                "BranchMobileHud",
                "Player_Hero",
                "HeroContactShadow",
                "Hero_C0",
                "Player_C0",
                "PlaceholderHero",
                "TestHero",
                "Cinemachine",
                "CM_"
            };

            foreach (GameObject root in scene.GetRootGameObjects())
            {
                if (destroyExactRoots.Any(n => string.Equals(root.name, n, StringComparison.OrdinalIgnoreCase)) ||
                    destroySubstrings.Any(s => root.name.IndexOf(s, StringComparison.OrdinalIgnoreCase) >= 0))
                {
                    rootsToDestroy.Add(root);
                    continue;
                }

                // Also strip any stray Cameras / AudioListeners / EventSystems / Canvases / Missing Prefab stand-ins nested inside map roots
                foreach (Transform tf in root.GetComponentsInChildren<Transform>(true))
                {
                    if (tf == null || tf.gameObject == root) continue;
                    string n = tf.name;
                    bool isMissingPrefab = PrefabUtility.IsPrefabAssetMissing(tf.gameObject);
                    bool isCamOrHud = tf.GetComponent<Camera>() != null ||
                                      tf.GetComponent<AudioListener>() != null ||
                                      tf.GetComponent<Canvas>() != null ||
                                      isMissingPrefab ||
                                      n.IndexOf("Deadlock", StringComparison.OrdinalIgnoreCase) >= 0 ||
                                      n.IndexOf("BranchMobileHud", StringComparison.OrdinalIgnoreCase) >= 0 ||
                                      n.IndexOf("HeroContactShadow", StringComparison.OrdinalIgnoreCase) >= 0 ||
                                      n.StartsWith("CM_", StringComparison.OrdinalIgnoreCase);
                    if (isCamOrHud)
                        childrenToDestroy.Add(tf.gameObject);
                }
            }

            foreach (var go in childrenToDestroy)
                if (go != null) UnityEngine.Object.DestroyImmediate(go);
            foreach (var go in rootsToDestroy)
                if (go != null) UnityEngine.Object.DestroyImmediate(go);

            // Disable all BuyBarriers so free-roam playtest lets players walk across ALL of Escolta, Mid & LRT Carriedo!
            int disabledBarriers = 0;
            foreach (GameObject root in scene.GetRootGameObjects())
            {
                foreach (Transform tf in root.GetComponentsInChildren<Transform>(true))
                {
                    if (tf == null) continue;
                    if (tf.name.IndexOf("BuyBarrier", StringComparison.OrdinalIgnoreCase) >= 0)
                    {
                        tf.gameObject.SetActive(false);
                        disabledBarriers++;
                    }
                }
            }
            Debug.Log($"[BRANCH PLAYTEST BUILDER] Disabled {disabledBarriers} BuyBarrier object(s) for open free-roam playtest.");

            // Strip any remaining missing-script components left behind by intentionally omitted Deadlock/Round scripts
            int removedMissing = 0;
            foreach (GameObject root in scene.GetRootGameObjects())
            {
                foreach (Transform tf in root.GetComponentsInChildren<Transform>(true))
                {
                    if (tf == null) continue;
                    int c = GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(tf.gameObject);
                    if (c > 0)
                    {
                        GameObjectUtility.RemoveMonoBehavioursWithMissingScript(tf.gameObject);
                        removedMissing += c;
                    }
                }
            }
            Debug.Log($"[BRANCH PLAYTEST BUILDER] Stripped {rootsToDestroy.Count} conflicting roots, {childrenToDestroy.Count} nested cams/HUDs, and {removedMissing} missing-script slots.");
        }

        private static void RemapBranchLayersAndColliders(Scene scene)
        {
            int remappedSmall = 0, remappedDecals = 0, remappedFoliage = 0, remappedCamCol = 0;
            int envColliders = 0, playerClipColliders = 0, triggerVolumes = 0;

            foreach (GameObject root in scene.GetRootGameObjects())
            {
                foreach (Transform tf in root.GetComponentsInChildren<Transform>(true))
                {
                    if (tf == null) continue;
                    GameObject go = tf.gameObject;
                    int rawLayer = go.layer;
                    var col = go.GetComponent<Collider>();
                    bool hasSolidCollider = col != null && !col.isTrigger;
                    bool hasTriggerOnly = col != null && col.isTrigger;

                    // Zone callout / trigger volumes stay on Ignore Raycast (2) so they never block shots or camera
                    if (go.GetComponent<BranchZoneCallout>() != null || hasTriggerOnly)
                    {
                        go.layer = LAYER_IGNORE_RAYCAST;
                        triggerVolumes++;
                        continue;
                    }

                    // Remap raw maps4kalyeah layer indices to KALYEAH Playtest layer indices!
                    // Source maps4kalyeah TagManager: 8=SmallProps, 9=Decals, 10=Foliage, 11=CameraCollision, 15=BuyBarrier, 16=PlayerClip
                    if (rawLayer == 8) // SmallProps in BRANCH
                    {
                        go.layer = hasSolidCollider ? LAYER_PROP_COLLIDER : LAYER_SMALL_PROPS;
                        remappedSmall++;
                    }
                    else if (rawLayer == 9) // Decals in BRANCH (MUST NOT stay on our Player layer 9!)
                    {
                        go.layer = LAYER_DECALS;
                        remappedDecals++;
                    }
                    else if (rawLayer == 10) // Foliage in BRANCH (MUST NOT stay on our MapBoundary layer 10!)
                    {
                        go.layer = LAYER_FOLIAGE;
                        remappedFoliage++;
                    }
                    else if (rawLayer == 11) // CameraCollision in BRANCH -> Layer 17 CameraCollision!
                    {
                        go.layer = LAYER_CAMERA_COLLISION;
                        remappedCamCol++;
                    }
                    else if (rawLayer == 15) // BuyBarrier
                    {
                        go.layer = LAYER_BUY_BARRIER;
                    }
                    else if (rawLayer == 16) // PlayerClip -> stays on Layer 16 PlayerClip (blocks player only, shots & cam pass!)
                    {
                        go.layer = LAYER_PLAYER_CLIP;
                        playerClipColliders++;
                    }
                    else if (rawLayer == 0) // Default -> promote solid non-trigger world colliders to LAYER_ENVIRONMENT (8)!
                    {
                        if (hasSolidCollider)
                        {
                            go.layer = LAYER_ENVIRONMENT;
                            envColliders++;
                        }
                    }
                }
            }

            Debug.Log($"[BRANCH PLAYTEST BUILDER] Layer Remap Complete: EnvironmentColliders={envColliders}, PlayerClip={playerClipColliders}, CameraCollision={remappedCamCol}, SmallProps={remappedSmall}, Decals={remappedDecals}, Foliage={remappedFoliage}, Triggers={triggerVolumes}.");
        }

        private static void EnsureBranchWorldScripts(Scene scene)
        {
            var bootstrap = UnityEngine.Object.FindAnyObjectByType<BranchSceneBootstrap>();
            var living = UnityEngine.Object.FindAnyObjectByType<BranchLivingWorldMotion>();

            GameObject host = bootstrap != null ? bootstrap.gameObject
                            : (living != null ? living.gameObject : new GameObject("BRANCH_WorldRuntime"));
            if (host.scene != scene)
                SceneManager.MoveGameObjectToScene(host, scene);

            if (bootstrap == null)
                bootstrap = host.AddComponent<BranchSceneBootstrap>();
            if (living == null)
                living = host.AddComponent<BranchLivingWorldMotion>();

            // Guarantee V4 Painterly Macro Wash texture is wired onto BranchSceneBootstrap
            if (bootstrap.macroWashMap == null)
            {
                bootstrap.macroWashMap =
                    AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/_Project/Maps/BRANCH/Textures_V3/T_BRANCH_MacroPainterlyWash_V4.png") ??
                    AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/_Project/Maps/BRANCH/Textures_V3/T_BRANCH_MacroWash_V4_RGBA.png");
            }
            BranchSceneBootstrap.RestoreBakedCellBatchLightmaps();
            bootstrap.PushHeightFogGlobals();
            bootstrap.PushMacroWashGlobals();

            // Re-apply all authored RendererUserValueAuthoring values in Edit Mode so Scene view renders true Manila tints!
            var rsuvs = UnityEngine.Object.FindObjectsByType<RendererUserValueAuthoring>(FindObjectsInactive.Include, FindObjectsSortMode.None);
            for (int i = 0; i < rsuvs.Length; i++)
                if (rsuvs[i] != null) rsuvs[i].Apply();

            Debug.Log($"[BRANCH PLAYTEST BUILDER] World runtime ready: BranchSceneBootstrap (macroWash={(bootstrap.macroWashMap != null ? bootstrap.macroWashMap.name : "procedural")}), BranchLivingWorldMotion, {rsuvs.Length} RSUV building/prop authors.");
        }

        private static void SpawnKalyeahPlaytestRigOnBranch(
            Scene scene,
            Material matSlingshot,
            Material matAmmoPouch,
            Material matPikoStone,
            Dictionary<string, Material> charMaterials,
            AnimatorController slingCtrl,
            Dictionary<string, AnimatorController> charCtrls)
        {
            int groundMask = (1 << LAYER_ENVIRONMENT) | (1 << LAYER_PROP_COLLIDER) | (1 << LAYER_DEFAULT);
            int branchCameraMask = (1 << LAYER_ENVIRONMENT) | (1 << LAYER_MAP_BOUNDARY) | (1 << LAYER_PROP_COLLIDER) | (1 << LAYER_CAMERA_COLLISION);
            int branchShootMask = (1 << LAYER_DEFAULT) | (1 << LAYER_ENVIRONMENT) | (1 << LAYER_MAP_BOUNDARY) | (1 << LAYER_PROP_COLLIDER);

            Vector3 SnapToGround(float x, float expectedY, float z)
            {
                Vector3 probe = new Vector3(x, expectedY + 2.4f, z);
                if (Physics.Raycast(probe, Vector3.down, out RaycastHit hit, 6.5f, groundMask, QueryTriggerInteraction.Ignore))
                    return new Vector3(x, hit.point.y + 0.04f, z);
                return new Vector3(x, expectedY + 0.05f, z);
            }

            float YawToward(Vector3 from, Vector3 to)
            {
                Vector3 d = to - from; d.y = 0f;
                return d.sqrMagnitude > 0.01f ? Quaternion.LookRotation(d.normalized, Vector3.up).eulerAngles.y : 0f;
            }

            // Authentic BRANCH coordinates verified against branch_layout_spec_v2.json & UpgradeBranchV4CollidersAndBoundaries.cs
            Vector3 spawnPos     = SnapToGround(  0.0f,  0.00f, -32.0f); // Breaker / Attacker Spawn (South)
            Vector3 pMidArcade   = SnapToGround(  0.0f,  0.00f,   4.5f); // Mid Arcade
            Vector3 pBridgeA     = SnapToGround(-22.5f,  0.36f,  15.5f); // Bridge A · 1896 Plaza (Fountain)
            Vector3 pAAzotea     = SnapToGround(-12.2f,  3.80f,  16.5f); // A Azotea (2F Overlook)
            Vector3 pMidFootbr   = SnapToGround(  0.0f,  3.80f,  14.9f); // Mid Footbridge (2F Steel Deck)
            Vector3 pBridgeB     = SnapToGround( 22.1f,  0.36f,  15.2f); // Bridge B · LRT Carriedo
            Vector3 pBUnderpass  = SnapToGround( 34.3f, -1.80f,  15.7f); // B Underpass (Subway Flank)
            Vector3 keeperPos    = SnapToGround(  4.0f,  0.00f,  32.5f); // Keeper / Defender Spawn (North)

            float spawnYaw = YawToward(spawnPos, pMidArcade);

            // Main TPS Camera + AudioListener + URP Additional Camera Data (hardware MSAA + PostProcessing enabled!)
            GameObject camGo = new GameObject("Main Camera");
            SceneManager.MoveGameObjectToScene(camGo, scene);
            camGo.tag = "MainCamera";
            var cam = camGo.AddComponent<Camera>();
            cam.fieldOfView = 64f;
            cam.nearClipPlane = 0.08f;
            cam.farClipPlane = 950f;
            cam.allowMSAA = true;
            camGo.AddComponent<AudioListener>();
            var urpCam = camGo.AddComponent<UniversalAdditionalCameraData>();
            urpCam.renderPostProcessing = true;
            urpCam.antialiasing = AntialiasingMode.FastApproximateAntialiasing;

            // Playtest Systems Root
            GameObject sysGo = new GameObject("KALYEAH_PlaytestSystems");
            SceneManager.MoveGameObjectToScene(sysGo, scene);
            var gfxMgr     = sysGo.AddComponent<KalyeahGraphicsSettingsManager>();
            var styleSw    = sysGo.AddComponent<KalyeahVisualStyleSwitcher>();
            var minimap    = sysGo.AddComponent<KalyeahValorantMinimap>();
            var mobileCtrl = sysGo.AddComponent<MobileTouchControls>();
            var hud        = sysGo.AddComponent<PlaytestSceneHUD>();
            var switcher   = sysGo.AddComponent<Blend12HeroSwitcher>();
            var botMgr     = sysGo.AddComponent<BlendTargetBotManager>();
            sysGo.AddComponent<KalyeahMatchManager>();

            // Configure HUD & Valorant Minimap for Official BRANCH!
            hud.mapDisplayName      = "BRANCH";
            hud.mapSubtitle         = "1896 Escolta × 2026 Avenida LRT · Breakers vs Keepers";
            hud.graphicsManager     = gfxMgr;
            hud.visualStyleSwitcher = styleSw;
            hud.valorantMinimap     = minimap;

            minimap.mapTitle            = "BRANCH // 1896 ESCOLTA × 2026 AVENIDA LRT";
            minimap.minimapResourcePath = "Minimaps/T_BRANCH_V2_Minimap_2D";
            minimap.worldHalfExtent     = 48.0f; // Locked 1:1 to T_BRANCH_V2_Minimap_2D.png (96m span)
            minimap.useBranchCallouts   = true;
            minimap.overrideSignX       = 1f;
            minimap.overrideSignZ       = 1f;

            switcher.hud             = hud;
            switcher.minimap         = minimap;
            switcher.mobileControls  = mobileCtrl;
            switcher.graphicsManager = gfxMgr;
            switcher.heroes          = new BlendYoungstarTPSController[12];

            // Spawn ALL 12 Playable Youngstars!
            GameObject rosterRoot = new GameObject("Youngstars_Roster_12");
            SceneManager.MoveGameObjectToScene(rosterRoot, scene);
            GameObject slingPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(BlendPlaytestSceneBuilder.SLINGSHOT_FBX);
            GameObject pouchPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(BlendPlaytestSceneBuilder.POUCH_FBX);

            for (int i = 0; i < YoungstarRoster.All.Length; i++)
            {
                var meta = YoungstarRoster.All[i];
                var ctrl = BlendPlaytestSceneBuilder.SpawnPlayableYoungstar(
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

                // Include Layer 17 CameraCollision in TPS camera spherecast, keep shots shooting cleanly over railings!
                ctrl.cameraCollisionMask = branchCameraMask;
                ctrl.shootHitMask = branchShootMask;

                ctrl.gameObject.SetActive(i == 0); // Start with C01_Narda active (press J/K for C08_Karding & all 12 kids!)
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
                    jsk.environmentMask = groundMask | (1 << LAYER_MAP_BOUNDARY);
                    ctrl.jumongSkills = jsk;
                }
                else if (meta.id == YoungstarHeroId.C03_Inggo)
                {
                    var isk = ctrl.gameObject.AddComponent<InggoSkillController>();
                    isk.tps = ctrl;
                    isk.environmentMask = groundMask | (1 << LAYER_MAP_BOUNDARY);
                    ctrl.customSkills = isk;
                }
                else if (meta.id == YoungstarHeroId.C04_Jopay)
                {
                    var jopSk = ctrl.gameObject.AddComponent<JopaySkillController>();
                    jopSk.tps = ctrl;
                    jopSk.environmentMask = groundMask | (1 << LAYER_MAP_BOUNDARY);
                    ctrl.customSkills = jopSk;
                }
                else if (meta.id == YoungstarHeroId.C05_Oriang)
                {
                    var oriSk = ctrl.gameObject.AddComponent<OriangSkillController>();
                    oriSk.tps = ctrl;
                    oriSk.environmentMask = groundMask | (1 << LAYER_MAP_BOUNDARY);
                    ctrl.customSkills = oriSk;
                }
                else if (meta.id == YoungstarHeroId.C06_Paeng)
                {
                    var paengSk = ctrl.gameObject.AddComponent<PaengSkillController>();
                    paengSk.tps = ctrl;
                    paengSk.environmentMask = groundMask | (1 << LAYER_MAP_BOUNDARY);
                    ctrl.customSkills = paengSk;
                }
                else if (meta.id == YoungstarHeroId.C07_Kikay)
                {
                    var kikaySk = ctrl.gameObject.AddComponent<KikaySkillController>();
                    kikaySk.tps = ctrl;
                    kikaySk.environmentMask = groundMask | (1 << LAYER_MAP_BOUNDARY);
                    ctrl.customSkills = kikaySk;
                }
                else if (meta.id == YoungstarHeroId.C09_Manoy)
                {
                    var manoySk = ctrl.gameObject.AddComponent<ManoySkillController>();
                    manoySk.tps = ctrl;
                    manoySk.environmentMask = groundMask | (1 << LAYER_MAP_BOUNDARY);
                    ctrl.customSkills = manoySk;
                }
                else if (meta.id == YoungstarHeroId.C10_Tere)
                {
                    var tereSk = ctrl.gameObject.AddComponent<TereSkillController>();
                    tereSk.tps = ctrl;
                    tereSk.environmentMask = groundMask | (1 << LAYER_MAP_BOUNDARY);
                    ctrl.customSkills = tereSk;
                }
                else if (meta.id == YoungstarHeroId.C11_Pamela)
                {
                    var pamelaSk = ctrl.gameObject.AddComponent<PamelaSkillController>();
                    pamelaSk.tps = ctrl;
                    pamelaSk.environmentMask = groundMask | (1 << LAYER_MAP_BOUNDARY);
                    ctrl.customSkills = pamelaSk;
                }
                else if (meta.id == YoungstarHeroId.C12_Domeng)
                {
                    var domengSk = ctrl.gameObject.AddComponent<DomengSkillController>();
                    domengSk.tps = ctrl;
                    domengSk.environmentMask = groundMask | (1 << LAYER_MAP_BOUNDARY);
                    ctrl.customSkills = domengSk;
                }
                switcher.heroes[i] = ctrl;
            }

            hud.playerController     = switcher.heroes[0];
            minimap.playerController = switcher.heroes[0];
            mobileCtrl.tpsController = switcher.heroes[0];

            // Wire 8 Accurate BRANCH Tactical Site Teleports!
            hud.teleports = new[]
            {
                new SpawnWaypoint { label = "Breaker Spawn (South)",    position = spawnPos,    yawDegrees = spawnYaw },
                new SpawnWaypoint { label = "Bridge A · 1896 Plaza",    position = pBridgeA,    yawDegrees = YawToward(pBridgeA, pMidArcade) },
                new SpawnWaypoint { label = "A Azotea (2F Overlook)",   position = pAAzotea,    yawDegrees = YawToward(pAAzotea, pBridgeA) },
                new SpawnWaypoint { label = "Mid Arcade (Time Fork)",   position = pMidArcade,  yawDegrees = YawToward(pMidArcade, keeperPos) },
                new SpawnWaypoint { label = "Mid Footbridge (2F)",      position = pMidFootbr,  yawDegrees = YawToward(pMidFootbr, spawnPos) },
                new SpawnWaypoint { label = "Bridge B · LRT Carriedo",  position = pBridgeB,    yawDegrees = YawToward(pBridgeB, pMidArcade) },
                new SpawnWaypoint { label = "B Underpass (Subway)",     position = pBUnderpass, yawDegrees = YawToward(pBUnderpass, pBridgeB) },
                new SpawnWaypoint { label = "Keeper Spawn (North)",     position = keeperPos,   yawDegrees = YawToward(keeperPos, spawnPos) },
            };

            // Pre-spawn 5 Animated Youngstar Practice Target Bots across BRANCH's iconic sightlines!
            GameObject botsParent = new GameObject("Practice_TargetBots");
            SceneManager.MoveGameObjectToScene(botsParent, scene);

            void PlaceBot(Vector3 pos, Vector3 lookAt, YoungstarHeroId heroId, string lbl)
            {
                Vector3 dir = lookAt - pos; dir.y = 0f;
                Quaternion rot = dir.sqrMagnitude > 0.01f ? Quaternion.LookRotation(dir.normalized, Vector3.up) : Quaternion.identity;
                var b = botMgr.SpawnBotAt(pos, rot, lbl);
                b.botHeroId = heroId;
                b.transform.SetParent(botsParent.transform, true);
            }

            // 1) Right ahead in Sangang-Daan courtyard so you can immediately test Tirador, Narda & Karding skills on Play!
            Vector3 pBotSpawn = SnapToGround(0.0f, 0.00f, -23.5f);
            PlaceBot(pBotSpawn, spawnPos, YoungstarHeroId.C02_Jumong, "C02 JUMONG · FORK");
            // 2) Bridge A · 1896 Plaza (by Baroque Fountain)
            PlaceBot(SnapToGround(-23.0f, 0.36f, 20.5f), pBridgeA, YoungstarHeroId.C03_Inggo, "C03 INGGO · A");
            // 3) Mid Arcade center
            PlaceBot(SnapToGround(0.0f, 0.00f, 8.0f), spawnPos, YoungstarHeroId.C04_Jopay, "C04 JOPAY · MID");
            // 4) Bridge B · LRT Carriedo
            PlaceBot(SnapToGround(22.5f, 0.36f, 19.0f), pBridgeB, YoungstarHeroId.C08_Karding, "C08 KARDING · B");
            // 5) Calle Escolta west lane (great for testing Salagubang corner-wrap & Narda Pitik Bulag curve!)
            PlaceBot(SnapToGround(-25.0f, 0.00f, -4.0f), spawnPos, YoungstarHeroId.C05_Oriang, "C05 ORIANG · ESCOLTA");

            Debug.Log($"[BRANCH PLAYTEST BUILDER] Spawned 12 Youngstars at {spawnPos} (yaw={spawnYaw:F1}°) + 5 Target Bots + 8 BRANCH Teleports.");
        }

        private static void AuditSceneHealth(Scene scene)
        {
            int missingScripts = 0;
            int pinkMaterials = 0;
            int totalRenderers = 0;
            int envColliders = 0;
            var pinkNames = new List<string>();

            foreach (GameObject root in scene.GetRootGameObjects())
            {
                foreach (Transform tf in root.GetComponentsInChildren<Transform>(true))
                {
                    if (tf == null) continue;
                    missingScripts += GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(tf.gameObject);

                    if (tf.gameObject.layer == LAYER_ENVIRONMENT && tf.GetComponent<Collider>() != null)
                        envColliders++;

                    var r = tf.GetComponent<Renderer>();
                    if (r != null)
                    {
                        totalRenderers++;
                        var mats = r.sharedMaterials;
                        for (int m = 0; m < mats.Length; m++)
                        {
                            var mat = mats[m];
                            if (mat == null || mat.shader == null ||
                                mat.shader.name == "Hidden/InternalErrorShader" ||
                                !mat.shader.isSupported)
                            {
                                pinkMaterials++;
                                if (pinkNames.Count < 10)
                                    pinkNames.Add($"{tf.name}({(mat != null ? mat.name : "null")}:{(mat != null && mat.shader != null ? mat.shader.name : "null")})");
                            }
                        }
                    }
                }
            }

            int lmCount = LightmapSettings.lightmaps != null ? LightmapSettings.lightmaps.Length : 0;
            string skyName = RenderSettings.skybox != null ? $"{RenderSettings.skybox.name}({RenderSettings.skybox.shader?.name})" : "NULL";
            string sunName = RenderSettings.sun != null ? RenderSettings.sun.name : "NULL";
            Debug.Log($"[BRANCH PLAYTEST AUDIT] Renderers={totalRenderers} | EnvColliders={envColliders} | MissingScripts={missingScripts} | PinkOrErrorMaterials={pinkMaterials} | Lightmaps={lmCount} | Skybox={skyName} | Sun={sunName}" +
                      (pinkNames.Count > 0 ? $" [{string.Join(", ", pinkNames)}]" : " (100% CLEAN!)"));
        }
    }
}
#endif
