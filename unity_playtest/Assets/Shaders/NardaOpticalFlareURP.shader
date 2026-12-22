Shader "KALYEAH/NardaOpticalFlareURP"
{
    Properties
    {
        [HDR] _CoreColor("Flare Core Color", Color) = (1.00, 0.96, 0.80, 1)
        [HDR] _EdgeColor("Flare Streak Color", Color) = (1.00, 0.72, 0.16, 1)
        _Strength("Emission Strength", Range(0, 12)) = 3.2
        _Alpha("Master Alpha", Range(0, 1)) = 0.96
        _PowU("Lengthwise Taper Power", Range(0.5, 6)) = 2.6
        _PowV("Widthwise Softness Power", Range(0.5, 6)) = 2.2
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+70"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "ForwardOpticalFlare"
            Blend SrcAlpha One
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv         : TEXCOORD0;
                half4  color      : COLOR;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv         : TEXCOORD0;
                half4  color      : COLOR;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _CoreColor;
                half4 _EdgeColor;
                float _Strength;
                float _Alpha;
                float _PowU;
                float _PowV;
            CBUFFER_END

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                OUT.positionCS = TransformObjectToHClip(IN.positionOS.xyz);
                OUT.uv = IN.uv;
                OUT.color = IN.color;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                // 1:1 Blender make_feathered_flare_mat: blazing core -> 0.0 invisible tapered tips (ZERO polygon bars!)
                float du = saturate(1.0 - abs(IN.uv.x - 0.5) * 2.0);
                float dv = saturate(1.0 - abs(IN.uv.y - 0.5) * 2.0);
                float glow = pow(du, max(0.5, _PowU)) * pow(dv, max(0.5, _PowV));
                half3 col = lerp(_EdgeColor.rgb, _CoreColor.rgb, (half)glow) * (half)_Strength * IN.color.rgb;
                float a = saturate(glow * _Alpha * IN.color.a);
                return half4(col, (half)a);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
