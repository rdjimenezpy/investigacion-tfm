# Suite de Ingesta OCDS (DNCP Paraguay)

Conjunto de scripts automatizados en PowerShell para la descarga, extracción y particionamiento anual de los conjuntos de datos abiertos masivos en formato OCDS (Open Contracting Data Standard) y catálogos normalizados de la Dirección Nacional de Contrataciones Públicas (DNCP) de Paraguay.

## 1. Arquitectura y Directrices Operativas

Todos los componentes de esta suite comparten una especificación técnica homogénea:

- **Estrategia de almacenamiento:** Creación automática de directorios particionados por año (`<AÑO>`) bajo `D:\Storage\Opendata\DNCP\OCDS\`.
- **Extracción idempotente:** Descompresión forzada (`Expand-Archive -Force`) con sobreescritura de archivos preexistentes.
- **Higiene de almacenamiento:** Purga inmediata y defensiva del archivo temporal `.zip` al finalizar o ante fallos (`try/catch/finally`), conservando exclusivamente los archivos de datos descomprimidos (CSV/JSON).
- **Rendimiento:** Supresión de la barra gráfica interactiva (`$ProgressPreference = 'SilentlyContinue'`) para maximizar tasas de transferencia en Windows PowerShell 5.1.
- **Seguridad de red:** Negociación obligatoria de protocolo TLS 1.2 (`[Net.SecurityProtocolType]::Tls12`) y timeout de 600 segundos por petición.
- **Compatibilidad:** Totalmente funcional en Windows PowerShell 5.1 y PowerShell Core (PS 7+).

## 2. Mapa de Scripts y Directorios Destino

| Script | Dataset Remoto | Archivo ZIP | Directorio Destino por Defecto |
| :--- | :--- | :--- | :--- |
| `download_licitaciones_ocds.ps1` | Procesos de Licitaciones Consolidados | `masivo.zip` | `D:\Storage\Opendata\DNCP\OCDS\Licitaciones\<AÑO>` |
| `download_planificaciones_ocds.ps1` | Planificaciones (Planning) | `pla-masivo.zip` | `D:\Storage\Opendata\DNCP\OCDS\Planificaciones\<AÑO>` |
| `download_convocatorias_ocds.ps1` | Convocatorias (Tenders) | `ten-masivo.zip` | `D:\Storage\Opendata\DNCP\OCDS\Convocatorias\<AÑO>` |
| `download_adjudicaciones_ocds.ps1` | Adjudicaciones (Awards) | `awa-masivo.zip` | `D:\Storage\Opendata\DNCP\OCDS\Adjudicaciones\<AÑO>` |
| `download_contratos_ocds.ps1` | Contratos (Contracts) | `con-masivo.zip` | `D:\Storage\Opendata\DNCP\OCDS\Contratos\<AÑO>` |
| `download_catalogo_ocds.ps1` | Catálogo Bienes/Servicios | `masivo.zip` | `D:\Storage\Opendata\DNCP\OCDS\Catalogo\Nivel_4\<AÑO>`<br>`D:\Storage\Opendata\DNCP\OCDS\Catalogo\Nivel_5\<AÑO>` |
| `download_protestas_denuncias_ocds.ps1` | Protestas y Denuncias | `com-masivo.zip` | `D:\Storage\Opendata\DNCP\OCDS\Protestas_denuncias\<AÑO>` |

## 3. Ejemplos de Uso por Componente

Los scripts admiten ejecución directa desde la raíz del repositorio o dentro de `scripts/powershell/ingesta_csv_ocds/`.

### 3.1. Licitaciones Consolidadas (`download_licitaciones_ocds.ps1`)

```powershell
# Descarga FULL histórica (2010 a la actualidad)
.\scripts\powershell\ingesta_csv_ocds\download_licitaciones_ocds.ps1

# Descarga de un año específico
.\scripts\powershell\ingesta_csv_ocds\download_licitaciones_ocds.ps1 -Anho 2023

# Descarga de un rango temporal
.\scripts\powershell\ingesta_csv_ocds\download_licitaciones_ocds.ps1 -AnhoDesde 2018 -AnhoHasta 2024
```

### 3.2. Planificaciones (`download_planificaciones_ocds.ps1`)

```powershell
# Descarga FULL histórica (2010 a la actualidad)
.\scripts\powershell\ingesta_csv_ocds\download_planificaciones_ocds.ps1

