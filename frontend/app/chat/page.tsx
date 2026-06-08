"use client";

import { useEffect, useRef, useState } from "react";
import axios from "axios";
import ReactMarkdown from "react-markdown";
import { Send, Plus, Trash2, Paperclip, FileText } from "lucide-react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  filename?: string;
}

interface Session {
  id?: string;
  session_id?: string;
  title: string;
  created_at: string;
}

export default function ChatPage() {
  const [sessions, setSessions] = useState<Session[]>([]);
  const [activeSession, setActiveSession] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    fetchSessions();
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const fetchSessions = async () => {
    try {
      const res = await axios.get(`${API}/chat/sessions`);
      setSessions(res.data);
    } catch (e) {
      console.error(e);
    }
  };


  const getSessionId = (session: Session) =>
    session.id || session.session_id || "";

  const createSession = async () => {
    try {
      const res = await axios.post(`${API}/chat/sessions`, {
        title: "New Chat",
      });
      const newSession = res.data;
      setSessions((prev) => [newSession, ...prev]);
      setActiveSession(newSession.session_id || newSession.id);
      setMessages([]);
    } catch (e) {
      console.error(e);
    }
  };

  const loadSession = async (sessionId: string) => {
    try {
      const res = await axios.get(`${API}/chat/sessions/${sessionId}`);
      setActiveSession(sessionId);
      setMessages(res.data.messages || []);
    } catch (e) {
      console.error(e);
    }
  };

  const deleteSession = async (sessionId: string) => {
    try {
      await axios.delete(`${API}/chat/sessions/${sessionId}`);
      setSessions((prev) =>
        prev.filter((s) => getSessionId(s) !== sessionId)
      );
      if (activeSession === sessionId) {
        setActiveSession(null);
        setMessages([]);
      }
    } catch (e) {
      console.error(e);
    }
  };

  const sendMessage = async () => {
    if (!input.trim() || !activeSession || loading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: "user",
      content: input,
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setLoading(true);

    try {
      const res = await axios.post(
        `${API}/chat/sessions/${activeSession}/message`,
        {
          session_id: activeSession,
          message: input,
        }
      );

      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: res.data.response,
      };

      setMessages((prev) => [...prev, aiMessage]);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const uploadDocument = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    const formData = new FormData();
    formData.append("file", file);

    try {
      await axios.post(`${API}/documents/upload`, formData);
      setMessages((prev) => [
        ...prev,
        { id: Date.now().toString(), role: "user", content: "", filename: file.name },
      ]);
    } catch (e) {
      console.error(e);
    } finally {
      setUploading(false);
      if (fileRef.current) fileRef.current.value = "";
    }
  };

  return (
    <div className="flex h-screen bg-gray-950 text-white">
      {/* sidebar */}
      <div className="w-64 bg-gray-900 flex flex-col border-r border-gray-800">
        <div className="p-4 border-b border-gray-800">
          <h1 className="text-lg font-semibold">Learning RAG</h1>
        </div>

        <div className="p-3">
          <button
            onClick={createSession}
            className="w-full flex items-center gap-2 px-3 py-2 bg-blue-600 hover:bg-blue-700 rounded-lg text-sm font-medium transition-colors"
          >
            <Plus size={16} />
            New Chat
          </button>
        </div>

        {/* sessions */}
        <div className="flex-1 overflow-y-auto px-3 space-y-1">
          {sessions.map((session) => {
            const sid = getSessionId(session);
            return (
              <div
                key={sid}
                className={`flex items-center justify-between px-3 py-2 rounded-lg cursor-pointer group text-sm ${
                  activeSession === sid ? "bg-gray-700" : "hover:bg-gray-800"
                }`}
                onClick={() => loadSession(sid)}
              >
                <span className="truncate">{session.title}</span>
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    deleteSession(sid);
                  }}
                  className="opacity-0 group-hover:opacity-100 text-gray-400 hover:text-red-400"
                >
                  <Trash2 size={14} />
                </button>
              </div>
            );
          })}
        </div>

      </div>

      {/* main area */}
      <div className="flex-1 flex flex-col">
        {activeSession ? (
          <>
            <div className="flex-1 overflow-y-auto p-6 space-y-4">
              {messages.length === 0 && (
                <div className="flex items-center justify-center h-full text-gray-500">
                  <p>Send a message to start chatting</p>
                </div>
              )}

              {messages.map((msg) => (
                <div
                  key={msg.id}
                  className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
                >
                  {msg.filename ? (
                    <div className="flex items-center gap-2 px-4 py-3 bg-gray-800 border border-gray-700 rounded-2xl text-sm text-gray-200">
                      <FileText size={16} className="text-blue-400 shrink-0" />
                      <span>{msg.filename}</span>
                      <span className="text-green-500 text-xs">✓ uploaded</span>
                    </div>
                  ) : (
                    <div
                      className={`max-w-2xl px-4 py-3 rounded-2xl text-sm ${
                        msg.role === "user" ? "bg-blue-600 text-white" : "bg-gray-800 text-gray-100"
                      }`}
                    >
                      {msg.role === "assistant" ? (
                        <ReactMarkdown>{msg.content}</ReactMarkdown>
                      ) : (
                        msg.content
                      )}
                    </div>
                  )}
                </div>
              ))}

              {loading && (
                <div className="flex justify-start">
                  <div className="bg-gray-800 px-4 py-3 rounded-2xl text-sm text-gray-400">
                    Thinking...
                  </div>
                </div>
              )}

              <div ref={bottomRef} />
            </div>

            {/* input */}
            <div className="p-4 border-t border-gray-800">
              <div className="flex gap-3">
                <button
                  onClick={() => fileRef.current?.click()}
                  disabled={uploading}
                  className="px-3 py-3 text-gray-400 hover:text-white disabled:opacity-50 bg-gray-800 border border-gray-700 rounded-xl transition-colors"
                  title={uploading ? "Uploading..." : "Upload PDF"}
                >
                  <Paperclip size={18} />
                </button>
                <input
                  ref={fileRef}
                  type="file"
                  accept=".pdf"
                  className="hidden"
                  onChange={uploadDocument}
                />
                <input
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && sendMessage()}
                  placeholder="Ask anything..."
                  className="flex-1 bg-gray-800 border border-gray-700 rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-blue-500"
                />
                <button
                  onClick={sendMessage}
                  disabled={loading || !input.trim()}
                  className="px-4 py-3 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 rounded-xl transition-colors"
                >
                  <Send size={18} />
                </button>
              </div>
            </div>
          </>
        ) : (
          <div className="flex-1 flex items-center justify-center text-gray-500">
            <div className="text-center">
              <h2 className="text-xl font-medium mb-2">Learning RAG</h2>
              <p className="text-sm">Create a new chat to get started</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}