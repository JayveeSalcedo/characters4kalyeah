Shader "BRANCH/Env/StylizedLit"
{
    Properties
    {
        [MainTexture] _BaseMap("Base Albedo Map", 2D) = "white" {}
        [MainColor]   _BaseColor("Base Color", Color) = (1, 1, 1, 1)

        [Header(ORM Packed Map R AO G Roughness B Metallic)]
        [Toggle(_ORMMAP)] _UseOrmMap("Enable ORM Map", Float) = 0.0
        _ORMMap("ORM Map Linear", 2D) = "white" {}
        _Smoothness("Fallback Smoothness", Range(0, 1)) = 0.14
        _Metallic("Fallback Metallic", Range(0, 1)) = 0.0
        _SpecIntensity("Direct Sun Specular Strength", Range(0, 1.5)) = 0.14
        _EnvSpecIntensity("Cubemap Specular Strength", Range(0, 1.5)) = 0.16
        _DielectricMinRoughness("Dielectric Min Roughness Floor", Range(0.08, 0.96)) = 0.84

        [Header(V7 Soft Broad Valorant Normal Map and Gentle Far Fade)]
        [Toggle(_NORMALMAP)] _UseNormalMap("Enable Normal Map", Float) = 1.0
        [Normal] _BumpMap("Normal Map OpenGL", 2D) = "bump" {}
        _BumpScale("Normal Scale Soft Valorant 0p22 to 0p38", Range(0, 2)) = 0.28
        _NormalFadeStart("Distance Normal Fade Start Meters", Float) = 24.0
        _NormalFadeRange("Distance Normal Fade Range Meters", Float) = 28.0
        _NormalFarFloor("Far Distance Normal Min Multiplier", Range(0.0, 1.0)) = 0.68

        [Header(V4 Anti Tiling Strip 1Tap and Dual 2Tap)]
        [Toggle(_ANTI_TILE_STRIP)] _AntiTileStrip("Enable 1Tap Axis Strip Anti Tiling", Float) = 0.0
        [Toggle(_ANTI_TILE_DUAL)]  _AntiTileDual("Enable 2Tap Dual Offset Anti Tiling", Float) = 0.0
        _StripCellTiles("Strip Cell Size UV XY", Vector) = (1.0, 1.0, 0, 0)
        _StripMirrorU("Strip Random Horizontal Mirror", Range(0, 1)) = 1.0
        _StripCellJitter("Strip Per Cell Value Warmth Jitter", Range(0, 0.2)) = 0.05

        [Header(V5 Vertex Paint Soil Stone Peel and World Planar UVs)]
        [Toggle(_LAYER_BLEND)] _UseLayerBlend("Enable Soil Stone or Variant Blend Col R", Float) = 0.0
        _PeelMap("Secondary Stone RGBA Height or Peel Map", 2D) = "gray" {}
        [Normal] _PeelBumpMap("Secondary Stone Normal Map OpenGL", 2D) = "bump" {}
        _PeelTint("Secondary Variant Tint", Color) = (1.0, 1.0, 1.0, 1)
        _PeelLipColor("Chipped Plaster Lip Color Walls Only", Color) = (1.0, 0.93, 0.84, 1)
        _PeelLipStrength("Chipped Lip Edge Strength Walls Only", Range(0, 1)) = 0.0
        _PeelRoughness("Secondary Variant Roughness", Range(0.1, 0.96)) = 0.72
        _PeelStrength("Secondary Variant Blend Strength", Range(0, 1)) = 0.95
        _SoilBaseCoverage("Soil Base Coverage 1896 Ground 0 Off", Range(0, 0.92)) = 0.0

        [Toggle(_WORLD_UV_GROUND)] _WorldUvGround("Use World XZ Ground UVs", Float) = 0.0
        [Toggle(_WORLD_UV_WALL)]   _WorldUvWall("Use World Planar Wall UVs", Float) = 0.0
        _WorldTileScale("World UV Tile Scale", Float) = 0.25
        _GroundValueScale("Ground Value Scale Albedo Exposure", Range(0.35, 1.25)) = 1.0

        _ZoneTintColor("Zone Tint Color Fallback", Color) = (1, 1, 1, 1)
        _TintStrength("RSUV Per Building Tint Strength", Range(0, 1)) = 0.65
        _GrimeColor("Lumot and Monsoon Grime Color", Color) = (0.28, 0.29, 0.26, 1)
        _GrimeStrength("Lumot Grime Strength Col G", Range(0, 1)) = 0.42
        _PuddleStrength("Wet Puddle Strength Ground Col B", Range(0, 1)) = 0.0
        _EdgeColor("Legacy Corner Lift Color Unused in V41", Color) = (1.0, 0.92, 0.80, 1)
        _EdgeLift("Legacy Corner Lift Disabled V41", Range(0, 0.35)) = 0.0
        _CavityTintColor("Legacy Cavity Tint Unused in V41", Color) = (0.56, 0.58, 0.72, 1)
        _CavityStrength("Legacy Cavity Strength Disabled V41", Range(0, 0.5)) = 0.0
        _AOFloor("Contact AO Floor Applied After Shadow Fill", Range(0.2, 1.0)) = 0.44

        [Header(V7 Clean Valorant Diffuse Wrap and Subtle Tonal Warmth)]
        _ShadowFloorColor("Deep Pocket Safety Fill Color", Color) = (0.29, 0.42, 0.62, 1)
        _ShadowFloorStrength("Deep Pocket Safety Fill 0p16 to 0p22", Range(0, 1)) = 0.18
        _VistaHazeStrength("Far Aerial Golden Peach Haze Over 42m", Range(0, 0.75)) = 0.14
        _MacroHueStrength("Subtle Macro Hue Warmth Clamped 0p02", Range(0, 0.03)) = 0.015
        _MacroWashStrength("Subtle Macro Value Wash Clamped 0p08", Range(0, 0.12)) = 0.05
        _VerticalGradStrength("Vertical Ground To Eave Gradient", Range(0, 0.15)) = 0.04
        _MacroNoiseScale("Legacy Macro Noise Scale Unused V7", Range(0.02, 1.0)) = 0.16
        _MacroNoiseStrength("Legacy Macro Noise Disabled V7", Range(0, 0.25)) = 0.0
        _MacroRoughnessStrength("Subtle Macro Roughness Clamped 0p04", Range(0, 0.2)) = 0.03

        [Header(Live Damage or Event Pulse RSUV b24 to 31)]
        [HDR] _EventPulseColor("Damage or Pulse Color", Color) = (1.0, 0.675, 0.294, 1)
        _EventPulseIntensity("Pulse Intensity", Range(0, 1.5)) = 0.55

        [Header(Optional Alpha Cutout and Shadow Receive)]
        [Toggle(_ALPHATEST_ON)] _AlphaClip("Alpha Clipping", Float) = 0.0
        _Cutoff("Alpha Cutoff", Range(0, 1)) = 0.5
        [Toggle(_RECEIVE_SHADOWS_OFF)] _ReceiveShadowsOff("Disable Receive Shadows", Float) = 0.0

        // Required for Unity 6 GPU Resident Drawer Lightmap Texture Arrays
        [HideInInspector][NoScaleOffset] unity_Lightmaps("unity_Lightmaps", 2DArray) = "" {}
        [HideInInspector][NoScaleOffset] unity_LightmapsInd("unity_LightmapsInd", 2DArray) = "" {}
        [HideInInspector][NoScaleOffset] unity_ShadowMasks("unity_ShadowMasks", 2DArray) = "" {}
    }

    SubShader
    {
        Tags
        {
            "RenderPipeline" = "UniversalPipeline"
            "RenderType" = "Opaque"
            "UniversalMaterialType" = "Lit"
            "Queue" = "Geometry"
            "IgnoreProjector" = "True"
        }
        LOD 200

        HLSLINCLUDE
        #include "Includes/BranchCommon.hlsl"

        TEXTURE2D(_BaseMap);     SAMPLER(sampler_BaseMap);
        TEXTURE2D(_BumpMap);     SAMPLER(sampler_BumpMap);
        TEXTURE2D(_ORMMap);      SAMPLER(sampler_ORMMap);
        TEXTURE2D(_PeelMap);     SAMPLER(sampler_PeelMap);
        TEXTURE2D(_PeelBumpMap); SAMPLER(sampler_PeelBumpMap);

        // Identical UnityPerMaterial CBUFFER across ALL 5 passes -> 100% SRP Batcher compatible!
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            float4 _PeelMap_ST;
            float4 _StripCellTiles;
            half4  _BaseColor;
            half4  _PeelTint;
            half4  _PeelLipColor;
            half4  _ZoneTintColor;
            half4  _GrimeColor;
            half4  _EdgeColor;
            half4  _CavityTintColor;
            half4  _ShadowFloorColor;
            half4  _EventPulseColor;
            half   _Smoothness;
            half   _Metallic;
            half   _SpecIntensity;
            half   _EnvSpecIntensity;
            half   _DielectricMinRoughness;
            half   _BumpScale;
            float  _NormalFadeStart;
            float  _NormalFadeRange;
            half   _NormalFarFloor;
            float  _StripMirrorU;
            half   _StripCellJitter;
            half   _PeelLipStrength;
            half   _PeelRoughness;
            half   _PeelStrength;
            half   _SoilBaseCoverage;
            float  _WorldTileScale;
            half   _GroundValueScale;
            half   _TintStrength;
            half   _GrimeStrength;
            half   _PuddleStrength;
            half   _EdgeLift;
            half   _CavityStrength;
            half   _AOFloor;
            half   _ShadowFloorStrength;
            half   _VistaHazeStrength;
            half   _MacroHueStrength;
            half   _MacroWashStrength;
            half   _VerticalGradStrength;
            half   _MacroNoiseScale;
            half   _MacroNoiseStrength;
            half   _MacroRoughnessStrength;
            half   _EventPulseIntensity;
            half   _Cutoff;
        CBUFFER_END

        void BranchEnvAlphaClip(float2 uv)
        {
        #if defined(_ALPHATEST_ON)
            half a = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, uv).a * _BaseColor.a;
            clip(a - _Cutoff);
        #endif
        }
        ENDHLSL

        // =====================================================================
        // PASS 1: UniversalForward (Forward & Forward+ _CLUSTER_LIGHT_LOOP)
        // =====================================================================
        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }

            ZWrite On
            Cull Back

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex EnvLitVert
            #pragma fragment EnvLitFrag

            // Material keywords (strict mobile variant discipline)
            #pragma shader_feature_local _NORMALMAP
            #pragma shader_feature_local _ORMMAP
            #pragma shader_feature_local _LAYER_BLEND
            #pragma shader_feature_local _WORLD_UV_GROUND
            #pragma shader_feature_local _WORLD_UV_WALL
            #pragma shader_feature_local _ANTI_TILE_STRIP
            #pragma shader_feature_local _ANTI_TILE_DUAL
            #pragma shader_feature_local _ALPHATEST_ON
            #pragma shader_feature_local _RECEIVE_SHADOWS_OFF

            // URP 17.5.0 Pipeline keywords (verified against installed Lit.shader)
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile _ EVALUATE_SH_MIXED EVALUATE_SH_VERTEX
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP

            // Lightmap, Directional Lightmap, Bicubic, Shadowmask, APV & Fog
            #pragma multi_compile _ LIGHTMAP_SHADOW_MIXING
            #pragma multi_compile _ SHADOWS_SHADOWMASK
            #pragma multi_compile _ DIRLIGHTMAP_COMBINED
            #pragma multi_compile_fragment _ LIGHTMAP_BICUBIC_SAMPLING
            #pragma multi_compile _ LIGHTMAP_ON
            #pragma multi_compile _ USE_LEGACY_LIGHTMAPS
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/ProbeVolumeVariants.hlsl"

            // GPU Instancing + GRD / DOTS Instancing
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Packing.hlsl"
            #include "Includes/BranchCommon.hlsl"

            struct Attributes
            {
                float4 positionOS       : POSITION;
                float3 normalOS         : NORMAL;
                float4 tangentOS        : TANGENT;
                float2 uv               : TEXCOORD0;
                float2 staticLightmapUV : TEXCOORD1;
                half4  color            : COLOR;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS       : SV_POSITION;
                float2 uv               : TEXCOORD0;
                float3 positionWS       : TEXCOORD1;
                half3  normalWS         : TEXCOORD2;
            #if defined(_NORMALMAP)
                half4  tangentWS        : TEXCOORD3;
            #endif
                half4  color            : TEXCOORD4;
            #ifdef _ADDITIONAL_LIGHTS_VERTEX
                half4  fogAndVertLight  : TEXCOORD5;
            #else
                half   fogFactor        : TEXCOORD5;
            #endif
                DECLARE_LIGHTMAP_OR_SH(staticLightmapUV, vertexSH, 6);
            #ifdef USE_APV_PROBE_OCCLUSION
                float4 probeOcclusion   : TEXCOORD7;
            #endif
            #if defined(REQUIRES_VERTEX_SHADOW_COORD_INTERPOLATOR)
                float4 shadowCoord      : TEXCOORD8;
            #endif
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings EnvLitVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                VertexPositionInputs posInputs = GetVertexPositionInputs(input.positionOS.xyz);
                VertexNormalInputs normInputs = GetVertexNormalInputs(input.normalOS, input.tangentOS);

                output.positionCS = posInputs.positionCS;
                output.positionWS = posInputs.positionWS;
                output.normalWS   = half3(normInputs.normalWS);
            #if defined(_NORMALMAP)
                real sign = input.tangentOS.w * GetOddNegativeScale();
                output.tangentWS  = half4(normInputs.tangentWS, sign);
            #endif
            #if defined(_WORLD_UV_GROUND)
                output.uv         = posInputs.positionWS.xz * _WorldTileScale;
            #else
                output.uv         = TRANSFORM_TEX(input.uv, _BaseMap);
            #endif
                output.color      = input.color;

                half fogFactor = 0.0h;
            #if !defined(_FOG_FRAGMENT)
                fogFactor = ComputeFogFactor(posInputs.positionCS.z);
            #endif
            #ifdef _ADDITIONAL_LIGHTS_VERTEX
                half3 vertexLight = VertexLighting(posInputs.positionWS, normInputs.normalWS);
                output.fogAndVertLight = half4(fogFactor, vertexLight);
            #else
                output.fogFactor = fogFactor;
            #endif

                OUTPUT_LIGHTMAP_UV(input.staticLightmapUV, unity_LightmapST, output.staticLightmapUV);
                OUTPUT_SH4(posInputs.positionWS, normInputs.normalWS, GetWorldSpaceNormalizeViewDir(posInputs.positionWS), output.vertexSH, output.probeOcclusion);

            #if defined(REQUIRES_VERTEX_SHADOW_COORD_INTERPOLATOR)
                output.shadowCoord = GetShadowCoord(posInputs);
            #endif
                return output;
            }

            half4 EnvLitFrag(Varyings input) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half3 geomNormalWS = NormalizeNormalPerPixel(input.normalWS);
                float camDist = length(_WorldSpaceCameraPos - input.positionWS);

                // 0. V4.1 Global World-Space Painterly Macro Wash (1 cached 512x512 tap, 0 variants!)
                half4 macroWash = BranchSampleMacroWashV4(input.positionWS, geomNormalWS);

                // 1. Base UV + World-Planar Wall Box Projection (_WORLD_UV_WALL kills wall UV stretch!)
            #if defined(_WORLD_UV_WALL)
                float2 surfUV = BranchComputeWorldWallUV(input.positionWS, geomNormalWS, _WorldTileScale);
            #else
                float2 surfUV = input.uv;
            #endif

                // V4.1 Crispness Lock: keep near & mid-range normals razor crisp (fade starts >= 22m, floor >= 0.65!)
                float safeFadeStart = max(_NormalFadeStart, 22.0);
                float safeFadeRange = max(_NormalFadeRange, 24.0);
                half  safeFarFloor  = max(_NormalFarFloor, 0.65h);
                half  distNormAtten = lerp(1.0h, safeFarFloor, half(saturate((camDist - safeFadeStart) / safeFadeRange)));
                half  effectiveBump = _BumpScale * distNormAtten;

                // 2. Surface-Matched Anti-Tiling Sampling (Albedo + ORM + Normal)
                half4 baseTex;
                half ormAO     = 1.0h;
                half roughness = saturate(1.0h - _Smoothness);
                half metallic  = _Metallic;
                half3 normalTS = half3(0.0h, 0.0h, 1.0h);
                half2 stripCellVar = half2(0.0h, 0.0h);

            #if defined(_ANTI_TILE_DUAL)
                float2 duvdx = ddx(surfUV);
                float2 duvdy = ddy(surfUV);
                if (camDist > 24.0)
                {
                    baseTex = SAMPLE_TEXTURE2D_GRAD(_BaseMap, sampler_BaseMap, surfUV, duvdx, duvdy);
                #if defined(_ORMMAP)
                    half3 ormFar = SAMPLE_TEXTURE2D_GRAD(_ORMMap, sampler_ORMMap, surfUV, duvdx, duvdy).rgb;
                    ormAO     = ormFar.r;
                    roughness = clamp(ormFar.g, 0.08h, 0.96h);
                    metallic  = saturate(ormFar.b);
                #endif
                #if defined(_NORMALMAP)
                    normalTS = UnpackNormalScale(SAMPLE_TEXTURE2D_GRAD(_BumpMap, sampler_BumpMap, surfUV, duvdx, duvdy), effectiveBump);
                #endif
                }
                else
                {
                    float2 uvA, uvB;
                    uint qA, qB;
                    half wA, wB;
                    BranchComputeDualStochasticParamsV4(surfUV, macroWash.b, uvA, uvB, qA, qB, wA, wB);
                    float2 dxA = BranchRot90UV(duvdx, qA);
                    float2 dyA = BranchRot90UV(duvdy, qA);
                    float2 dxB = BranchRot90UV(duvdx * 1.13, qB);
                    float2 dyB = BranchRot90UV(duvdy * 1.13, qB);

                    half4 colA = SAMPLE_TEXTURE2D_GRAD(_BaseMap, sampler_BaseMap, uvA, dxA, dyA);
                    half4 colB = SAMPLE_TEXTURE2D_GRAD(_BaseMap, sampler_BaseMap, uvB, dxB, dyB);
                    baseTex = colA * wA + colB * wB;

                #if defined(_ORMMAP)
                    half3 ormA = SAMPLE_TEXTURE2D_GRAD(_ORMMap, sampler_ORMMap, uvA, dxA, dyA).rgb;
                    half3 ormB = SAMPLE_TEXTURE2D_GRAD(_ORMMap, sampler_ORMMap, uvB, dxB, dyB).rgb;
                    half3 ormBlend = ormA * wA + ormB * wB;
                    ormAO     = ormBlend.r;
                    roughness = clamp(ormBlend.g, 0.08h, 0.96h);
                    metallic  = saturate(ormBlend.b);
                #endif

                #if defined(_NORMALMAP)
                    half3 nA = BranchRot90NormalTS(UnpackNormalScale(SAMPLE_TEXTURE2D_GRAD(_BumpMap, sampler_BumpMap, uvA, dxA, dyA), effectiveBump), qA);
                    half3 nB = BranchRot90NormalTS(UnpackNormalScale(SAMPLE_TEXTURE2D_GRAD(_BumpMap, sampler_BumpMap, uvB, dxB, dyB), effectiveBump), qB);
                    normalTS = normalize(half3(nA.xy * wA + nB.xy * wB, max(nA.z * wA + nB.z * wB, 0.14h)));
                #endif
                }
            #elif defined(_ANTI_TILE_STRIP)
                float2 duvdx = ddx(surfUV);
                float2 duvdy = ddy(surfUV);
                float2 stripUV = BranchAntiTileStripUV(surfUV, _StripCellTiles.xy, _StripMirrorU, stripCellVar);
                baseTex = SAMPLE_TEXTURE2D_GRAD(_BaseMap, sampler_BaseMap, stripUV, duvdx, duvdy);
                #if defined(_ORMMAP)
                    half3 ormStrip = SAMPLE_TEXTURE2D_GRAD(_ORMMap, sampler_ORMMap, stripUV, duvdx, duvdy).rgb;
                    ormAO     = ormStrip.r;
                    roughness = clamp(ormStrip.g, 0.08h, 0.96h);
                    metallic  = saturate(ormStrip.b);
                #endif
                #if defined(_NORMALMAP)
                    normalTS = UnpackNormalScale(SAMPLE_TEXTURE2D_GRAD(_BumpMap, sampler_BumpMap, stripUV, duvdx, duvdy), effectiveBump);
                #endif
            #else
                baseTex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, surfUV);
                #if defined(_ORMMAP)
                    half3 orm = SAMPLE_TEXTURE2D(_ORMMap, sampler_ORMMap, surfUV).rgb;
                    ormAO     = orm.r;
                    roughness = clamp(orm.g, 0.08h, 0.96h);
                    metallic  = saturate(orm.b);
                #endif
                #if defined(_NORMALMAP)
                    normalTS = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, surfUV), effectiveBump);
                #endif
            #endif

            #if defined(_ALPHATEST_ON)
                clip(baseTex.a * _BaseColor.a - _Cutoff);
            #endif
                half3 albedo = baseTex.rgb * _BaseColor.rgb;

                // Subtle luminance-only per-sheet value variation on strip roofs/masonry (zero hue stripes!)
            #if defined(_ANTI_TILE_STRIP) && !defined(_ANTI_TILE_DUAL)
                albedo = saturate(albedo * (1.0h + stripCellVar.x * min(_StripCellJitter, 0.06h)));
            #endif

                // 3. Unified V4.1 Vertex Paint Col.RGBA (with unpainted default-white mesh guard!)
                //    R = Height-Lerped Soil/Dirt or Secondary Variant | G = Lumot/Rain Grime
                //    B = Ground Wet Puddle (when _PuddleStrength > 0; NEVER paints corner colors!)
                //    A = Soft Macro Contact AO
                half unpaintedWhite = step(0.99h, min(input.color.r, min(input.color.g, input.color.b)));
                half vColR = input.color.r * (1.0h - unpaintedWhite);
                half vColG = input.color.g * (1.0h - unpaintedWhite);
                half vColA = lerp(input.color.a, 1.0h, unpaintedWhite);

                // Contract B RSUV: Per-building palette hue + +/-12% value shift + grime mult
                half3 zoneTint; half grimeMult; half winSeed; half glowBoost; half eventPulse;
                BranchUnpackEnvRSUV(_ZoneTintColor.rgb, zoneTint, grimeMult, winSeed, glowBoost, eventPulse);

                // 4. V5 Soil-Dominant 1896 Floor & Secondary Material Variant Blend (Col.R + MacroWash.B!)
                //    Executed BEFORE normalWS transform so stone bevel normals blend crisply with earth relief!
            #if defined(_LAYER_BLEND)
                float2 peelUV  = surfUV * _PeelMap_ST.xy + _PeelMap_ST.zw;
                float2 peelDdx = ddx(peelUV);
                float2 peelDdy = ddy(peelUV);
                #if defined(_WORLD_UV_GROUND)
                    if (_SoilBaseCoverage > 0.01h)
                    {
                        // V5 Inverted 1896 Past Ground (65-75% Sculpted Manila Soil / 25-35% Worn Flagstones!):
                        // - Base (_BaseMap/_BumpMap/_ORMMap) = ManilaSoilDirt_V4 (2.60m, _ANTI_TILE_DUAL)
                        // - Peel (_PeelMap RGBA + _PeelBumpMap) = Axis-Locked PiedraChina (2.00m: RGB=Stone, A=Height!)
                        // - Unpainted Unity ground slabs (1,1,1,1) default to wear = 1 - _SoilBaseCoverage (~0.30 -> ~70% soil!)
                        // - Vertex-painted Col.R [0..0.90] steers worn stone exposure (0.14=heavy soil, 0.68=worn stone path!)
                        half defaultWear = saturate(1.0h - _SoilBaseCoverage);
                        half wearPaint   = lerp(input.color.r, defaultWear, unpaintedWhite);

                        half drift5m     = saturate(0.5h + BranchComputeWorldMacroNoise(input.positionWS, 0.30h));
                        half macroClear  = macroWash.b * 0.76h + drift5m * 0.24h;

                        half4 stoneRGBA  = SAMPLE_TEXTURE2D_GRAD(_PeelMap, sampler_PeelMap, peelUV, peelDdx, peelDdy);
                        half  stoneH     = stoneRGBA.a;

                        // V7 Clean Broad Height-Blend (no harsh gritty breakup):
                        // wear=0.14 -> ~85% soil; wear=0.30 -> ~70% soil / ~30% stone; wear=0.68 -> ~35% soil / ~65% stone!
                        // Mortar joints (stoneH < 0.25) stay smoothly packed with warm hand-painted Manila soil!
                        half dirtDepth   = saturate(1.0h - (wearPaint * _PeelStrength * 0.54h + macroClear * 0.42h - 0.16h));
                        half heightDiff  = stoneH - (dirtDepth * 0.94h + 0.11h);
                        half stoneMask   = smoothstep(-0.08h, 0.11h, heightDiff) * smoothstep(0.10h, 0.28h, stoneH);
                        half dustRim     = smoothstep(-0.18h, -0.02h, heightDiff) * (1.0h - stoneMask) * smoothstep(0.18h, 0.45h, stoneH);

                        if (stoneMask > 0.005h)
                        {
                            half3 stoneAlbedo = stoneRGBA.rgb * _PeelTint.rgb;
                            half3 stoneN      = UnpackNormalScale(
                                SAMPLE_TEXTURE2D_GRAD(_PeelBumpMap, sampler_PeelBumpMap, peelUV, peelDdx, peelDdy),
                                effectiveBump
                            );
                            albedo    = lerp(albedo, stoneAlbedo, stoneMask);
                            roughness = lerp(roughness, _PeelRoughness, stoneMask);
                            metallic  = lerp(metallic, 0.0h, stoneMask);
                            ormAO     = lerp(ormAO, lerp(0.72h, 1.0h, stoneH), stoneMask);
                            normalTS  = normalize(lerp(normalTS, stoneN, stoneMask));
                        }
                        // Subtle sunlit windblown dust halo around emerging flagstone bevels
                        albedo = lerp(albedo, albedo * 1.06h, dustRim * 0.35h);
                    }
                    else
                    {
                        // Standard 2026 AsphaltPatched_V4 ground blend (Col.R repair patches)
                        half peelWeight = saturate(vColR * _PeelStrength);
                        if (peelWeight > 0.01h)
                        {
                            half3 peelAlbedo = SAMPLE_TEXTURE2D_GRAD(_PeelMap, sampler_PeelMap, peelUV, peelDdx, peelDdy).rgb * _PeelTint.rgb;
                            half creviceBias = (1.0h - ormAO) * 0.28h;
                            half hDrive      = peelWeight * 1.18h + macroWash.b * 0.34h + creviceBias - 0.42h;
                            half peelMask    = smoothstep(0.32h, 0.56h, hDrive) * smoothstep(0.01h, 0.16h, peelWeight);
                            albedo    = lerp(albedo, peelAlbedo, peelMask);
                            roughness = lerp(roughness, _PeelRoughness, peelMask);
                            metallic  = lerp(metallic, 0.0h, peelMask);
                        }
                    }
                #else
                    // Architectural wall plaster-peel / roof moss-rust height blend
                    half peelWeight = saturate(vColR * _PeelStrength);
                    if (peelWeight > 0.01h)
                    {
                        half3 peelAlbedo = SAMPLE_TEXTURE2D_GRAD(_PeelMap, sampler_PeelMap, peelUV, peelDdx, peelDdy).rgb * _PeelTint.rgb;
                        half hDrive   = peelWeight * 1.35h + macroWash.b * 0.45h + ormAO * 0.30h - 0.55h;
                        half peelMask = smoothstep(0.44h, 0.56h, hDrive);
                        half lipBand  = smoothstep(0.38h, 0.44h, hDrive) * (1.0h - peelMask);
                        albedo    = lerp(albedo, peelAlbedo, peelMask);
                        albedo    = lerp(albedo, _PeelLipColor.rgb, lipBand * _PeelLipStrength);
                        roughness = lerp(roughness, _PeelRoughness, peelMask);
                        metallic  = lerp(metallic, 0.0h, peelMask);
                    }
                #endif
            #endif

                // 5. Transform Normal FIRST so Kaplanyan/Toksvig Specular AA feeds BOTH direct & IBL!
                half3 normalWS = geomNormalWS;
            #if defined(_NORMALMAP)
                #if defined(_WORLD_UV_WALL) || defined(_WORLD_UV_GROUND)
                    normalWS = BranchApplyWorldWallNormal(geomNormalWS, normalTS);
                #else
                    half3 bitangentWS = input.tangentWS.w * cross(input.normalWS, input.tangentWS.xyz);
                    normalWS = TransformTangentToWorld(normalTS, half3x3(input.tangentWS.xyz, bitangentWS, input.normalWS));
                #endif
                normalWS = NormalizeNormalPerPixel(normalWS);
            #endif

                // Apply RSUV per-building hue/value shift cleanly across architecture
                albedo = lerp(albedo, albedo * zoneTint, _TintStrength);

                // V7 De-Engineered VALORANT Macro Wash: whisper-subtle 23m atmospheric warmth ONLY!
                // Hard-clamped (hue <= 0.02, value <= 0.08, ZERO procedural sine-wave noise soup!)
                // so genuine hand-painted VALORANT brushwork reads 100% pure and un-muddied.
                half macroValScale = (_BranchMacroWashParams.y > 0.5 && _BranchMacroWashParams.w > 0.001) ? half(_BranchMacroWashParams.w) : 1.0h;
                half clampedHueStr = min(_MacroHueStrength, 0.02h);
                half3 macroWarmCool = lerp(half3(0.95h, 0.97h, 1.03h), half3(1.04h, 1.00h, 0.95h), macroWash.r);
                albedo = saturate(albedo * lerp(half3(1.0h, 1.0h, 1.0h), macroWarmCool, clampedHueStr));

                half clampedWashStr = min(_MacroWashStrength, 0.08h);
                half macroValDelta  = (macroWash.g - 0.5h) * 2.0h * (clampedWashStr * macroValScale);
                albedo = saturate(albedo * (1.0h + macroValDelta));

                // V7 Clean Painterly Vertical Diffusion: cool grounded base -> warm sunlit upper eaves (<= 2% subtle!)
            #if !defined(_WORLD_UV_GROUND)
                float baseY = (_BranchFogParams.y > 1e-5) ? _BranchFogParams.z : 0.0;
                half hGradT = saturate(half((input.positionWS.y - baseY) * (1.0 / 7.5)));
                half clampedVGrad = min(_VerticalGradStrength, 0.08h);
                half vGradLuma = lerp(1.0h - clampedVGrad, 1.0h + clampedVGrad * 0.45h, hGradT);
                half3 vGradTemp = lerp(half3(0.98h, 0.99h, 1.02h), half3(1.02h, 1.005h, 0.98h), hGradT);
                albedo = saturate(albedo * vGradLuma * lerp(half3(1.0h, 1.0h, 1.0h), vGradTemp, saturate(clampedVGrad * 4.0h)));
            #endif

                // Grounded Value Exposure Calibration (keeps sunlit asphalt/cobbles grounded vs landmarks!)
                albedo *= _GroundValueScale;

                // Col.G = Smooth Painterly Base Grounding / Lumot (softened breakup, zero camo blotches!)
                half grimeBreakup = 0.82h + 0.36h * macroWash.b;
                half grime = saturate(vColG * _GrimeStrength * grimeMult * grimeBreakup);
                albedo    = lerp(albedo, albedo * _GrimeColor.rgb, grime);
                roughness = lerp(roughness, max(roughness, 0.90h), grime * 0.78h);

                // Col.B = Ground Wet Puddle mask ONLY when _PuddleStrength > 0.
                // ZERO Multi-Color Painted Corners Lock: corners shade purely from smooth beveled geometry + normals!
                half wetMask = 0.0h;
                if (_PuddleStrength > 0.001h)
                {
                    half rawPuddle = input.color.b * (1.0h - unpaintedWhite);
                    wetMask   = saturate(rawPuddle * _PuddleStrength * smoothstep(0.25h, 0.75h, macroWash.b + 0.20h));
                    albedo    = lerp(albedo, albedo * 0.74h, wetMask);
                    roughness = lerp(roughness, 0.14h, wetMask);
                }

                // Subtle Macro Roughness Variation (clamped <= 0.04 so chalky matte walls stay silky matte!)
                half clampedRoughVar = min(_MacroRoughnessStrength, 0.04h);
                half macroRoughDelta = (macroWash.a - 0.5h) * 2.0h * clampedRoughVar;
                roughness = clamp(roughness + macroRoughDelta * (1.0h - wetMask * 0.75h), 0.10h, 0.96h);

                // Dielectric Minimum Roughness Floor (locks V7 dead-matte 0.82..0.96 on masonry; preserves metal/puddles!)
                half dielectricMin = lerp(_DielectricMinRoughness, 0.14h, wetMask);
                roughness = lerp(max(roughness, dielectricMin), roughness, metallic);

                // 4-ALU Kaplanyan / Toksvig Geometric Specular AA (eliminates 1px white fireflies!)
                roughness = BranchApplySpecularAA(roughness, normalWS);

                // Combined contact AO (Vertex soft macro AO * High-Poly baked micro AO)
                half contactAO  = lerp(_AOFloor, 1.0h, saturate(vColA * ormAO));
                half smoothness = saturate(1.0h - roughness);

                // 6. URP InputData Setup
                InputData inputData = (InputData)0;
                inputData.positionWS = input.positionWS;
                inputData.normalWS = normalWS;
                inputData.viewDirectionWS = GetWorldSpaceNormalizeViewDir(input.positionWS);
                inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(input.positionCS);

            #if defined(REQUIRES_VERTEX_SHADOW_COORD_INTERPOLATOR)
                inputData.shadowCoord = input.shadowCoord;
            #elif defined(MAIN_LIGHT_CALCULATE_SHADOWS)
                inputData.shadowCoord = TransformWorldToShadowCoord(input.positionWS);
            #else
                inputData.shadowCoord = float4(0, 0, 0, 0);
            #endif

            #ifdef _ADDITIONAL_LIGHTS_VERTEX
                inputData.fogCoord = InitializeInputDataFog(float4(input.positionWS, 1.0), input.fogAndVertLight.x);
                inputData.vertexLighting = input.fogAndVertLight.yzw;
            #else
                inputData.fogCoord = InitializeInputDataFog(float4(input.positionWS, 1.0), input.fogFactor);
            #endif

                // URP 17.5 Directional Lightmap / Shadowmask / APV GI helper
                BRANCH_SAMPLE_BAKED_GI(input, inputData);
                half4 shadowMask = CalculateShadowMask(inputData);

                // 7. Main Directional Sun (V7 Crisp Graphic VALORANT Ascent/Sunset Wrap!)
                Light mainLight = GetMainLight(inputData.shadowCoord, inputData.positionWS, shadowMask);
                MixRealtimeAndBakedGI(mainLight, inputData.normalWS, inputData.bakedGI);

                half rawNdl = dot(inputData.normalWS, mainLight.direction);
            #if defined(_WORLD_UV_GROUND)
                half stylizedNdl = BranchStylizedDiffuseWrap(rawNdl, -0.04h, 0.22h, 0.88h);
            #else
                half stylizedNdl = BranchStylizedDiffuseWrap(rawNdl, -0.08h, 0.28h, 0.78h);
            #endif
                half mainAtten = mainLight.distanceAttenuation * mainLight.shadowAttenuation;
                half3 directDiff = mainLight.color * (stylizedNdl * mainAtten);

                half3 specTint = lerp(half3(0.04h, 0.04h, 0.04h), albedo, metallic);
                half3 diffAlbedo = albedo * (1.0h - metallic * 0.88h);

                // V7 Dead-Matte Architectural Specular Gate: kills greasy/plastic indie low-poly glare on chalky
                // masonry/plaster/soil (roughness >= 0.84) while preserving crisp metal/chrome/glazed tile highlights!
                half matteDamp  = saturate((smoothness - 0.14h) * 2.4h);
                half directGate = lerp(0.16h + matteDamp * 0.84h, 1.0h, metallic);
                half specTerm   = BranchStylizedBevelSpec(inputData.normalWS, mainLight.direction, inputData.viewDirectionWS, smoothness, _SpecIntensity * (0.15h + smoothness * 1.05h) * directGate);
                half3 directSpec = mainLight.color * lerp(half3(1.0h, 1.0h, 1.0h), albedo, metallic) * (specTerm * mainAtten * contactAO);

                // 8. Additional Lights (Forward + Forward+ _CLUSTER_LIGHT_LOOP with directional pre-loop)
                half3 addDiff = inputData.vertexLighting;
            #if defined(_ADDITIONAL_LIGHTS)
                uint pixelLightCount = GetAdditionalLightsCount();
                #if USE_CLUSTER_LIGHT_LOOP
                [loop] for (uint lightIndex = 0u; lightIndex < min(URP_FP_DIRECTIONAL_LIGHTS_COUNT, MAX_VISIBLE_LIGHTS); lightIndex++)
                {
                    Light addLight = GetAdditionalLight(lightIndex, inputData.positionWS, shadowMask);
                    half addNdl = saturate(dot(inputData.normalWS, addLight.direction));
                    addDiff += addLight.color * (addNdl * addLight.distanceAttenuation * addLight.shadowAttenuation);
                }
                #endif
                LIGHT_LOOP_BEGIN(pixelLightCount)
                    Light addLight = GetAdditionalLight(lightIndex, inputData.positionWS, shadowMask);
                    half addNdl = saturate(dot(inputData.normalWS, addLight.direction));
                    addDiff += addLight.color * (addNdl * addLight.distanceAttenuation * addLight.shadowAttenuation);
                LIGHT_LOOP_END
            #endif

                // 9. V7 Real Baked GI Shadow Clarity + Soft Deep-Pocket Safety Lift (kills flat grey shadow-tint soup!)
                // Healthy baked Lightmap GI shines through unflattened; only pitch-black pockets (Hell/Shadow) get subtle cool lift.
                half  giLuma        = dot(inputData.bakedGI, half3(0.299h, 0.587h, 0.114h));
                half3 deepPocketLift = _ShadowFloorColor.rgb * (_ShadowFloorStrength * saturate(1.0h - giLuma * 2.2h));
                half3 indirectDiff  = (inputData.bakedGI + deepPocketLift) * contactAO;

                // 10. GI & Shadow-Occluded 1-Tap Specular Cubemap IBL (Zero plastic wall sheen, gleaming chrome!)
                half shadowOcc = lerp(0.32h, 1.0h, shadowMask.r);
                half skyFacing = lerp(saturate(inputData.normalWS.y * 0.5h + 0.65h), 1.0h, metallic);
                half specAO    = saturate(giLuma * 2.2h) * contactAO * shadowOcc * skyFacing;
                half iblGate   = lerp(matteDamp, 1.0h, metallic);

                half3 reflectVec = reflect(-inputData.viewDirectionWS, inputData.normalWS);
                half3 envSpec    = GlossyEnvironmentReflection(reflectVec, roughness, specAO);
                half  ndv        = saturate(dot(inputData.normalWS, inputData.viewDirectionWS));
                half  fresPow    = (1.0h - ndv);
                fresPow          = fresPow * fresPow;
                fresPow          = fresPow * fresPow;
                half3 envFresnel = specTint + (max(half3(smoothness, smoothness, smoothness), specTint) - specTint) * fresPow;
                half3 indirectSpec = envSpec * envFresnel * (_EnvSpecIntensity * (0.14h + smoothness * 0.86h) * iblGate);

                // Firefly safety cap on total specular highlight
                half3 totalSpec = min(directSpec + indirectSpec, half3(2.2h, 2.2h, 2.2h));

                // 11. Optional Damage / Event Pulse + Analytical Height Fog & >42m Vista Golden-Peach Haze
                half3 pulseGlow = _EventPulseColor.rgb * (eventPulse * _EventPulseIntensity);
                half3 finalRGB  = diffAlbedo * (directDiff + addDiff + indirectDiff) + totalSpec + pulseGlow;
                finalRGB = BranchApplyHeightFogWithVistaHaze(finalRGB, input.positionWS, _VistaHazeStrength);

                return half4(finalRGB, 1.0h);
            }
            ENDHLSL
        }

        // =====================================================================
        // PASS 2: ShadowCaster
        // =====================================================================
        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }

            ZWrite On
            ZTest LEqual
            ColorMask 0
            Cull Back

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex EnvShadowVert
            #pragma fragment EnvShadowFrag

            #pragma shader_feature_local _ALPHATEST_ON
            #pragma shader_feature_local _WORLD_UV_GROUND
            #pragma shader_feature_local _WORLD_UV_WALL
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"

            float3 _LightDirection;
            float3 _LightPosition;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                float2 uv         : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
            #if defined(_ALPHATEST_ON)
                float2 uv         : TEXCOORD0;
                #if defined(_WORLD_UV_WALL)
                float3 positionWS : TEXCOORD1;
                half3  normalWS   : TEXCOORD2;
                #endif
            #endif
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            Varyings EnvShadowVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);

                float3 positionWS = TransformObjectToWorld(input.positionOS.xyz);
                float3 normalWS   = TransformObjectToWorldNormal(input.normalOS);
            #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                float3 lightDirectionWS = normalize(_LightPosition - positionWS);
            #else
                float3 lightDirectionWS = _LightDirection;
            #endif
                float4 positionCS = TransformWorldToHClip(ApplyShadowBias(positionWS, normalWS, lightDirectionWS));
                output.positionCS = ApplyShadowClamping(positionCS);
            #if defined(_ALPHATEST_ON)
                #if defined(_WORLD_UV_GROUND)
                output.uv = positionWS.xz * _WorldTileScale;
                #else
                output.uv = TRANSFORM_TEX(input.uv, _BaseMap);
                #endif
                #if defined(_WORLD_UV_WALL)
                output.positionWS = positionWS;
                output.normalWS   = half3(normalWS);
                #endif
            #endif
                return output;
            }

            half4 EnvShadowFrag(Varyings input) : SV_TARGET
            {
                UNITY_SETUP_INSTANCE_ID(input);
            #if defined(_ALPHATEST_ON)
                #if defined(_WORLD_UV_WALL)
                float2 clipUV = BranchComputeWorldWallUV(input.positionWS, NormalizeNormalPerPixel(input.normalWS), _WorldTileScale);
                BranchEnvAlphaClip(clipUV);
                #else
                BranchEnvAlphaClip(input.uv);
                #endif
            #endif
                return 0;
            }
            ENDHLSL
        }

        // =====================================================================
        // PASS 3: DepthOnly
        // =====================================================================
        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }

            ZWrite On
            ColorMask R
            Cull Back

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex EnvDepthVert
            #pragma fragment EnvDepthFrag

            #pragma shader_feature_local _ALPHATEST_ON
            #pragma shader_feature_local _WORLD_UV_GROUND
            #pragma shader_feature_local _WORLD_UV_WALL
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
            #if defined(_ALPHATEST_ON) && defined(_WORLD_UV_WALL)
                float3 normalOS   : NORMAL;
            #endif
                float2 uv         : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
            #if defined(_ALPHATEST_ON)
                float2 uv         : TEXCOORD0;
                #if defined(_WORLD_UV_WALL)
                float3 positionWS : TEXCOORD1;
                half3  normalWS   : TEXCOORD2;
                #endif
            #endif
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings EnvDepthVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                VertexPositionInputs posInputs = GetVertexPositionInputs(input.positionOS.xyz);
                output.positionCS = posInputs.positionCS;
            #if defined(_ALPHATEST_ON)
                #if defined(_WORLD_UV_GROUND)
                output.uv = posInputs.positionWS.xz * _WorldTileScale;
                #else
                output.uv = TRANSFORM_TEX(input.uv, _BaseMap);
                #endif
                #if defined(_WORLD_UV_WALL)
                output.positionWS = posInputs.positionWS;
                output.normalWS   = half3(TransformObjectToWorldNormal(input.normalOS));
                #endif
            #endif
                return output;
            }

            half EnvDepthFrag(Varyings input) : SV_TARGET
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
            #if defined(_ALPHATEST_ON)
                #if defined(_WORLD_UV_WALL)
                float2 clipUV = BranchComputeWorldWallUV(input.positionWS, NormalizeNormalPerPixel(input.normalWS), _WorldTileScale);
                BranchEnvAlphaClip(clipUV);
                #else
                BranchEnvAlphaClip(input.uv);
                #endif
            #endif
                return input.positionCS.z;
            }
            ENDHLSL
        }

        // =====================================================================
        // PASS 4: DepthNormals (Raw normalized world normal per URP 17.5.0)
        // =====================================================================
        Pass
        {
            Name "DepthNormals"
            Tags { "LightMode" = "DepthNormals" }

            ZWrite On
            Cull Back

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex EnvDepthNormalsVert
            #pragma fragment EnvDepthNormalsFrag

            #pragma shader_feature_local _NORMALMAP
            #pragma shader_feature_local _ALPHATEST_ON
            #pragma shader_feature_local _WORLD_UV_GROUND
            #pragma shader_feature_local _WORLD_UV_WALL
            #pragma shader_feature_local _ANTI_TILE_STRIP
            #pragma shader_feature_local _ANTI_TILE_DUAL
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Packing.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                float4 tangentOS  : TANGENT;
                float2 uv         : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half3  normalWS   : TEXCOORD0;
            #if defined(_NORMALMAP) || defined(_ALPHATEST_ON)
                float2 uv         : TEXCOORD1;
            #endif
            #if defined(_NORMALMAP)
                half4  tangentWS  : TEXCOORD2;
                float3 positionWS : TEXCOORD3;
            #elif defined(_WORLD_UV_WALL) && defined(_ALPHATEST_ON)
                float3 positionWS : TEXCOORD3;
            #endif
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings EnvDepthNormalsVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                VertexPositionInputs posInputs = GetVertexPositionInputs(input.positionOS.xyz);
                output.positionCS = posInputs.positionCS;
                VertexNormalInputs normInputs = GetVertexNormalInputs(input.normalOS, input.tangentOS);
                output.normalWS = half3(normInputs.normalWS);
            #if defined(_NORMALMAP) || defined(_ALPHATEST_ON)
                #if defined(_WORLD_UV_GROUND)
                output.uv = posInputs.positionWS.xz * _WorldTileScale;
                #else
                output.uv = TRANSFORM_TEX(input.uv, _BaseMap);
                #endif
            #endif
            #if defined(_NORMALMAP)
                real sign = input.tangentOS.w * GetOddNegativeScale();
                output.tangentWS  = half4(normInputs.tangentWS, sign);
                output.positionWS = posInputs.positionWS;
            #elif defined(_WORLD_UV_WALL) && defined(_ALPHATEST_ON)
                output.positionWS = posInputs.positionWS;
            #endif
                return output;
            }

            half4 EnvDepthNormalsFrag(Varyings input) : SV_TARGET
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half3 geomNormalWS = NormalizeNormalPerPixel(input.normalWS);
            #if defined(_NORMALMAP) || defined(_ALPHATEST_ON)
                #if defined(_WORLD_UV_WALL)
                float2 surfUV = BranchComputeWorldWallUV(input.positionWS, geomNormalWS, _WorldTileScale);
                #else
                float2 surfUV = input.uv;
                #endif
            #endif
            #if defined(_ALPHATEST_ON)
                BranchEnvAlphaClip(surfUV);
            #endif
                half3 normalWS = geomNormalWS;
            #if defined(_NORMALMAP)
                float camDist = length(_WorldSpaceCameraPos - input.positionWS);
                float safeFadeStart = max(_NormalFadeStart, 22.0);
                float safeFadeRange = max(_NormalFadeRange, 24.0);
                half  safeFarFloor  = max(_NormalFarFloor, 0.65h);
                half  distNormAtten = lerp(1.0h, safeFarFloor, half(saturate((camDist - safeFadeStart) / safeFadeRange)));
                half  effectiveBump = _BumpScale * distNormAtten;

                half3 normalTS;
                #if defined(_ANTI_TILE_DUAL)
                    float2 duvdx = ddx(surfUV);
                    float2 duvdy = ddy(surfUV);
                    half4 macroWash = BranchSampleMacroWashV4(input.positionWS, geomNormalWS);
                    if (camDist > 24.0)
                    {
                        normalTS = UnpackNormalScale(SAMPLE_TEXTURE2D_GRAD(_BumpMap, sampler_BumpMap, surfUV, duvdx, duvdy), effectiveBump);
                    }
                    else
                    {
                        float2 uvA, uvB; uint qA, qB; half wA, wB;
                        BranchComputeDualStochasticParamsV4(surfUV, macroWash.b, uvA, uvB, qA, qB, wA, wB);
                        half3 nA = BranchRot90NormalTS(UnpackNormalScale(SAMPLE_TEXTURE2D_GRAD(_BumpMap, sampler_BumpMap, uvA, BranchRot90UV(duvdx, qA), BranchRot90UV(duvdy, qA)), effectiveBump), qA);
                        half3 nB = BranchRot90NormalTS(UnpackNormalScale(SAMPLE_TEXTURE2D_GRAD(_BumpMap, sampler_BumpMap, uvB, BranchRot90UV(duvdx * 1.13, qB), BranchRot90UV(duvdy * 1.13, qB)), effectiveBump), qB);
                        normalTS = normalize(half3(nA.xy * wA + nB.xy * wB, max(nA.z * wA + nB.z * wB, 0.14h)));
                    }
                #elif defined(_ANTI_TILE_STRIP)
                    half2 unusedCellVar;
                    float2 stripUV = BranchAntiTileStripUV(surfUV, _StripCellTiles.xy, _StripMirrorU, unusedCellVar);
                    normalTS = UnpackNormalScale(SAMPLE_TEXTURE2D_GRAD(_BumpMap, sampler_BumpMap, stripUV, ddx(surfUV), ddy(surfUV)), effectiveBump);
                #else
                    normalTS = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, surfUV), effectiveBump);
                #endif

                #if defined(_WORLD_UV_WALL) || defined(_WORLD_UV_GROUND)
                    normalWS = BranchApplyWorldWallNormal(geomNormalWS, normalTS);
                #else
                    half3 bitangentWS = input.tangentWS.w * cross(input.normalWS, input.tangentWS.xyz);
                    normalWS = TransformTangentToWorld(normalTS, half3x3(input.tangentWS.xyz, bitangentWS, input.normalWS));
                #endif
            #endif
                return half4(NormalizeNormalPerPixel(normalWS), 0.0h);
            }
            ENDHLSL
        }

        // =====================================================================
        // PASS 5: Meta (Editor Lightmap Bake Only - accurate warm Manila GI bounce)
        // =====================================================================
        Pass
        {
            Name "Meta"
            Tags { "LightMode" = "Meta" }

            Cull Off

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex EnvMetaVert
            #pragma fragment EnvMetaFrag

            #pragma shader_feature_local _ALPHATEST_ON
            #pragma shader_feature_local _WORLD_UV_GROUND
            #pragma shader_feature_local _WORLD_UV_WALL
            #pragma shader_feature_local _LAYER_BLEND
            #pragma shader_feature EDITOR_VISUALIZATION

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/MetaInput.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
            #if defined(_WORLD_UV_WALL)
                float3 normalOS   : NORMAL;
            #endif
                float2 uv0        : TEXCOORD0;
                float2 uv1        : TEXCOORD1;
                float2 uv2        : TEXCOORD2;
                half4  color      : COLOR;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv         : TEXCOORD0;
                half4  color      : TEXCOORD1;
            #if defined(_WORLD_UV_WALL)
                float3 positionWS : TEXCOORD2;
                half3  normalWS   : TEXCOORD3;
            #endif
            #ifdef EDITOR_VISUALIZATION
                float2 VizUV      : TEXCOORD4;
                float4 LightCoord : TEXCOORD5;
            #endif
            };

            Varyings EnvMetaVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                output.positionCS = MetaVertexPosition(input.positionOS, input.uv1, input.uv2, unity_LightmapST, unity_DynamicLightmapST);
            #if defined(_WORLD_UV_GROUND)
                float3 posWS = TransformObjectToWorld(input.positionOS.xyz);
                output.uv = posWS.xz * _WorldTileScale;
            #else
                output.uv = TRANSFORM_TEX(input.uv0, _BaseMap);
            #endif
            #if defined(_WORLD_UV_WALL)
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                output.normalWS   = half3(TransformObjectToWorldNormal(input.normalOS));
            #endif
                output.color = input.color;
            #ifdef EDITOR_VISUALIZATION
                UnityEditorVizData(input.positionOS.xyz, input.uv0, input.uv1, input.uv2, output.VizUV, output.LightCoord);
            #endif
                return output;
            }

            half4 EnvMetaFrag(Varyings input) : SV_TARGET
            {
            #if defined(_WORLD_UV_WALL)
                float2 surfUV = BranchComputeWorldWallUV(input.positionWS, NormalizeNormalPerPixel(input.normalWS), _WorldTileScale);
            #else
                float2 surfUV = input.uv;
            #endif
                half4 baseTex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, surfUV);
            #if defined(_ALPHATEST_ON)
                clip(baseTex.a * _BaseColor.a - _Cutoff);
            #endif
                half unpaintedWhite = step(0.99h, min(input.color.r, min(input.color.g, input.color.b)));
                half vColR = input.color.r * (1.0h - unpaintedWhite);
                half vColG = input.color.g * (1.0h - unpaintedWhite);

                half3 albedo = baseTex.rgb * _BaseColor.rgb;
            #if defined(_LAYER_BLEND)
                #if defined(_WORLD_UV_GROUND)
                if (_SoilBaseCoverage > 0.01h)
                {
                    half defaultWear = saturate(1.0h - _SoilBaseCoverage);
                    half wearPaint   = lerp(input.color.r, defaultWear, unpaintedWhite);
                    float2 peelUV    = surfUV * _PeelMap_ST.xy + _PeelMap_ST.zw;
                    half4 stoneRGBA  = SAMPLE_TEXTURE2D_LOD(_PeelMap, sampler_PeelMap, peelUV, 0.0);
                    half approxStone = saturate(wearPaint * _PeelStrength * 0.85h) * smoothstep(0.10h, 0.35h, stoneRGBA.a);
                    albedo = lerp(albedo, stoneRGBA.rgb * _PeelTint.rgb, approxStone);
                }
                else
                #endif
                {
                    half peelWeight = saturate(vColR * _PeelStrength);
                    if (peelWeight > 0.01h)
                    {
                        float2 peelUV = surfUV * _PeelMap_ST.xy + _PeelMap_ST.zw;
                        half3 peelAlbedo = SAMPLE_TEXTURE2D_LOD(_PeelMap, sampler_PeelMap, peelUV, 0.0).rgb * _PeelTint.rgb;
                        albedo = lerp(albedo, peelAlbedo, smoothstep(0.35h, 0.65h, peelWeight));
                    }
                }
            #endif
                albedo = lerp(albedo, albedo * _ZoneTintColor.rgb, _TintStrength) * _GroundValueScale;
                albedo = lerp(albedo, albedo * _GrimeColor.rgb, saturate(vColG * _GrimeStrength));

                MetaInput metaInput = (MetaInput)0;
                metaInput.Albedo = albedo;
                metaInput.Emission = 0.0h;
            #ifdef EDITOR_VISUALIZATION
                metaInput.VizUV = input.VizUV;
                metaInput.LightCoord = input.LightCoord;
            #endif
                return MetaFragment(metaInput);
            }
            ENDHLSL
        }
    }

    FallBack "Hidden/Universal Render Pipeline/FallbackError"
}
