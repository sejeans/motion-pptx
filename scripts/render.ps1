# PowerPoint로 pptx를 열어 장마다 PNG로 내보낸다 (애니메이션이 모두 끝난 마지막 모습).
# 사용: powershell -File render.ps1 <pptx> <출력 폴더> [embed]
#   embed: 글꼴을 포함한 사본(<이름>.embed.pptx)도 저장. 다른 PC에서 발표할 때 쓴다.
param([string]$Pptx, [string]$OutDir, [string]$Embed = "")
$Pptx = (Resolve-Path $Pptx).Path
New-Item -ItemType Directory -Force $OutDir | Out-Null
$OutDir = (Resolve-Path $OutDir).Path
Get-ChildItem $OutDir -Filter *.png | Remove-Item -Force
$app = New-Object -ComObject PowerPoint.Application
try {
    $p = $app.Presentations.Open($Pptx, -1, 0, 0)  # ReadOnly, Untitled=false, WithWindow=false
    $i = 1
    foreach ($s in $p.Slides) {
        $s.Export((Join-Path $OutDir ("s{0:D2}.png" -f $i)), "PNG", 1600, 900)
        $i++
    }
    if ($Embed -eq "embed") {
        $tmp = [System.IO.Path]::ChangeExtension($Pptx, ".embed.pptx")
        $p.SaveAs($tmp, 24, -1)
    }
    $p.Close()
    "exported $($i - 1)"
} finally {
    $app.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($app) | Out-Null
}
