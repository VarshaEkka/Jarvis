
import { useState, useEffect, useRef } from "react";

function ChatWindow({ messages, onSend, listening }) {
  const [input, setInput] = useState("");
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
      block: "end"
    });
  }, [messages]);

  function handleSubmit(e) {
    e.preventDefault();

    if (!input.trim()) return;

    onSend(input.trim());
    setInput("");
  }

  function getTime(message) {
    if (!message.timestamp) {
      return new Date().toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit"
      });
    }

    return new Date(message.timestamp).toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit"
    });
  }

  return (
    <section className="chat-panel">
      <div className="chat-header">
        <div>
          <span className="eyebrow">INTERFACE 01</span>
          <h2>Command Console</h2>
        </div>
        <span className="live-tag">SECURE</span>
      </div>

      <div className="chat-messages">
        {messages.map((message) => (
          <div
            className={`message ${
              message.sender === "YOU" ? "user-message" : ""
            }`}
            key={message.id}
          >
            <div className="message-top">
              <span>
                {message.sender === "YOU" ? "◉ YOU" : "✧ JARVIS"}
              </span>

              <span className="message-time">
                {getTime(message)}
              </span>
            </div>

            <p>{message.text}</p>
          </div>
        ))}

        <div ref={messagesEndRef} />
      </div>

      <form className="chat-form" onSubmit={handleSubmit}>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Enter your command..."
          aria-label="Enter your command"
        />

        <button type="submit" className="send-button">
          SEND ↗
        </button>
      </form>

      <div className="chat-footer">
        <span>◆ ENCRYPTED INTERFACE</span>
        <span>
          {listening
            ? "VOICE SYSTEM ACTIVE"
            : "VOICE SYSTEM OFFLINE"}
        </span>
      </div>
    </section>
  );
}

export default ChatWindow;
