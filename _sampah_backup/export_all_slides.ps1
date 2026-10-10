$ppt = New-Object -ComObject PowerPoint.Application
$pres = $ppt.Presentations.Open('c:\SKRIPSI\crema\PPT_Proposal_Skripsi_Leny_Marshalina.pptx', [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse)
New-Item -ItemType Directory -Force -Path 'c:\SKRIPSI\crema\final_slides_png' | Out-Null
$i = 1
Write-Host "Total slides in presentation: $($pres.Slides.Count)"
foreach ($s in $pres.Slides) {
    $out = "c:\SKRIPSI\crema\final_slides_png\slide_$i.png"
    $s.Export($out, 'PNG', 1920, 1080)
    Write-Host "Exported slide $i to $out"
    $i++
}
$pres.Close()
$ppt.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($ppt) | Out-Null
