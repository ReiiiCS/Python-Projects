from pathlib import Path

try:
    import speech_recognition as sr
except ImportError as error:
    raise SystemExit(
        "Missing dependency: install it with "
        "`python3 -m pip install -r requirements.txt`"
    ) from error


OUTPUT_DIRECTORY = Path(__file__).resolve().parent


def record(duration: float = 5.0) -> sr.AudioData:
    recognizer = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            print("Adjusting for ambient noise...")
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            print("Listening...")
            return recognizer.listen(source, timeout=duration, phrase_time_limit=duration)
    except sr.WaitTimeoutError:
        raise SystemExit("No audio was detected before the recording timed out.")
    except OSError as error:
        raise SystemExit(f"Could not open the microphone: {error}") from error


def save_recordings(audio: sr.AudioData) -> None:
    recordings = {
        "microphone-results.raw": audio.get_raw_data(),
        "microphone-results.wav": audio.get_wav_data(),
        "microphone-results.aiff": audio.get_aiff_data(),
        "microphone-results.flac": audio.get_flac_data(),
    }

    for filename, data in recordings.items():
        (OUTPUT_DIRECTORY / filename).write_bytes(data)
        print(f"Saved {OUTPUT_DIRECTORY / filename}")


if __name__ == "__main__":
    save_recordings(record())