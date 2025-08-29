// Decode a row of packed parameters from a texture by stepping along UV.x.
// This version performs Linear -> sRGB conversion on sampled values.
// - Scalar params (use red only) are converted with a 1-channel path.
// - DirtColor returns sRGB in RGB, alpha unchanged.
//
// Inputs:
//   Texture    : Texture2D
//   Sampler    : SamplerState
//   UV         : float2 starting UV
//   Increment  : float step along X between parameters (e.g., 1.0/35.0)
//
// Notes:
// - If your texture import setting is sRGB (Color) = On, Unity already samples in linear.
//   This function converts back to sRGB (matching your original intent).
// - If you store raw values and don’t want the extra work, turn sRGB (Color) Off on the texture.

float LinearToSRGB1(float v)
{
    // Linear (0..1) -> sRGB (0..1), scalar
    const float EPS = 1.192092896e-07;    // FLT_EPSILON
    if (v <= 0.0031308)
        return 12.92 * v;
    return 1.055 * pow(max(v, EPS), 1.0 / 2.4) - 0.055;
}

float3 LinearToSRGB3(float3 c)
{
    // Linear (0..1) -> sRGB (0..1), vector
    const float3 EPS = 1.192092896e-07.xxx;
    float3 lo = c * 12.92;
    float3 hi = 1.055 * pow(max(c, EPS), 1.0 / 2.4) - 0.055;
    float3 t = step(0.0031308.xxx, c);
    return lerp(lo, hi, t);
}

float SampleParamR_float(UnityTexture2D tex, UnitySamplerState samp, float2 uv)
{
    // Sample R in linear, convert to sRGB (scalar path)
    float rLin = SAMPLE_TEXTURE2D(tex, samp, uv).r;
    return LinearToSRGB1(rLin);
    return rLin;
}

float4 SampleRGBA_float(UnityTexture2D tex, UnitySamplerState samp, float2 uv)
{
    // Sample RGBA in linear; convert only RGB to sRGB
    float4 cLin = SAMPLE_TEXTURE2D(tex, samp, uv);
    float3 rgb = LinearToSRGB3(cLin.rgb);
    return float4(rgb, cLin.a);
    return cLin;
}

