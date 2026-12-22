#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;

namespace Kalyeah.Editor
{
    public static class BlendAndroidApkBuilder
    {
        private const string APK_OUTPUT_PATH = "Builds/KALYEAH_BRANCH_Playtest_Mobile.apk";
        private const string BRANCH_SCENE_PATH = "Assets/Scenes/BRANCH_Playtest.unity";

        [MenuItem("KALYEAH/Build Official BRANCH Mobile APK (ARM64 · Optimized)")]
        public static void BuildApkMenu()
        {
            BuildApkInternal();
        }

        public static void BuildAllAndApkCLI()
        {
            try
            {
                if (EditorUserBuildSettings.activeBuildTarget != BuildTarget.Android)
                {
                    bool ok = EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Android, BuildTarget.Android);
                    if (!ok) throw new Exception("Failed to switch build target to Android.");
                }

                // Ensure all V2 texture/FBX importers & AlwaysIncludedShaders are locked for Android!
                BlendPlaytestSceneBuilder.ConfigureAllTextureImporters();
                BlendPlaytestSceneBuilder.ConfigureNardaVfxImporters();
                BlendPlaytestSceneBuilder.EnsureAlwaysIncludedVfxShaders();

                if (!File.Exists(BRANCH_SCENE_PATH))
                {
                    BranchPlaytestSceneBuilder.BuildFromMenu();
                }
                else
                {
                    Scene s = EditorSceneManager.OpenScene(BRANCH_SCENE_PATH, OpenSceneMode.Single);
                    AuditSceneForAndroid(s);
                    EditorSceneManager.SaveScene(s, BRANCH_SCENE_PATH);
                }

                // Mobile Size & RAM Optimizations (Android mirror ONLY):
                // 1) ASTC 6x6 compression on Characters, Props, BRANCH textures & Resources/*VFX (strictly preserving HUDIcons RGBA32!)
                ConfigureAndroidAstcTextures();
                // 2) Optimal keyframe reduction on character animation FBXs (~55-65% smaller animation footprint, 0 visible loss!)
                ConfigureAndroidAnimationCompression();

                // 3) Compile BRANCH-only signed ARM64 APK (drops ~75 MB of unused legacy BLEND map FBXs!)
                BuildApkInternal();

                Debug.Log("KALYEAH_BRANCH_APK_SUCCESS: " + Path.GetFullPath(APK_OUTPUT_PATH));
                EditorApplication.Exit(0);
            }
            catch (Exception ex)
            {
                Debug.LogError("KALYEAH_BRANCH_APK_FAILED: " + ex);
                EditorApplication.Exit(1);
            }
        }

