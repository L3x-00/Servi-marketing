<#
Suite de verificacion de integracion - herramientas de IA local (Servi Marketing).

Mandato de la fase: ANTES de producir contenido, toda la cadena debe estar
conectada, sincronizada y probada de extremo a extremo. Esta suite demuestra
que CADA herramienta llama a la siguiente:

    texto -> Piper (voz es_ES-davefx-medium) -> WAV
          -> Rhubarb Lip Sync (visemas Preston Blair) -> JSON
          -> rhubarb_to_servi.py (timeline Servi)
          -> Blender + lipsync_probe.py (rostro AnimKit) -> stills
          -> FFmpeg (ensamble MP4 vertical)
    prompt -> sd-cli/sd.exe + DreamShaper (CUDA) -> PNG

Uso (PowerShell, desde la raiz del repo):

    powershell -ExecutionPolicy Bypass -File tools\verify\verify.ps1
    powershell -ExecutionPolicy Bypass -File tools\verify\verify.ps1 -SkipImage
    powershell -ExecutionPolicy Bypass -File tools\verify\verify.ps1 -Only t4

    -Root        raiz del proyecto (D:\servi-marketing por defecto)
    -Only tN     ejecuta solo una prueba (t0..t7); reusa artefactos previos
    -SkipImage   omite la prueba T5 de sd-cli/DreamShaper

Salidas (fuera de Git, ya excluidas por .gitignore):
    storage\qa\local-ai\resultado.md / resultado.json
    storage\qa\local-ai\voz\ / labios\ / imagen\ / ensamble\

Exit code: 0 si no hay FAIL, 1 si hay alguno.
#>
param(
    [string]$Root = "D:\servi-marketing",
    [string]$Only = "",
    [switch]$SkipImage
)

$ErrorActionPreference = "Continue"

$Tools = Join-Path $Root "tools"
$Qa = Join-Path $Root "storage\qa\local-ai"
$DirVoz = Join-Path $Qa "voz"
$DirLabios = Join-Path $Qa "labios"
$DirImagen = Join-Path $Qa "imagen"
$DirEnsamble = Join-Path $Qa "ensamble"
foreach ($d in @($DirVoz, $DirLabios, $DirImagen, $DirEnsamble)) {
    if (-not (Test-Path $d)) { New-Item -ItemType Directory -Path $d -Force | Out-Null }
}
$Utf8 = New-Object System.Text.UTF8Encoding($false)

# --------------------------------------------------------------------------- #
# registro de resultados
# --------------------------------------------------------------------------- #
$script:Results = @()
$script:Estado = @{}

function Add-Result([string]$Id, [string]$Estado, [string]$Nombre, [string]$Detalle) {
    $script:Results += [pscustomobject]@{ id = $Id; estado = $Estado; nombre = $Nombre; detalle = $Detalle }
    $script:Estado[$Id] = $Estado
    $color = "Green"
    if ($Estado -eq "WARN" -or $Estado -eq "SKIP") { $color = "Yellow" }
    elseif ($Estado -ne "PASS") { $color = "Red" }
    Write-Host ("  [{0}] {1} - {2}: {3}" -f $Estado, $Id, $Nombre, $Detalle) -ForegroundColor $color
}

function Run-Test([string]$Id, [string]$Titulo, [scriptblock]$Bloque) {
    if ($Only -ne "" -and $Only.ToLower() -ne $Id.ToLower()) { return }
    Write-Host ""
    Write-Host ("== {0} - {1} ==" -f $Id.ToUpper(), $Titulo) -ForegroundColor Cyan
    & $Bloque
}

function Puede([string]$Id, [string]$Artefacto) {
    if ($script:Estado[$Id] -eq "PASS") { return $true }
    if ($Only -ne "" -and (Test-Path $Artefacto)) { return $true }
    return $false
}

function Ejecutar([scriptblock]$Bloque, [string]$Log = $null) {
    $salida = ""
    try {
        $salida = (& $Bloque 2>&1 | Out-String)
    } catch {
        $salida = "excepcion: " + $_.Exception.Message
    }
    if ($Log) {
        try { [System.IO.File]::WriteAllText($Log, $salida, $Utf8) } catch { }
    }
    $codigo = 0
    if ($null -ne $LASTEXITCODE) { $codigo = $LASTEXITCODE }
    return @{ codigo = $codigo; salida = $salida }
}

