Shader "BRANCH/Env/MeshDecal"
{
    Properties
    {
        [MainTexture] _BaseMap("Decal Atlas RGBA ASTC 5x5", 2D) = "white" {}
        [MainColor]   _BaseColor("Decal Tint", Color) = (1, 1, 1, 1)

        [Header(Optional Normal and Wet Specular)]
        [Toggle(_NORMALMAP)] _UseNormalMap("Enable Normal Map", Float) = 0.0
        [Normal] _BumpMap("Decal Normal Map OpenGL", 2D) = "bump" {}
        _BumpScale("Normal Scale", Range(0, 2)) = 1.0
        _Smoothness("Decal Smoothness Oil or Puddle", Range(0, 1)) = 0.15
        _EnvSpecIntensity("Cubemap Reflection Strength", Range(0, 1.5)) = 0.22

        [Header(Lighting Shadow Match and Straight Alpha Edge AA)]
        _ShadowFloorColor("Open Shadow Indigo Fill", Color) = (0.337, 0.365, 0.525, 1)
        _ShadowFloorStrength("Shadow Fill Strength", Range(0, 1)) = 0.22
        _AlphaBoost("Alpha Opacity Multiplier", Range(0, 2)) = 1.0
        _AlphaClipFloor("Straight Alpha Halo Cutoff", Range(0.0, 0.35)) = 0.07
        _AlphaEdgeSoftness("Straight Alpha Full Edge", Range(0.1, 0.85)) = 0.28
    }

    SubShader
    {
        // Zero-DBuffer Offset Geometry Mesh Decal: 0 Depth/Opaque copies, 1 SetPass for entire map!
        Tags
        {
            "RenderPipeline" = "UniversalPipeline"
            "RenderType" = "Transparent"
            "Queue" = "AlphaTest+10"
            "IgnoreProjector" = "True"
        }
        LOD 150

        HLSLINCLUDE
        #include "Includes/BranchCommon.hlsl"

        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        TEXTURE2D(_BumpMap); SAMPLER(sampler_BumpMap);

        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            half4  _BaseColor;
            half4  _ShadowFloorColor;
            half   _BumpScale;
            half   _Smoothness;
            half   _EnvSpecIntensity;
            half   _ShadowFloorStrength;
            half   _AlphaBoost;
            half   _AlphaClipFloor;
            half   _AlphaEdgeSoftness;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }

            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            ZTest LEqual
            Offset -1, -1
            Cull Back

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex DecalVert
            #pragma fragment DecalFrag

            #pragma shader_feature_local _NORMALMAP

            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ EVALUATE_SH_MIXED EVALUATE_SH_VERTEX
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile _ SHADOWS_SHADOWMASK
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
                half4  color      : COLOR;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS     : SV_POSITION;
                float2 uv             : TEXCOORD0;
                float3 positionWS     : TEXCOORD1;
                half3  normalWS       : TEXCOORD2;
            #if defined(_NORMALMAP)
                half4  tangentWS      : TEXCOORD3;
            #endif
                half4  color          : TEXCOORD4;
                DECLARE_LIGHTMAP_OR_SH(staticLightmapUV, vertexSH, 5);
            #ifdef USE_APV_PROBE_OCCLUSION
                float4 probeOcclusion : TEXCOORD6;
            #endif
            #if defined(REQUIRES_VERTEX_SHADOW_COORD_INTERPOLATOR)
                float4 shadowCoord    : TEXCOORD7;
            #endif
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings DecalVert(Attributes input)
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
                output.color      = input.color;

                OUTPUT_SH4(posInputs.positionWS, normInputs.normalWS, GetWorldSpaceNormalizeViewDir(posInputs.positionWS), output.vertexSH, output.probeOcclusion);

            #if defined(REQUIRES_VERTEX_SHADOW_COORD_INTERPOLATOR)
                output.shadowCoord = GetShadowCoord(posInputs);
            #endif
                return output;
            }

            half4 DecalFrag(Varyings input) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half4 tex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv);

                // V3 Clean Straight-Alpha Edge AA: eliminates white-halo borders around plaster/grime decals (Shot2)
                half fwA = max(half(fwidth(tex.a)) * 0.5h, 0.01h);
                half edgeHi = max(_AlphaClipFloor + fwA, _AlphaEdgeSoftness);
                half shapedAlpha = smoothstep(_AlphaClipFloor, edgeHi, tex.a);
                half alpha = saturate(shapedAlpha * _BaseColor.a * input.color.a * _AlphaBoost);
                if (alpha <= 0.015h)
                    discard;

                // Subtle fringe tint compression kills bright bleed pixels right at the alpha skirt
                half fringeAtten = lerp(0.82h, 1.0h, smoothstep(0.05h, 0.45h, shapedAlpha));
                half3 albedo = tex.rgb * _BaseColor.rgb * input.color.rgb * fringeAtten;

                half3 normalWS = input.normalWS;
            #if defined(_NORMALMAP)
                half3 normalTS = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, input.uv), _BumpScale);
                half3 bitangentWS = input.tangentWS.w * cross(input.normalWS, input.tangentWS.xyz);
                normalWS = TransformTangentToWorld(normalTS, half3x3(input.tangentWS.xyz, bitangentWS, input.normalWS));
            #endif
                normalWS = NormalizeNormalPerPixel(normalWS);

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
                MixRealtimeAndBakedGI(mainLight, inputData.normalWS, inputData.bakedGI);

                half ndl = BranchStylizedDiffuseWrap(dot(inputData.normalWS, mainLight.direction), -0.06h, 0.22h, 0.72h);
                half atten = mainLight.distanceAttenuation * mainLight.shadowAttenuation;
                half3 direct = mainLight.color * (ndl * atten);

                half3 shadowFill = _ShadowFloorColor.rgb * _ShadowFloorStrength;
                half3 indirect = max(inputData.bakedGI, shadowFill);

                // GI-occluded + Specular-AA wet decal reflection (dry wall decals stay strictly matte, zero halo!)
                half3 envSpec = half3(0.0h, 0.0h, 0.0h);
                if (_Smoothness > 0.30h)
                {
                    half roughness = BranchApplySpecularAA(saturate(1.0h - _Smoothness), inputData.normalWS);
                    half giLuma    = dot(inputData.bakedGI, half3(0.299h, 0.587h, 0.114h));
                    half specAO    = saturate(giLuma * 2.2h) * lerp(0.32h, 1.0h, shadowMask.r) * saturate(inputData.normalWS.y * 0.5h + 0.65h);
                    half3 refl     = GlossyEnvironmentReflection(reflect(-inputData.viewDirectionWS, inputData.normalWS), roughness, specAO);
                    half ndv       = saturate(dot(inputData.normalWS, inputData.viewDirectionWS));
                    half fres      = 0.04h + 0.96h * half(pow(max(0.0001, 1.0 - float(ndv)), 4.0));
                    envSpec        = refl * (fres * _EnvSpecIntensity * saturate(1.0h - roughness) * alpha);
                }

                half3 finalRGB = albedo * (direct + indirect) + envSpec;
                finalRGB = BranchApplyHeightFog(finalRGB, input.positionWS);
                return half4(finalRGB, alpha);
            }
            ENDHLSL
        }
    }

    FallBack Off
}
