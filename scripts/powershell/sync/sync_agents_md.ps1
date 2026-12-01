param(
    [string]$SourceFile = "D:\FPUNA\MIAyCD\TFM-RJimenez\RAG\12_Adapters_Skills\AGENTS.md",
    [string]$TargetFile = "D:\Gitspace\repo\investigacion-tfm\AGENTS.md"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path -LiteralPath $SourceFile -PathType Leaf)) {
    throw "No se encontro el archivo origen: $SourceFile. Verifica que Google Drive haya terminado de sincronizar 12_Adapters_Skills."
}

$sourceItem = Get-Item -LiteralPath $SourceFile
if ($sourceItem.Length -lt 500) {
    throw "El archivo origen pesa solo $($sourceItem.Length) bytes; verifica que sea Markdown plano y no un acceso directo."
}

Copy-Item -LiteralPath $SourceFile -Destination $TargetFile -Force

$srcHash = (Get-FileHash -LiteralPath $SourceFile -Algorithm SHA256).Hash
$dstHash = (Get-FileHash -LiteralPath $TargetFile -Algorithm SHA256).Hash

[PSCustomObject]@{
    Archivo    = "AGENTS.md"
    Bytes      = (Get-Item -LiteralPath $TargetFile).Length
    SHA256     = $dstHash.Substring(0, 16) + "..."
    Integridad = if ($srcHash -eq $dstHash) { "OK" } else { "ERROR_HASH" }
} | Format-Table -AutoSize
