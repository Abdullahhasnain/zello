param(
    [string]$ModelDirectory = (Join-Path $PSScriptRoot '..\..\services\local_voice\models')
)

$ErrorActionPreference = 'Stop'
$target = [System.IO.Path]::GetFullPath($ModelDirectory)
New-Item -ItemType Directory -Path $target -Force | Out-Null
$base = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1'
$models = @(
    @{ Name = 'kokoro-v1.0.int8.onnx'; MinimumBytes = 100000000 },
    @{ Name = 'voices-v1.0.bin'; MinimumBytes = 1000000 }
)

foreach ($model in $models) {
    $destination = Join-Path $target $model.Name
    if ((Test-Path -LiteralPath $destination) -and
        (Get-Item -LiteralPath $destination).Length -ge $model.MinimumBytes) {
        Write-Host "$($model.Name) already downloaded."
        continue
    }
    $temporary = "$destination.partial"
    Write-Host "Downloading $($model.Name)..."
    & curl.exe --fail --location --retry 3 --connect-timeout 20 --max-time 600 --output $temporary "$base/$($model.Name)"
    if ($LASTEXITCODE -ne 0) {
        throw "Download of $($model.Name) failed (curl exit $LASTEXITCODE)."
    }
    if ((Get-Item -LiteralPath $temporary).Length -lt $model.MinimumBytes) {
        throw "Download of $($model.Name) is incomplete."
    }
    Move-Item -LiteralPath $temporary -Destination $destination -Force
}

Write-Host "Kokoro models ready in $target"