function DuracionSeg([string]$Archivo) {
    $r = Ejecutar { & ffprobe -v error -show_entries format=duration -of csv=p=0 $Archivo }
    $txt = ""
    if ($r.codigo -eq 0) { $txt = $r.salida.Trim() }
    $txt = $txt -replace ",", "."
    $v = 0.0
    if ($txt) {
        try { $v = [double]::Parse($txt, [System.Globalization.CultureInfo]::InvariantCulture) } catch { $v = 0.0 }
    }
    return $v
}

# --------------------------------------------------------------------------- #
# configuracion y descubrimiento de herramientas
# --------------------------------------------------------------------------- #
$Config = $null
$archivoConfig = Join-Path $Root "tools\verify\config.json"
if (Test-Path $archivoConfig) {
    try { $Config = (Get-Content $archivoConfig -Raw | ConvertFrom-Json) } catch { }
}

function Cfg([string]$Clave) {
    if ($Config) {
        $prop = $Config.PSObject.Properties[$Clave]
        if ($prop) {
            $v = [string]$prop.Value
            if ($v -and $v.Trim() -ne "") { return $v.Trim() }
        }
    }
    return $null
}

function Find-Exe([string[]]$Nombres, [string[]]$Carpetas, [int]$Profundidad = 5) {
    foreach ($n in $Nombres) {
        foreach ($c in $Carpetas) {
            if ($c -and (Test-Path $c)) {
                $hit = Get-ChildItem -Path $c -Recurse -Depth $Profundidad -Filter $n -File -ErrorAction SilentlyContinue |
                    Where-Object { $_.FullName -notmatch "node_modules" } | Select-Object -First 1
                if ($hit) { return $hit.FullName }
            }
        }
        $cmd = Get-Command $n -ErrorAction SilentlyContinue
        if ($cmd) { return $cmd.Source }
    }
    return $null
}

$script:T = @{}

$script:T["python"] = Cfg "python"
if (-not $script:T["python"]) {
    $c = Get-Command python -ErrorAction SilentlyContinue
    if ($c) { $script:T["python"] = $c.Source }
}

$script:T["piperPython"] = $false
$script:T["piper"] = Cfg "piper"
if (-not $script:T["piper"]) {
    $p = Join-Path $Tools "piper\piper.exe"
    if (Test-Path $p) { $script:T["piper"] = $p }
}
if (-not $script:T["piper"]) { $script:T["piper"] = Find-Exe @("piper.exe") @($Tools) }
if (-not $script:T["piper"] -and $script:T["python"]) {
    $r = Ejecutar { & $script:T["python"] -m piper --help }
    if ($r.codigo -eq 0 -and $r.salida -match "(?i)piper") { $script:T["piperPython"] = $true }
}

$script:T["voz"] = Cfg "piperVoz"
if (-not $script:T["voz"]) {
    $hits = @()
    foreach ($c in @((Join-Path $Tools "piper"), $Tools, (Join-Path $Root "storage\models\piper"))) {
        if ($c -and (Test-Path $c)) {
            $hits += @(Get-ChildItem -Path $c -Recurse -Depth 6 -Filter "*davefx*.onnx" -File -ErrorAction SilentlyContinue)
        }
    }
    if ($hits.Count -gt 0) { $script:T["voz"] = ($hits | Select-Object -First 1).FullName }
}

$script:T["rhubarb"] = Cfg "rhubarb"
if (-not $script:T["rhubarb"]) {
    $p = Join-Path $Tools "rhubarb\rhubarb.exe"
    if (Test-Path $p) { $script:T["rhubarb"] = $p }
}
if (-not $script:T["rhubarb"]) { $script:T["rhubarb"] = Find-Exe @("rhubarb.exe") @($Tools) }

$script:T["blender"] = Cfg "blender"
if (-not $script:T["blender"]) {
    $p = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
    if (Test-Path $p) { $script:T["blender"] = $p }
}
if (-not $script:T["blender"]) {
    $script:T["blender"] = Find-Exe @("blender.exe") @("C:\Program Files\Blender Foundation") 3
}

