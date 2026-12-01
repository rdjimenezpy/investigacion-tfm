<#
.SYNOPSIS
    Descarga y extrae los datasets masivos de Catálogos (Nivel 4 y Nivel 5) de la DNCP particionados por año.

.DESCRIPTION
    Script simple y práctico para automatizar la descarga de archivos masivos 'masivo.zip'
    del Catálogo de Bienes y Servicios de la Dirección Nacional de Contrataciones
    Públicas (DNCP) de Paraguay en formato Open Data, particionado por niveles:
    - Nivel 4 (catalogo_n4): D:\Storage\Opendata\DNCP\OCDS\Catalogo\Nivel_4\<AÑO>
    - Nivel 5 (catalogo_n5): D:\Storage\Opendata\DNCP\OCDS\Catalogo\Nivel_5\<AÑO>
    
    Estrategia de operación:
    - Por defecto ejecuta la DESCARGA FULL: procesa ambos niveles (Nivel 4 y Nivel 5) desde 2010 al año actual.
    - Agrupa en carpetas particionadas por nivel y año.
    - Si la carpeta de agrupación no existe, la crea.
    - Descarga el archivo zip en dicha carpeta.
    - Descomprime el contenido sobreescribiendo archivos preexistentes (-Force).
    - Elimina el archivo zip temporal, conservando únicamente los archivos descomprimidos (CSV, etc.).
    - Permite filtrar por nivel discriminado (-Nivel 4 o -Nivel 5), rango de años o año puntual.
    - Compatible con Windows PowerShell 5.1 y PowerShell Core (PS 7+).

.PARAMETER Nivel
    Nivel o niveles de catálogo a descargar. Valores soportados: 4, 5, "Nivel_4", "Nivel_5",
    "N4", "N5", "Todos", "All". Por defecto @("4", "5") (Descarga Full). Alias: Level, Niveles.

.PARAMETER AnhoDesde
    Año inicial de descarga. Por defecto 2010. Alias: AnioDesde, YearFrom, Desde.

.PARAMETER AnhoHasta
    Año final de descarga. Por defecto el año actual. Alias: AnioHasta, YearTo, Hasta.

.PARAMETER Anho
    Descarga un único año específico. Alias: Anio, Year.

.PARAMETER DestinationDir
    Directorio base de destino para los catálogos. Por defecto 'D:\Storage\Opendata\DNCP\OCDS\Catalogo'.
    Alias: Destino, TargetDir.

.PARAMETER BaseUrlTemplate
    Plantilla de URL base para los catálogos de la DNCP. Por defecto
    'https://www.contrataciones.gov.py/images/opendata-v3/final/catalogo_n{0}'.

.EXAMPLE
    .\download_catalogo_ocds.ps1
    Ejecuta la descarga FULL: Catálogo Nivel 4 y Nivel 5 desde 2010 al año actual en OCDS/Catalogo.

.EXAMPLE
    .\download_catalogo_ocds.ps1 -Anho 2020
    Descarga FULL (Nivel 4 y Nivel 5) para un año puntual (2020).

.EXAMPLE
    .\download_catalogo_ocds.ps1 -Nivel 5 -Anho 2020
    Descarga discriminada: únicamente Catálogo Nivel 5 para el año 2020 en OCDS/Catalogo/Nivel_5.

.EXAMPLE
    .\download_catalogo_ocds.ps1 -Nivel 4 -AnhoDesde 2018 -AnhoHasta 2024
    Descarga discriminada: únicamente Catálogo Nivel 4 para el rango de años 2018 a 2024.
#>

[CmdletBinding()]
param(
    [Alias("Level", "Niveles")]
    [string[]]$Nivel = @("4", "5"),

    [Alias("AnioDesde", "YearFrom", "Desde")]
    [int]$AnhoDesde = 2010,

    [Alias("AnioHasta", "YearTo", "Hasta")]
    [int]$AnhoHasta = (Get-Date).Year,

    [Alias("Anio", "Year")]
    [int]$Anho,

    [Alias("Destino", "TargetDir")]
    [string]$DestinationDir = "D:\Storage\Opendata\DNCP\OCDS\Catalogo",

    [string]$BaseUrlTemplate = "https://www.contrataciones.gov.py/images/opendata-v3/final/catalogo_n{0}"
)

