"""
Voice input module for CLI applications.
Handles audio recording and speech-to-text transcription using Whisper.
"""

import sounddevice as sd
from scipy.io.wavfile import write
import whisper
import numpy as np
from typing import Optional
import os

# Global Whisper model (loaded once for efficiency)
_whisper_model = None

def get_whisper_model(model_size: str = "base"):
    """
    Load and cache the Whisper model.

    Args:
        model_size: Model size (tiny, base, small, medium, large)

    Returns:
        Loaded Whisper model
    """
    global _whisper_model
    if _whisper_model is None:
        print(f"Loading Whisper model ({model_size})...")
        _whisper_model = whisper.load_model(model_size)
    return _whisper_model


def record_audio(filename: str = "input.wav", samplerate: int = 16000) -> bool:
    """
    Record audio from microphone until user presses Enter.

    Args:
        filename: Output WAV file path
        samplerate: Audio sample rate (16000 Hz recommended for Whisper)

    Returns:
        True if recording succeeded, False otherwise
    """
    try:
        print("🎙️  Recording... Press ENTER to stop.")

        # Start recording in the background
        recording = []
        is_recording = [True]  # Use list to modify in nested function

        def callback(indata, frames, time_info, status):
            if is_recording[0]:
                recording.append(indata.copy())

        # Start the input stream
        stream = sd.InputStream(
            samplerate=samplerate,
            channels=1,
            dtype='int16',
            callback=callback
        )
        stream.start()

        # Wait until user presses Enter
        input()
        is_recording[0] = False
        stream.stop()
        stream.close()

        # Combine and save the audio
        if not recording:
            print("No audio recorded.")
            return False

        audio_data = np.concatenate(recording, axis=0)
        write(filename, samplerate, audio_data)
        return True

    except Exception as e:
        print(f"Error recording audio: {e}")
        return False


def transcribe_audio(filename: str = "input.wav",
                     model_size: str = "base",
                     language: Optional[str] = None) -> Optional[str]:
    """
    Transcribe audio file to text using Whisper.

    Args:
        filename: Path to audio file
        model_size: Whisper model size (tiny, base, small, medium, large)
        language: Language code (en, es, pt, etc.) for better accuracy

    Returns:
        Transcribed text or None if transcription failed
    """
    try:
        if not os.path.exists(filename):
            print(f"Audio file not found: {filename}")
            return None

        print("🧠 Transcribing...")
        model = get_whisper_model(model_size)

        # Transcribe with language hint if provided
        if language:
            result = model.transcribe(filename, language=language)
        else:
            result = model.transcribe(filename)

        return result["text"].strip()

    except Exception as e:
        print(f"Error transcribing audio: {e}")
        return None


def get_voice_input(audio_file: str = "input.wav",
                    model_size: str = "base",
                    cleanup: bool = True,
                    language: Optional[str] = None) -> Optional[str]:
    """
    Complete voice input workflow: record and transcribe.

    Args:
        audio_file: Temporary audio file path
        model_size: Whisper model size
        cleanup: Delete audio file after transcription
        language: Language code (en, es, pt, etc.) for better transcription accuracy

    Returns:
        Transcribed text or None if failed
    """
    # Record audio
    if not record_audio(audio_file):
        return None

    # Transcribe with language hint
    text = transcribe_audio(audio_file, model_size, language)

    # Cleanup
    if cleanup and text and os.path.exists(audio_file):
        try:
            os.remove(audio_file)
        except:
            pass  # Ignore cleanup errors

    return text


# Standalone test mode
if __name__ == "__main__":
    print("Voice Input Test")
    print("================")
    print("Press ENTER to start recording...")
    input()

    text = get_voice_input()

    if text:
        print("\n🗣️  You said:")
        print(f"   \"{text}\"")
    else:
        print("\n❌ Failed to capture voice input.")