$script:T["sd"] = Cfg "sd"
if (-not $script:T["sd"]) { $script:T["sd"] = Find-Exe @("sd-cli.exe", "sd.exe", "sdcpp.exe") @($Tools) 6 }

$script:T["sdModelo"] = Cfg "sdModelo"
if (-not $script:T["sdModelo"]) {
    $hits = @()
    foreach ($c in @($Tools, (Join-Path $Root "storage\models"))) {
        if ($c -and (Test-Path $c)) {
            $hits += @(Get-ChildItem -Path $c -Recurse -Depth 6 -Filter "*.safetensors" -File -ErrorAction SilentlyContinue)
            $hits += @(Get-ChildItem -Path $c -Recurse -Depth 6 -Filter "*.gguf" -File -ErrorAction SilentlyContinue)
        }
    }
    $m = $hits | Where-Object { $_.Name -match "(?i)dreamshaper" } | Sort-Object Length -Descending | Select-Object -First 1
    if (-not $m -and $hits.Count -gt 0) { $m = $hits | Sort-Object Length -Descending | Select-Object -First 1 }
    if ($m) { $script:T["sdModelo"] = $m.FullName }
}

foreach ($k in @("ffmpeg", "ffprobe", "node")) {
    $c = Get-Command $k -ErrorAction SilentlyContinue
    if ($c) { $script:T[$k] = $c.Source } else { $script:T[$k] = $null }
}

# --------------------------------------------------------------------------- #
# banner
# --------------------------------------------------------------------------- #
Write-Host "==================================================================="
Write-Host " Verificacion de integracion - herramientas de IA locales"
Write-Host " Cadena: Piper -> Rhubarb -> conversion -> Blender -> FFmpeg"
Write-Host "         + sd-cli/DreamShaper (CUDA) + entorno Remotion/OpenCode"
Write-Host "==================================================================="

# --------------------------------------------------------------------------- #
# T0 - descubrimiento
# --------------------------------------------------------------------------- #
Run-Test "t0" "Descubrimiento de herramientas" {
    $mapa = @{
        "blender" = "Blender (motor 3D)";
        "piper"   = "Piper (TTS local)";
        "voz"     = "voz es_ES-davefx-medium (.onnx)";
        "rhubarb" = "Rhubarb Lip Sync";
        "python"  = "Python";
        "ffmpeg"  = "FFmpeg";
        "ffprobe" = "FFprobe";
        "node"    = "Node.js"
    }
    foreach ($k in @("blender", "piper", "voz", "rhubarb", "python", "ffmpeg", "ffprobe", "node")) {
        if ($k -eq "piper" -and $script:T["piperPython"]) {
            Write-Host "    Piper (TTS local): via python -m piper" -ForegroundColor DarkGray
            continue
        }
        $donde = $script:T[$k]
        if ($donde) {
            Write-Host ("    {0}: {1}" -f $mapa[$k], $donde) -ForegroundColor DarkGray
        } else {
            Write-Host ("    {0}: NO ENCONTRADO" -f $mapa[$k]) -ForegroundColor DarkRed
        }
    }
    if ($script:T["sd"]) {
        Write-Host ("    sd (imagen): {0}" -f $script:T["sd"]) -ForegroundColor DarkGray
        if ($script:T["sdModelo"]) { Write-Host ("    modelo SD: {0}" -f $script:T["sdModelo"]) -ForegroundColor DarkGray }
    } else {
        Write-Host "    sd (imagen): no encontrado (T5 se omite; fijar config.json si esta instalado)" -ForegroundColor DarkYellow
    }

    $faltan = @()
    foreach ($k in @("blender", "voz", "rhubarb", "python", "ffmpeg", "ffprobe", "node")) {
        if (-not $script:T[$k]) { $faltan += $mapa[$k] }
    }
    if (-not $script:T["piper"] -and -not $script:T["piperPython"]) { $faltan += "Piper (TTS local)" }
    if ($faltan.Count -eq 0) {
        $extra = ""
        if ($script:T["sd"]) { $extra = " (y sd para imagen)" }
        Add-Result "t0" "PASS" "Descubrimiento" ("todas las herramientas localizadas" + $extra)
    } else {
        Add-Result "t0" "FAIL" "Descubrimiento" ("faltan: " + ($faltan -join ", ") + " - fijar rutas en tools\verify\config.json")
    }
}

