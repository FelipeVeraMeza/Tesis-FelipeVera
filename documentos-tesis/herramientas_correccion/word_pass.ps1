param([string]$InDocx, [string]$OutDocx, [string]$OutJson, [string]$OutPdf, [string]$Log)
function L($m) { "$(Get-Date -f HH:mm:ss) $m" | Out-File $Log -Append -Encoding utf8 }
"" | Out-File $Log -Encoding utf8
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$word.Options.CheckGrammarAsYouType = $false
$word.Options.CheckSpellingAsYouType = $false
$doc = $null
try {
    L 'abriendo'
    $doc = $word.Documents.Open($InDocx, $false, $false, $false)
    L "abierto $($doc.Paragraphs.Count) parrafos"
    for ($k = 1; $k -le $doc.TablesOfContents.Count; $k++) { $doc.TablesOfContents.Item($k).Update() }
    L "indice actualizado ($($doc.TablesOfContents.Count))"
    $doc.Repaginate()
    L 'repaginado'
    $items = New-Object System.Collections.ArrayList
    $pend = $null
    foreach ($p in $doc.Paragraphs) {
        $t = $p.Range.Text
        if ($t -eq $null) { continue }
        $t = $t.Trim([char]13, [char]7, ' ')
        if ($pend -ne $null) {
            if ($t.Length -gt 0) {
                [void]$items.Add([pscustomobject]@{ label = $pend[0]; title = $t; page = $pend[1] })
                $pend = $null
            }
            continue
        }
        if ($t.Length -lt 12 -and $t -match '^(Tabla|Figura) [A-D]?\d+$') {
            if (-not $p.Range.Information(12)) { $pend = @($t, $p.Range.Information(1)) }
        }
    }
    L "rotulos: $($items.Count)"
    ($items | ConvertTo-Json -Depth 3) | Out-File -FilePath $OutJson -Encoding utf8
    L 'json escrito'
    $doc.SaveAs2([ref]$OutDocx, [ref]16)
    L 'guardado'
    if ($OutPdf) { $doc.ExportAsFixedFormat($OutPdf, 17); L 'pdf exportado' }
} catch {
    L "ERROR: $($_.Exception.Message) | $($_.InvocationInfo.Line.Trim())"
} finally {
    if ($doc -ne $null) { try { $doc.Close(0) } catch {} }
    $word.Quit()
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($word)
    L 'fin'
}
