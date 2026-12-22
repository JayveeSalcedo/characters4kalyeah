using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kalyeah.Playtest
{
    /// <summary>
    /// 100% Blender-Faithful VFX & Prop Mesh Factory for C01_Narda's full kit:
    /// - Uses ALL 32 exact exported Blender VFX meshes directly from C01_Narda_Skill1_Piko.blend,
    ///   C01_Narda_Skill2_PitikBulag.blend, and C01_Narda_Ult_BatoPik.blend (zero crude sphere/cylinder substitutes!)
    /// - Drives KALYEAH/NardaCelVFXURP with Blender's exact 3 shader modes:
    ///     Mode 0: 3-Stop LayerWeight.Facing Cel Mesh (Rock/Paper/Scissors Crests, Impact Core, Chalk Puffs, Starburst, Hold Pearl)
    ///     Mode 1: 7-Band UV.y Ink -> Jade Mint -> Sunburst Gold -> Chalk-Cream Calligraphic Ribbon (Halos, Arcs, Trails, Rings, X-Slash, Vortex!)
    ///     Mode 2: 5-Band UV.y Sunburst Gold -> Honey Gold -> Chalk-Cream Calligraphic Ribbon (Pitik Helix/Pinch, Ult Golden Lasso & Coils!)
    /// - Preserves Unity's exact -90° X Blender Z-up -> Unity Y-up axis conversion inside identity containers!
    /// </summary>
    public static class NardaVFXFactory
    {
        // Exact Blender Direction 1 Palette (sRGB converted from linear Blender ramps)
        public static readonly Color ColForestInk   = new Color(0.015f, 0.145f, 0.105f, 1f);
        public static readonly Color ColMintJade    = new Color(0.055f, 0.780f, 0.455f, 1f);
        public static readonly Color ColMintBright  = new Color(0.280f, 0.940f, 0.680f, 1f);
        public static readonly Color ColSageMint    = new Color(0.580f, 0.860f, 0.680f, 1f);
        public static readonly Color ColStarGold    = new Color(1.000f, 0.660f, 0.100f, 1f);
        public static readonly Color ColHoneyGold   = new Color(1.000f, 0.780f, 0.220f, 1f);
        public static readonly Color ColChalkCream  = new Color(1.000f, 0.965f, 0.800f, 1f);
        public static readonly Color ColDuelAmbient = new Color(0.012f, 0.068f, 0.060f, 1f);
        public static readonly Color ColDuelFog     = new Color(0.004f, 0.052f, 0.044f, 1f);

        // Exact Blender V2 Piko Palette (OW2 Kinetic Light + Ethereal Wispy Rift Mist + Street Chalk Tisa)
        public static readonly Color ColPikoMistDeep   = new Color(0.04f, 0.42f, 0.44f, 1f);
        public static readonly Color ColPikoJade       = new Color(0.08f, 0.86f, 0.74f, 1f);
        public static readonly Color ColPikoIceCyan    = new Color(0.58f, 0.96f, 1.00f, 1f);
        public static readonly Color ColPikoAmberGold  = new Color(1.00f, 0.72f, 0.18f, 1f);
        public static readonly Color ColPikoChalkCream = new Color(0.94f, 0.96f, 0.92f, 1f);
        public static readonly Color ColPikoChalkJade  = new Color(0.28f, 0.92f, 0.82f, 1f);
        public static readonly Color ColPikoChalkGold  = new Color(1.00f, 0.80f, 0.36f, 1f);
        public static readonly Color ColPitikSolarHot  = new Color(1.00f, 0.96f, 0.80f, 1f);
        public static readonly Color ColPikoTayaCoral    = new Color(1.00f, 0.28f, 0.08f, 1f);
        public static readonly Color ColPikoTayaMarigold = new Color(1.00f, 0.74f, 0.16f, 1f);

        private static Shader _celVfxShader;
        private static Shader _veilShader;
        private static Shader _wispyMistShader;
        private static Shader _chalkStrokeShader;
        private static Shader _hardLightPrismShader;
        private static Shader _solarBloomShader;
        private static Shader _opticalFlareShader;
        private static Shader _v3CrystalShader;
        private static Shader _v3BanigShader;
        private static Shader _v3DomeShader;
        private static Shader _v3StreakWaveShader;
        private static Shader _v3RiftWallShader;
        private static Shader _v5FluffyCloudShader;
        private static Shader _v5SoapBubbleShader;
        private static Shader _v5DomainStoneShader;
        private static Shader _v5DomainCloudShader;
        private static Shader _v5DomainSkyShader;
        private static Shader _v5DoodleFillShader;
        private static Shader _v5DoodleOutlineShader;
        private static readonly Dictionary<string, GameObject> _prefabCache = new Dictionary<string, GameObject>();
        private static readonly Dictionary<string, Material> _celMatCache = new Dictionary<string, Material>(96);
        private static Mesh _ringMeshCache;
        private static Mesh _sphereMeshCache;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStaticCaches()
        {
            _celVfxShader = null;
            _veilShader = null;
            _wispyMistShader = null;
            _chalkStrokeShader = null;
            _hardLightPrismShader = null;
            _solarBloomShader = null;
            _opticalFlareShader = null;
            _v3CrystalShader = null;
            _v3BanigShader = null;
            _v3DomeShader = null;
            _v3StreakWaveShader = null;
            _v3RiftWallShader = null;
            _v5FluffyCloudShader = null;
            _v5SoapBubbleShader = null;
            _v5DomainStoneShader = null;
            _v5DomainCloudShader = null;
            _v5DomainSkyShader = null;
            _v5DoodleFillShader = null;
            _v5DoodleOutlineShader = null;
            _prefabCache.Clear();
            _celMatCache.Clear();
            _ringMeshCache = null;
            _sphereMeshCache = null;
        }

        private static Shader GetCelShader()
        {
            if (_celVfxShader == null)
                _celVfxShader = Shader.Find("KALYEAH/NardaCelVFXURP") ?? Shader.Find("Universal Render Pipeline/Unlit") ?? Shader.Find("Sprites/Default");
            return _celVfxShader;
        }

        private static Shader GetVeilShader()
        {
            if (_veilShader == null)
                _veilShader = Shader.Find("KALYEAH/NardaArenaVeilURP") ?? GetCelShader();
            return _veilShader;
        }

        private static Shader GetWispyMistShader()
        {
            if (_wispyMistShader == null)
                _wispyMistShader = Shader.Find("KALYEAH/NardaWispyMistURP") ?? GetCelShader();
            return _wispyMistShader;
        }

        private static Shader GetChalkStrokeShader()
        {
            if (_chalkStrokeShader == null)
                _chalkStrokeShader = Shader.Find("KALYEAH/NardaChalkStrokeURP") ?? GetCelShader();
            return _chalkStrokeShader;
        }

        private static Shader GetHardLightPrismShader()
        {
            if (_hardLightPrismShader == null)
                _hardLightPrismShader = Shader.Find("KALYEAH/NardaHardLightPrismURP") ?? GetCelShader();
            return _hardLightPrismShader;
        }

        private static Shader GetSolarBloomShader()
        {
            if (_solarBloomShader == null)
                _solarBloomShader = Shader.Find("KALYEAH/NardaSolarBloomURP") ?? GetHardLightPrismShader();
            return _solarBloomShader;
        }

        private static Shader GetOpticalFlareShader()
        {
            if (_opticalFlareShader == null)
                _opticalFlareShader = Shader.Find("KALYEAH/NardaOpticalFlareURP") ?? GetHardLightPrismShader();
            return _opticalFlareShader;
        }

        private static Shader GetV3CrystalShader()
        {
            if (_v3CrystalShader == null)
                _v3CrystalShader = Shader.Find("KALYEAH/NardaV3CrystalVoronoiURP") ?? GetHardLightPrismShader();
            return _v3CrystalShader;
        }

        private static Shader GetV3BanigShader()
        {
            if (_v3BanigShader == null)
                _v3BanigShader = Shader.Find("KALYEAH/NardaV3BanigScrollURP") ?? GetHardLightPrismShader();
            return _v3BanigShader;
        }

        private static Shader GetV3DomeShader()
        {
            if (_v3DomeShader == null)
                _v3DomeShader = Shader.Find("KALYEAH/NardaV3AstralDomeURP") ?? GetVeilShader();
            return _v3DomeShader;
        }

        private static Shader GetV3StreakWaveShader()
        {
            if (_v3StreakWaveShader == null)
                _v3StreakWaveShader = Shader.Find("KALYEAH/NardaV3StreakWaveURP") ?? GetHardLightPrismShader();
            return _v3StreakWaveShader;
        }

        private static Shader GetV3RiftWallShader()
        {
            if (_v3RiftWallShader == null)
                _v3RiftWallShader = Shader.Find("KALYEAH/NardaV3RiftWallURP") ?? GetV3StreakWaveShader();
            return _v3RiftWallShader;
        }

        private static Shader GetV5FluffyCloudShader()
        {
            if (_v5FluffyCloudShader == null)
                _v5FluffyCloudShader = Shader.Find("KALYEAH/NardaV5FluffyCloudURP") ?? GetWispyMistShader();
            return _v5FluffyCloudShader;
        }

        private static Shader GetV5SoapBubbleShader()
        {
            if (_v5SoapBubbleShader == null)
                _v5SoapBubbleShader = Shader.Find("KALYEAH/NardaV5SoapBubbleURP") ?? GetHardLightPrismShader();
            return _v5SoapBubbleShader;
        }

        private static Shader GetV5DomainStoneShader()
        {
            if (_v5DomainStoneShader == null)
                _v5DomainStoneShader = Shader.Find("KALYEAH/NardaV5DomainStoneURP") ?? Shader.Find("Universal Render Pipeline/Lit") ?? GetCelShader();
            return _v5DomainStoneShader;
        }

        private static Shader GetV5DomainCloudShader()
        {
            if (_v5DomainCloudShader == null)
                _v5DomainCloudShader = Shader.Find("KALYEAH/NardaV5DomainCloudURP") ?? GetV5FluffyCloudShader();
            return _v5DomainCloudShader;
        }

        private static Shader GetV5DomainSkyShader()
        {
            if (_v5DomainSkyShader == null)
                _v5DomainSkyShader = Shader.Find("KALYEAH/NardaV5DomainSunsetSkyURP") ?? GetV3DomeShader();
            return _v5DomainSkyShader;
        }

        private static Shader GetV5DoodleFillShader()
        {
            if (_v5DoodleFillShader == null)
                _v5DoodleFillShader = Shader.Find("KALYEAH/NardaV5DoodleChalkFillURP") ?? GetCelShader();
            return _v5DoodleFillShader;
        }

        private static Shader GetV5DoodleOutlineShader()
        {
            if (_v5DoodleOutlineShader == null)
                _v5DoodleOutlineShader = Shader.Find("KALYEAH/NardaV5DoodleChalkOutlineURP") ?? GetCelShader();
            return _v5DoodleOutlineShader;
        }

        /// <summary>
        /// 1:1 Blender Option D ("Puffy 3D Chalk Doodle Pop-Outs") Tactile Pastel Chalk-Mist Fill Shader:
        ///   0 = Rock (Warm Honey-Gold), 1 = Paper (Cream-Mint Ruled Filipino Pad Paper!), 2 = Scissors (Vibrant Pastel Mint-Aqua)
        /// </summary>
        public static Material MakeV5DoodleFillMat(int rpsChoice, float alpha = 1.0f, int queueOffset = 0)
        {
            var mat = new Material(GetV5DoodleFillShader());
            if (rpsChoice == 0)
            {
                mat.SetColor("_CoreColor", new Color(0.94f, 0.61f, 0.20f, 1f));
                mat.SetColor("_MidColor",  new Color(1.00f, 0.80f, 0.35f, 1f));
                mat.SetColor("_RimColor",  new Color(1.00f, 0.96f, 0.77f, 1f));
                mat.SetFloat("_Strength",  1.26f);
                mat.SetFloat("_CoreAlpha", 0.84f);
                mat.SetFloat("_RuledPaper", 0f);
            }
            else if (rpsChoice == 1)
            {
                mat.SetColor("_CoreColor",       new Color(0.72f, 0.90f, 0.83f, 1f));
                mat.SetColor("_MidColor",        new Color(0.93f, 0.98f, 0.92f, 1f));
                mat.SetColor("_RimColor",        new Color(1.00f, 0.99f, 0.95f, 1f));
                mat.SetColor("_RuleLineColor",   new Color(0.32f, 0.80f, 0.78f, 1f));
                mat.SetColor("_MarginLineColor", new Color(0.99f, 0.61f, 0.64f, 1f));
                mat.SetFloat("_Strength",  1.22f);
                mat.SetFloat("_CoreAlpha", 0.86f);
                mat.SetFloat("_RuledPaper", 1f);
            }
            else
            {
                mat.SetColor("_CoreColor", new Color(0.23f, 0.78f, 0.74f, 1f));
                mat.SetColor("_MidColor",  new Color(0.41f, 0.94f, 0.88f, 1f));
                mat.SetColor("_RimColor",  new Color(0.86f, 1.00f, 0.98f, 1f));
                mat.SetFloat("_Strength",  1.30f);
                mat.SetFloat("_CoreAlpha", 0.84f);
                mat.SetFloat("_RuledPaper", 0f);
            }
            mat.SetFloat("_RimAlpha", 0.98f);
            mat.SetFloat("_Alpha", alpha);
            if (queueOffset != 0) mat.renderQueue = 3074 + queueOffset;
            return mat;
        }

        /// <summary>1:1 Blender Option D Glowing Creamy-White Puffy 3D Tisa Chalk Silhouette Outline, Creases & Stars Shader.</summary>
        public static Material MakeV5DoodleOutlineMat(float alpha = 1.0f, float strength = 1.95f, int queueOffset = 0)
        {
            var mat = new Material(GetV5DoodleOutlineShader());
            mat.SetColor("_ChalkWarm",  new Color(1.00f, 0.97f, 0.90f, 1f));
            mat.SetColor("_ChalkWhite", new Color(1.00f, 1.00f, 0.98f, 1f));
            mat.SetFloat("_Strength", strength);
            mat.SetFloat("_Alpha", alpha);
            if (queueOffset != 0) mat.renderQueue = 3076 + queueOffset;
            return mat;
        }

        /// <summary>1:1 Blender Option A Sunlit Barangay Sandstone/Terracotta Flagstone Court Shader (receives real soft shadows!).</summary>
        public static Material MakeV5DomainStoneMat()
        {
            var mat = new Material(GetV5DomainStoneShader());
            if (mat.HasProperty("_CenterStone")) mat.SetColor("_CenterStone", new Color(0.76f, 0.61f, 0.48f, 1f));
            if (mat.HasProperty("_MidStone"))    mat.SetColor("_MidStone",    new Color(0.67f, 0.51f, 0.42f, 1f));
            if (mat.HasProperty("_OuterStone"))  mat.SetColor("_OuterStone",  new Color(0.56f, 0.41f, 0.35f, 1f));
            if (mat.HasProperty("_MortarColor")) mat.SetColor("_MortarColor", new Color(0.43f, 0.32f, 0.28f, 1f));
            if (mat.HasProperty("_AmbientLift")) mat.SetFloat("_AmbientLift", 0.42f);
            return mat;
        }

        /// <summary>1:1 Blender Option A Unified Sculpted Mint-to-Gold Pixar Cumulus Amphitheater Shader (uses baked vertex AO!).</summary>
        public static Material MakeV5DomainCloudMat()
        {
            var mat = new Material(GetV5DomainCloudShader());
            if (mat.HasProperty("_TopMintColor"))    mat.SetColor("_TopMintColor",    new Color(0.61f, 0.97f, 0.92f, 1f));
            if (mat.HasProperty("_TopCreamColor"))   mat.SetColor("_TopCreamColor",   new Color(1.00f, 0.98f, 0.90f, 1f));
            if (mat.HasProperty("_TopGoldColor"))    mat.SetColor("_TopGoldColor",    new Color(1.00f, 0.89f, 0.50f, 1f));
            if (mat.HasProperty("_ShadowMintColor")) mat.SetColor("_ShadowMintColor", new Color(0.32f, 0.69f, 0.73f, 1f));
            if (mat.HasProperty("_ShadowMidColor"))  mat.SetColor("_ShadowMidColor",  new Color(0.73f, 0.70f, 0.72f, 1f));
            if (mat.HasProperty("_ShadowGoldColor")) mat.SetColor("_ShadowGoldColor", new Color(0.88f, 0.61f, 0.43f, 1f));
            if (mat.HasProperty("_RimColor"))        mat.SetColor("_RimColor",        new Color(1.00f, 0.98f, 0.92f, 1f));
            if (mat.HasProperty("_Strength"))        mat.SetFloat("_Strength",        1.06f);
            if (mat.HasProperty("_RimStrength"))     mat.SetFloat("_RimStrength",     0.36f);
            return mat;
        }

        /// <summary>1:1 Blender Option A Golden-Hour Peach-to-Mint Sunset Sky Dome Shader.</summary>
        public static Material MakeV5DomainSunsetSkyMat()
        {
            var mat = new Material(GetV5DomainSkyShader());
            if (mat.HasProperty("_HorizonApricot"))  mat.SetColor("_HorizonApricot",  new Color(0.99f, 0.69f, 0.52f, 1f));
            if (mat.HasProperty("_MidPeach"))        mat.SetColor("_MidPeach",        new Color(1.00f, 0.84f, 0.63f, 1f));
            if (mat.HasProperty("_UpperCream"))      mat.SetColor("_UpperCream",      new Color(0.94f, 0.92f, 0.87f, 1f));
            if (mat.HasProperty("_ZenithMint"))      mat.SetColor("_ZenithMint",      new Color(0.56f, 0.84f, 0.86f, 1f));
            if (mat.HasProperty("_LeftMintWash"))    mat.SetColor("_LeftMintWash",    new Color(0.69f, 0.91f, 0.90f, 1f));
            if (mat.HasProperty("_RightSunsetWash")) mat.SetColor("_RightSunsetWash", new Color(1.00f, 0.77f, 0.54f, 1f));
            if (mat.HasProperty("_WispColor"))       mat.SetColor("_WispColor",       new Color(1.00f, 0.94f, 0.82f, 1f));
            if (mat.HasProperty("_Strength"))        mat.SetFloat("_Strength",        0.92f);
            if (mat.HasProperty("_GlobalFade"))      mat.SetFloat("_GlobalFade",      1.0f);
            return mat;
        }

        /// <summary>
        /// 1:1 Blender Option C ("Chalk Bubble Mist") Fluffy Sunlit Mint-to-Gold Cloud Archway & Airy Mist Window Shader.
        /// Uses Linear-matched sRGB pastel tints so Blender EEVEE and Unity 6 URP match 1:1 in daylight!
        /// </summary>
        public static Material MakeV5FluffyCloudMat(
            bool isWindow = false,
            float alpha = 0.88f,
            float strength = 1.08f,
            float gradBias = 0.0f,
            bool xrayBehindWalls = false,
            int queueOffset = 0)
        {
            var mat = new Material(GetV5FluffyCloudShader());
            mat.SetColor("_LeftMintColor",  isWindow ? new Color(0.41f, 0.93f, 0.86f, 1f) : new Color(0.32f, 0.89f, 0.81f, 1f));
            mat.SetColor("_MidSeafoamColor", new Color(0.61f, 0.95f, 0.89f, 1f));
            mat.SetColor("_CrownCreamColor", new Color(1.00f, 0.96f, 0.84f, 1f));
            mat.SetColor("_RightGoldColor",  isWindow ? new Color(1.00f, 0.91f, 0.67f, 1f) : new Color(1.00f, 0.84f, 0.50f, 1f));
            mat.SetColor("_ShadowTint", new Color(0.58f, 0.77f, 0.82f, 1f));
            mat.SetFloat("_Strength", strength);
            mat.SetFloat("_Alpha", alpha);
            mat.SetFloat("_FeatherPow", 1.32f);
            mat.SetFloat("_ScrollSpeed", isWindow ? 0.80f : 0.55f);
            mat.SetFloat("_PulseAmp", isWindow ? 0.018f : 0.032f);
            mat.SetFloat("_GradBias", gradBias);
            mat.SetFloat("_IsWindow", isWindow ? 1.0f : 0.0f);
            mat.SetFloat("_ZTest", xrayBehindWalls ? (float)CompareFunction.Greater : (float)CompareFunction.LessEqual);
            if (queueOffset != 0) mat.renderQueue = 3066 + queueOffset;
            return mat;
        }

        /// <summary>
        /// 1:1 Blender Option C Iridescent Thin-Film Rainbow Pixar Soap Bubble Shader (airy 0.09 center + vivid rainbow rim + crisp glint!).
        /// </summary>
        public static Material MakeV5SoapBubbleMat(
            float alpha = 0.96f,
            float strength = 1.95f,
            bool xrayBehindWalls = false,
            int queueOffset = 0)
        {
            var mat = new Material(GetV5SoapBubbleShader());
            mat.SetColor("_CyanTint",   new Color(0.35f, 0.98f, 0.95f, 1f));
            mat.SetColor("_PinkTint",   new Color(0.96f, 0.67f, 1.00f, 1f));
            mat.SetColor("_GoldTint",   new Color(1.00f, 0.88f, 0.48f, 1f));
            mat.SetColor("_GlintColor", new Color(1.00f, 0.99f, 0.96f, 1f));
            mat.SetFloat("_Strength", strength);
            mat.SetFloat("_Alpha", alpha);
            mat.SetFloat("_SwirlSpeed", 0.75f);
            mat.SetFloat("_ZTest", xrayBehindWalls ? (float)CompareFunction.Greater : (float)CompareFunction.LessEqual);
            if (queueOffset != 0) mat.renderQueue = 3072 + queueOffset;
            return mat;
        }

        public static Material MakeV3RiftWallMat(
            float strength = 2.45f, float alpha = 0.94f, float scrollSpeed = 2.6f,
            float crackScale = 2.4f, float waveAmp = 0.055f, bool xrayBehindWalls = false, int queueOffset = 0)
        {
            var mat = new Material(GetV3RiftWallShader());
            mat.SetColor("_BaseColor", new Color(1.00f, 0.72f, 0.14f, 1f));
            mat.SetColor("_CoreColor", new Color(0.01f, 0.24f, 0.32f, 1f));
            mat.SetColor("_StreakColor", new Color(0.10f, 0.94f, 0.92f, 1f));
            mat.SetColor("_CrackColor", new Color(0.64f, 0.98f, 1.00f, 1f));
            mat.SetFloat("_Strength", strength);
            mat.SetFloat("_Alpha", alpha);
            mat.SetFloat("_ScrollSpeed", scrollSpeed);
            mat.SetFloat("_CrackScale", crackScale);
            mat.SetFloat("_WaveAmp", waveAmp);
            mat.SetFloat("_ZTest", xrayBehindWalls ? (float)CompareFunction.Greater : (float)CompareFunction.LessEqual);
            if (queueOffset != 0) mat.renderQueue = 3068 + queueOffset;
            return mat;
        }

        public static Material MakeV3CrystalMat(
            Color bodyCol, Color rimCol, Color veinCol,
            float bodyStr = 0.72f, float rimStr = 3.2f, float veinBoost = 2.4f,
            float crackScale = 12f, float crackW = 0.032f,
            float coreOp = 0.86f, float edgeOp = 0.99f, float fresnelPow = 1.65f,
            float spec = 0.65f, float alpha = 1.0f, bool zWrite = true, bool backfaceCull = true, int queueOffset = 0)
        {
            var mat = new Material(GetV3CrystalShader());
            mat.SetColor("_BodyColor", bodyCol);
            mat.SetColor("_RimColor", rimCol);
            mat.SetColor("_VeinColor", veinCol);
            mat.SetFloat("_BodyStrength", bodyStr);
            mat.SetFloat("_RimStrength", rimStr);
            mat.SetFloat("_VeinBoost", veinBoost);
            mat.SetFloat("_CrackScale", crackScale);
            mat.SetFloat("_CrackWidth", crackW);
            mat.SetFloat("_CoreOpacity", coreOp);
            mat.SetFloat("_EdgeOpacity", edgeOp);
            mat.SetFloat("_FresnelPow", fresnelPow);
            mat.SetFloat("_Specular", spec);
            mat.SetFloat("_Alpha", alpha);
            mat.SetFloat("_ZWrite", zWrite ? 1f : 0f);
            mat.SetFloat("_Cull", backfaceCull ? 2f : 0f);
            if (queueOffset != 0) mat.renderQueue = 3064 + queueOffset;
            return mat;
        }

        public static Material MakeV3BanigMat(float alpha = 1.0f, int queueOffset = 0)
        {
            var mat = new Material(GetV3BanigShader());
            mat.SetColor("_WeaveA", new Color(0.04f, 0.34f, 0.32f, 1f));
            mat.SetColor("_WeaveB", new Color(0.14f, 0.68f, 0.58f, 1f));
            mat.SetColor("_RimColor", ColPitikSolarHot);
            mat.SetFloat("_WeaveScale", 26f);
            mat.SetFloat("_BodyStrength", 1.15f);
            mat.SetFloat("_RimStrength", 2.95f);
            mat.SetFloat("_CoreOpacity", 0.72f);
            mat.SetFloat("_EdgeOpacity", 0.98f);
            mat.SetFloat("_Alpha", alpha);
            if (queueOffset != 0) mat.renderQueue = 3064 + queueOffset;
            return mat;
        }

        public static Material MakeV3DomeMat(float globalFade = 1.0f)
        {
            var mat = new Material(GetV3DomeShader());
            mat.SetColor("_AbyssColor", new Color(0.005f, 0.022f, 0.034f, 1f));
            mat.SetColor("_HorizonColor", new Color(0.015f, 0.140f, 0.160f, 1f));
            mat.SetColor("_AuroraColor", new Color(0.04f, 0.54f, 0.52f, 1f));
            mat.SetColor("_SeamColor", ColPikoAmberGold);
            mat.SetFloat("_Strength", 1.45f);
            mat.SetFloat("_GlobalFade", globalFade);
            mat.renderQueue = 3010;
            return mat;
        }

        public static Material MakeV3StreakWaveMat(
            Color leadCol, Color trailCol, float strength = 4.2f, float alpha = 0.96f,
            int mode = 0, float scrollSpeed = 2.4f, bool xrayBehindWalls = false, int queueOffset = 0)
        {
            var mat = new Material(GetV3StreakWaveShader());
            mat.SetColor("_LeadColor", leadCol);
            mat.SetColor("_TrailColor", trailCol);
            mat.SetFloat("_Strength", strength);
            mat.SetFloat("_Alpha", alpha);
            mat.SetFloat("_Mode", mode);
            mat.SetFloat("_ScrollSpeed", scrollSpeed);
            mat.SetFloat("_ZTest", xrayBehindWalls ? (float)CompareFunction.Greater : (float)CompareFunction.LessEqual);
            if (queueOffset != 0) mat.renderQueue = 3066 + queueOffset;
            return mat;
        }

        public static GameObject InstantiateExportedMultiMatMesh(string resourceName, string instName, Transform parent, Material[] slotMats, bool receiveShadows = false)
        {
            var root = new GameObject(instName);
            root.transform.SetParent(parent, false);
            root.transform.localPosition = Vector3.zero;
            root.transform.localRotation = Quaternion.identity;
            root.transform.localScale = Vector3.one;

            var prefab = LoadVfxPrefab(resourceName);
            if (prefab != null)
            {
                var child = Object.Instantiate(prefab, root.transform);
                child.name = resourceName + "_Mesh";
                child.transform.localPosition = Vector3.zero;
                child.transform.localRotation = prefab.transform.localRotation;
                child.transform.localScale = prefab.transform.localScale;
                foreach (var c in child.GetComponentsInChildren<Collider>(true)) Object.Destroy(c);
                foreach (var r in child.GetComponentsInChildren<Renderer>(true))
                {
                    r.shadowCastingMode = ShadowCastingMode.Off;
                    r.receiveShadows = receiveShadows;
                    if (slotMats != null && slotMats.Length > 0)
                    {
                        int n = Mathf.Max(1, r.sharedMaterials.Length);
                        var mats = new Material[n];
                        for (int i = 0; i < n; i++) mats[i] = slotMats[Mathf.Clamp(i, 0, slotMats.Length - 1)];
                        r.sharedMaterials = mats;
                    }
                }
            }
            return root;
        }

        public static Material MakeSolarBloomMat(Color centerCol, Color haloCol, float strength = 2.85f, float alpha = 0.98f, float edgePow = 2.6f, int queueOffset = 0, bool uncached = false)
        {
            string key = null;
            if (!uncached)
            {
                key = $"SB_{(int)(centerCol.r*255)}_{(int)(haloCol.g*255)}_{(int)(strength*100)}_{(int)(alpha*100)}_{(int)(edgePow*10)}_{queueOffset}";
                if (_celMatCache.TryGetValue(key, out var cached) && cached != null) return cached;
            }
            var mat = new Material(GetSolarBloomShader());
            mat.SetColor("_CenterColor", centerCol);
            mat.SetColor("_HaloColor", haloCol);
            mat.SetFloat("_Strength", strength);
            mat.SetFloat("_Alpha", alpha);
            mat.SetFloat("_EdgePow", edgePow);
            mat.SetFloat("_Cull", 2f);
            if (queueOffset != 0) mat.renderQueue = 3068 + queueOffset;
            if (!uncached && key != null) _celMatCache[key] = mat;
            return mat;
        }

        public static Material MakeOpticalFlareMat(Color coreCol, Color edgeCol, float strength = 3.2f, float alpha = 0.96f, float powU = 2.6f, float powV = 2.2f, int queueOffset = 0, bool uncached = false)
        {
            string key = null;
            if (!uncached)
            {
                key = $"OF_{(int)(coreCol.r*255)}_{(int)(edgeCol.g*255)}_{(int)(strength*100)}_{(int)(alpha*100)}_{(int)(powU*10)}_{queueOffset}";
                if (_celMatCache.TryGetValue(key, out var cached) && cached != null) return cached;
            }
            var mat = new Material(GetOpticalFlareShader());
            mat.SetColor("_CoreColor", coreCol);
            mat.SetColor("_EdgeColor", edgeCol);
            mat.SetFloat("_Strength", strength);
            mat.SetFloat("_Alpha", alpha);
            mat.SetFloat("_PowU", powU);
            mat.SetFloat("_PowV", powV);
            if (queueOffset != 0) mat.renderQueue = 3070 + queueOffset;
            if (!uncached && key != null) _celMatCache[key] = mat;
            return mat;
        }

        /// <summary>
        /// 1:1 Blender V2 Ethereal Wispy Rift Mist Shader (3D animated curling FBM + Fresnel edge feather + optional radial/Z fade).
        /// </summary>
        public static Material MakeWispyMistMat(
            Color colA,
            Color colB,
            float strength = 1.75f,
            float alpha = 0.90f,
            float maxAlpha = 0.48f,
            float noiseScale = 3.4f,
            float distortion = 0.85f,
            float erosionLo = 0.42f,
            float erosionHi = 0.77f,
            float edgePow = 3.4f,
            float driftSpeed = 0.65f,
            bool radialFade = false,
            float zFadeHeight = 0f,
            int queueOffset = 0,
            bool uncached = false,
            bool trailEdgeFade = false)
        {
            string key = null;
            if (!uncached)
            {
                key = $"WM_{(int)(colA.r*255)}_{(int)(colA.g*255)}_{(int)(colA.b*255)}_{(int)(colB.r*255)}_{(int)(colB.g*255)}_{(int)(colB.b*255)}_{(int)(strength*100)}_{(int)(alpha*100)}_{(int)(maxAlpha*100)}_{(int)(noiseScale*10)}_{(int)(edgePow*10)}_{(radialFade?1:0)}_{(int)(zFadeHeight*100)}_{(trailEdgeFade?1:0)}_{queueOffset}";
                if (_celMatCache.TryGetValue(key, out var cached) && cached != null)
                    return cached;
            }
            var mat = new Material(GetWispyMistShader());
            mat.SetColor("_ColorA", colA);
            mat.SetColor("_ColorB", colB);
            mat.SetFloat("_Strength", strength);
            mat.SetFloat("_Alpha", alpha);
            mat.SetFloat("_MaxAlpha", maxAlpha);
            mat.SetFloat("_NoiseScale", noiseScale);
            mat.SetFloat("_Distortion", distortion);
            mat.SetFloat("_ErosionLo", erosionLo);
            mat.SetFloat("_ErosionHi", erosionHi);
            mat.SetFloat("_EdgePow", edgePow);
            mat.SetFloat("_DriftSpeed", driftSpeed);
            mat.SetFloat("_RadialFade", radialFade ? 1f : 0f);
            mat.SetFloat("_ZFadeHeight", zFadeHeight);
            mat.SetFloat("_TrailEdgeFade", trailEdgeFade ? 1f : 0f);
            mat.SetFloat("_Cull", 0f);
            if (queueOffset != 0) mat.renderQueue = 3055 + queueOffset;
            if (!uncached && key != null) _celMatCache[key] = mat;
            return mat;
        }

        /// <summary>
        /// 1:1 Blender V2 Hand-Drawn Filipino Street Chalk (Tisa) Stroke Shader with concrete grit pores & powdery smudge edges.
        /// </summary>
        public static Material MakeChalkStrokeMat(
            Color colChalk,
            Color colRift,
            float strength = 1.85f,
            float alpha = 0.90f,
            float gritScale = 92f,
            float dustScale = 24f,
            int queueOffset = 0,
            bool uncached = false)
        {
            string key = null;
            if (!uncached)
            {
                key = $"CK_{(int)(colChalk.r*255)}_{(int)(colChalk.g*255)}_{(int)(colChalk.b*255)}_{(int)(colRift.r*255)}_{(int)(colRift.g*255)}_{(int)(colRift.b*255)}_{(int)(strength*100)}_{(int)(alpha*100)}_{(int)gritScale}_{(int)dustScale}_{queueOffset}";
                if (_celMatCache.TryGetValue(key, out var cached) && cached != null)
                    return cached;
            }
            var mat = new Material(GetChalkStrokeShader());
            mat.SetColor("_ChalkColor", colChalk);
            mat.SetColor("_RiftColor", colRift);
            mat.SetFloat("_Strength", strength);
            mat.SetFloat("_Alpha", alpha);
            mat.SetFloat("_GritScale", gritScale);
            mat.SetFloat("_DustScale", dustScale);
            if (queueOffset != 0) mat.renderQueue = 3050 + queueOffset;
            if (!uncached && key != null) _celMatCache[key] = mat;
            return mat;
        }

        /// <summary>
        /// 1:1 Blender V2 Glassy Fresnel Hard-Light Prism / Kinetic Streak Shader (translucent hollow core -> bright refracted rim).
        /// </summary>
        public static Material MakeHardLightPrismMat(
            Color colCore,
            Color colEdge,
            float strength = 3.0f,
            float alpha = 0.92f,
            float coreOp = 0.24f,
            float edgeOp = 0.86f,
            float fresnelPow = 1.65f,
            int queueOffset = 0,
            bool uncached = false)
        {
            string key = null;
            if (!uncached)
            {
                key = $"HL_{(int)(colCore.r*255)}_{(int)(colCore.g*255)}_{(int)(colCore.b*255)}_{(int)(colEdge.r*255)}_{(int)(colEdge.g*255)}_{(int)(colEdge.b*255)}_{(int)(strength*100)}_{(int)(alpha*100)}_{(int)(coreOp*100)}_{(int)(edgeOp*100)}_{queueOffset}";
                if (_celMatCache.TryGetValue(key, out var cached) && cached != null)
                    return cached;
            }
            var mat = new Material(GetHardLightPrismShader());
            mat.SetColor("_CoreColor", colCore);
            mat.SetColor("_EdgeColor", colEdge);
            mat.SetFloat("_Strength", strength);
            mat.SetFloat("_Alpha", alpha);
            mat.SetFloat("_CoreOpacity", coreOp);
            mat.SetFloat("_EdgeOpacity", edgeOp);
            mat.SetFloat("_FresnelPow", fresnelPow);
            mat.SetFloat("_Cull", 0f);
            if (queueOffset != 0) mat.renderQueue = 3062 + queueOffset;
            if (!uncached && key != null) _celMatCache[key] = mat;
            return mat;
        }

        /// <summary>
        /// Mode 0: Exact Blender 3-Stop LayerWeight.Facing Cel Mesh Shader (Core -> Mid -> Forest Ink Rim)!
        /// </summary>
        public static Material MakeBlenderLayerWeightMat(
            Color coreColor, float coreIntensity,
            Color midColor, float midIntensity,
            Color rimColor, float rimIntensity,
            float midPos = 0.52f,
            float alpha = 0.99f,
            float facingPower = 0.78f,
            bool backfaceCull = true,
            bool zWrite = true,
            int renderQueueOffset = 20,
            bool uncached = false)
        {
            string key = null;
            if (!uncached)
            {
                key = $"LW_{(int)(coreColor.r*255)}_{(int)(coreColor.g*255)}_{(int)(coreColor.b*255)}_{(int)(coreIntensity*100)}_{(int)(midColor.r*255)}_{(int)(midColor.g*255)}_{(int)(midColor.b*255)}_{(int)(midIntensity*100)}_{(int)(rimColor.r*255)}_{(int)(rimColor.g*255)}_{(int)(rimColor.b*255)}_{(int)(rimIntensity*100)}_{(int)(midPos*100)}_{(int)(alpha*100)}_{(backfaceCull?1:0)}_{(zWrite?1:0)}_{renderQueueOffset}";
                if (_celMatCache.TryGetValue(key, out var cached) && cached != null)
                    return cached;
            }
            var mat = new Material(GetCelShader());
            mat.SetFloat("_ShaderMode", 0f);
            mat.SetColor("_Color", coreColor);
            mat.SetColor("_MidColor", midColor);
            mat.SetColor("_RimColor", rimColor);
            mat.SetFloat("_Intensity", coreIntensity);
            mat.SetFloat("_MidIntensity", midIntensity);
            mat.SetFloat("_RimIntensity", rimIntensity);
            mat.SetFloat("_MidPos", midPos);
            mat.SetFloat("_Alpha", alpha);
            mat.SetFloat("_FresnelPower", facingPower);
            mat.SetFloat("_Cull", backfaceCull ? 2f : 0f);
            mat.SetFloat("_ZWrite", zWrite ? 1f : 0f);
            mat.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
            mat.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
            if (renderQueueOffset != 0) mat.renderQueue = 3065 + renderQueueOffset;
            if (!uncached && key != null) _celMatCache[key] = mat;
            return mat;
        }

        /// <summary>
        /// Mode 1: Exact Blender 7-Band UV.y Ink -> Jade Mint -> Sunburst Gold -> Chalk-Cream Calligraphic Ribbon!
        /// </summary>
        public static Material MakeBlenderRibbonMG(
            float intensity = 1.95f,
            float alpha = 0.96f,
            float fadeEndsX = 0.0f,
            float scrollU = 0.0f,
            int renderQueueOffset = 18,
            bool uncached = false)
        {
            string key = null;
            if (!uncached)
            {
                key = $"RMG_{(int)(intensity*100)}_{(int)(alpha*100)}_{(int)(fadeEndsX*100)}_{(int)(scrollU*100)}_{renderQueueOffset}";
                if (_celMatCache.TryGetValue(key, out var cached) && cached != null)
                    return cached;
            }
            var mat = new Material(GetCelShader());
            mat.SetFloat("_ShaderMode", 1f);
            mat.SetColor("_Color", Color.white);
            mat.SetFloat("_Intensity", intensity);
            mat.SetFloat("_Alpha", alpha);
            mat.SetFloat("_FadeEndsX", fadeEndsX);
            mat.SetFloat("_ScrollU", scrollU);
            mat.SetFloat("_Cull", 0f);
            mat.SetFloat("_ZWrite", 0f);
            mat.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
            mat.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
            if (renderQueueOffset != 0) mat.renderQueue = 3065 + renderQueueOffset;
            if (!uncached && key != null) _celMatCache[key] = mat;
            return mat;
        }

        /// <summary>
        /// Mode 2: Exact Blender 5-Band UV.y Sunburst Gold -> Honey Gold -> Chalk-Cream Calligraphic Ribbon!
        /// </summary>
        public static Material MakeBlenderRibbonGold(
            float intensity = 2.10f,
            float alpha = 0.96f,
            float fadeEndsX = 0.0f,
            float scrollU = 0.0f,
            int renderQueueOffset = 20,
            bool uncached = false)
        {
            string key = null;
            if (!uncached)
            {
                key = $"RGD_{(int)(intensity*100)}_{(int)(alpha*100)}_{(int)(fadeEndsX*100)}_{(int)(scrollU*100)}_{renderQueueOffset}";
                if (_celMatCache.TryGetValue(key, out var cached) && cached != null)
                    return cached;
            }
            var mat = new Material(GetCelShader());
            mat.SetFloat("_ShaderMode", 2f);
            mat.SetColor("_Color", Color.white);
            mat.SetFloat("_Intensity", intensity);
            mat.SetFloat("_Alpha", alpha);
            mat.SetFloat("_FadeEndsX", fadeEndsX);
            mat.SetFloat("_ScrollU", scrollU);
            mat.SetFloat("_Cull", 0f);
            mat.SetFloat("_ZWrite", 0f);
            mat.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
            mat.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
            if (renderQueueOffset != 0) mat.renderQueue = 3065 + renderQueueOffset;
            if (!uncached && key != null) _celMatCache[key] = mat;
            return mat;
        }

        /// <summary>
        /// Backwards-compatible Cel material helper routing through Mode 0 LayerWeight cleanly.
        /// </summary>
        public static Material MakeCelMat(
            Color coreColor,
            Color rimColor,
            float intensity = 1.65f,
            float alpha = 0.94f,
            float fresnelPower = 1.1f,
            float fresnelStrength = 0.45f,
            bool additive = false,
            bool backfaceCull = false,
            bool zWrite = false,
            int renderQueueOffset = 0,
            bool uncached = false)
        {
            var mat = MakeBlenderLayerWeightMat(
                coreColor, intensity,
                Color.Lerp(coreColor, rimColor, Mathf.Clamp01(fresnelStrength + 0.25f)), intensity * 1.10f,
                rimColor, intensity * 0.85f,
                midPos: 0.55f, alpha: alpha, facingPower: Mathf.Clamp(fresnelPower * 0.45f, 0.55f, 1.4f),
                backfaceCull: backfaceCull, zWrite: zWrite, renderQueueOffset: renderQueueOffset, uncached: uncached);
            if (additive)
                mat.SetFloat("_DstBlend", (float)BlendMode.One);
            return mat;
        }

        public static Material MakeArenaVeilMat()
        {
            var mat = new Material(GetVeilShader());
            if (mat.HasProperty("_BodyColor")) mat.SetColor("_BodyColor", new Color(0.004f, 0.048f, 0.040f, 1f));
            if (mat.HasProperty("_SeamColor")) mat.SetColor("_SeamColor", new Color(1.0f, 0.90f, 0.50f, 1f));
            if (mat.HasProperty("_HaloColor")) mat.SetColor("_HaloColor", new Color(0.14f, 0.92f, 0.68f, 1f));
            if (mat.HasProperty("_Intensity")) mat.SetFloat("_Intensity", 1.00f);
            if (mat.HasProperty("_SeamIntensity")) mat.SetFloat("_SeamIntensity", 2.05f);
            if (mat.HasProperty("_SeamHeight")) mat.SetFloat("_SeamHeight", 0.11f);
            if (mat.HasProperty("_BodyAlpha")) mat.SetFloat("_BodyAlpha", 0.994f);
            if (mat.HasProperty("_FresnelAlpha")) mat.SetFloat("_FresnelAlpha", 0.006f);
            if (mat.HasProperty("_FresnelPower")) mat.SetFloat("_FresnelPower", 2.0f);
            if (mat.HasProperty("_UpperHaloV")) mat.SetFloat("_UpperHaloV", 0.68f);
            if (mat.HasProperty("_GlobalFade")) mat.SetFloat("_GlobalFade", 1.0f);
            return mat;
        }

        private static GameObject LoadVfxPrefab(string resourceName)
        {
            if (!_prefabCache.TryGetValue(resourceName, out var go) || go == null)
            {
                go = Resources.Load<GameObject>($"NardaVFX/{resourceName}");
                _prefabCache[resourceName] = go;
            }
            return go;
        }

        /// <summary>
        /// Always wraps single-mesh Blender FBX prefabs inside an identity parent while PRESERVING
        /// Unity's exact -90° X Blender Z-up -> Unity Y-up conversion on the inner mesh child!
        /// </summary>
        public static GameObject InstantiateExportedMesh(string resourceName, string instName, Transform parent, Material overrideMat = null)
        {
            var root = new GameObject(instName);
            root.transform.SetParent(parent, false);
            root.transform.localPosition = Vector3.zero;
            root.transform.localRotation = Quaternion.identity;
            root.transform.localScale = Vector3.one;

            var prefab = LoadVfxPrefab(resourceName);
            if (prefab != null)
            {
                var child = Object.Instantiate(prefab, root.transform);
                child.name = resourceName + "_Mesh";
                child.transform.localPosition = Vector3.zero;
                child.transform.localRotation = prefab.transform.localRotation;
                child.transform.localScale = prefab.transform.localScale;
                foreach (var c in child.GetComponentsInChildren<Collider>(true)) Object.Destroy(c);
                foreach (var r in child.GetComponentsInChildren<Renderer>(true))
                {
                    r.shadowCastingMode = ShadowCastingMode.Off;
                    r.receiveShadows = false;
                    if (overrideMat != null)
                    {
                        var mats = new Material[r.sharedMaterials.Length];
                        for (int i = 0; i < mats.Length; i++) mats[i] = overrideMat;
                        r.sharedMaterials = mats;
                    }
                }
            }
            else
            {
                CreateSphereMesh(instName + "_Fallback", root.transform, 0.08f, overrideMat ?? MakeCelMat(ColStarGold, ColMintJade));
            }
            return root;
        }

        // =====================================================================
        // SKILL 1: HOPSCOTCH BLINK (PIKO) — REAL EXPORTED BLENDER MESHES!
        // =====================================================================
        public static GameObject SpawnPikoStone(Transform parent, Material stoneMat = null)
        {
            var go = InstantiateExportedMesh("SM_Prop_PikoStone_Unity", "SM_Prop_PikoStone_Inst", parent, null);
            bool foundLod0 = false;
            foreach (var r in go.GetComponentsInChildren<Renderer>(true))
            {
                if (r.name.IndexOf("LOD0", System.StringComparison.OrdinalIgnoreCase) >= 0) foundLod0 = true;
            }
            foreach (var r in go.GetComponentsInChildren<Renderer>(true))
            {
                if (foundLod0 && (r.name.IndexOf("LOD1", System.StringComparison.OrdinalIgnoreCase) >= 0 ||
                                  r.name.IndexOf("LOD2", System.StringComparison.OrdinalIgnoreCase) >= 0))
                {
                    r.gameObject.SetActive(false);
                    continue;
                }
                r.shadowCastingMode = ShadowCastingMode.On;
                r.receiveShadows = true;
                if (stoneMat != null)
                {
                    var mats = new Material[r.sharedMaterials.Length];
                    for (int i = 0; i < mats.Length; i++) mats[i] = stoneMat;
                    r.sharedMaterials = mats;
                }
            }
            return go;
        }

        public static GameObject SpawnPikoEquipHalo(Transform parent)
            => InstantiateExportedMesh("FX_Piko_EquipHalo", "FX_Piko_EquipHalo_Inst", parent, MakeBlenderRibbonMG(2.05f, 0.94f, 0.0f, 0.0f, 18));

        public static GameObject SpawnPikoEquipStars(Transform parent)
            => InstantiateExportedMesh("FX_Piko_EquipStars", "FX_Piko_EquipStars_Inst", parent,
                MakeBlenderLayerWeightMat(ColHoneyGold, 2.20f, ColStarGold, 1.90f, ColForestInk, 0.50f, 0.52f, 0.98f, 0.78f, false, false, 24));

        public static GameObject SpawnPikoBeaconChalkGrid(Transform parent)
            => InstantiateExportedMesh("FX_Piko_BeaconChalkGrid", "FX_Piko_BeaconChalkGrid_Inst", parent,
                MakeBlenderLayerWeightMat(ColChalkCream, 1.65f, ColChalkCream, 1.45f, ColSageMint, 1.05f, 0.55f, 0.92f, 0.85f, false, false, 6));

        public static GameObject SpawnPikoBeaconRing(Transform parent)
            => InstantiateExportedMesh("FX_Piko_BeaconRing", "FX_Piko_BeaconRing_Inst", parent, MakeBlenderRibbonMG(1.95f, 0.94f, 0.0f, 0.0f, 12));

        public static GameObject SpawnPikoBeaconChevrons(Transform parent)
            => InstantiateExportedMesh("FX_Piko_BeaconChevrons", "FX_Piko_BeaconChevrons_Inst", parent,
                MakeBlenderLayerWeightMat(ColHoneyGold, 2.25f, ColStarGold, 1.95f, ColForestInk, 0.45f, 0.52f, 0.96f, 0.78f, false, false, 16));

        public static GameObject SpawnPikoPortalVortex(Transform parent)
            => InstantiateExportedMesh("FX_Piko_PortalVortex", "FX_Piko_PortalVortex_Inst", parent, MakeBlenderRibbonMG(1.65f, 0.82f, 0.0f, 0.0f, 8));

        public static GameObject SpawnPikoDepartVortex(Transform parent)
            => InstantiateExportedMesh("FX_Piko_BlinkDepart_Vortex", "FX_Piko_DepartVortex_Inst", parent, MakeBlenderRibbonMG(2.15f, 0.94f, 0.0f, 0.0f, 22));

        public static GameObject SpawnPikoArrivePortal(Transform parent)
            => InstantiateExportedMesh("FX_Piko_BlinkArrive_Portal", "FX_Piko_ArrivePortal_Inst", parent, MakeBlenderRibbonMG(2.15f, 0.94f, 0.0f, 0.0f, 22));

        public static GameObject SpawnPikoArriveShockwave(Transform parent)
            => InstantiateExportedMesh("FX_Piko_BlinkArrive_Shockwave", "FX_Piko_ArriveShockwave_Inst", parent, MakeBlenderRibbonMG(2.10f, 0.94f, 0.0f, 0.0f, 16));

        // =====================================================================
        // SKILL 1 V2: HOPSCOTCH BLINK (PIKO) — 1:1 BLENDER V2 CHALK + MIST + HARD-LIGHT!
        // =====================================================================
        public static GameObject SpawnPikoV2HandReticle(Transform parent, out Transform reticleRing, out Transform mistAura)
        {
            var root = new GameObject("FX_Piko_V2_HandFX");
            root.transform.SetParent(parent, false);
            root.transform.localPosition = Vector3.zero;

            var ringMat = MakeHardLightPrismMat(ColPikoJade, ColPikoIceCyan, 1.95f, 0.80f, 0.34f, 0.90f, 1.45f, 14);
            var ringGo = InstantiateExportedMesh("FX_Piko_V2_HandReticle", "FX_Piko_V2_HandReticle_Inst", root.transform, ringMat);
            ringGo.transform.localPosition = new Vector3(0f, 0.006f, 0f);
            reticleRing = ringGo.transform;

            var prismMat = MakeHardLightPrismMat(ColPikoAmberGold, ColPikoIceCyan, 2.25f, 0.90f, 0.28f, 0.90f, 1.60f, 16);
            for (int i = 0; i < 3; i++)
            {
                float ang = i * (Mathf.PI * 2f / 3f);
                var pr = InstantiateExportedMesh("FX_Piko_V2_ShardPrism", $"FX_Piko_V2_HandPrism_{i + 1}", reticleRing, prismMat);
                pr.transform.localPosition = new Vector3(Mathf.Cos(ang) * 0.078f, 0.012f, Mathf.Sin(ang) * 0.078f);
                pr.transform.localRotation = Quaternion.Euler(14f, -ang * Mathf.Rad2Deg, 0f);
                pr.transform.localScale = Vector3.one * 0.38f;
            }

            var mistMat = MakeWispyMistMat(ColPikoMistDeep, ColPikoIceCyan, 1.55f, 0.90f, 0.54f, 3.2f, 0.88f, 0.36f, 0.72f, 2.4f, 0.70f, false, 0f, 10);
            var mistGo = InstantiateExportedMesh("FX_Piko_V2_MistShell", "FX_Piko_V2_PamatoMist", root.transform, mistMat);
            mistGo.transform.localPosition = new Vector3(0f, 0.015f, 0f);
            mistGo.transform.localScale = new Vector3(0.14f, 0.095f, 0.14f);
            mistAura = mistGo.transform;

            return root;
        }

        /// <summary>
        /// 1:1 Blender V2 Skipping Pamato Kinetic Light Ribbons + Ethereal Jade Mist Sheath (ZERO cartoon ink stripes!).
        /// </summary>
        public static void AddPikoV2KineticTrail(GameObject host)
        {
            // 1. Primary sleek Jade-Cyan kinetic hard-light ribbon
            var trJade = host.AddComponent<TrailRenderer>();
            trJade.time = 0.26f;
            trJade.minVertexDistance = 0.025f;
            trJade.shadowCastingMode = ShadowCastingMode.Off;
            trJade.receiveShadows = false;
            trJade.alignment = LineAlignment.View;
            trJade.textureMode = LineTextureMode.Stretch;
            trJade.widthCurve = new AnimationCurve(
                new Keyframe(0.00f, 0.044f),
                new Keyframe(0.35f, 0.034f),
                new Keyframe(0.80f, 0.014f),
                new Keyframe(1.00f, 0.000f));
            var gJ = new Gradient();
            gJ.SetKeys(
                new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) },
                new[] { new GradientAlphaKey(0.92f, 0f), new GradientAlphaKey(0.68f, 0.55f), new GradientAlphaKey(0f, 1f) });
            trJade.colorGradient = gJ;
            trJade.sharedMaterial = MakeHardLightPrismMat(ColPikoJade, ColPikoIceCyan, 2.05f, 0.88f, 0.44f, 0.92f, 1.35f, 18);

            // 2. Companion warm Amber-Gold kinetic accent filament
            var goldGo = new GameObject("Trail_V2_GoldFilament");
            goldGo.transform.SetParent(host.transform, false);
            goldGo.transform.localPosition = new Vector3(0.020f, 0.014f, 0f);
            var trGold = goldGo.AddComponent<TrailRenderer>();
            trGold.time = 0.22f;
            trGold.minVertexDistance = 0.025f;
            trGold.shadowCastingMode = ShadowCastingMode.Off;
            trGold.receiveShadows = false;
            trGold.alignment = LineAlignment.View;
            trGold.textureMode = LineTextureMode.Stretch;
            trGold.widthCurve = new AnimationCurve(
                new Keyframe(0.00f, 0.022f),
                new Keyframe(0.45f, 0.015f),
                new Keyframe(1.00f, 0.000f));
            trGold.colorGradient = gJ;
            trGold.sharedMaterial = MakeHardLightPrismMat(ColPikoAmberGold, new Color(1.0f, 0.94f, 0.72f, 1f), 2.35f, 0.92f, 0.48f, 0.94f, 1.35f, 20);

            // 3. Soft atmospheric Jade Vapor Mist sheath wrapping the flight path
            var mistGo = new GameObject("Trail_V2_MistSheath");
            mistGo.transform.SetParent(host.transform, false);
            mistGo.transform.localPosition = Vector3.zero;
            var trMist = mistGo.AddComponent<TrailRenderer>();
            trMist.time = 0.30f;
            trMist.minVertexDistance = 0.03f;
            trMist.shadowCastingMode = ShadowCastingMode.Off;
            trMist.receiveShadows = false;
            trMist.alignment = LineAlignment.View;
            trMist.textureMode = LineTextureMode.Stretch;
            trMist.widthCurve = new AnimationCurve(
                new Keyframe(0.00f, 0.140f),
                new Keyframe(0.45f, 0.175f),
                new Keyframe(1.00f, 0.000f));
            var gM = new Gradient();
            gM.SetKeys(
                new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) },
                new[] { new GradientAlphaKey(0.75f, 0f), new GradientAlphaKey(0.42f, 0.60f), new GradientAlphaKey(0f, 1f) });
            trMist.colorGradient = gM;
            trMist.sharedMaterial = MakeWispyMistMat(ColPikoMistDeep, ColPikoJade, 1.35f, 0.80f, 0.44f, 3.6f, 0.85f, 0.34f, 0.74f, 1.2f, 0.65f, false, 0f, 12, false, trailEdgeFade: true);
        }

        /// <summary>
        /// 1:1 Blender V2 Hand-Drawn Filipino Street Chalk (Tisa) Piko Court + Broken Amber Chalk Anchor Ring + Ground Mist + Floating Beacon Prism!
        /// </summary>
        public static void SpawnPikoV2ChalkBeacon(Transform parent, out Transform anchorRing, out Transform beaconPrism, out Transform groundMist)
        {
            // 1. Low curling ethereal ground rift mist blanket (queue 3046: renders cleanly BELOW chalk strokes -> ZERO blue sheet washout!)
            var mistMat = MakeWispyMistMat(ColPikoMistDeep, ColPikoJade, 1.48f, 0.90f, 0.48f, 3.2f, 0.92f, 0.36f, 0.72f, 1.6f, 0.42f, radialFade: true, zFadeHeight: 0f, queueOffset: -9, uncached: true);
            var gmGo = InstantiateExportedMesh("FX_Piko_V2_GroundMistDisc", "FX_Piko_V2_GroundMist_Inst", parent, mistMat);
            gmGo.transform.localScale = new Vector3(1.12f, 1.00f, 1.34f);
            groundMist = gmGo.transform;

            // 2. Hand-drawn 1 -> 2-3 -> X Landing Square -> 5-6 -> Buwan/Langit arch in powdery street chalk (tisa)!
            var courtMat = MakeChalkStrokeMat(ColPikoChalkCream, ColPikoChalkJade, 1.18f, 0.92f, 95f, 24f, 2, uncached: true);
            InstantiateExportedMesh("FX_Piko_V2_ChalkCourt", "FX_Piko_V2_ChalkCourt_Inst", parent, courtMat);

            // 3. Broken hand-sketched glowing AMBER-GOLD chalk anchor ring around the center landing square (Blender Panel 3!)
            var ringMat = MakeChalkStrokeMat(ColPikoAmberGold, ColPikoChalkJade, 1.48f, 0.95f, 88f, 22f, 4, uncached: true);
            anchorRing = InstantiateExportedMesh("FX_Piko_V2_ChalkAnchorRing", "FX_Piko_V2_ChalkAnchorRing_Inst", parent, ringMat).transform;

            // 4. Floating faceted glassy Jade-Amber octahedron beacon prism above the landing X square!
            var bcnMat = MakeHardLightPrismMat(ColPikoJade, ColPikoAmberGold, 1.85f, 0.90f, 0.28f, 0.88f, 1.65f, 12, uncached: true);
            var bcnGo = InstantiateExportedMesh("FX_Piko_V2_BeaconPrism", "FX_Piko_V2_BeaconPrism_Inst", parent, bcnMat);
            bcnGo.transform.localPosition = Vector3.up * 0.28f;
            beaconPrism = bcnGo.transform;
        }

        public static void SpawnPikoV2SkipImpact(Vector3 pos, bool secondBounce)
        {
            var host = new GameObject("FX_Piko_V2_SkipImpact");
            host.transform.position = pos;
            host.AddComponent<NardaPikoV2SkipRunner>().Init(secondBounce);
        }

        public static void SpawnPikoV2WarpBurst(Vector3 pos, Vector3 warpFwd, bool isArrive)
        {
            var host = new GameObject(isArrive ? "FX_Piko_V2_ArriveBurst" : "FX_Piko_V2_DepartBurst");
            host.transform.position = pos;
            Vector3 f = new Vector3(warpFwd.x, 0f, warpFwd.z);
            host.transform.rotation = f.sqrMagnitude > 0.001f ? Quaternion.LookRotation(f.normalized, Vector3.up) : Quaternion.identity;
            host.AddComponent<NardaPikoV2WarpBurstRunner>().Init(isArrive);
        }

        // =====================================================================
        // SKILL 1 V3: REAL-SCALE INTERACTIVE FILIPINO PIKO BOARD + LIVE PREVIEW + "TAYA!" FOUL VFX!
        // =====================================================================

        /// <summary>
        /// Spawns the real-scale 1.88m x 4.56m Blender 5.3 Filipino Piko Board centered at Square 4 (local 0,0):
        ///   - SM_FX_Piko_V3_FullChalkBoard (1 -> 2|3 -> 4(X) -> 5|6 -> 7 -> Buwan/Langit crescent & star!)
        ///   - SM_FX_Piko_V3_ActiveCellGlow (Glowing Amber-Gold Square 4 Bahay frame + bold chalk X)
        ///   - SM_FX_Piko_V3_BoardMistVeil  (Low feather-soft jade-teal swirling street mist)
        /// Used both for the translucent live Placement Preview ghost and the full live interactive board!
        /// </summary>
        public static void SpawnPikoV3FullBoard(
            Transform parent,
            bool isPreviewGhost,
            out Transform activeCellTr,
            out Transform mistTr,
            out Transform beaconPrismTr,
            out Material boardMat,
            out Material cellMat,
            out Material mistMat)
        {
            // 1. Low undulating oval jade-teal street mist hugging beneath the 4.56m court
            mistMat = MakeWispyMistMat(
                ColPikoMistDeep,
                ColPikoJade,
                isPreviewGhost ? 1.10f : 1.45f,
                isPreviewGhost ? 0.44f : 0.82f,
                isPreviewGhost ? 0.24f : 0.38f,
                2.8f, 0.90f, 0.36f, 0.74f, 1.5f, 0.36f,
                radialFade: true, zFadeHeight: 0f, queueOffset: -10, uncached: true);
            var mistGo = InstantiateExportedMesh("SM_FX_Piko_V3_BoardMistVeil", "FX_Piko_V3_BoardMist_Inst", parent, mistMat);
            mistTr = mistGo.transform;

            // 2. Real-scale 1.88m x 4.56m hand-drawn Filipino tisa chalk Piko court (Square 4 @ origin!)
            boardMat = MakeChalkStrokeMat(
                isPreviewGhost ? ColPikoIceCyan : ColPikoChalkCream,
                ColPikoChalkJade,
                isPreviewGhost ? 1.25f : 1.42f,
                isPreviewGhost ? 0.56f : 0.95f,
                52f, 14f,
                queueOffset: 2, uncached: true);
            InstantiateExportedMesh("SM_FX_Piko_V3_FullChalkBoard", "FX_Piko_V3_FullBoard_Inst", parent, boardMat);

            // 3. Luminous Amber-Gold Square 4 Active Anchor Frame + bold chalk 'X'
            cellMat = MakeChalkStrokeMat(
                ColPikoAmberGold,
                ColPitikSolarHot,
                isPreviewGhost ? 1.65f : 2.05f,
                isPreviewGhost ? 0.82f : 0.97f,
                52f, 14f,
                queueOffset: 4, uncached: true);
            var cellGo = InstantiateExportedMesh("SM_FX_Piko_V3_ActiveCellGlow", "FX_Piko_V3_ActiveCell_Inst", parent, cellMat);
            activeCellTr = cellGo.transform;

            // 4. Subtle floating beacon prism above Square 4 for instant map sightline when placed!
            if (!isPreviewGhost)
            {
                var bcnMat = MakeHardLightPrismMat(ColPikoJade, ColPikoAmberGold, 1.85f, 0.88f, 0.28f, 0.88f, 1.65f, 12, uncached: true);
                var bcnGo = InstantiateExportedMesh("FX_Piko_V2_BeaconPrism", "FX_Piko_V3_BeaconPrism_Inst", parent, bcnMat);
                bcnGo.transform.localPosition = Vector3.up * 0.30f;
                beaconPrismTr = bcnGo.transform;
                parent.gameObject.AddComponent<NardaOwnedMatsCleanup>().Init(new[] { mistMat, boardMat, cellMat, bcnMat });
            }
            else
            {
                beaconPrismTr = null;
                parent.gameObject.AddComponent<NardaOwnedMatsCleanup>().Init(new[] { mistMat, boardMat, cellMat });
            }
        }

        /// <summary>
        /// Live Aimed 3-Hop Chalk Skipping Trajectory + Bounce 1/2 Rings + Wall Ricochet Bank-Shot Ring!
        /// </summary>
        public static GameObject SpawnPikoV3SkipPreviewArc(
            out LineRenderer arcLine,
            out Transform bounceRing1,
            out Transform bounceRing2,
            out Transform wallRicochetRing,
            out Material arcMat,
            out Material ricochetRingMat)
        {
            var root = new GameObject("FX_Piko_V3_SkipPreviewArc");

            arcMat = MakeChalkStrokeMat(ColPikoChalkCream, ColPikoIceCyan, 1.75f, 0.90f, 38f, 12f, 10, uncached: true);
            arcLine = root.AddComponent<LineRenderer>();
            arcLine.useWorldSpace = true;
            arcLine.shadowCastingMode = ShadowCastingMode.Off;
            arcLine.receiveShadows = false;
            arcLine.alignment = LineAlignment.View;
            arcLine.textureMode = LineTextureMode.Tile;
            arcLine.numCapVertices = 4;
            arcLine.numCornerVertices = 4;
            arcLine.widthCurve = new AnimationCurve(
                new Keyframe(0.00f, 0.080f),
                new Keyframe(0.55f, 0.068f),
                new Keyframe(1.00f, 0.052f));
            var g = new Gradient();
            g.SetKeys(
                new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) },
                new[] { new GradientAlphaKey(0.35f, 0f), new GradientAlphaKey(0.96f, 0.14f), new GradientAlphaKey(0.92f, 0.88f), new GradientAlphaKey(0.60f, 1f) });
            arcLine.colorGradient = g;
            arcLine.sharedMaterial = arcMat;

            var bMat = MakeChalkStrokeMat(ColPikoIceCyan, ColPikoChalkJade, 1.65f, 0.86f, 64f, 18f, 11, uncached: true);
            var b1 = InstantiateExportedMesh("FX_Piko_V2_ChalkAnchorRing", "BounceRing1", root.transform, bMat);
            b1.transform.localScale = Vector3.one * 0.30f;
            bounceRing1 = b1.transform;

            var b2 = InstantiateExportedMesh("FX_Piko_V2_ChalkAnchorRing", "BounceRing2", root.transform, bMat);
            b2.transform.localScale = Vector3.one * 0.24f;
            bounceRing2 = b2.transform;

            ricochetRingMat = MakeChalkStrokeMat(ColPikoAmberGold, ColPitikSolarHot, 2.25f, 0.95f, 64f, 18f, 12, uncached: true);
            var wr = InstantiateExportedMesh("FX_Piko_V2_ChalkAnchorRing", "WallRicochetRing", root.transform, ricochetRingMat);
            wr.transform.localScale = Vector3.one * 0.38f;
            wr.SetActive(false);
            wallRicochetRing = wr.transform;

            root.AddComponent<NardaOwnedMatsCleanup>().Init(new[] { arcMat, bMat, ricochetRingMat });
            return root;
        }

        /// <summary>
        /// Vivid Coral-Marigold Blender 5.3 Double-Ring Chalk "TAYA!" Enemy Line-Step Foul Burst!
        /// </summary>
        public static void SpawnPikoV3TayaFoulBurst(Vector3 pos)
        {
            var host = new GameObject("FX_Piko_V3_TayaFoulBurst");
            host.transform.position = pos + Vector3.up * 0.016f;
            host.transform.rotation = Quaternion.Euler(0f, Random.Range(0f, 360f), 0f);

            var tayaMat = MakeChalkStrokeMat(ColPikoTayaCoral, ColPikoTayaMarigold, 2.45f, 0.98f, 52f, 14f, 9, uncached: true);
            InstantiateExportedMesh("SM_FX_Piko_V3_TayaFoulRing", "FX_Piko_V3_TayaRing_Inst", host.transform, tayaMat);
            host.AddComponent<NardaOwnedMatsCleanup>().Init(new[] { tayaMat });
            host.AddComponent<NardaPopFadeRunner>().Init(0.82f, 0.62f, 1.18f, flatXZ: true);

            // Warm coral-gold local chalk flash Light
            var lGo = new GameObject("FX_Piko_TayaFlashLight");
            lGo.transform.position = pos + Vector3.up * 0.65f;
            var l = lGo.AddComponent<Light>();
            l.type = LightType.Point;
            l.color = ColPikoTayaCoral;
            l.range = 4.5f;
            l.intensity = 6.5f;
            lGo.AddComponent<NardaLightFadeRunner>().Init(l, 0.42f);
        }

        /// <summary>
        /// Subtle powdery jade-gold chalk foot puff as Narda hops across her own Piko Bahay court!
        /// </summary>
        public static void SpawnPikoV3BahayFootPuff(Vector3 pos)
        {
            var host = new GameObject("FX_Piko_V3_BahayPuff");
            host.transform.position = pos + Vector3.up * 0.020f;
            host.transform.rotation = Quaternion.Euler(0f, Random.Range(0f, 360f), 0f);
            var mat = MakeChalkStrokeMat(ColPikoAmberGold, ColPikoChalkJade, 1.65f, 0.82f, 64f, 18f, 7, uncached: true);
            InstantiateExportedMesh("FX_Piko_V2_ChalkShockRing", "PuffRing", host.transform, mat);
            host.AddComponent<NardaOwnedMatsCleanup>().Init(new[] { mat });
            host.AddComponent<NardaPopFadeRunner>().Init(0.32f, 0.24f, 0.56f, flatXZ: true);
        }

        /// <summary>
        /// Attaches/refreshes a warm coral-marigold through-wall "TAYA!" reveal silhouette on a fouled enemy!
        /// </summary>
        public static void ApplyPikoTayaReveal(BlendTargetBot bot, float duration = 1.5f)
        {
            if (bot == null || !bot.IsAlive) return;
            var handle = bot.GetComponent<NardaTayaRevealHandle>();
            if (handle == null)
            {
                handle = bot.gameObject.AddComponent<NardaTayaRevealHandle>();
                handle.Initialize(bot, duration);
            }
            else
            {
                handle.Refresh(duration);
            }
        }

        // =====================================================================
        // SKILL 2: BLINDMAN'S FLICK (PITIK BULAG) — REAL EXPORTED BLENDER MESHES!
        // =====================================================================
        public static GameObject SpawnPitikHoldSwirlWisps(Transform parent)
            => InstantiateExportedMesh("FX_Pitik_HoldSwirlWisps", "FX_Pitik_HoldSwirlWisps_Inst", parent, MakeBlenderRibbonMG(1.95f, 0.96f, 0.95f, 0.0f, 20));

        public static GameObject SpawnPitikHoldStarFlare(Transform parent)
            => InstantiateExportedMesh("FX_Pitik_HoldStarFlare", "FX_Pitik_HoldStarFlare_Inst", parent,
                MakeBlenderLayerWeightMat(ColChalkCream, 2.25f, ColHoneyGold, 1.95f, ColStarGold, 1.65f, 0.45f, 0.98f, 0.75f, false, false, 24));

        public static GameObject SpawnPitikHoldGlitterMotes(Transform parent)
            => InstantiateExportedMesh("FX_Pitik_HoldGlitterMotes", "FX_Pitik_HoldGlitterMotes_Inst", parent,
                MakeBlenderLayerWeightMat(ColHoneyGold, 2.10f, ColStarGold, 1.85f, ColForestInk, 0.50f, 0.50f, 0.96f, 0.78f, false, false, 22));

        public static GameObject SpawnPitikPrePopPinch(Transform parent)
            => InstantiateExportedMesh("FX_Pitik_PrePopPinch", "FX_Pitik_PrePopPinch_Inst", parent, MakeBlenderRibbonGold(2.35f, 0.96f, 0.85f, 0.0f, 24));

        public static GameObject SpawnPitikBurstCore(Transform parent)
            => InstantiateExportedMesh("FX_Pitik_BurstCore", "FX_Pitik_BurstCore_Inst", parent,
                MakeBlenderLayerWeightMat(ColChalkCream, 2.40f, ColStarGold, 2.05f, ColForestInk, 0.55f, 0.48f, 0.99f, 0.72f, true, false, 26));

        public static GameObject SpawnPitikStarburst(Transform parent)
            => InstantiateExportedMesh("FX_Pitik_Starburst", "FX_Pitik_Starburst_Inst", parent,
                MakeBlenderLayerWeightMat(ColChalkCream, 2.25f, ColHoneyGold, 2.05f, ColStarGold, 1.75f, 0.40f, 0.98f, 0.75f, false, false, 28));

        public static GameObject SpawnPitikBurstPuffs(Transform parent)
            => InstantiateExportedMesh("FX_Pitik_BurstPuffs", "FX_Pitik_BurstPuffs_Inst", parent,
                MakeBlenderLayerWeightMat(ColChalkCream, 1.25f, ColSageMint, 1.15f, ColForestInk, 0.45f, 0.54f, 0.94f, 0.76f, true, false, 29));

        public static GameObject SpawnPitikShockRing(Transform parent)
            => InstantiateExportedMesh("FX_Pitik_ShockRing", "FX_Pitik_ShockRing_Inst", parent, MakeBlenderRibbonMG(2.25f, 0.95f, 0.0f, 0.0f, 22));

        public static GameObject SpawnPitikVictimDazzle(Transform parent, Vector3 localOffset)
        {
            // 1:1 Blender V2 Misty Solar Refraction Blinded Victim Dazzle (airy golden-jade mist + razor-thin tilted refraction halos + horizontal optical eye-glint — ZERO comic dizzy stars!)
            var root = new GameObject("FX_Pitik_V2_VictimDazzle");
            root.transform.SetParent(parent, false);
            root.transform.localPosition = localOffset;
            root.AddComponent<NardaPitikV2VictimDazzleRunner>().Init();
            return root;
        }

        // =====================================================================
        // SKILL 2 V5: BLINDMAN'S FLICK (PITIK BULAG) — PLAYFUL PIXAR x OVERWATCH
        // MULTI-LAYER PUFFY CHALK STARBURST + CURLY MINT/GOLD RIBBONS + SNAP HALO + SOAP BUBBLES!
        // =====================================================================
        public static GameObject SpawnPitikV5HandStarburst(
            Transform parent,
            out Transform starCoreTr,
            out Transform swirlRibbonTr,
            out Transform snapHaloTr,
            out Transform bubbleHubTr,
            out Transform mistTr)
        {
            var root = new GameObject("FX_Pitik_V5_HandStarburst");
            if (parent != null) root.transform.SetParent(parent, false);
            root.transform.localPosition = Vector3.zero;
            root.transform.localRotation = Quaternion.identity;

            // Layer 1: Sculpted Puffy 3D 6-Ray Sunburst Chalk Star Gem (2-Slot Option D: Vivid Sunburst Gold Fill + 360-deg Creamy Chalk Halo!)
            var starFillMat = MakeV5DoodleFillMat(0, 0.98f, queueOffset: 4);
            starFillMat.SetColor("_CoreColor", new Color(0.98f, 0.56f, 0.08f, 1f));
            starFillMat.SetColor("_MidColor",  new Color(1.00f, 0.78f, 0.22f, 1f));
            starFillMat.SetColor("_RimColor",  new Color(1.00f, 0.96f, 0.72f, 1f));
            starFillMat.SetFloat("_Strength",  1.45f);
            var starOutMat = MakeV5DoodleOutlineMat(0.96f, 1.75f, queueOffset: 2);
            starCoreTr = InstantiateExportedMultiMatMesh(
                "FX_Pitik_V5_ChalkStarCore", "PitikStarCore", root.transform,
                new[] { starFillMat, starOutMat }).transform;

            // Layer 2: Twin Intertwining Curly Mint-Turquoise & Sunburst-Gold Tisa Chalk Swirl Ribbons + 4 Twinkling Chalk Sparkles!
            var swirlMintMat = MakeV5DoodleFillMat(2, 0.94f, queueOffset: 6);
            swirlMintMat.SetColor("_CoreColor", new Color(0.14f, 0.88f, 0.78f, 1f));
            swirlMintMat.SetColor("_MidColor",  new Color(0.42f, 0.96f, 0.88f, 1f));
            swirlMintMat.SetColor("_RimColor",  new Color(0.86f, 1.00f, 0.96f, 1f));
            swirlMintMat.SetFloat("_Strength",  1.48f);
            var swirlGoldMat = MakeV5DoodleFillMat(0, 0.96f, queueOffset: 7);
            swirlGoldMat.SetColor("_CoreColor", new Color(1.00f, 0.62f, 0.10f, 1f));
            swirlGoldMat.SetColor("_MidColor",  new Color(1.00f, 0.84f, 0.30f, 1f));
            swirlGoldMat.SetColor("_RimColor",  new Color(1.00f, 0.98f, 0.80f, 1f));
            swirlGoldMat.SetFloat("_Strength",  1.52f);
            swirlRibbonTr = InstantiateExportedMultiMatMesh(
                "FX_Pitik_V5_SwirlRibbon", "PitikSwirlRibbons", root.transform,
                new[] { swirlMintMat, swirlGoldMat }).transform;

            // Layer 3: Playful Hand-Drawn Tisa Chalk Finger-Snap *CLICK!* Spark Burst Ring (pops open on every snap beat!)
            var snapGoldMat = MakeV5DoodleFillMat(0, 0.96f, queueOffset: 8);
            snapGoldMat.SetColor("_CoreColor", new Color(1.00f, 0.70f, 0.14f, 1f));
            snapGoldMat.SetColor("_MidColor",  new Color(1.00f, 0.88f, 0.38f, 1f));
            snapGoldMat.SetColor("_RimColor",  new Color(1.00f, 0.99f, 0.86f, 1f));
            snapGoldMat.SetFloat("_Strength",  1.62f);
            var snapMintMat = MakeV5DoodleFillMat(2, 0.94f, queueOffset: 8);
            snapMintMat.SetFloat("_Strength",  1.52f);
            var snapGo = InstantiateExportedMultiMatMesh(
                "FX_Pitik_V5_SnapHalo", "PitikSnapHalo", root.transform,
                new[] { snapGoldMat, snapMintMat });
            snapGo.transform.localScale = Vector3.one * 0.001f;
            snapHaloTr = snapGo.transform;

            // Layer 4a: 3 Glistening Iridescent Pixar Soap Bubbles orbiting gently around her fingertips!
            var bubHub = new GameObject("PitikBubbleHub");
            bubHub.transform.SetParent(root.transform, false);
            bubbleHubTr = bubHub.transform;
            var bubMat = MakeV5SoapBubbleMat(0.96f, 2.05f, xrayBehindWalls: false, queueOffset: 10);
            Vector3[] bubOffsets = {
                new Vector3( 0.056f,  0.040f,  0.024f),
                new Vector3(-0.050f,  0.026f, -0.034f),
                new Vector3( 0.014f, -0.030f, -0.054f),
            };
            float[] bubRadii = { 0.0135f, 0.0110f, 0.0095f };
            for (int i = 0; i < 3; i++)
            {
                var bGo = InstantiateExportedMesh("FX_Ult_V5_SoapBubble", $"PitikBubble_{i + 1}", bubbleHubTr, bubMat);
                bGo.transform.localPosition = bubOffsets[i];
                bGo.transform.localScale = Vector3.one * bubRadii[i];
            }

            // Layer 4b: Silky Feathered Warm Gold-to-Mint Ethereal Mist Aura (ZERO hard polygon rim!)
            var mistMat = MakeWispyMistMat(ColPikoAmberGold, ColPikoIceCyan, 1.55f, 0.78f, 0.34f, 3.6f, 0.85f, 0.42f, 0.78f, 3.2f, 0.85f, false, 0f, 10, uncached: true);
            var mistGo = InstantiateExportedMesh("FX_Piko_V2_MistShell", "PitikSoftMist", root.transform, mistMat);
            mistGo.transform.localScale = new Vector3(0.088f, 0.088f, 0.088f);
            mistTr = mistGo.transform;

            root.AddComponent<NardaOwnedMatsCleanup>().Init(new[]
            {
                starFillMat, starOutMat, swirlMintMat, swirlGoldMat, snapGoldMat, snapMintMat, bubMat, mistMat
            });
            return root;
        }

        public static GameObject SpawnPitikV2HandPinch(Transform parent, out Transform coreTr, out Transform ringTr, out Transform mistTr)
        {
            return SpawnPitikV5HandStarburst(parent, out coreTr, out ringTr, out _, out _, out mistTr);
        }

        public static void SpawnPitikV2SnapRing(Vector3 pos, Vector3 aimFwd)
        {
            var mat = MakeHardLightPrismMat(ColPikoAmberGold, ColPikoIceCyan, 2.25f, 0.96f, 0.42f, 0.94f, 1.45f, 18, uncached: true);
            var go = InstantiateExportedMesh("FX_Pitik_V2_SnapRing", "FX_Pitik_V2_SnapRing_Inst", null, mat);
            go.transform.position = pos;
            if (aimFwd.sqrMagnitude > 0.001f) go.transform.rotation = Quaternion.LookRotation(aimFwd.normalized, Vector3.up);
            go.AddComponent<NardaPopFadeRunner>().Init(0.24f, 0.35f, 2.75f, flatXZ: false);
        }

        public static GameObject SpawnPitikV2FlyingOrb(Vector3 pos, out Transform coreTr, out Transform gyroTr)
        {
            var root = new GameObject("FX_Pitik_V2_Orb");
            root.transform.position = pos;

            var coreMat = MakeHardLightPrismMat(ColPitikSolarHot, ColPikoAmberGold, 2.65f, 0.98f, 0.76f, 0.98f, 1.35f, 20);
            coreTr = InstantiateExportedMesh("FX_Pitik_V2_OrbCore", "OrbCore", root.transform, coreMat).transform;

            var gyroMat = MakeHardLightPrismMat(ColPikoJade, ColPikoIceCyan, 2.20f, 0.92f, 0.35f, 0.92f, 1.50f, 18);
            gyroTr = InstantiateExportedMesh("FX_Pitik_V2_OrbGyro", "OrbGyro", root.transform, gyroMat).transform;

            // Twin sleek OW2 Jade-Cyan & Amber-Gold kinetic ribbons + UV-feathered Ethereal Jade Mist sheath!
            AddPikoV2KineticTrail(root);
            return root;
        }

        public static GameObject SpawnPitikV2PrePopImplosion(Transform parent)
        {
            var mat = MakeHardLightPrismMat(ColPikoAmberGold, ColPikoIceCyan, 2.55f, 0.96f, 0.36f, 0.95f, 1.50f, 22, uncached: true);
            return InstantiateExportedMesh("FX_Pitik_V2_ImplodeRings", "FX_Pitik_V2_ImplodeRings_Inst", parent, mat);
        }

        public static void SpawnPitikV2FlashDetonation(Vector3 pos)
        {
            var host = new GameObject("FX_Pitik_V2_FlashBurst");
            host.transform.position = pos;
            host.AddComponent<NardaPitikV2FlashBurstRunner>().Init();
        }

        /// <summary>
        /// Exact Blender Horizontal Calligraphic Ribbon Trail (7-band Ink-Mint-Gold-Cream + companion Golden Helix)!
        /// </summary>
        public static TrailRenderer AddBlenderRibbonTrail(GameObject host, float width, float time, bool goldOnly = false, bool flatXZ = false)
        {
            var tr = host.AddComponent<TrailRenderer>();
            tr.time = time;
            tr.minVertexDistance = 0.03f;
            tr.shadowCastingMode = ShadowCastingMode.Off;
            tr.receiveShadows = false;
            tr.alignment = flatXZ ? LineAlignment.TransformZ : LineAlignment.View;
            tr.textureMode = LineTextureMode.Stretch;
            tr.widthCurve = new AnimationCurve(
                new Keyframe(0.00f, width),
                new Keyframe(0.32f, width * 0.86f),
                new Keyframe(0.75f, width * 0.42f),
                new Keyframe(1.00f, 0.00f));
            var grad = new Gradient();
            grad.SetKeys(
                new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) },
                new[] { new GradientAlphaKey(0.98f, 0f), new GradientAlphaKey(0.88f, 0.65f), new GradientAlphaKey(0f, 1f) });
            tr.colorGradient = grad;
            tr.sharedMaterial = goldOnly
                ? MakeBlenderRibbonGold(2.10f, 0.96f, 0.0f, 0.0f, 18)
                : MakeBlenderRibbonMG(2.15f, 0.96f, 0.0f, 0.0f, 18);
            return tr;
        }

        public static void AddPitikTripleCalligraphicTrails(GameObject host)
        {
            // Main 7-band Ink -> Mint -> Gold -> Cream calligraphic ribbon (exact Blender MAT_Pitik_Trail_R!)
            AddBlenderRibbonTrail(host, 0.145f, 0.34f, goldOnly: false, flatXZ: false);

            // Companion orbital golden helix thread (exact Blender MAT_Pitik_Helix_R!)
            var h = new GameObject("Trail_GoldHelix");
            h.transform.SetParent(host.transform, false);
            h.transform.localPosition = new Vector3(0f, 0.055f, 0f);
            AddBlenderRibbonTrail(h, 0.048f, 0.30f, goldOnly: true, flatXZ: false);
        }

        // =====================================================================
        // ULTIMATE: ROCK PAPER DUEL (BATO-BATO-PIK) — REAL EXPORTED BLENDER MESHES!
        // =====================================================================
        public static GameObject SpawnMinimalArenaFloor(Transform parent, out Material[] outMats)
        {
            var go = InstantiateExportedMesh("FX_ArenaFloor_Minimal", "FX_ArenaFloor_Minimal_Inst", parent, null);
            var mStage = MakeBlenderLayerWeightMat(new Color(0.24f, 0.39f, 0.40f, 1f), 0.92f, new Color(0.18f, 0.32f, 0.33f, 1f), 0.88f, new Color(0.05f, 0.18f, 0.16f, 1f), 0.80f, 0.60f, 0.99f, 0.85f, false, true, -25);
            var mGold  = MakeBlenderLayerWeightMat(ColChalkCream, 2.05f, ColHoneyGold, 1.95f, ColStarGold, 1.65f, 0.55f, 1.00f, 0.80f, false, false, -10);
            var mInk   = MakeBlenderLayerWeightMat(new Color(0.010f, 0.125f, 0.100f, 1f), 0.90f, ColForestInk, 0.80f, ColForestInk, 0.70f, 0.55f, 0.99f, 0.85f, false, false, -12);
            outMats = new[] { mStage, mGold, mInk };

            foreach (var r in go.GetComponentsInChildren<Renderer>(true))
            {
                int n = r.sharedMaterials.Length;
                var mats = new Material[n];
                for (int i = 0; i < n; i++)
                {
                    string mn = r.sharedMaterials[i] != null ? r.sharedMaterials[i].name : "";
                    if (mn.Contains("RingGold")) mats[i] = mGold;
                    else if (mn.Contains("InkEdge")) mats[i] = mInk;
                    else if (mn.Contains("StageBase")) mats[i] = mStage;
                    else mats[i] = outMats[Mathf.Clamp(i, 0, 2)];
                }
                r.sharedMaterials = mats;
            }
            return go;
        }

        public static GameObject SpawnMinimalArenaVeil(Transform parent, out Material veilMat)
        {
            veilMat = MakeArenaVeilMat();
            return InstantiateExportedMesh("FX_ArenaVeil_Minimal", "FX_ArenaVeil_Minimal_Inst", parent, veilMat);
        }

        public static GameObject SpawnUltHoldCrestSwirl(Transform parent)
            => InstantiateExportedMesh("FX_Ult_HoldCrestSwirl", "FX_Ult_HoldCrestSwirl_Inst", parent, MakeBlenderRibbonMG(1.95f, 0.96f, 0.90f, 0.0f, 20));

        public static GameObject SpawnCalloutWave(Transform parent, out Material waveMat)
        {
            // Uses real Blender UV-mapped FX_Ult_CalloutWave with exact 7-band Ink-Mint-Gold-Cream calligraphic arcs!
            waveMat = MakeBlenderRibbonMG(2.15f, 0.96f, 1.0f, 0.0f, 16, uncached: true);
            return InstantiateExportedMesh("FX_Ult_CalloutWave", "FX_Ult_CalloutWave_Inst", parent, waveMat);
        }

        public static GameObject SpawnUltTetherLockRing(Transform parent)
            => InstantiateExportedMesh("FX_Ult_TetherLockRing", "FX_Ult_TetherLockRing_Inst", parent, MakeBlenderRibbonGold(2.20f, 0.96f, 0.0f, 0.0f, 22));

        /// <summary>
        /// Exact Blender 3-Stop LayerWeight.Facing RPS Crests:
        /// - Rock (0): Sunburst Gold -> Hot Cream knuckle highlights -> Forest Ink rim!
        /// - Paper (1): Warm Glowing Cream page -> Bright Gold 3D ruled line ridges -> Forest Ink rim!
        /// - Scissors (2): Luminous Jade Mint -> Hot Cream bevel highlights -> Forest Ink rim!
        /// </summary>
        public static GameObject SpawnRPSCrest(int rpsChoice, Transform parent, bool isNardaSide, out Material crestMat)
        {
            string res = rpsChoice == 0 ? "FX_Ult_Holo_Rock" : (rpsChoice == 1 ? "FX_Ult_Holo_Paper" : "FX_Ult_Holo_Scissors");
            if (rpsChoice == 0)
            {
                crestMat = MakeBlenderLayerWeightMat(
                    new Color(1.00f, 0.62f, 0.12f, 1f), 1.55f,
                    ColChalkCream, 2.05f,
                    ColForestInk, 0.45f,
                    midPos: 0.52f, alpha: 0.99f, facingPower: 0.72f, backfaceCull: true, zWrite: true, renderQueueOffset: 24, uncached: true);
            }
            else if (rpsChoice == 1)
            {
                // Paper: Glowing Warm Cream flat face + Warm Gold 3D beveled ruled lines + Forest Ink edge!
                crestMat = MakeBlenderLayerWeightMat(
                    ColChalkCream, 1.48f,
                    new Color(1.00f, 0.64f, 0.14f, 1f), 1.95f,
                    ColForestInk, 0.45f,
                    midPos: 0.44f, alpha: 0.99f, facingPower: 0.68f, backfaceCull: true, zWrite: true, renderQueueOffset: 24, uncached: true);
            }
            else
            {
                crestMat = MakeBlenderLayerWeightMat(
                    new Color(0.14f, 0.88f, 0.60f, 1f), 1.48f,
                    ColChalkCream, 1.98f,
                    ColForestInk, 0.45f,
                    midPos: 0.52f, alpha: 0.99f, facingPower: 0.72f, backfaceCull: true, zWrite: true, renderQueueOffset: 24, uncached: true);
            }
            return InstantiateExportedMesh(res, $"FX_Crest_{rpsChoice}", parent, crestMat);
        }

        public static GameObject SpawnUltKOCore(Transform parent)
            => InstantiateExportedMesh("FX_Ult_KO_Core", "FX_Ult_KO_Core_Inst", parent,
                MakeBlenderLayerWeightMat(ColChalkCream, 2.35f, ColStarGold, 1.95f, ColForestInk, 0.50f, 0.52f, 0.99f, 0.74f, true, false, 26));

        public static GameObject SpawnKOStarburst(Transform parent, Color core, Color rim, float scale = 1f)
        {
            var mat = MakeBlenderLayerWeightMat(ColHoneyGold, 2.15f, ColStarGold, 1.85f, ColForestInk, 0.45f, 0.52f, 0.98f, 0.76f, false, false, 28);
            var go = InstantiateExportedMesh("FX_KO_Starburst", "FX_KO_Starburst_Inst", parent, mat);
            go.transform.localScale = Vector3.one * scale;
            return go;
        }

        public static GameObject SpawnUltKOShockRing(Transform parent)
            => InstantiateExportedMesh("FX_Ult_KO_ShockRing", "FX_Ult_KO_ShockRing_Inst", parent, MakeBlenderRibbonMG(2.25f, 0.95f, 0.0f, 0.0f, 24));

        public static GameObject SpawnUltKOChalkPuffs(Transform parent)
            => InstantiateExportedMesh("FX_Ult_KO_ChalkPuffs", "FX_Ult_KO_ChalkPuffs_Inst", parent,
                MakeBlenderLayerWeightMat(ColChalkCream, 1.32f, ColSageMint, 1.15f, ColForestInk, 0.45f, 0.54f, 0.94f, 0.76f, true, false, 29));

        public static GameObject SpawnUltScissorXSlash(Transform parent)
            => InstantiateExportedMesh("FX_Ult_ScissorXSlash", "FX_Ult_ScissorXSlash_Inst", parent, MakeBlenderRibbonMG(2.25f, 0.97f, 0.88f, 0.0f, 30));

        public static GameObject SpawnUltKODizzyHalo(Transform parent, Vector3 localOffset)
        {
            var root = new GameObject("FX_Ult_KODizzyHalo");
            root.transform.SetParent(parent, false);
            root.transform.localPosition = localOffset;
            InstantiateExportedMesh("FX_Ult_JumongKORing", "Ring", root.transform, MakeBlenderRibbonMG(1.95f, 0.96f, 0.0f, 0.0f, 22));
            InstantiateExportedMesh("FX_Ult_JumongKOStars", "Stars", root.transform,
                MakeBlenderLayerWeightMat(ColHoneyGold, 2.20f, ColStarGold, 1.90f, ColForestInk, 0.45f, 0.52f, 0.98f, 0.76f, false, false, 25));
            return root;
        }

        public static GameObject SpawnUltWinSparkles(Transform parent, Vector3 localOffset)
        {
            var root = new GameObject("FX_Ult_WinSparkles");
            root.transform.SetParent(parent, false);
            root.transform.localPosition = localOffset;
            InstantiateExportedMesh("FX_Ult_WinSparkles", "Stars", root.transform,
                MakeBlenderLayerWeightMat(ColHoneyGold, 2.25f, ColChalkCream, 2.05f, ColForestInk, 0.45f, 0.52f, 0.98f, 0.76f, false, false, 25));
            return root;
        }

        // =====================================================================
        // ULTIMATE V3: RIFT STREET-CHALK DOMAIN + ISO CORRIDOR + SCULPTED 3D CONSTRUCTS!
        // =====================================================================

        /// <summary>
        /// 1:1 Blender Option D HoldLoop Miniature Orbiting Puffy 3D Chalk RPS Trinity (Rock Fist, Ruled Pad-Paper & Safety Scissors)!
        /// </summary>
        public static GameObject SpawnUltV3HandTrinity(Transform parent, out Transform hubTr, out Transform mistTr)
        {
            var root = new GameObject("FX_Ult_V5_HandTrinity");
            if (parent != null)
            {
                root.transform.SetParent(parent, false);
                root.transform.localPosition = new Vector3(0.015f, 0.095f, 0.055f);
            }
            else
            {
                root.transform.localPosition = Vector3.zero;
            }

            var hub = new GameObject("TrinityOrbitHub");
            hub.transform.SetParent(root.transform, false);
            hub.transform.localRotation = Quaternion.Euler(12f, 0f, 0f);
            hubTr = hub.transform;

            var mRock = MakeV5DoodleFillMat(0, 0.96f);
            var mPapr = MakeV5DoodleFillMat(1, 0.96f);
            var mScis = MakeV5DoodleFillMat(2, 0.96f);
            var mOut  = MakeV5DoodleOutlineMat(0.96f, 1.85f);
            var mRing = MakeHardLightPrismMat(ColPikoJade, ColPikoAmberGold, 2.2f, 0.86f, 0.40f, 0.92f, 1.45f, 14);

            var mr = InstantiateExportedMultiMatMesh("FX_Ult_V5_Doodle_Rock", "MiniChalkRock", hubTr, new[] { mRock, mOut });
            mr.transform.localPosition = new Vector3(0.076f, 0.016f, 0f);
            mr.transform.localScale = Vector3.one * 0.18f;

            var mp = InstantiateExportedMultiMatMesh("FX_Ult_V5_Doodle_Paper", "MiniChalkPaper", hubTr, new[] { mPapr, mOut });
            mp.transform.localPosition = new Vector3(-0.038f, 0.008f, 0.066f);
            mp.transform.localScale = Vector3.one * 0.17f;

            var ms = new GameObject("MiniChalkScissors");
            ms.transform.SetParent(hubTr, false);
            ms.transform.localPosition = new Vector3(-0.038f, 0.012f, -0.066f);
            ms.transform.localScale = Vector3.one * 0.17f;
            var sbl = InstantiateExportedMultiMatMesh("FX_Ult_V5_Doodle_ScissorBladeL", "BL", ms.transform, new[] { mScis, mOut });
            sbl.transform.localPosition = new Vector3(0f, 0f, +0.010f);
            sbl.transform.localRotation = Quaternion.Euler(0f, 0f, -22f);
            var sbr = InstantiateExportedMultiMatMesh("FX_Ult_V5_Doodle_ScissorBladeR", "BR", ms.transform, new[] { mScis, mOut });
            sbr.transform.localPosition = new Vector3(0f, 0f, -0.010f);
            sbr.transform.localRotation = Quaternion.Euler(0f, 0f, +22f);
            InstantiateExportedMesh("FX_Ult_V5_Doodle_ScissorPivot", "Pivot", ms.transform, mOut);

            var ring = InstantiateExportedMesh("FX_Ult_V3_RingThin", "HoldOrbitRing", hubTr, mRing);
            ring.transform.localScale = Vector3.one * 0.34f;

            var mMist = MakeV5FluffyCloudMat(isWindow: false, alpha: 0.65f, strength: 1.05f, gradBias: 0f, xrayBehindWalls: false, queueOffset: 2);
            var mistGo = InstantiateExportedMesh("FX_Piko_V2_MistShell", "HoldPalmMist", root.transform, mMist);
            mistGo.transform.localScale = new Vector3(0.115f, 0.088f, 0.115f);
            mistTr = mistGo.transform;

            root.AddComponent<NardaOwnedMatsCleanup>().Init(new[] { mRock, mPapr, mScis, mOut, mMist });
            return root;
        }

        /// <summary>
        /// Valorant Iso-Style Map-Spanning Ground Aim Indicator (5.6m wide x 28.0m long):
        /// - Hand-drawn Filipino Tisa street-chalk rails + forward chevrons + far end cap (normal + X-ray wall-pierce pass!)
        /// - Animated scrolling rift mist corridor lane (normal + X-ray wall-pierce pass!)
        /// - Pulsing Chalk Target Lock Ring that snaps around any enemy caught inside the 5.6m x 28m lane!
        /// </summary>
        public static GameObject SpawnUltV3IsoAimIndicator(
            out Material chalkNormalMat, out Material chalkXrayMat,
            out Material laneNormalMat, out Material laneXrayMat,
            out Transform targetLockRingTr, out Material targetLockMat)
        {
            var root = new GameObject("FX_Ult_V3_IsoAimIndicator");

            // 1. Scrolling Ethereal Rift Mist Corridor Lane (Normal ground pass + X-ray wall-through ghost pass!)
            laneNormalMat = MakeV3StreakWaveMat(ColPikoIceCyan, ColPikoJade, 1.55f, 0.72f, mode: 2, scrollSpeed: 1.85f, xrayBehindWalls: false, queueOffset: -18);
            InstantiateExportedMesh("FX_Ult_V3_IsoCorridorLane", "IsoLane_Ground", root.transform, laneNormalMat);

            laneXrayMat = MakeV3StreakWaveMat(ColPikoIceCyan, ColPikoMistDeep, 1.20f, 0.28f, mode: 2, scrollSpeed: 1.85f, xrayBehindWalls: true, queueOffset: -16);
            InstantiateExportedMesh("FX_Ult_V3_IsoCorridorLane", "IsoLane_Xray", root.transform, laneXrayMat);

            // 2. Hand-Drawn Filipino Street-Chalk Corridor Rails & Chevrons (Normal + X-ray wall-pierce!)
            chalkNormalMat = MakeChalkStrokeMat(ColPikoChalkCream, ColPikoIceCyan, 1.65f, 0.94f, 68f, 18f, 4, uncached: true);
            chalkNormalMat.SetFloat("_ZTest", (float)CompareFunction.LessEqual);
            var chN = InstantiateExportedMesh("FX_Ult_V3_IsoCorridorChalk", "IsoChalk_Ground", root.transform, chalkNormalMat);
            chN.transform.localPosition = Vector3.up * 0.014f;

            chalkXrayMat = MakeChalkStrokeMat(ColPikoIceCyan, ColPikoJade, 1.35f, 0.36f, 68f, 18f, 5, uncached: true);
            chalkXrayMat.SetFloat("_ZTest", (float)CompareFunction.Greater);
            var chX = InstantiateExportedMesh("FX_Ult_V3_IsoCorridorChalk", "IsoChalk_Xray", root.transform, chalkXrayMat);
            chX.transform.localPosition = Vector3.up * 0.014f;

            // 3. Pulsing Chalk Target Lock Ring (shows around locked enemy inside corridor, even through walls!)
            targetLockMat = MakeChalkStrokeMat(ColPitikSolarHot, ColPikoAmberGold, 2.40f, 0.98f, 74f, 18f, 8, uncached: true);
            targetLockMat.SetFloat("_ZTest", (float)CompareFunction.Always);
            var lockGo = InstantiateExportedMesh("FX_Piko_V2_ChalkAnchorRing", "IsoTargetLockRing", null, targetLockMat);
            lockGo.SetActive(false);
            targetLockRingTr = lockGo.transform;

            return root;
        }

        /// <summary>
        /// 1:1 Blender Option C ("Chalk Bubble Mist") Playful Pixar x Overwatch 3D Volumetric Iso-Style Rift Wall (5.6m x 2.86m — ZERO sharp edges!):
        /// - Layer 1: 44-Billow Fluffy Sunlit Mint-to-Gold Cloud Archway + Airy See-Through Center Mist Window (+ wall-pierce X-ray echo!)
        /// - Layer 2: 34 Buoyant Iridescent Soap Bubbles dancing with organic squash-stretch wobble around the cloud archway
        /// - Layer 3: Sequential Whimsical Hand-Drawn Filipino Tisa Street-Chalk Doodle Curlicues + Rolling Mint/Gold Wake Cloud Pillows + Stray Bubbles every 3.15m
        /// - Layer 4: Live Warm Mint-Gold Point Light illuminating barangay streets & buildings as the playful cloud wall surges!
        /// </summary>
        public static GameObject SpawnUltV3MapCalloutWave(Vector3 origin, Vector3 fwd, float corridorWidth = 5.6f)
        {
            var root = new GameObject("FX_Ult_V5_ChalkBubbleWave");
            root.transform.position = origin;
            root.transform.rotation = Quaternion.LookRotation(fwd, Vector3.up);
            var runner = root.AddComponent<NardaUltV3IsoWaveRunner>();
            runner.Init(corridorWidth);
            return root;
        }

        /// <summary>
        /// 1:1 Blender Option A ("Sunset Chalk Cloud Amphitheater") Playful Pixar x Overwatch 1v1 Duel Domain:
        /// - Warm Sunlit Barangay Sandstone Flagstone Court (real URP soft shadow reception + BoxCollider at Y=+120m!)
        /// - 2-Slot Hand-Drawn Filipino Tisa Street-Chalk Duel Court (White rings/spokes/2 Piko grids + Sunlit Honey-Gold spirals & stars!)
        /// - Unified Sculpted Mint-Turquoise -> Chalk-Cream -> Honey-Gold Pixar Cumulus Amphitheater Ring (with baked Blender vertex AO!)
        /// - Seamless 48m Golden-Hour Pastel Peach-to-Mint Sunset Sky Dome
        /// - 32 Crystal-Clear Floating Iridescent Pixar Soap Bubbles dancing buoyantly around the rim!
        /// </summary>
        public static GameObject SpawnUltV3RiftDomain(
            Vector3 center, Vector3 fwd,
            out Transform floorTr, out Transform chalkTr, out Transform mistTr,
            out Transform monolithsTr, out Transform domeTr, out Material domeMat,
            out Transform embersHub)
        {
            var root = new GameObject("FX_Ult_V5_SunsetCloudDomain");
            root.transform.position = center;
            root.transform.rotation = Quaternion.LookRotation(fwd, Vector3.up);

            // 1. Warm Sunlit Barangay Sandstone Flagstone Court (solid collider + real shadow reception!)
            var stoneMat = MakeV5DomainStoneMat();
            var flGo = InstantiateExportedMesh("FX_Ult_V5_DomainStoneCourt", "DomainStoneCourt", root.transform, stoneMat);
            flGo.layer = 8;
            flGo.transform.localPosition = new Vector3(0f, -0.002f, 0f);
            foreach (var r in flGo.GetComponentsInChildren<Renderer>(true))
            {
                r.receiveShadows = true;
                r.shadowCastingMode = ShadowCastingMode.Off;
            }
            var box = flGo.AddComponent<BoxCollider>();
            box.center = new Vector3(0f, -0.25f, 0f);
            box.size = new Vector3(9.5f, 0.50f, 9.5f);
            floorTr = flGo.transform;

            // Option A has a crisp sunlit stone court with zero dark green abyss floor mist!
            mistTr = null;

            // 2. 2-Slot Hand-Drawn Filipino Tisa Street-Chalk Court (Slot 0: White rings & 2 Piko grids, Slot 1: Honey-Gold spirals & stars!)
            var cW = MakeChalkStrokeMat(new Color(0.99f, 0.99f, 0.96f, 1f), new Color(0.92f, 0.96f, 0.92f, 1f), 1.55f, 0.96f, 44f, 16f, 2, uncached: true);
            var cG = MakeChalkStrokeMat(new Color(1.00f, 0.93f, 0.62f, 1f), new Color(1.00f, 0.82f, 0.42f, 1f), 1.65f, 0.98f, 44f, 16f, 3, uncached: true);
            var chGo = InstantiateExportedMultiMatMesh("FX_Ult_V5_DomainChalkArt", "DomainChalkArt", root.transform, new[] { cW, cG });
            chGo.transform.localPosition = new Vector3(0f, 0.004f, 0f);
            chalkTr = chGo.transform;

            // 3. Unified Sculpted Pixar Cumulus Cloud Amphitheater Ring (Mint-Turquoise Left -> Chalk-Cream -> Honey-Gold Right + baked AO!)
            var cloudMat = MakeV5DomainCloudMat();
            var cloudGo = InstantiateExportedMesh("FX_Ult_V5_DomainCloudRing", "DomainPixarCloudRing", root.transform, cloudMat);
            monolithsTr = cloudGo.transform;

            // 4. Seamless 48m Golden-Hour Peach-to-Mint Sunset Sky Dome
            domeMat = MakeV5DomainSunsetSkyMat();
            var domeGo = InstantiateExportedMesh("FX_Ult_V5_DomainSunsetSky", "DomainSunsetSkyDome", root.transform, domeMat);
            domeGo.transform.localPosition = Vector3.zero;
            domeTr = domeGo.transform;

            // 5. 32 Crystal-Clear Floating Iridescent Pixar Soap Bubbles + clean Material cleanup on domain destroy!
            var bubHub = new GameObject("DomainSoapBubblesHub");
            bubHub.transform.SetParent(root.transform, false);
            var bubRunner = bubHub.AddComponent<NardaUltV5DomainBubblesRunner>();
            bubRunner.Init(new[] { stoneMat, cW, cG, cloudMat, domeMat });
            embersHub = bubHub.transform;

            return root;
        }

        /// <summary>
        /// 1:1 Blender V3 Spiraling Silk-Energy Mist Tether Tendrils + Swirling Vortex around pulled enemy!
        /// </summary>
        public static GameObject SpawnUltV3MistTether(Transform parent, out Transform vortexTr)
        {
            var root = new GameObject("FX_Ult_V3_MistTetherRoot");
            root.transform.SetParent(parent, false);
            var mGold = MakeV3StreakWaveMat(ColPitikSolarHot, ColPikoAmberGold, 4.4f, 0.96f, mode: 1, scrollSpeed: 2.8f, xrayBehindWalls: false, queueOffset: 16);
            var mJade = MakeV3StreakWaveMat(ColPikoIceCyan,   ColPikoJade,      4.0f, 0.94f, mode: 1, scrollSpeed: 2.5f, xrayBehindWalls: false, queueOffset: 15);
            InstantiateExportedMultiMatMesh("FX_Ult_V3_MistTether", "TetherTendrils", root.transform, new[] { mGold, mJade });

            var mVort = MakeWispyMistMat(ColPikoJade, ColPikoAmberGold, 2.0f, 0.90f, 0.50f, 3.8f, 0.90f, 0.36f, 0.74f, 2.4f, 1.15f, false, 0f, 12);
            var vGo = InstantiateExportedMesh("FX_Piko_V2_MistShell", "TetherVortex", root.transform, mVort);
            vGo.transform.localScale = new Vector3(0.46f, 0.36f, 0.46f);
            vortexTr = vGo.transform;
            return root;
        }

        /// <summary>
        /// 1:1 Blender Option D ("Puffy 3D Chalk Doodle Pop-Outs") Playful 3D Rock, Paper & Scissors Arena Silhouettes:
        ///   0 = ROCK: Warm Honey-Gold Puffy 3D Cartoon Fist w/ 360° glowing white Tisa chalk silhouette, thumb/knuckle arcs & stars
        ///   1 = PAPER: Wavy Cream-Mint Ruled Filipino Pad-Paper Sheet (seafoam rules, coral margin, 3 chalk binder rings & swirl!)
        ///   2 = SCISSORS: Rigged 2-Blade Pastel Mint-Aqua Safety-Craft Scissors w/ 360° glowing chalk outline, pivot dot & sparkles!
        /// </summary>
        public static GameObject SpawnUltV3Construct(int rpsChoice, Transform parent, out Transform bladeL, out Transform bladeR)
        {
            bladeL = null;
            bladeR = null;
            var root = new GameObject($"FX_Ult_V5_DoodleConstruct_{rpsChoice}");
            root.transform.SetParent(parent, false);

            var mFill    = MakeV5DoodleFillMat(rpsChoice, 1.0f);
            var mOutline = MakeV5DoodleOutlineMat(1.0f, 1.95f);

            if (rpsChoice == 0)
            {
                InstantiateExportedMultiMatMesh("FX_Ult_V5_Doodle_Rock", "ChalkDoodle_Rock", root.transform, new[] { mFill, mOutline });
            }
            else if (rpsChoice == 1)
            {
                InstantiateExportedMultiMatMesh("FX_Ult_V5_Doodle_Paper", "ChalkDoodle_Paper", root.transform, new[] { mFill, mOutline });
            }
            else
            {
                var bL = InstantiateExportedMultiMatMesh("FX_Ult_V5_Doodle_ScissorBladeL", "ChalkDoodle_ScissorBladeL", root.transform, new[] { mFill, mOutline });
                bL.transform.localPosition = new Vector3(0f, 0f, +0.011f);
                bL.transform.localRotation = Quaternion.Euler(0f, 0f, -22f);
                bladeL = bL.transform;

                var bR = InstantiateExportedMultiMatMesh("FX_Ult_V5_Doodle_ScissorBladeR", "ChalkDoodle_ScissorBladeR", root.transform, new[] { mFill, mOutline });
                bR.transform.localPosition = new Vector3(0f, 0f, -0.011f);
                bR.transform.localRotation = Quaternion.Euler(0f, 0f, +22f);
                bladeR = bR.transform;

                InstantiateExportedMesh("FX_Ult_V5_Doodle_ScissorPivot", "ChalkDoodle_ScissorPivot", root.transform, mOutline);
            }

            root.AddComponent<NardaOwnedMatsCleanup>().Init(new[] { mFill, mOutline });
            return root;
        }

        public static void SpawnUltV3SlicedPaperHalves(Vector3 pos, Quaternion rot, float scale)
        {
            var host = new GameObject("FX_Ult_V3_SlicedPaper");
            host.transform.SetPositionAndRotation(pos, rot);
            host.AddComponent<NardaUltV3SlicedPaperRunner>().Init(scale);
        }

        public static void SpawnUltV3TieClash(Vector3 center, Vector3 floorPos)
        {
            var host = new GameObject("FX_Ult_V3_TieClash");
            host.transform.position = center;
            host.AddComponent<NardaUltV3TieClashRunner>().Init(floorPos - center);
        }

        public static void SpawnUltV3KOFinisher(Vector3 impactPos, Vector3 floorPos, int winningChoice)
        {
            var host = new GameObject("FX_Ult_V3_KOFinisher");
            host.transform.position = impactPos;
            host.AddComponent<NardaUltV3KOFinisherRunner>().Init(floorPos - impactPos, winningChoice);
        }

        public static GameObject SpawnUltV3KOHalo(Transform parent, Vector3 localOffset)
        {
            var root = new GameObject("FX_Ult_V3_KOHalo");
            root.transform.SetParent(parent, false);
            root.transform.localPosition = localOffset;
            var mat = MakeHardLightPrismMat(ColPikoAmberGold, ColPikoIceCyan, 2.85f, 0.94f, 0.55f, 0.96f, 1.45f, 16);
            var r = InstantiateExportedMesh("FX_Ult_V3_RingThin", "RefractionHalo", root.transform, mat);
            r.transform.localRotation = Quaternion.Euler(12f, 0f, 0f);
            r.transform.localScale = Vector3.one * 1.05f;
            return root;
        }

        public static GameObject SpawnUltV3WinMotes(Transform parent, Vector3 localOffset)
        {
            var root = new GameObject("FX_Ult_V3_WinMotes");
            root.transform.SetParent(parent, false);
            root.transform.localPosition = localOffset;
            root.AddComponent<NardaUltV3WinMotesRunner>().Init();
            return root;
        }

        public static GameObject SpawnStar4Pt(Transform parent, Color core, Color rim, float scale = 1f, float intensity = 2.0f)
        {
            var mat = MakeBlenderLayerWeightMat(core, intensity, rim, intensity * 0.92f, ColForestInk, 0.45f, 0.52f, 0.98f, 0.76f, false, false, 25);
            var go = InstantiateExportedMesh("FX_Narda_4PtStar", "FX_Star4Pt", parent, mat);
            go.transform.localScale = Vector3.one * scale;
            return go;
        }

        public static GameObject CreateRing(string name, Transform parent, float innerR, float outerR, Color col, Color rim, float intensity = 1.9f, bool additive = false, int queueOffset = 0)
        {
            if (_ringMeshCache == null) _ringMeshCache = BuildAnnulusMesh(0.84f, 1.0f, 64);
            Mesh m = Mathf.Abs((innerR / Mathf.Max(0.001f, outerR)) - 0.84f) < 0.04f ? _ringMeshCache : BuildAnnulusMesh(innerR / Mathf.Max(0.001f, outerR), 1.0f, 56);
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.transform.localScale = new Vector3(outerR, 1f, outerR);
            var mf = go.AddComponent<MeshFilter>(); mf.sharedMesh = m;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = MakeBlenderRibbonMG(intensity, 0.94f, 0.0f, 0.0f, queueOffset);
            mr.shadowCastingMode = ShadowCastingMode.Off;
            mr.receiveShadows = false;
            return go;
        }

        public static GameObject CreateSphereMesh(string name, Transform parent, float radius, Material mat)
        {
            if (_sphereMeshCache == null)
            {
                var tmp = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                _sphereMeshCache = tmp.GetComponent<MeshFilter>().sharedMesh;
                Object.Destroy(tmp);
            }
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.transform.localScale = Vector3.one * (radius * 2f);
            var mf = go.AddComponent<MeshFilter>(); mf.sharedMesh = _sphereMeshCache;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = mat;
            mr.shadowCastingMode = ShadowCastingMode.Off;
            mr.receiveShadows = false;
            return go;
        }

        public static void SpawnChalkAndStarBurst(Vector3 pos, int puffCount, int starCount, float spread, float life, Color starCol)
        {
            var host = new GameObject("FX_Burst_Temp");
            host.transform.position = pos;
            var runner = host.AddComponent<NardaTempBurstRunner>();
            runner.Init(puffCount, starCount, spread, life, starCol);
        }

        private static Mesh BuildAnnulusMesh(float rIn, float rOut, int segs)
        {
            var m = new Mesh { name = "NardaAnnulus" };
            var verts = new Vector3[segs * 2];
            var norms = new Vector3[segs * 2];
            var uvs = new Vector2[segs * 2];
            var tris = new int[segs * 6];
            for (int i = 0; i < segs; i++)
            {
                float a = (i / (float)segs) * Mathf.PI * 2f;
                float c = Mathf.Cos(a), s = Mathf.Sin(a);
                verts[i * 2]     = new Vector3(c * rIn,  0f, s * rIn);
                verts[i * 2 + 1] = new Vector3(c * rOut, 0f, s * rOut);
                norms[i * 2] = norms[i * 2 + 1] = Vector3.up;
                uvs[i * 2]     = new Vector2(i / (float)segs, 0f);
                uvs[i * 2 + 1] = new Vector2(i / (float)segs, 1f);
                int ni = (i + 1) % segs;
                int t = i * 6;
                tris[t] = i * 2; tris[t + 1] = i * 2 + 1; tris[t + 2] = ni * 2 + 1;
                tris[t + 3] = i * 2; tris[t + 4] = ni * 2 + 1; tris[t + 5] = ni * 2;
            }
            m.vertices = verts; m.normals = norms; m.uv = uvs; m.triangles = tris;
            m.RecalculateBounds();
            return m;
        }
    }

    public class NardaTempBurstRunner : MonoBehaviour
    {
        private readonly List<(Transform tr, Vector3 vel, float baseScale, bool isStar)> _items = new List<(Transform, Vector3, float, bool)>();
        private float _age, _life = 0.5f;

        public void Init(int puffs, int stars, float spread, float life, Color starCol)
        {
            _life = Mathf.Max(0.15f, life);
            var puffMat = NardaVFXFactory.MakeBlenderLayerWeightMat(
                NardaVFXFactory.ColChalkCream, 1.32f,
                NardaVFXFactory.ColSageMint, 1.15f,
                NardaVFXFactory.ColForestInk, 0.45f,
                0.54f, 0.90f, 0.76f, true, false, 20);
            for (int i = 0; i < puffs; i++)
            {
                float ang = (i / (float)Mathf.Max(1, puffs)) * Mathf.PI * 2f + Random.Range(-0.25f, 0.25f);
                var go = NardaVFXFactory.CreateSphereMesh("Puff", transform, Random.Range(0.042f, 0.072f), puffMat);
                Vector3 v = new Vector3(Mathf.Cos(ang), Random.Range(0.18f, 0.55f), Mathf.Sin(ang)) * Random.Range(spread * 0.55f, spread);
                _items.Add((go.transform, v, go.transform.localScale.x, false));
            }
            for (int i = 0; i < stars; i++)
            {
                float ang = (i / (float)Mathf.Max(1, stars)) * Mathf.PI * 2f + Random.Range(-0.35f, 0.35f);
                Color sc = (i % 2 == 0) ? starCol : NardaVFXFactory.ColMintBright;
                float s = Random.Range(0.60f, 1.05f);
                var go = NardaVFXFactory.SpawnStar4Pt(transform, sc, NardaVFXFactory.ColChalkCream, s, 2.15f);
                Vector3 v = new Vector3(Mathf.Cos(ang), Random.Range(0.35f, 0.95f), Mathf.Sin(ang)) * Random.Range(spread * 0.8f, spread * 1.35f);
                _items.Add((go.transform, v, s, true));
            }
        }

        private void Update()
        {
            _age += Time.deltaTime;
            float t = Mathf.Clamp01(_age / _life);
            if (t >= 1f) { Destroy(gameObject); return; }
            float damp = 1f - t * 0.75f;
            for (int i = 0; i < _items.Count; i++)
            {
                var it = _items[i];
                if (it.tr == null) continue;
                it.tr.localPosition += it.vel * (damp * Time.deltaTime);
                if (it.isStar) it.tr.Rotate(0f, 240f * Time.deltaTime, 120f * Time.deltaTime);
                float sc = it.baseScale * (it.isStar ? Mathf.Sin((1f - t) * Mathf.PI * 0.5f) : Mathf.Lerp(0.8f, 1.25f, t) * (1f - t));
                it.tr.localScale = Vector3.one * Mathf.Max(0.001f, sc);
            }
        }
    }

    /// <summary>
    /// 1:1 Blender V2 Piko Stone Skip Impact Runner (Chalk shock ripple + low radial ground mist + 5 glassy prism sparks).
    /// </summary>
    public class NardaPikoV2SkipRunner : MonoBehaviour
    {
        private static readonly int PropAlpha = Shader.PropertyToID("_Alpha");
        private Transform _ringTr, _mistTr;
        private Material _ringMat, _mistMat;
        private readonly List<(Transform tr, Vector3 vel, Vector3 spin, float baseScale)> _shards = new List<(Transform, Vector3, Vector3, float)>(6);
        private float _age, _life = 0.36f, _endRingScale = 1.45f;

        public void Init(bool secondBounce)
        {
            _life = secondBounce ? 0.30f : 0.38f;
            _endRingScale = secondBounce ? 1.05f : 1.55f;

            _ringMat = NardaVFXFactory.MakeChalkStrokeMat(
                secondBounce ? NardaVFXFactory.ColPikoAmberGold : NardaVFXFactory.ColPikoChalkCream,
                NardaVFXFactory.ColPikoChalkJade, 1.38f, 0.92f, 82f, 20f, 6, uncached: true);
            _ringTr = NardaVFXFactory.InstantiateExportedMesh("FX_Piko_V2_ChalkShockRing", "SkipRing", transform, _ringMat).transform;
            _ringTr.localScale = new Vector3(0.28f, 1f, 0.28f);

            _mistMat = NardaVFXFactory.MakeWispyMistMat(
                NardaVFXFactory.ColPikoMistDeep, NardaVFXFactory.ColPikoJade,
                1.30f, 0.84f, 0.42f, 3.4f, 0.85f, 0.36f, 0.74f, 1.8f, 0.80f, radialFade: true, zFadeHeight: 0f, queueOffset: -8, uncached: true);
            _mistTr = NardaVFXFactory.InstantiateExportedMesh("FX_Piko_V2_GroundMistDisc", "SkipMist", transform, _mistMat).transform;
            _mistTr.localScale = new Vector3(0.24f, 0.55f, 0.24f);

            var matJ = NardaVFXFactory.MakeHardLightPrismMat(NardaVFXFactory.ColPikoJade, NardaVFXFactory.ColPikoIceCyan, 2.05f, 0.92f, 0.26f, 0.88f, 1.65f, 14);
            var matG = NardaVFXFactory.MakeHardLightPrismMat(NardaVFXFactory.ColPikoAmberGold, NardaVFXFactory.ColPikoIceCyan, 2.25f, 0.94f, 0.26f, 0.88f, 1.65f, 16);
            int count = secondBounce ? 4 : 6;
            for (int i = 0; i < count; i++)
            {
                float a = (i / (float)count) * Mathf.PI * 2f + Random.Range(-0.25f, 0.25f);
                var sh = NardaVFXFactory.InstantiateExportedMesh("FX_Piko_V2_ShardPrism", $"Spark_{i}", transform, (i % 2 == 0) ? matJ : matG);
                float sc = Random.Range(0.45f, 0.78f);
                sh.transform.localPosition = Vector3.up * 0.04f;
                sh.transform.localScale = Vector3.one * sc;
                Vector3 v = new Vector3(Mathf.Cos(a) * Random.Range(0.55f, 1.15f), Random.Range(0.45f, 1.05f), Mathf.Sin(a) * Random.Range(0.55f, 1.15f));
                Vector3 sp = new Vector3(Random.Range(-360f, 360f), Random.Range(-420f, 420f), Random.Range(-280f, 280f));
                _shards.Add((sh.transform, v, sp, sc));
            }
        }

        private void Update()
        {
            _age += Time.deltaTime;
            float t = Mathf.Clamp01(_age / _life);
            if (t >= 1f) { Destroy(gameObject); return; }

            float ease = 1f - Mathf.Pow(1f - t, 2.5f);
            float fade = 1f - Mathf.Pow(t, 1.55f);

            if (_ringTr != null)
            {
                float rs = Mathf.Lerp(0.28f, _endRingScale, ease);
                _ringTr.localScale = new Vector3(rs, 1f, rs);
                if (_ringMat != null) _ringMat.SetFloat(PropAlpha, fade * 0.92f);
            }
            if (_mistTr != null)
            {
                float ms = Mathf.Lerp(0.24f, _endRingScale * 0.62f, ease);
                _mistTr.localScale = new Vector3(ms, Mathf.Lerp(0.55f, 0.72f, t), ms);
                _mistTr.Rotate(0f, 75f * Time.deltaTime, 0f);
                if (_mistMat != null) _mistMat.SetFloat(PropAlpha, fade * 0.80f);
            }
            for (int i = 0; i < _shards.Count; i++)
            {
                var s = _shards[i];
                if (s.tr == null) continue;
                s.tr.localPosition += s.vel * ((1f - t * 0.65f) * Time.deltaTime);
                s.tr.localPosition += Vector3.down * (1.8f * t * Time.deltaTime);
                s.tr.Rotate(s.spin * Time.deltaTime);
                s.tr.localScale = Vector3.one * Mathf.Max(0.001f, s.baseScale * (1f - t * t));
            }
        }

        private void OnDestroy()
        {
            if (_ringMat != null) Destroy(_ringMat);
            if (_mistMat != null) Destroy(_mistMat);
        }
    }

    /// <summary>
    /// 1:1 Blender V2 Piko Spatial-Tear Warp Burst Runner (Depart & Arrive):
    /// - Organic Fresnel-feathered Jade-Cyan Mist Plume (FX_Piko_V2_MistShell, edgePow=3.5 -> ZERO bubble borders!)
    /// - Rising Vertical-Faded Gold-Jade Vortex Mist Veil on Arrive (FX_Piko_V2_MistVortexVeil, zFade=0.88) / Nested Gold Mist on Depart
    /// - Radial Ground Mist Blanket + Dual Hand-Drawn Chalk Shockwave Rings on Arrive
    /// - 20 Faceted Glassy Prism Refraction Shards (Bursting forward on Depart, swirling inward & reforming on Arrive!)
    /// - 8 Aerodynamic Outer-Perimeter Kinetic Light Streaks (NEVER obscuring face!)
    /// </summary>
    public class NardaPikoV2WarpBurstRunner : MonoBehaviour
    {
        private static readonly int PropAlpha = Shader.PropertyToID("_Alpha");

        private bool _isArrive;
        private float _age, _life;

        private Transform _mistJadeTr, _mistGoldTr, _groundMistTr, _shockInnerTr, _shockOuterTr;
        private Material _mistJadeMat, _mistGoldMat, _groundMistMat, _shockInnerMat, _shockOuterMat;
        private Material _shardJadeMat, _shardGoldMat, _streakJadeMat, _streakGoldMat;

        private struct ShardData
        {
            public Transform tr;
            public Vector3 pStart, pMid, pEnd;
            public Vector3 spin;
            public float scale;
        }
        private struct StreakData
        {
            public Transform tr;
            public Vector3 basePos;
            public float zDrift;
            public Vector3 baseScale;
        }
        private readonly List<ShardData> _shards = new List<ShardData>(20);
        private readonly List<StreakData> _streaks = new List<StreakData>(8);

        public void Init(bool isArrive)
        {
            _isArrive = isArrive;
            _life = isArrive ? 0.56f : 0.44f;

            // 1. Primary Organic Feathered Jade-Cyan Vapor Plume (edgePow=3.2 -> ZERO bubble borders!)
            _mistJadeMat = NardaVFXFactory.MakeWispyMistMat(
                NardaVFXFactory.ColPikoMistDeep, NardaVFXFactory.ColPikoIceCyan,
                1.55f, 0.96f, 0.56f, 3.4f, 0.92f, 0.36f, 0.72f, 3.1f, 0.85f, false, 0f, 10, uncached: true);
            _mistJadeTr = NardaVFXFactory.InstantiateExportedMesh("FX_Piko_V2_MistShell", "MistPlume_Jade", transform, _mistJadeMat).transform;
            _mistJadeTr.localPosition = new Vector3(0f, isArrive ? 0.52f : 0.50f, 0f);
            _mistJadeTr.localScale = isArrive ? new Vector3(0.62f, 0.76f, 0.62f) : new Vector3(0.50f, 0.68f, 0.58f);

            // 2. Secondary Warm Amber-Gold Ethereal Mist (Vortex Veil w/ Y-fade on Arrive; tight nested plume on Depart!)
            if (isArrive)
            {
                _mistGoldMat = NardaVFXFactory.MakeWispyMistMat(
                    NardaVFXFactory.ColPikoJade, NardaVFXFactory.ColPikoAmberGold,
                    1.60f, 0.94f, 0.52f, 3.8f, 0.92f, 0.38f, 0.73f, 2.5f, 0.95f, false, 0.88f, 12, uncached: true);
                _mistGoldTr = NardaVFXFactory.InstantiateExportedMesh("FX_Piko_V2_MistVortexVeil", "MistVortex_Gold", transform, _mistGoldMat).transform;
                _mistGoldTr.localPosition = Vector3.zero;
                _mistGoldTr.localScale = new Vector3(0.85f, 0.95f, 0.85f);

                // Ground mist pulse + Dual hand-drawn chalk shock ripples!
                _groundMistMat = NardaVFXFactory.MakeWispyMistMat(
                    NardaVFXFactory.ColPikoMistDeep, NardaVFXFactory.ColPikoJade,
                    1.52f, 0.94f, 0.52f, 3.2f, 0.92f, 0.35f, 0.72f, 1.6f, 0.60f, radialFade: true, zFadeHeight: 0f, queueOffset: -8, uncached: true);
                _groundMistTr = NardaVFXFactory.InstantiateExportedMesh("FX_Piko_V2_GroundMistDisc", "ArriveGroundMist", transform, _groundMistMat).transform;
                _groundMistTr.localScale = new Vector3(1.15f, 1.05f, 1.25f);

                _shockInnerMat = NardaVFXFactory.MakeChalkStrokeMat(NardaVFXFactory.ColPikoChalkCream, NardaVFXFactory.ColPikoChalkJade, 1.38f, 0.96f, 80f, 20f, 5, uncached: true);
                _shockInnerTr = NardaVFXFactory.InstantiateExportedMesh("FX_Piko_V2_ChalkShockRing", "ArriveChalkShockInner", transform, _shockInnerMat).transform;
                _shockInnerTr.localScale = new Vector3(0.50f, 1f, 0.50f);

                _shockOuterMat = NardaVFXFactory.MakeChalkStrokeMat(NardaVFXFactory.ColPikoAmberGold, NardaVFXFactory.ColPikoChalkJade, 1.52f, 0.94f, 80f, 20f, 6, uncached: true);
                _shockOuterTr = NardaVFXFactory.InstantiateExportedMesh("FX_Piko_V2_ChalkShockRing", "ArriveChalkShockOuter", transform, _shockOuterMat).transform;
                _shockOuterTr.localPosition = Vector3.up * 0.005f;
                _shockOuterTr.localScale = new Vector3(0.68f, 1f, 0.68f);
            }
            else
            {
                _mistGoldMat = NardaVFXFactory.MakeWispyMistMat(
                    NardaVFXFactory.ColPikoJade, NardaVFXFactory.ColPikoAmberGold,
                    1.45f, 0.90f, 0.40f, 3.8f, 0.88f, 0.42f, 0.77f, 3.0f, 0.95f, false, 0f, 12, uncached: true);
                _mistGoldTr = NardaVFXFactory.InstantiateExportedMesh("FX_Piko_V2_MistShell", "MistPlume_Gold", transform, _mistGoldMat).transform;
                _mistGoldTr.localPosition = new Vector3(0f, 0.46f, 0.06f);
                _mistGoldTr.localScale = new Vector3(0.38f, 0.58f, 0.44f);
            }

            // 3. 20 Faceted Glassy Prism Refraction Shards (matching Blender build_narda_skill1_piko_v2.py!)
            _shardJadeMat = NardaVFXFactory.MakeHardLightPrismMat(NardaVFXFactory.ColPikoJade, NardaVFXFactory.ColPikoIceCyan, 2.05f, 0.92f, 0.26f, 0.88f, 1.65f, 16, uncached: true);
            _shardGoldMat = NardaVFXFactory.MakeHardLightPrismMat(NardaVFXFactory.ColPikoAmberGold, NardaVFXFactory.ColPikoIceCyan, 2.25f, 0.94f, 0.26f, 0.88f, 1.65f, 18, uncached: true);

            for (int i = 0; i < 20; i++)
            {
                float ang = i * (Mathf.PI * 2f / 20f) * 3f + (i % 3) * 0.42f;
                float y0 = 0.14f + (i / 20f) * 0.78f;
                float rIn = 0.09f + (i % 4) * 0.035f;
                float rOut = 0.32f + (i % 5) * 0.085f;
                float dx = Mathf.Cos(ang), dz = Mathf.Sin(ang);

                var sh = NardaVFXFactory.InstantiateExportedMesh("FX_Piko_V2_ShardPrism", $"Shard_{i:00}", transform, (i % 3 != 0) ? _shardJadeMat : _shardGoldMat);
                float sc = 0.85f + (i % 4) * 0.18f;
                sh.transform.localRotation = Quaternion.Euler(i * 28f, i * 42f, ang * Mathf.Rad2Deg);

                Vector3 pS, pM, pE;
                if (!isArrive)
                {
                    pS = new Vector3(dx * rIn, y0, dz * rIn);
                    pM = new Vector3(dx * rOut, y0 + 0.14f, dz * rOut + 0.42f);
                    pE = new Vector3(dx * rOut * 1.15f, y0 + 0.26f, dz * rOut + 1.25f);
                }
                else
                {
                    pS = new Vector3(dx * rOut * 1.35f, y0 + 0.16f, dz * rOut * 1.35f - 0.18f);
                    pM = new Vector3(dx * rIn * 0.95f, y0, dz * rIn * 0.95f);
                    pE = new Vector3(dx * rOut * 1.45f, y0 + 0.10f, dz * rOut * 1.45f);
                }
                sh.transform.localPosition = pS;
                _shards.Add(new ShardData
                {
                    tr = sh.transform,
                    pStart = pS,
                    pMid = pM,
                    pEnd = pE,
                    spin = new Vector3(240f + (i % 3) * 80f, 320f + (i % 4) * 65f, 190f),
                    scale = sc
                });
            }

            // 4. 8 Aerodynamic Perimeter Kinetic Light Streaks (lateral flanks r=0.34..0.46m -> ZERO face crossing!)
            _streakJadeMat = NardaVFXFactory.MakeHardLightPrismMat(NardaVFXFactory.ColPikoJade, NardaVFXFactory.ColPikoIceCyan, 2.05f, 0.82f, 0.24f, 0.84f, 1.55f, 14, uncached: true);
            _streakGoldMat = NardaVFXFactory.MakeHardLightPrismMat(NardaVFXFactory.ColPikoAmberGold, NardaVFXFactory.ColPikoIceCyan, 2.25f, 0.84f, 0.24f, 0.84f, 1.55f, 15, uncached: true);

            for (int i = 0; i < 8; i++)
            {
                var st = NardaVFXFactory.InstantiateExportedMesh("FX_Piko_V2_KineticStreak", $"Streak_{i}", transform, (i % 2 == 0) ? _streakJadeMat : _streakGoldMat);
                float side = (i % 2 == 0) ? 1f : -1f;
                float r = 0.34f + (i % 3) * 0.065f;
                float y = 0.22f + (i % 4) * 0.21f;
                float zOff = (i < 4) ? -0.10f : ((i % 3 - 1) * 0.18f);
                Vector3 bp = new Vector3(side * r, y, zOff);
                st.transform.localPosition = bp;
                st.transform.localRotation = Quaternion.Euler((i % 3 - 1) * 14f, side * (i < 4 ? -10f : 24f), side * 18f);
                Vector3 bSc = (i < 4) ? new Vector3(1.0f, 1.0f, 1.0f) : new Vector3(0.85f, 0.85f, 0.58f);
                st.transform.localScale = bSc;
                _streaks.Add(new StreakData
                {
                    tr = st.transform,
                    basePos = bp,
                    zDrift = isArrive ? 0.55f : 1.05f,
                    baseScale = bSc
                });
            }
        }

        private void Update()
        {
            _age += Time.deltaTime;
            float t = Mathf.Clamp01(_age / _life);
            if (t >= 1f) { Destroy(gameObject); return; }

            float ease = 1f - Mathf.Pow(1f - t, 2.3f);
            float env = Mathf.Sin(Mathf.Clamp01(t) * Mathf.PI);
            float fadeOut = 1f - Mathf.SmoothStep(0.35f, 1.0f, t);

            // 1. Primary Jade-Cyan Mist Plume
            if (_mistJadeTr != null)
            {
                if (!_isArrive)
                {
                    _mistJadeTr.localPosition = new Vector3(0f, Mathf.Lerp(0.50f, 0.62f, ease), Mathf.Lerp(0f, 0.78f, ease));
                    _mistJadeTr.localScale = Vector3.Lerp(new Vector3(0.52f, 0.72f, 0.62f), new Vector3(0.82f, 0.86f, 1.18f), ease);
                    _mistJadeTr.Rotate(12f * Time.deltaTime, 220f * Time.deltaTime, 8f * Time.deltaTime);
                }
                else
                {
                    _mistJadeTr.localPosition = new Vector3(0f, Mathf.Lerp(0.54f, 0.42f, ease), 0f);
                    _mistJadeTr.localScale = Vector3.Lerp(new Vector3(0.62f, 0.76f, 0.62f), new Vector3(0.98f, 0.66f, 0.98f), ease);
                    _mistJadeTr.Rotate(0f, -240f * Time.deltaTime, 0f);
                }
                if (_mistJadeMat != null) _mistJadeMat.SetFloat(PropAlpha, fadeOut * 0.94f);
            }

            // 2. Secondary Gold Mist / Rising Vortex Veil
            if (_mistGoldTr != null)
            {
                if (!_isArrive)
                {
                    _mistGoldTr.localPosition = new Vector3(0f, Mathf.Lerp(0.46f, 0.58f, ease), Mathf.Lerp(0.05f, 0.52f, ease));
                    _mistGoldTr.localScale = Vector3.Lerp(new Vector3(0.40f, 0.58f, 0.46f), new Vector3(0.65f, 0.74f, 0.88f), ease);
                    _mistGoldTr.Rotate(-10f * Time.deltaTime, -260f * Time.deltaTime, 0f);
                }
                else
                {
                    _mistGoldTr.localScale = Vector3.Lerp(new Vector3(0.85f, 0.95f, 0.85f), new Vector3(1.32f, 0.76f, 1.32f), ease);
                    _mistGoldTr.Rotate(0f, 290f * Time.deltaTime, 0f);
                }
                if (_mistGoldMat != null) _mistGoldMat.SetFloat(PropAlpha, fadeOut * 0.90f);
            }

            // 3. Arrive Ground Mist + Dual Chalk Shock Rings
            if (_groundMistTr != null)
            {
                _groundMistTr.localScale = Vector3.Lerp(new Vector3(1.05f, 1.05f, 1.15f), new Vector3(1.65f, 0.85f, 1.72f), ease);
                _groundMistTr.Rotate(0f, 110f * Time.deltaTime, 0f);
                if (_groundMistMat != null) _groundMistMat.SetFloat(PropAlpha, fadeOut * 0.92f);
            }
            if (_shockInnerTr != null)
            {
                float s1 = Mathf.Lerp(0.50f, 2.15f, ease);
                _shockInnerTr.localScale = new Vector3(s1, 1f, s1);
                if (_shockInnerMat != null) _shockInnerMat.SetFloat(PropAlpha, (1f - Mathf.Pow(t, 1.4f)) * 0.96f);
            }
            if (_shockOuterTr != null)
            {
                float s2 = Mathf.Lerp(0.68f, 2.55f, ease);
                _shockOuterTr.localScale = new Vector3(s2, 1f, s2);
                if (_shockOuterMat != null) _shockOuterMat.SetFloat(PropAlpha, (1f - Mathf.Pow(t, 1.25f)) * 0.92f);
            }

            // 4. 20 Faceted Prism Shards
            float shardAlpha = Mathf.Clamp01(env * 1.45f) * 0.94f;
            if (_shardJadeMat != null) _shardJadeMat.SetFloat(PropAlpha, shardAlpha);
            if (_shardGoldMat != null) _shardGoldMat.SetFloat(PropAlpha, shardAlpha);
            for (int i = 0; i < _shards.Count; i++)
            {
                var sd = _shards[i];
                if (sd.tr == null) continue;
                Vector3 pos = (t < 0.45f)
                    ? Vector3.Lerp(sd.pStart, sd.pMid, t / 0.45f)
                    : Vector3.Lerp(sd.pMid, sd.pEnd, (t - 0.45f) / 0.55f);
                sd.tr.localPosition = pos;
                sd.tr.Rotate(sd.spin * Time.deltaTime);
                float sc = sd.scale * Mathf.Clamp01(env * 1.65f);
                sd.tr.localScale = Vector3.one * Mathf.Max(0.001f, sc);
            }

            // 5. 8 Perimeter Kinetic Light Streaks
            float stkAlpha = Mathf.Clamp01(Mathf.Sin(Mathf.Clamp01(t * 1.15f) * Mathf.PI)) * 0.84f;
            if (_streakJadeMat != null) _streakJadeMat.SetFloat(PropAlpha, stkAlpha);
            if (_streakGoldMat != null) _streakGoldMat.SetFloat(PropAlpha, stkAlpha);
            for (int i = 0; i < _streaks.Count; i++)
            {
                var st = _streaks[i];
                if (st.tr == null) continue;
                st.tr.localPosition = st.basePos + new Vector3(0f, 0f, ease * st.zDrift);
                st.tr.localScale = new Vector3(st.baseScale.x, st.baseScale.y, st.baseScale.z * (0.65f + 0.75f * env));
            }
        }

        private void OnDestroy()
        {
            if (_mistJadeMat != null) Destroy(_mistJadeMat);
            if (_mistGoldMat != null) Destroy(_mistGoldMat);
            if (_groundMistMat != null) Destroy(_groundMistMat);
            if (_shockInnerMat != null) Destroy(_shockInnerMat);
            if (_shockOuterMat != null) Destroy(_shockOuterMat);
            if (_shardJadeMat != null) Destroy(_shardJadeMat);
            if (_shardGoldMat != null) Destroy(_shardGoldMat);
            if (_streakJadeMat != null) Destroy(_streakJadeMat);
            if (_streakGoldMat != null) Destroy(_streakGoldMat);
        }
    }

    /// <summary>
    /// 1:1 Blender V2 Pitik Bulag Solar-Mist Flash Detonation Runner:
    /// - Feathered Solar Bloom Core (NardaSolarBloomURP -> blazing white-gold core fading softly to 0.0!)
    /// - Optical Anamorphic Horizontal Lens-Flare Streak (NardaOpticalFlareURP -> ZERO hard polygon bars!)
    /// - Expanding Glassy Jade-Gold Refraction Shock Ring
    /// - Billowing Fresnel-Feathered Jade-Cyan & Warm Solar-Amber Vapor Plumes (FX_Piko_V2_MistShell!)
    /// - 16 Faceted Glassy Solar-Refraction Shards bursting cleanly outward!
    /// </summary>
    public class NardaPitikV2FlashBurstRunner : MonoBehaviour
    {
        private static readonly int PropAlpha = Shader.PropertyToID("_Alpha");
        private float _age, _life = 0.88f;

        private Transform _coreTr, _flareTr, _shockTr, _mistJadeTr, _mistGoldTr;
        private Material _coreMat, _flareMat, _shockMat, _mistJadeMat, _mistGoldMat, _shardGoldMat, _shardJadeMat;
        private readonly List<(Transform tr, Vector3 dir, float dist, Vector3 spin, float scale)> _shards = new List<(Transform, Vector3, float, Vector3, float)>(16);

        public void Init()
        {
            _coreMat = NardaVFXFactory.MakeSolarBloomMat(NardaVFXFactory.ColPitikSolarHot, NardaVFXFactory.ColPikoAmberGold, 3.4f, 1.0f, 2.5f, 4, uncached: true);
            _coreTr = NardaVFXFactory.InstantiateExportedMesh("FX_Pitik_V2_FlashCore", "SolarBloomCore", transform, _coreMat).transform;
            _coreTr.localScale = Vector3.one * 0.28f;

            _flareMat = NardaVFXFactory.MakeOpticalFlareMat(NardaVFXFactory.ColPitikSolarHot, NardaVFXFactory.ColPikoAmberGold, 3.8f, 1.0f, 2.6f, 2.2f, 6, uncached: true);
            _flareTr = NardaVFXFactory.InstantiateExportedMesh("FX_Pitik_V2_AnamorphicFlare", "OpticalAnamorphicFlare", transform, _flareMat).transform;
            _flareTr.localScale = Vector3.one * 0.50f;
            if (Camera.main != null)
            {
                Vector3 toCam = Camera.main.transform.position - transform.position;
                toCam.y = 0f;
                if (toCam.sqrMagnitude > 0.001f) _flareTr.rotation = Quaternion.LookRotation(toCam.normalized, Vector3.up);
            }

            _shockMat = NardaVFXFactory.MakeHardLightPrismMat(NardaVFXFactory.ColPikoJade, NardaVFXFactory.ColPikoAmberGold, 2.35f, 0.96f, 0.34f, 0.94f, 1.50f, 14, uncached: true);
            _shockTr = NardaVFXFactory.InstantiateExportedMesh("FX_Pitik_V2_FlashShockRing", "FlashShockRing", transform, _shockMat).transform;
            _shockTr.localScale = Vector3.one * 0.28f;
            if (Camera.main != null) _shockTr.LookAt(Camera.main.transform);

            _mistJadeMat = NardaVFXFactory.MakeWispyMistMat(
                NardaVFXFactory.ColPikoMistDeep, NardaVFXFactory.ColPikoIceCyan,
                1.55f, 0.96f, 0.56f, 3.0f, 0.90f, 0.36f, 0.72f, 3.2f, 0.92f, false, 0f, 10, uncached: true);
            _mistJadeTr = NardaVFXFactory.InstantiateExportedMesh("FX_Piko_V2_MistShell", "BurstMistJade", transform, _mistJadeMat).transform;
            _mistJadeTr.localScale = Vector3.one * 0.58f;

            _mistGoldMat = NardaVFXFactory.MakeWispyMistMat(
                NardaVFXFactory.ColPikoJade, NardaVFXFactory.ColPikoAmberGold,
                1.75f, 0.96f, 0.54f, 3.6f, 0.90f, 0.38f, 0.73f, 3.0f, 1.00f, false, 0f, 12, uncached: true);
            _mistGoldTr = NardaVFXFactory.InstantiateExportedMesh("FX_Piko_V2_MistShell", "BurstMistGold", transform, _mistGoldMat).transform;
            _mistGoldTr.localScale = Vector3.one * 0.44f;

            _shardGoldMat = NardaVFXFactory.MakeHardLightPrismMat(NardaVFXFactory.ColPikoAmberGold, NardaVFXFactory.ColPitikSolarHot, 2.45f, 0.96f, 0.28f, 0.92f, 1.60f, 18, uncached: true);
            _shardJadeMat = NardaVFXFactory.MakeHardLightPrismMat(NardaVFXFactory.ColPikoJade, NardaVFXFactory.ColPikoIceCyan, 2.25f, 0.94f, 0.26f, 0.90f, 1.60f, 17, uncached: true);

            for (int i = 0; i < 16; i++)
            {
                float phi = i * (Mathf.PI * 2f / 16f) * 3f + (i % 3) * 0.35f;
                float elev = -0.35f + (i / 15f) * 0.85f;
                Vector3 dir = new Vector3(Mathf.Cos(phi) * Mathf.Cos(elev), Mathf.Sin(elev), Mathf.Sin(phi) * Mathf.Cos(elev)).normalized;
                var sh = NardaVFXFactory.InstantiateExportedMesh("FX_Piko_V2_ShardPrism", $"FlashShard_{i:00}", transform, (i % 3 != 0) ? _shardGoldMat : _shardJadeMat);
                float sc = 0.85f + (i % 4) * 0.18f;
                sh.transform.localPosition = dir * 0.12f;
                sh.transform.localRotation = Quaternion.Euler(i * 34f, i * 48f, phi * Mathf.Rad2Deg);
                _shards.Add((sh.transform, dir, 0.65f + (i % 5) * 0.16f, new Vector3(260f + (i % 3) * 80f, 340f, 210f), sc));
            }
        }

        private void Update()
        {
            _age += Time.deltaTime;
            float t = Mathf.Clamp01(_age / _life);
            if (t >= 1f) { Destroy(gameObject); return; }

            // 1. Feathered Solar Core Bloom (fast punch over first 0.44s)
            float tCore = Mathf.Clamp01(_age / 0.44f);
            if (_coreTr != null)
            {
                float sc = tCore < 0.28f ? Mathf.Lerp(0.28f, 0.56f, tCore / 0.28f) : Mathf.Lerp(0.56f, 0.18f, (tCore - 0.28f) / 0.72f);
                _coreTr.localScale = Vector3.one * sc;
                if (_coreMat != null) _coreMat.SetFloat(PropAlpha, (1f - Mathf.Pow(tCore, 1.6f)) * 0.98f);
            }

            // 2. Optical Anamorphic Flare (snappy horizontal streak over 0.38s)
            float tFl = Mathf.Clamp01(_age / 0.38f);
            if (_flareTr != null)
            {
                float sx = Mathf.Lerp(0.55f, 1.65f, 1f - Mathf.Pow(1f - tFl, 2.6f));
                float sy = Mathf.Lerp(1.15f, 0.32f, tFl);
                _flareTr.localScale = new Vector3(sx, sy, sx * 0.85f);
                if (_flareMat != null) _flareMat.SetFloat(PropAlpha, (1f - Mathf.Pow(tFl, 1.45f)) * 1.0f);
            }

            // 3. Refraction Shock Ring
            float tSh = Mathf.Clamp01(_age / 0.68f);
            if (_shockTr != null)
            {
                float ease = 1f - Mathf.Pow(1f - tSh, 2.4f);
                _shockTr.localScale = Vector3.one * Mathf.Lerp(0.28f, 2.85f, ease);
                if (_shockMat != null) _shockMat.SetFloat(PropAlpha, (1f - Mathf.Pow(tSh, 1.4f)) * 0.94f);
            }

            // 4. Billowing Ethereal Jade & Warm Solar-Amber Mist Plumes
            float easeM = 1f - Mathf.Pow(1f - t, 2.1f);
            float fadeM = 1f - Mathf.SmoothStep(0.28f, 1.0f, t);
            if (_mistJadeTr != null)
            {
                _mistJadeTr.localScale = Vector3.one * Mathf.Lerp(0.60f, 1.52f, easeM);
                _mistJadeTr.Rotate(16f * Time.deltaTime, 150f * Time.deltaTime, 10f * Time.deltaTime);
                if (_mistJadeMat != null) _mistJadeMat.SetFloat(PropAlpha, fadeM * 0.96f);
            }
            if (_mistGoldTr != null)
            {
                _mistGoldTr.localScale = Vector3.one * Mathf.Lerp(0.45f, 1.22f, easeM);
                _mistGoldTr.Rotate(-14f * Time.deltaTime, -180f * Time.deltaTime, 12f * Time.deltaTime);
                if (_mistGoldMat != null) _mistGoldMat.SetFloat(PropAlpha, fadeM * 0.94f);
            }

            // 5. 16 Glassy Solar-Refraction Shards
            float tSd = Mathf.Clamp01(_age / 0.68f);
            float easeS = 1f - Mathf.Pow(1f - tSd, 2.3f);
            float sdAlpha = (1f - Mathf.SmoothStep(0.45f, 1.0f, tSd)) * 0.96f;
            if (_shardGoldMat != null) _shardGoldMat.SetFloat(PropAlpha, sdAlpha);
            if (_shardJadeMat != null) _shardJadeMat.SetFloat(PropAlpha, sdAlpha);
            for (int i = 0; i < _shards.Count; i++)
            {
                var s = _shards[i];
                if (s.tr == null) continue;
                s.tr.localPosition = s.dir * Mathf.Lerp(0.14f, s.dist, easeS);
                s.tr.Rotate(s.spin * Time.deltaTime);
                s.tr.localScale = Vector3.one * Mathf.Max(0.001f, s.scale * (1f - tSd * tSd));
            }
        }

        private void OnDestroy()
        {
            if (_coreMat != null) Destroy(_coreMat);
            if (_flareMat != null) Destroy(_flareMat);
            if (_shockMat != null) Destroy(_shockMat);
            if (_mistJadeMat != null) Destroy(_mistJadeMat);
            if (_mistGoldMat != null) Destroy(_mistGoldMat);
            if (_shardGoldMat != null) Destroy(_shardGoldMat);
            if (_shardJadeMat != null) Destroy(_shardJadeMat);
        }
    }

    /// <summary>
    /// 1:1 Blender V2 Misty Solar Refraction Blinded Victim Dazzle (attached to blinded enemies — ZERO comic dizzy stars!).
    /// </summary>
    public class NardaPitikV2VictimDazzleRunner : MonoBehaviour
    {
        private Transform _mistTr, _ringsTr, _glintTr;
        private Material _mistMat, _ringsMat, _glintMat;

        public void Init()
        {
            _mistMat = NardaVFXFactory.MakeWispyMistMat(
                NardaVFXFactory.ColPikoMistDeep, NardaVFXFactory.ColPikoAmberGold,
                1.48f, 0.88f, 0.42f, 3.4f, 0.88f, 0.42f, 0.76f, 3.4f, 0.75f, false, 0f, 8, uncached: true);
            _mistTr = NardaVFXFactory.InstantiateExportedMesh("FX_Piko_V2_MistShell", "VictimMist", transform, _mistMat).transform;
            _mistTr.localPosition = new Vector3(0f, -0.10f, 0f);
            _mistTr.localScale = new Vector3(0.42f, 0.34f, 0.42f);

            _ringsMat = NardaVFXFactory.MakeHardLightPrismMat(
                NardaVFXFactory.ColPikoAmberGold, NardaVFXFactory.ColPikoIceCyan,
                2.15f, 0.86f, 0.28f, 0.88f, 1.55f, 14, uncached: true);
            _ringsTr = NardaVFXFactory.InstantiateExportedMesh("FX_Pitik_V2_VictimFlareRings", "VictimFlareRings", transform, _ringsMat).transform;
            _ringsTr.localPosition = new Vector3(0f, -0.04f, 0f);

            _glintMat = NardaVFXFactory.MakeOpticalFlareMat(
                NardaVFXFactory.ColPitikSolarHot, NardaVFXFactory.ColPikoAmberGold,
                2.85f, 0.92f, 2.6f, 2.2f, 18, uncached: true);
            _glintTr = NardaVFXFactory.InstantiateExportedMesh("FX_Pitik_V2_VictimGlint", "VictimEyeGlint", transform, _glintMat).transform;
            _glintTr.localPosition = new Vector3(0f, -0.10f, 0.14f);
        }

        private void Update()
        {
            if (_mistTr != null) _mistTr.Rotate(10f * Time.deltaTime, 95f * Time.deltaTime, 6f * Time.deltaTime);
            if (_ringsTr != null) _ringsTr.Rotate(0f, 175f * Time.deltaTime, 0f);
            if (_glintTr != null)
            {
                float p = 0.88f + Mathf.Sin(Time.time * 6.5f) * 0.14f;
                _glintTr.localScale = new Vector3(p, p, p);
                if (Camera.main != null)
                {
                    Vector3 toCam = Camera.main.transform.position - _glintTr.position;
                    toCam.y = 0f;
                    if (toCam.sqrMagnitude > 0.001f) _glintTr.rotation = Quaternion.LookRotation(toCam.normalized, Vector3.up);
                }
            }
        }

        private void OnDestroy()
        {
            if (_mistMat != null) Destroy(_mistMat);
            if (_ringsMat != null) Destroy(_ringsMat);
            if (_glintMat != null) Destroy(_glintMat);
        }
    }

    /// <summary>Cleanly disposes dynamically allocated VFX materials when the parent construct is destroyed.</summary>
    public class NardaOwnedMatsCleanup : MonoBehaviour
    {
        private Material[] _mats;
        public void Init(Material[] mats) { _mats = mats; }
        private void OnDestroy()
        {
            if (_mats == null) return;
            for (int i = 0; i < _mats.Length; i++)
                if (_mats[i] != null) Destroy(_mats[i]);
        }
    }

    /// <summary>
    /// 1:1 Blender Option D Diagonally Sliced Ruled Pad-Paper Halves drifting cleanly apart on Scissors KO!
    /// </summary>
    public class NardaUltV3SlicedPaperRunner : MonoBehaviour
    {
        private static readonly int PropAlpha = Shader.PropertyToID("_Alpha");
        private Transform _topTr, _botTr;
        private Material _sheetMat, _goldMat;
        private float _age, _life = 0.58f, _baseScale = 1.35f;

        public void Init(float scale)
        {
            _baseScale = scale;
            _sheetMat = NardaVFXFactory.MakeV5DoodleFillMat(1, 0.98f, queueOffset: 2);
            _goldMat  = NardaVFXFactory.MakeV5DoodleOutlineMat(0.98f, 1.95f, queueOffset: 2);
            _topTr = NardaVFXFactory.InstantiateExportedMultiMatMesh("FX_Ult_V5_Doodle_PaperSlice_Top", "SliceTop", transform, new[] { _sheetMat, _goldMat }).transform;
            _botTr = NardaVFXFactory.InstantiateExportedMultiMatMesh("FX_Ult_V5_Doodle_PaperSlice_Bot", "SliceBot", transform, new[] { _sheetMat, _goldMat }).transform;
            _topTr.localScale = Vector3.one * _baseScale;
            _botTr.localScale = Vector3.one * _baseScale;
        }

        private void Update()
        {
            _age += Time.deltaTime;
            float t = Mathf.Clamp01(_age / _life);
            if (t >= 1f) { Destroy(gameObject); return; }
            float ease = 1f - Mathf.Pow(1f - t, 2.2f);
            float sc = _baseScale * Mathf.Lerp(1.0f, 0.72f, t);
            float a = 1f - Mathf.Pow(t, 1.5f);
            if (_topTr != null)
            {
                _topTr.localPosition = new Vector3(-0.18f * ease, 0.34f * ease, 0.08f * ease);
                _topTr.localRotation = Quaternion.Euler(22f * ease, -14f * ease, 26f * ease);
                _topTr.localScale = Vector3.one * sc;
            }
            if (_botTr != null)
            {
                _botTr.localPosition = new Vector3(0.18f * ease, -0.34f * ease, -0.06f * ease);
                _botTr.localRotation = Quaternion.Euler(-18f * ease, 16f * ease, -24f * ease);
                _botTr.localScale = Vector3.one * sc;
            }
            if (_sheetMat != null) _sheetMat.SetFloat(PropAlpha, a);
            if (_goldMat != null) _goldMat.SetFloat(PropAlpha, a);
        }

        private void OnDestroy()
        {
            if (_sheetMat != null) Destroy(_sheetMat);
            if (_goldMat != null) Destroy(_goldMat);
        }
    }

    /// <summary>
    /// 1:1 Blender V3 Round 1 Tie Clash Runner (Horizontal Shock-Lens + Ground Shock Ring + 10 Colliding Sparks — ZERO atom hoops!).
    /// </summary>
    public class NardaUltV3TieClashRunner : MonoBehaviour
    {
        private static readonly int PropAlpha = Shader.PropertyToID("_Alpha");
        private Transform _airRing, _gndRing;
        private Material _ringMat, _sparkMat;
        private readonly List<(Transform tr, Vector3 dir)> _sparks = new List<(Transform, Vector3)>(10);
        private float _age, _life = 0.48f;

        public void Init(Vector3 localFloorOff)
        {
            _ringMat = NardaVFXFactory.MakeHardLightPrismMat(NardaVFXFactory.ColPikoAmberGold, NardaVFXFactory.ColPikoIceCyan, 3.0f, 0.94f, 0.55f, 0.96f, 1.45f, 16, uncached: true);
            _airRing = NardaVFXFactory.InstantiateExportedMesh("FX_Ult_V3_RingThin", "TieAirLens", transform, _ringMat).transform;
            _airRing.localRotation = Quaternion.Euler(8f, 0f, 0f);
            _airRing.localScale = Vector3.one * 0.45f;

            _gndRing = NardaVFXFactory.InstantiateExportedMesh("FX_Ult_V3_RingThin", "TieGroundRing", transform, _ringMat).transform;
            _gndRing.localPosition = localFloorOff + Vector3.up * 0.04f;
            _gndRing.localScale = Vector3.one * 0.40f;

            _sparkMat = NardaVFXFactory.MakeHardLightPrismMat(NardaVFXFactory.ColPitikSolarHot, NardaVFXFactory.ColPikoAmberGold, 3.4f, 0.96f, 0.72f, 0.98f, 1.35f, 18, uncached: true);
            for (int i = 0; i < 10; i++)
            {
                float a = (i / 10f) * Mathf.PI * 2f + 0.2f;
                Vector3 d = new Vector3(Mathf.Cos(a) * 0.65f, Mathf.Sin(a + 0.8f) * 0.75f, Mathf.Sin(a) * 0.35f).normalized;
                var sp = NardaVFXFactory.InstantiateExportedMesh("FX_Ult_V3_CrystalShard", $"TieSpark_{i:00}", transform, _sparkMat);
                sp.transform.localRotation = Quaternion.LookRotation(d) * Quaternion.Euler(90f, 0f, 0f);
                sp.transform.localScale = Vector3.one * 0.65f;
                _sparks.Add((sp.transform, d));
            }
        }

        private void Update()
        {
            _age += Time.deltaTime;
            float t = Mathf.Clamp01(_age / _life);
            if (t >= 1f) { Destroy(gameObject); return; }
            float ease = 1f - Mathf.Pow(1f - t, 2.4f);
            float fade = 1f - Mathf.Pow(t, 1.5f);
            if (_airRing != null) _airRing.localScale = Vector3.one * Mathf.Lerp(0.45f, 3.10f, ease);
            if (_gndRing != null) _gndRing.localScale = Vector3.one * Mathf.Lerp(0.40f, 3.45f, ease);
            if (_ringMat != null) _ringMat.SetFloat(PropAlpha, fade * 0.94f);
            if (_sparkMat != null) _sparkMat.SetFloat(PropAlpha, fade * 0.96f);
            for (int i = 0; i < _sparks.Count; i++)
            {
                var s = _sparks[i];
                if (s.tr == null) continue;
                s.tr.localPosition = s.dir * (0.62f * ease);
                s.tr.localScale = Vector3.one * Mathf.Max(0.001f, 0.68f * (1f - t * t));
            }
        }

        private void OnDestroy()
        {
            if (_ringMat != null) Destroy(_ringMat);
            if (_sparkMat != null) Destroy(_sparkMat);
        }
    }

    /// <summary>
    /// 1:1 Blender V3 Solar-Mist + Curved Crescent Shear-Slash + 24 Crystalline Shards KO Finisher!
    /// </summary>
    public class NardaUltV3KOFinisherRunner : MonoBehaviour
    {
        private static readonly int PropAlpha = Shader.PropertyToID("_Alpha");
        private Transform _slashTr, _bloomTr, _gndShockTr, _mistJTr, _mistGTr;
        private Material _slashC, _slashG, _bloomMat, _gndMat, _mistJMat, _mistGMat, _shGMat, _shCMat;
        private readonly List<(Transform tr, Vector3 dir, float dist, Vector3 spin, float sc)> _shards = new List<(Transform, Vector3, float, Vector3, float)>(24);
        private float _age, _life = 0.92f;

        public void Init(Vector3 localFloorOff, int winningChoice)
        {
            // 1. Curved Twin Crescent Shear-Slash Arcs (Ice-Cyan + Solar-Gold!)
            Color cPrim = winningChoice == 0 ? NardaVFXFactory.ColPikoAmberGold : (winningChoice == 1 ? NardaVFXFactory.ColPikoJade : NardaVFXFactory.ColPikoIceCyan);
            _slashC = NardaVFXFactory.MakeV3StreakWaveMat(cPrim, new Color(0.04f, 0.62f, 0.96f, 1f), 4.6f, 0.98f, mode: 0, scrollSpeed: 3.6f, xrayBehindWalls: false, queueOffset: 20);
            _slashG = NardaVFXFactory.MakeV3StreakWaveMat(NardaVFXFactory.ColPitikSolarHot, NardaVFXFactory.ColPikoAmberGold, 4.2f, 0.96f, mode: 0, scrollSpeed: 3.2f, xrayBehindWalls: false, queueOffset: 19);
            _slashTr = NardaVFXFactory.InstantiateExportedMultiMatMesh("FX_Ult_V3_CrescentShearSlash", "CrescentSlash", transform, new[] { _slashC, _slashG }).transform;
            _slashTr.localScale = Vector3.one * 0.72f;

            // 2. Tight Solar Impact Core Bloom (leaves Voronoi glitch 100% readable!)
            _bloomMat = NardaVFXFactory.MakeSolarBloomMat(NardaVFXFactory.ColPitikSolarHot, cPrim, 3.2f, 0.94f, 3.4f, 6, uncached: true);
            _bloomTr = NardaVFXFactory.InstantiateExportedMesh("FX_Pitik_V2_FlashCore", "KOImpactBloom", transform, _bloomMat).transform;
            _bloomTr.localScale = Vector3.one * 0.16f;

            // 3. Expanding Ground Rift Shock Ring sweeping across the chalk court floor!
            _gndMat = NardaVFXFactory.MakeHardLightPrismMat(NardaVFXFactory.ColPikoIceCyan, NardaVFXFactory.ColPikoAmberGold, 3.1f, 0.96f, 0.55f, 0.96f, 1.45f, 14, uncached: true);
            _gndShockTr = NardaVFXFactory.InstantiateExportedMesh("FX_Ult_V3_RingThin", "KOGroundShock", transform, _gndMat).transform;
            _gndShockTr.localPosition = localFloorOff + Vector3.up * 0.045f;
            _gndShockTr.localScale = Vector3.one * 0.55f;

            // 4. Billowing Jade & Warm Amber-Gold Ethereal Mist Clouds!
            _mistJMat = NardaVFXFactory.MakeWispyMistMat(NardaVFXFactory.ColPikoMistDeep, NardaVFXFactory.ColPikoIceCyan, 1.65f, 0.92f, 0.42f, 3.0f, 0.90f, 0.36f, 0.74f, 3.1f, 0.95f, false, 0f, 10, uncached: true);
            _mistJTr = NardaVFXFactory.InstantiateExportedMesh("FX_Piko_V2_MistShell", "KOMistJade", transform, _mistJMat).transform;
            _mistJTr.localScale = Vector3.one * 0.78f;

            _mistGMat = NardaVFXFactory.MakeWispyMistMat(NardaVFXFactory.ColPikoJade, NardaVFXFactory.ColPikoAmberGold, 1.85f, 0.90f, 0.38f, 3.6f, 0.90f, 0.38f, 0.75f, 3.0f, 1.05f, false, 0f, 12, uncached: true);
            _mistGTr = NardaVFXFactory.InstantiateExportedMesh("FX_Piko_V2_MistShell", "KOMistGold", transform, _mistGMat).transform;
            _mistGTr.localScale = Vector3.one * 0.62f;

            // 5. 24 Tumbling Faceted Crystal Rift Shards bursting cleanly outward!
            _shGMat = NardaVFXFactory.MakeHardLightPrismMat(NardaVFXFactory.ColPikoAmberGold, NardaVFXFactory.ColPitikSolarHot, 3.0f, 0.96f, 0.62f, 0.96f, 1.45f, 18, uncached: true);
            _shCMat = NardaVFXFactory.MakeHardLightPrismMat(NardaVFXFactory.ColPikoIceCyan, Color.white, 3.0f, 0.96f, 0.62f, 0.96f, 1.45f, 18, uncached: true);
            for (int i = 0; i < 24; i++)
            {
                float phi = i * (Mathf.PI * 2f / 24f) * 5f + (i % 3) * 0.32f;
                float el = -0.25f + (i / 23f) * 0.85f;
                Vector3 d = new Vector3(Mathf.Cos(phi) * Mathf.Cos(el), Mathf.Sin(el), Mathf.Sin(phi) * Mathf.Cos(el)).normalized;
                var sh = NardaVFXFactory.InstantiateExportedMesh("FX_Ult_V3_CrystalShard", $"KOShard_{i:00}", transform, (i % 2 == 0) ? _shGMat : _shCMat);
                float sc = 0.85f + (i % 4) * 0.22f;
                sh.transform.localPosition = d * 0.14f;
                sh.transform.localRotation = Quaternion.Euler(i * 28f, i * 44f, phi * Mathf.Rad2Deg);
                _shards.Add((sh.transform, d, 0.82f + (i % 5) * 0.18f, new Vector3(280f + (i % 3) * 80f, 340f, 220f), sc));
            }
        }

        private void Update()
        {
            _age += Time.deltaTime;
            float t = Mathf.Clamp01(_age / _life);
            if (t >= 1f) { Destroy(gameObject); return; }

            float tSl = Mathf.Clamp01(_age / 0.42f);
            if (_slashTr != null)
            {
                float e = 1f - Mathf.Pow(1f - tSl, 2.5f);
                _slashTr.localScale = Vector3.one * Mathf.Lerp(0.72f, 1.52f, e);
                _slashTr.Rotate(0f, 140f * Time.deltaTime, 0f);
                float a = 1f - Mathf.Pow(tSl, 1.6f);
                if (_slashC != null) _slashC.SetFloat(PropAlpha, a);
                if (_slashG != null) _slashG.SetFloat(PropAlpha, a);
            }
            float tBl = Mathf.Clamp01(_age / 0.36f);
            if (_bloomTr != null)
            {
                _bloomTr.localScale = Vector3.one * (tBl < 0.3f ? Mathf.Lerp(0.16f, 0.26f, tBl / 0.3f) : Mathf.Lerp(0.26f, 0.08f, (tBl - 0.3f) / 0.7f));
                if (_bloomMat != null) _bloomMat.SetFloat(PropAlpha, (1f - Mathf.Pow(tBl, 1.5f)) * 0.94f);
            }
            float tGn = Mathf.Clamp01(_age / 0.62f);
            if (_gndShockTr != null)
            {
                float e = 1f - Mathf.Pow(1f - tGn, 2.4f);
                _gndShockTr.localScale = Vector3.one * Mathf.Lerp(0.55f, 4.40f, e);
                if (_gndMat != null) _gndMat.SetFloat(PropAlpha, (1f - Mathf.Pow(tGn, 1.4f)) * 0.96f);
            }
            float eM = 1f - Mathf.Pow(1f - t, 2.1f);
            float fM = 1f - Mathf.SmoothStep(0.30f, 1.0f, t);
            if (_mistJTr != null)
            {
                _mistJTr.localScale = Vector3.one * Mathf.Lerp(0.78f, 1.68f, eM);
                _mistJTr.Rotate(14f * Time.deltaTime, 130f * Time.deltaTime, 10f * Time.deltaTime);
                if (_mistJMat != null) _mistJMat.SetFloat(PropAlpha, fM * 0.92f);
            }
            if (_mistGTr != null)
            {
                _mistGTr.localScale = Vector3.one * Mathf.Lerp(0.62f, 1.32f, eM);
                _mistGTr.Rotate(-12f * Time.deltaTime, -160f * Time.deltaTime, 12f * Time.deltaTime);
                if (_mistGMat != null) _mistGMat.SetFloat(PropAlpha, fM * 0.88f);
            }
            float tSh = Mathf.Clamp01(_age / 0.72f);
            float eSh = 1f - Mathf.Pow(1f - tSh, 2.2f);
            float fSh = 1f - Mathf.Pow(tSh, 1.7f);
            if (_shGMat != null) _shGMat.SetFloat(PropAlpha, fSh * 0.96f);
            if (_shCMat != null) _shCMat.SetFloat(PropAlpha, fSh * 0.96f);
            for (int i = 0; i < _shards.Count; i++)
            {
                var s = _shards[i];
                if (s.tr == null) continue;
                s.tr.localPosition = s.dir * Mathf.Lerp(0.14f, s.dist, eSh);
                s.tr.Rotate(s.spin * Time.deltaTime);
                s.tr.localScale = Vector3.one * Mathf.Max(0.001f, s.sc * (1f - tSh * 0.65f));
            }
        }

        private void OnDestroy()
        {
            if (_slashC != null) Destroy(_slashC);
            if (_slashG != null) Destroy(_slashG);
            if (_bloomMat != null) Destroy(_bloomMat);
            if (_gndMat != null) Destroy(_gndMat);
            if (_mistJMat != null) Destroy(_mistJMat);
            if (_mistGMat != null) Destroy(_mistGMat);
            if (_shGMat != null) Destroy(_shGMat);
            if (_shCMat != null) Destroy(_shCMat);
        }
    }

    /// <summary>
    /// 1:1 Blender Option C ("Chalk Bubble Mist") Playful Street Wake Cluster spawned every 3.15m behind the advancing cloud wall:
    /// - Asymmetric hand-drawn Filipino Tisa street-chalk curlicues sketching onto the asphalt
    /// - Left (Mint-Jade) & Right (Honey-Gold) plump rolling wake cloud pillows (ZERO rigid posts/spikes!)
    /// - 4 buoyant stray iridescent soap bubbles drifting upward and popping softly away!
    /// </summary>
    public class NardaUltV5BubbleWakeRunner : MonoBehaviour
    {
        private static readonly int PropAlpha = Shader.PropertyToID("_Alpha");
        private Transform _doodleTr, _cloudLTr, _cloudRTr;
        private Material _doodleMat, _cloudLMat, _cloudRMat, _bubbleMat;
        private readonly List<(Transform tr, Vector3 startPos, float rad, float phase)> _strayBubbles = new List<(Transform, Vector3, float, float)>(4);
        private float _age, _life = 1.15f;
        private float _wScale = 1.0f;

        public void Init(float corridorWidth, int pairIdx)
        {
            _wScale = Mathf.Clamp(corridorWidth, 3.6f, 8.5f) / 5.60f;
            float sideOff = 2.52f * _wScale;

            // 1. Asymmetric hand-drawn Filipino Tisa street-chalk doodle curlicues hugging the asphalt
            _doodleMat = NardaVFXFactory.MakeChalkStrokeMat(
                NardaVFXFactory.ColPikoChalkCream,
                new Color(0.95f, 0.99f, 0.90f, 1f),
                strength: 1.75f, alpha: 0.92f, gritScale: 52f, dustScale: 16f, queueOffset: 4, uncached: true);
            var dGo = NardaVFXFactory.InstantiateExportedMesh("FX_Ult_V5_ChalkDoodleSwirls", "WakeChalkDoodles", transform, _doodleMat);
            _doodleTr = dGo.transform;
            // Alternate gentle horizontal mirror every wake beat so consecutive swirls feel playfully hand-sketched!
            float flipX = (pairIdx % 2 == 0) ? 1f : -1f;
            _doodleTr.localScale = new Vector3(0.01f * flipX * _wScale, 1f, 0.01f);

            // 2. Plump rolling Left (Mint-Jade) & Right (Sunlit Honey-Gold) cloud pillows (ZERO hard posts!)
            _cloudLMat = NardaVFXFactory.MakeV5FluffyCloudMat(isWindow: false, alpha: 0.86f, strength: 1.08f, gradBias: -0.38f, xrayBehindWalls: false, queueOffset: 3);
            _cloudRMat = NardaVFXFactory.MakeV5FluffyCloudMat(isWindow: false, alpha: 0.86f, strength: 1.08f, gradBias: +0.38f, xrayBehindWalls: false, queueOffset: 3);

            var cL = NardaVFXFactory.InstantiateExportedMesh("FX_Ult_V5_WakeCloudCluster", "WakeCloud_L", transform, _cloudLMat);
            _cloudLTr = cL.transform;
            _cloudLTr.localPosition = new Vector3(-sideOff, 0f, -0.35f);
            _cloudLTr.localScale = Vector3.one * 0.01f;

            var cR = NardaVFXFactory.InstantiateExportedMesh("FX_Ult_V5_WakeCloudCluster", "WakeCloud_R", transform, _cloudRMat);
            _cloudRTr = cR.transform;
            _cloudRTr.localPosition = new Vector3(+sideOff, 0f, -0.35f);
            _cloudRTr.localScale = Vector3.one * 0.01f;

            // 3. Four playful stray iridescent soap bubbles floating up from the wake clouds!
            _bubbleMat = NardaVFXFactory.MakeV5SoapBubbleMat(alpha: 0.94f, strength: 1.95f, xrayBehindWalls: false, queueOffset: 6);
            for (int side = -1; side <= 1; side += 2)
            {
                for (int bi = 0; bi < 2; bi++)
                {
                    float rad = (bi == 0) ? 0.22f : 0.13f;
                    var bGo = NardaVFXFactory.InstantiateExportedMesh("FX_Ult_V5_SoapBubble", $"WakeBubble_{(side < 0 ? "L" : "R")}_{bi}", transform, _bubbleMat);
                    Vector3 sp = new Vector3(side * (2.42f - bi * 0.32f) * _wScale, 0.35f + bi * 0.22f, -0.30f + bi * 0.22f);
                    bGo.transform.localPosition = sp;
                    bGo.transform.localScale = Vector3.one * 0.001f;
                    _strayBubbles.Add((bGo.transform, sp, rad, pairIdx * 1.9f + side * 0.8f + bi * 2.1f));
                }
            }
        }

        private void Update()
        {
            _age += Time.deltaTime;
            float t = Mathf.Clamp01(_age / _life);
            if (t >= 1f) { Destroy(gameObject); return; }

            // Bouncy Pixar pop-in (0..0.18) -> lush float hold (0.18..0.62) -> gentle mist dissolve (0.62..1.0)
            float pop = (t < 0.18f) ? (1f - Mathf.Pow(1f - (t / 0.18f), 3f)) : 1f;
            float overshoot = (t < 0.24f) ? (1f + Mathf.Sin((t / 0.24f) * Mathf.PI) * 0.10f) : 1f;
            float fade = (t < 0.60f) ? 1f : (1f - Mathf.Pow((t - 0.60f) / 0.40f, 1.35f));

            if (_doodleTr != null)
            {
                float sgn = Mathf.Sign(_doodleTr.localScale.x);
                if (sgn == 0f) sgn = 1f;
                float ds = Mathf.Lerp(0.18f, 1.02f, pop) * _wScale;
                _doodleTr.localScale = new Vector3(sgn * ds, 1f, Mathf.Lerp(0.18f, 1.02f, pop));
            }

            float cloudScale = Mathf.Lerp(0.15f, 1.24f, t * 0.55f + pop * 0.45f) * overshoot * Mathf.Lerp(1f, 0.65f, 1f - fade);
            if (_cloudLTr != null)
            {
                _cloudLTr.localScale = Vector3.one * cloudScale;
                _cloudLTr.localRotation = Quaternion.Euler(0f, -120f * t, 0f);
            }
            if (_cloudRTr != null)
            {
                _cloudRTr.localScale = Vector3.one * cloudScale;
                _cloudRTr.localRotation = Quaternion.Euler(0f, +120f * t, 0f);
            }

            for (int i = 0; i < _strayBubbles.Count; i++)
            {
                var b = _strayBubbles[i];
                if (b.tr == null) continue;
                float rise = 1.55f * Mathf.Pow(t, 0.85f);
                float swayX = Mathf.Sin(_age * 5.2f + b.phase) * 0.14f;
                float swayZ = Mathf.Cos(_age * 4.4f + b.phase) * 0.10f;
                b.tr.localPosition = b.startPos + new Vector3(swayX, rise, swayZ);
                float sq = 1f + 0.08f * Mathf.Sin(_age * 9.0f + b.phase);
                float br = b.rad * pop * Mathf.Lerp(1.0f, 1.15f, t) * fade;
                b.tr.localScale = new Vector3(br * sq, br * (2f - sq), br * (1f + 0.05f * Mathf.Cos(_age * 9.0f + b.phase)));
            }

            if (_doodleMat != null) _doodleMat.SetFloat(PropAlpha, 0.92f * fade);
            if (_cloudLMat != null) _cloudLMat.SetFloat(PropAlpha, 0.86f * fade);
            if (_cloudRMat != null) _cloudRMat.SetFloat(PropAlpha, 0.86f * fade);
            if (_bubbleMat != null) _bubbleMat.SetFloat(PropAlpha, 0.94f * fade);
        }

        private void OnDestroy()
        {
            if (_doodleMat != null) Destroy(_doodleMat);
            if (_cloudLMat != null) Destroy(_cloudLMat);
            if (_cloudRMat != null) Destroy(_cloudRMat);
            if (_bubbleMat != null) Destroy(_bubbleMat);
        }
    }

    /// <summary>
    /// 4-Layer 1:1 Blender Option C ("Chalk Bubble Mist") Playful Pixar x Overwatch 3D Volumetric Iso Rift Wall Runner:
    /// 1. 44-Billow Fluffy Sunlit Mint-to-Gold Cloud Archway + Airy See-Through Center Mist Window (+ translucent wall-pierce X-ray echo!)
    /// 2. 34 Buoyant Iridescent Pixar Soap Bubbles dancing around the cloud arch with organic squash-stretch wobble
    /// 3. Sequential Hand-Drawn Filipino Tisa Street-Chalk Curlicues + Rolling Mint/Gold Wake Cloud Pillows + Rising Stray Bubbles every 3.15m
    /// 4. Live Warm Mint-Gold Point Light illuminating barangay streets & buildings in real time!
    /// (Preserves exact class name NardaUltV3IsoWaveRunner + Init/BeginFadeOut signature for zero changes in NardaSkillController!)
    /// </summary>
    public class NardaUltV3IsoWaveRunner : MonoBehaviour
    {
        private static readonly int PropAlpha = Shader.PropertyToID("_Alpha");

        // Exact 34 Blender BUBBLE_SPECS mapped from Blender (bx, by, bz, br) -> Unity (-bx, bz, -by, br)!
        private static readonly Vector4[] BubbleSpecsUnity =
        {
            // Hero big glistening Pixar soap bubbles framing the arch flanks & upper curve!
            new Vector4(+2.62f, 2.28f, +0.18f, 0.36f), new Vector4(-2.58f, 2.36f, +0.14f, 0.34f),
            new Vector4(+2.12f, 1.38f, +0.35f, 0.28f), new Vector4(-2.18f, 1.48f, +0.32f, 0.30f),
            new Vector4(+1.25f, 2.68f, +0.62f, 0.26f), new Vector4(-1.18f, 2.74f, +0.58f, 0.25f),
            new Vector4(-0.08f, 2.86f, +0.78f, 0.28f), new Vector4(+2.88f, 1.05f, -0.28f, 0.24f), new Vector4(-2.86f, 1.12f, -0.22f, 0.25f),
            // Medium lively bubbles drifting across the translucent misty window & flanks
            new Vector4(+1.68f, 1.92f, +0.54f, 0.20f), new Vector4(-1.62f, 1.88f, +0.50f, 0.22f),
            new Vector4(+0.78f, 2.32f, +0.72f, 0.19f), new Vector4(-0.74f, 2.28f, +0.70f, 0.18f),
            new Vector4(+1.95f, 0.72f, +0.38f, 0.21f), new Vector4(-1.92f, 0.78f, +0.36f, 0.20f),
            new Vector4(+1.12f, 1.18f, +0.66f, 0.16f), new Vector4(-1.18f, 1.24f, +0.62f, 0.17f),
            new Vector4(+0.42f, 1.82f, +0.82f, 0.15f), new Vector4(-0.48f, 1.72f, +0.80f, 0.14f),
            new Vector4(+2.45f, 1.75f, -0.05f, 0.18f), new Vector4(-2.48f, 1.82f, -0.02f, 0.19f),
            // Playful small drifting bubble clusters rising off the crown & street edges!
            new Vector4(+2.95f, 2.62f, -0.12f, 0.13f), new Vector4(-2.92f, 2.58f, -0.08f, 0.12f),
            new Vector4(+1.82f, 2.78f, +0.48f, 0.13f), new Vector4(-1.86f, 2.82f, +0.44f, 0.14f),
            new Vector4(+0.52f, 2.95f, +0.76f, 0.11f), new Vector4(-0.58f, 2.92f, +0.74f, 0.12f),
            new Vector4(+2.35f, 0.45f, +0.25f, 0.14f), new Vector4(-2.32f, 0.48f, +0.22f, 0.13f),
            new Vector4(+1.42f, 0.56f, +0.58f, 0.11f), new Vector4(-1.48f, 0.62f, +0.55f, 0.12f),
            new Vector4(+0.85f, 0.78f, +0.70f, 0.10f), new Vector4(-0.88f, 0.84f, +0.68f, 0.10f),
            new Vector4(-0.02f, 2.38f, +0.85f, 0.13f),
        };

        private float _corridorWidth = 5.6f;
        private float _age;
        private float _distSinceWake;
        private Vector3 _lastPos;
        private bool _fading;
        private float _fadeAge, _fadeDur = 0.36f;
        private int _wakePairIdx;

        private Transform _wallTr, _wallXrayTr;
        private Material _cloudMat, _windowMat, _xrayCloudMat, _bubbleMat;
        private Light _wallLight;
        private readonly List<(Transform tr, Vector3 basePos, float rad, int idx)> _bubbles = new List<(Transform, Vector3, float, int)>(34);

        public void Init(float corridorWidth)
        {
            _corridorWidth = Mathf.Clamp(corridorWidth, 3.6f, 8.5f);
            float wScale = _corridorWidth / 5.60f;
            _lastPos = transform.position;
            _distSinceWake = 2.0f; // Trigger first playful chalk doodle + cloud wake right behind launch!

            // Layer 1A: Primary 2-Slot Option C Fluffy Sunlit Cloud Archway (Slot 0) + Airy Mist Window (Slot 1)
            _cloudMat  = NardaVFXFactory.MakeV5FluffyCloudMat(isWindow: false, alpha: 0.88f, strength: 1.08f, gradBias: 0.0f, xrayBehindWalls: false, queueOffset: 6);
            _windowMat = NardaVFXFactory.MakeV5FluffyCloudMat(isWindow: true,  alpha: 0.82f, strength: 1.15f, gradBias: 0.0f, xrayBehindWalls: false, queueOffset: 4);

            var wallGo = NardaVFXFactory.InstantiateExportedMultiMatMesh(
                "FX_Ult_V5_ChalkBubbleWall", "ChalkBubbleWall_3D", transform, new[] { _cloudMat, _windowMat });
            _wallTr = wallGo.transform;
            _wallTr.localScale = new Vector3(wScale * 0.20f, 0.18f, 0.22f);

            // Layer 1B: Soft Translucent Wall-Pierce X-Ray Echo so player tracks the cloud archway smoothly through barangay walls!
            _xrayCloudMat = NardaVFXFactory.MakeV5FluffyCloudMat(isWindow: false, alpha: 0.24f, strength: 1.05f, gradBias: 0.0f, xrayBehindWalls: true, queueOffset: 2);
            var xrayGo = NardaVFXFactory.InstantiateExportedMesh("FX_Ult_V5_ChalkBubbleWall", "ChalkBubbleWall_Xray", transform, _xrayCloudMat);
            _wallXrayTr = xrayGo.transform;
            _wallXrayTr.localScale = _wallTr.localScale;

            // Layer 2: 34 Floating Iridescent Pixar Soap Bubbles dancing buoyantly across the archway & airy center!
            _bubbleMat = NardaVFXFactory.MakeV5SoapBubbleMat(alpha: 0.96f, strength: 1.95f, xrayBehindWalls: false, queueOffset: 10);
            for (int i = 0; i < BubbleSpecsUnity.Length; i++)
            {
                Vector4 sp = BubbleSpecsUnity[i];
                Vector3 bp = new Vector3(sp.x * wScale, sp.y, sp.z);
                float br = sp.w;
                var bGo = NardaVFXFactory.InstantiateExportedMesh("FX_Ult_V5_SoapBubble", $"ChalkBubble_{i:00}", transform, _bubbleMat);
                bGo.transform.localPosition = bp;
                bGo.transform.localScale = Vector3.one * (br * 0.15f);
                _bubbles.Add((bGo.transform, bp, br, i));
            }

            // Layer 4: Live Dynamic Warm Mint-Gold Point Light illuminating barangay streets & buildings!
            var lGo = new GameObject("LGT_Ult_V5_BubbleWallGlow");
            lGo.transform.SetParent(transform, false);
            lGo.transform.localPosition = new Vector3(0f, 1.25f, 0.35f);
            _wallLight = lGo.AddComponent<Light>();
            _wallLight.type = LightType.Point;
            _wallLight.color = new Color(0.68f, 0.98f, 0.91f, 1f);
            _wallLight.range = 11.5f;
            _wallLight.intensity = 14.0f;
        }

        public void BeginFadeOut(float dur = 0.36f)
        {
            if (_fading) return;
            _fading = true;
            _fadeAge = 0f;
            _fadeDur = Mathf.Max(0.08f, dur);
        }

        private void SpawnPlayfulChalkBubbleWake(Vector3 centerPos)
        {
            _wakePairIdx++;
            var wGo = new GameObject($"FX_Ult_V5_BubbleWake_{_wakePairIdx:00}");
            wGo.transform.position = centerPos;
            wGo.transform.rotation = transform.rotation;
            wGo.AddComponent<NardaUltV5BubbleWakeRunner>().Init(_corridorWidth, _wakePairIdx);
        }

        private void Update()
        {
            _age += Time.deltaTime;
            float birthT = Mathf.Clamp01(_age / 0.18f);
            // Playful Pixar bouncy squash-stretch pop: 0.18 -> 1.06 -> 1.00!
            float birth = 1f - Mathf.Pow(1f - birthT, 3f);
            float bounce = (_age < 0.28f) ? (1f + Mathf.Sin((_age / 0.28f) * Mathf.PI) * 0.06f) : 1f;
            float wScale = _corridorWidth / 5.60f;

            // Layer 3: Sequential Playful Street-Chalk Curlicues + Rolling Cloud Pillows + Stray Bubbles every 3.15m!
            if (!_fading)
            {
                Vector3 curPos = transform.position;
                float step = Vector3.Distance(curPos, _lastPos);
                _lastPos = curPos;
                _distSinceWake += step;
                if (_distSinceWake >= 3.15f)
                {
                    _distSinceWake = 0f;
                    SpawnPlayfulChalkBubbleWake(curPos - transform.forward * 0.35f);
                }
            }

            float fadeAlpha = 1f;
            if (_fading)
            {
                _fadeAge += Time.deltaTime;
                float ft = Mathf.Clamp01(_fadeAge / _fadeDur);
                if (ft >= 1f) { Destroy(gameObject); return; }
                fadeAlpha = 1f - Mathf.Pow(ft, 1.35f);
            }

            // Gentle playful breathing puff pulse on the 44-billow cloud archway
            float pulseX = 1f + Mathf.Sin(_age * 6.5f) * 0.022f;
            float pulseY = 1f + Mathf.Cos(_age * 6.5f) * 0.024f;
            float sx = wScale * Mathf.Lerp(0.24f, 1.00f, birth) * bounce * pulseX;
            float sy = Mathf.Lerp(0.20f, 1.00f, birth) * bounce * pulseY * (_fading ? Mathf.Lerp(1.0f, 0.72f, 1f - fadeAlpha) : 1f);
            float sz = Mathf.Lerp(0.26f, 1.00f, birth) * bounce;
            Vector3 wallScl = new Vector3(sx, sy, sz);
            if (_wallTr != null) _wallTr.localScale = wallScl;
            if (_wallXrayTr != null) _wallXrayTr.localScale = wallScl;

            if (_cloudMat != null)     _cloudMat.SetFloat(PropAlpha, 0.88f * fadeAlpha);
            if (_windowMat != null)    _windowMat.SetFloat(PropAlpha, 0.82f * fadeAlpha);
            if (_xrayCloudMat != null) _xrayCloudMat.SetFloat(PropAlpha, 0.24f * fadeAlpha);
            if (_bubbleMat != null)    _bubbleMat.SetFloat(PropAlpha, 0.96f * fadeAlpha);
            if (_wallLight != null)    _wallLight.intensity = 14.0f * birth * fadeAlpha;

            // Layer 2: Animate all 34 buoyant Pixar soap bubbles with gentle drift & organic soap-bubble squash-stretch wobble!
            for (int i = 0; i < _bubbles.Count; i++)
            {
                var b = _bubbles[i];
                if (b.tr == null) continue;
                float phase = b.idx * 1.1f;
                float wobX = 0.11f * Mathf.Sin(_age * 3.8f + phase);
                float wobY = 0.14f * Mathf.Sin(_age * 2.9f + b.idx * 0.7f) + 0.06f * Mathf.Min(_age, 1.5f);
                float wobZ = 0.09f * Mathf.Cos(_age * 3.4f + b.idx * 0.9f);
                b.tr.localPosition = b.basePos + new Vector3(wobX, wobY, wobZ);

                float sq = 1.0f + 0.08f * Mathf.Sin(_age * 7.8f + b.idx * 1.7f);
                float rCur = b.rad * birth * bounce * fadeAlpha;
                b.tr.localScale = new Vector3(
                    rCur * sq,
                    rCur * (1.0f + 0.05f * Mathf.Cos(_age * 7.8f + b.idx)),
                    rCur * (2.0f - sq));
            }
        }

        private void OnDestroy()
        {
            if (_cloudMat != null) Destroy(_cloudMat);
            if (_windowMat != null) Destroy(_windowMat);
            if (_xrayCloudMat != null) Destroy(_xrayCloudMat);
            if (_bubbleMat != null) Destroy(_bubbleMat);
        }
    }

    /// <summary>
    /// 1:1 Blender Option A ("Sunset Chalk Cloud Amphitheater") 32 Buoyant Iridescent Pixar Soap Bubbles Runner
    /// + clean disposal of all dynamically allocated Domain materials when the duel finishes!
    /// </summary>
    public class NardaUltV5DomainBubblesRunner : MonoBehaviour
    {
        // Exact 32 Blender BUBBLE_RING_SPECS (angleDeg, ringRadius, baseY, bubbleRadius)
        private static readonly Vector4[] BubbleRingSpecs =
        {
            new Vector4( 18f, 4.15f, 1.35f, 0.42f), new Vector4( 48f, 4.65f, 2.25f, 0.30f), new Vector4( 78f, 4.25f, 1.15f, 0.22f),
            new Vector4(112f, 4.60f, 2.35f, 0.36f), new Vector4(144f, 4.10f, 1.28f, 0.46f), new Vector4(176f, 4.55f, 2.30f, 0.32f),
            new Vector4(206f, 4.18f, 1.52f, 0.36f), new Vector4(234f, 4.70f, 2.32f, 0.28f), new Vector4(262f, 4.22f, 1.18f, 0.24f),
            new Vector4(290f, 4.68f, 2.40f, 0.36f), new Vector4(322f, 4.12f, 1.38f, 0.48f), new Vector4(350f, 4.62f, 2.22f, 0.32f),
            new Vector4(  8f, 5.25f, 2.65f, 0.20f), new Vector4( 34f, 4.55f, 2.55f, 0.18f), new Vector4( 62f, 5.15f, 2.20f, 0.22f),
            new Vector4( 96f, 4.60f, 2.05f, 0.16f), new Vector4(128f, 5.30f, 2.75f, 0.22f), new Vector4(160f, 4.75f, 2.60f, 0.19f),
            new Vector4(190f, 5.20f, 2.25f, 0.23f), new Vector4(220f, 4.65f, 2.62f, 0.18f), new Vector4(250f, 5.15f, 2.22f, 0.21f),
            new Vector4(278f, 4.60f, 2.68f, 0.17f), new Vector4(308f, 5.28f, 2.70f, 0.22f), new Vector4(336f, 4.65f, 2.28f, 0.19f),
            new Vector4( 26f, 5.85f, 3.10f, 0.14f), new Vector4( 88f, 5.75f, 2.95f, 0.13f), new Vector4(148f, 5.90f, 3.15f, 0.15f),
            new Vector4(208f, 5.70f, 3.05f, 0.13f), new Vector4(268f, 5.85f, 3.12f, 0.14f), new Vector4(318f, 5.95f, 3.20f, 0.15f),
            new Vector4(185f, 5.25f, 2.95f, 0.16f), new Vector4(345f, 5.30f, 2.88f, 0.15f),
        };

        private Material _bubbleMat;
        private Material[] _ownedDomainMats;
        private float _age;
        private readonly List<(Transform tr, Vector3 basePos, Vector3 radDir, float rad, int idx)> _bubbles = new List<(Transform, Vector3, Vector3, float, int)>(32);

        public void Init(Material[] domainMatsToCleanup)
        {
            _ownedDomainMats = domainMatsToCleanup;
            _bubbleMat = NardaVFXFactory.MakeV5SoapBubbleMat(alpha: 0.96f, strength: 2.15f, xrayBehindWalls: false, queueOffset: 10);

            for (int i = 0; i < BubbleRingSpecs.Length; i++)
            {
                Vector4 sp = BubbleRingSpecs[i];
                float a = sp.x * Mathf.Deg2Rad;
                // Map Blender (cos(a)*r, sin(a)*r, bz) -> Unity (-cos(a)*r, bz, -sin(a)*r)
                float bx = -Mathf.Cos(a) * sp.y;
                float bz = -Mathf.Sin(a) * sp.y;
                Vector3 bp = new Vector3(bx, sp.z, bz);
                Vector3 rdir = new Vector3(-Mathf.Cos(a), 0f, -Mathf.Sin(a));
                var bGo = NardaVFXFactory.InstantiateExportedMesh("FX_Ult_V5_SoapBubble", $"DomainBubble_{i:00}", transform, _bubbleMat);
                bGo.transform.localPosition = bp;
                bGo.transform.localScale = Vector3.one * 0.001f;
                _bubbles.Add((bGo.transform, bp, rdir, sp.w, i));
            }
        }

        private void Update()
        {
            _age += Time.deltaTime;
            float birth = 1f - Mathf.Pow(1f - Mathf.Clamp01(_age / 0.42f), 3f);
            float t = _age;
            for (int i = 0; i < _bubbles.Count; i++)
            {
                var b = _bubbles[i];
                if (b.tr == null) continue;
                float wobY = 0.22f * Mathf.Sin(t * 1.45f + b.idx * 0.9f);
                float wobR = 0.10f * Mathf.Cos(t * 1.15f + b.idx * 1.3f);
                b.tr.localPosition = b.basePos + b.radDir * wobR + new Vector3(0f, wobY, 0f);

                float sq = 1.0f + 0.06f * Mathf.Sin(t * 3.1f + b.idx * 1.7f);
                float r = b.rad * birth;
                b.tr.localScale = new Vector3(r * sq, r * (1.0f + 0.04f * Mathf.Cos(t * 3.1f + b.idx)), r * (2.0f - sq));
            }
        }

        private void OnDestroy()
        {
            if (_bubbleMat != null) Destroy(_bubbleMat);
            if (_ownedDomainMats != null)
            {
                for (int i = 0; i < _ownedDomainMats.Length; i++)
                    if (_ownedDomainMats[i] != null) Destroy(_ownedDomainMats[i]);
            }
        }
    }

    /// <summary>
    /// 1:1 Blender V3 Rising Golden Prism Motes spiraling upward around the Duel Winner!
    /// </summary>
    public class NardaUltV3WinMotesRunner : MonoBehaviour
    {
        private readonly List<(Transform tr, float ang, float rad, float baseY, float spd)> _motes = new List<(Transform, float, float, float, float)>(14);
        private Material _mat;

        public void Init()
        {
            _mat = NardaVFXFactory.MakeHardLightPrismMat(NardaVFXFactory.ColPikoAmberGold, NardaVFXFactory.ColPitikSolarHot, 3.0f, 0.94f, 0.65f, 0.96f, 1.4f, 16, uncached: true);
            for (int i = 0; i < 14; i++)
            {
                float a = (i / 14f) * Mathf.PI * 2f;
                float r = 0.24f + (i % 3) * 0.12f;
                float y0 = -0.60f + (i % 4) * 0.18f;
                var sh = NardaVFXFactory.InstantiateExportedMesh("FX_Ult_V3_CrystalShard", $"WinMote_{i:00}", transform, _mat);
                sh.transform.localScale = Vector3.one * 0.52f;
                _motes.Add((sh.transform, a, r, y0, 0.35f + (i % 3) * 0.12f));
            }
        }

        private void Update()
        {
            float t = Time.time;
            for (int i = 0; i < _motes.Count; i++)
            {
                var m = _motes[i];
                if (m.tr == null) continue;
                float y = m.baseY + Mathf.Repeat(t * m.spd + i * 0.19f, 0.95f);
                float a = m.ang + t * 1.45f;
                m.tr.localPosition = new Vector3(Mathf.Cos(a) * m.rad, y, Mathf.Sin(a) * m.rad);
                m.tr.Rotate(180f * Time.deltaTime, 260f * Time.deltaTime, 120f * Time.deltaTime);
            }
        }

        private void OnDestroy()
        {
            if (_mat != null) Destroy(_mat);
        }
    }

    public static class NardaAudioSynth
    {
        private static AudioClip _clipClack, _clipBlink, _clipFlick, _clipFlashPop, _clipWave, _clipBeat, _clipTie, _clipKO;

        private static AudioClip MakeClip(string name, float dur, System.Func<float, float> fn)
        {
            int sr = 22050;
            int n = Mathf.Max(64, Mathf.RoundToInt(sr * dur));
            float[] data = new float[n];
            for (int i = 0; i < n; i++) data[i] = Mathf.Clamp(fn(i / (float)sr), -0.95f, 0.95f);
            var c = AudioClip.Create(name, n, 1, sr, false);
            c.SetData(data, 0);
            return c;
        }

        public static void PlayStoneClack(AudioSource src)
        {
            if (src == null) return;
            if (_clipClack == null) _clipClack = MakeClip("NardaClack", 0.14f, t => Mathf.Sin(t * 2f * Mathf.PI * (620f - t * 1800f)) * Mathf.Exp(-t * 28f) * 0.65f);
            src.PlayOneShot(_clipClack, 0.72f);
        }

        public static void PlayBlinkWarp(AudioSource src)
        {
            if (src == null) return;
            if (_clipBlink == null) _clipBlink = MakeClip("NardaBlink", 0.34f, t => (Mathf.Sin(t * 2f * Mathf.PI * (280f + t * 1950f)) * 0.5f + Mathf.Sin(t * 2f * Mathf.PI * 980f) * 0.3f) * Mathf.Exp(-t * 7.5f));
            src.PlayOneShot(_clipBlink, 0.78f);
        }

        public static void PlayPitikSnap(AudioSource src)
        {
            if (src == null) return;
            if (_clipFlick == null) _clipFlick = MakeClip("NardaPitik", 0.18f, t => (Mathf.Sin(t * 2f * Mathf.PI * (1450f - t * 4200f)) * Mathf.Exp(-t * 36f) + Mathf.Sin(t * 2f * Mathf.PI * 520f) * Mathf.Exp(-t * 14f) * 0.4f) * 0.75f);
            src.PlayOneShot(_clipFlick, 0.80f);
        }

        public static void PlayFlashPop(AudioSource src)
        {
            if (src == null) return;
            if (_clipFlashPop == null) _clipFlashPop = MakeClip("NardaFlashPop", 0.42f, t => (Mathf.Sin(t * 2f * Mathf.PI * (1850f * Mathf.Exp(-t * 4f))) * 0.55f + Mathf.Sin(t * 2f * Mathf.PI * 240f) * Mathf.Exp(-t * 10f) * 0.55f) * Mathf.Exp(-t * 6.5f));
            src.PlayOneShot(_clipFlashPop, 0.85f);
        }

        public static void PlayCalloutWave(AudioSource src)
        {
            if (src == null) return;
            if (_clipWave == null) _clipWave = MakeClip("NardaWave", 0.45f, t => (Mathf.Sin(t * 2f * Mathf.PI * (190f + t * 620f)) * 0.5f + Mathf.Sin(t * 2f * Mathf.PI * 440f) * 0.3f) * Mathf.Exp(-t * 4.8f));
            src.PlayOneShot(_clipWave, 0.82f);
        }

        public static void PlayDuelBeat(AudioSource src, float pitch = 1f)
        {
            if (src == null) return;
            if (_clipBeat == null) _clipBeat = MakeClip("NardaBeat", 0.16f, t => Mathf.Sin(t * 2f * Mathf.PI * (340f - t * 600f)) * Mathf.Exp(-t * 18f) * 0.75f);
            src.pitch = pitch;
            src.PlayOneShot(_clipBeat, 0.75f);
            src.pitch = 1f;
        }

        public static void PlayTieClink(AudioSource src)
        {
            if (src == null) return;
            if (_clipTie == null) _clipTie = MakeClip("NardaTie", 0.28f, t => (Mathf.Sin(t * 2f * Mathf.PI * 1120f) + 0.6f * Mathf.Sin(t * 2f * Mathf.PI * 1680f)) * Mathf.Exp(-t * 11f) * 0.48f);
            src.PlayOneShot(_clipTie, 0.78f);
        }

        public static void PlayDuelKO(AudioSource src)
        {
            if (src == null) return;
            if (_clipKO == null) _clipKO = MakeClip("NardaKO", 0.48f, t => (Mathf.Sin(t * 2f * Mathf.PI * (140f * Mathf.Exp(-t * 5f))) * 0.75f + Mathf.Sin(t * 2f * Mathf.PI * 820f) * Mathf.Exp(-t * 14f) * 0.45f) * Mathf.Exp(-t * 5.2f));
            src.PlayOneShot(_clipKO, 0.90f);
        }
    }

    /// <summary>
    /// Narda Piko "TAYA!" Through-Wall Enemy Reveal Silhouette (warm coral-marigold Fresnel + pulsing chalk ground ring).
    /// </summary>
    public class NardaTayaRevealHandle : MonoBehaviour
    {
        private BlendTargetBot _bot;
        private GameObject _root;
        private Material _silMat;
        private float _elapsed;
        private float _duration;

        public void Initialize(BlendTargetBot bot, float duration)
        {
            _bot = bot;
            _duration = Mathf.Max(0.4f, duration);
            _elapsed = 0f;
            _root = new GameObject("Narda_TayaReveal_Root");
            _root.transform.SetParent(bot.transform, false);

            _silMat = KardingVFXFactory.CreateWallRevealMat(
                NardaVFXFactory.ColPikoTayaCoral,
                NardaVFXFactory.ColPikoTayaMarigold,
                2.65f, 0.90f, 0f, scanlineAmt: 0.0f);

            var srcSmrs = _bot.GetComponentsInChildren<SkinnedMeshRenderer>(false);
            foreach (var src in srcSmrs)
            {
                if (src == null || src.sharedMesh == null) continue;
                if (src.transform.IsChildOf(_root.transform)) continue;
                if (src.name.Contains("LOD1") || src.name.Contains("LOD2")) continue;

                var cloneGo = new GameObject("TayaSil_" + src.name);
                cloneGo.transform.SetParent(_root.transform, false);
                var smr = cloneGo.AddComponent<SkinnedMeshRenderer>();
                smr.sharedMesh = src.sharedMesh;
                smr.bones = src.bones;
                smr.rootBone = src.rootBone;
                smr.updateWhenOffscreen = true;
                smr.shadowCastingMode = ShadowCastingMode.Off;
                smr.receiveShadows = false;
                var mats = new Material[src.sharedMaterials.Length];
                for (int i = 0; i < mats.Length; i++) mats[i] = _silMat;
                smr.sharedMaterials = mats;
            }
        }

        public void Refresh(float duration)
        {
            _duration = Mathf.Max(0.4f, duration);
            _elapsed = 0f;
        }

        private void Update()
        {
            if (_bot == null || !_bot.IsAlive)
            {
                Destroy(this);
                return;
            }
            _elapsed += Time.deltaTime;
            if (_elapsed >= _duration)
            {
                Destroy(this);
                return;
            }
            float fadeIn = Mathf.Clamp01(_elapsed / 0.10f);
            float fadeOut = 1f - Mathf.Clamp01((_elapsed - (_duration - 0.35f)) / 0.35f);
            float pulse = 0.85f + 0.15f * Mathf.Sin(_elapsed * 12f);
            if (_silMat != null)
                _silMat.SetFloat("_Alpha", fadeIn * fadeOut * 0.88f * pulse);
        }

        private void OnDestroy()
        {
            if (_root != null) Destroy(_root);
            if (_silMat != null) Destroy(_silMat);
        }
    }
}