# --------------------------------------------------------------------------- #
# T1 - Piper + voz DaveFX: texto -> WAV
# --------------------------------------------------------------------------- #
Run-Test "t1" "Piper + voz DaveFX: texto -> WAV" {
    $wav = Join-Path $DirVoz "prueba-davefx.wav"
    if (-not $script:T["voz"] -or -not ($script:T["piper"] -or $script:T["piperPython"]) -or -not $script:T["ffprobe"]) {
        Add-Result "t1" "SKIP" "Piper (voz)" "requisitos no disponibles (ver t0)"
        return
    }
    $txtFile = Join-Path $DirVoz "linea.txt"
    $log = Join-Path $DirVoz "piper.log"
    $linea = "Hola, soy el equipo de Servi. Esta es una prueba de la voz local para verificar la cadena completa de produccion."
    [System.IO.File]::WriteAllText($txtFile, $linea + "`r`n", $Utf8)

    $codigo = 1
    if ($script:T["piperPython"]) {
        $r = Ejecutar { & $script:T["python"] -m piper -m $script:T["voz"] -f $wav -i $txtFile } -Log $log
        $codigo = $r.codigo
    } else {
        $ayuda = Ejecutar { & $script:T["piper"] --help }
        if ($ayuda.salida -match "input[_-]file") {
            $r = Ejecutar { & $script:T["piper"] --model $script:T["voz"] --output_file $wav --input_file $txtFile } -Log $log
            $codigo = $r.codigo
        } else {
            $cmdStdin = '"{0}" --model "{1}" --output_file "{2}" < "{3}"' -f $script:T["piper"], $script:T["voz"], $wav, $txtFile
            $r = Ejecutar { cmd /s /c " $cmdStdin " } -Log $log
            $codigo = $r.codigo
        }
    }

    if ($codigo -ne 0 -or -not (Test-Path $wav)) {
        Add-Result "t1" "FAIL" "Piper (voz)" ("sintesis fallo (codigo " + $codigo + "); ver storage\qa\local-ai\voz\piper.log")
        return
    }
    $dur = DuracionSeg $wav
    $tam = (Get-Item $wav).Length

    # licencia de la voz: evidencia en el MODEL_CARD / config junto al modelo
    $lic = "sin MODEL_CARD junto a la voz: verificar cadena CC0 (doc, seccion licencias)"
    try {
        $dirModelo = Split-Path $script:T["voz"]
        $metas = @()
        $metas += Get-ChildItem $dirModelo -File -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -match "(?i)davefx|model_card" -and $_.Extension -ne ".onnx" }
        # evidencia versionada (el MODEL_CARD junto al .onnx vive fuera de Git)
        $docCard = Join-Path $Root "docs\produccion\VOZ_DAVEFX_MODEL_CARD.md"
        if (Test-Path $docCard) { $metas += Get-Item $docCard }
        $texto = ""
        foreach ($m in $metas) { $texto += (Get-Content $m.FullName -Raw -ErrorAction SilentlyContinue) + "`n" }
        if ($texto -match "(?i)rdh") { $lic = "cadena CC0 confirmada (fine-tune desde rdh, verificado en el MODEL_CARD local)" }
        elseif ($texto -match "(?i)lessac") { $lic = "ATENCION: la copia local desciende de lessac; re-descargar la voz re-entrenada de piper-voices (doc, licencias)" }
    } catch { }

    $estado = "PASS"
    if ($lic -match "ATENCION") { $estado = "WARN" }
    Add-Result "t1" $estado "Piper (voz)" ("WAV de {0}s ({1} KB) con es_ES-davefx-medium; {2}" -f [math]::Round($dur, 1), [math]::Round($tam / 1KB), $lic)
}

