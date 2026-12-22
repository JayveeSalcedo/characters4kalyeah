Shader "KALYEAH/NardaV5FluffyCloudURP"
{
    Properties
    {
        [HDR] _LeftMintColor("Left Mint-Jade Cloud", Color) = (0.32, 0.89, 0.81, 1)
        [HDR] _MidSeafoamColor("Mid Seafoam Cloud", Color) = (0.61, 0.95, 0.89, 1)
        [HDR] _CrownCreamColor("Sunlit Chalk-Cream Crown", Color) = (1.00, 0.96, 0.84, 1)
        [HDR] _RightGoldColor("Right Sunlit Honey-Gold Cloud", Color) = (1.00, 0.84, 0.50, 1)
        _ShadowTint("Underside Sky-Teal Shadow", Color) = (0.58, 0.77, 0.82, 1)
        _Strength("Cloud Scatter Brightness", Range(0, 4)) = 1.08
        _Alpha("Master Alpha", Range(0, 1)) = 0.88
        _FeatherPow("Edge Softness Power", Range(0.5, 3.0)) = 1.32
        _ScrollSpeed("Cloud Billow Speed", Float) = 0.55
        _PulseAmp("Organic Billow Amp", Float) = 0.032
        _GradBias("Gradient Side Bias", Range(-1, 1)) = 0.0
        _IsWindow("Is Center Mist Window (0=Cloud, 1=Window)", Float) = 0
        [Enum(UnityEngine.Rendering.CompareFunction)] _ZTest("ZTest", Float) = 4
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+66"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "ForwardV5FluffyCloud"
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            ZTest [_ZTest]
            Cull Off

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                float2 uv         : TEXCOORD0;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 posOS      : TEXCOORD0;
                float3 normalWS   : TEXCOORD1;
                float3 viewDirWS  : TEXCOORD2;
                float2 uv         : TEXCOORD3;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _LeftMintColor;
                half4 _MidSeafoamColor;
                half4 _CrownCreamColor;
                half4 _RightGoldColor;
                half4 _ShadowTint;
                float _Strength;
                float _Alpha;
                float _FeatherPow;
                float _ScrollSpeed;
                float _PulseAmp;
                float _GradBias;
                float _IsWindow;
            CBUFFER_END

            float hash31(float3 p)
            {
                p = frac(p * 0.1031);
                p += dot(p, p.yzx + 33.33);
                return frac((p.x + p.y) * p.z);
            }

            float vnoise3(float3 x)
            {
                float3 i = floor(x);
                float3 f = frac(x);
                f = f * f * (3.0 - 2.0 * f);
                float n000 = hash31(i + float3(0, 0, 0));
                float n100 = hash31(i + float3(1, 0, 0));
                float n010 = hash31(i + float3(0, 1, 0));
                float n110 = hash31(i + float3(1, 1, 0));
                float n001 = hash31(i + float3(0, 0, 1));
                float n101 = hash31(i + float3(1, 0, 1));
                float n011 = hash31(i + float3(0, 1, 1));
                float n111 = hash31(i + float3(1, 1, 1));
                float nx00 = lerp(n000, n100, f.x);
                float nx10 = lerp(n010, n110, f.x);
                float nx01 = lerp(n001, n101, f.x);
                float nx11 = lerp(n011, n111, f.x);
                float nxy0 = lerp(nx00, nx10, f.y);
                float nxy1 = lerp(nx01, nx11, f.y);
                return lerp(nxy0, nxy1, f.z);
            }

            float fbm3(float3 p)
            {
                float v = 0.0; float a = 0.5;
                for (int k = 0; k < 3; k++) { v += a * vnoise3(p); p = p * 2.06 + float3(2.3, 5.1, 7.7); a *= 0.52; }
                return v;
            }

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                float3 pos = IN.positionOS.xyz;
                // Gentle living cloud breath / billowing puff ripple
                float w = sin(pos.x * 2.8 + _Time.y * 3.4 + pos.y * 2.2) * 0.65
                        + cos(pos.y * 3.5 - _Time.y * 2.7 + pos.z * 2.0) * 0.35;
                pos += IN.normalOS * (w * _PulseAmp);

                VertexPositionInputs vpi = GetVertexPositionInputs(pos);
                OUT.positionCS = vpi.positionCS;
                OUT.posOS = pos;
                OUT.normalWS = TransformObjectToWorldNormal(IN.normalOS);
                OUT.viewDirWS = GetWorldSpaceViewDir(vpi.positionWS);
                OUT.uv = IN.uv;
                return OUT;
            }

            half3 SampleCloudGradient(float t)
            {
                t = saturate(t);
                half3 c = lerp(_LeftMintColor.rgb, _MidSeafoamColor.rgb, (half)smoothstep(0.14, 0.46, t));
                c = lerp(c, _CrownCreamColor.rgb, (half)smoothstep(0.46, 0.68, t));
                c = lerp(c, _RightGoldColor.rgb, (half)smoothstep(0.66, 0.88, t));
                return c;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float3 N = normalize(IN.normalWS);
                float3 V = normalize(IN.viewDirWS);
                float facing = saturate(abs(dot(N, V)));

                float3 flow = float3(-_Time.y * _ScrollSpeed * 0.45, -_Time.y * _ScrollSpeed * 0.85, _Time.y * _ScrollSpeed * 0.35);
                float n = fbm3(IN.posOS * 1.45 + flow);

                if (_IsWindow > 0.5)
                {
                    // Slot 1: Airy translucent swirling mist window inside the cloud archway (keeps enemies crystal-readable!)
                    float2 uv = IN.uv;
                    // UV.x=0 is camera-left (Blender -X -> Unity +X? Use posOS.x directly for guaranteed left-Mint -> right-Gold sync!)
                    float gradT = saturate(IN.posOS.x * 0.17 + 0.48 + (n - 0.5) * 0.22);
                    half3 wCol = lerp(_LeftMintColor.rgb, _RightGoldColor.rgb, (half)gradT);
                    float edgeX = smoothstep(0.0, 0.15, uv.x) * smoothstep(1.0, 0.85, uv.x);
                    float centerThin = lerp(0.16, 0.44, abs(uv.x - 0.5) * 2.0);
                    float topFade = smoothstep(0.98, 0.72, uv.y);
                    float a = saturate(edgeX * centerThin * topFade * (0.45 + 0.75 * n) * _Alpha);
                    return half4(wCol * (half)(_Strength * 1.12), (half)a);
                }

                // Slot 0: Fluffy 44-billow sunlit Pixar cloud archway!
                // Looking from behind Narda (+Z forward): Unity -X = Camera Left (Mint-Jade), Unity +X = Camera Right (Honey-Gold)!
                float grad = saturate(IN.posOS.x * 0.17 + 0.46 + _GradBias + IN.posOS.y * 0.11 + (n - 0.5) * 0.28);
                half3 baseCol = SampleCloudGradient(grad);

                // Painterly sunlit top vs cool sky-teal shadow underside (gives lush 3D Pixar puff volume!)
                float3 sunDir = normalize(float3(0.42, 0.82, 0.36));
                float sunTerm = N.y * 0.65 + dot(N, sunDir) * 0.35;
                float sunUp = smoothstep(-0.35, 0.72, sunTerm);
                half3 litTint = lerp(_ShadowTint.rgb, half3(1.0, 0.99, 0.95), (half)sunUp);
                half3 finalCol = baseCol * lerp(half3(1, 1, 1), litTint, (half)0.82) * (half)_Strength;

                // Soft Fresnel-feathered volumetric cloud edges (zero hard plastic spheres!)
                float softEdge = pow(facing, _FeatherPow);
                float alpha = saturate(softEdge * (0.56 + 0.46 * n) * _Alpha);
                return half4(finalCol, (half)alpha);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