# 1. Normalización de niveles solicitados
$nivelesNormalizados = [System.Collections.Generic.List[int]]::new()

foreach ($item in $Nivel) {
    if ([string]::IsNullOrWhiteSpace($item)) { continue }
    $val = $item.Trim().ToLowerInvariant()

    if ($val -in @("todos", "all", "*")) {
        if (-not $nivelesNormalizados.Contains(4)) { $nivelesNormalizados.Add(4) }
        if (-not $nivelesNormalizados.Contains(5)) { $nivelesNormalizados.Add(5) }
    }
    elseif ($val -in @("4", "nivel_4", "nivel4", "n4")) {
        if (-not $nivelesNormalizados.Contains(4)) { $nivelesNormalizados.Add(4) }
    }
    elseif ($val -in @("5", "nivel_5", "nivel5", "n5")) {
        if (-not $nivelesNormalizados.Contains(5)) { $nivelesNormalizados.Add(5) }
    }
    else {
        throw "Error de parámetros: Nivel no reconocido '$item'. Opciones válidas: 4, 5, 'Nivel_4', 'Nivel_5', 'Todos'."
    }
}

if ($nivelesNormalizados.Count -eq 0) {
    $nivelesNormalizados.Add(4)
    $nivelesNormalizados.Add(5)
}

# 2. Normalización de parámetros de año
if ($PSBoundParameters.ContainsKey('Anho') -and $Anho -gt 0) {
    $AnhoDesde = $Anho
    $AnhoHasta = $Anho
}

# 3. Validaciones básicas de rango
if ($AnhoDesde -lt 2010) {
    Write-Warning "El repositorio Open Data masivo de la DNCP publica datos desde 2010. Se solicitó desde el año $AnhoDesde."
}

if ($AnhoDesde -gt $AnhoHasta) {
    throw "Error de parámetros: AnhoDesde ($AnhoDesde) no puede ser mayor que AnhoHasta ($AnhoHasta)."
}

# 4. Configuración de entorno y compatibilidad PowerShell 5.1
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

# Desactivar barra gráfica de progreso para acelerar descargas en PowerShell 5.1
$originalProgress = $ProgressPreference
$ProgressPreference = 'SilentlyContinue'

$resultados = [System.Collections.Generic.List[PSCustomObject]]::new()
$totalAnhos = ($AnhoHasta - $AnhoDesde) + 1
$nivelesEtiqueta = ($nivelesNormalizados | ForEach-Object { "Nivel_$_" }) -join ", "

Write-Host "==================================================================" -ForegroundColor Green
Write-Host " DNCP - Descarga Masiva de Catálogo (Nivel 4 / Nivel 5)          " -ForegroundColor Green
Write-Host " Niveles a procesar : $nivelesEtiqueta" -ForegroundColor Cyan
Write-Host " Rango de descarga  : $AnhoDesde -> $AnhoHasta (Total: $totalAnhos año(s))" -ForegroundColor Cyan
Write-Host " Carpeta base       : $DestinationDir" -ForegroundColor Cyan
Write-Host " Estrategia         : Sobreescritura forzada y purga de ZIP" -ForegroundColor Cyan
Write-Host "==================================================================" -ForegroundColor Green