# --------------------------------------------------------------------------- #
# T2 - Rhubarb: WAV -> visemas
# --------------------------------------------------------------------------- #
Run-Test "t2" "Rhubarb Lip Sync: WAV -> visemas Preston Blair" {
    $wav = Join-Path $DirVoz "prueba-davefx.wav"
    if (-not $script:T["rhubarb"]) { Add-Result "t2" "SKIP" "Rhubarb" "rhubarb no encontrado (ver t0)"; return }
    if (-not (Puede "t1" $wav)) { Add-Result "t2" "SKIP" "Rhubarb" "requiere el WAV de t1"; return }
    $json = Join-Path $DirLabios "prueba-rhubarb.json"
    $log = Join-Path $DirLabios "rhubarb.log"
    $r = Ejecutar { & $script:T["rhubarb"] -f json -o $json -r phonetic $wav } -Log $log
    if ($r.codigo -ne 0 -or -not (Test-Path $json)) {
        Add-Result "t2" "FAIL" "Rhubarb" ("analisis fallo (codigo " + $r.codigo + "); ver labios\rhubarb.log")
        return
    }
    $cues = @()
    try { $cues = @((Get-Content $json -Raw | ConvertFrom-Json).mouthCues) } catch { }
    if ($cues.Count -lt 5) {
        Add-Result "t2" "FAIL" "Rhubarb" ("muy pocas mouthCues: " + $cues.Count)
        return
    }
    Add-Result "t2" "PASS" "Rhubarb" ("{0} mouthCues (Preston Blair, reconocedor phonetic para espanol) desde el WAV de Piper" -f $cues.Count)
}

# --------------------------------------------------------------------------- #
# T3 - conversion: visemas -> timeline Servi
# --------------------------------------------------------------------------- #
Run-Test "t3" "Conversion: visemas -> timeline Servi" {
    $json = Join-Path $DirLabios "prueba-rhubarb.json"
    if (-not $script:T["python"]) { Add-Result "t3" "SKIP" "Conversion" "python no encontrado (ver t0)"; return }
    if (-not (Puede "t2" $json)) { Add-Result "t3" "SKIP" "Conversion" "requiere el JSON de t2"; return }
    $vis = Join-Path $DirLabios "visemes_servi.json"
    $conv = Join-Path $Root "tools\verify\rhubarb_to_servi.py"
    $log = Join-Path $DirLabios "conversion.log"
    $r = Ejecutar { & $script:T["python"] $conv --in $json --out $vis --fps 30 } -Log $log
    if ($r.codigo -ne 0 -or -not (Test-Path $vis)) {
        Add-Result "t3" "FAIL" "Conversion" ("la conversion fallo (codigo " + $r.codigo + "); ver labios\conversion.log")
        return
    }
    $n = 0
    try { $n = @((Get-Content $vis -Raw | ConvertFrom-Json).cues).Count } catch { }
    if ($n -lt 1) { Add-Result "t3" "FAIL" "Conversion" "timeline sin estados"; return }
    Add-Result "t3" "PASS" "Conversion" ("{0} estados Servi listos para Blender (reposo, cerrada, abierta por escala)" -f $n)
}

# --------------------------------------------------------------------------- #
# T4 - Blender: visemas sobre el rostro AnimKit
# --------------------------------------------------------------------------- #
Run-Test "t4" "Blender: visemas sobre el rostro AnimKit" {
    $vis = Join-Path $DirLabios "visemes_servi.json"
    if (-not $script:T["blender"]) { Add-Result "t4" "SKIP" "Blender (labios)" "blender no encontrado (ver t0)"; return }
    if (-not (Puede "t3" $vis)) { Add-Result "t4" "SKIP" "Blender (labios)" "requiere el timeline de t3"; return }
    $animkit = Cfg "animkit"
    if (-not $animkit) {
        $animkit = Join-Path $Root "storage\library\quaternius\modular-men\variants\Servi-Electricista-AnimKit.blend"
    }
    if (-not (Test-Path $animkit)) {
        Add-Result "t4" "FAIL" "Blender (labios)" ("falta el AnimKit (" + $animkit + ") - generar con blender -b -P blender\scripts\build_animation_kit.py -- --character electricista --qa")
        return
    }
    $probe = Join-Path $Root "blender\scripts\lipsync_probe.py"
    $log = Join-Path $DirLabios "blender.log"
    $r = Ejecutar { & $script:T["blender"] -b -P $probe -- --visemes $vis --out $DirLabios --animkit $animkit } -Log $log

    $ok = $false
    $nStills = 0
    $resumenFile = Join-Path $DirLabios "resumen.json"
    if (Test-Path $resumenFile) {
        try {
            $res = Get-Content $resumenFile -Raw | ConvertFrom-Json
            if ($res.ok -eq $true) { $ok = $true }
            $nStills = @($res.stills).Count
        } catch { }
    }
    if (-not $ok -or $nStills -lt 3) {
        Add-Result "t4" "FAIL" "Blender (labios)" "la sonda no completo los stills; ver labios\blender.log"
        return
    }
    Add-Result "t4" "PASS" "Blender (labios)" ("{0} stills con la boca siguiendo la voz (reposo / cerrada / abierta); derivado en labios\probe_lipsync.blend" -f $nStills)
}

