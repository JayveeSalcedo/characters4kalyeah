Shader "KALYEAH/BLEND Stylized Water URP"
{
    Properties
    {
        _ShallowColor ("Shallow Aqua Color", Color) = (0.24, 0.78, 0.80, 0.76)
        _DeepColor ("Deep Teal Color", Color) = (0.09, 0.42, 0.52, 0.90)
        _FoamColor ("Foam & Ripple Color", Color) = (0.94, 0.99, 1.0, 0.96)
        _SpecColor ("Sun Specular Color", Color) = (1.0, 0.95, 0.82, 1.0)
        _FlowDir ("Flow Direction (XZ)", Vector) = (0.0, 1.0, 0.0, 0.0)
        _WaveSpeed ("Wave Speed", Range(0.0, 4.0)) = 1.15
        _WaveAmp ("Vertex Wave Amplitude", Range(0.0, 0.08)) = 0.014
        _WaveFreq ("Wave Frequency", Range(0.2, 8.0)) = 2.2
        _CausticScale ("Caustic Pattern Scale", Range(0.2, 6.0)) = 1.65
        _FoamStrength ("Surface Foam Strength", Range(0.0, 1.5)) = 0.55
        _SpecPower ("Specular Sharpness", Range(8.0, 256.0)) = 96.0
        _SpecIntensity ("Specular Intensity", Range(0.0, 3.0)) = 1.15
        _FresnelPower ("Fresnel Power", Range(0.5, 6.0)) = 2.6
        _InteractiveRipple ("Player Ripple (X,Z,StartTime,Intensity)", Vector) = (0, 0, -99, 0)
        _ProjectileRipple ("Splash Ripple (X,Z,StartTime,Intensity)", Vector) = (0, 0, -99, 0)
    }

    SubShader
    {
        Tags
        {
            "RenderType" = "Transparent"
            "Queue" = "Transparent"
            "RenderPipeline" = "UniversalPipeline"
        }

        Pass
        {
            Name "StylizedWaterForward"
            Tags { "LightMode" = "UniversalForward" }

            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                float2 uv         : TEXCOORD0;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS   : TEXCOORD1;
                float2 uv         : TEXCOORD2;
                float  fogFactor  : TEXCOORD3;
                float  waveHeight : TEXCOORD4;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _ShallowColor;
                half4 _DeepColor;
                half4 _FoamColor;
                half4 _SpecColor;
                float4 _FlowDir;
                float _WaveSpeed;
                float _WaveAmp;
                float _WaveFreq;
                float _CausticScale;
                float _FoamStrength;
                float _SpecPower;
                float _SpecIntensity;
                float _FresnelPower;
                float4 _InteractiveRipple;
                float4 _ProjectileRipple;
            CBUFFER_END

            float EvalRippleRing(float2 worldXZ, float4 rip, float nowTime)
            {
                float age = nowTime - rip.z;
                if (age < 0.0 || age > 2.2 || rip.w <= 0.001) return 0.0;
                float d = length(worldXZ - rip.xy);
                float radius = age * 2.15;
                float band1 = exp(-pow((d - radius) * 9.5, 2.0));
                float band2 = exp(-pow((d - max(0.0, radius - 0.34)) * 11.0, 2.0)) * 0.65;
                float fade = saturate(1.0 - age / 2.2);
                return (band1 + band2) * fade * fade * rip.w;
            }

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                float3 posWS = TransformObjectToWorld(IN.positionOS.xyz);
                float t = _Time.y * _WaveSpeed;
                float2 flow = normalize(_FlowDir.xy + float2(0.0001, 0.0001));
                float w1 = sin(dot(posWS.xz, flow) * _WaveFreq + t * 2.1);
                float w2 = cos((posWS.x * 1.4 - posWS.z * 1.1) * _WaveFreq * 0.8 - t * 1.7);
                float wave = (w1 * 0.6 + w2 * 0.4) * _WaveAmp;

                posWS.y += wave;

                OUT.positionWS = posWS;
                OUT.positionCS = TransformWorldToHClip(posWS);
                OUT.normalWS   = TransformObjectToWorldNormal(IN.normalOS);
                OUT.uv         = IN.uv;
                OUT.fogFactor  = ComputeFogFactor(OUT.positionCS.z);
                OUT.waveHeight = (w1 * 0.6 + w2 * 0.4);
                return OUT;
            }

            // Procedural stylized Pixar wave caustic cellular highlight (zero texture needed!)
            float StylizedCaustics(float2 p, float t)
            {
                float2 p1 = p * 1.35 + float2(t * 0.42, -t * 0.31);
                float2 p2 = p * 1.85 + float2(-t * 0.28, t * 0.47);
                float c1 = sin(p1.x + sin(p1.y * 1.3 + t)) * cos(p1.y + cos(p1.x * 1.1 - t));
                float c2 = sin(p2.x - cos(p2.y * 1.2 - t * 0.8)) * cos(p2.y + sin(p2.x * 1.4 + t * 0.9));
                float v = abs(c1 + c2);
                return smoothstep(0.68, 1.32, v);
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float t = _Time.y * _WaveSpeed;
                float2 flow = _FlowDir.xy * (t * 0.55);
                float2 wXZ = IN.positionWS.xz;

                // Perturbed stylized normal from flowing dual waves
                float nx = cos(wXZ.x * _WaveFreq * 1.6 + t * 2.2 + wXZ.y * 0.7) * 0.12
                         + sin(wXZ.y * _WaveFreq * 2.1 - t * 1.9) * 0.08;
                float nz = sin(wXZ.y * _WaveFreq * 1.5 - t * 2.0 - wXZ.x * 0.6) * 0.12
                         + cos(wXZ.x * _WaveFreq * 2.3 + t * 1.6) * 0.08;
                float3 N = normalize(float3(nx, 1.0, nz));
                float3 V = normalize(GetWorldSpaceViewDir(IN.positionWS));

                // Shallow-to-deep turquoise Fresnel blend
                float ndotv = saturate(dot(N, V));
                float fresnel = pow(1.0 - ndotv, _FresnelPower);
                half3 waterCol = lerp(_DeepColor.rgb, _ShallowColor.rgb, saturate(0.32 + fresnel * 0.75 + IN.waveHeight * 0.14));

                // Dual stylized caustics & gentle bright foam ribbons
                float caustics = StylizedCaustics((wXZ - flow) * _CausticScale, t * 0.7);
                waterCol = lerp(waterCol, _FoamColor.rgb, caustics * _FoamStrength * 0.36);

                // Sun specular sparkle (crisp Pixar stylized highlight!)
                Light mainLight = GetMainLight();
                float3 H = normalize(mainLight.direction + V);
                float spec = pow(saturate(dot(N, H)), _SpecPower);
                float toonSpec = smoothstep(0.18, 0.55, spec) * _SpecIntensity;
                waterCol += _SpecColor.rgb * mainLight.color * toonSpec;

                // Live interactive ripple rings from player footsteps & slingshot splashes!
                float rPlayer = EvalRippleRing(wXZ, _InteractiveRipple, _Time.y);
                float rProj   = EvalRippleRing(wXZ, _ProjectileRipple, _Time.y);
                float ripFoam = saturate(rPlayer + rProj);
                waterCol = lerp(waterCol, _FoamColor.rgb, ripFoam * 0.92);

                half alpha = saturate(lerp(_ShallowColor.a, _DeepColor.a, 0.45 + fresnel * 0.45) + ripFoam * 0.30 + toonSpec * 0.25);
                waterCol = MixFog(waterCol, IN.fogFactor);
                return half4(waterCol, alpha);
            }
            ENDHLSL
        }
    }
    FallBack "Universal Render Pipeline/Lit"
}
