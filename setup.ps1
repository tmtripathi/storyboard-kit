# One-time setup. Use -Gpu on a PC with an NVIDIA card.
param([switch]$Gpu)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$env:DO_NOT_TRACK = '1'
foreach ($tool in 'node', 'npm', 'python', 'ffmpeg') {
    if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) { throw "$tool is not on PATH. See README.md." }
}
function Invoke-Step { param($Label, [scriptblock]$Step) Write-Host "== $Label"; & $Step; if ($LASTEXITCODE) { throw "$Label failed" } }

Invoke-Step 'Node packages' { npm ci }
Invoke-Step 'Turn off usage tracking' { npx hyperframes telemetry disable }
Invoke-Step 'Voice tools' { python -m venv .venv; .venv\Scripts\python -m pip install -q uv kokoro-onnx==0.7.0 soundfile }
$env:UV_PYTHON_INSTALL_DIR = "$PSScriptRoot\.python"
Invoke-Step 'Python 3.11 for the expressive voices' { .venv\Scripts\python -m uv venv --python 3.11 .venv-expressive }
Invoke-Step 'Expressive voices' { .venv\Scripts\python -m uv pip install --python .venv-expressive\Scripts\python.exe chatterbox-tts==0.1.7 "setuptools<81" }
if ($Gpu) {
    Invoke-Step 'NVIDIA support' { .venv\Scripts\python -m uv pip install --python .venv-expressive\Scripts\python.exe "torch==2.6.0+cu124" "torchaudio==2.6.0+cu124" --index-url https://download.pytorch.org/whl/cu124 }
}
$env:HYPERFRAMES_PYTHON = "$PSScriptRoot\.venv\Scripts\python.exe"
Invoke-Step 'Reference voice model' { npx hyperframes tts "Setup complete." -o "$env:TEMP\storyboard-setup.wav" }
Write-Host "Done. Try: .venv\Scripts\python engine\build.py storyboards\example.json"