# --------------------------------------------------------------------------- #
# T5 - sd-cli + DreamShaper (CUDA): prompt -> PNG
# --------------------------------------------------------------------------- #
Run-Test "t5" "sd-cli + DreamShaper (CUDA): prompt -> PNG" {
    if ($SkipImage) { Add-Result "t5" "SKIP" "Imagen (SD)" "omitido con -SkipImage"; return }
    if (-not $script:T["sd"] -or -not $script:T["sdModelo"]) {
        Add-Result "t5" "SKIP" "Imagen (SD)" "sd-cli/sd.exe o modelo no encontrados - si estan instalados, fijar rutas en tools\verify\config.json"
        return
    }
    $png = Join-Path $DirImagen "prueba-sd.png"
    $log = Join-Path $DirImagen "sd.log"
    $log2 = Join-Path $DirImagen "sd-reintento.log"
    $prompt = "friendly cartoon electrician mascot, orange safety vest, yellow hard hat, big smile, thick outlines, flat colors, clean illustration, plain background"

    $r = Ejecutar { & $script:T["sd"] -m $script:T["sdModelo"] -p $prompt -o $png --steps 8 } -Log $log
    if ($r.codigo -ne 0 -or -not (Test-Path $png)) {
        # reintento sin -o: algunas builds escriben output.png en el directorio actual
        Push-Location $DirImagen
        try {
            $r2 = Ejecutar { & $script:T["sd"] -m $script:T["sdModelo"] -p $prompt --steps 8 } -Log $log2
            $salida2 = Join-Path $DirImagen "output.png"
            if ((Test-Path $salida2) -and -not (Test-Path $png)) { Move-Item $salida2 $png -Force }
        } finally { Pop-Location }
        if (-not (Test-Path $png)) {
            Add-Result "t5" "FAIL" "Imagen (SD)" ("generacion fallo (codigo " + $r.codigo + "); ver imagen\sd.log")
            return
        }
    }
    $tam = (Get-Item $png).Length
    if ($tam -lt 20KB) {
        Add-Result "t5" "FAIL" "Imagen (SD)" ("PNG sospechosamente pequeno: " + $tam + " bytes")
        return
    }
    $logsTxt = ""
    foreach ($f in @($log, $log2)) {
        if (Test-Path $f) { $logsTxt += [System.IO.File]::ReadAllText($f) }
    }
    $gtx = ""
    $nsm = Get-Command nvidia-smi -ErrorAction SilentlyContinue
    if ($nsm) {
        $q = Ejecutar { & nvidia-smi --query-gpu=name --format=csv,noheader }
        if ($q.codigo -eq 0 -and $q.salida.Trim() -ne "") { $gtx = $q.salida.Trim() }
    }
    $estado = "WARN"
    $gpu = "GPU no confirmada en el log (ver imagen\sd.log; posible build CPU)"
    if ($logsTxt -match "(?i)cuda") {
        $estado = "PASS"
        $gpu = "CUDA activo en el log"
    }
    $detalle = "PNG de {0} KB con {1}; {2}" -f [math]::Round($tam / 1KB), (Split-Path $script:T["sdModelo"] -Leaf), $gpu
    if ($gtx -ne "") { $detalle += "; GPU: " + $gtx }
    Add-Result "t5" $estado "Imagen (SD)" $detalle
}