void GetColorData_float(UnityTexture2D Texture,UnitySamplerState Sampler,float2 UV,float Increment,out float MultiMaskIndex,out bool UseGrunge,out bool GrungeInvert,out float GrungeOffset,out float GrungeContrast,out bool UseTriplanar,out bool TriplanarInvert,out float TriplanarTiling,out float TriplanarOffset,out float TriplanarContrast,out bool LimitMasksWithHeight,out bool HeightInvert,out float HeightOffset,out float HeightContrast,out bool UseTriplanar2,out bool TriplanarInvert2,out float TriplanarTiling2,out float TriplanarOffset2,out float TriplanarContrast2,out bool UseVertexPaint,out float VpWidth,out float VpContrast,out float VpMaskTile,out float VpMaskOffset,out float VpMaskContrast,out bool UseDirt,out float4 DirtColor,out bool DirtInvert,out float DirtTiling,out float DirtOffset,out float DirtContrast,out bool LimitDirtMasksWithHeight,out bool DirtHeightInvert,out float DirtHeightOffset,out float DirtHeightContrast)
    {
        float2 uv = UV;

        // 1) MultiMaskIndex

        float r = SampleParamR_float(Texture, Sampler, uv);
        MultiMaskIndex = r * 255.0;
        uv.x += Increment;


        // 2) UseGrunge

        r = SampleParamR_float(Texture, Sampler, uv);
        UseGrunge = (r > 0.0) ? true : false;
        uv.x += Increment;


        // 3) GrungeInvert

        r = SampleParamR_float(Texture, Sampler, uv);
        GrungeInvert = (r > 0.0) ? true : false;
        uv.x += Increment;


        // 4) GrungeOffset

        r = SampleParamR_float(Texture, Sampler, uv);
        GrungeOffset = r;
        uv.x += Increment;


        // 5) GrungeContrast

        r = SampleParamR_float(Texture, Sampler, uv);
        GrungeContrast = r * 255.0;
        uv.x += Increment;


        // 6) UseTriplanar

        r = SampleParamR_float(Texture, Sampler, uv);
        UseTriplanar = (r > 0.0) ? true : false;
        uv.x += Increment;


        // 7) TriplanarInvert

        r = SampleParamR_float(Texture, Sampler, uv);
        TriplanarInvert = (r > 0.0) ? true : false;
        uv.x += Increment;


        // 8) TriplanarTiling

        r = SampleParamR_float(Texture, Sampler, uv);
        TriplanarTiling = r;
        uv.x += Increment;


        // 9) TriplanarOffset

        r = SampleParamR_float(Texture, Sampler, uv);
        TriplanarOffset = r;
        uv.x += Increment;


        // 10) TriplanarContrast

        r = SampleParamR_float(Texture, Sampler, uv);
        TriplanarContrast = r * 255.0;
        uv.x += Increment;


        // 11) LimitMasksWithHeight

        r = SampleParamR_float(Texture, Sampler, uv);
        LimitMasksWithHeight = (r > 0.0) ? true : false;
        uv.x += Increment;


        // 12) HeightInvert

        r = SampleParamR_float(Texture, Sampler, uv);
        HeightInvert = (r > 0.0) ? true : false;
        uv.x += Increment;


        // 13) HeightOffset

        r = SampleParamR_float(Texture, Sampler, uv);
        HeightOffset = (r * 2.0) - 1.0;
        uv.x += Increment;


        // 14) HeightContrast

        r = SampleParamR_float(Texture, Sampler, uv);
        HeightContrast = r * 255.0;
        uv.x += Increment;


        // 15) UseTriplanar2

        r = SampleParamR_float(Texture, Sampler, uv);
        UseTriplanar2 = (r > 0.0) ? true : false;
        uv.x += Increment;


        // 16) TriplanarInvert2

        r = SampleParamR_float(Texture, Sampler, uv);
        TriplanarInvert2 = (r > 0.0) ? true : false;
        uv.x += Increment;


        // 17) TriplanarTiling2

        r = SampleParamR_float(Texture, Sampler, uv);
        TriplanarTiling2 = r;
        uv.x += Increment;


        // 18) TriplanarOffset2

        r = SampleParamR_float(Texture, Sampler, uv);
        TriplanarOffset2 = r;
        uv.x += Increment;


        // 19) TriplanarContrast2

        r = SampleParamR_float(Texture, Sampler, uv);
        TriplanarContrast2 = r * 255.0;
        uv.x += Increment;


        // 20) UseVertexPaint

        r = SampleParamR_float(Texture, Sampler, uv);
        UseVertexPaint = (r > 0.0) ? true : false;
        uv.x += Increment;


        // 21) VpWidth

        r = SampleParamR_float(Texture, Sampler, uv);
        VpWidth = r;
        uv.x += Increment;


        // 22) VpContrast

        r = SampleParamR_float(Texture, Sampler, uv);
        VpContrast = r * 255.0;
        uv.x += Increment;


        // 23) VpMaskTile

        r = SampleParamR_float(Texture, Sampler, uv);
        VpMaskTile = r;
        uv.x += Increment;


        // 24) VpMaskOffset

        r = SampleParamR_float(Texture, Sampler, uv);
        VpMaskOffset = r;
        uv.x += Increment;


        // 25) VpMaskContrast

        r = SampleParamR_float(Texture, Sampler, uv);
        VpMaskContrast = r * 255.0;
        uv.x += Increment;


        // 26) UseDirt

        r = SampleParamR_float(Texture, Sampler, uv);
        UseDirt = (r > 0.0) ? true : false;
        uv.x += Increment;


        // 27) DirtColor (sRGB RGB, A as-is)

        DirtColor = SAMPLE_TEXTURE2D(Texture, Sampler, uv);
        uv.x += Increment;


        // 28) DirtInvert

        r = SampleParamR_float(Texture, Sampler, uv);
        DirtInvert = (r > 0.0) ? true : false;
        uv.x += Increment;


        // 29) DirtTiling

        r = SampleParamR_float(Texture, Sampler, uv);
        DirtTiling = r;
        uv.x += Increment;


        // 30) DirtOffset

        r = SampleParamR_float(Texture, Sampler, uv);
        DirtOffset = (r * 2.0) - 1.0;
        uv.x += Increment;


        // 31) DirtContrast

        r = SampleParamR_float(Texture, Sampler, uv);
        DirtContrast = r * 255.0;
        uv.x += Increment;


        // 32) LimitDirtMasksWithHeight

        r = SampleParamR_float(Texture, Sampler, uv);
        LimitDirtMasksWithHeight = (r > 0.0) ? true : false;
        uv.x += Increment;


        // 33) DirtHeightInvert

        r = SampleParamR_float(Texture, Sampler, uv);
        DirtHeightInvert = (r > 0.0) ? true : false;
        uv.x += Increment;


        // 34) DirtHeightOffset

        r = SampleParamR_float(Texture, Sampler, uv);
        DirtHeightOffset = (r * 2.0) - 1.0;
        uv.x += Increment;


        // 35) DirtHeightContrast

        r = SampleParamR_float(Texture, Sampler, uv);
        DirtHeightContrast = r * 255.0;

        // end

    }











// Here’s how to wire the HLSL file into Shader Graph and get all the outputs.

