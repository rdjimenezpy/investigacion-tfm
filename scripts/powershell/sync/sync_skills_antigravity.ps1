param(
    [string]$SourceRoot = "D:\FPUNA\MIAyCD\TFM-RJimenez\RAG\12_Adapters_Skills\Openai",
    [string]$TargetRoot = "D:\Gitspace\repo\investigacion-tfm\.agents\skills"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $SourceRoot)) {
    throw "No se encontro la carpeta origen: $SourceRoot"
}

New-Item -ItemType Directory -Force -Path $TargetRoot | Out-Null

$domainDirs = Get-ChildItem -Path $SourceRoot -Directory | Where-Object { $_.Name -match '^0[1-5]_' }
$results = @()

foreach ($domain in $domainDirs) {
    $skillDirs = Get-ChildItem -Path $domain.FullName -Directory
    foreach ($skill in $skillDirs) {
        $skillMd = Join-Path $skill.FullName "SKILL.md"
        if (-not (Test-Path $skillMd)) { continue }

        $destSkillDir = Join-Path $TargetRoot $skill.Name
        if (Test-Path $destSkillDir) {
            Remove-Item -Path $destSkillDir -Recurse -Force
        }
        Copy-Item -Path $skill.FullName -Destination $destSkillDir -Recurse -Force

        $lines = Get-Content -Path (Join-Path $destSkillDir "SKILL.md") -Encoding UTF8 -TotalCount 20
        $hasFrontmatter = ($lines.Count -gt 0 -and $lines[0].Trim() -eq "---")
        $hasName = ($lines -match '^name\s*:').Count -gt 0
        $hasDesc = ($lines -match '^description\s*:').Count -gt 0
        $status = if ($hasFrontmatter -and $hasName -and $hasDesc) { "OK" } else { "REVISAR_YAML" }

        $results += [PSCustomObject]@{
            Skill   = $skill.Name
            Dominio = $domain.Name
            YAML    = $status
            Bytes   = (Get-Item (Join-Path $destSkillDir "SKILL.md")).Length
        }
    }
}

$results | Sort-Object Dominio, Skill | Format-Table -AutoSize
Write-Host ("Total skills importados: " + $results.Count)