# --------------------------------------------------------------------------- #
# T6 - ensamble FFmpeg: stills + voz -> MP4 vertical
# --------------------------------------------------------------------------- #
Run-Test "t6" "Ensamble FFmpeg: stills + voz -> MP4 vertical" {
    $wav = Join-Path $DirVoz "prueba-davefx.wav"
    if (-not $script:T["ffmpeg"] -or -not $script:T["ffprobe"]) {
        Add-Result "t6" "SKIP" "Ensamble (FFmpeg)" "ffmpeg/ffprobe no disponibles (ver t0)"
        return
    }
    if (-not (Test-Path $wav)) { Add-Result "t6" "SKIP" "Ensamble (FFmpeg)" "requiere el WAV de t1"; return }
    $stills = @(Get-ChildItem $DirLabios -Filter "visema_*.png" -File -ErrorAction SilentlyContinue | Sort-Object Name)
    if ($stills.Count -lt 2) { Add-Result "t6" "SKIP" "Ensamble (FFmpeg)" "requiere los stills de t4"; return }

    $mp4 = Join-Path $DirEnsamble "prueba-e2e.mp4"
    $lista = Join-Path $DirEnsamble "lista.ffconcat"
    $lineas = "ffconcat version 1.0"
    foreach ($s in $stills) {
        $lineas += "`nfile '" + ($s.FullName -replace '\\', '/') + "'"
        $lineas += "`nduration 1.0"
    }
    $lineas += "`nfile '" + ($stills[-1].FullName -replace '\\', '/') + "'"
    [System.IO.File]::WriteAllText($lista, $lineas + "`n", $Utf8)

    $r = Ejecutar { & ffmpeg -y -f concat -safe 0 -i $lista -i $wav -c:v libx264 -r 30 -pix_fmt yuv420p -c:a aac -shortest -movflags +faststart $mp4 }
    if ($r.codigo -ne 0 -or -not (Test-Path $mp4)) {
        Add-Result "t6" "FAIL" "Ensamble (FFmpeg)" "el ensamble fallo (ver ensamble\)"
        return
    }
    $dur = DuracionSeg $mp4
    if ($dur -lt 1.0) {
        Add-Result "t6" "FAIL" "Ensamble (FFmpeg)" ("MP4 demasiado corto: " + $dur + "s")
        return
    }
    Add-Result "t6" "PASS" "Ensamble (FFmpeg)" ("MP4 vertical de {0}s: la cadena voz -> visemas -> rostro -> video cierra de extremo a extremo" -f [math]::Round($dur, 1))
}

# --------------------------------------------------------------------------- #
# T7 - entorno Remotion + OpenCode
# --------------------------------------------------------------------------- #
Run-Test "t7" "Entorno Remotion + OpenCode" {
    $avisos = @()
    $rv = ""
    if ($script:T["node"]) {
        $r = Ejecutar { & node --version }
        if ($r.codigo -eq 0) { $rv = ($r.salida.Trim() -split "`n")[0] } else { $avisos += "node no responde" }
    } else {
        $avisos += "node no encontrado"
    }
    $verRemotion = ""
    $pkgRemotion = Join-Path $Root "remotion\package.json"
    if (Test-Path $pkgRemotion) {
        try { $verRemotion = (Get-Content $pkgRemotion -Raw | ConvertFrom-Json).dependencies.remotion } catch { }
    } else {
        $avisos += "falta remotion\package.json"
    }
    if (-not (Test-Path (Join-Path $Root "remotion\node_modules"))) {
        $avisos += "remotion sin node_modules (npm install dentro de remotion\)"
    }
    if (-not (Test-Path (Join-Path $Root ".opencode\skills"))) { $avisos += "falta .opencode\skills" }
    if (-not (Test-Path (Join-Path $Root "opencode.jsonc"))) { $avisos += "falta opencode.jsonc" }

    $oc = ""
    $c = Get-Command opencode -ErrorAction SilentlyContinue
    if ($c) {
        $ro = Ejecutar { & opencode --version }
        if ($ro.codigo -eq 0 -and $ro.salida.Trim() -ne "") { $oc = ($ro.salida.Trim() -split "`n")[0] }
    } else {
        $avisos += "opencode CLI no esta en PATH (opcional: el agente puede vivir en su propia instalacion)"
    }

    $detalle = "node " + $rv + " - remotion " + $verRemotion
    if ($oc -ne "") { $detalle += " - opencode " + $oc }
    $graves = @($avisos | Where-Object { $_ -notmatch "opencode CLI" })
    if ($graves.Count -eq 0) {
        Add-Result "t7" "PASS" "Entorno" $detalle
    } else {
        Add-Result "t7" "WARN" "Entorno" ($detalle + "; avisos: " + ($avisos -join "; "))
    }
}

