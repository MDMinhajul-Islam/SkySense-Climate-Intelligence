param(
    [string]$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")),
    [int[]]$SegmentNumber
)

$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Speech

$segmentsPath = Join-Path $ProjectRoot "demo\segments.json"
$outputDir = Join-Path $ProjectRoot "demo\build\tts"
New-Item -ItemType Directory -Force -Path $outputDir | Out-Null
$segments = Get-Content -Raw -Encoding UTF8 $segmentsPath | ConvertFrom-Json

for ($index = 0; $index -lt $segments.Count; $index++) {
    if ($SegmentNumber -and ($index + 1) -notin $SegmentNumber) { continue }
    $synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
    # A moderately brisk, neutral synthetic delivery minimizes post-processing
    # while staying clear inside the assessment's 118-second timing grid.
    $synth.Rate = 2
    $synth.Volume = 100
    $output = Join-Path $outputDir ("segment_{0:D2}.wav" -f ($index + 1))
    $synth.SetOutputToWaveFile($output)
    $synth.Speak([string]$segments[$index].text)
    $synth.Dispose()
    Write-Output $output
}