try {
    foreach ($n in $nivelesNormalizados) {
        $nivelTag = "Nivel_$n"
        $baseUrlNivel = [string]::Format($BaseUrlTemplate, $n)

        # Resolver directorio para el nivel:
        # Si el usuario pasó explícitamente un directorio que termina en Nivel_X, se respeta;
        # de lo contrario, se anida bajo <DestinationDir>\Nivel_<N>.
        $leaf = Split-Path -Path $DestinationDir -Leaf
        if ($leaf.Equals("Nivel_$n", [System.StringComparison]::OrdinalIgnoreCase) -or 
            $leaf.Equals("catalogo_n$n", [System.StringComparison]::OrdinalIgnoreCase)) {
            $targetNivelDir = $DestinationDir
        } else {
            $targetNivelDir = Join-Path -Path $DestinationDir -ChildPath $nivelTag
        }

        if (-not (Test-Path -LiteralPath $targetNivelDir)) {
            New-Item -ItemType Directory -Path $targetNivelDir -Force | Out-Null
        }

        Write-Host "`n>>> Iniciando descarga para $nivelTag (URL Base: $baseUrlNivel) <<<" -ForegroundColor Magenta

        $contadorAnho = 0
        foreach ($year in $AnhoDesde..$AnhoHasta) {
            $contadorAnho++
            $yearDir = Join-Path -Path $targetNivelDir -ChildPath $year.ToString()
            $zipPath = Join-Path -Path $yearDir -ChildPath "masivo.zip"
            $downloadUrl = "$baseUrlNivel/$year/masivo.zip"
            $stopwatch = [System.Diagnostics.Stopwatch]::StartNew()

            Write-Host "`n  [$nivelTag | $contadorAnho/$totalAnhos] Procesando año $year..." -ForegroundColor Yellow

            # Crear carpeta del año si no existe
            if (-not (Test-Path -LiteralPath $yearDir)) {
                New-Item -ItemType Directory -Path $yearDir -Force | Out-Null
                Write-Host "    [DIR] Carpeta anual creada: $yearDir" -ForegroundColor Gray
            } else {
                Write-Host "    [DIR] Carpeta anual detectada: $yearDir" -ForegroundColor Gray
            }

            try {
                # Descargar archivo comprimido
                Write-Host "    [GET] Descargando desde $downloadUrl ..." -ForegroundColor Gray
                Invoke-WebRequest -Uri $downloadUrl -OutFile $zipPath -UseBasicParsing -TimeoutSec 600

                if (-not (Test-Path -LiteralPath $zipPath)) {
                    throw "No se pudo verificar la creación del archivo descargado: $zipPath"
                }

                $zipItem = Get-Item -LiteralPath $zipPath
                $zipSizeMb = [math]::Round($zipItem.Length / 1MB, 2)
                Write-Host "    [ZIP] Descarga exitosa ($zipSizeMb MB). Descomprimiendo con sobreescritura..." -ForegroundColor Gray

                # Descomprimir sobreescribiendo archivos (-Force)
                Expand-Archive -LiteralPath $zipPath -DestinationPath $yearDir -Force

                # Eliminar el archivo zip para conservar solo los CSV/datos descomprimidos
                Remove-Item -LiteralPath $zipPath -Force
                Write-Host "    [DEL] Archivo ZIP temporal eliminado." -ForegroundColor Gray

                $stopwatch.Stop()
                $archivosExtraidos = (Get-ChildItem -LiteralPath $yearDir -File).Count

                Write-Host "    [OK] $nivelTag año $year completado en $([math]::Round($stopwatch.Elapsed.TotalSeconds, 2))s ($archivosExtraidos archivos extraídos)." -ForegroundColor Green

                $resultados.Add([PSCustomObject]@{
                    Nivel            = $nivelTag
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

                Write-Host "    [ERROR] Falló procesamiento de $nivelTag año $year : $($_.Exception.Message)" -ForegroundColor Red

                $resultados.Add([PSCustomObject]@{
                    Nivel            = $nivelTag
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
}
finally {
    $ProgressPreference = $originalProgress
}

Write-Host "`n==================================================================" -ForegroundColor Green
Write-Host " Resumen de Ejecución" -ForegroundColor Green
Write-Host "==================================================================" -ForegroundColor Green
$resultados | Format-Table -AutoSize
