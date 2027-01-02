<#
Installs the kit into this folder. Nothing is installed for the whole PC and no administrator rights are needed.

  .\setup.ps1                          video tools only (Windows voices or your own recordings for narration)
  .\setup.ps1 -Voices kokoro           adds clear, natural voices (about 0.2 GB of packages, 0.35 GB of model files)
  .\setup.ps1 -Voices expressive       adds tones and your own voice as well (about 2 GB of packages, 3 GB of models)
  .\setup.ps1 -Voices expressive -Gpu  the same, for a PC with an NVIDIA card

  -GetModels        also download the model files (or copy them by hand: guides/voices.md)
  -NpmRegistry URL  your company's npm mirror      -PipIndex URL  your company's Python mirror
  -TorchIndex URL   mirror of https://download.pytorch.org/whl/cu124 (only with -Gpu)

If Windows refuses to run scripts:  powershell -ExecutionPolicy Bypass -File .\setup.ps1
If that is blocked too, OFFICE_USE.md lists the same steps as single commands.
#>
param([ValidateSet('none', 'kokoro', 'expressive')][string]$Voices = 'none', [switch]$Gpu, [switch]$GetModels,
      [string]$NpmRegistry, [string]$PipIndex, [string]$TorchIndex = 'https://download.pytorch.org/whl/cu124')
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$env:DO_NOT_TRACK = '1'

function Invoke-Step { param($Label, [scriptblock]$Step) Write-Host "== $Label"; & $Step; if ($LASTEXITCODE) { throw "$Label failed (see the lines above)." } }
foreach ($tool in 'node', 'npm', 'python') {
    if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) { throw "$tool was not found. Install it first: see OFFICE_USE.md." }
}
if ($Gpu -and $Voices -ne 'expressive') { throw '-Gpu only helps the expressive voices. Add: -Voices expressive' }
if ($PipIndex) { $env:PIP_INDEX_URL = $PipIndex; $env:UV_DEFAULT_INDEX = $PipIndex }

# Exact versions from package-lock.json, with no package allowed to run its own install script.
$registry = if ($NpmRegistry) { "--registry=$NpmRegistry", '--replace-registry-host=always' } else { @() }
Invoke-Step 'Video tools' { npm ci --ignore-scripts --no-audit --no-fund @registry }

# HyperFrames ships a few extras that are not open source. The kit does not use them, so they are removed.
Write-Host '== Removing GSAP and stock sound effects from HyperFrames (not open source, not used)'
$dist = 'node_modules\hyperframes\dist'
Get-ChildItem "$dist\vendor\npm" -Directory -Filter 'gsap@*' -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force
foreach ($extra in "$dist\skills\media-use", "$dist\studio") { if (Test-Path $extra) { Remove-Item $extra -Recurse -Force } } # studio is HyperFrames' own editor, with GSAP built in

if ($Voices -ne 'none') {
    Invoke-Step 'Python folder for voices' { python -m venv .venv }
    Invoke-Step 'Kokoro voices' { .venv\Scripts\python -m pip install -q --disable-pip-version-check kokoro-onnx==0.7.0 soundfile==0.14.0 }
}
if ($Voices -eq 'expressive') {
    $env:UV_PYTHON_INSTALL_DIR = "$PSScriptRoot\.python"
    Invoke-Step 'uv (package installer)' { .venv\Scripts\python -m pip install -q --disable-pip-version-check uv==0.14.0 }
    # Uses Python 3.11 if the PC has it; otherwise uv downloads one into .python in this folder.
    Invoke-Step 'Python 3.11' { .venv\Scripts\python -m uv venv -q --clear --python 3.11 .venv-expressive }
    Invoke-Step 'Chatterbox voices' { .venv\Scripts\python -m uv pip install -q --python .venv-expressive\Scripts\python.exe chatterbox-tts==0.1.7 'setuptools<81' }
    if ($Gpu) { Invoke-Step 'NVIDIA support' { .venv\Scripts\python -m uv pip install -q --python .venv-expressive\Scripts\python.exe 'torch==2.6.0+cu124' 'torchaudio==2.6.0+cu124' --index-url $TorchIndex } }
}

# Model files, with the fingerprints of the files this kit was tested with.
$kokoro = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0'
$chatterbox = 'https://huggingface.co/ResembleAI/chatterbox/resolve/5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18'
$models = @(
    @('kokoro', "$kokoro/kokoro-v1.0.onnx", '7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5'),
    @('kokoro', "$kokoro/voices-v1.0.bin", 'bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d'))
if ($Voices -eq 'expressive') { $models += @(
    @('chatterbox', "$chatterbox/ve.safetensors", 'f0921cab452fa278bc25cd23ffd59d36f816d7dc5181dd1bef9751a7fb61f63c'),
    @('chatterbox', "$chatterbox/t3_cfg.safetensors", '914cb1696f47527fe8852ca8f1fe1fa63cb34f76f9c715e84e067b744dd0da81'),
    @('chatterbox', "$chatterbox/s3gen.safetensors", '2b78103c654207393955e4900aac14a12de8ef25f4b09424f1ef91941f161d4e'),
    @('chatterbox', "$chatterbox/tokenizer.json", 'd71e3a44eabb1784df9a68e9f95b251ecbf1a7af6a9f50835856b2ca9d8c14a5'),
    @('chatterbox', "$chatterbox/conds.pt", '6552d70568833628ba019c6b03459e77fe71ca197d5c560cef9411bee9d87f4e')) }
if ($Voices -ne 'none') {
    foreach ($m in $models) {
        $folder = "models\$($m[0])"; $file = Join-Path $folder (Split-Path $m[1] -Leaf)
        New-Item -ItemType Directory -Force $folder | Out-Null
        if (-not (Test-Path $file) -and $GetModels) {
            Write-Host "== Downloading $(Split-Path $file -Leaf)"
            $ProgressPreference = 'SilentlyContinue'
            foreach ($try in 1..3) {
                try { Invoke-WebRequest $m[1] -OutFile "$file.part" -UseBasicParsing; break }
                catch { if ($try -eq 3) { throw }; Write-Host "   connection lost, trying again"; Start-Sleep 5 }
            }
            Move-Item "$file.part" $file -Force
        }
        if ((Test-Path $file) -and (Get-FileHash $file).Hash -ne $m[2].ToUpper()) { throw "$file is not the file this kit was tested with. Delete it and get it again." }
    }
}
Write-Host ''
python kit.py doctor
