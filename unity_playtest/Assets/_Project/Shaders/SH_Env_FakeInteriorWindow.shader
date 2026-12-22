Shader "BRANCH/Env/FakeInteriorWindow"
{
    Properties
    {
        [Header(Warm Dusk Capiz and Shopfront Interior Glow)]
        [HDR] _WarmCoreColor("Lit Interior Core Color", Color) = (0.98, 0.62, 0.30, 1)
        _WarmEdgeColor("Lit Interior Edge Color", Color) = (0.48, 0.27, 0.16, 1)
        _FrameColor("Mullion or Capiz Frame Color", Color) = (0.24, 0.17, 0.13, 1)

        [Header(Unlit Pane Cool Dusk Sky Reflection)]
        _DarkRoomColor("Unlit Room Interior Color", Color) = (0.12, 0.14, 0.22, 1)
        _SkyReflectColor("Dusk Sky Reflection Tint", Color) = (0.98, 0.85, 0.64, 1)
        _ReflectStrength("Cubemap Glass Reflection Strength", Range(0, 1.2)) = 0.65
        _LitChance("Lit Window Ratio", Range(0, 1)) = 0.68

        [Header(Anti Aliased Mullion Grid and Parallax Lite)]
        _GridCount("Mullion Grid X Cols Y Rows", Vector) = (4, 6, 0, 0)
        _MullionWidth("Mullion Half Width", Range(0.01, 0.2)) = 0.065
        _DepthShift("Parallax Lite Depth Shift", Range(0.0, 0.25)) = 0.09
        _EmissionCap("Band Emission Multiplier Max 0p78 Band2", Range(0.2, 1.2)) = 0.72
        _MetaBounceScale("Lightmap Bake Emissive Bounce Scale", Range(0.0, 2.0)) = 0.70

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
            "Queue" = "Geometry"
            "IgnoreProjector" = "True"
        }
        LOD 150

        HLSLINCLUDE
        #include "Includes/BranchCommon.hlsl"

        CBUFFER_START(UnityPerMaterial)
            half4  _WarmCoreColor;
            half4  _WarmEdgeColor;
            half4  _FrameColor;
            half4  _DarkRoomColor;
            half4  _SkyReflectColor;
            float4 _GridCount;
            half   _ReflectStrength;
            half   _LitChance;
            half   _MullionWidth;
            half   _DepthShift;
            half   _EmissionCap;
            half   _MetaBounceScale;
        CBUFFER_END

        half BranchWindowHash(float3 posWS, half seedOffset)
        {
            float2 cell = floor(posWS.xz * 0.45 + posWS.y * 0.35) + float2(seedOffset * 1.37, seedOffset * 0.73);
            return half(frac(sin(dot(cell, float2(12.9898, 78.233))) * 43758.5453));
        }
        ENDHLSL

        // =====================================================================
        // PASS 1: UniversalForward (Anti-Aliased fwidth Mullions + 1-Tap Sky Cubemap!)
        // =====================================================================
        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }

            ZWrite On
            Cull Back

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex WinVert
            #pragma fragment WinFrag

            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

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
                float2 uv         : TEXCOORD0;
                float3 positionWS : TEXCOORD1;
                half3  normalWS   : TEXCOORD2;
                half3  viewDirTS  : TEXCOORD3;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings WinVert(Attributes input)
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
                output.uv         = input.uv;

                half3 viewDirWS = GetWorldSpaceNormalizeViewDir(posInputs.positionWS);
                real sign = input.tangentOS.w * GetOddNegativeScale();
                half3 bitangentWS = half3(sign * cross(normInputs.normalWS, normInputs.tangentWS));
                output.viewDirTS = half3(
                    dot(viewDirWS, half3(normInputs.tangentWS)),
                    dot(viewDirWS, bitangentWS),
                    dot(viewDirWS, half3(normInputs.normalWS))
                );

                return output;
            }

            half4 WinFrag(Varyings input) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half3 unusedTint; half unusedGrime; half winSeed; half glowBoost; half eventPulse;
                BranchUnpackEnvRSUV(half3(1, 1, 1), unusedTint, unusedGrime, winSeed, glowBoost, eventPulse);

                // Parallax-lite interior depth gradient + soft upper curtain/ceiling shade
                float2 pUV = input.uv + input.viewDirTS.xy * _DepthShift;
                half2 centered = half2(frac(pUV) - 0.5h);
                half radial = saturate(1.0h - dot(centered, centered) * 2.4h);
                half ceilingShade = smoothstep(0.95h, 0.55h, half(frac(pUV.y)));
                half curtain = 0.72h + 0.28h * half(sin(pUV.x * 18.84955 + winSeed));

                // Band-limited derivative-filtered anti-aliased mullions (ZERO barcode shimmering or thin-line flicker!)
                float2 gridUV = input.uv * _GridCount.xy;
                half2  gDist  = abs(half2(frac(gridUV)) - 0.5h);
                half2  fw     = max(half2(fwidth(gridUV)) * 1.15h, 0.008h);
                half   paneX  = smoothstep(_MullionWidth - fw.x, _MullionWidth + fw.x, gDist.x);
                half   paneY  = smoothstep(_MullionWidth - fw.y, _MullionWidth + fw.y, gDist.y);
                half   avgCov = saturate(1.0h - _MullionWidth * 2.0h);
                half   bandFadeX = smoothstep(0.22h, 0.55h, fw.x);
                half   bandFadeY = smoothstep(0.22h, 0.55h, fw.y);
                paneX = lerp(paneX, avgCov, bandFadeX);
                paneY = lerp(paneY, avgCov, bandFadeY);
                half   paneMask = paneX * paneY;

                half winHash = BranchWindowHash(input.positionWS, winSeed);
                half isLit = step(1.0h - _LitChance, winHash);

                half3 nWS = NormalizeNormalPerPixel(input.normalWS);
                half3 vWS = GetWorldSpaceNormalizeViewDir(input.positionWS);
                half  ndv = saturate(dot(nWS, vWS));
                half  skyFresnel = half(pow(max(0.0001, 1.0 - float(ndv)), 2.6));

                // 1-Tap Manila sunset cubemap glass reflection with Geometric Specular AA
                half  glassRough = BranchApplySpecularAA(0.16h, nWS);
                half3 envRefl = GlossyEnvironmentReflection(reflect(-vWS, nWS), glassRough, 1.0h) * _SkyReflectColor.rgb;
                half3 glassRefl = envRefl * ((0.18h + skyFresnel * 0.72h) * _ReflectStrength);

                half3 warmRoom = lerp(_WarmEdgeColor.rgb, _WarmCoreColor.rgb, radial * ceilingShade) * curtain
                               * ((0.72h + 0.28h * winHash) * glowBoost + eventPulse * 0.35h) * _EmissionCap;
                half3 darkRoom = _DarkRoomColor.rgb + glassRefl;

                half3 glassCol = lerp(darkRoom, warmRoom + glassRefl * 0.35h, isLit);
                half3 finalRGB = lerp(_FrameColor.rgb, glassCol, paneMask);
                finalRGB = BranchApplyHeightFog(finalRGB, input.positionWS);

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
            #pragma vertex WinShadowVert
            #pragma fragment WinShadowFrag

            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"

            float3 _LightDirection;
            float3 _LightPosition;

            struct Attributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings   { float4 positionCS : SV_POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };

            Varyings WinShadowVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                float3 positionWS = TransformObjectToWorld(input.positionOS.xyz);
                float3 normalWS   = TransformObjectToWorldNormal(input.normalOS);
            #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                float3 lightDirWS = normalize(_LightPosition - positionWS);
            #else
                float3 lightDirWS = _LightDirection;
            #endif
                output.positionCS = ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(positionWS, normalWS, lightDirWS)));
                return output;
            }

            half4 WinShadowFrag(Varyings input) : SV_TARGET { UNITY_SETUP_INSTANCE_ID(input); return 0; }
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
            #pragma vertex WinDepthVert
            #pragma fragment WinDepthFrag

            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            struct Attributes { float4 positionOS : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings   { float4 positionCS : SV_POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID UNITY_VERTEX_OUTPUT_STEREO };

            Varyings WinDepthVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                return output;
            }

            half WinDepthFrag(Varyings input) : SV_TARGET
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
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
            Cull Back

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex WinDNVert
            #pragma fragment WinDNFrag

            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"

            struct Attributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings   { float4 positionCS : SV_POSITION; half3 normalWS : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID UNITY_VERTEX_OUTPUT_STEREO };

            Varyings WinDNVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.normalWS = half3(TransformObjectToWorldNormal(input.normalOS));
                return output;
            }

            half4 WinDNFrag(Varyings input) : SV_TARGET
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                return half4(NormalizeNormalPerPixel(input.normalWS), 0.0h);
            }
            ENDHLSL
        }

        // =====================================================================
        // PASS 5: Meta (Bakes warm dusk shopfront window glow onto cool streets!)
        // =====================================================================
        Pass
        {
            Name "Meta"
            Tags { "LightMode" = "Meta" }

            Cull Off

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex WinMetaVert
            #pragma fragment WinMetaFrag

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
                float3 positionWS : TEXCOORD1;
            #ifdef EDITOR_VISUALIZATION
                float2 VizUV      : TEXCOORD2;
                float4 LightCoord : TEXCOORD3;
            #endif
            };

            Varyings WinMetaVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                output.positionCS = MetaVertexPosition(input.positionOS, input.uv1, input.uv2, unity_LightmapST, unity_DynamicLightmapST);
                output.uv = input.uv0;
                output.positionWS = TransformObjectToWorld(input.positionOS.xyz);
            #ifdef EDITOR_VISUALIZATION
                UnityEditorVizData(input.positionOS.xyz, input.uv0, input.uv1, input.uv2, output.VizUV, output.LightCoord);
            #endif
                return output;
            }

            half4 WinMetaFrag(Varyings input) : SV_TARGET
            {
                half2 gridFrac = abs(half2(frac(input.uv * _GridCount.xy)) - 0.5h);
                half paneMask = step(_MullionWidth, min(gridFrac.x, gridFrac.y));
                half winHash = BranchWindowHash(input.positionWS, 0.0h);
                half isLit = step(1.0h - _LitChance, winHash);

                MetaInput metaInput = (MetaInput)0;
                metaInput.Albedo = _FrameColor.rgb;
                metaInput.Emission = lerp(_WarmEdgeColor.rgb, _WarmCoreColor.rgb, 0.6h) * (paneMask * isLit * _MetaBounceScale);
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
