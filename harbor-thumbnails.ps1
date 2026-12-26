param([string]$Assets)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$atlas = [Drawing.Bitmap]::new(280,216)
$graphics = [Drawing.Graphics]::FromImage($atlas)
$graphics.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$graphics.PixelOffsetMode = [Drawing.Drawing2D.PixelOffsetMode]::Half
$digits = '75557','26227','71747','71717','55711','74717','74757','71111','75757','75717'
try {
    foreach ($id in 1..60) {
        $num = $id.ToString('00')
        $face = [Drawing.Bitmap]::new((Resolve-Path "$Assets/textures/item/card_$num.png").Path)
        $x = (($id-1)%10)*28
        $y = [int][Math]::Floor(($id-1)/10)*36
        try {
            $graphics.DrawImage($face,[Drawing.Rectangle]::new($x,$y,28,36),66,3,380,506,[Drawing.GraphicsUnit]::Pixel)
            $ink = [Drawing.SolidBrush]::new($face.GetPixel(100,55))
            $graphics.FillRectangle($ink,$x+4,$y+20,20,14)
            $ink.Dispose()
            for ($i=0; $i -lt 2; $i++) {
                $glyph = $digits[[int]::Parse($num.Substring($i,1))]
                for ($j=0; $j -lt 5; $j++) {
                    for ($k=0; $k -lt 3; $k++) {
                        if ([int]::Parse($glyph.Substring($j,1)) -band (4 -shr $k)) {
                            $graphics.FillRectangle([Drawing.Brushes]::Cornsilk,($x+6+10*$i+2*$k),($y+22+2*$j),2,2)
                        }
                    }
                }
            }
        } finally { $face.Dispose() }
    }
    $atlas.Save([IO.Path]::GetFullPath("$Assets/textures/font/library.png"),[Drawing.Imaging.ImageFormat]::Png)
} finally {
    $graphics.Dispose()
    $atlas.Dispose()
}
