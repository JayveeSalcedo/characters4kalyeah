Shader "KALYEAH/NardaCelVFXURP"
{
    Properties
    {
        [MainTexture] _BaseMap("Base Map", 2D) = "white" {}
        // _ShaderMode: 0 = Blender 3-Stop LayerWeight Cel Mesh | 1 = Blender 7-Band Mint-Gold-Cream Ribbon | 2 = Blender 5-Band Gold-Cream Ribbon
        _ShaderMode("Shader Mode (0=Cel3, 1=RibbonMG, 2=RibbonGold)", Float) = 0.0
        [HDR] _Color("Core Color (Facing 0.0)", Color) = (1.0, 0.72, 0.14, 1)
        [HDR] _MidColor("Mid Color (Facing MidPos)", Color) = (1.0, 0.94, 0.68, 1)
        [HDR] _RimColor("Rim / Ink Color (Facing 0.84)", Color) = (0.003, 0.042, 0.028, 1)
        _Intensity("Core HDR Intensity", Range(0, 8)) = 1.85
        _MidIntensity("Mid HDR Intensity", Range(0, 8)) = 2.15
        _RimIntensity("Rim HDR Intensity", Range(0, 8)) = 0.55
        _MidPos("Mid Ramp Position", Range(0.1, 0.85)) = 0.52
        _Alpha("Opacity", Range(0, 1)) = 0.96
        _FresnelPower("Layer Weight Curve", Range(0.3, 4)) = 0.78
        _FadeEndsX("Ribbon UV.X End Taper (0..1)", Range(0, 1)) = 0.0
        _ScrollU("Scroll U", Float) = 0.0
        _ScrollV("Scroll V", Float) = 0.0
        [Enum(UnityEngine.Rendering.CullMode)] _Cull("Cull Mode", Float) = 0
        [Enum(Off,0,On,1)] _ZWrite("ZWrite", Float) = 0
        [Enum(UnityEngine.Rendering.BlendMode)] _SrcBlend("Src Blend", Float) = 5
        [Enum(UnityEngine.Rendering.BlendMode)] _DstBlend("Dst Blend", Float) = 10
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+65"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "ForwardNardaCelVFX"
            Blend [_SrcBlend] [_DstBlend]
            ZWrite [_ZWrite]
            Cull [_Cull]

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                float2 uv         : TEXCOORD0;
                half4  color      : COLOR;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD2;
                float3 normalWS   : TEXCOORD3;
                float2 uv         : TEXCOORD0;
                float2 rawUv      : TEXCOORD1;
                half4  color      : COLOR;
            };

            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);

            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST;
                float  _ShaderMode;
                half4  _Color;
                half4  _MidColor;
                half4  _RimColor;
                float  _Intensity;
                float  _MidIntensity;
                float  _RimIntensity;
                float  _MidPos;
                float  _Alpha;
                float  _FresnelPower;
                float  _FadeEndsX;
                float  _ScrollU;
                float  _ScrollV;
            CBUFFER_END

            // Exact Blender 7-band Ink -> Jade Mint -> Sunburst Gold -> Hot Chalk-Cream calligraphic stripe ramp across UV.y!
            half3 EvalBlenderRibbonMG(float v)
            {
                half3 cInk   = half3(0.015h, 0.145h, 0.105h);
                half3 cMint  = half3(0.055h, 0.780h, 0.455h);
                half3 cGold  = half3(1.000h, 0.620h, 0.085h);
                half3 cCream = half3(1.000h, 0.965h, 0.800h);

                if (v < 0.13)      return lerp(cInk,  cMint,  (half)saturate(v / 0.13));
                else if (v < 0.32) return lerp(cMint, cGold,  (half)saturate((v - 0.13) / 0.19));
                else if (v < 0.45) return lerp(cGold, cCream, (half)saturate((v - 0.32) / 0.13));
                else if (v < 0.56) return cCream;
                else if (v < 0.70) return lerp(cCream, cGold, (half)saturate((v - 0.56) / 0.14));
                else if (v < 0.88) return lerp(cGold,  cMint, (half)saturate((v - 0.70) / 0.18));
                else               return lerp(cMint,  cInk,  (half)saturate((v - 0.88) / 0.12));
            }

            // Exact Blender 5-band Sunburst Gold -> Honey Gold -> Hot Chalk-Cream ribbon ramp (Pitik Helix/Pinch & Ult Tether)!
            half3 EvalBlenderRibbonGold(float v)
            {
                half3 cAmber = half3(1.000h, 0.560h, 0.065h);
                half3 cGold  = half3(1.000h, 0.780h, 0.220h);
                half3 cCream = half3(1.000h, 0.965h, 0.800h);

                if (v < 0.34)      return lerp(cAmber, cGold,  (half)saturate(v / 0.34));
                else if (v < 0.47) return lerp(cGold,  cCream, (half)saturate((v - 0.34) / 0.13));
                else if (v < 0.55) return cCream;
                else if (v < 0.72) return lerp(cCream, cGold,  (half)saturate((v - 0.55) / 0.17));
                else               return lerp(cGold,  cAmber, (half)saturate((v - 0.72) / 0.28));
            }

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                VertexPositionInputs posIn = GetVertexPositionInputs(IN.positionOS.xyz);
                VertexNormalInputs normIn = GetVertexNormalInputs(IN.normalOS);
                OUT.positionCS = posIn.positionCS;
                OUT.positionWS = posIn.positionWS;
                OUT.normalWS = normIn.normalWS;
                OUT.rawUv = IN.uv;
                OUT.uv = TRANSFORM_TEX(IN.uv, _BaseMap) + float2(_ScrollU, _ScrollV) * _Time.y;
                OUT.color = IN.color;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float u = saturate(IN.rawUv.x);
                float v = saturate(IN.rawUv.y);

                // MODE 1 & MODE 2: Blender UV-Striped Calligraphic Ribbons!
                if (_ShaderMode > 0.5)
                {
                    half3 stripeRgb = (_ShaderMode < 1.5) ? EvalBlenderRibbonMG(v) : EvalBlenderRibbonGold(v);
                    // Crisp edge anti-aliased alpha along UV.y (exact Color Ramp.001 in Blender!)
                    float edgeV = smoothstep(0.0, 0.10, v) * smoothstep(1.0, 0.90, v);
                    float edgeU = lerp(1.0, smoothstep(0.0, 0.16, u) * smoothstep(1.0, 0.84, u), _FadeEndsX);
                    half3 rgb = stripeRgb * IN.color.rgb * (half)_Intensity;
                    half a = saturate((half)(edgeV * edgeU * _Alpha) * IN.color.a);
                    return half4(rgb, a);
                }

                // MODE 0: Exact Blender 3-Stop LayerWeight.Facing Cel Mesh Shader!
                half4 tex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, IN.uv);
                float3 N = normalize(IN.normalWS);
                float3 V = normalize(GetWorldSpaceViewDir(IN.positionWS));
                float ndv = saturate(abs(dot(N, V)));
                // Blender Layer Weight Facing (blend ~0.48)
                float facing = saturate(1.0 - pow(ndv, max(0.25, _FresnelPower)));

                float midP = clamp(_MidPos, 0.15, 0.80);
                float rimP = 0.86;
                half3 c0 = _Color.rgb    * (half)_Intensity;
                half3 c1 = _MidColor.rgb * (half)_MidIntensity;
                half3 c2 = _RimColor.rgb * (half)_RimIntensity;

                half3 rgb;
                if (facing < midP)
                    rgb = lerp(c0, c1, (half)smoothstep(0.0, midP, facing));
                else
                    rgb = lerp(c1, c2, (half)smoothstep(midP, rimP, facing));

                rgb *= tex.rgb * IN.color.rgb;
                half a = saturate(tex.a * _Color.a * IN.color.a * (half)_Alpha);
                return half4(rgb, a);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
