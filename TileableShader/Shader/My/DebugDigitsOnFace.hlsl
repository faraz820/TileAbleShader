// --- 5x3 digit font binary lookup ---
float DigitBin(const int x)
{
    return x == 0 ? 480599.0 : x == 1 ? 139810.0 : x == 2 ? 476951.0 : x == 3 ? 476999.0 :
        x == 4 ? 350020.0 : x == 5 ? 464711.0 : x == 6 ? 464727.0 : x == 7 ? 476228.0 :
        x == 8 ? 481111.0 : x == 9 ? 481095.0 : 0.0;
}

float PrintValue(float2 vStringCoords, float fValue, float fMaxDigits, float fDecimalPlaces)
{
    if ((vStringCoords.y < 0.0) || (vStringCoords.y >= 1.0))
        return 0.0;

    bool bNeg = (fValue < 0.0);
    fValue = abs(fValue);

    float f = max(fValue, 1e-20);                 // avoid log(0)
    float fLog10Value = log2(f) / log2(10.0);
    float fBiggestIndex = max(floor(fLog10Value), 0.0);

    float fDigitIndex = fMaxDigits - floor(vStringCoords.x);
    float fCharBin = 0.0;

    if (fDigitIndex > (-fDecimalPlaces - 1.01))
    {
        if (fDigitIndex > fBiggestIndex)
        {
            if ((bNeg) && (fDigitIndex < (fBiggestIndex + 1.5)))
                fCharBin = 1792.0; // '-'
        }
        else
        {
            if (fDigitIndex == -1.0)
            {
                if (fDecimalPlaces > 0.0) fCharBin = 2.0; // '.'
            }
            else
            {
                float fReducedRangeValue = fValue;
                if (fDigitIndex < 0.0) { fReducedRangeValue = frac(fValue); fDigitIndex += 1.0; }
                float fDigitValue = (abs(fReducedRangeValue / (pow(10.0, fDigitIndex))));
                fCharBin = DigitBin(int(floor(fmod(fDigitValue, 10.0))));
            }
        }
    }

    // 4x5 bit lookup within the glyph
    return floor(fmod((fCharBin / pow(2.0, floor(frac(vStringCoords.x) * 4.0) + (floor(vStringCoords.y * 5.0) * 4.0))), 2.0));
}

float PrintValue(const in float2 fragCoord, const in float2 vPixelCoords, const in float2 vFontSize,
    const in float fValue, const in float fMaxDigits, const in float fDecimalPlaces)
{
    float2 vStringCharCoords = (fragCoord.xy - vPixelCoords) / vFontSize;
    return PrintValue(vStringCharCoords, fValue, fMaxDigits, fDecimalPlaces);
}

// Make a [0..1] UV per cube face from Object-space pos/normal.
float2 CubeFaceUV(float3 posOS, float3 nrmOS)
{
    float3 n = normalize(nrmOS);
    float3 an = abs(n);
    float2 uv;

    if (an.x > an.y && an.x > an.z)
    {
        uv = (n.x >= 0) ? float2(-posOS.z, posOS.y)  // +X
            : float2(posOS.z, posOS.y); // -X
    }
    else if (an.y > an.z)
    {
        uv = (n.y >= 0) ? float2(posOS.x, -posOS.z)  // +Y
            : float2(posOS.x, posOS.z); // -Y
    }
    else
    {
        uv = (n.z >= 0) ? float2(posOS.x, posOS.y)   // +Z
            : float2(-posOS.x, posOS.y); // -Z
    }

    return uv + 0.5; // map roughly [-0.5..0.5] to [0..1]
}

// Main function used by the Custom Function node.
void DoDebugOnCube_float(float val, float3 posOS, float3 nrmOS, out float4 res)
{
    float3 bg = float3(0.05, 0.05, 0.05);
    float3 fg = float3(1.0, 1.0, 1.0);

    // Virtual "display" per face
    float2 displayPx = float2(256.0, 256.0);
    float2 fontPx = float2(12.0, 20.0);
    float  maxDigits = 6.0;
    float  decimals = 4.0;

    // Center the text roughly on the face
    float textWidth = (maxDigits + (decimals > 0.0 ? 1.0 : 0.0)) * fontPx.x;
    float2 originPx = displayPx * 0.5 - float2(textWidth * 0.5, fontPx.y * 0.5);

    float2 uv01 = CubeFaceUV(posOS, nrmOS);
    uv01.x = 1.0 - uv01.x;
    float2 frag = uv01 * displayPx;

    float glyph = PrintValue(frag, originPx, fontPx, val, maxDigits, decimals);

    res = float4(lerp(bg, fg, saturate(glyph)), 1.0);
}