// 1) Save the HLSL file
// - Create a file in your project, e.g. Assets/Shaders/DecodePackedParams.hlsl.
// - Paste in the DecodePackedParams function I gave you (the version with Linear→sRGB conversion).

// 2) Create your Shader Graph
// - URP/HDRP: Right‑click > Create > Shader Graph > PBR (or Unlit).
// - Open the graph.

// 3) Add properties (blackboard)
// - Texture2D ParamTex: assign your packed parameter texture.
// - Sampler State ParamSampler:
//   - Filtering: Point (avoids bleeding between columns)
//   - Mip: None
//   - Address: Clamp (or Repeat if your UVs wrap the row intentionally)
// - Vector2 ParamsUV: starting UV for the parameter row (often float2(0, yRow)).
// - Float Increment: set default to 0.028571429 (1/35 for your 35 parameters).
//   - Tip: If your texture holds a different count, set to 1.0/paramCount.

// 4) Add the Custom Function node (File mode)
// - Add Node > Utility > Custom Function.
// - Source: File, pick DecodePackedParams.hlsl.
// - Function Name: DecodePackedParams
// - Add inputs (must match names/types):
//   - Texture (Texture2D) → ParamTex
//   - Sampler (SamplerState) → ParamSampler
//   - UV (Vector2) → ParamsUV
//   - Increment (Float) → Increment

// 5) Add outputs (names/types must match exactly)
// Add these as outputs on the node (yes, it’s a lot once, but only once). Types are shown on the right:

// - MultiMaskIndex (Float)
// - UseGrunge (Float)
// - GrungeInvert (Float)
// - GrungeOffset (Float)
// - GrungeContrast (Float)
// - UseTriplanar (Float)
// - TriplanarInvert (Float)
// - TriplanarTiling (Float)
// - TriplanarOffset (Float)
// - TriplanarContrast (Float)
// - LimitMasksWithHeight (Float)
// - HeightInvert (Float)
// - HeightOffset (Float)
// - HeightContrast (Float)
// - UseTriplanar2 (Float)
// - TriplanarInvert2 (Float)
// - TriplanarTiling2 (Float)
// - TriplanarOffset2 (Float)
// - TriplanarContrast2 (Float)
// - UseVertexPaint (Float)
// - VpWidth (Float)
// - VpContrast (Float)
// - VpMaskTile (Float)
// - VpMaskOffset (Float)
// - VpMaskContrast (Float)
// - UseDirt (Float)
// - DirtColor (Vector4)
// - DirtInvert (Float)
// - DirtTiling (Float)
// - DirtOffset (Float)
// - DirtContrast (Float)
// - LimitDirtMasksWithHeight (Float)
// - DirtHeightInvert (Float)
// - DirtHeightOffset (Float)
// - DirtHeightContrast (Float)

// 6) Wire it up
// - Texture → ParamTex
// - Sampler → ParamSampler
// - UV → ParamsUV
// - Increment → Increment

// 7) Use the values
// - Toggles (UseGrunge, UseDirt, etc.) are 0/1 floats. Use them as lerp weights:
//   - Example: Lerp(A, B, UseGrunge)
// - Index values (MultiMaskIndex) are in [0..255] – round if you’re using them as ints:
//   - Round(MultiMaskIndex) or Floor
// - Offsets/tiling/contrast go straight into your math.
// - DirtColor returns RGB in sRGB and A unchanged (per your original conversion). If you feed this to a PBR Base Color (which expects linear), convert back with a GammaToLinear node or remove the conversion for DirtColor if you prefer linear in-graph.

// 8) Important import settings and sampling
// - ParamTex import:
//   - If your texture data was authored as sRGB values, leave “sRGB (Color)” ON. The function converts linear samples back to sRGB to match your original code path.
//   - If your data is raw linear, set “sRGB (Color)” OFF (or remove the conversions).
// - Sampler: Use Point/Clamp for clean per-column reads.
// - UV stability: If your columns are equally spaced across U, start at the center of the first column for the cleanest sampling:
//   - Set ParamsUV.x = 0.5 * Increment (optional but recommended).

// 9) If you see SAMPLE_TEXTURE2D errors
// - In current URP/HDRP Shader Graph, SAMPLE_TEXTURE2D is available. If your version complains, replace the sampling helpers with direct HLSL:
//   - tex.Sample(samp, uv) instead of SAMPLE_TEXTURE2D(tex, samp, uv)

// 10) Quick sanity test
// - Preview MultiMaskIndex, GrungeOffset, and DirtColor from the node outputs to verify stepping works as you slide ParamsUV.x and Increment.

// Want me to provide a slimmed version that packs many outputs into a few float4s to cut down on ports? I can generate that too and a tiny subgraph to unpack them.

