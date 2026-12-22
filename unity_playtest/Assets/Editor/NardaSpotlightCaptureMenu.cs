using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Kalyeah.Playtest.Editor
{
    /// <summary>
    /// One-click menu & PlayMode auto-driver to record all 7 real 1920x1080@30fps Unity 6 spotlight shots
    /// inside BLEND_Playtest.unity into narda_hero_spotlight/assets/raw_unity_frames/.
    /// </summary>
    [InitializeOnLoad]
    public static class NardaSpotlightCaptureMenu
    {
        private const string ScenePath = "Assets/Scenes/BLEND_Playtest.unity";
        private const string FlagFile  = "Temp/RUN_NARDA_SPOTLIGHT_CAPTURE.flag";
        private const string ActiveKey = "KALYEAH_NARDA_SPOTLIGHT_ACTIVE";

        static NardaSpotlightCaptureMenu()
        {
            EditorApplication.playModeStateChanged += OnPlayModeChanged;
            EditorApplication.delayCall += CheckAutoFlag;
        }

        [MenuItem("KALYEAH/Capture Narda Hero Spotlight (Real 1080p Footage)")]
        public static void StartCaptureMenu()
        {
            if (EditorApplication.isPlaying)
            {
                SpawnAndRunDirector();
                return;
            }
            if (EditorSceneManager.GetActiveScene().path != ScenePath && File.Exists(ScenePath))
                EditorSceneManager.OpenScene(ScenePath);

            SessionState.SetBool(ActiveKey, true);
            EditorApplication.isPlaying = true;
        }

        private static void CheckAutoFlag()
        {
            if (!File.Exists(FlagFile)) return;
            File.Delete(FlagFile);
            StartCaptureMenu();
        }

        private static void OnPlayModeChanged(PlayModeStateChange state)
        {
            if (state == PlayModeStateChange.EnteredPlayMode && SessionState.GetBool(ActiveKey, false))
            {
                SessionState.SetBool(ActiveKey, false);
                SpawnAndRunDirector();
            }
        }

        private static void SpawnAndRunDirector()
        {
            var existing = Object.FindAnyObjectByType<NardaSpotlightDirector>();
            if (existing == null)
            {
                var go = new GameObject("KALYEAH_NardaSpotlightDirector");
                existing = go.AddComponent<NardaSpotlightDirector>();
            }
            existing.BeginCapture();
        }
    }
}
