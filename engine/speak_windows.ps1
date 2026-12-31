# Speaks the lines in a jobs file with the voices built into Windows. voice.py starts it.
param([string]$Jobs)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$plan = Get-Content -Raw -Encoding UTF8 $Jobs | ConvertFrom-Json
$format = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(24000, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
$speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer
$english = @($speaker.GetInstalledVoices() | Where-Object { $_.Enabled -and $_.VoiceInfo.Culture.Name -like 'en*' } | ForEach-Object { $_.VoiceInfo })
foreach ($job in $plan.jobs) {
    $pick = @($english | Where-Object { $_.Gender -eq $job.gender }) + $english | Select-Object -First 1
    if ($pick) { $speaker.SelectVoice($pick.Name) }
    $speaker.SetOutputToWaveFile((Join-Path $plan.root $job.out), $format)
    $speaker.Speak($job.text)
    $speaker.SetOutputToNull()
}
