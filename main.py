
import subprocess
import json
import queue
import sounddevice as sd

from vosk import Model, KaldiRecognizer
from core.assistant import process_command

MODEL_PATH = r"F:\Jarvis\model\vosk-model-small-en-us-0.15"
SAMPLE_RATE = 16000

audio_queue = queue.Queue()
is_speaking = False


def speak(text):
    global is_speaking

    is_speaking = True
    print("JARVIS:", text)

    # Remove old microphone audio before speaking
    with audio_queue.mutex:
        audio_queue.queue.clear()

    safe_text = text.replace("'", "''")

    command = (
        "Add-Type -AssemblyName System.Speech; "
        "$voice = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "$voice.Speak('" + safe_text + "'); "
        "$voice.Dispose()"
    )

    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-Command", command],
            check=True
        )
    finally:
        is_speaking = False

        # Discard anything recorded while JARVIS was speaking
        with audio_queue.mutex:
            audio_queue.queue.clear()


def audio_callback(indata, frames, time_info, status):
    if not is_speaking:
        audio_queue.put(bytes(indata))


def start_jarvis():
    print("Loading JARVIS...")
    model = Model(MODEL_PATH)
    recognizer = KaldiRecognizer(model, SAMPLE_RATE)

    speak("hello.")
    speak("JARVIS listening system is online.")
    speak("I am ready for your commands.")

    print("\nJARVIS is listening. Say goodbye to exit.")

    with sd.RawInputStream(
        samplerate=SAMPLE_RATE,
        blocksize=8000,
        dtype="int16",
        channels=1,
        callback=audio_callback
    ):
        while True:
            data = audio_queue.get()

            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                spoken_text = result.get("text", "")

                if spoken_text:
                    print("YOU:", spoken_text)

                    response = process_command(spoken_text)
                    speak(response)

                    if "goodbye" in spoken_text or "shut down" in spoken_text:
                        break


if __name__ == "__main__":
    try:
        start_jarvis()
    except KeyboardInterrupt:
        print("\nJARVIS stopped.")
