$ppt = New-Object -ComObject PowerPoint.Application
$pres = $ppt.Presentations.Open('C:\Users\ASUS\Downloads\Template PPT Skripsi.pptx', [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse)
New-Item -ItemType Directory -Force -Path 'c:\SKRIPSI\crema\template_slides_png' | Out-Null
$i = 1
foreach ($s in $pres.Slides) {
    $out = "c:\SKRIPSI\crema\template_slides_png\slide_$i.png"
    $s.Export($out, 'PNG', 1920, 1080)
    Write-Host "Exported slide $i to $out"
    $i++
}
$pres.Close()
$ppt.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($ppt) | Out-Null
