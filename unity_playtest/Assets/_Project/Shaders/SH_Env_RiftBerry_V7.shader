Shader "BRANCH/Env/RiftBerryV7"
{
    Properties
    {
        [Header(V7 Rift Touched Odd Berry Stylized Translucent Glow)]
        _BaseColor("Berry Deep Indigo Magenta Body", Color) = (0.44, 0.16, 0.56, 1)
        _SubsurfaceColor("Berry Inner Translucent Magenta", Color) = (0.76, 0.24, 0.84, 1)
        [HDR] _CyanRimColor("Rift Kissed Cyan Fresnel Rim", Color) = (0.34, 0.90, 1.00, 1)

        [Header(Soft Stylized Shading Specular Dew and Gentle Pulse)]
        _RimPower("Cyan Fresnel Rim Tightness", Range(1.2, 5.0)) = 2.6
        _RimIntensity("Cyan Fresnel Rim Strength", Range(0.0, 1.5)) = 0.72
        _EmissiveStrength("Inner Rift Luminescence", Range(0.0, 1.2)) = 0.42
        _SpecStrength("Dewdrop Highlight Strength", Range(0.0, 1.2)) = 0.48
        _PulseSpeed("Subtle Berry Pulse Speed", Float) = 1.4
    }

    SubShader
    {
        // V7 Stylized Rift-Touched Odd Berry Shader for Bridge A & B Berry Bushes:
        // - 0 textures (+0.00 MB VRAM), 0 keywords (0 extra variants!), 0 Depth/Opaque reads!
        // - Luminous translucent-looking indigo-magenta body + cyan-kissed Fresnel rim + crisp dewdrop catchlight!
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
            half4 _BaseColor;
            half4 _SubsurfaceColor;
            half4 _CyanRimColor;
            half  _RimPower;
            half  _RimIntensity;
            half  _EmissiveStrength;
            half  _SpecStrength;
            float _PulseSpeed;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "RiftBerryForward"
            Tags { "LightMode" = "UniversalForward" }

            ZWrite On
            Cull Back

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex BerryVert
            #pragma fragment BerryFrag

            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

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
                half3  normalWS   : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings BerryVert(Attributes input)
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

            half4 BerryFrag(Varyings input) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                half3 n = NormalizeNormalPerPixel(input.normalWS);
                half3 v = GetWorldSpaceNormalizeViewDir(input.positionWS);
                Light mainLight = GetMainLight();

                // Soft translucent wrap lighting (gives plump stylized Valorant berry volume!)
                half wrapNdl = saturate(dot(n, mainLight.direction) * 0.55h + 0.45h);
                half backLit = saturate(dot(-v, mainLight.direction) * 0.5h + 0.5h);
                half ndv     = saturate(dot(n, v));
                half fresnel = half(pow(max(0.0001, 1.0 - float(ndv)), float(_RimPower)));

                // Gentle world-offset luminescence pulse so berry clusters subtly breathe with rift energy
                float phase = input.positionWS.x * 2.3 + input.positionWS.z * 2.7;
                half pulse  = 0.88h + 0.12h * half(sin(_Time.y * _PulseSpeed + phase) * 0.5 + 0.5);

                // Plump indigo-magenta core -> translucent magenta subsurface scatter -> cyan-kissed Fresnel edge
                half3 bodyCol = lerp(_BaseColor.rgb, _SubsurfaceColor.rgb, saturate(wrapNdl * 0.72h + backLit * 0.35h));
                half3 litCol  = bodyCol * (mainLight.color * (wrapNdl * 0.65h) + half3(0.32h, 0.28h, 0.48h));
                half3 innerGlow = _SubsurfaceColor.rgb * (_EmissiveStrength * pulse * (0.45h + 0.55h * ndv));
                half3 cyanRim   = _CyanRimColor.rgb * (fresnel * _RimIntensity * pulse);

                // Crisp stylized specular berry dewdrop highlight
                half spec = BranchStylizedBevelSpec(n, mainLight.direction, v, 0.72h, _SpecStrength);
                half3 col = litCol + innerGlow + cyanRim + lerp(mainLight.color, _CyanRimColor.rgb, 0.35h) * spec;

                col = min(col, half3(1.30h, 1.30h, 1.45h));
                col = BranchApplyHeightFog(col, input.positionWS);
                return half4(col, 1.0h);
            }
            ENDHLSL
        }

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
            #pragma vertex BerryShadowVert
            #pragma fragment BerryShadowFrag

            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"

            float3 _LightDirection;
            float3 _LightPosition;

            struct Attributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings   { float4 positionCS : SV_POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };

            Varyings BerryShadowVert(Attributes input)
            {
                Varyings output = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, output);
                float3 posWS = TransformObjectToWorld(input.positionOS.xyz);
                float3 nWS   = TransformObjectToWorldNormal(input.normalOS);
            #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                float3 lDir = normalize(_LightPosition - posWS);
            #else
                float3 lDir = _LightDirection;
            #endif
                output.positionCS = ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(posWS, nWS, lDir)));
                return output;
            }

            half4 BerryShadowFrag(Varyings input) : SV_TARGET
            {
                UNITY_SETUP_INSTANCE_ID(input);
                return 0;
            }
            ENDHLSL
        }
    }

    FallBack Off
}
