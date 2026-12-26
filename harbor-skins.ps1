$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.IO.Compression.FileSystem
$archive="$pwd\build\skinpool2.zip"
if (!(Test-Path $archive)) {
    Invoke-WebRequest -UseBasicParsing 'https://codeload.github.com/Zeg9/minetest-skins/zip/refs/heads/master' -OutFile $archive
}
$zip=[IO.Compression.ZipFile]::OpenRead($archive)
$dir=[IO.Directory]::CreateDirectory("$pwd\harbor-skins")
$sheet=[Drawing.Bitmap]::new(128,32)
$index=0
foreach ($id in 4,5,6,9,12,13,14,27) {
    $stream=$zip.GetEntry("minetest-skins-master/skins/textures/character_$id.png").Open()
    $src=[Drawing.Bitmap]::new($stream)
    $out=[Drawing.Bitmap]::new(64,64)
    for($x=0;$x -lt 64;$x++){for($y=0;$y -lt 32;$y++){
        $c=$src.GetPixel($x,$y)
        if($y -lt 16 -and $x -ge 32){continue}
        $out.SetPixel($x,$y,[Drawing.Color]::FromArgb(255,$c))
    }}
    # Mirror the old shared limbs one face at a time.
    foreach($pair in @(@(0,16),@(40,32))){
        foreach($face in @(@(4,4,0,4),@(8,8,0,4),@(0,8,4,12),@(4,4,4,12),@(8,0,4,12),@(12,12,4,12))){
            for($x=0;$x -lt 4;$x++){for($y=0;$y -lt $face[3];$y++){
                $out.SetPixel(($pair[1]+$face[1]+$x),(48+$face[2]+$y),$out.GetPixel(($pair[0]+$face[0]+3-$x),(16+$face[2]+$y)))
            }}
        }
    }
    foreach($rect in @(@(8,8,4,0,8,8),@(20,20,4,8,8,12),@(44,20,0,8,4,12),@(36,52,12,8,4,12),@(4,20,4,20,4,12),@(20,52,8,20,4,12))){
        for($x=0;$x -lt $rect[4];$x++){for($y=0;$y -lt $rect[5];$y++){
            $sheet.SetPixel(($index*16+$rect[2]+$x),($rect[3]+$y),$out.GetPixel(($rect[0]+$x),($rect[1]+$y)))
        }}
    }
    $index++
    $out.Save("$dir\crew$index.png",[Drawing.Imaging.ImageFormat]::Png)
    $out.Dispose()
    $src.Dispose()
    $stream.Dispose()
}
$zip.Dispose()
$preview=[Drawing.Bitmap]::new(1024,256)
$g=[Drawing.Graphics]::FromImage($preview)
$g.InterpolationMode='NearestNeighbor'
$g.PixelOffsetMode='Half'
$g.Clear([Drawing.Color]::FromArgb(29,55,69))
$g.DrawImage($sheet,0,0,1024,256)
$g.Dispose()
$preview.Save("$pwd\build\crew-preview.png",[Drawing.Imaging.ImageFormat]::Png)
$preview.Dispose()
$sheet.Dispose()
