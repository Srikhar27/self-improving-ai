import React, { useEffect, useState } from 'react';
import { chatApi } from './api/client';
import { AuthProvider, useAuth } from './context/AuthContext';
import AnalyticsView from './components/AnalyticsView';
import AuthPage from './components/AuthPage';
import ChatView from './components/ChatView';
import ContextPanel from './components/ContextPanel';
import MemoryDashboard from './components/MemoryDashboard';
import SettingsView from './components/SettingsView';
import Sidebar from './components/Sidebar';

function Workspace() {
  const { user, logout } = useAuth();
  const [activeTab, setActiveTab] = useState('chat');
  const [conversations, setConversations] = useState([]);
  const [activeConversationId, setActiveConversationId] = useState(null);
  const [activeConversationTitle, setActiveConversationTitle] = useState('New Chat');
  const [messages, setMessages] = useState([]);
  const [sending, setSending] = useState(false);
  const [aiMode, setAiMode] = useState('local_contextual');

  // Right panel state
  const [usedMemories, setUsedMemories] = useState([]);
  const [extractedMemories, setExtractedMemories] = useState([]);
  const [contextSummary, setContextSummary] = useState('');

  const loadConversations = async () => {
    const res = await chatApi.listConversations();
    setConversations(res.data);
  };

  useEffect(() => {
    loadConversations();
  }, []);

  const handleSelectConversation = async (id) => {
    setActiveTab('chat');
    setActiveConversationId(id);
    const res = await chatApi.getConversation(id);
    setActiveConversationTitle(res.data.title);
    setMessages(res.data.messages || []);
    setExtractedMemories([]);

    const lastAssistant = [...(res.data.messages || [])]
      .reverse()
      .find((m) => m.role === 'assistant');
    if (lastAssistant) {
      setUsedMemories(lastAssistant.used_memories || []);
      setContextSummary(lastAssistant.context_summary || '');
    } else {
      setUsedMemories([]);
      setContextSummary('');
    }
  };

  const handleNewChat = () => {
    setActiveTab('chat');
    setActiveConversationId(null);
    setActiveConversationTitle('New Chat');
    setMessages([]);
    setUsedMemories([]);
    setExtractedMemories([]);
    setContextSummary('');
  };

  const handleRenameConversation = async (id, title) => {
    await chatApi.renameConversation(id, title);
    if (id === activeConversationId) {
      setActiveConversationTitle(title);
    }
    loadConversations();
  };

  const handleDeleteConversation = async (id) => {
    await chatApi.deleteConversation(id);
    if (id === activeConversationId) {
      handleNewChat();
    }
    loadConversations();
  };

  const handleSendMessage = async (text, attachmentIds = []) => {
    setSending(true);
    try {
      const res = await chatApi.sendMessage(activeConversationId, text, attachmentIds);
      const data = res.data;
      setActiveConversationId(data.conversation.id);
      setActiveConversationTitle(data.conversation.title);
      setAiMode(data.ai_mode);
      setMessages((prev) => [...prev, data.user_message, data.assistant_message]);
      setUsedMemories(data.used_memories || []);
      setExtractedMemories(data.extracted_memories || []);
      setContextSummary(data.context_summary || '');
      loadConversations();
    } finally {
      setSending(false);
    }
  };

  const handleEditMessage = async (messageId, newText) => {
    setSending(true);
    try {
      const res = await chatApi.editMessage(messageId, newText);
      const data = res.data;
      setAiMode(data.ai_mode);
      setMessages((prev) => {
        const idx = prev.findIndex((m) => m.id === messageId);
        const prefix = idx >= 0 ? prev.slice(0, idx) : [];
        return [...prefix, data.user_message, data.assistant_message];
      });
      setUsedMemories(data.used_memories || []);
      setExtractedMemories(data.extracted_memories || []);
      setContextSummary(data.context_summary || '');
      loadConversations();
    } finally {
      setSending(false);
    }
  };

  const handleFeedbackSubmitted = (messageId, fbResponse) => {
    if (fbResponse.updated_memories?.length > 0) {
      setExtractedMemories(fbResponse.updated_memories);
      setContextSummary(fbResponse.improvement_summary);
    }
    setMessages((prev) =>
      prev.map((m) => (m.id === messageId ? { ...m, feedback: fbResponse.feedback } : m))
    );
  };

  return (
    <div className="h-screen w-screen overflow-hidden flex bg-slate-50">
      <Sidebar
        user={user}
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        conversations={conversations}
        activeConversationId={activeConversationId}
        onSelectConversation={handleSelectConversation}
        onNewChat={handleNewChat}
        onRenameConversation={handleRenameConversation}
        onDeleteConversation={handleDeleteConversation}
        onLogout={logout}
      />

      {activeTab === 'chat' && (
        <>
          <ChatView
            conversationId={activeConversationId}
            conversationTitle={activeConversationTitle}
            messages={messages}
            sending={sending}
            aiMode={aiMode}
            onSendMessage={handleSendMessage}
            onEditMessage={handleEditMessage}
            onFeedbackSubmitted={handleFeedbackSubmitted}
          />
          <ContextPanel
            usedMemories={usedMemories}
            extractedMemories={extractedMemories}
            contextSummary={contextSummary}
          />
        </>
      )}

      {activeTab === 'memories' && <MemoryDashboard />}
      {activeTab === 'analytics' && <AnalyticsView />}
      {activeTab === 'settings' && <SettingsView />}
    </div>
  );
}

function AppShell() {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="h-screen flex items-center justify-center bg-slate-50 text-sm text-slate-500">
        Loading MemoMind AI...
      </div>
    );
  }

  return user ? <Workspace /> : <AuthPage />;
}

export default function App() {
  return (
    <AuthProvider>
      <AppShell />
    </AuthProvider>
  );
}
