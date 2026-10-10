$ppt = New-Object -ComObject PowerPoint.Application
$prs = $ppt.Presentations.Open('c:\SKRIPSI\crema\PPT_Proposal_Skripsi_Leny_Marshalina.pptx', [Microsoft.Office.Core.MsoTriState]::msoTrue, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse)
$outDir = 'c:\SKRIPSI\crema\updated_slides_png'
if (!(Test-Path $outDir)) {
    New-Item -ItemType Directory -Path $outDir
}
for ($i = 1; $i -le $prs.Slides.Count; $i++) {
    $prs.Slides.Item($i).Export("$outDir\slide_$i.png", 'PNG', 1920, 1080)
}
$prs.Close()
$ppt.Quit()
[System.Runtime.InteropServices.Marshal]::ReleaseComObject($ppt) | Out-Null
Get-ChildItem $outDir
