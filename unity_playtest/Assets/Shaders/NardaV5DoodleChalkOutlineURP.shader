Shader "KALYEAH/NardaV5DoodleChalkOutlineURP"
{
    Properties
    {
        [HDR] _ChalkWarm("Warm Chalk Cream Dust", Color) = (1.00, 0.97, 0.90, 1)
        [HDR] _ChalkWhite("Luminous Tisa Chalk White", Color) = (1.00, 1.00, 0.98, 1)
        _Strength("Chalk Glow Strength", Range(0, 6)) = 1.95
        _Alpha("Master Alpha", Range(0, 1)) = 1.0
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+76"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "ForwardV5DoodleOutline"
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
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 posOS      : TEXCOORD0;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _ChalkWarm;
                half4 _ChalkWhite;
                float _Strength;
                float _Alpha;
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
                OUT.positionCS = TransformObjectToHClip(IN.positionOS.xyz);
                OUT.posOS = IN.positionOS.xyz;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float n = vnoise3(IN.posOS * 46.0);
                half3 col = lerp(_ChalkWarm.rgb, _ChalkWhite.rgb, (half)n);
                return half4(col * (half)_Strength, (half)saturate(_Alpha));
            }
            ENDHLSL
        }
    }
    FallBack Off
}
