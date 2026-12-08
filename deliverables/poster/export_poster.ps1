param(
    [string]$PptxPath = (Join-Path $PSScriptRoot 'Vascera-poster-FINAL.pptx'),
    [string]$PdfPath = (Join-Path $PSScriptRoot 'Vascera-poster-FINAL.pdf'),
    [string]$PreviewPath = (Join-Path $PSScriptRoot 'Vascera-poster-FINAL-preview.png')
)

$ErrorActionPreference = 'Stop'
$pptx = (Resolve-Path -LiteralPath $PptxPath).Path
$pdf = [System.IO.Path]::GetFullPath($PdfPath)
$preview = [System.IO.Path]::GetFullPath($PreviewPath)
$app = $null
$deck = $null

try {
    $app = New-Object -ComObject PowerPoint.Application
    $app.Visible = -1
    $deck = $app.Presentations.Open($pptx, $true, $false, $false)
    $deck.SaveAs($pdf, 32)
    $deck.Slides.Item(1).Export($preview, 'PNG', 4800, 3600)
}
finally {
    if ($deck) { $deck.Close() }
    if ($app) { $app.Quit() }
}

Get-Item -LiteralPath $pdf, $preview | Select-Object Name, Length
