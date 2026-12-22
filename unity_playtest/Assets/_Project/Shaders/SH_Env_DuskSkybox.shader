Shader "BRANCH/Env/DuskSkybox"
{
    Properties
    {
        [Header(Painted Manila Bay Equirectangular Sky Dome)]
        [Toggle(_USE_PANORAMA)] _UsePanorama("Use Painted Panorama Texture", Float) = 1.0
        [NoScaleOffset] _MainTex("Painted Sky Panorama 2to1", 2D) = "white" {}
        _Tint("Sky Tint", Color) = (1.0, 1.0, 1.0, 1.0)
        _Exposure("Sky Exposure", Range(0.25, 2.5)) = 1.05
        _Rotation("Yaw Rotation Degrees", Range(0, 360)) = 0.0

        [Header(Procedural Fallback Gradient When No Texture)]
        _ZenithColor("Zenith Dusk Indigo", Color) = (0.294, 0.306, 0.490, 1)
        _MidSkyColor("Upper Mid Mauve Violet", Color) = (0.557, 0.431, 0.573, 1)
        _PeachColor("Lower Sunset Apricot", Color) = (0.929, 0.678, 0.482, 1)
        _HorizonColor("Luminous Gold Horizon", Color) = (0.980, 0.851, 0.620, 1)
        _NadirColor("Nadir Shadow Violet", Color) = (0.224, 0.216, 0.322, 1)

        [Header(Soft Atmospheric Sun Mie Glow No Hard Circle)]
        _SunDirection("Sun Sky Direction Normalized", Vector) = (0.735, 0.4226, 0.530, 0)
        _SunHaloColor("Sun Mie Halo Color", Color) = (1.0, 0.76, 0.46, 1)
        _SunHaloPower("Sun Halo Tightness", Range(4.0, 48.0)) = 14.0
        _SunHaloIntensity("Sun Halo Strength", Range(0.0, 0.6)) = 0.18

        [Header(V5 Subtle Living High Dusk Cirrus Cloud Drift)]
        _CloudDriftSpeed("High Dusk Cloud Drift Speed", Range(0.0, 0.05)) = 0.0035
        _CloudDriftOpacity("High Dusk Cloud Drift Opacity", Range(0.0, 0.25)) = 0.085
    }

    SubShader
    {
        // Painted Manila Bay Golden-Hour Sky Dome (1 texture sample, <0.12 ms on mobile)
        Tags
        {
            "RenderPipeline" = "UniversalPipeline"
            "Queue" = "Background"
            "RenderType" = "Background"
            "PreviewType" = "Skybox"
        }
        Cull Off
        ZWrite Off

        Pass
        {
            Name "Skybox"

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex SkyVert
            #pragma fragment SkyFrag

            #pragma shader_feature_local _USE_PANORAMA

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);

            CBUFFER_START(UnityPerMaterial)
                half4  _Tint;
                half   _Exposure;
                float  _Rotation;
                half4  _ZenithColor;
                half4  _MidSkyColor;
                half4  _PeachColor;
                half4  _HorizonColor;
                half4  _NadirColor;
                float4 _SunDirection;
                half4  _SunHaloColor;
                half   _SunHaloPower;
                half   _SunHaloIntensity;
                float  _CloudDriftSpeed;
                half   _CloudDriftOpacity;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 viewDirWS  : TEXCOORD0;
            };

            Varyings SkyVert(Attributes input)
            {
                Varyings output;
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.viewDirWS  = input.positionOS.xyz;
                return output;
            }

            half4 SkyFrag(Varyings input) : SV_Target
            {
                float3 dir = normalize(input.viewDirWS);
                half3 sky;

            #if defined(_USE_PANORAMA)
                float rad = _Rotation * (3.14159265 / 180.0);
                float cs = cos(rad);
                float sn = sin(rad);
                float3 rdir = float3(dir.x * cs - dir.z * sn, dir.y, dir.x * sn + dir.z * cs);

                // Standard 2:1 Equirectangular lat-long UV (seamless horizontal wrap!)
                float u = atan2(rdir.x, rdir.z) * (1.0 / (2.0 * 3.14159265)) + 0.5;
                float v = asin(clamp(rdir.y, -1.0, 1.0)) * (1.0 / 3.14159265) + 0.5;
                sky = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, float2(u, v)).rgb * _Tint.rgb * _Exposure;
            #else
                half y = half(dir.y);
                sky = lerp(_HorizonColor.rgb, _PeachColor.rgb, smoothstep(0.0h, 0.08h, y));
                sky = lerp(sky, _MidSkyColor.rgb, smoothstep(0.08h, 0.35h, y));
                sky = lerp(sky, _ZenithColor.rgb, smoothstep(0.35h, 0.92h, y));
                sky = lerp(_NadirColor.rgb, sky, smoothstep(-0.18h, 0.01h, y));
            #endif

                // Soft organic atmospheric Mie warmth (zero MS-Paint hard white disc!)
                float3 sunDir = normalize(_SunDirection.xyz);
                half sunDot = half(saturate(dot(dir, sunDir)));
                half halo = half(pow(max(0.0001, float(sunDot)), float(_SunHaloPower))) * _SunHaloIntensity;
                sky += _SunHaloColor.rgb * halo;

                // V5 Subtle drifting high Manila dusk cirrus veil (keeps painted sunset horizon azimuth-locked!)
                half upperMask = smoothstep(0.08h, 0.34h, half(dir.y)) * smoothstep(0.95h, 0.42h, half(dir.y));
                if (_CloudDriftOpacity > 0.001h && upperMask > 0.001h)
                {
                    float2 cloudUV = dir.xz * rcp(max(dir.y + 0.22, 0.24));
                    float2 driftA  = cloudUV * float2(0.85, 1.45) + float2(_Time.y * _CloudDriftSpeed * 2.2, _Time.y * _CloudDriftSpeed * 0.7);
                    float2 driftB  = cloudUV * float2(1.75, 0.95) - float2(_Time.y * _CloudDriftSpeed * 1.4, -_Time.y * _CloudDriftSpeed * 0.9);
                    half wispA = half(sin(driftA.x + cos(driftA.y * 1.35)) * 0.5 + 0.5);
                    half wispB = half(cos(driftB.y - sin(driftB.x * 1.15)) * 0.5 + 0.5);
                    half cirrus = smoothstep(0.42h, 0.86h, wispA * 0.62h + wispB * 0.38h) * upperMask;
                    half3 cirrusTint = lerp(_MidSkyColor.rgb * 1.18h, _PeachColor.rgb * 1.08h, saturate(sunDot * 0.85h + 0.15h));
                    sky = lerp(sky, cirrusTint, cirrus * _CloudDriftOpacity);
                }

                return half4(sky, 1.0h);
            }
            ENDHLSL
        }
    }

    FallBack Off
}
