
import threading
import time

import webview

from server import app
from core.voice import VoiceEngine

voice = VoiceEngine()

app.config["voice_engine"] = voice


def start_backend():
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )


if __name__ == "__main__":
    print("Starting JARVIS desktop systems...")

    # Start Python backend
    backend_thread = threading.Thread(
        target=start_backend,
        daemon=True
    )
    backend_thread.start()

    # Start always-listening voice engine
    voice.start()

    # Wait for backend startup
    time.sleep(2)

    # Open desktop window
    webview.create_window(
        "J.A.R.V.I.S. | Personal AI",
        "http://127.0.0.1:5000",
        width=1400,
        height=850,
        min_size=(1000, 650),
        background_color="#050b16"
    )

    webview.start()
