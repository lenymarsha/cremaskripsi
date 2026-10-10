$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open('C:\SKRIPSI\crema\Paper_JuTISI_Leny_Marshalina.docx')
    $pages = $doc.ComputeStatistics(2)
    $words = $doc.ComputeStatistics(0)
    Write-Host "PAGES_COUNT: $pages"
    Write-Host "WORDS_COUNT: $words"
    $doc.Close([ref]$false)
} catch {
    Write-Host "ERROR: $_"
} finally {
    try { $word.Quit() } catch {}
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
