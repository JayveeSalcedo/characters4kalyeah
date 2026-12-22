Shader "BRANCH/Env/Foliage"
{
    Properties
    {
        [MainTexture] _BaseMap("Canopy Leaf Cluster Atlas RGBA", 2D) = "white" {}
        [Normal]      _BumpMap("Small Leaf Normal Map OpenGL", 2D) = "bump" {}
        _BumpScale("Subtle Leaf Normal Blend", Range(0, 1)) = 0.26
        [MainColor]   _BaseColor("Canopy Mid Color", Color) = (0.96, 0.97, 0.93, 1)
        _CoreTint("Shaded Core Canopy Emerald Teal Tint", Color) = (0.24, 0.42, 0.40, 1)
        _CrownTint("Sunlit Crown Olive Gold Rim Tint", Color) = (0.98, 0.89, 0.54, 1)
        _ShadowFloorColor("Cool Foliage Shadow Fill", Color) = (0.22, 0.34, 0.48, 1)
        _ShadowFloorStrength("Shadow Fill Strength", Range(0, 1)) = 0.28
        _AOFloor("Canopy Core AO Floor", Range(0.25, 1.0)) = 0.42
        _CrownLift("Crown Sun Translucency Lift", Range(0, 0.8)) = 0.32

        [Header(Vertex Wind Shared Across All Passes)]
        _WindSpeed("Wind Frequency", Range(0, 6)) = 1.65
        _WindAmplitude("Wind Amplitude Meters", Range(0, 0.2)) = 0.04

        [Header(Alpha Cutout Leaf Cards and Spherical Normals)]
        [Toggle(_ALPHATEST_ON)] _AlphaClip("Alpha Clipping Leaf Cards", Float) = 1.0
        _Cutoff("Alpha Cutoff", Range(0, 1)) = 0.45
        [Toggle] _FlipBackfaceNormal("Flip Backface Normal Off for Spherical", Float) = 0.0
        [Enum(UnityEngine.Rendering.CullMode)] _Cull("Cull Mode Off for Cards", Float) = 0.0

        [HideInInspector][NoScaleOffset] unity_Lightmaps("unity_Lightmaps", 2DArray) = "" {}
        [HideInInspector][NoScaleOffset] unity_LightmapsInd("unity_LightmapsInd", 2DArray) = "" {}
        [HideInInspector][NoScaleOffset] unity_ShadowMasks("unity_ShadowMasks", 2DArray) = "" {}
    }

    SubShader
    {
        Tags
        {
            "RenderPipeline" = "UniversalPipeline"
            "RenderType" = "TransparentCutout"
            "Queue" = "AlphaTest"
            "IgnoreProjector" = "True"
        }
        LOD 200

        HLSLINCLUDE
        #include "Includes/BranchCommon.hlsl"

        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        TEXTURE2D(_BumpMap); SAMPLER(sampler_BumpMap);

        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            half4  _BaseColor;
            half4  _CoreTint;
            half4  _CrownTint;
            half4  _ShadowFloorColor;
            half   _BumpScale;
            half   _ShadowFloorStrength;
            half   _AOFloor;
            half   _CrownLift;
            float  _WindSpeed;
            float  _WindAmplitude;
            half   _Cutoff;
            half   _FlipBackfaceNormal;
        CBUFFER_END

        // Shared Foliage Wind Displacement (R=WindWeight, G=ClusterPhase)
        float3 DisplaceFoliageOS(float3 positionOS, half windWeight, half clusterPhase)
        {
            float3 posWS = TransformObjectToWorld(positionOS);
            float phase = float(clusterPhase) * 6.2831853 + posWS.x * 0.45 + posWS.z * 0.45;
            float sway = sin(_Time.y * _WindSpeed + phase) * _WindAmplitude * float(windWeight);
            float swayZ = cos(_Time.y * (_WindSpeed * 0.77) + phase) * (_WindAmplitude * 0.6) * float(windWeight);
            return positionOS + float3(sway, 0.0, swayZ);
        }

        void FoliageAlphaClip(float2 uv)
        {
        #if defined(_ALPHATEST_ON)
            half a = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, uv).a * _BaseColor.a;
            clip(a - _Cutoff);
        #endif
        }
        ENDHLSL

        // =====================================================================
        // PASS 1: UniversalForward
        // =====================================================================
        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }

            ZWrite On
            AlphaToMask On
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex FoliageVert
            #pragma fragment FoliageFrag

            #pragma shader_feature_local _ALPHATEST_ON

            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile _ EVALUATE_SH_MIXED EVALUATE_SH_VERTEX
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile _ LIGHTMAP_SHADOW_MIXING
            #pragma multi_compile _ SHADOWS_SHADOWMASK
            #pragma multi_compile _ DIRLIGHTMAP_COMBINED
            #pragma multi_compile _ LIGHTMAP_ON
            #pragma multi_compile _ USE_LEGACY_LIGHTMAPS
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/ProbeVolumeVariants.hlsl"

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
                half4  color            : COLOR; // R=Wind, G=Phase, B=CrownRim, A=CoreAO
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS      : SV_POSITION;
                float2 uv              : TEXCOORD0;
                float3 positionWS      : TEXCOORD1;
                half3  normalWS        : TEXCOORD2;
                half4  color           : TEXCOORD3;
            #ifdef _ADDITIONAL_LIGHTS_VERTEX
                half4  fogAndVertLight : TEXCOORD4;
            #else
                half   fogFactor       : TEXCOORD4;
            #endif
                DECLARE_LIGHTMAP_OR_SH(staticLightmapUV, vertexSH, 5);
            #ifdef USE_APV_PROBE_OCCLUSION
                float4 probeOcclusion  : TEXCOORD6;
            #endif
            #if defined(REQUIRES_VERTEX_SHADOW_COORD_INTERPOLATOR)
                float4 shadowCoord     : TEXCOORD7;
            #endif
                half4  tangentWS       : TEXCOORD8;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings FoliageVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 displacedOS = DisplaceFoliageOS(input.positionOS.xyz, input.color.r, input.color.g);
                VertexPositionInputs posInputs = GetVertexPositionInputs(displacedOS);
                VertexNormalInputs normInputs  = GetVertexNormalInputs(input.normalOS, input.tangentOS);
                float3 normalWS = normInputs.normalWS;

                output.positionCS = posInputs.positionCS;
                output.positionWS = posInputs.positionWS;
                output.normalWS   = half3(normalWS);
                real sign = input.tangentOS.w * GetOddNegativeScale();
                output.tangentWS  = half4(normInputs.tangentWS, sign);
                output.uv         = TRANSFORM_TEX(input.uv, _BaseMap);
                output.color      = input.color;

                half fogFactor = 0.0h;
            #if !defined(_FOG_FRAGMENT)
                fogFactor = ComputeFogFactor(posInputs.positionCS.z);
            #endif
            #ifdef _ADDITIONAL_LIGHTS_VERTEX
                half3 vertexLight = VertexLighting(posInputs.positionWS, normalWS);
                output.fogAndVertLight = half4(fogFactor, vertexLight);
            #else
                output.fogFactor = fogFactor;
            #endif

                OUTPUT_LIGHTMAP_UV(input.staticLightmapUV, unity_LightmapST, output.staticLightmapUV);
                OUTPUT_SH4(posInputs.positionWS, normalWS, GetWorldSpaceNormalizeViewDir(posInputs.positionWS), output.vertexSH, output.probeOcclusion);

            #if defined(REQUIRES_VERTEX_SHADOW_COORD_INTERPOLATOR)
                output.shadowCoord = GetShadowCoord(posInputs);
            #endif
                return output;
            }

            half4 FoliageFrag(Varyings input, bool isFrontFace : SV_IsFrontFace) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half4 baseTex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv);
                half outAlpha = 1.0h;
            #if defined(_ALPHATEST_ON)
                // Derivative-rescaled coverage alpha for hardware MSAA AlphaToMask (crisp small leaflets, zero fringe!)
                half rawAlpha = baseTex.a * _BaseColor.a;
                half alphaAA  = (rawAlpha - _Cutoff) / max(half(fwidth(rawAlpha)), 0.002h) + 0.5h;
                clip(alphaAA - 0.15h);
                outAlpha = saturate(alphaAA);
            #endif
                // Preserve Blender 5.3 transferred spherical normals; blend optional small-leaf relief gently!
                half flipSign = (!isFrontFace && _FlipBackfaceNormal > 0.5h) ? -1.0h : 1.0h;
                half3 sphereNormalWS = NormalizeNormalPerPixel(input.normalWS * flipSign);
                half3 normalWS = sphereNormalWS;
                if (_BumpScale > 0.001h)
                {
                    half3 leafN = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, input.uv), 1.0h);
                    half3 bitangentWS = input.tangentWS.w * cross(input.normalWS, input.tangentWS.xyz);
                    half3 perturbedWS = TransformTangentToWorld(leafN, half3x3(input.tangentWS.xyz, bitangentWS, input.normalWS)) * flipSign;
                    normalWS = NormalizeNormalPerPixel(lerp(sphereNormalWS, NormalizeNormalPerPixel(perturbedWS), saturate(_BumpScale)));
                }

                // V6 VALORANT Painterly Canopy Diffusion: cool emerald-teal underside -> warm olive-gold sunlit top!
                half crownMask = input.color.b;
                half upFacing  = saturate(normalWS.y * 0.5h + 0.5h);
                half3 albedo   = baseTex.rgb * _BaseColor.rgb;
                albedo = lerp(albedo * _CoreTint.rgb, albedo, saturate(0.38h + crownMask * 0.42h + upFacing * 0.24h));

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

                BRANCH_SAMPLE_BAKED_GI(input, inputData);
                half4 shadowMask = CalculateShadowMask(inputData);

                Light mainLight = GetMainLight(inputData.shadowCoord, inputData.positionWS, shadowMask);
                MixRealtimeAndBakedGI(mainLight, inputData.normalWS, inputData.bakedGI);

                half contactAO = lerp(_AOFloor, 1.0h, input.color.a);
                half atten = mainLight.distanceAttenuation * mainLight.shadowAttenuation;
                half wrapNdl = saturate((dot(inputData.normalWS, mainLight.direction) + 0.45h) / 1.45h);
                half3 direct = mainLight.color * (wrapNdl * atten);

                // Sunlit golden crown translucency + back-lit scatter
                half backLit = saturate(dot(-inputData.viewDirectionWS, mainLight.direction) * 0.5h + 0.5h);
                half sunFacing = saturate(dot(inputData.normalWS, mainLight.direction) * 0.5h + 0.5h);
                half3 crownGlow = _CrownTint.rgb * (crownMask * max(sunFacing, backLit * 0.7h) * _CrownLift * atten);

                half3 addDiff = inputData.vertexLighting;
            #if defined(_ADDITIONAL_LIGHTS)
                uint pixelLightCount = GetAdditionalLightsCount();
                #if USE_CLUSTER_LIGHT_LOOP
                [loop] for (uint lightIndex = 0u; lightIndex < min(URP_FP_DIRECTIONAL_LIGHTS_COUNT, MAX_VISIBLE_LIGHTS); lightIndex++)
                {
                    Light addL = GetAdditionalLight(lightIndex, inputData.positionWS, shadowMask);
                    addDiff += addL.color * (saturate(dot(inputData.normalWS, addL.direction)) * addL.distanceAttenuation * addL.shadowAttenuation);
                }
                #endif
                LIGHT_LOOP_BEGIN(pixelLightCount)
                    Light addL = GetAdditionalLight(lightIndex, inputData.positionWS, shadowMask);
                    addDiff += addL.color * (saturate(dot(inputData.normalWS, addL.direction)) * addL.distanceAttenuation * addL.shadowAttenuation);
                LIGHT_LOOP_END
            #endif

                half3 shadowFill = _ShadowFloorColor.rgb * _ShadowFloorStrength;
                half3 indirect = max(inputData.bakedGI, shadowFill) * contactAO;

                half3 finalRGB = albedo * (direct + addDiff + indirect) + crownGlow;
                finalRGB = BranchApplyHeightFog(finalRGB, input.positionWS);
                return half4(finalRGB, outAlpha);
            }
            ENDHLSL
        }

        // =====================================================================
        // PASS 2: ShadowCaster (Shared Wind Displacement + Clip)
        // =====================================================================
        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }

            ZWrite On
            ZTest LEqual
            ColorMask 0
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex FoliageShadowVert
            #pragma fragment FoliageShadowFrag

            #pragma shader_feature_local _ALPHATEST_ON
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
                half4  color      : COLOR;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
            #if defined(_ALPHATEST_ON)
                float2 uv         : TEXCOORD0;
            #endif
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            Varyings FoliageShadowVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);

                float3 displacedOS = DisplaceFoliageOS(input.positionOS.xyz, input.color.r, input.color.g);
                float3 positionWS  = TransformObjectToWorld(displacedOS);
                float3 normalWS    = TransformObjectToWorldNormal(input.normalOS);
            #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                float3 lightDirWS = normalize(_LightPosition - positionWS);
            #else
                float3 lightDirWS = _LightDirection;
            #endif
                output.positionCS = ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(positionWS, normalWS, lightDirWS)));
            #if defined(_ALPHATEST_ON)
                output.uv = TRANSFORM_TEX(input.uv, _BaseMap);
            #endif
                return output;
            }

            half4 FoliageShadowFrag(Varyings input) : SV_TARGET
            {
                UNITY_SETUP_INSTANCE_ID(input);
            #if defined(_ALPHATEST_ON)
                FoliageAlphaClip(input.uv);
            #endif
                return 0;
            }
            ENDHLSL
        }

        // =====================================================================
        // PASS 3: DepthOnly (Shared Wind Displacement + Clip)
        // =====================================================================
        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }

            ZWrite On
            ColorMask R
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex FoliageDepthVert
            #pragma fragment FoliageDepthFrag

            #pragma shader_feature_local _ALPHATEST_ON
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv         : TEXCOORD0;
                half4  color      : COLOR;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
            #if defined(_ALPHATEST_ON)
                float2 uv         : TEXCOORD0;
            #endif
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings FoliageDepthVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 displacedOS = DisplaceFoliageOS(input.positionOS.xyz, input.color.r, input.color.g);
                output.positionCS = TransformObjectToHClip(displacedOS);
            #if defined(_ALPHATEST_ON)
                output.uv = TRANSFORM_TEX(input.uv, _BaseMap);
            #endif
                return output;
            }

            half FoliageDepthFrag(Varyings input) : SV_TARGET
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
            #if defined(_ALPHATEST_ON)
                FoliageAlphaClip(input.uv);
            #endif
                return input.positionCS.z;
            }
            ENDHLSL
        }

        // =====================================================================
        // PASS 4: DepthNormals
        // =====================================================================
        Pass
        {
            Name "DepthNormals"
            Tags { "LightMode" = "DepthNormals" }

            ZWrite On
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex FoliageDNVert
            #pragma fragment FoliageDNFrag

            #pragma shader_feature_local _ALPHATEST_ON
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                float2 uv         : TEXCOORD0;
                half4  color      : COLOR;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                half3  normalWS   : TEXCOORD0;
            #if defined(_ALPHATEST_ON)
                float2 uv         : TEXCOORD1;
            #endif
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings FoliageDNVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                float3 displacedOS = DisplaceFoliageOS(input.positionOS.xyz, input.color.r, input.color.g);
                output.positionCS = TransformObjectToHClip(displacedOS);
                output.normalWS = half3(TransformObjectToWorldNormal(input.normalOS));
            #if defined(_ALPHATEST_ON)
                output.uv = TRANSFORM_TEX(input.uv, _BaseMap);
            #endif
                return output;
            }

            half4 FoliageDNFrag(Varyings input, bool isFrontFace : SV_IsFrontFace) : SV_TARGET
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
            #if defined(_ALPHATEST_ON)
                FoliageAlphaClip(input.uv);
            #endif
                half flipSign = (!isFrontFace && _FlipBackfaceNormal > 0.5h) ? -1.0h : 1.0h;
                return half4(NormalizeNormalPerPixel(input.normalWS * flipSign), 0.0h);
            }
            ENDHLSL
        }

        // =====================================================================
        // PASS 5: Meta
        // =====================================================================
        Pass
        {
            Name "Meta"
            Tags { "LightMode" = "Meta" }

            Cull Off

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex FoliageMetaVert
            #pragma fragment FoliageMetaFrag

            #pragma shader_feature_local _ALPHATEST_ON
            #pragma shader_feature EDITOR_VISUALIZATION
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/MetaInput.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv0        : TEXCOORD0;
                float2 uv1        : TEXCOORD1;
                float2 uv2        : TEXCOORD2;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv         : TEXCOORD0;
            #ifdef EDITOR_VISUALIZATION
                float2 VizUV      : TEXCOORD1;
                float4 LightCoord : TEXCOORD2;
            #endif
            };

            Varyings FoliageMetaVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                output.positionCS = MetaVertexPosition(input.positionOS, input.uv1, input.uv2, unity_LightmapST, unity_DynamicLightmapST);
                output.uv = TRANSFORM_TEX(input.uv0, _BaseMap);
            #ifdef EDITOR_VISUALIZATION
                UnityEditorVizData(input.positionOS.xyz, input.uv0, input.uv1, input.uv2, output.VizUV, output.LightCoord);
            #endif
                return output;
            }

            half4 FoliageMetaFrag(Varyings input) : SV_TARGET
            {
                half4 baseTex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv);
            #if defined(_ALPHATEST_ON)
                clip(baseTex.a * _BaseColor.a - _Cutoff);
            #endif
                MetaInput metaInput = (MetaInput)0;
                metaInput.Albedo = baseTex.rgb * _BaseColor.rgb;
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
