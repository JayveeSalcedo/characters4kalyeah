Shader "KALYEAH/ToonCharacterURP"
{
    Properties
    {
        // --- Core PBR-Compatible Properties (1:1 Compatible with URP/Lit Materials) ---
        [MainTexture] _BaseMap("Base Map", 2D) = "white" {}
        [MainColor] _BaseColor("Base Color", Color) = (1,1,1,1)

        [Toggle(_METALLICSPECGLOSSMAP)] _UseMetallicGlossMap("Use Metallic/Smoothness Map", Float) = 0.0
        _MetallicGlossMap("Metallic (R) Smoothness (A)", 2D) = "white" {}
        _Metallic("Metallic", Range(0, 1)) = 0.0
        _Smoothness("Smoothness", Range(0, 1)) = 0.45

        [Toggle(_NORMALMAP)] _UseNormalMap("Use Normal Map", Float) = 0.0
        [Normal] _BumpMap("Normal Map", 2D) = "bump" {}
        _BumpScale("Normal Scale", Range(0, 2)) = 0.75

        [Toggle(_OCCLUSIONMAP)] _UseOcclusionMap("Use Occlusion Map", Float) = 0.0
        _OcclusionMap("Occlusion Map", 2D) = "white" {}
        _OcclusionStrength("Occlusion Strength", Range(0, 1)) = 0.75

        [HDR] _EmissionColor("Emission Color", Color) = (0,0,0,1)

        // --- KALYEAH Cel / Toon Lighting ---
        [Header(Cel Lighting and Shadow Ramp)]
        _CelThreshold("Cel Shadow Threshold", Range(-0.5, 0.5)) = 0.06
        _CelSmoothness("Cel Band Softness", Range(0.002, 0.25)) = 0.048
        _MidBandWidth("Warm Terminator Width", Range(0, 0.45)) = 0.16
        _MidBandTint("Warm Terminator Tint", Color) = (1.0, 0.85, 0.72, 1)
        _ShadowTint("Cool Shadow Tint", Color) = (0.46, 0.52, 0.76, 1)
        _ShadowStrength("Shadow Depth", Range(0, 1)) = 0.58

        [Header(Stylized Specular and Rim)]
        _SpecThreshold("Specular Threshold", Range(0.1, 0.98)) = 0.54
        _SpecSmoothness("Specular Edge Softness", Range(0.005, 0.25)) = 0.055
        _SpecStrength("Specular Strength", Range(0, 2.5)) = 0.75
        _RimColor("Rim Light Color", Color) = (1.0, 0.94, 0.78, 1)
        _RimStrength("Rim Light Strength", Range(0, 2.0)) = 0.65
        _RimPower("Rim Fresnel Power", Range(1.0, 8.0)) = 3.2
        _RimSunWeight("Rim Sun Alignment", Range(0, 1)) = 0.52

        [Header(Comic Halftone and Carrier Feedback)]
        _HalftoneStrength("Comic Shadow Halftone", Range(0, 1)) = 0.0
        _HalftoneScale("Halftone Dot Density", Range(40, 260)) = 130.0
        [HDR] _CarryRimColor("Objective Carry Rim Color", Color) = (0.12, 0.96, 0.90, 1)
        _CarryRimStrength("Objective Carry Rim Strength", Range(0, 2.0)) = 0.0

        [Header(Inverted Hull Ink Outline)]
        _OutlineColor("Ink Outline Color", Color) = (0.14, 0.10, 0.12, 1)
        _OutlineWidth("Outline Width (m)", Range(0, 0.02)) = 0.0028
        _OutlineZOffset("Outline Depth Bias", Range(0, 0.02)) = 0.0006

        [Header(Spatial Tear Phase Dissolve)]
        _PikoPhaseFactor("Spatial Tear Phase (0..1)", Range(0, 1)) = 0.0
        _PikoPhaseOriginY("Phase Ground Origin Y", Float) = 0.0

        [Enum(UnityEngine.Rendering.CullMode)] _Cull("Cull Mode", Float) = 2
    }

    SubShader
    {
        Tags
        {
            "RenderType" = "Opaque"
            "RenderPipeline" = "UniversalPipeline"
            "Queue" = "Geometry"
        }

        // =====================================================================
        // PASS 1: FORWARD LIT (Mobile-Safe KALYEAH Cel / Comic Character Shader)
        // =====================================================================
        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }
            Cull [_Cull]
            ZWrite On
            ZTest LEqual

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag

            #pragma shader_feature_local _METALLICSPECGLOSSMAP
            #pragma shader_feature_local _NORMALMAP
            #pragma shader_feature_local _OCCLUSIONMAP

            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fog
            #pragma multi_compile_instancing

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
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
                float4 positionCS     : SV_POSITION;
                float2 uv             : TEXCOORD0;
                float3 positionWS     : TEXCOORD1;
                float3 normalWS       : TEXCOORD2;
                float4 tangentWS      : TEXCOORD3;
                float  fogFactor      : TEXCOORD4;
                #if defined(_ADDITIONAL_LIGHTS_VERTEX)
                half3  vertexLighting : TEXCOORD5;
                #endif
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            TEXTURE2D(_BaseMap);          SAMPLER(sampler_BaseMap);
            TEXTURE2D(_MetallicGlossMap); SAMPLER(sampler_MetallicGlossMap);
            TEXTURE2D(_BumpMap);          SAMPLER(sampler_BumpMap);
            TEXTURE2D(_OcclusionMap);     SAMPLER(sampler_OcclusionMap);

            // Identical CBUFFER across all 4 passes for 100% SRP Batcher compatibility
            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST;
                half4  _BaseColor;
                half4  _EmissionColor;
                half4  _MidBandTint;
                half4  _ShadowTint;
                half4  _RimColor;
                half4  _CarryRimColor;
                half4  _OutlineColor;
                half   _Metallic;
                half   _Smoothness;
                half   _BumpScale;
                half   _OcclusionStrength;
                half   _CelThreshold;
                half   _CelSmoothness;
                half   _MidBandWidth;
                half   _ShadowStrength;
                half   _SpecThreshold;
                half   _SpecSmoothness;
                half   _SpecStrength;
                half   _RimStrength;
                half   _RimPower;
                half   _RimSunWeight;
                half   _HalftoneStrength;
                float  _HalftoneScale;
                half   _CarryRimStrength;
                float  _OutlineWidth;
                float  _OutlineZOffset;
                float  _PikoPhaseFactor;
                float  _PikoPhaseOriginY;
            CBUFFER_END

            // 1:1 Blender 3D Voronoi Spatial-Tear Phase Dissolve (F1 Cell Hash + Distance-to-Edge Seams!)
            float3 PhaseHash33(float3 p)
            {
                p = frac(p * float3(0.1031, 0.1030, 0.0973));
                p += dot(p, p.yxz + 33.33);
                return frac((p.xxy + p.yxx) * p.zyx);
            }

            float2 EvalVoronoiPhase(float3 p)
            {
                float3 n = floor(p);
                float3 f = frac(p);
                float md1 = 8.0;
                float md2 = 8.0;
                float3 bestCell = 0.0;
                for (int k = -1; k <= 1; k++)
                for (int j = -1; j <= 1; j++)
                for (int i = -1; i <= 1; i++)
                {
                    float3 g = float3((float)i, (float)j, (float)k);
                    float3 o = PhaseHash33(n + g);
                    float3 r = g + o - f;
                    float d = dot(r, r);
                    if (d < md1)
                    {
                        md2 = md1;
                        md1 = d;
                        bestCell = n + g;
                    }
                    else if (d < md2)
                    {
                        md2 = d;
                    }
                }
                float cellHash = PhaseHash33(bestCell).x;
                float edgeDist = sqrt(md2) - sqrt(md1);
                return float2(cellHash, edgeDist);
            }

            // Crisp 45-degree screen-space comic halftone dot mask (0 = dot, 1 = clear)
            half EvaluateScreenHalftone(float2 screenUV, float density)
            {
                float2 aspectUV = float2(screenUV.x * (_ScreenParams.x / max(_ScreenParams.y, 1.0)), screenUV.y);
                float2 rotUV = float2(
                    aspectUV.x * 0.7071 - aspectUV.y * 0.7071,
                    aspectUV.x * 0.7071 + aspectUV.y * 0.7071
                ) * density;
                float2 cell = frac(rotUV) - 0.5;
                float dist = length(cell);
                return smoothstep(0.24, 0.34, (half)dist);
            }

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_TRANSFER_INSTANCE_ID(IN, OUT);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(OUT);

                VertexPositionInputs posInputs = GetVertexPositionInputs(IN.positionOS.xyz);
                VertexNormalInputs normInputs = GetVertexNormalInputs(IN.normalOS, IN.tangentOS);

                OUT.positionWS = posInputs.positionWS;
                OUT.positionCS = posInputs.positionCS;
                OUT.normalWS = normInputs.normalWS;
                OUT.tangentWS = float4(normInputs.tangentWS, IN.tangentOS.w);
                OUT.uv = TRANSFORM_TEX(IN.uv, _BaseMap);
                OUT.fogFactor = ComputeFogFactor(OUT.positionCS.z);

                #if defined(_ADDITIONAL_LIGHTS_VERTEX)
                    OUT.vertexLighting = VertexLighting(posInputs.positionWS, (half3)normInputs.normalWS);
                #endif

                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(IN);

                half4 baseTex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, IN.uv);
                half3 albedo = baseTex.rgb * _BaseColor.rgb;

                half metallic = _Metallic;
                half smoothness = _Smoothness;
                #ifdef _METALLICSPECGLOSSMAP
                    half4 ms = SAMPLE_TEXTURE2D(_MetallicGlossMap, sampler_MetallicGlossMap, IN.uv);
                    metallic = ms.r * _Metallic;
                    smoothness = ms.a * _Smoothness;
                #endif

                half occlusion = 1.0h;
                #ifdef _OCCLUSIONMAP
                    half occSample = SAMPLE_TEXTURE2D(_OcclusionMap, sampler_OcclusionMap, IN.uv).g;
                    occlusion = lerp(1.0h, occSample, _OcclusionStrength);
                #endif

                float3 geomNormalWS = SafeNormalize(IN.normalWS);
                float3 normalWS = geomNormalWS;
                #ifdef _NORMALMAP
                    half3 normalTS = UnpackNormalScale(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, IN.uv), _BumpScale);
                    float3 tangentWS = SafeNormalize(IN.tangentWS.xyz);
                    float3 bitangentWS = cross(geomNormalWS, tangentWS) * IN.tangentWS.w;
                    normalWS = SafeNormalize(TransformTangentToWorld(normalTS, float3x3(tangentWS, bitangentWS, geomNormalWS)));
                #endif

                // --- URP InputData & Main Light ---
                InputData inputData = (InputData)0;
                inputData.positionWS = IN.positionWS;
                inputData.normalWS = normalWS;
                inputData.viewDirectionWS = GetWorldSpaceNormalizeViewDir(IN.positionWS);
                inputData.shadowCoord = TransformWorldToShadowCoord(IN.positionWS);
                inputData.fogCoord = InitializeInputDataFog(float4(IN.positionWS, 1.0), IN.fogFactor);
                inputData.bakedGI = SampleSH(normalWS);
                inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(IN.positionCS);
                inputData.shadowMask = half4(1.0h, 1.0h, 1.0h, 1.0h);

                half4 shadowMask = CalculateShadowMask(inputData);
                Light mainLight = GetMainLight(inputData.shadowCoord, inputData.positionWS, shadowMask);

                half3 normH = (half3)normalWS;
                half3 viewDirWS = inputData.viewDirectionWS;
                half NdotV = saturate(dot(normH, viewDirWS));
                half rawNdotL = dot(normH, mainLight.direction);

                // Stepped cast shadow attenuation for clean graphic shadow edges on character/props
                half rawShadow = (half)(mainLight.shadowAttenuation * mainLight.distanceAttenuation);
                half celShadow = smoothstep(0.32h, 0.62h, rawShadow);

                // --- 2.5-Band Cel Shading with Warm Subsurface Terminator ---
                half soft = max(_CelSmoothness, 0.002h);
                half mainBand = smoothstep(_CelThreshold - soft, _CelThreshold + soft, rawNdotL);
                half litMask = mainBand * celShadow;

                // Narrow warm subsurface band straddling the terminator (keeps skin & cloth lively!)
                half midEdge = _CelThreshold - _MidBandWidth;
                half midBand = smoothstep(midEdge - soft * 1.4h, midEdge + soft * 1.4h, rawNdotL) * (1.0h - mainBand) * celShadow;

                // Optional screen-space comic halftone dot shading in shadow regions
                half halftoneDarken = 1.0h;
                if (_HalftoneStrength > 0.01h)
                {
                    half shadowZone = (1.0h - litMask) * smoothstep(0.15h, -0.35h, rawNdotL * celShadow - 0.1h);
                    half dots = EvaluateScreenHalftone(inputData.normalizedScreenSpaceUV, _HalftoneScale);
                    halftoneDarken = lerp(1.0h, lerp(0.76h, 1.0h, dots), shadowZone * _HalftoneStrength);
                }

                // Stylized lit vs cool-tinted shadow color (zero muddy black shadows)
                half3 litColor = albedo * lerp(half3(1.0h, 1.0h, 1.0h), mainLight.color, 0.72h) * (0.94h + 0.14h * occlusion);
                half3 shadowBase = albedo * _ShadowTint.rgb * lerp(1.0h, 0.56h, _ShadowStrength) * lerp(0.68h, 1.0h, occlusion);
                half3 giFill = albedo * inputData.bakedGI * (0.34h * occlusion);
                half3 shadedColor = (shadowBase + giFill) * halftoneDarken;

                // Blend base shadow -> warm terminator -> bright sunlit band
                half3 diffuseResult = lerp(shadedColor, litColor, litMask);
                diffuseResult = lerp(diffuseResult, diffuseResult * _MidBandTint.rgb * 1.12h, midBand * 0.65h);

                // --- Crisp Graphic Specular Pill (Greased Bamboo, Hair Sheen, Brass Bell) ---
                half3 halfVec = SafeNormalize(mainLight.direction + viewDirWS);
                half NdotH = saturate(dot(normH, halfVec));
                half specExp = lerp(10.0h, 84.0h, smoothness * smoothness);
                half specRaw = pow(max(NdotH, 0.0001h), specExp);
                half specCut = lerp(_SpecThreshold + 0.14h, _SpecThreshold - 0.18h, smoothness);
                half celSpec = smoothstep(specCut - _SpecSmoothness, specCut + _SpecSmoothness, specRaw);
                half3 specTint = lerp(half3(1.0h, 0.97h, 0.90h), albedo * 1.35h, metallic);
                half3 specLight = specTint * mainLight.color * (celSpec * litMask * _SpecStrength * (0.16h + 0.84h * smoothness) * (0.65h + 0.65h * metallic));

                // Subtle sky specular sheen for metallic brass Batingaw parts
                half3 reflectDir = reflect(-viewDirWS, normH);
                half3 envRefl = GlossyEnvironmentReflection(reflectDir, inputData.positionWS, saturate(1.0h - smoothness), 1.0h, inputData.normalizedScreenSpaceUV);
                half3 metalEnv = envRefl * albedo * (metallic * (0.30h + 0.35h * smoothness));

                // --- Crisp Tactical Rim Catch-Light (Normalized Sun + Hair-Safe Luminance Guard — ZERO neon yellow-green blotches!) ---
                half rimRaw = pow(max(1.0h - NdotV, 0.0001h), max(_RimPower, 2.2h));
                half rimStep = smoothstep(0.38h, 0.62h, rimRaw);
                half sunSide = lerp(1.0h, saturate(rawNdotL * 0.72h + 0.35h) * lerp(0.10h, 1.0h, celShadow), _RimSunWeight);
                // Normalize URP mainLight.color (which is premultiplied by intensity 2.6-2.8!) so HDR yellow never blasts dark navy hair
                half lightMax = max(max(mainLight.color.r, max(mainLight.color.g, mainLight.color.b)), 0.001h);
                half3 sunTintNorm = mainLight.color / lightMax;
                half albedoLuma = dot(albedo, half3(0.299h, 0.587h, 0.114h));
                half hairSafeRim = lerp(0.14h, 1.0h, smoothstep(0.06h, 0.24h, albedoLuma));
                half3 rimLight = _RimColor.rgb * lerp(half3(1.0h, 1.0h, 1.0h), sunTintNorm, 0.35h) * (rimStep * sunSide * _RimStrength * hairSafeRim * (0.55h + 0.45h * occlusion));

                // --- Graphic Objective Carrier Rim Pulse (When Holding Batingaw Core) ---
                half carryMask = smoothstep(0.24h, 0.42h, pow(max(1.0h - NdotV, 0.0001h), 2.1h));
                half3 carryRim = _CarryRimColor.rgb * (carryMask * _CarryRimStrength);

                // --- Additional Lights (Church Candles, Dynamic Batingaw State Light) ---
                half3 additionalColor = half3(0.0h, 0.0h, 0.0h);
                #if defined(_ADDITIONAL_LIGHTS)
                    uint pixelLightCount = GetAdditionalLightsCount();

                    #if USE_CLUSTER_LIGHT_LOOP
                    [loop] for (uint lightIndex = 0u; lightIndex < min(URP_FP_DIRECTIONAL_LIGHTS_COUNT, MAX_VISIBLE_LIGHTS); ++lightIndex)
                    {
                        CLUSTER_LIGHT_LOOP_SUBTRACTIVE_LIGHT_CHECK
                        Light addLight = GetAdditionalLight(lightIndex, inputData.positionWS, shadowMask);
                        half addAtten = (half)(addLight.distanceAttenuation * addLight.shadowAttenuation);
                        half addBand = smoothstep(-0.06h, 0.14h, dot(normH, addLight.direction));
                        additionalColor += albedo * addLight.color * (addBand * addAtten * 0.75h);
                    }
                    #endif

                    LIGHT_LOOP_BEGIN(pixelLightCount)
                        Light addLight = GetAdditionalLight(lightIndex, inputData.positionWS, shadowMask);
                        half addAtten = (half)(addLight.distanceAttenuation * addLight.shadowAttenuation);
                        half addBand = smoothstep(-0.06h, 0.14h, dot(normH, addLight.direction));
                        additionalColor += albedo * addLight.color * (addBand * addAtten * 0.75h);
                    LIGHT_LOOP_END
                #endif

                #if defined(_ADDITIONAL_LIGHTS_VERTEX)
                    additionalColor += IN.vertexLighting * albedo * 0.65h;
                #endif

                half3 finalColor = diffuseResult + specLight + metalEnv + rimLight + carryRim + additionalColor + _EmissionColor.rgb;

                // 1:1 Blender 3D Voronoi Spatial-Tear Phase Dissolve (Active ONLY when _PikoPhaseFactor > 0.001!)
                if (_PikoPhaseFactor > 0.001)
                {
                    float3 relP = IN.positionWS - float3(0.0, _PikoPhaseOriginY, 0.0);
                    float zNorm = saturate(relP.y / 1.05);
                    float2 vor = EvalVoronoiPhase(relP * 13.5);
                    float thresh = zNorm * 0.55 + vor.x * 0.45;
                    float phaseMap = lerp(-0.15, 1.16, _PikoPhaseFactor);
                    float delta = phaseMap - thresh;
                    clip(-delta);

                    float frontMask = smoothstep(-0.16, -0.005, delta);
                    float seamMask = 1.0 - smoothstep(0.0, 0.14, vor.y);
                    half3 cJade = half3(0.08h, 0.88h, 0.76h);
                    half3 cGold = half3(1.00h, 0.74h, 0.20h);
                    half3 prismEm = lerp(cJade, cGold, (half)seamMask) * 3.8h;
                    finalColor = lerp(finalColor, prismEm, (half)saturate(frontMask * 1.15));
                }

                finalColor = MixFog(finalColor, inputData.fogCoord);
                finalColor = min(max(finalColor, half3(0.0h, 0.0h, 0.0h)), half3(32.0h, 32.0h, 32.0h));
                return half4(finalColor, 1.0h);
            }
            ENDHLSL
        }

        // =====================================================================
        // PASS 2: INVERTED-HULL TINTED INK OUTLINE (SRPDefaultUnlit — Forward & Forward+)
        // =====================================================================
        Pass
        {
            Name "ToonOutline"
            Tags { "LightMode" = "SRPDefaultUnlit" }
            Cull Front
            ZWrite On
            ZTest LEqual

            HLSLPROGRAM
            #pragma vertex OutlineVert
            #pragma fragment OutlineFrag
            #pragma multi_compile_fog
            #pragma multi_compile_instancing

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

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
                float2 uv         : TEXCOORD0;
                float  fogFactor  : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);

            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST;
                half4  _BaseColor;
                half4  _EmissionColor;
                half4  _MidBandTint;
                half4  _ShadowTint;
                half4  _RimColor;
                half4  _CarryRimColor;
                half4  _OutlineColor;
                half   _Metallic;
                half   _Smoothness;
                half   _BumpScale;
                half   _OcclusionStrength;
                half   _CelThreshold;
                half   _CelSmoothness;
                half   _MidBandWidth;
                half   _ShadowStrength;
                half   _SpecThreshold;
                half   _SpecSmoothness;
                half   _SpecStrength;
                half   _RimStrength;
                half   _RimPower;
                half   _RimSunWeight;
                half   _HalftoneStrength;
                float  _HalftoneScale;
                half   _CarryRimStrength;
                float  _OutlineWidth;
                float  _OutlineZOffset;
                float  _PikoPhaseFactor;
                float  _PikoPhaseOriginY;
            CBUFFER_END

            Varyings OutlineVert(Attributes IN)
            {
                Varyings OUT;
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_TRANSFER_INSTANCE_ID(IN, OUT);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(OUT);

                OUT.uv = TRANSFORM_TEX(IN.uv, _BaseMap);

                // Collapse outline cleanly when disabled OR during spatial-tear Voronoi phase dissolve!
                if (_OutlineWidth <= 0.00005 || _PikoPhaseFactor > 0.04)
                {
                    OUT.positionCS = float4(0.0, 0.0, 0.0, 1.0);
                    OUT.fogFactor = 0.0;
                    return OUT;
                }

                float3 posWS = TransformObjectToWorld(IN.positionOS.xyz);
                float3 normWS = SafeNormalize(TransformObjectToWorldNormal(IN.normalOS));
                float3 viewVec = _WorldSpaceCameraPos.xyz - posWS;
                float camDist = length(viewVec);
                float3 viewDir = viewVec / max(camDist, 0.0001);

                // Distance-compensated world width (stays crisp ~1-2px up close & across plaza, never balloons!)
                // Fade outline cleanly to 0 when camera is <0.50m away so inverted-hull backfaces NEVER block the screen!
                float nearFade = smoothstep(0.32, 0.52, camDist);
                float distScale = clamp(camDist * 0.34, 0.55, 2.85);
                float extrude = _OutlineWidth * distScale * nearFade;
                if (extrude <= 0.00003)
                {
                    OUT.positionCS = float4(0.0, 0.0, 0.0, 1.0);
                    OUT.fogFactor = 0.0;
                    return OUT;
                }

                // Slight pullback along view ray prevents z-fighting on eyes, mouth, and tight creases
                float3 pushedWS = posWS + normWS * extrude - viewDir * (_OutlineZOffset * distScale);
                OUT.positionCS = TransformWorldToHClip(pushedWS);
                OUT.fogFactor = ComputeFogFactor(OUT.positionCS.z);
                return OUT;
            }

            half4 OutlineFrag(Varyings IN) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(IN);

                // Subtle albedo-tinted ink (Guilty Gear / Hi-Fi Rush style — never harsh dead black!)
                half3 albedo = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, IN.uv).rgb * _BaseColor.rgb;
                half3 inkCol = lerp(_OutlineColor.rgb, _OutlineColor.rgb * (albedo + 0.35h), 0.30h);
                inkCol = MixFog(inkCol, IN.fogFactor);
                return half4(inkCol, 1.0h);
            }
            ENDHLSL
        }

        // =====================================================================
        // PASS 3: SHADOW CASTER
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
            #pragma vertex ShadowVert
            #pragma fragment ShadowFrag
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #pragma multi_compile_instancing

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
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
                float3 positionWS : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST;
                half4  _BaseColor;
                half4  _EmissionColor;
                half4  _MidBandTint;
                half4  _ShadowTint;
                half4  _RimColor;
                half4  _CarryRimColor;
                half4  _OutlineColor;
                half   _Metallic;
                half   _Smoothness;
                half   _BumpScale;
                half   _OcclusionStrength;
                half   _CelThreshold;
                half   _CelSmoothness;
                half   _MidBandWidth;
                half   _ShadowStrength;
                half   _SpecThreshold;
                half   _SpecSmoothness;
                half   _SpecStrength;
                half   _RimStrength;
                half   _RimPower;
                half   _RimSunWeight;
                half   _HalftoneStrength;
                float  _HalftoneScale;
                half   _CarryRimStrength;
                float  _OutlineWidth;
                float  _OutlineZOffset;
                float  _PikoPhaseFactor;
                float  _PikoPhaseOriginY;
            CBUFFER_END

            Varyings ShadowVert(Attributes IN)
            {
                Varyings OUT;
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_TRANSFER_INSTANCE_ID(IN, OUT);

                float3 posWS = TransformObjectToWorld(IN.positionOS.xyz);
                float3 normWS = TransformObjectToWorldNormal(IN.normalOS);
                OUT.positionWS = posWS;

                #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                    float3 lightDirectionWS = normalize(_LightPosition - posWS);
                #else
                    float3 lightDirectionWS = _LightDirection;
                #endif

                OUT.positionCS = TransformWorldToHClip(ApplyShadowBias(posWS, normWS, lightDirectionWS));
                #if UNITY_REVERSED_Z
                    OUT.positionCS.z = min(OUT.positionCS.z, UNITY_NEAR_CLIP_VALUE);
                #else
                    OUT.positionCS.z = max(OUT.positionCS.z, UNITY_NEAR_CLIP_VALUE);
                #endif
                return OUT;
            }

            half4 ShadowFrag(Varyings IN) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(IN);
                if (_PikoPhaseFactor > 0.001)
                {
                    if (_PikoPhaseFactor > 0.72) clip(-1.0);
                    float zNorm = saturate((IN.positionWS.y - _PikoPhaseOriginY) / 1.05);
                    float phaseMap = lerp(-0.15, 1.16, _PikoPhaseFactor);
                    clip(zNorm + 0.25 - phaseMap);
                }
                return 0;
            }
            ENDHLSL
        }

        // =====================================================================
        // PASS 4: DEPTH ONLY
        // =====================================================================
        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            ZWrite On
            ColorMask R
            Cull [_Cull]

            HLSLPROGRAM
            #pragma vertex DepthVert
            #pragma fragment DepthFrag
            #pragma multi_compile_instancing

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST;
                half4  _BaseColor;
                half4  _EmissionColor;
                half4  _MidBandTint;
                half4  _ShadowTint;
                half4  _RimColor;
                half4  _CarryRimColor;
                half4  _OutlineColor;
                half   _Metallic;
                half   _Smoothness;
                half   _BumpScale;
                half   _OcclusionStrength;
                half   _CelThreshold;
                half   _CelSmoothness;
                half   _MidBandWidth;
                half   _ShadowStrength;
                half   _SpecThreshold;
                half   _SpecSmoothness;
                half   _SpecStrength;
                half   _RimStrength;
                half   _RimPower;
                half   _RimSunWeight;
                half   _HalftoneStrength;
                float  _HalftoneScale;
                half   _CarryRimStrength;
                float  _OutlineWidth;
                float  _OutlineZOffset;
                float  _PikoPhaseFactor;
                float  _PikoPhaseOriginY;
            CBUFFER_END

            Varyings DepthVert(Attributes IN)
            {
                Varyings OUT;
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_TRANSFER_INSTANCE_ID(IN, OUT);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(OUT);
                OUT.positionWS = TransformObjectToWorld(IN.positionOS.xyz);
                OUT.positionCS = TransformWorldToHClip(IN.positionOS.xyz);
                return OUT;
            }

            half4 DepthFrag(Varyings IN) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(IN);
                if (_PikoPhaseFactor > 0.001)
                {
                    if (_PikoPhaseFactor > 0.85) clip(-1.0);
                    float zNorm = saturate((IN.positionWS.y - _PikoPhaseOriginY) / 1.05);
                    float phaseMap = lerp(-0.15, 1.16, _PikoPhaseFactor);
                    clip(zNorm + 0.25 - phaseMap);
                }
                return 0;
            }
            ENDHLSL
        }
    }
    Fallback "Universal Render Pipeline/Lit"
}
