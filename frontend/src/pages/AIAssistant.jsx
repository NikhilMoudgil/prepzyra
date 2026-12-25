import { useEffect, useState } from "react";
import {
  MessageCircle,
  BookOpen,
  Brain,
  Send,
  Sparkles,
  User,
  ChevronDown,
} from "lucide-react";

import SideBar from "../components/SideBar";
import { getToken } from "../lib/auth";
import "./AIAssistant.css";

const API_URL = (import.meta.env.VITE_API_URL || "http://localhost:8000").replace(/\/$/, "");

function AIAssistant() {
  const [subjects, setSubjects] = useState([]);
  const [selectedSubject, setSelectedSubject] = useState(null);
  const [answerType, setAnswerType] = useState("Detailed Explanation");
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [showSubjects, setShowSubjects] = useState(false);
  const [loading, setLoading] = useState(false);

  const suggestions = [
    "Explain the concept of Stack and Queue.",
    "What is the difference between BFS and DFS?",
    "Explain Binary Search Tree with an example.",
    "Give me important 10-mark questions.",
  ];

  useEffect(() => {
    const token = getToken();
    if (!token) return;

    fetch(`${API_URL}/api/v1/subjects`, {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data?.items?.length) {
          setSubjects(data.items);
          setSelectedSubject(data.items[0]);
        }
      })
      .catch(() => {});
  }, []);

  const sendMessage = async (text) => {
    const message = text.trim();
    if (!message || loading) return;

    setMessages((previous) => [...previous, { role: "user", text: message }]);
    setQuestion("");

    const token = getToken();
    if (!token) {
      setMessages((previous) => [
        ...previous,
        { role: "assistant", text: "Please log in first to ask questions from your study materials." },
      ]);
      return;
    }

    if (!selectedSubject) {
      setMessages((previous) => [
        ...previous,
        { role: "assistant", text: "Please create a subject and upload study materials before asking questions." },
      ]);
      return;
    }

    const answerFormat =
      answerType === "2-Mark Answer" || answerType === "Simple Explanation"
        ? "brief"
        : "detailed";

    setLoading(true);
    try {
      const response = await fetch(`${API_URL}/api/v1/questions`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          subject_id: selectedSubject.id,
          question: message,
          answer_format: answerFormat,
        }),
      });

      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        const errMsg =
          data?.detail?.message ||
          data?.error?.message ||
          "Unable to generate an answer right now.";
        setMessages((previous) => [...previous, { role: "assistant", text: errMsg }]);
        return;
      }

      if (data.status === "not_found") {
        setMessages((previous) => [
          ...previous,
          { role: "assistant", text: "Your uploaded materials don't cover this question yet." },
        ]);
        return;
      }

      setMessages((previous) => [
        ...previous,
        { role: "assistant", text: data.answer || "", citations: data.citations || [] },
      ]);
    } catch {
      setMessages((previous) => [
        ...previous,
        { role: "assistant", text: "Could not reach the backend server. Make sure FastAPI is running on port 8000." },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const subjectLabel = selectedSubject ? selectedSubject.name : "No Subjects Yet";

  return (
    <div className="ai-layout">
      <aside className="">
        <SideBar />
      </aside>

      <main className="ai-main">
        <header className="ai-header">
          <div>
            <h2>AI Study Assistant</h2>
            <p>Learn smarter with your personal AI tutor.</p>
          </div>

          <div className="ai-header-right">
            <span className="ai-status">
              <span></span> AI Assistant
            </span>
          </div>
        </header>

        <div className="ai-chat-content">
          <div className="ai-subject-selector">
            <span>Current Subject</span>

            <button onClick={() => setShowSubjects(!showSubjects)}>
              <BookOpen size={17} />
              {subjectLabel}
              <ChevronDown size={17} />
            </button>

            {showSubjects && subjects.length > 0 && (
              <div className="ai-subject-dropdown">
                {subjects.map((item) => (
                  <button
                    key={item.id}
                    onClick={() => {
                      setSelectedSubject(item);
                      setShowSubjects(false);
                    }}
                  >
                    {item.name}
                  </button>
                ))}
              </div>
            )}
          </div>

          {messages.length === 0 ? (
            <div className="ai-welcome">
              <div className="ai-welcome-icon">
                <Brain size={34} />
                <Sparkles size={17} />
              </div>

              <h1>What would you like to learn today?</h1>

              <p>
                Ask questions about your subjects and get clear,
                source-grounded explanations.
              </p>

              <div className="suggestion-heading">
                <Sparkles size={16} /> Suggested Questions
              </div>

              <div className="suggestion-grid">
                {suggestions.map((item, index) => (
                  <button key={index} onClick={() => sendMessage(item)}>
                    <span>{item}</span>
                    <MessageCircle size={17} />
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="ai-messages">
              {messages.map((message, index) => (
                <div className={`ai-message ${message.role}`} key={index}>
                  <div className="message-avatar">
                    {message.role === "user" ? <User size={18} /> : <Brain size={18} />}
                  </div>

                  <div className="message-body">
                    <strong>{message.role === "user" ? "You" : "Prepzyra AI"}</strong>
                    <p style={{ whiteSpace: "pre-wrap" }}>{message.text}</p>
                    {message.citations && message.citations.length > 0 && (
                      <div className="message-citations">
                        <small>
                          Sources:{" "}
                          {message.citations
                            .map((c) =>
                              c.page_start
                                ? `${c.document_name} (p.${c.page_start})`
                                : `${c.document_name} (L${c.line_start}-${c.line_end})`
                            )
                            .join(", ")}
                        </small>
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="ai-input-section">
          <div className="answer-type">
            <label htmlFor="answerType">Answer Format</label>

            <select
              id="answerType"
              value={answerType}
              onChange={(e) => setAnswerType(e.target.value)}
            >
              <option>Detailed Explanation</option>
              <option>2-Mark Answer</option>
              <option>5-Mark Answer</option>
              <option>10-Mark Answer</option>
              <option>Simple Explanation</option>
            </select>
          </div>

          <div className="ai-input-box">
            <textarea
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder={`Ask anything about ${subjectLabel}...`}
              rows={2}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  sendMessage(question);
                }
              }}
            />

            <button
              className="send-message-btn"
              onClick={() => sendMessage(question)}
              disabled={!question.trim() || loading}
              aria-label="Send message"
            >
              <Send size={19} />
            </button>
          </div>

          <p className="ai-disclaimer">
            <Sparkles size={13} />
            Answers are grounded in your uploaded study materials with source citations.
          </p>
        </div>
      </main>
    </div>
  );
}

export default AIAssistant;
