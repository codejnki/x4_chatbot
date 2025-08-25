param(
    [switch]$debug
)

Add-Type -AssemblyName System.Speech

$recognizer = New-Object System.Speech.Recognition.SpeechRecognitionEngine

# --- Event Handler ---
# This block of code runs every time speech is successfully recognized.
$onRecognition = {
    param($sender, $event)

    $result = $event.Result
    if ($null -ne $result -and -not [string]::IsNullOrEmpty($result.Text)) {
        $recognizedText = $result.Text

        if ($debug.IsPresent) {
            # DEBUG MODE
            $outputString = "Recognized: $recognizedText"
            $audioSaved = $false
            $fileStream = $null # Initialize to null
            try {
                $audio = $result.Audio
                if ($null -ne $audio) {
                    $outputPath = ".\debug-audio.wav"
                    $fileStream = New-Object System.IO.FileStream($outputPath, "Create")
                    $audio.WriteToWaveStream($fileStream)
                    $audioSaved = $true
                }
            }
            catch {
                Write-Warning "Error saving audio: $($_.Exception.Message)"
            }
            finally {
                # Ensure the file stream is always closed and disposed of
                if ($null -ne $fileStream) {
                    $fileStream.Close()
                    $fileStream.Dispose()
                }
            }

            $outputString += if ($audioSaved) { " (Audio saved)" } else { " (Audio save failed)" }
            Write-Host $outputString

        } else {
            # NORMAL (PIPEABLE) MODE
            Write-Output $recognizedText
        }
    }
}

# --- Main Script Logic ---
try {
    # Register our event handler to the SpeechRecognized event
    Register-ObjectEvent -InputObject $recognizer -EventName SpeechRecognized -Action $onRecognition | Out-Null

    $recognizer.SetInputToDefaultAudioDevice()
    $recognizer.LoadGrammar((New-Object System.Speech.Recognition.DictationGrammar))

    # Start asynchronous recognition. 'Multiple' means it keeps listening after a recognition.
    $recognizer.RecognizeAsync("Multiple")

    if ($debug.IsPresent) {
        Write-Host "Listening... Speak into your microphone. Press Ctrl+C to exit."
    }

    # Keep the script running while the recognizer listens in the background.
    while ($true) {
        Start-Sleep -Seconds 1
    }
}
catch {
    Write-Error "A critical error occurred: $($_.Exception.Message)"
}
finally {
    # Clean up when the script exits (e.g., with Ctrl+C)
    if ($null -ne $recognizer) {
        $recognizer.Dispose()
    }
    Get-EventSubscriber -SourceIdentifier *.SpeechRecognized | Unregister-Event
}