Shader "KALYEAH/NardaV5DomainCloudURP"
{
    Properties
    {
        [HDR] _TopMintColor("Top Sunlit Mint-Seafoam", Color) = (0.61, 0.97, 0.92, 1)
        [HDR] _TopCreamColor("Top Sunlit Chalk-Cream", Color) = (1.00, 0.98, 0.90, 1)
        [HDR] _TopGoldColor("Top Sunlit Honey-Gold", Color) = (1.00, 0.89, 0.50, 1)
        [HDR] _ShadowMintColor("Valley Cool Sky-Teal Shadow", Color) = (0.32, 0.69, 0.73, 1)
        [HDR] _ShadowMidColor("Valley Mid Pastel Lavender-Peach", Color) = (0.73, 0.70, 0.72, 1)
        [HDR] _ShadowGoldColor("Valley Warm Sunset Apricot Shadow", Color) = (0.88, 0.61, 0.43, 1)
        [HDR] _RimColor("Backlit Cream-Gold Rim", Color) = (1.00, 0.98, 0.92, 1)
        _Strength("Cloud Luminance", Range(0, 3)) = 1.06
        _RimStrength("Silhouette Rim Kiss", Range(0, 1)) = 0.36
        _ScrollSpeed("Cloud Texture Drift", Float) = 0.18
        _BreathAmp("Gentle Cumulus Breath Amp", Float) = 0.025
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Opaque"
            "Queue"="Geometry+5"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "ForwardDomainCloud"
            Cull Back
            ZWrite On

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                half4  color      : COLOR;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 posOS      : TEXCOORD0;
                float3 normalWS   : TEXCOORD1;
                float3 viewDirWS  : TEXCOORD2;
                half   bakedAO    : TEXCOORD3;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _TopMintColor;
                half4 _TopCreamColor;
                half4 _TopGoldColor;
                half4 _ShadowMintColor;
                half4 _ShadowMidColor;
                half4 _ShadowGoldColor;
                half4 _RimColor;
                float _Strength;
                float _RimStrength;
                float _ScrollSpeed;
                float _BreathAmp;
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
                return lerp(
                    lerp(lerp(n000, n100, f.x), lerp(n010, n110, f.x), f.y),
                    lerp(lerp(n001, n101, f.x), lerp(n011, n111, f.x), f.y),
                    f.z
                );
            }

            float fbm3(float3 p)
            {
                float v = 0.0; float a = 0.5;
                for (int k = 0; k < 3; k++) { v += a * vnoise3(p); p = p * 2.04 + float3(2.3, 5.1, 7.7); a *= 0.52; }
                return v;
            }

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                float3 pos = IN.positionOS.xyz;
                float w = sin(pos.x * 0.95 + _Time.y * 1.1 + pos.z * 0.85) * 0.65
                        + cos(pos.y * 1.35 - _Time.y * 0.9) * 0.35;
                pos += IN.normalOS * (w * _BreathAmp);

                VertexPositionInputs vpi = GetVertexPositionInputs(pos);
                OUT.positionCS = vpi.positionCS;
                OUT.posOS = pos;
                OUT.normalWS = TransformObjectToWorldNormal(IN.normalOS);
                OUT.viewDirWS = GetWorldSpaceViewDir(vpi.positionWS);
                OUT.bakedAO = IN.color.r;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float3 N = normalize(IN.normalWS);
                float3 V = normalize(IN.viewDirWS);
                float ndv = saturate(dot(N, V));
                float fresnel = pow(1.0 - ndv, 2.2);

                float3 flow = float3(_Time.y * _ScrollSpeed * 0.45, -_Time.y * _ScrollSpeed * 0.35, -_Time.y * _ScrollSpeed * 0.25);
                float n = fbm3(IN.posOS * 0.72 + flow);

                // Exact 1:1 Blender Diagonal Gradient mapped Blender(bx,by,bz) -> Unity(-bx,bz,-by):
                // Mint-Turquoise on Overview-Left (-X) & behind Opponent (+Z) <-> Honey-Gold on Overview-Right (+X) & behind Narda (-Z)!
                float colF = saturate(IN.posOS.x * 0.068 - IN.posOS.z * 0.095 + 0.48 + (n - 0.5) * 0.18);

                half3 topCol = lerp(_TopMintColor.rgb, _TopCreamColor.rgb, (half)smoothstep(0.16, 0.48, colF));
                topCol = lerp(topCol, _TopGoldColor.rgb, (half)smoothstep(0.48, 0.84, colF));

                half3 shdCol = lerp(_ShadowMintColor.rgb, _ShadowMidColor.rgb, (half)smoothstep(0.16, 0.50, colF));
                shdCol = lerp(shdCol, _ShadowGoldColor.rgb, (half)smoothstep(0.50, 0.84, colF));

                // Painterly sunlit top shading combined with real Blender-baked cumulus crevice AO!
                float3 sunDir = normalize(float3(0.36, 0.90, 0.24));
                float lit = smoothstep(-0.30, 0.74, dot(N, sunDir));
                float aoRemap = lerp(0.38, 1.0, smoothstep(0.24, 0.98, (float)IN.bakedAO));
                float shade = saturate(lit * aoRemap);

                half3 cloudCol = lerp(shdCol, topCol, (half)shade);
                cloudCol = lerp(cloudCol, _RimColor.rgb, (half)(fresnel * _RimStrength));
                return half4(cloudCol * (half)_Strength, 1.0);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
