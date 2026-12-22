using System.Collections.Generic;
using UnityEngine;

namespace Kalyeah.Playtest
{
    public enum BlendVisualStyle
    {
        SoftToon = 0,
        Comic = 1,
        PBR = 2
    }

    /// <summary>
    /// Live [V] Visual Style Switcher toggling Pixar x Overwatch Soft-Toon / Comic Outline / URP Lit PBR
    /// across the 12 Youngstars + BLEND map with toast feedback matching the existing playtest HUD.
    /// </summary>
    public class KalyeahVisualStyleSwitcher : MonoBehaviour
    {
        public static KalyeahVisualStyleSwitcher Instance { get; private set; }

        public BlendVisualStyle CurrentStyle { get; private set; } = BlendVisualStyle.SoftToon;
        public string ActiveToastMessage { get; private set; } = "";
        public float ActiveToastAlpha { get; private set; } = 0f;

        public string StyleShortLabel => CurrentStyle == BlendVisualStyle.SoftToon ? "TOON"
                                       : (CurrentStyle == BlendVisualStyle.Comic ? "COMIC" : "PBR");

        private float _toastUntil;
        private readonly Dictionary<Material, Shader> _originalShaders = new Dictionary<Material, Shader>(128);
        private readonly List<Material> _characterMats = new List<Material>(32);
        private Shader _urpLit;
        private Shader _blendSoftToon;
        private Shader _toonChar;

        private void Awake()
        {
            Instance = this;
            _urpLit = Shader.Find("Universal Render Pipeline/Lit");
            _blendSoftToon = Shader.Find("KALYEAH/BLEND Soft Toon URP");
            _toonChar = Shader.Find("KALYEAH/ToonCharacterURP");
        }

        private void Start()
        {
            CacheSceneMaterials();
        }

        private void Update()
        {
            if (Time.unscaledTime < _toastUntil)
            {
                float rem = _toastUntil - Time.unscaledTime;
                ActiveToastAlpha = Mathf.Clamp01(rem / 0.45f);
            }
            else
            {
                ActiveToastAlpha = 0f;
                ActiveToastMessage = "";
            }
        }

        private void CacheSceneMaterials()
        {
            _originalShaders.Clear();
            _characterMats.Clear();
            var rends = FindObjectsByType<Renderer>(FindObjectsInactive.Include, FindObjectsSortMode.None);
            for (int i = 0; i < rends.Length; i++)
            {
                var mats = rends[i].sharedMaterials;
                if (mats == null) continue;
                bool isSkinned = rends[i] is SkinnedMeshRenderer;
                for (int m = 0; m < mats.Length; m++)
                {
                    var mat = mats[m];
                    if (mat == null || mat.shader == null) continue;
                    string sn = mat.shader.name;
                    if (sn == "KALYEAH/BLEND Soft Toon URP" || sn == "KALYEAH/ToonCharacterURP")
                    {
                        if (!_originalShaders.ContainsKey(mat))
                            _originalShaders[mat] = mat.shader;
                        if ((isSkinned || sn == "KALYEAH/ToonCharacterURP") && !_characterMats.Contains(mat))
                            _characterMats.Add(mat);
                    }
                }
            }
        }

        public void ShowToast(string msg, float duration = 2.1f)
        {
            ActiveToastMessage = msg;
            _toastUntil = Time.unscaledTime + duration;
            ActiveToastAlpha = 1f;
        }

        public void CycleStyle()
        {
            CurrentStyle = (BlendVisualStyle)(((int)CurrentStyle + 1) % 3);
            ApplyStyle(CurrentStyle);
        }

        public void ApplyStyle(BlendVisualStyle style)
        {
            if (_originalShaders.Count == 0) CacheSceneMaterials();
            CurrentStyle = style;

            foreach (var kv in _originalShaders)
            {
                var mat = kv.Key;
                if (mat == null) continue;
                if (style == BlendVisualStyle.PBR)
                {
                    if (_urpLit != null) mat.shader = _urpLit;
                }
                else
                {
                    mat.shader = kv.Value;
                }
            }

            for (int i = 0; i < _characterMats.Count; i++)
            {
                var mat = _characterMats[i];
                if (mat == null || mat.shader != _toonChar) continue;
                if (style == BlendVisualStyle.Comic)
                {
                    if (mat.HasProperty("_OutlineWidth")) mat.SetFloat("_OutlineWidth", 0.0042f);
                    if (mat.HasProperty("_HalftoneStrength")) mat.SetFloat("_HalftoneStrength", 0.35f);
                    if (mat.HasProperty("_CelSmoothness")) mat.SetFloat("_CelSmoothness", 0.018f);
                }
                else if (style == BlendVisualStyle.SoftToon)
                {
                    if (mat.HasProperty("_OutlineWidth")) mat.SetFloat("_OutlineWidth", 0.0018f);
                    if (mat.HasProperty("_HalftoneStrength")) mat.SetFloat("_HalftoneStrength", 0.0f);
                    if (mat.HasProperty("_CelSmoothness")) mat.SetFloat("_CelSmoothness", 0.055f);
                }
            }

            string label = style == BlendVisualStyle.SoftToon ? "STYLE: PIXAR x OVERWATCH SOFT-TOON"
                         : (style == BlendVisualStyle.Comic ? "STYLE: COMIC INK & HALFTONE" : "STYLE: URP LIT PBR");
            ShowToast(label);
        }
    }
}
