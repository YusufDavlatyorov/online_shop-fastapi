"use client";

import { useEffect, useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import toast from "react-hot-toast";
import {
  Bot,
  MessageCircle,
  MessageSquare,
  Send,
  Sparkles,
  Trash2,
  Users,
} from "lucide-react";
import { aiChatApi, chatApi } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";
import { formatDate, getErrorMessage } from "@/lib/format";
import type { ChatConversation } from "@/lib/types";

type Tab = "conversations" | "ai";

export default function ChatPage() {
  const { isAuthenticated, user } = useAuth();
  const [tab, setTab] = useState<Tab>("ai");
  const [activeConvId, setActiveConvId] = useState<number | null>(null);

  if (!isAuthenticated) {
    return (
      <div className="app-page">
        <section className="shop-state">
          <MessageCircle size={38} />
          <h2>Log in to use chat</h2>
          <p>Chat with sellers or ask our AI assistant.</p>
        </section>
      </div>
    );
  }

  return (
    <div className="app-page app-shell">
      <section className="app-panel">
        <div className="app-heading">
          <div>
            <h1>Chat</h1>
            <p>Talk to sellers or ask our AI shopping assistant.</p>
          </div>
        </div>
        <div className="chat-tabs">
          <button
            className={`chat-tab ${tab === "ai" ? "active" : ""}`}
            onClick={() => setTab("ai")}
            type="button"
          >
            <Sparkles size={16} />
            AI Assistant
          </button>
          <button
            className={`chat-tab ${tab === "conversations" ? "active" : ""}`}
            onClick={() => { setTab("conversations"); setActiveConvId(null); }}
            type="button"
          >
            <Users size={16} />
            Conversations
          </button>
        </div>
      </section>

      {tab === "ai" && <AIChat />}
      {tab === "conversations" && (
        activeConvId
          ? <ConversationDetail convId={activeConvId} userId={user!.id} onBack={() => setActiveConvId(null)} />
          : <ConversationList onSelect={setActiveConvId} userId={user!.id} />
      )}
    </div>
  );
}

/* ─── AI Chat ─────────────────────────────────────────────── */

function AIChat() {
  const queryClient = useQueryClient();
  const [message, setMessage] = useState("");
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const historyQuery = useQuery({
    queryKey: ["ai-chat-history"],
    queryFn: aiChatApi.history,
  });

  const sendMutation = useMutation({
    mutationFn: (msg: string) => aiChatApi.send(msg),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["ai-chat-history"] });
      setMessage("");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  const clearMutation = useMutation({
    mutationFn: aiChatApi.clearHistory,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["ai-chat-history"] });
      toast.success("Chat history cleared");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  const history = historyQuery.data ?? [];

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [history.length]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim() || sendMutation.isPending) return;
    sendMutation.mutate(message.trim());
  };

  return (
    <>
      <section className="chat-window">
        <div className="chat-window-header">
          <div className="chat-window-title">
            <Bot size={20} />
            <div>
              <strong>AI Shopping Assistant</strong>
              <span>Powered by local catalog search</span>
            </div>
          </div>
          {history.length > 0 && (
            <button
              className="app-button danger"
              style={{ minHeight: 34, fontSize: 13 }}
              onClick={() => clearMutation.mutate()}
              disabled={clearMutation.isPending}
              type="button"
            >
              <Trash2 size={14} />
              Clear
            </button>
          )}
        </div>

        <div className="chat-messages">
          {history.length === 0 && (
            <div className="chat-empty">
              <Sparkles size={32} />
              <h3>Ask me anything about shopping!</h3>
              <p>I can help you find products, compare prices, and answer questions about the marketplace.</p>
            </div>
          )}
          {history.map((msg) => (
            <div
              key={msg.id}
              className={`chat-bubble ${msg.role === "user" ? "chat-bubble-user" : "chat-bubble-assistant"}`}
            >
              <div className="chat-bubble-icon">
                {msg.role === "user" ? <MessageSquare size={14} /> : <Bot size={14} />}
              </div>
              <div className="chat-bubble-body">
                <p>{msg.content}</p>
                <time>{formatDate(msg.created_at)}</time>
              </div>
            </div>
          ))}
          {sendMutation.isPending && (
            <div className="chat-bubble chat-bubble-assistant">
              <div className="chat-bubble-icon"><Bot size={14} /></div>
              <div className="chat-bubble-body">
                <div className="chat-typing">
                  <span /><span /><span />
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <form className="chat-input-bar" onSubmit={handleSubmit}>
          <input
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="Ask about products, orders, shipping..."
            disabled={sendMutation.isPending}
          />
          <button
            type="submit"
            className="app-button"
            disabled={!message.trim() || sendMutation.isPending}
          >
            <Send size={16} />
          </button>
        </form>
      </section>
    </>
  );
}

/* ─── Conversation List ───────────────────────────────────── */

function ConversationList({ onSelect, userId }: { onSelect: (id: number) => void; userId: number }) {
  const conversationsQuery = useQuery({
    queryKey: ["chat-conversations"],
    queryFn: chatApi.listConversations,
  });

  const conversations = conversationsQuery.data ?? [];

  return (
    <section className="app-list">
      {conversations.map((conv) => {
        const otherPerson = conv.buyer_id === userId ? conv.seller : conv.buyer;
        const lastMsg = conv.messages.length > 0 ? conv.messages[conv.messages.length - 1] : null;
        const unread = conv.messages.filter((m) => m.sender_id !== userId && !m.is_read).length;

        return (
          <button
            key={conv.id}
            className="chat-conv-item"
            onClick={() => onSelect(conv.id)}
            type="button"
          >
            <div className="chat-conv-avatar">
              <Users size={18} />
            </div>
            <div className="chat-conv-info">
              <div className="chat-conv-top">
                <strong>{otherPerson.full_name}</strong>
                {lastMsg && <time>{formatDate(lastMsg.created_at)}</time>}
              </div>
              <p>{lastMsg?.content || "No messages yet"}</p>
            </div>
            {unread > 0 && <span className="chat-conv-badge">{unread}</span>}
          </button>
        );
      })}
      {!conversationsQuery.isLoading && conversations.length === 0 && (
        <section className="shop-state compact">
          <MessageCircle size={38} />
          <h2>No conversations</h2>
          <p>Start a conversation from a product page to chat with a seller.</p>
        </section>
      )}
    </section>
  );
}

/* ─── Conversation Detail ─────────────────────────────────── */

function ConversationDetail({ convId, userId, onBack }: { convId: number; userId: number; onBack: () => void }) {
  const queryClient = useQueryClient();
  const [message, setMessage] = useState("");
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const convQuery = useQuery({
    queryKey: ["chat-conversation", convId],
    queryFn: () => chatApi.getConversation(convId),
    refetchInterval: 5000,
  });

  const sendMutation = useMutation({
    mutationFn: (content: string) => chatApi.sendMessage(convId, content),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["chat-conversation", convId] });
      queryClient.invalidateQueries({ queryKey: ["chat-conversations"] });
      setMessage("");
    },
    onError: (error) => toast.error(getErrorMessage(error)),
  });

  const conv = convQuery.data;
  const messages = conv?.messages ?? [];

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages.length]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim() || sendMutation.isPending) return;
    sendMutation.mutate(message.trim());
  };

  const otherPerson = conv
    ? (conv.buyer_id === userId ? conv.seller : conv.buyer)
    : null;

  return (
    <section className="chat-window">
      <div className="chat-window-header">
        <div className="chat-window-title">
          <button className="chat-back-btn" onClick={onBack} type="button">←</button>
          <Users size={20} />
          <div>
            <strong>{otherPerson?.full_name ?? "Loading..."}</strong>
            <span>Conversation #{convId}</span>
          </div>
        </div>
      </div>

      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="chat-empty">
            <MessageCircle size={32} />
            <h3>Start the conversation</h3>
            <p>Send a message to begin chatting.</p>
          </div>
        )}
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`chat-bubble ${msg.sender_id === userId ? "chat-bubble-user" : "chat-bubble-assistant"}`}
          >
            <div className="chat-bubble-icon">
              <MessageSquare size={14} />
            </div>
            <div className="chat-bubble-body">
              <strong className="chat-sender-name">{msg.sender.full_name}</strong>
              <p>{msg.content}</p>
              <time>{formatDate(msg.created_at)}</time>
            </div>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      <form className="chat-input-bar" onSubmit={handleSubmit}>
        <input
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          placeholder="Type a message..."
          disabled={sendMutation.isPending}
        />
        <button
          type="submit"
          className="app-button"
          disabled={!message.trim() || sendMutation.isPending}
        >
          <Send size={16} />
        </button>
      </form>
    </section>
  );
}
