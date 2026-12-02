param([Parameter(Mandatory = $true)][string]$WaveFile)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
Add-Type -AssemblyName System.Speech
$englishRecognizer = [System.Speech.Recognition.SpeechRecognitionEngine]::InstalledRecognizers() |
    Where-Object { $_.Culture.TwoLetterISOLanguageName -eq 'en' } |
    Select-Object -First 1
if (-not $englishRecognizer) { throw 'No English desktop speech recognizer is installed.' }
$engine = [System.Speech.Recognition.SpeechRecognitionEngine]::new($englishRecognizer)
try {
    $engine.LoadGrammar([System.Speech.Recognition.DictationGrammar]::new())
    $engine.SetInputToWaveFile($WaveFile)
    while ($true) {
        try { $phrase = $engine.Recognize() }
        catch [InvalidOperationException] {
            # Desktop SAPI releases file input immediately after the last phrase.
            if ($engine.AudioState -eq 'Stopped' -and $_.Exception.Message -match 'No audio input') { break }
            throw
        }
        if (-not $phrase) { break }
        [Console]::WriteLine($phrase.Text)
    }
} finally {
    $engine.Dispose()
}