# Descarga de un año específico
.\scripts\powershell\ingesta_csv_ocds\download_planificaciones_ocds.ps1 -Anho 2023

# Descarga de un rango temporal
.\scripts\powershell\ingesta_csv_ocds\download_planificaciones_ocds.ps1 -AnhoDesde 2018 -AnhoHasta 2024
```

### 3.3. Convocatorias (`download_convocatorias_ocds.ps1`)

```powershell
# Descarga FULL histórica (2010 a la actualidad)
.\scripts\powershell\ingesta_csv_ocds\download_convocatorias_ocds.ps1

# Descarga de un año específico
.\scripts\powershell\ingesta_csv_ocds\download_convocatorias_ocds.ps1 -Anho 2022

# Descarga de un rango temporal
.\scripts\powershell\ingesta_csv_ocds\download_convocatorias_ocds.ps1 -AnhoDesde 2015 -AnhoHasta 2020
```

### 3.4. Adjudicaciones (`download_adjudicaciones_ocds.ps1`)

```powershell
# Descarga FULL histórica (2010 a la actualidad)
.\scripts\powershell\ingesta_csv_ocds\download_adjudicaciones_ocds.ps1

# Descarga de un año específico
.\scripts\powershell\ingesta_csv_ocds\download_adjudicaciones_ocds.ps1 -Anho 2021

# Descarga de un rango temporal
.\scripts\powershell\ingesta_csv_ocds\download_adjudicaciones_ocds.ps1 -AnhoDesde 2019 -AnhoHasta 2024
```

### 3.5. Contratos (`download_contratos_ocds.ps1`)

```powershell
# Descarga FULL histórica (2010 a la actualidad)
.\scripts\powershell\ingesta_csv_ocds\download_contratos_ocds.ps1

# Descarga de un año específico
.\scripts\powershell\ingesta_csv_ocds\download_contratos_ocds.ps1 -Anho 2020

# Descarga de un rango temporal
.\scripts\powershell\ingesta_csv_ocds\download_contratos_ocds.ps1 -AnhoDesde 2016 -AnhoHasta 2022
```

### 3.6. Catálogos Nivel 4 y Nivel 5 (`download_catalogo_ocds.ps1`)

```powershell
# Descarga FULL por defecto (Nivel 4 + Nivel 5 de 2010 a la actualidad)
.\scripts\powershell\ingesta_csv_ocds\download_catalogo_ocds.ps1

# Descarga FULL (ambos niveles) para un año puntual
.\scripts\powershell\ingesta_csv_ocds\download_catalogo_ocds.ps1 -Anho 2020

# Descarga discriminada: únicamente Catálogo Nivel 5 para el año 2020
.\scripts\powershell\ingesta_csv_ocds\download_catalogo_ocds.ps1 -Nivel 5 -Anho 2020

# Descarga discriminada: únicamente Catálogo Nivel 4 para un rango de años
.\scripts\powershell\ingesta_csv_ocds\download_catalogo_ocds.ps1 -Nivel 4 -AnhoDesde 2018 -AnhoHasta 2024
```

### 3.7. Protestas y Denuncias (`download_protestas_denuncias_ocds.ps1`)

```powershell
# Descarga FULL histórica (2010 a la actualidad)
.\scripts\powershell\ingesta_csv_ocds\download_protestas_denuncias_ocds.ps1

# Descarga de un año específico
.\scripts\powershell\ingesta_csv_ocds\download_protestas_denuncias_ocds.ps1 -Anho 2023

# Descarga de un rango temporal
.\scripts\powershell\ingesta_csv_ocds\download_protestas_denuncias_ocds.ps1 -AnhoDesde 2018 -AnhoHasta 2024
```

## 4. Parámetros Globales

Todos los scripts implementan los siguientes parámetros comunes:

- `-AnhoDesde` (Alias: `AnioDesde`, `YearFrom`, `Desde`): Año de inicio (por defecto `2010`).
- `-AnhoHasta` (Alias: `AnioHasta`, `YearTo`, `Hasta`): Año final (por defecto año actual `(Get-Date).Year`).
- `-Anho` (Alias: `Anio`, `Year`): Descarga exclusiva de un año puntual.
- `-DestinationDir` (Alias: `Destino`, `TargetDir`): Sobreescribe el directorio base de almacenamiento local.
- `-BaseUrl` / `-BaseUrlTemplate`: Permite redefinir la URL base remota ante cambios de endpoint de la DNCP.
