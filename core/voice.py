
import json
import queue
import subprocess
import threading

import sounddevice as sd
from vosk import Model, KaldiRecognizer

from core.assistant import process_command

MODEL_PATH = r"F:\Jarvis\model\vosk-model-small-en-us-0.15"
SAMPLE_RATE = 16000


class VoiceEngine:
    def __init__(self):
        self.audio_queue = queue.Queue()
        self.events = queue.Queue()
        self.running = False
        self.speaking = False
        self.thread = None
        self.model = None

    def start(self):
        if self.running:
            return

        self.running = True
        self.thread = threading.Thread(
            target=self._listen,
            daemon=True
        )
        self.thread.start()

    def stop(self):
        self.running = False

    def get_events(self):
        events = []

        while not self.events.empty():
            events.append(self.events.get())

        return events

    def speak(self, text):
        self.speaking = True

        self.events.put({
            "type": "response",
            "text": text
        })

        safe_text = text.replace("'", "''")

        command = (
            "Add-Type -AssemblyName System.Speech; "
            "$voice = New-Object "
            "System.Speech.Synthesis.SpeechSynthesizer; "
            "$voice.Speak('" + safe_text + "'); "
            "$voice.Dispose()"
        )

        try:
            subprocess.run(
                ["powershell", "-NoProfile", "-Command", command],
                check=True
            )
        finally:
            self.speaking = False

            with self.audio_queue.mutex:
                self.audio_queue.queue.clear()

    def audio_callback(self, indata, frames, time_info, status):
        if self.running and not self.speaking:
            self.audio_queue.put(bytes(indata))

    def _listen(self):
        try:
            print("Loading Vosk model...")
            self.model = Model(MODEL_PATH)

            recognizer = KaldiRecognizer(
                self.model,
                SAMPLE_RATE
            )

            self.speak(
                "Voice recognition is online. "
                "Say Hello Jarvis to wake me."
            )

            waiting_for_command = False

            with sd.RawInputStream(
                samplerate=SAMPLE_RATE,
                blocksize=8000,
                dtype="int16",
                channels=1,
                callback=self.audio_callback
            ):
                print("JARVIS is waiting for the wake word.")

                while self.running:
                    try:
                        data = self.audio_queue.get(timeout=0.5)
                    except queue.Empty:
                        continue

                    if not recognizer.AcceptWaveform(data):
                        continue

                    result = json.loads(recognizer.Result())
                    spoken_text = result.get("text", "").strip().lower()

                    if not spoken_text:
                        continue

                    print("HEARD:", spoken_text)

                    if not waiting_for_command:
                        if "hello jarvis" in spoken_text:
                            waiting_for_command = True
                            recognizer.Reset()

                            self.events.put({
                                "type": "status",
                                "text": "AWAKE"
                            })

                            self.speak("At your service. Go ahead.")

                        continue

                    self.events.put({
                        "type": "user",
                        "text": spoken_text
                    })

                    # Voice control commands
                    if any(phrase in spoken_text for phrase in [
                        "go to sleep",
                        "sleep jarvis",
                        "stand by"
                    ]):
                        self.speak("Going into standby mode.")

                        recognizer.Reset()
                        waiting_for_command = False

                        self.events.put({
                            "type": "status",
                            "text": "STANDBY"
                        })

                        print("Waiting for Hello Jarvis...")
                        continue

                    if any(phrase in spoken_text for phrase in [
                        "stop listening",
                        "turn off listening",
                        "stop voice recognition"
                    ]):
                        self.speak("Voice recognition shutting down.")

                        self.running = False

                        self.events.put({
                            "type": "status",
                            "text": "OFFLINE"
                        })

                        break

                    response = process_command(spoken_text)
                    self.speak(response)

                    recognizer.Reset()
                    waiting_for_command = True

                    self.events.put({
                        "type": "status",
                        "text": "AWAKE"
                    })

                    print("JARVIS remains awake and listening...")

        except Exception as error:
            print("VOICE ERROR:", error)

            self.events.put({
                "type": "error",
                "text": str(error)
            })

        finally:
            self.running = False
