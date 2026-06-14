import { useEffect, useRef, useState } from "react";
import "../Styles/Chatbot.css";

type Message = {
  id: string;
  role: "user" | "assistant";
  content: string;
  loading?: boolean;
};

type ChatResponse = {
  response: string;
};

const STORAGE_KEY = import.meta.env.VITE_STORAGE_KEY;
const API_URL = `${import.meta.env.VITE_API_URL}/chat`;


const MAX_CONTEXT_MESSAGES = Number(import.meta.env.VITE_MAX_CONTEXT_MESSAGES);
const MAX_STORED_MESSAGES = Number(import.meta.env.VITE_MAX_STORED_MESSAGES);

export default function Chatbot() {
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  // Load saved chat
const [messages, setMessages] = useState<Message[]>(() => {
  const saved = localStorage.getItem(STORAGE_KEY);
  if (!saved) return [];

  try {
    return JSON.parse(saved);
  } catch {
    localStorage.removeItem(STORAGE_KEY);
    return [];
  }
});



  // Save chat
  useEffect(() => {
    const cleanedMessages = messages
      .filter((m) => !m.loading)
      .slice(-MAX_STORED_MESSAGES);

    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify(cleanedMessages)
    );
  }, [messages]);

  // Auto scroll
  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages]);

  const autoResize = () => {
    const el = textareaRef.current;

    if (!el) return;

    el.style.height = "auto";
    el.style.height =
      Math.min(el.scrollHeight, 160) + "px";
  };

  const sendMessage = async (
    customMessage?: string
  ) => {
    const messageText =
      customMessage ?? input.trim();

    if (!messageText || isLoading) return;

    const userMessage: Message = {
      id: crypto.randomUUID(),
      role: "user",
      content: messageText,
    };

    const loadingId = crypto.randomUUID();

    const loadingMessage: Message = {
      id: loadingId,
      role: "assistant",
      content: "",
      loading: true,
    };

    setMessages((prev) => [
      ...prev,
      userMessage,
      loadingMessage,
    ]);

    setInput("");
    setIsLoading(true);

    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
    }

    try {
      const contextMessages = [
        ...messages,
        userMessage,
      ]
        .filter((m) => !m.loading)
        .slice(-MAX_CONTEXT_MESSAGES)
        .map(({ role, content }) => ({
          role,
          content,
        }));

      const response = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          messages: contextMessages,
        }),
      });

      if (!response.ok) {
        throw new Error(
          `Request failed: ${response.status}`
        );
      }

      const data: ChatResponse =
        await response.json();

      setMessages((prev) => [
        ...prev.filter(
          (m) => m.id !== loadingId
        ),
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: data.response,
        },
      ]);
    } catch (error) {
      console.error(error);

      setMessages((prev) => [
        ...prev.filter(
          (m) => m.id !== loadingId
        ),
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content:
            "Unable to connect to the backend.",
        },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const clearChat = () => {
    localStorage.removeItem(STORAGE_KEY);
    setMessages([]);
  };

  const handleKeyDown = (
    e: React.KeyboardEvent<HTMLTextAreaElement>
  ) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const initial_questions = ['How do ground reaction forces affect running performance and injury risk?',
    'What joint kinematics are associated with efficient vertical jumping?',
    'How does fatigue alter lower-limb biomechanics during cutting maneuvers?'
  ]
  return (
    <div className="chat-root">
      <header className="chat-header">
        <div className="chat-header-inner">
          <div className="chat-avatar-title" >
            <div className="chat-avatar">✦</div>

            <div className="chat-title-subtitle">
              <div className="chat-title">
                KineX
              </div>

              <div className="chat-subtitle">
                Evidence-Informed AI
              </div>
            </div>
          </div>
          <button
            onClick={clearChat}
            className="clear-btn"
          >
            Clear Chat
          </button>
        </div>
      </header>

      <main className="chat-main">
        {messages.length === 0 && (
          <div className="empty-state">
            <div className="empty-icon">
              ✦
            </div>

            <div className="empty-title">
              How can I help today?
            </div>
            <div className="initial-question">
              {initial_questions.map((value,index)=>
                <button key={index} className="question-btn" onClick={()=>sendMessage(value)}>
                  {value}
                </button>
             )}
            </div>
          </div>
        )}

        {messages.map((message) => (
          <div
            key={message.id}
            className={`message-row ${message.role}`}
          >
            {message.role ===
              "assistant" && (
              <div className="bot-avatar">
                ✦
              </div>
            )}

            <div
              className={`message ${
                message.role === "user"
                  ? "user-message"
                  : "assistant-message"
              }`}
            >
              {message.loading ? (
                <div className="loading-dots">
                  <span className="dot" />
                  <span className="dot" />
                  <span className="dot" />
                </div>
              ) : (
                message.content
              )}
            </div>
          </div>
        ))}

        <div ref={bottomRef} />
      </main>

      <footer className="chat-footer">
        <div className="chat-input-row">
          <textarea
            ref={textareaRef}
            rows={1}
            value={input}
            className="chat-textarea"
            placeholder="Ask anything..."
            onChange={(e) => {
              setInput(e.target.value);
              autoResize();
            }}
            onKeyDown={handleKeyDown}
          />

          <button
            className="send-btn"
            disabled={
              !input.trim() || isLoading
            }
            onClick={()=> {sendMessage()}}
          >
            →
          </button>
        </div>

        <div className="chat-hint">
          Enter to send • Shift+Enter for newline
        </div>

        <div
          style={{
            display: "flex",
            justifyContent: "center",
            marginTop: "10px",
          }}
        >
          
        </div>
      </footer>
    </div>
  );
}