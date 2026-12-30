# Records 30 seconds from your microphone into me.wav. Run it when you are ready to read.
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$listing = ffmpeg -hide_banner -list_devices true -f dshow -i dummy 2>&1 | ForEach-Object { "$_" }
$mics = @($listing | Where-Object { $_ -match '"(.+)" \(audio\)' } | ForEach-Object { [regex]::Match($_, '"(.+)"').Groups[1].Value })
if (-not $mics) { Write-Host "No microphone found. Check Windows Settings > Privacy > Microphone."; exit 1 }
$mic = $mics[0]
Write-Host "Microphone: $mic"
Write-Host "Recording starts after the countdown and runs for 30 seconds."
3..1 | ForEach-Object { Write-Host "$_..."; Start-Sleep 1 }
Write-Host "READ NOW" -ForegroundColor Green
ffmpeg -hide_banner -loglevel error -y -f dshow -i "audio=$mic" -t 30 -ac 1 -ar 48000 "$here\me.wav"
if (Test-Path "$here\me.wav") {
    Write-Host "Saved $here\me.wav"
    ffmpeg -hide_banner -i "$here\me.wav" -af volumedetect -f null NUL 2>&1 | Select-String 'mean_volume|max_volume'
    Write-Host "Listen to it with:  Invoke-Item `"$here\me.wav`""
}