# --------------------------------------------------------------------------- #
# reporte
# --------------------------------------------------------------------------- #
$ahora = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$fallos = @($script:Results | Where-Object { $_.estado -eq "FAIL" })
$warns = @($script:Results | Where-Object { $_.estado -eq "WARN" })
$skips = @($script:Results | Where-Object { $_.estado -eq "SKIP" })
$pases = @($script:Results | Where-Object { $_.estado -eq "PASS" })

$general = "OK"
if ($fallos.Count -gt 0) { $general = "FALLO" }
elseif ($warns.Count -gt 0) { $general = "OK CON ADVERTENCIAS" }

$md = @()
$md += "# Verificacion de integracion - IA local"
$md += ""
$md += "Fecha: $ahora"
$md += "Raiz: $Root"
$md += ""
$md += "## Resultado general: $general"
$md += ""
$md += "PASS: $($pases.Count) - WARN: $($warns.Count) - FAIL: $($fallos.Count) - SKIP: $($skips.Count)"
$md += ""
$md += "| Prueba | Estado | Nombre | Detalle |"
$md += "|---|---|---|---|"
foreach ($r in $script:Results) {
    $det = $r.detalle -replace "\|", "/"
    $md += ("| {0} | {1} | {2} | {3} |" -f $r.id, $r.estado, $r.nombre, $det)
}
$md += ""
$md += "## Rutas descubiertas"
$md += ""
$md += "| Herramienta | Ruta |"
$md += "|---|---|"
foreach ($k in @("blender", "piper", "voz", "rhubarb", "sd", "sdModelo", "python", "ffmpeg", "ffprobe", "node")) {
    $v = $script:T[$k]
    if (-not $v) {
        if ($k -eq "piper" -and $script:T["piperPython"]) { $v = "python -m piper" } else { $v = "(no encontrada)" }
    }
    $md += ("| {0} | {1} |" -f $k, $v)
}
$md += ""
$md += "## Artefactos (fuera de Git)"
$md += ""
$md += "| Archivo | Tamano |"
$md += "|---|---|"
foreach ($f in @(Get-ChildItem $Qa -Recurse -File -ErrorAction SilentlyContinue | Sort-Object FullName)) {
    $md += ("| {0} | {1} KB |" -f ($f.FullName.Substring($Qa.Length + 1)), [math]::Round($f.Length / 1KB))
}
$md += ""
$md += "Documentacion: docs/produccion/IA_LOCAL_INTEGRACION.md"

[System.IO.File]::WriteAllText((Join-Path $Qa "resultado.md"), ($md -join "`r`n") + "`r`n", $Utf8)

$jsonOut = @{
    fecha   = $ahora
    root    = $Root
    general = $general
    resumen = @{ pass = $pases.Count; warn = $warns.Count; fail = $fallos.Count; skip = $skips.Count }
    pruebas = $script:Results
    rutas   = $script:T
}
[System.IO.File]::WriteAllText((Join-Path $Qa "resultado.json"), ($jsonOut | ConvertTo-Json -Depth 4), $Utf8)

Write-Host ""
Write-Host ("===================================================================") -ForegroundColor Cyan
Write-Host (" RESULTADO: {0}   (PASS {1} / WARN {2} / FAIL {3} / SKIP {4})" -f $general, $pases.Count, $warns.Count, $fallos.Count, $skips.Count) -ForegroundColor $(if ($fallos.Count -gt 0) { "Red" } elseif ($warns.Count -gt 0) { "Yellow" } else { "Green" })
Write-Host (" Reporte: {0}" -f (Join-Path $Qa "resultado.md"))
Write-Host ("===================================================================") -ForegroundColor Cyan

if ($fallos.Count -gt 0) { exit 1 } else { exit 0 }
