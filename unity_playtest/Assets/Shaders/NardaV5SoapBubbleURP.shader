Shader "KALYEAH/NardaV5SoapBubbleURP"
{
    Properties
    {
        [HDR] _CyanTint("Iridescent Mint-Cyan", Color) = (0.35, 0.98, 0.95, 1)
        [HDR] _PinkTint("Iridescent Lavender-Pink", Color) = (0.96, 0.67, 1.00, 1)
        [HDR] _GoldTint("Iridescent Sunburst Gold", Color) = (1.00, 0.88, 0.48, 1)
        [HDR] _GlintColor("Sunlit Specular Glint", Color) = (1.00, 0.99, 0.96, 1)
        _Strength("Rainbow Rim Emission", Range(0, 6)) = 1.95
        _Alpha("Master Alpha", Range(0, 1)) = 0.96
        _SwirlSpeed("Thin-Film Swirl Speed", Float) = 0.75
        [Enum(UnityEngine.Rendering.CompareFunction)] _ZTest("ZTest", Float) = 4
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+72"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "ForwardV5SoapBubble"
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            ZTest [_ZTest]
            Cull Back

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 posOS      : TEXCOORD0;
                float3 normalWS   : TEXCOORD1;
                float3 viewDirWS  : TEXCOORD2;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _CyanTint;
                half4 _PinkTint;
                half4 _GoldTint;
                half4 _GlintColor;
                float _Strength;
                float _Alpha;
                float _SwirlSpeed;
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

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                VertexPositionInputs vpi = GetVertexPositionInputs(IN.positionOS.xyz);
                OUT.positionCS = vpi.positionCS;
                OUT.posOS = IN.positionOS.xyz;
                OUT.normalWS = TransformObjectToWorldNormal(IN.normalOS);
                OUT.viewDirWS = GetWorldSpaceViewDir(vpi.positionWS);
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float3 N = normalize(IN.normalWS);
                float3 V = normalize(IN.viewDirWS);
                float ndv = saturate(dot(N, V));
                float fresnel = pow(1.0 - ndv, 2.25);

                // Animated thin-film iridescent rainbow swirl across the soap bubble!
                float swirl = vnoise3(IN.posOS * 2.8 + float3(_Time.y * _SwirlSpeed, -_Time.y * _SwirlSpeed * 0.7, 0.0));
                float ir = frac(fresnel * 1.15 + swirl * 0.65);

                half3 rb = lerp(_CyanTint.rgb, _PinkTint.rgb, (half)smoothstep(0.10, 0.42, ir));
                rb = lerp(rb, _GoldTint.rgb, (half)smoothstep(0.42, 0.72, ir));
                rb = lerp(rb, _GlintColor.rgb, (half)smoothstep(0.72, 0.96, ir));

                // Crisp Pixar sunlit specular dot highlight on upper-left/sun side!
                float3 L = normalize(float3(0.45, 0.80, 0.38));
                float3 H = normalize(L + V);
                float spec = pow(saturate(dot(N, H)), 64.0);
                float spec2 = pow(saturate(dot(N, normalize(float3(-0.55, 0.55, -0.45) + V))), 36.0) * 0.55;
                float glint = saturate(spec + spec2);

                half3 col = rb * (half)(_Strength * (0.55 + 0.75 * fresnel)) + _GlintColor.rgb * (half)(glint * 3.8);
                // Crystal-clear airy 0.09 center -> luminous 0.92 rainbow rim + bright opaque specular highlight!
                float alpha = saturate((0.09 + 0.85 * fresnel + glint * 0.95) * _Alpha);
                return half4(col, (half)alpha);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
