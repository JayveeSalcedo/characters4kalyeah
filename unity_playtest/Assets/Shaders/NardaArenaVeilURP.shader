Shader "KALYEAH/NardaArenaVeilURP"
{
    Properties
    {
        [HDR] _BodyColor("Veil Body Deep Forest-Teal", Color) = (0.004, 0.048, 0.040, 1)
        [HDR] _SeamColor("Ground Seam Cream-Gold", Color) = (1.0, 0.90, 0.50, 1)
        [HDR] _HaloColor("Upper Halo Mint", Color) = (0.14, 0.92, 0.68, 1)
        _Intensity("Base Intensity", Range(0, 6)) = 1.00
        _SeamIntensity("Seam Intensity", Range(0, 8)) = 2.05
        _SeamHeight("Ground Seam Height (0..1)", Range(0.02, 0.30)) = 0.11
        _BodyAlpha("Face-On Pocket Opacity", Range(0, 1)) = 0.994
        _FresnelAlpha("Grazing Rim Opacity Boost", Range(0, 0.5)) = 0.006
        _FresnelPower("Fresnel Power", Range(0.5, 6)) = 2.0
        _UpperHaloV("Upper Mint Halo V Height", Range(0.45, 0.92)) = 0.68
        _GlobalFade("Master Fade", Range(0, 1)) = 1.0
    }

    SubShader
    {
        Tags
        {
            "RenderType"="Transparent"
            "Queue"="Transparent+20"
            "RenderPipeline"="UniversalPipeline"
            "IgnoreProjector"="True"
        }

        Pass
        {
            Name "ForwardNardaArenaVeil"
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Front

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
                float3 positionWS : TEXCOORD1;
                float3 normalWS   : TEXCOORD2;
                float2 uv         : TEXCOORD0;
            };

            CBUFFER_START(UnityPerMaterial)
                half4 _BodyColor;
                half4 _SeamColor;
                half4 _HaloColor;
                float _Intensity;
                float _SeamIntensity;
                float _SeamHeight;
                float _BodyAlpha;
                float _FresnelAlpha;
                float _FresnelPower;
                float _UpperHaloV;
                float _GlobalFade;
            CBUFFER_END

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                VertexPositionInputs posIn = GetVertexPositionInputs(IN.positionOS.xyz);
                VertexNormalInputs normIn = GetVertexNormalInputs(IN.normalOS);
                OUT.positionCS = posIn.positionCS;
                OUT.positionWS = posIn.positionWS;
                OUT.normalWS = normIn.normalWS;
                OUT.uv = IN.uv;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float v = saturate(IN.uv.y);

                // 1. Crisp warm cream-gold ground contact bloom (exact Blender verify_sc01_hero_v2!)
                float seamLin = saturate(1.0 - v / max(0.01, _SeamHeight));
                float seam = pow(seamLin, 2.6);
                float lowerEmerald = pow(saturate(1.0 - v / 0.26), 2.0) * 0.14;

                // 2. Smooth fade ONLY at very top edge (above camera framing) so ZERO street buildings ghost through!
                float topFade = smoothstep(1.0, 0.92, v);

                // 3. Rich velvety dark Forest-Teal pocket dimension void (99.4% opaque)
                float3 N = normalize(IN.normalWS);
                float3 V = normalize(GetWorldSpaceViewDir(IN.positionWS));
                float fres = pow(saturate(1.0 - abs(dot(N, V))), _FresnelPower);
                float bodyA = saturate(_BodyAlpha + _FresnelAlpha * fres) * topFade;

                // 4. Exact Blender high-overhead subtle luminous Mint halo band (NEVER cuts across waist/faces!)
                float haloBreath = _UpperHaloV + sin(_Time.y * 1.4) * 0.012;
                float haloDist = abs(v - haloBreath);
                float haloCore = smoothstep(0.016, 0.0, haloDist) * 0.62;
                float haloGlow = smoothstep(0.085, 0.0, haloDist) * 0.18;
                float haloBand = (haloCore + haloGlow) * topFade;

                float alpha = saturate(max(bodyA, seam * 0.98) * _GlobalFade);

                half3 deepTop = _BodyColor.rgb * half3(0.45, 0.62, 0.65);
                half3 wallRgb = lerp(_BodyColor.rgb, deepTop, (half)saturate(v * 1.10)) * (half)_Intensity;
                wallRgb += half3(0.015, 0.20, 0.16) * (half)lowerEmerald;
                half3 col = lerp(wallRgb, _SeamColor.rgb * (half)_SeamIntensity, (half)(seam * 0.90));
                col += _HaloColor.rgb * (half)(haloBand * 1.55);

                return half4(col, (half)alpha);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
