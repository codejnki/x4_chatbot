<#
.SYNOPSIS
    Captures high-quality audio from the default microphone and transcribes it to text.

.DESCRIPTION
    This script uses the built-in .NET Speech Recognition engine to listen to the default
    audio input device and output the recognized text as a continuous stream. This allows
    the output to be piped to other commands or tools, similar to a UNIX-style pipeline.

    This version uses a stable, event-driven model and has been updated to show the
    confidence score for hypothesized results, which is critical for debugging. The script
    runs continuously until the user presses the Enter key.

    Audio quality (sample rate, bit depth) is determined by the microphone's default
    format in the Windows Sound control panel. For best results, configure your
    microphone to your desired quality settings in Windows.

.PARAMETER Debug
    A common parameter that enables debug mode. This provides additional
    logging and saves the captured audio of each hypothesized phrase to a .wav file.

.EXAMPLE
    PS C:\> .\Start-Transcription.ps1
    Listening... Speak into your microphone. Press ENTER to stop.
    Hello world.

.EXAMPLE
    PS C:\> .\Start-Transcription.ps1 -Debug
    [16:00:05 DEBUG] Engine Hypothesized: 'ello' (Confidence: 0.451)
    [16:00:05 DEBUG] Saving hypothesized audio to 'C:\Users\user\Documents\debug-audio-1.wav'
    [16:00:06 DEBUG] Speech Recognized: 'Hello' (Confidence: 0.951)
    Hello

.NOTES
    Author: Gemini
    Version: 6.2
    Requires: Windows PowerShell or PowerShell 7 on a Windows system.
#>
[CmdletBinding()]
param (
    # Audio quality parameters have been removed as System.Speech uses the
    # default device format configured in Windows Sound settings.
)

# Determine if debug mode is active and store it in a script-level variable.
$script:isDebug = $PSBoundParameters.ContainsKey('Debug')
$script:debugFileCounter = 1

# Helper function for logging debug messages.
function Write-Log {
    param ([string]$Message)
    if ($script:isDebug) {
        Write-Host "[$((Get-Date).ToString('HH:mm:ss')) DEBUG] $Message" -ForegroundColor Cyan
    }
}

try {
    Write-Log "Script starting."
    Add-Type -AssemblyName System.Speech
    Write-Log "System.Speech assembly loaded."

    # --- Initialize the Speech Recognition Engine ---
    $culture = [System.Globalization.CultureInfo]::CurrentUICulture
    Write-Log "Initializing speech recognition engine for culture: $($culture.Name)"
    $recognizer = New-Object System.Speech.Recognition.SpeechRecognitionEngine($culture)
    Write-Log "Engine object created."

    # Configure the recognizer to use the default audio input device.
    # The engine will use the format set in Windows Sound settings.
    $recognizer.SetInputToDefaultAudioDevice()
    Write-Log "Set input to default audio device."

    # Adjust engine timeouts to be more lenient. This makes it more likely
    # to retain the audio buffer for low-confidence hypotheses.
    $recognizer.BabbleTimeout = [System.TimeSpan]::FromSeconds(5)
    $recognizer.EndSilenceTimeout = [System.TimeSpan]::FromSeconds(2)
    $recognizer.EndSilenceTimeoutAmbiguous = [System.TimeSpan]::FromSeconds(2)
    Write-Log "Set engine timeouts: Babble=5s, EndSilence=2s"

    # Load the dictation grammar for free-form speech.
    $grammar = New-Object System.Speech.Recognition.DictationGrammar
    $recognizer.LoadGrammar($grammar)
    Write-Log "Dictation grammar loaded."

    # --- Register Event Handlers ---

    # Event handler for successfully recognized speech.
    Write-Log "Registering 'SpeechRecognized' event handler."
    $recognizedAction = {
        param ($sender, $e)
        if ($null -eq $e.Result) { return }
        $recognizedText = $e.Result.Text
        $confidence = $e.Result.Confidence

        if ($using:script:isDebug) {
            Write-Host "[$((Get-Date).ToString('HH:mm:ss')) DEBUG] Speech Recognized: '$recognizedText' (Confidence: $($confidence.ToString('F3')))" -ForegroundColor Green
        }
        Write-Output $recognizedText
    }
    $recognizedEvent = Register-ObjectEvent -InputObject $recognizer -EventName "SpeechRecognized" -Action $recognizedAction

    # In debug mode, register an event to capture hypothesized audio.
    if ($script:isDebug) {
        Write-Log "Registering 'SpeechHypothesized' event handler for debug mode."
        $hypothesizedAction = {
            param ($sender, $e)
            if ($null -eq $e.Result) { return }
            
            # MODIFIED: Added confidence score to the log output.
            $hypothesizedText = $e.Result.Text
            $confidence = $e.Result.Confidence
            Write-Host "[$((Get-Date).ToString('HH:mm:ss')) DEBUG] Engine Hypothesized: '$hypothesizedText' (Confidence: $($confidence.ToString('F3')))" -ForegroundColor Gray
            
            # Save audio on hypothesis to debug low-confidence captures.
            if ($null -ne $e.Result.Audio) {
                $fileName = "debug-audio-$($script:debugFileCounter).wav"
                $filePath = Join-Path -Path $using:PWD -ChildPath $fileName
                Write-Host "[$((Get-Date).ToString('HH:mm:ss')) DEBUG] Saving hypothesized audio to '$filePath'" -ForegroundColor Yellow
                $fileStream = $null
                try {
                    $fileStream = New-Object System.IO.FileStream($filePath, [System.IO.FileMode]::Create)
                    $e.Result.Audio.WriteToWaveStream($fileStream)
                    $script:debugFileCounter++
                }
                catch {
                    Write-Warning "Failed to save debug audio file. Error: $_"
                }
                finally {
                    if ($fileStream) { $fileStream.Dispose() }
                }
            }
        }
        $hypothesizedEvent = Register-ObjectEvent -InputObject $recognizer -EventName "SpeechHypothesized" -Action $hypothesizedAction
    }

    # --- Start Recognition ---
    Write-Log "Starting continuous recognition..."
    $recognizer.RecognizeAsync([System.Speech.Recognition.RecognizeMode]::Multiple)

    Write-Host "Listening... Speak into your microphone. Press ENTER to stop." -ForegroundColor Green
    Read-Host | Out-Null

}
catch {
    Write-Error "An unexpected error occurred: $_"
}
finally {
    # --- Cleanup ---
    Write-Log "Script stopping. Cleaning up resources."
    
    # Unregister events BEFORE disposing the object they belong to.
    if ($recognizedEvent) { Unregister-Event -SubscriptionId $recognizedEvent.Id -ErrorAction SilentlyContinue }
    if ($hypothesizedEvent) { Unregister-Event -SubscriptionId $hypothesizedEvent.Id -ErrorAction SilentlyContinue }
    Write-Log "Event handlers unregistered."

    if ($recognizer) {
        $recognizer.RecognizeAsyncStop()
        $recognizer.Dispose()
        Write-Log "Recognizer stopped and disposed."
    }
    
    Write-Host "Transcription stopped." -ForegroundColor Yellow
}