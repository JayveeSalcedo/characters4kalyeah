Shader "KALYEAH/NardaV5DoodleChalkFillURP"
{
    Properties
    {
        [HDR] _CoreColor("Shaded Chalk Core", Color) = (0.94, 0.61, 0.20, 1)
        [HDR] _MidColor("Sunlit Chalk Mid", Color) = (1.00, 0.80, 0.35, 1)
        [HDR] _RimColor("Luminous Chalk Rim", Color) = (1.00, 0.96, 0.77, 1)
        [HDR] _RuleLineColor("Pad Paper Rule Color", Color) = (0.32, 0.80, 0.78, 1)
        [HDR] _MarginLineColor("Pad Paper Margin Color", Color) = (0.99, 0.61, 0.64, 1)
        _Strength("Chalk Glow Strength", Range(0, 4)) = 1.25
        _CoreAlpha("Core Opacity", Range(0, 1)) = 0.84
        _RimAlpha("Rim Opacity", Range(0, 1)) = 0.98
        _Alpha("Master Alpha", Range(0, 1)) = 1.0
        _RuledPaper("Enable Ruled Pad Paper (0=No, 1=Yes)", Float) = 0.0
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+74"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "ForwardV5DoodleFill"
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite On
            Cull Back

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
                half4 _CoreColor;
                half4 _MidColor;
                half4 _RimColor;
                half4 _RuleLineColor;
                half4 _MarginLineColor;
                float _Strength;
                float _CoreAlpha;
                float _RimAlpha;
                float _Alpha;
                float _RuledPaper;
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
                return lerp(
                    lerp(lerp(hash31(i + float3(0,0,0)), hash31(i + float3(1,0,0)), f.x),
                         lerp(hash31(i + float3(0,1,0)), hash31(i + float3(1,1,0)), f.x), f.y),
                    lerp(lerp(hash31(i + float3(0,0,1)), hash31(i + float3(1,0,1)), f.x),
                         lerp(hash31(i + float3(0,1,1)), hash31(i + float3(1,1,1)), f.x), f.y),
                    f.z
                );
            }

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                VertexPositionInputs vpi = GetVertexPositionInputs(IN.positionOS.xyz);
                OUT.positionCS = vpi.positionCS;
                OUT.posOS = IN.positionOS.xyz;
                OUT.normalWS = TransformObjectToWorldNormal(IN.normalOS);
                OUT.viewDirWS = GetWorldSpaceViewDir(vpi.positionWS);
                OUT.uv = IN.uv;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float3 N = normalize(IN.normalWS);
                float3 V = normalize(IN.viewDirWS);
                float ndv = saturate(dot(N, V));
                float fres = pow(1.0 - ndv, 1.55);

                // Soft 3D painterly top-front shading so sculpted knuckles, curves & blades feel plush & 3D!
                float3 sunDir = normalize(float3(0.32, 0.76, 0.56));
                float lit = smoothstep(-0.35, 0.85, dot(N, sunDir));
                half3 col = lerp(_CoreColor.rgb, _MidColor.rgb, (half)lit);
                col = lerp(col, _RimColor.rgb, (half)fres);

                // Tactile sidewalk Tisa chalk powder grain!
                float dust = vnoise3(IN.posOS * 34.0) * 0.65 + vnoise3(IN.posOS * 72.0) * 0.35;
                float grain = lerp(0.74, 1.0, smoothstep(0.18, 0.72, dust));
                col *= (half)lerp(1.0, grain, 0.28);

                if (_RuledPaper > 0.5)
                {
                    float2 uv = IN.uv;
                    // 8 crisp horizontal pastel seafoam notebook rules inside top/bottom margins
                    float vf = frac(uv.y * 8.0);
                    float hLine = max(smoothstep(0.11, 0.0, vf), smoothstep(0.89, 1.0, vf));
                    float vMask = smoothstep(0.09, 0.13, uv.y) * smoothstep(0.91, 0.87, uv.y);
                    col = lerp(col, _RuleLineColor.rgb, (half)(hLine * vMask * 0.72));

                    // Iconic Filipino pad-paper coral-red vertical left margin at u = 0.22!
                    float mDist = abs(uv.x - 0.22);
                    float mLine = smoothstep(0.024, 0.004, mDist);
                    col = lerp(col, _MarginLineColor.rgb, (half)(mLine * 0.82));
                }

                float alpha = saturate(lerp(_CoreAlpha, _RimAlpha, fres) * _Alpha);
                return half4(col * (half)_Strength, (half)alpha);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
