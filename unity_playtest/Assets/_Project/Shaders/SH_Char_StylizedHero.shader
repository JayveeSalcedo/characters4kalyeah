Shader "BRANCH/Char/StylizedHero"
{
    Properties
    {
        [MainTexture] _BaseMap("Hero Albedo 1024 ASTC", 2D) = "white" {}
        [MainColor]   _BaseColor("Base Tint", Color) = (1, 1, 1, 1)

        [Header(Optional Normal Map)]
        [Toggle(_NORMALMAP)] _UseNormalMap("Enable Normal Map", Float) = 0.0
        [Normal] _BumpMap("Normal Map OpenGL", 2D) = "bump" {}
        _BumpScale("Normal Scale", Range(0, 2)) = 1.0

        [Header(Local Player Tight Wall Bayer Fade)]
        [Toggle(_HERO_LOCAL_FADE)] _EnableLocalFade("Enable Local Bayer Fade", Float) = 1.0

        [Header(Matte Stylized Wrap and Warm Skin Shadow C01 to C12)]
        _WrapAmount("Matte Diffuse Wrap", Range(0, 0.8)) = 0.38
        _HeroShadowTint("Warm Rose Plum Hero Shadow Tint", Color) = (0.52, 0.38, 0.44, 1)
        _HeroShadowLift("Warm Minimum Shadow GI Lift", Color) = (0.46, 0.41, 0.45, 1)
        _SkinWarmthColor("Warm Skin Terminator Scatter", Color) = (0.92, 0.48, 0.32, 1)
        _SkinWarmthStrength("Warm Skin Scatter Strength", Range(0, 0.5)) = 0.22
        _SoftSpec("Subtle Matte Hair and Shoe Sheen", Range(0, 0.5)) = 0.08

        [Header(Valorant Soft Upper Hemisphere Fresnel Rim)]
        [HDR] _DefaultRimColor("Default Local Rim Color", Color) = (1.0, 0.86, 0.68, 1)
        _RimEdgeLow("Rim Fresnel Start", Range(0.3, 0.85)) = 0.55
        _RimEdgeHigh("Rim Fresnel End", Range(0.6, 1.0)) = 0.92
        _RimPowerNear("Legacy Rim Power Near Unused", Range(1.0, 5.0)) = 2.8
        _RimPowerFar("Legacy Rim Power Far Unused", Range(1.0, 4.0)) = 1.85
        _RimThreshold("Legacy Rim Threshold Unused", Range(0.0, 0.9)) = 0.55
        _RimSoftness("Legacy Rim Softness Unused", Range(0.02, 0.5)) = 0.37
        _RimIntensityNear("Rim Intensity Near Subtle", Range(0.0, 0.6)) = 0.26
        _RimIntensityFar("Rim Intensity Far Tactical", Range(0.0, 0.8)) = 0.42
        _FarBrightnessLift("Far Distance Visibility Lift", Range(0.0, 0.2)) = 0.06

        [Header(RSUV Status Overlay)]
        _StatusColor("Status Effect Tint", Color) = (0.25, 0.72, 1.0, 1)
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

        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        TEXTURE2D(_BumpMap); SAMPLER(sampler_BumpMap);

        // Identical UnityPerMaterial CBUFFER across ALL 4 passes -> 100% SRP Batcher compatible!
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            half4  _BaseColor;
            half4  _HeroShadowTint;
            half4  _HeroShadowLift;
            half4  _SkinWarmthColor;
            half4  _DefaultRimColor;
            half4  _StatusColor;
            half   _BumpScale;
            half   _WrapAmount;
            half   _SkinWarmthStrength;
            half   _SoftSpec;
            half   _RimEdgeLow;
            half   _RimEdgeHigh;
            half   _RimPowerNear;
            half   _RimPowerFar;
            half   _RimThreshold;
            half   _RimSoftness;
            half   _RimIntensityNear;
            half   _RimIntensityFar;
            half   _FarBrightnessLift;
        CBUFFER_END
        ENDHLSL

        // =====================================================================
        // PASS 1: UniversalForward
        // =====================================================================
        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }

            ZWrite On
            Cull Back

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex HeroVert
            #pragma fragment HeroFrag

            #pragma shader_feature_local _NORMALMAP
            #pragma shader_feature_local _HERO_LOCAL_FADE

            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile _ EVALUATE_SH_MIXED EVALUATE_SH_VERTEX
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile _ LIGHTMAP_SHADOW_MIXING
            #pragma multi_compile _ SHADOWS_SHADOWMASK
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/ProbeVolumeVariants.hlsl"

            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Packing.hlsl"
            #include "Includes/BranchCommon.hlsl"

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
                float4 positionCS      : SV_POSITION;
                float2 uv              : TEXCOORD0;
                float3 positionWS      : TEXCOORD1;
                half3  normalWS        : TEXCOORD2;
            #if defined(_NORMALMAP)
                half4  tangentWS       : TEXCOORD3;
            #endif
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
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings HeroVert(Attributes input)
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
                output.uv         = TRANSFORM_TEX(input.uv, _BaseMap);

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

                OUTPUT_SH4(posInputs.positionWS, normInputs.normalWS, GetWorldSpaceNormalizeViewDir(posInputs.positionWS), output.vertexSH, output.probeOcclusion);

            #if defined(REQUIRES_VERTEX_SHADOW_COORD_INTERPOLATOR)
                output.shadowCoord = GetShadowCoord(posInputs);
            #endif
                return output;
            }

            half4 HeroFrag(Varyings input) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                // Unpack V3 Hero RSUV (includes 5-bit tight-wall Bayer fade in b3..7!)
                half3 rimColor; half localFadeAlpha; half rimScale; half hitFlash; half statusOverlay;
                BranchUnpackHeroRSUV(_DefaultRimColor.rgb, rimColor, localFadeAlpha, rimScale, hitFlash, statusOverlay);

                // Local-only Bayer 4x4 screen-door dither (Early-Z stays 100% intact when keyword off!)
            #if defined(_HERO_LOCAL_FADE)
                if (localFadeAlpha < 0.999h)
                    clip(localFadeAlpha - BranchBayer4x4(input.positionCS.xy));
            #endif

                half3 albedo = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv).rgb * _BaseColor.rgb;

                half3 normalWS = input.normalWS;
            #if defined(_NORMALMAP)
                half3 normalTS = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, input.uv), _BumpScale);
                half3 bitangentWS = input.tangentWS.w * cross(input.normalWS, input.tangentWS.xyz);
                normalWS = TransformTangentToWorld(normalTS, half3x3(input.tangentWS.xyz, bitangentWS, input.normalWS));
            #endif
                normalWS = NormalizeNormalPerPixel(normalWS);

                // 4-ALU Kaplanyan / Toksvig Geometric Specular AA on hair, glasses & thin costume rims
                half sheenRough  = BranchApplySpecularAA(0.84h, normalWS);
                half sheenSmooth = saturate(1.0h - sheenRough);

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

                // 1. Matte Stylized Wrap Diffuse + Warm Skin Terminator Preservation (kills ashy/muddy skin!)
                Light mainLight = GetMainLight(inputData.shadowCoord, inputData.positionWS, shadowMask);
                half atten   = mainLight.distanceAttenuation * mainLight.shadowAttenuation;
                half rawNdl  = dot(inputData.normalWS, mainLight.direction);
                half wrapNdl = saturate((rawNdl + _WrapAmount) / (1.0h + _WrapAmount));
                half litTerm = wrapNdl * atten;

                half terminator   = saturate(1.0h - abs(rawNdl * 1.65h)) * saturate(atten * 0.75h + 0.25h);
                half3 warmScatter = _SkinWarmthColor.rgb * (terminator * _SkinWarmthStrength);
                half3 directLight = mainLight.color * lerp(_HeroShadowTint.rgb * 0.42h, half3(1.0h, 1.0h, 1.0h), litTerm) * max(litTerm, 0.18h) + warmScatter;

                half specTerm = BranchStylizedBevelSpec(inputData.normalWS, mainLight.direction, inputData.viewDirectionWS, sheenSmooth, _SoftSpec);
                half3 directSpec = mainLight.color * (specTerm * atten);

                // 2. Additional Lights (Forward + Forward+ _CLUSTER_LIGHT_LOOP)
                half3 addLightSum = inputData.vertexLighting;
            #if defined(_ADDITIONAL_LIGHTS)
                uint pixelLightCount = GetAdditionalLightsCount();
                #if USE_CLUSTER_LIGHT_LOOP
                [loop] for (uint lightIndex = 0u; lightIndex < min(URP_FP_DIRECTIONAL_LIGHTS_COUNT, MAX_VISIBLE_LIGHTS); lightIndex++)
                {
                    Light addL = GetAdditionalLight(lightIndex, inputData.positionWS, shadowMask);
                    half addNdl = saturate((dot(inputData.normalWS, addL.direction) + 0.25h) * 0.8h);
                    addLightSum += addL.color * (addNdl * addL.distanceAttenuation * addL.shadowAttenuation);
                }
                #endif
                LIGHT_LOOP_BEGIN(pixelLightCount)
                    Light addL = GetAdditionalLight(lightIndex, inputData.positionWS, shadowMask);
                    half addNdl = saturate((dot(inputData.normalWS, addL.direction) + 0.25h) * 0.8h);
                    addLightSum += addL.color * (addNdl * addL.distanceAttenuation * addL.shadowAttenuation);
                LIGHT_LOOP_END
            #endif

                // 3. Warm Anti-Alley-Mud Shadow Lift Floor + subtle sky hemisphere readability lift
                half skyHemiLift = saturate(inputData.normalWS.y * 0.35h + 0.65h);
                half3 giFloor = _HeroShadowLift.rgb * lerp(0.96h, 1.12h, skyHemiLift);
                half3 gi = max(inputData.bakedGI, giFloor);

                // 4. V3 Refined VALORANT Upper-Hemisphere Soft Fresnel Rim (ZERO radioactive leg/shorts bleed!)
                half camDist    = half(length(_WorldSpaceCameraPos - inputData.positionWS));
                half distFactor = saturate((camDist - 8.0h) * (1.0h / 32.0h));

                half ndv         = saturate(dot(inputData.normalWS, inputData.viewDirectionWS));
                half rimFresnel  = smoothstep(_RimEdgeLow, _RimEdgeHigh, 1.0h - ndv);
                half upperHemi   = saturate(inputData.normalWS.y * 0.5h + 0.5h);
                half upperWeight = upperHemi * lerp(0.42h, 1.0h, upperHemi);

                // Strict upper cap prevents legacy material intensities or RSUV scale from creating neon outlines
                half rimNearClamped = min(_RimIntensityNear, 0.30h);
                half rimFarClamped  = min(_RimIntensityFar, 0.44h);
                half rimStrength    = min(lerp(rimNearClamped, rimFarClamped, distFactor) * rimScale, 0.46h);

                half3 softRimCol = lerp(rimColor, rimColor * 0.70h + half3(0.30h, 0.27h, 0.23h), 0.30h);
                half3 rimLight   = softRimCol * (rimFresnel * upperWeight * rimStrength);

                half3 farLift = albedo * (_FarBrightnessLift * distFactor);
                half3 color   = albedo * (directLight + addLightSum + gi) + directSpec + rimLight + farLift;

                color = lerp(color, color * _StatusColor.rgb + _StatusColor.rgb * 0.22h, statusOverlay * 0.45h);
                color = lerp(color, half3(1.15h, 1.08h, 0.95h), hitFlash);

                color = BranchApplyHeightFog(color, input.positionWS);
                return half4(color, 1.0h);
            }
            ENDHLSL
        }

        // =====================================================================
        // PASS 2: ShadowCaster (Deliberately skips Bayer dither -> no shadow flicker!)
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
            #pragma vertex HeroShadowVert
            #pragma fragment HeroShadowFrag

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
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            Varyings HeroShadowVert(Attributes input)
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
                return output;
            }

            half4 HeroShadowFrag(Varyings input) : SV_TARGET
            {
                UNITY_SETUP_INSTANCE_ID(input);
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
            #pragma vertex HeroDepthVert
            #pragma fragment HeroDepthFrag

            #pragma shader_feature_local _HERO_LOCAL_FADE
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings HeroDepthVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                return output;
            }

            half HeroDepthFrag(Varyings input) : SV_TARGET
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
            #if defined(_HERO_LOCAL_FADE)
                half3 u0; half localFadeAlpha; half u1; half u2; half u3;
                BranchUnpackHeroRSUV(_DefaultRimColor.rgb, u0, localFadeAlpha, u1, u2, u3);
                if (localFadeAlpha < 0.999h)
                    clip(localFadeAlpha - BranchBayer4x4(input.positionCS.xy));
            #endif
                return input.positionCS.z;
            }
            ENDHLSL
        }

        // =====================================================================
        // PASS 4: DepthNormals (Raw normalized world normal)
        // =====================================================================
        Pass
        {
            Name "DepthNormals"
            Tags { "LightMode" = "DepthNormals" }

            ZWrite On
            Cull Back

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex HeroDepthNormalsVert
            #pragma fragment HeroDepthNormalsFrag

            #pragma shader_feature_local _NORMALMAP
            #pragma shader_feature_local _HERO_LOCAL_FADE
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
            #if defined(_NORMALMAP)
                float2 uv         : TEXCOORD1;
                half4  tangentWS  : TEXCOORD2;
            #endif
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings HeroDepthNormalsVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                VertexNormalInputs normInputs = GetVertexNormalInputs(input.normalOS, input.tangentOS);
                output.normalWS = half3(normInputs.normalWS);
            #if defined(_NORMALMAP)
                output.uv = TRANSFORM_TEX(input.uv, _BaseMap);
                real sign = input.tangentOS.w * GetOddNegativeScale();
                output.tangentWS = half4(normInputs.tangentWS, sign);
            #endif
                return output;
            }

            half4 HeroDepthNormalsFrag(Varyings input) : SV_TARGET
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
            #if defined(_HERO_LOCAL_FADE)
                half3 u0; half localFadeAlpha; half u1; half u2; half u3;
                BranchUnpackHeroRSUV(_DefaultRimColor.rgb, u0, localFadeAlpha, u1, u2, u3);
                if (localFadeAlpha < 0.999h)
                    clip(localFadeAlpha - BranchBayer4x4(input.positionCS.xy));
            #endif
                half3 normalWS = input.normalWS;
            #if defined(_NORMALMAP)
                half3 normalTS = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, input.uv), _BumpScale);
                half3 bitangentWS = input.tangentWS.w * cross(input.normalWS, input.tangentWS.xyz);
                normalWS = TransformTangentToWorld(normalTS, half3x3(input.tangentWS.xyz, bitangentWS, input.normalWS));
            #endif
                return half4(NormalizeNormalPerPixel(normalWS), 0.0h);
            }
            ENDHLSL
        }
    }

    FallBack "Hidden/Universal Render Pipeline/FallbackError"
}
