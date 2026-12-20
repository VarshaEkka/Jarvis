
import json
import queue
import sounddevice as sd
from vosk import Model, KaldiRecognizer

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = r"F:\Jarvis\model\vosk-model-small-en-us-0.15"
SAMPLE_RATE = 16000

audio_queue = queue.Queue()

def audio_callback(indata, frames, time_info, status):
    if status:
        print(status)
    audio_queue.put(bytes(indata))

print("Loading JARVIS listening system...")
model = Model(MODEL_PATH)
recognizer = KaldiRecognizer(model, SAMPLE_RATE)

print("JARVIS microphone is ready.")
print("Speak something. Press Ctrl+C to stop.")

try:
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

except KeyboardInterrupt:
    print("\nJARVIS listening test stopped.")