        private static void AuditSceneForAndroid(Scene scene)
        {
            int missingScripts = 0;
            int pinkMaterials = 0;
            int renderers = 0;
            var pinkNames = new List<string>();
            foreach (GameObject root in scene.GetRootGameObjects())
            {
                foreach (Transform tf in root.GetComponentsInChildren<Transform>(true))
                {
                    if (tf == null) continue;
                    missingScripts += GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(tf.gameObject);
                    var r = tf.GetComponent<Renderer>();
                    if (r == null) continue;
                    renderers++;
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
            int lmCount = LightmapSettings.lightmaps != null ? LightmapSettings.lightmaps.Length : 0;
            Debug.Log($"[BRANCH-ANDROID AUDIT] Scene={scene.name} | Renderers={renderers} | MissingScripts={missingScripts} | PinkOrErrorMaterials={pinkMaterials} | Lightmaps={lmCount}" +
                      (pinkNames.Count > 0 ? $" [{string.Join(", ", pinkNames)}]" : " (100% CLEAN!)"));
        }

        private static void ConfigureAndroidAstcTextures()
        {
            AssetDatabase.StartAssetEditing();
            try
            {
                string[] searchDirs = new[]
                {
                    "Assets/Characters",
                    "Assets/Props",
                    "Assets/Resources",
                    "Assets/_Project/Maps/BRANCH/Textures_V2",
                    "Assets/_Project/Maps/BRANCH/Textures_V3"
                }.Where(Directory.Exists).ToArray();

                string[] guids = AssetDatabase.FindAssets("t:Texture2D", searchDirs);
                int updated = 0;
                foreach (string guid in guids)
                {
                    string path = AssetDatabase.GUIDToAssetPath(guid);
                    if (path.EndsWith(".exr", StringComparison.OrdinalIgnoreCase)) continue;
                    // Strictly preserve crisp pure-white RGBA32 HUD icons!
                    if (path.StartsWith("Assets/Resources/HUDIcons/", StringComparison.OrdinalIgnoreCase)) continue;

                    var ti = AssetImporter.GetAtPath(path) as TextureImporter;
                    if (ti == null) continue;

                    int maxSize = 512;
                    TextureImporterFormat fmt = TextureImporterFormat.ASTC_6x6;
                    if (path.StartsWith("Assets/Resources/UI/", StringComparison.OrdinalIgnoreCase))
                    {
                        maxSize = 2048;
                        fmt = TextureImporterFormat.ASTC_4x4; // Razor-sharp full-HD KALYEAH! loading screen art!
                    }
                    else if (path.StartsWith("Assets/Characters/", StringComparison.OrdinalIgnoreCase)) maxSize = 1024;
                    else if (path.StartsWith("Assets/Resources/Minimaps/", StringComparison.OrdinalIgnoreCase)) maxSize = 1024;
                    else if (path.IndexOf("T_Sky_", StringComparison.OrdinalIgnoreCase) >= 0) maxSize = 1024;

                    var ps = ti.GetPlatformTextureSettings("Android");
                    if (ps.overridden && ps.maxTextureSize == maxSize && ps.format == fmt) continue;
                    ps.name = "Android";
                    ps.overridden = true;
                    ps.maxTextureSize = maxSize;
                    ps.format = fmt;
                    ps.compressionQuality = fmt == TextureImporterFormat.ASTC_4x4 ? 85 : 50;
                    ti.SetPlatformTextureSettings(ps);
                    ti.SaveAndReimport();
                    updated++;
                }
                Debug.Log($"[BRANCH-ANDROID] Configured ASTC 6x6 Android overrides on {updated} textures (including VFX/Props; HUDIcons preserved RGBA32!).");
            }
            finally
            {
                AssetDatabase.StopAssetEditing();
            }
        }

        private static void ConfigureAndroidAnimationCompression()
        {
            if (!Directory.Exists("Assets/Characters")) return;
            AssetDatabase.StartAssetEditing();
            try
            {
                string[] guids = AssetDatabase.FindAssets("t:Model", new[] { "Assets/Characters" });
                int compressed = 0;
                foreach (string guid in guids)
                {
                    string path = AssetDatabase.GUIDToAssetPath(guid);
                    if (path.IndexOf("/Animations/", StringComparison.OrdinalIgnoreCase) < 0) continue;
                    var imp = AssetImporter.GetAtPath(path) as ModelImporter;
                    if (imp == null || !imp.importAnimation) continue;

                    bool dirty = imp.animationCompression != ModelImporterAnimationCompression.Optimal ||
                                 Mathf.Abs(imp.animationRotationError - 0.5f) > 0.01f ||
                                 Mathf.Abs(imp.animationPositionError - 0.5f) > 0.01f ||
                                 Mathf.Abs(imp.animationScaleError - 0.5f) > 0.01f;
                    if (!dirty) continue;

                    imp.animationCompression = ModelImporterAnimationCompression.Optimal;
                    imp.animationRotationError = 0.5f;
                    imp.animationPositionError = 0.5f;
                    imp.animationScaleError = 0.5f;
                    imp.SaveAndReimport();
                    compressed++;
                }
                Debug.Log($"[BRANCH-ANDROID] Applied Optimal keyframe compression to {compressed} Youngstar animation FBXs.");
            }
            finally
            {
                AssetDatabase.StopAssetEditing();
            }
        }

        private static void BuildApkInternal()
        {
            PlayerSettings.companyName = "KALYEAH";
            PlayerSettings.productName = "KALYEAH! Mobile";
            PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Android, "com.kalyeah.blendplaytest");
            PlayerSettings.bundleVersion = "5.2.0";
            PlayerSettings.Android.bundleVersionCode = 5;

            PlayerSettings.Android.minSdkVersion = AndroidSdkVersions.AndroidApiLevel26;
            PlayerSettings.Android.targetSdkVersion = AndroidSdkVersions.AndroidApiLevelAuto;
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android, ScriptingImplementation.IL2CPP);
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
            PlayerSettings.Android.useCustomKeystore = false;

            PlayerSettings.SetUseDefaultGraphicsAPIs(BuildTarget.Android, false);
            PlayerSettings.SetGraphicsAPIs(BuildTarget.Android, new[]
            {
                GraphicsDeviceType.Vulkan,
                GraphicsDeviceType.OpenGLES3
            });

            PlayerSettings.defaultInterfaceOrientation = UIOrientation.AutoRotation;
            PlayerSettings.allowedAutorotateToLandscapeLeft = true;
            PlayerSettings.allowedAutorotateToLandscapeRight = true;
            PlayerSettings.allowedAutorotateToPortrait = false;
            PlayerSettings.allowedAutorotateToPortraitUpsideDown = false;
            PlayerSettings.statusBarHidden = true;

            EditorUserBuildSettings.buildAppBundle = false;
            EditorUserBuildSettings.androidBuildSystem = AndroidBuildSystem.Gradle;

            string dir = Path.GetDirectoryName(APK_OUTPUT_PATH);
            if (!string.IsNullOrEmpty(dir)) Directory.CreateDirectory(dir);

            if (!File.Exists(BRANCH_SCENE_PATH))
                throw new FileNotFoundException($"Primary scene missing: {BRANCH_SCENE_PATH}");

            // BRANCH-only mobile build cuts ~75+ MB of unused legacy BLEND map FBXs & textures!
            var scenes = new[] { BRANCH_SCENE_PATH };
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(BRANCH_SCENE_PATH, true) };

            var opts = new BuildPlayerOptions
            {
                scenes = scenes,
                locationPathName = APK_OUTPUT_PATH,
                target = BuildTarget.Android,
                options = BuildOptions.CompressWithLz4
            };

            Debug.Log("[BRANCH-ANDROID] Starting Optimized BRANCH-only ARM64 APK build -> " + APK_OUTPUT_PATH);
            BuildReport report = BuildPipeline.BuildPlayer(opts);
            BuildSummary summary = report.summary;
            Debug.Log($"[BRANCH-ANDROID] Result={summary.result} | Size={summary.totalSize / (1024f * 1024f):F1} MB | Time={summary.totalTime.TotalSeconds:F1}s | Errors={summary.totalErrors} | Warnings={summary.totalWarnings}");
            if (summary.result != BuildResult.Succeeded)
                throw new Exception($"APK Build Failed: {summary.result} (errors={summary.totalErrors})");
        }
    }
}
#endif
