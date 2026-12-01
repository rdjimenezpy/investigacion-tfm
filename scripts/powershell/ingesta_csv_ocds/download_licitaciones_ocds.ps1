<#
.SYNOPSIS
    Descarga y extrae los datasets masivos de Licitaciones (Procesos OCDS Consolidados) de la DNCP particionados por año.

.DESCRIPTION
    Script simple y práctico para automatizar la descarga de archivos masivos 'masivo.zip'
    de todos los procesos de licitaciones en archivos CSV comprimidos por año de la Dirección
    Nacional de Contrataciones Públicas (DNCP) de Paraguay en formato OCDS.
    
    Estrategia de operación:
    - Agrupa en carpetas particionadas por año (D:\Storage\Opendata\DNCP\OCDS\Licitaciones\<AÑO>).
    - Si la carpeta de agrupación anual no existe, la crea.
    - Descarga el archivo zip en dicha carpeta.
    - Descomprime el contenido sobreescribiendo archivos preexistentes (-Force).
    - Elimina el archivo zip temporal, conservando únicamente los archivos descomprimidos (CSV, etc.).
    - Rango por defecto: desde 2010 hasta el año en curso.
    - Soporta filtros por rango (-AnhoDesde / -AnhoHasta) o año individual (-Anho).
    - Compatible con Windows PowerShell 5.1 y PowerShell Core (PS 7+).

.PARAMETER AnhoDesde
    Año inicial de descarga. Por defecto 2010. Alias: AnioDesde, YearFrom, Desde.

.PARAMETER AnhoHasta
    Año final de descarga. Por defecto el año actual. Alias: AnioHasta, YearTo, Hasta.

.PARAMETER Anho
    Descarga un único año específico. Alias: Anio, Year.

.PARAMETER DestinationDir
    Directorio base destino. Por defecto 'D:\Storage\Opendata\DNCP\OCDS\Licitaciones'.
    Alias: Destino, TargetDir.

.PARAMETER BaseUrl
    URL base del repositorio OCDS de la DNCP. Por defecto
    'https://www.contrataciones.gov.py/images/opendata-v3/final/ocds'.

.EXAMPLE
    .\download_licitaciones_ocds.ps1
    Descarga y procesa todos los años desde 2010 hasta el año actual.

.EXAMPLE
    .\download_licitaciones_ocds.ps1 -Anho 2023
    Descarga y procesa únicamente el año 2023.

.EXAMPLE
    .\download_licitaciones_ocds.ps1 -AnhoDesde 2018 -AnhoHasta 2022
    Descarga y procesa el rango de años 2018 a 2022.
#>

[CmdletBinding()]
param(
    [Alias("AnioDesde", "YearFrom", "Desde")]
    [int]$AnhoDesde = 2010,

    [Alias("AnioHasta", "YearTo", "Hasta")]
    [int]$AnhoHasta = (Get-Date).Year,

    [Alias("Anio", "Year")]
    [int]$Anho,

    [Alias("Destino", "TargetDir")]
    [string]$DestinationDir = "D:\Storage\Opendata\DNCP\OCDS\Licitaciones",

    [string]$BaseUrl = "https://www.contrataciones.gov.py/images/opendata-v3/final/ocds"
)

# 1. Normalización de parámetros de año
if ($PSBoundParameters.ContainsKey('Anho') -and $Anho -gt 0) {
    $AnhoDesde = $Anho
    $AnhoHasta = $Anho
}

# 2. Validaciones básicas
if ($AnhoDesde -lt 2010) {
    Write-Warning "El repositorio OCDS masivo de la DNCP publica datos desde 2010. Se solicitó desde el año $AnhoDesde."
}

if ($AnhoDesde -gt $AnhoHasta) {
    throw "Error de parámetros: AnhoDesde ($AnhoDesde) no puede ser mayor que AnhoHasta ($AnhoHasta)."
}

# 3. Configuración de entorno y compatibilidad PowerShell 5.1
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

# Desactivar barra gráfica de progreso para acelerar descargas en PowerShell 5.1
$originalProgress = $ProgressPreference
$ProgressPreference = 'SilentlyContinue'

# 4. Asegurar existencia de directorio destino base
if (-not (Test-Path -LiteralPath $DestinationDir)) {
    New-Item -ItemType Directory -Path $DestinationDir -Force | Out-Null
}

$resultados = [System.Collections.Generic.List[PSCustomObject]]::new()
$totalAnhos = ($AnhoHasta - $AnhoDesde) + 1
$contador = 0

