Shader "BRANCH/Env/WaterV3"
{
    Properties
    {
        [Header(Twilight Manila Water Core and Shallow Basin Tint)]
        _DeepColor("Deep Twilight Teal Core", Color) = (0.047, 0.196, 0.302, 1)
        _ShallowColor("Shallow Teal Basin Tint VColor G", Color) = (0.106, 0.325, 0.416, 1)
        _HorizonSheenColor("Cool Twilight Sky Reflection Tint", Color) = (0.55, 0.68, 0.84, 1)
        _FoamColor("Edge Contact Foam Color", Color) = (0.94, 0.91, 0.86, 1)

        [Header(Sky Cubemap Fresnel Reflection Zero Depth Copies)]
        [Toggle(_USE_CUSTOM_CUBEMAP)] _UseCustomCubemap("Use Explicit Sky Cubemap", Float) = 0.0
        [NoScaleOffset] _SkyCubemap("Manila Sunset HDR Cubemap", Cube) = "" {}
        _ReflectStrength("Fresnel Sky Reflection Strength", Range(0.0, 1.5)) = 0.85
        _MaxReflectBlend("Max Grazing Reflection Cap", Range(0.15, 0.48)) = 0.46
        _FresnelBias("Water Base Reflectance F0", Range(0.02, 0.20)) = 0.04
        _FresnelPower("Fresnel Grazing Power", Range(1.5, 6.0)) = 4.2
        _WaterRoughness("Base Water Roughness", Range(0.04, 0.45)) = 0.08
        _SunSpecIntensity("Golden Sun Micro Glint Strength", Range(0.0, 2.5)) = 1.05

        [Header(Domain Warped Anti Chevron Ripples fwidth AA Safe)]
        _RippleScaleA("Primary Swell Scale", Float) = 2.05
        _RippleScaleB("Secondary Chop Scale", Float) = 3.45
        _RippleSpeedA("Primary Scroll XY", Vector) = (0.28, 0.19, 0, 0)
        _RippleSpeedB("Secondary Scroll XY", Vector) = (-0.21, 0.31, 0, 0)
        _RippleStrength("Ripple Normal Strength", Range(0.0, 0.55)) = 0.26
        _DomainWarpAmp("Anti Chevron Domain Warp Amplitude", Range(0.0, 3.0)) = 1.45

        [Header(Vertex Color Foam R and Contact Shadow AO A)]
        _FoamStrength("Edge Foam Strength VColor R", Range(0.0, 1.5)) = 0.65
        _FoamScale("Edge Foam Breakup Scale", Float) = 3.2
        _AOFloor("Under Bridge or Rim AO Floor", Range(0.25, 1.0)) = 0.42
        _ShadowFloorColor("Open Shadow Indigo Fill", Color) = (0.22, 0.30, 0.48, 1)
        _ShadowFloorStrength("Shadow Fill Strength", Range(0.0, 1.0)) = 0.32
    }

    SubShader
    {
        // V4.1 Reflective Dusk Water for Estero Canal, A Site Fountain & Manila Bay:
        // Strict <= 0.48 grazing Fresnel cap + deep #0A243B twilight-teal optical absorption kills
        // yellow-custard sky washout; crisp wave-crest shading + sunlit micro-glints + 6-ALU domain warp!
        // ZERO _CameraDepthTexture copies, ZERO _CameraOpaqueTexture copies, 100% SRP Batcher compatible!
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

        TEXTURECUBE(_SkyCubemap); SAMPLER(sampler_SkyCubemap);

        // Identical UnityPerMaterial CBUFFER across ALL 3 passes -> 100% SRP Batcher compatible!
        CBUFFER_START(UnityPerMaterial)
            half4  _DeepColor;
            half4  _ShallowColor;
            half4  _HorizonSheenColor;
            half4  _FoamColor;
            half4  _ShadowFloorColor;
            float4 _RippleSpeedA;
            float4 _RippleSpeedB;
            half   _ReflectStrength;
            half   _MaxReflectBlend;
            half   _FresnelBias;
            half   _FresnelPower;
            half   _WaterRoughness;
            half   _SunSpecIntensity;
            float  _RippleScaleA;
            float  _RippleScaleB;
            half   _RippleStrength;
            float  _DomainWarpAmp;
            half   _FoamStrength;
            float  _FoamScale;
            half   _AOFloor;
            half   _ShadowFloorStrength;
        CBUFFER_END

        // V4.1 Domain-Warped Anti-Chevron Water Ripples + Distance Manila Bay Swell (fwidth AA-safe!)
        half3 BranchComputeWaterNormalWS(float3 posWS, half3 baseNormalWS, out half rippleCrest)
        {
            float2 xz = posWS.xz;
            float t = _Time.y;

            // 6-ALU low-frequency world-space domain warp kills periodic Manila Bay zigzag chevrons!
            float2 warp = float2(sin(xz.y * 0.09 + t * 0.12), cos(xz.x * 0.08 - t * 0.10)) * _DomainWarpAmp;
            float2 wPos = xz + warp;

            float foot = max(length(fwidth(xz)), 0.0001);
            half attenA = half(saturate(1.0 - smoothstep(0.08, 0.52, foot * _RippleScaleA)));
            half attenB = half(saturate(1.0 - smoothstep(0.08, 0.48, foot * _RippleScaleB)));

            // Layer A: domain-warped primary cross-swell
            float2 pA1 = wPos * _RippleScaleA + _RippleSpeedA.xy * t;
            float2 pA2 = float2(wPos.x * 0.78 - wPos.y * 0.62, wPos.x * 0.62 + wPos.y * 0.78) * (_RippleScaleA * 1.27) - _RippleSpeedA.yx * (t * 0.83);
            half dxA = half(cos(pA1.x + sin(pA1.y * 0.85)) * 0.55 + cos(pA2.x - cos(pA2.y * 0.92)) * 0.45);
            half dzA = half(cos(pA1.y - sin(pA1.x * 0.91)) * 0.55 - sin(pA2.y + sin(pA2.x * 0.87)) * 0.45);

            // Layer B: domain-warped fine surface chop
            float2 pB1 = float2(wPos.x * 0.86 + wPos.y * 0.51, -wPos.x * 0.51 + wPos.y * 0.86) * _RippleScaleB + _RippleSpeedB.xy * t;
            float2 pB2 = float2(wPos.x * 0.43 - wPos.y * 0.90, wPos.x * 0.90 + wPos.y * 0.43) * (_RippleScaleB * 1.31) + _RippleSpeedB.yx * (t * 0.74);
            half dxB = half(cos(pB1.x + cos(pB1.y)) * 0.52 - sin(pB2.x + sin(pB2.y)) * 0.48);
            half dzB = half(-sin(pB1.y + sin(pB1.x)) * 0.52 + cos(pB2.y - cos(pB2.x)) * 0.48);

            // Far Manila Bay long-wavelength ocean swell (0.22 m^-1) blends in smoothly beyond 32m!
            float camDist = length(_WorldSpaceCameraPos - posWS);
            half distSwellT = half(saturate((camDist - 32.0) * (1.0 / 50.0)));
            float2 pFar = wPos * 0.22 + float2(t * 0.14, -t * 0.11);
            half dxFar = half(cos(pFar.x + sin(pFar.y * 0.75)) * 0.65);
            half dzFar = half(sin(pFar.y - cos(pFar.x * 0.82)) * 0.65);

            half2 nearGrad = half2(dxA, dzA) * attenA + half2(dxB, dzB) * (attenB * 0.68h);
            half2 farGrad  = half2(dxFar, dzFar) * 0.75h;
            half2 grad = lerp(nearGrad, farGrad, distSwellT) * max(_RippleStrength, 0.20h);

            rippleCrest = saturate((dxA * 0.60h + dzB * 0.40h) * 0.35h * attenA + 0.5h);
            return NormalizeNormalPerPixel(baseNormalWS + half3(-grad.x, 0.0h, -grad.y));
        }
        ENDHLSL

        // =====================================================================
        // PASS 1: UniversalForward
        // =====================================================================
        Pass
        {
            Name "WaterForward"
            Tags { "LightMode" = "UniversalForward" }

            ZWrite On
            Cull Back

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex WaterVert
            #pragma fragment WaterFrag

            #pragma shader_feature_local _USE_CUSTOM_CUBEMAP

            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ EVALUATE_SH_MIXED EVALUATE_SH_VERTEX
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile _ SHADOWS_SHADOWMASK
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/ProbeVolumeVariants.hlsl"

            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "Includes/BranchCommon.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                float2 uv         : TEXCOORD0;
                half4  color      : COLOR; // R = Edge Foam, G = Shallow Basin, A = Bridge/Rim Contact AO
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS     : SV_POSITION;
                float3 positionWS     : TEXCOORD0;
                half3  normalWS       : TEXCOORD1;
                half4  color          : TEXCOORD2;
                DECLARE_LIGHTMAP_OR_SH(staticLightmapUV, vertexSH, 3);
            #ifdef USE_APV_PROBE_OCCLUSION
                float4 probeOcclusion : TEXCOORD4;
            #endif
            #if defined(REQUIRES_VERTEX_SHADOW_COORD_INTERPOLATOR)
                float4 shadowCoord    : TEXCOORD5;
            #endif
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings WaterVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);

                VertexPositionInputs posInputs = GetVertexPositionInputs(input.positionOS.xyz);
                float3 normalWS = TransformObjectToWorldNormal(input.normalOS);

                output.positionCS = posInputs.positionCS;
                output.positionWS = posInputs.positionWS;
                output.normalWS   = half3(normalWS);
                output.color      = input.color;

                OUTPUT_SH4(posInputs.positionWS, normalWS, GetWorldSpaceNormalizeViewDir(posInputs.positionWS), output.vertexSH, output.probeOcclusion);

            #if defined(REQUIRES_VERTEX_SHADOW_COORD_INTERPOLATOR)
                output.shadowCoord = GetShadowCoord(posInputs);
            #endif
                return output;
            }

            half4 WaterFrag(Varyings input) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half3 baseNormalWS = NormalizeNormalPerPixel(input.normalWS);
                half rippleCrest;
                half3 normalWS = BranchComputeWaterNormalWS(input.positionWS, baseNormalWS, rippleCrest);

                // 4-ALU Geometric Specular AA on perturbed water normal -> silky smooth glints at all angles!
                half roughness = BranchApplySpecularAA(_WaterRoughness, normalWS);
                half smoothness = saturate(1.0h - roughness);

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

                BRANCH_SAMPLE_BAKED_GI(input, inputData);
                half4 shadowMask = CalculateShadowMask(inputData);

                Light mainLight = GetMainLight(inputData.shadowCoord, inputData.positionWS, shadowMask);
                half atten = mainLight.distanceAttenuation * mainLight.shadowAttenuation;

                // 1. Deep twilight-teal optical absorption core (#0A243B -> #164258) with crisp wave-crest contrast!
                // Guard against unpainted default-white Unity meshes (R=1,G=1,B=1,A=1) turning solid white foam!
                half unpaintedWhite = step(0.99h, min(input.color.r, min(input.color.g, input.color.b)));
                half foamR     = input.color.r * (1.0h - unpaintedWhite);
                half shallowT  = saturate(input.color.g * (1.0h - unpaintedWhite));
                half contactAO = lerp(_AOFloor, 1.0h, lerp(input.color.a, 1.0h, unpaintedWhite));

                // Rich twilight-teal base with visible trough-to-crest wave shading (NEVER flat custard!)
                half3 waterCore = lerp(_DeepColor.rgb, _ShallowColor.rgb, shallowT * 0.72h);
                half  waveContrast = lerp(0.74h, 1.26h, rippleCrest);
                half  ndl = saturate(dot(normalWS, mainLight.direction) * 0.55h + 0.45h);
                half3 shadowFill = max(_ShadowFloorColor.rgb * _ShadowFloorStrength, half3(0.08h, 0.16h, 0.26h));
                half3 diffuseLight = mainLight.color * (ndl * atten * 0.40h) + max(inputData.bakedGI * 0.46h, shadowFill);
                half3 bodyRGB = waterCore * diffuseLight * (contactAO * waveContrast);
                // Keep unmistakable deep twilight-teal optical absorption in shaded canal pockets
                bodyRGB = max(bodyRGB, waterCore * (0.62h * contactAO * waveContrast));

                // 2. Strictly Capped Grazing Sky Fresnel Reflection (<= 0.48! Kills Shot9 yellow-custard washout!)
                half ndv = saturate(dot(normalWS, inputData.viewDirectionWS));
                half fresnel = _FresnelBias + (1.0h - _FresnelBias) * half(pow(max(0.0001, 1.0 - float(ndv)), float(_FresnelPower)));

                half3 reflectVec = reflect(-inputData.viewDirectionWS, normalWS);
                reflectVec.y = max(reflectVec.y, 0.04h);
            #if defined(_USE_CUSTOM_CUBEMAP)
                half mip = PerceptualRoughnessToMipmapLevel(roughness);
                half3 envRefl = SAMPLE_TEXTURECUBE_LOD(_SkyCubemap, sampler_SkyCubemap, reflectVec, mip).rgb;
            #else
                half3 envRefl = GlossyEnvironmentReflection(reflectVec, roughness, 1.0h);
            #endif
                // Soft-knee HDR compression + cool twilight balance in LINEAR space so bright yellow sunset
                // sky cubemap NEVER floods grazing canal water into muddy beige/yellow custard!
                half3 envCompressed = envRefl / (1.0h + envRefl * 1.15h);
                half  envLuma       = dot(envCompressed, half3(0.2126h, 0.7152h, 0.0722h));
                half3 coolRefl      = lerp(half3(envLuma * 0.68h, envLuma * 0.86h, envLuma * 1.18h), envCompressed, 0.35h);
                half  sheenLuma     = dot(_HorizonSheenColor.rgb, half3(0.2126h, 0.7152h, 0.0722h));
                half3 coolSheenTint = lerp(half3(sheenLuma * 0.55h, sheenLuma * 0.82h, sheenLuma * 1.18h), _HorizonSheenColor.rgb, 0.35h);
                half  reflOcc       = lerp(0.45h, 1.0h, contactAO) * lerp(0.55h, 1.0h, atten * 0.65h + 0.35h);
                half3 skySheen      = coolRefl * coolSheenTint * (min(_ReflectStrength, 0.90h) * reflOcc);
                skySheen = min(skySheen, half3(0.32h, 0.42h, 0.56h));

                // Hard <= 0.48 Fresnel blend cap guarantees >= 52% deep twilight-teal water core at ALL grazing angles!
                half reflCap   = min(_MaxReflectBlend, 0.48h);
                half reflBlend = min(fresnel * 0.60h, reflCap);

                // 3. Dual-Lobe Crisp Sunlit Wave Micro-Glints (soft sheen + sparkling wave-crest catchlights!)
                half broadSpec = BranchStylizedBevelSpec(normalWS, mainLight.direction, inputData.viewDirectionWS, smoothness * 0.78h, _SunSpecIntensity * 0.45h);
                half crispSpec = BranchStylizedBevelSpec(normalWS, mainLight.direction, inputData.viewDirectionWS, saturate(smoothness * 0.96h), _SunSpecIntensity * 1.15h);
                half3 sunGlint = min(mainLight.color * ((broadSpec + crispSpec * rippleCrest) * (atten * 0.78h + 0.22h) * contactAO), half3(1.85h, 1.65h, 1.35h));

                half3 waterRGB = lerp(bodyRGB, skySheen, reflBlend) + sunGlint;

                // 4. Crisp Localized Rim/Splash Foam via Vertex Color R (fountain rims, bridge piers, canal walls)
                half foamWeight = saturate(foamR * _FoamStrength);
                if (foamWeight > 0.08h)
                {
                    float2 fPos = input.positionWS.xz * _FoamScale + float2(_Time.y * 0.38, -_Time.y * 0.29);
                    half foamNoise = half(sin(fPos.x + cos(fPos.y * 1.15)) * 0.5 + 0.5) * 0.55h + rippleCrest * 0.45h;
                    half foamEdge = smoothstep(0.42h, 0.82h, foamWeight * 0.90h + foamNoise * 0.28h - 0.10h);
                    half3 litFoam = _FoamColor.rgb * (mainLight.color * (atten * 0.58h) + max(inputData.bakedGI, shadowFill) * 0.78h);
                    waterRGB = lerp(waterRGB, litFoam, foamEdge * min(foamWeight * 0.92h, 0.82h));
                }

                waterRGB = BranchApplyHeightFog(waterRGB, input.positionWS);
                return half4(waterRGB, 1.0h);
            }
            ENDHLSL
        }

        // =====================================================================
        // PASS 2: DepthOnly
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
            #pragma vertex WaterDepthVert
            #pragma fragment WaterDepthFrag

            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            struct Attributes { float4 positionOS : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings   { float4 positionCS : SV_POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID UNITY_VERTEX_OUTPUT_STEREO };

            Varyings WaterDepthVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                return output;
            }

            half WaterDepthFrag(Varyings input) : SV_TARGET
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                return input.positionCS.z;
            }
            ENDHLSL
        }

        // =====================================================================
        // PASS 3: DepthNormals (Raw normalized perturbed world normal)
        // =====================================================================
        Pass
        {
            Name "DepthNormals"
            Tags { "LightMode" = "DepthNormals" }

            ZWrite On
            Cull Back

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex WaterDNVert
            #pragma fragment WaterDNFrag

            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            struct Attributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                half3  normalWS   : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings WaterDNVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                VertexPositionInputs posInputs = GetVertexPositionInputs(input.positionOS.xyz);
                output.positionCS = posInputs.positionCS;
                output.positionWS = posInputs.positionWS;
                output.normalWS   = half3(TransformObjectToWorldNormal(input.normalOS));
                return output;
            }

            half4 WaterDNFrag(Varyings input) : SV_TARGET
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                half unusedCrest;
                half3 normalWS = BranchComputeWaterNormalWS(input.positionWS, NormalizeNormalPerPixel(input.normalWS), unusedCrest);
                return half4(normalWS, 0.0h);
            }
            ENDHLSL
        }
    }

    FallBack "Hidden/Universal Render Pipeline/FallbackError"
}
