
import { useState, useEffect } from "react";
import Header from "./Components/Header";
import AICore from "./Components/AICore";
import ChatWindow from "./Components/ChatWindow";
import "./App.css";

function App() {
  const [messages, setMessages] = useState([
    {
      id: 1,
      sender: "JARVIS",
      text: "Hi. All interface systems are ready."
    }
  ]);

  const [listening, setListening] = useState(true);
  const [thinking, setThinking] = useState(false);

  // Receive conversations and status updates from Python.
  useEffect(() => {
    let active = true;
    let polling = false;

    async function getVoiceEvents() {
      if (polling) return;
      polling = true;

      try {
        const response = await fetch("/api/voice/events");

        if (!response.ok) {
          throw new Error("Voice events endpoint returned " + response.status);
        }

        const data = await response.json();

        if (!active) return;

        for (const event of data.events || []) {
          if (event.type === "user" || event.type === "response") {
            setMessages(previous => [
              ...previous,
              {
                id: Date.now() + Math.random(),
                sender: event.type === "user" ? "YOU" : "JARVIS",
                text: event.text,
                timestamp: Date.now()
              }
            ]);
          }

          if (event.type === "status") {
            setListening(event.text !== "OFFLINE");
          }

          if (event.type === "error") {
            setListening(false);
            console.error("JARVIS VOICE ERROR:", event.text);
          }
        }
      } catch (error) {
        if (active) {
          console.error("Could not receive JARVIS voice events:", error);
        }
      } finally {
        polling = false;
      }
    }

    getVoiceEvents();

    const interval = setInterval(getVoiceEvents, 300);

    return () => {
      active = false;
      clearInterval(interval);
    };
  }, []);

  // Send typed messages to Python.
  async function handleSend(command) {
    const text = command.trim();

    if (!text || thinking) return;

    setMessages(previous => [
      ...previous,
      {
        id: Date.now() + Math.random(),
        sender: "YOU",
        text,
        timestamp: Date.now()
      }
    ]);

    setThinking(true);

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ command: text })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Backend request failed.");
      }

      setMessages(previous => [
        ...previous,
        {
          id: Date.now() + Math.random(),
          sender: "JARVIS",
          text: data.response,
          timestamp: Date.now()
        }
      ]);
    } catch (error) {
      console.error("CHAT ERROR:", error);

      setMessages(previous => [
        ...previous,
        {
          id: Date.now() + Math.random(),
          sender: "JARVIS",
          text: "I am unable to reach my Python systems.",
          timestamp: Date.now()
        }
      ]);
    } finally {
      setThinking(false);
    }
  }

  return (
    <div className="app-shell">
      <Header />

      <main className="main-layout">
        <section className="hero-panel">
          <div className="hero-topline">
            <span>STARK INDUSTRIES</span>
            <span>PERSONAL AI SYSTEM / 001</span>
          </div>

          <AICore />

          <div className="hero-bottomline">
            <span>
              NEURAL NETWORK: {thinking ? "PROCESSING" : "ONLINE"}
            </span>
            <span>
              VOICE: {listening ? "ACTIVE" : "OFFLINE"}
            </span>
          </div>
        </section>

        <div className="right-column">

          <ChatWindow
            messages={messages}
            onSend={handleSend}
            listening={listening}
          />

          {thinking && (
            <div className="thinking-indicator">
              JARVIS is processing your request...
            </div>
          )}
        </div>
      </main>

      <footer className="app-footer">
        <span>J.A.R.V.I.S. CORE</span>
        <span>PERSONAL ASSISTANT INTERFACE</span>
        <span>DESKTOP BUILD 01.0</span>
      </footer>
    </div>
  );
}

export default App;
