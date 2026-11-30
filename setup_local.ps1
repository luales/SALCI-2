# =====================================================================
# SALCI - Prepara la configuracion local de un compañero (no se versiona)
#
# Uso:
#   powershell -ExecutionPolicy Bypass -File setup_local.ps1
#   powershell -ExecutionPolicy Bypass -File setup_local.ps1 -Dsn 'sqlsrv:Server=.\SQLEXPRESS01;Database=SALCI;TrustServerCertificate=1'
#
# Crea app/config.local.php desde la plantilla con un JWT_SECRET propio.
# Si el archivo ya existe, NO lo sobrescribe.
# Requiere PHP en la ruta indicada por -Php (por defecto XAMPP).
# =====================================================================

param(
    [string] $Php = 'C:\xampp\php\php.exe',
    [string] $Dsn = ''
)

$ErrorActionPreference = 'Stop'

$repo    = $PSScriptRoot
$ejemplo = Join-Path $repo 'app\config.local.php.example'
$destino = Join-Path $repo 'app\config.local.php'

if (Test-Path $destino) {
    Write-Host 'app/config.local.php ya existe: no se sobrescribe.' -ForegroundColor Yellow
    exit 0
}

if (-not (Test-Path $ejemplo)) {
    throw "No se encontro la plantilla: $ejemplo"
}

if (-not (Test-Path $Php)) {
    throw "No se encontro PHP en '$Php'. Indica la ruta con -Php."
}

$secret = (& $Php -r 'echo bin2hex(random_bytes(32));' 2>$null).Trim()
if ($secret -notmatch '^[a-f0-9]{64}$') {
    throw 'No se pudo generar un JWT_SECRET valido de 64 caracteres hexadecimales.'
}

$contenido = Get-Content $ejemplo -Raw
$placeholder = "define('JWT_SECRET', 'PEG-AQUI-CAMBIAR-POR-64-CARACTERES-HEX');"

if ($contenido -notlike "*$placeholder*") {
    throw 'La plantilla no contiene el marcador de JWT_SECRET esperado.'
}

$contenido = $contenido.Replace(
    $placeholder,
    "define('JWT_SECRET', '$secret');"
)

if ($Dsn -ne '') {
    $lineaDsn = "// define('DB_DSN', 'sqlsrv:Server=.\\SQLEXPRESS01;Database=prueba;TrustServerCertificate=1');"
    if ($contenido -like "*$lineaDsn*") {
        $contenido = $contenido.Replace($lineaDsn, "define('DB_DSN', '$Dsn');")
    } else {
        $contenido += "`n`ndefine('DB_DSN', '$Dsn');`n"
    }
}

# UTF-8 sin BOM: PHP prefiere archivos sin marca de orden de bytes.
$utf8SinBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($destino, $contenido, $utf8SinBom)

Write-Host 'Listo: se creo app/config.local.php con un JWT_SECRET propio.' -ForegroundColor Green
Write-Host 'Ese archivo esta ignorado por Git: no lo subas ni lo compartas.' -ForegroundColor DarkYellow
if ($Dsn -ne '') {
    Write-Host "DB_DSN configurado: $Dsn"
}
