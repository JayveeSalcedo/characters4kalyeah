Shader "KALYEAH/BLEND Soft Toon URP"
{
    Properties
    {
        [Header(Base Surface)]
        [MainTexture] _BaseMap ("Base Map (Albedo)", 2D) = "white" {}
        [MainColor] _BaseColor ("Base Color", Color) = (1.0, 1.0, 1.0, 1.0)
        [NoScaleOffset] [Normal] _BumpMap ("Normal Map", 2D) = "bump" {}
        _BumpScale ("Normal Scale (Soft Toon)", Range(0.0, 2.0)) = 0.32
        [NoScaleOffset] _RoughnessMap ("Roughness Map (R = Roughness)", 2D) = "black" {}
        _Smoothness ("Smoothness", Range(0.0, 1.0)) = 0.55

        [Header(Slightly Toon Diffuse Ramp)]
        _RampMin ("Diffuse Ramp Min", Range(-1.0, 1.0)) = -0.08
        _RampMax ("Diffuse Ramp Max", Range(-1.0, 1.0)) = 0.24

        [Header(Luminous Chromatic Shadow)]
        _ShadowTint ("Shadow Tint (Cerulean-Lavender)", Color) = (0.48, 0.56, 0.80, 1.0)
        _AmbientInfluence ("Ambient SH Blend", Range(0.0, 1.0)) = 0.55

        [Header(Toon Specular Gloss Band)]
        _SpecColor ("Specular Color", Color) = (1.0, 0.96, 0.88, 1.0)
        _SpecThreshold ("Specular Threshold", Range(0.05, 0.99)) = 0.78
        _SpecSmoothness ("Specular Band Softness", Range(0.005, 0.45)) = 0.12
        _SpecIntensity ("Specular Intensity", Range(0.0, 2.0)) = 0.35

        [Header(Sunlit Fresnel Rim)]
        _RimColor ("Rim Color (Warm Golden)", Color) = (1.0, 0.902, 0.722, 1.0)
        _RimPower ("Rim Power", Range(0.5, 10.0)) = 3.5
        _RimStrength ("Rim Strength", Range(0.0, 2.0)) = 0.28

        [Header(World Y Ground Bounce)]
        _GroundBounceColor ("Ground Bounce Color", Color) = (0.76, 0.66, 0.72, 1.0)
        _GroundHeight ("Ground Bounce Height (m)", Range(0.1, 8.0)) = 1.6
        _GroundBounceStrength ("Ground Bounce Strength", Range(0.0, 1.0)) = 0.14

        [Header(HDR Emission)]
        [NoScaleOffset] _EmissionMap ("Emission Map", 2D) = "white" {}
        [HDR] _EmissionColor ("Emission Color (HDR)", Color) = (0.0, 0.0, 0.0, 1.0)

        [Header(Render State)]
        [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Cull Mode", Float) = 2
    }

    SubShader
    {
        Tags
        {
            "RenderType" = "Opaque"
            "RenderPipeline" = "UniversalPipeline"
            "UniversalMaterialType" = "Lit"
            "IgnoreProjector" = "True"
            "Queue" = "Geometry"
        }
        LOD 300

        // Shared SRP-Batcher-compatible material CBUFFER across all passes
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Packing.hlsl"

        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            half4  _BaseColor;
            half   _BumpScale;
            half   _Smoothness;

            half   _RampMin;
            half   _RampMax;

            half4  _ShadowTint;
            half   _AmbientInfluence;

            half4  _SpecColor;
            half   _SpecThreshold;
            half   _SpecSmoothness;
            half   _SpecIntensity;

            half4  _RimColor;
            half   _RimPower;
            half   _RimStrength;

            half4  _GroundBounceColor;
            float  _GroundHeight;
            half   _GroundBounceStrength;

            half4  _EmissionColor;
        CBUFFER_END
        ENDHLSL

        // =========================================================================
        // PASS 1: UniversalForward — BLEND Slightly-Toon Pixar x Overwatch Shading
        // =========================================================================
        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }

            Blend One Zero
            ZWrite On
            ZTest LEqual
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex VertForward
            #pragma fragment FragForward

            // URP 14 / URP 17 main light & shadow cascades
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH

            // URP 14 / URP 17 additional lights (Forward & Forward+)
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile _ _FORWARD_PLUS

            // Baked GI, shadowmask, fog & GPU instancing
            #pragma multi_compile _ LIGHTMAP_ON
            #pragma multi_compile _ DIRLIGHTMAP_COMBINED
            #pragma multi_compile _ SHADOWS_SHADOWMASK
            #pragma multi_compile _ _MIXED_LIGHTING_SUBTRACTIVE
            #pragma multi_compile_fog
            #pragma multi_compile_instancing

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            TEXTURE2D(_BaseMap);        SAMPLER(sampler_BaseMap);
            TEXTURE2D(_BumpMap);        SAMPLER(sampler_BumpMap);
            TEXTURE2D(_RoughnessMap);   SAMPLER(sampler_RoughnessMap);
            TEXTURE2D(_EmissionMap);    SAMPLER(sampler_EmissionMap);

            struct Attributes
            {
                float4 positionOS       : POSITION;
                float3 normalOS         : NORMAL;
                float4 tangentOS        : TANGENT;
                float2 uv               : TEXCOORD0;
                float2 staticLightmapUV : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS       : SV_POSITION;
                float2 uv               : TEXCOORD0;
                float3 positionWS       : TEXCOORD1;
                half3  normalWS         : TEXCOORD2;
                half3  tangentWS        : TEXCOORD3;
                half3  bitangentWS      : TEXCOORD4;
                half   fogFactor        : TEXCOORD5;
            #if defined(REQUIRES_VERTEX_SHADOW_COORD_INTERPOLATOR)
                float4 shadowCoord      : TEXCOORD6;
            #endif
                DECLARE_LIGHTMAP_OR_SH(lightmapUV, vertexSH, 7);
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings VertForward(Attributes IN)
            {
                Varyings OUT = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_TRANSFER_INSTANCE_ID(IN, OUT);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(OUT);

                VertexPositionInputs posInputs = GetVertexPositionInputs(IN.positionOS.xyz);
                VertexNormalInputs normInputs  = GetVertexNormalInputs(IN.normalOS, IN.tangentOS);

                OUT.positionCS  = posInputs.positionCS;
                OUT.positionWS  = posInputs.positionWS;
                OUT.uv          = TRANSFORM_TEX(IN.uv, _BaseMap);
                OUT.normalWS    = half3(normInputs.normalWS);
                OUT.tangentWS   = half3(normInputs.tangentWS);
                OUT.bitangentWS = half3(normInputs.bitangentWS);
                OUT.fogFactor   = half(ComputeFogFactor(posInputs.positionCS.z));

            #if defined(REQUIRES_VERTEX_SHADOW_COORD_INTERPOLATOR)
                OUT.shadowCoord = GetShadowCoord(posInputs);
            #endif

                OUTPUT_LIGHTMAP_UV(IN.staticLightmapUV, unity_LightmapST, OUT.lightmapUV);
                OUTPUT_SH(OUT.normalWS, OUT.vertexSH);

                return OUT;
            }

            half ComputeToonSpecular(half3 normalWS, half3 lightDirWS, half3 viewDirWS, half smoothness)
            {
                half3 halfDir = SafeNormalize(lightDirWS + viewDirWS);
                half NdotH = saturate(dot(normalWS, halfDir));
                half specPower = lerp(6.0h, 48.0h, smoothness);
                half specRaw = pow(max(NdotH, 1e-4h), specPower);
                half threshold = saturate(_SpecThreshold - smoothness * 0.22h);
                half edgeMin = max(0.0h, threshold - _SpecSmoothness);
                half edgeMax = min(1.0h, threshold + _SpecSmoothness);
                return smoothstep(edgeMin, max(edgeMax, edgeMin + 1e-3h), specRaw);
            }

            half3 EvaluateAdditionalToonLight(
                Light addLight,
                half3 albedo,
                half3 normalWS,
                half3 viewDirWS,
                half smoothness,
                half rampMin,
                half rampMax)
            {
                half NdotL = dot(normalWS, half3(addLight.direction));
                half ramp = smoothstep(rampMin, rampMax, NdotL);
                half atten = addLight.distanceAttenuation * addLight.shadowAttenuation;
                half3 radiance = half3(addLight.color) * atten;

                // Soft-stepped diffuse contribution for shopfront practical point/spot lights
                half3 diffuse = albedo * radiance * ramp;

                // Subtle warm toon specular response
                half specBand = ComputeToonSpecular(normalWS, half3(addLight.direction), viewDirWS, smoothness);
                half specScale = _SpecIntensity * 0.55h * lerp(0.25h, 1.0h, smoothness);
                half3 specular = specBand * _SpecColor.rgb * radiance * specScale * ramp;

                return diffuse + specular;
            }

            half4 FragForward(Varyings IN) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(IN);

                // 1. Base Albedo, Gentle Toon Normal Map & Roughness/Smoothness
                half4 baseSample = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, IN.uv);
                half3 albedo = baseSample.rgb * _BaseColor.rgb;

                half4 packedNormal = SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, IN.uv);
                half3 normalTS = UnpackNormalScale(packedNormal, _BumpScale);
                half3x3 tangentToWorld = half3x3(
                    SafeNormalize(IN.tangentWS),
                    SafeNormalize(IN.bitangentWS),
                    SafeNormalize(IN.normalWS)
                );
                half3 normalWS = SafeNormalize(TransformTangentToWorld(normalTS, tangentToWorld));
                half3 viewDirWS = SafeNormalize(half3(GetWorldSpaceNormalizeViewDir(IN.positionWS)));

                half roughSample = SAMPLE_TEXTURE2D(_RoughnessMap, sampler_RoughnessMap, IN.uv).r;
                half smoothness = saturate((1.0h - roughSample) * _Smoothness);

                // 2. Main Light & Shadow Coordinates
            #if defined(REQUIRES_VERTEX_SHADOW_COORD_INTERPOLATOR)
                float4 shadowCoord = IN.shadowCoord;
            #elif defined(MAIN_LIGHT_CALCULATE_SHADOWS)
                float4 shadowCoord = TransformWorldToShadowCoord(IN.positionWS);
            #else
                float4 shadowCoord = float4(0.0, 0.0, 0.0, 0.0);
            #endif

                half4 shadowMask = SAMPLE_SHADOWMASK(IN.lightmapUV);
                Light mainLight = GetMainLight(shadowCoord, IN.positionWS, shadowMask);
                half3 mainLightDir = SafeNormalize(half3(mainLight.direction));
                half mainShadowAtten = mainLight.shadowAttenuation * mainLight.distanceAttenuation;

                // 3. Ambient SH Bounce (per-pixel normal-mapped SH or baked Lightmap GI)
            #if defined(LIGHTMAP_ON)
                half3 ambientSH = SAMPLE_GI(IN.lightmapUV, IN.vertexSH, normalWS);
            #else
                half3 ambientSH = SampleSH(normalWS);
            #endif

                // 4. Soft-Stepped Wrapped Diffuse Ramp + Luminous Chromatic Shadow Tint
                half rampMin = _RampMin;
                half rampMax = max(_RampMax, _RampMin + 1e-3h);
                half NdotL = dot(normalWS, mainLightDir);
                half diffuseRamp = smoothstep(rampMin, rampMax, NdotL);
                half shadowRamp = smoothstep(0.05h, 0.90h, mainShadowAtten);
                half litFactor = diffuseRamp * shadowRamp;

                // Blend cerulean-lavender shadow tint with spherical harmonics so shadows never turn dead grey
                half3 shLifted = max(ambientSH, half3(0.28h, 0.32h, 0.44h)) * 1.25h;
                half3 shadowIrradiance = _ShadowTint.rgb * lerp(half3(0.75h, 0.76h, 0.82h), shLifted, _AmbientInfluence);
                half3 litIrradiance = max(half3(mainLight.color) + ambientSH * 0.22h, shadowIrradiance);
                half3 color = albedo * lerp(shadowIrradiance, litIrradiance, litFactor);

                // 5. Subtle Toon Specular Gloss Band (masked cleanly to sunlit side)
                half specBand = ComputeToonSpecular(normalWS, mainLightDir, viewDirWS, smoothness);
                half specWeight = _SpecIntensity * lerp(0.25h, 1.0h, smoothness);
                color += specBand * _SpecColor.rgb * half3(mainLight.color) * specWeight * litFactor;

                // 6. Sunlit Warm-Golden Fresnel Rim Highlight (no dark ink-line architectural clutter)
                half NdotV = saturate(dot(normalWS, viewDirWS));
                half fresnel = pow(max(1.0h - NdotV, 1e-4h), _RimPower);
                half sunSideMask = smoothstep(-0.15h, 0.35h, NdotL) * shadowRamp;
                color += fresnel * sunSideMask * _RimStrength * _RimColor.rgb * half3(mainLight.color);

                // 7. Subtle World-Y Vertical Ground-Bounce Gradient (warm lower-wall street bounce)
                half heightFactor = 1.0h - saturate(half(IN.positionWS.y / max(_GroundHeight, 0.01)));
                half bounceMask = heightFactor * heightFactor * saturate(1.0h - normalWS.y * 0.5h);
                color += albedo * _GroundBounceColor.rgb * (_GroundBounceStrength * bounceMask);

                // 8. URP Additional Lights Loop (Palengke practical shopfront lamps, lanterns, signs)
            #if defined(_ADDITIONAL_LIGHTS)
                uint pixelLightCount = GetAdditionalLightsCount();
                #if defined(LIGHT_LOOP_BEGIN)
                    InputData inputData = (InputData)0;
                    inputData.positionWS = IN.positionWS;
                    inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(IN.positionCS.xy);

                    LIGHT_LOOP_BEGIN(pixelLightCount)
                        Light addLight = GetAdditionalLight(lightIndex, IN.positionWS, shadowMask);
                        color += EvaluateAdditionalToonLight(
                            addLight, albedo, normalWS, viewDirWS, smoothness, rampMin, rampMax);
                    LIGHT_LOOP_END
                #else
                    for (uint lightIndex = 0u; lightIndex < pixelLightCount; ++lightIndex)
                    {
                        Light addLight = GetAdditionalLight(lightIndex, IN.positionWS, shadowMask);
                        color += EvaluateAdditionalToonLight(
                            addLight, albedo, normalWS, viewDirWS, smoothness, rampMin, rampMax);
                    }
                #endif
            #endif

                // 9. HDR Emission (Palengke warm bulbs, Bridge A/B basalt fissures, Spawn Rift-Soil)
                half3 emission = SAMPLE_TEXTURE2D(_EmissionMap, sampler_EmissionMap, IN.uv).rgb * _EmissionColor.rgb;
                color += emission;

                // 10. Atmospheric Horizon Fog
                color = MixFog(color, IN.fogFactor);

                return half4(color, 1.0h);
            }
            ENDHLSL
        }

        // =========================================================================
        // PASS 2: ShadowCaster — Directional & Punctual Light Shadow Map Support
        // =========================================================================
        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }

            ZWrite On
            ZTest LEqual
            ColorMask 0
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex VertShadow
            #pragma fragment FragShadow
            #pragma multi_compile_instancing
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"

            float3 _LightDirection;
            float3 _LightPosition;

            struct ShadowAttributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct ShadowVaryings
            {
                float4 positionCS : SV_POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            ShadowVaryings VertShadow(ShadowAttributes IN)
            {
                ShadowVaryings OUT = (ShadowVaryings)0;
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_TRANSFER_INSTANCE_ID(IN, OUT);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(OUT);

                float3 positionWS = TransformObjectToWorld(IN.positionOS.xyz);
                float3 normalWS   = TransformObjectToWorldNormal(IN.normalOS);

            #if defined(_CASTING_PUNCTUAL_LIGHT_SHADOW)
                float3 lightDirectionWS = normalize(_LightPosition - positionWS);
            #else
                float3 lightDirectionWS = _LightDirection;
            #endif

                float4 positionCS = TransformWorldToHClip(ApplyShadowBias(positionWS, normalWS, lightDirectionWS));
            #if UNITY_REVERSED_Z
                positionCS.z = min(positionCS.z, positionCS.w * UNITY_NEAR_CLIP_VALUE);
            #else
                positionCS.z = max(positionCS.z, positionCS.w * UNITY_NEAR_CLIP_VALUE);
            #endif

                OUT.positionCS = positionCS;
                return OUT;
            }

            half4 FragShadow(ShadowVaryings IN) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(IN);
                return 0;
            }
            ENDHLSL
        }

        // =========================================================================
        // PASS 3: DepthOnly — URP Depth Prepass / Camera Depth Texture
        // =========================================================================
        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }

            ZWrite On
            ZTest LEqual
            ColorMask 0
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex VertDepth
            #pragma fragment FragDepth
            #pragma multi_compile_instancing

            struct DepthAttributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct DepthVaryings
            {
                float4 positionCS : SV_POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            DepthVaryings VertDepth(DepthAttributes IN)
            {
                DepthVaryings OUT = (DepthVaryings)0;
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_TRANSFER_INSTANCE_ID(IN, OUT);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(OUT);

                OUT.positionCS = TransformObjectToHClip(IN.positionOS.xyz);
                return OUT;
            }

            half4 FragDepth(DepthVaryings IN) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(IN);
                return 0;
            }
            ENDHLSL
        }

        // =========================================================================
        // PASS 4: DepthNormals — URP SSAO & Post-Processing Normal Buffer Support
        // =========================================================================
        Pass
        {
            Name "DepthNormals"
            Tags { "LightMode" = "DepthNormals" }

            ZWrite On
            ZTest LEqual
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex VertDepthNormals
            #pragma fragment FragDepthNormals
            #pragma multi_compile_instancing

            TEXTURE2D(_BumpMap); SAMPLER(sampler_BumpMap);

            struct DepthNormalAttributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                float4 tangentOS  : TANGENT;
                float2 uv         : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct DepthNormalVaryings
            {
                float4 positionCS  : SV_POSITION;
                float2 uv          : TEXCOORD0;
                half3  normalWS    : TEXCOORD1;
                half3  tangentWS   : TEXCOORD2;
                half3  bitangentWS : TEXCOORD3;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            DepthNormalVaryings VertDepthNormals(DepthNormalAttributes IN)
            {
                DepthNormalVaryings OUT = (DepthNormalVaryings)0;
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_TRANSFER_INSTANCE_ID(IN, OUT);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(OUT);

                VertexNormalInputs normInputs = GetVertexNormalInputs(IN.normalOS, IN.tangentOS);
                OUT.positionCS  = TransformObjectToHClip(IN.positionOS.xyz);
                OUT.uv          = TRANSFORM_TEX(IN.uv, _BaseMap);
                OUT.normalWS    = half3(normInputs.normalWS);
                OUT.tangentWS   = half3(normInputs.tangentWS);
                OUT.bitangentWS = half3(normInputs.bitangentWS);
                return OUT;
            }

            half4 FragDepthNormals(DepthNormalVaryings IN) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(IN);

                half4 packedNormal = SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, IN.uv);
                half3 normalTS = UnpackNormalScale(packedNormal, _BumpScale);
                half3x3 tangentToWorld = half3x3(
                    SafeNormalize(IN.tangentWS),
                    SafeNormalize(IN.bitangentWS),
                    SafeNormalize(IN.normalWS)
                );
                half3 normalWS = SafeNormalize(TransformTangentToWorld(normalTS, tangentToWorld));
                return half4(SafeNormalize(normalWS), 0.0h);
            }
            ENDHLSL
        }
    }

    Fallback "Universal Render Pipeline/Lit"
}