Write-Host "==================================================================" -ForegroundColor Green
Write-Host " DNCP OCDS - Descarga Masiva de Licitaciones (2010 - Actual)     " -ForegroundColor Green
Write-Host " Rango de descarga : $AnhoDesde -> $AnhoHasta (Total: $totalAnhos año(s))" -ForegroundColor Cyan
Write-Host " Carpeta destino   : $DestinationDir" -ForegroundColor Cyan
Write-Host " Estrategia        : Sobreescritura forzada y purga de ZIP" -ForegroundColor Cyan
Write-Host "==================================================================" -ForegroundColor Green

try {
    foreach ($year in $AnhoDesde..$AnhoHasta) {
        $contador++
        $yearDir = Join-Path -Path $DestinationDir -ChildPath $year.ToString()
        $zipPath = Join-Path -Path $yearDir -ChildPath "masivo.zip"
        $downloadUrl = "$BaseUrl/$year/masivo.zip"
        $stopwatch = [System.Diagnostics.Stopwatch]::StartNew()

        Write-Host "`n[$contador/$totalAnhos] Procesando año $year..." -ForegroundColor Yellow

        # 4.1. Crear carpeta del año si no existe
        if (-not (Test-Path -LiteralPath $yearDir)) {
            New-Item -ItemType Directory -Path $yearDir -Force | Out-Null
            Write-Host "  [DIR] Carpeta anual creada: $yearDir" -ForegroundColor Gray
        } else {
            Write-Host "  [DIR] Carpeta anual detectada: $yearDir" -ForegroundColor Gray
        }

        try {
            # 4.2. Descargar archivo comprimido
            Write-Host "  [GET] Descargando desde $downloadUrl ..." -ForegroundColor Gray
            Invoke-WebRequest -Uri $downloadUrl -OutFile $zipPath -UseBasicParsing -TimeoutSec 600

            if (-not (Test-Path -LiteralPath $zipPath)) {
                throw "No se pudo verificar la creación del archivo descargado: $zipPath"
            }

            $zipItem = Get-Item -LiteralPath $zipPath
            $zipSizeMb = [math]::Round($zipItem.Length / 1MB, 2)
            Write-Host "  [ZIP] Descarga exitosa ($zipSizeMb MB). Descomprimiendo con sobreescritura..." -ForegroundColor Gray

            # 4.3. Descomprimir sobreescribiendo archivos (-Force)
            Expand-Archive -LiteralPath $zipPath -DestinationPath $yearDir -Force

            # 4.4. Eliminar el archivo zip para conservar solo los CSV/datos descomprimidos
            Remove-Item -LiteralPath $zipPath -Force
            Write-Host "  [DEL] Archivo ZIP temporal eliminado." -ForegroundColor Gray

            $stopwatch.Stop()
            $archivosExtraidos = (Get-ChildItem -LiteralPath $yearDir -File).Count

            Write-Host "  [OK] Año $year completado en $([math]::Round($stopwatch.Elapsed.TotalSeconds, 2))s ($archivosExtraidos archivos extraídos)." -ForegroundColor Green

            $resultados.Add([PSCustomObject]@{
                Anho             = $year
                Estado           = "OK"
                Archivos         = $archivosExtraidos
                TamanoZip        = "$zipSizeMb MB"
                DuracionSegundos = [math]::Round($stopwatch.Elapsed.TotalSeconds, 2)
                Detalle          = "Completado"
            })
        }
        catch {
            $stopwatch.Stop()
            
            # Limpieza defensiva del zip temporal en caso de fallo
            if (Test-Path -LiteralPath $zipPath) {
                Remove-Item -LiteralPath $zipPath -Force -ErrorAction SilentlyContinue
            }

            Write-Host "  [ERROR] Falló procesamiento del año $year : $($_.Exception.Message)" -ForegroundColor Red

            $resultados.Add([PSCustomObject]@{
                Anho             = $year
                Estado           = "ERROR"
                Archivos         = 0
                TamanoZip        = "0 MB"
                DuracionSegundos = [math]::Round($stopwatch.Elapsed.TotalSeconds, 2)
                Detalle          = $_.Exception.Message
            })
        }
    }
}
finally {
    $ProgressPreference = $originalProgress
}

Write-Host "`n==================================================================" -ForegroundColor Green
Write-Host " Resumen de Ejecución" -ForegroundColor Green
Write-Host "==================================================================" -ForegroundColor Green
$resultados | Format-Table -AutoSize
