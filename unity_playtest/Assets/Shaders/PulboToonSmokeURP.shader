Shader "KALYEAH/PulboToonSmokeURP"
{
    Properties
    {
        _LitColor       ("Sunlit Powder Color", Color)   = (1.0, 0.985, 0.945, 1.0)
        _MidColor       ("Mid Talcum Color", Color)      = (0.93, 0.96, 0.99, 1.0)
        _ShadowColor    ("Soft Sky Shadow", Color)       = (0.64, 0.75, 0.89, 1.0)
        _RimGlowColor   ("Sunlit Mist Halo", Color)      = (1.0, 0.97, 0.88, 1.0)
        _Alpha          ("Core Opacity", Range(0, 1))    = 0.86
        _EdgeFeather    ("Fresnel Edge Feather", Range(0.5, 4.0)) = 1.65
        _BillowAmp      ("Billow Displacement", Range(0, 0.35)) = 0.16
        _BillowFreq     ("Billow Frequency", Range(0.5, 8.0))   = 2.6
        _BillowSpeed    ("Billow Speed", Range(0, 4.0))         = 1.15
        _PhaseOffset    ("Lobe Phase Seed", Float)              = 0.0
    }

    SubShader
    {
        Tags
        {
            "RenderType" = "Transparent"
            "Queue" = "Transparent"
            "RenderPipeline" = "UniversalPipeline"
            "IgnoreProjector" = "True"
        }

        Pass
        {
            Name "PulboMistCore"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_fog
            #pragma multi_compile_instancing

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _LitColor;
                half4 _MidColor;
                half4 _ShadowColor;
                half4 _RimGlowColor;
                half  _Alpha;
                half  _EdgeFeather;
                half  _BillowAmp;
                half  _BillowFreq;
                half  _BillowSpeed;
                half  _PhaseOffset;
            CBUFFER_END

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
                float3 normalWS   : TEXCOORD1;
                float3 localDir   : TEXCOORD2;
                float  fogFactor  : TEXCOORD3;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            // Fast procedural 3D organic cloud wave (zero texture fetch needed, silky 60 FPS on mobile!)
            float CloudWave(float3 p, float t)
            {
                float w1 = sin(p.x * 2.1 + t * 1.15) * cos(p.y * 2.4 - t * 0.85) * sin(p.z * 2.0 + t * 0.95);
                float w2 = sin((p.x + p.z) * 3.6 - t * 1.45) * cos((p.y - p.x) * 3.1 + t * 1.10);
                return w1 * 0.65 + w2 * 0.35;
            }

            Varyings Vert(Attributes IN)
            {
                Varyings OUT;
                UNITY_SETUP_INSTANCE_ID(IN);
                UNITY_TRANSFER_INSTANCE_ID(IN, OUT);

                float3 nOS = normalize(IN.normalOS);
                float t = _Time.y * _BillowSpeed + _PhaseOffset;
                float3 sampleP = nOS * _BillowFreq;
                float disp = CloudWave(sampleP, t) * _BillowAmp;
                float3 displacedOS = IN.positionOS.xyz + nOS * disp;

                // Perturb normal softly using finite-difference wave slope so cel bands wrap organically!
                float dx = CloudWave(sampleP + float3(0.18, 0, 0), t) - CloudWave(sampleP - float3(0.18, 0, 0), t);
                float dy = CloudWave(sampleP + float3(0, 0.18, 0), t) - CloudWave(sampleP - float3(0, 0.18, 0), t);
                float dz = CloudWave(sampleP + float3(0, 0, 0.18), t) - CloudWave(sampleP - float3(0, 0, 0.18), t);
                float3 billowNormalOS = normalize(nOS - float3(dx, dy, dz) * (_BillowAmp * 1.65));

                VertexPositionInputs posInputs = GetVertexPositionInputs(displacedOS);
                OUT.positionCS = posInputs.positionCS;
                OUT.positionWS = posInputs.positionWS;
                OUT.normalWS = TransformObjectToWorldNormal(billowNormalOS);
                OUT.localDir = nOS;
                OUT.fogFactor = ComputeFogFactor(posInputs.positionCS.z);
                return OUT;
            }

            half4 Frag(Varyings IN) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(IN);

                half3 nWS = normalize((half3)IN.normalWS);
                half3 vWS = normalize((half3)GetWorldSpaceViewDir(IN.positionWS));
                Light mainLight = GetMainLight();
                half3 lDir = normalize(mainLight.direction);

                half NdotL = dot(nWS, lDir);
                // abs() supports double-sided Cull Off so clouds stay dense & misty when viewed from INSIDE the storm!
                half NdotV = saturate(abs(dot(nWS, vWS)));
                half upBias = saturate(IN.localDir.y * 0.5h + 0.5h);

                // Soft organic powder noise for airy misty wisp breakups on edges
                float t = _Time.y * (_BillowSpeed * 0.85) + _PhaseOffset;
                half wisp = (half)(CloudWave(IN.localDir * (_BillowFreq * 1.65), t) * 0.5 + 0.5);

                // 3-Tone Bright Clean Toon Cloud Shading (Cream-Lit -> Talcum-Mid -> Soft Periwinkle Shadow)
                half bandKey = NdotL * 0.72h + upBias * 0.28h + (wisp - 0.5h) * 0.22h;
                half midMask = smoothstep(-0.12h, 0.18h, bandKey);
                half litMask = smoothstep(0.28h, 0.56h, bandKey);

                half3 col = lerp(_ShadowColor.rgb, _MidColor.rgb, midMask);
                col = lerp(col, _LitColor.rgb, litMask);

                // Warm sunlit scattering halo along sunlit grazing wisps (airy baby-powder glow!)
                half sunRim = pow(1.0h - NdotV, 2.2h) * saturate(NdotL * 0.65h + 0.55h);
                col += _RimGlowColor.rgb * (sunRim * 0.26h);

                // Fresnel-feathered airy edge dissolve (ZERO hard sphere silhouette — melts seamlessly into mist sprites!)
                half fresnelCore = pow(NdotV, _EdgeFeather);
                half mistyEdge = smoothstep(0.06h, 0.58h, fresnelCore + (wisp - 0.42h) * 0.28h);
                half finalAlpha = saturate(mistyEdge * _Alpha);

                col = MixFog(col, IN.fogFactor);
                return half4(col, finalAlpha);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
