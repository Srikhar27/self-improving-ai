import React, { useEffect, useRef, useState } from 'react';
import {
  Bot,
  Check,
  CheckCircle2,
  FileText,
  Image as ImageIcon,
  Paperclip,
  Pencil,
  Send,
  ThumbsDown,
  ThumbsUp,
  User,
  X,
} from 'lucide-react';
import { feedbackApi, filesApi } from '../api/client';

function renderCodeSpans(text) {
  const segments = (text || '').split(/(`[^`]+`)/g);
  return segments.map((seg, idx) => {
    if (seg.startsWith('`') && seg.endsWith('`')) {
      return (
        <code
          key={idx}
          className="px-1.5 py-0.5 rounded bg-slate-100 text-indigo-800 text-xs font-mono"
        >
          {seg.slice(1, -1)}
        </code>
      );
    }
    return <React.Fragment key={idx}>{seg}</React.Fragment>;
  });
}

function renderInlineFormatting(text) {
  const parts = (text || '').split(/(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g);
  return parts.map((part, pIdx) => {
    if (part.startsWith('**') && part.endsWith('**')) {
      return (
        <strong key={pIdx} className="font-semibold text-slate-900">
          {renderCodeSpans(part.slice(2, -2))}
        </strong>
      );
    }
    if (part.startsWith('*') && part.endsWith('*')) {
      return (
        <em key={pIdx} className="italic text-slate-700">
          {renderCodeSpans(part.slice(1, -1))}
        </em>
      );
    }
    if (part.startsWith('`') && part.endsWith('`')) {
      return (
        <code
          key={pIdx}
          className="px-1.5 py-0.5 rounded bg-slate-100 text-indigo-800 text-xs font-mono"
        >
          {part.slice(1, -1)}
        </code>
      );
    }
    return <React.Fragment key={pIdx}>{part}</React.Fragment>;
  });
}

function FormattedText({ text }) {
  // Simple readable formatter for headings, paragraphs, bold, italics, and inline code
  const lines = (text || '').split('\n');
  return (
    <div className="space-y-1.5 text-sm leading-relaxed">
      {lines.map((line, idx) => {
        if (!line.trim()) {
          return <div key={idx} className="h-1" />;
        }
        if (line.startsWith('### ')) {
          return (
            <h3 key={idx} className="text-sm font-semibold text-slate-900 pt-1">
              {renderInlineFormatting(line.slice(4))}
            </h3>
          );
        }
        return (
          <p key={idx} className="whitespace-pre-wrap">
            {renderInlineFormatting(line)}
          </p>
        );
      })}
    </div>
  );
}

export default function ChatView({
  conversationId,
  conversationTitle,
  messages,
  sending,
  aiMode,
  onSendMessage,
  onEditMessage,
  onFeedbackSubmitted,
}) {
  const [input, setInput] = useState('');
  const [feedbackOpenFor, setFeedbackOpenFor] = useState(null);
  const [feedbackNote, setFeedbackNote] = useState('');
  const [feedbackStatusMap, setFeedbackStatusMap] = useState({});
  const [submittingFeedback, setSubmittingFeedback] = useState(false);

  // User query editing state
  const [editingMsgId, setEditingMsgId] = useState(null);
  const [editText, setEditText] = useState('');

  // File / photo / resume upload state
  const [pendingFiles, setPendingFiles] = useState([]);
  const [uploadingFile, setUploadingFile] = useState(false);
  const [uploadError, setUploadError] = useState('');
  const fileInputRef = useRef(null);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, sending]);

  const handleSubmit = (e) => {
    e.preventDefault();
    const trimmed = input.trim();
    if ((!trimmed && pendingFiles.length === 0) || sending || uploadingFile) return;
    const messageToSend = trimmed || 'Please review my attached file(s).';
    const attIds = pendingFiles.map((f) => f.id);
    setInput('');
    setPendingFiles([]);
    setUploadError('');
    onSendMessage(messageToSend, attIds);
  };

  const handleFileChange = async (e) => {
    const file = e.target.files?.[0];
    e.target.value = '';
    if (!file) return;
    setUploadError('');
    setUploadingFile(true);
    try {
      const res = await filesApi.upload(file, null, conversationId);
      setPendingFiles((prev) => [...prev, res.data]);
    } catch (err) {
      setUploadError(err.response?.data?.detail || 'Could not upload file.');
    } finally {
      setUploadingFile(false);
    }
  };

  const startEditQuery = (msg) => {
    setEditingMsgId(msg.id);
    setEditText(msg.content);
  };

  const saveEditQuery = async (msgId) => {
    const trimmed = editText.trim();
    if (!trimmed || sending) return;
    setEditingMsgId(null);
    await onEditMessage(msgId, trimmed);
  };

  const handleQuickFeedback = async (messageId, rating, note = '') => {
    setSubmittingFeedback(true);
    try {
      const res = await feedbackApi.submit({
        message_id: messageId,
        rating,
        feedback_text: note.trim() || null,
      });
      setFeedbackStatusMap((prev) => ({
        ...prev,
        [messageId]: res.data,
      }));
      setFeedbackOpenFor(null);
      setFeedbackNote('');
      if (onFeedbackSubmitted) {
        onFeedbackSubmitted(messageId, res.data);
      }
    } finally {
      setSubmittingFeedback(false);
    }
  };

  const starterPrompts = [
    'My name is Rahul. I am a final-year computer science student.',
    'I prefer learning Python with practical examples.',
    'Suggest a project for me.',
    'I am more interested in computer vision.',
  ];

  return (
    <div className="flex-1 flex flex-col h-full min-w-0 bg-slate-50">
      {/* Header */}
      <header className="px-6 py-3.5 bg-white border-b border-slate-200 flex items-center justify-between gap-4">
        <div className="min-w-0">
          <h1 className="text-sm font-semibold text-slate-900 truncate">
            {conversationTitle || 'New Chat'}
          </h1>
          <p className="text-xs text-slate-500">
            Context-aware assistant with persistent long-term memory
          </p>
        </div>
        <span className="px-2.5 py-1 rounded-full text-[11px] font-medium bg-indigo-50 text-indigo-700 border border-indigo-200 shrink-0 whitespace-nowrap">
          {aiMode === 'openai' ? 'OpenAI + FAISS Memory' : 'Contextual Engine + FAISS'}
        </span>
      </header>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto px-4 sm:px-6 py-5 space-y-5">
        {messages.length === 0 ? (
          <div className="max-w-2xl mx-auto mt-8 bg-white border border-slate-200 rounded-xl p-6">
            <h2 className="text-base font-semibold text-slate-900 mb-1.5">
              Start a conversation
            </h2>
            <p className="text-sm text-slate-600 mb-4">
              Share your background, learning style, or goals. MemoMind AI automatically extracts
              long-term memories, retrieves relevant context across conversations, and improves from your feedback.
            </p>
            <div className="text-xs font-medium text-slate-500 mb-2">Try a demo prompt:</div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
              {starterPrompts.map((prompt) => (
                <button
                  key={prompt}
                  onClick={() => onSendMessage(prompt)}
                  className="text-left p-2.5 rounded-lg border border-slate-200 bg-slate-50 hover:bg-indigo-50 hover:border-indigo-200 text-xs text-slate-700 transition"
                >
                  “{prompt}”
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((msg) => {
            const isUser = msg.role === 'user';
            const localFb = feedbackStatusMap[msg.id];
            const activeRating = localFb?.feedback?.rating || msg.feedback?.rating;

            return (
              <div
                key={msg.id}
                className={`flex gap-3 max-w-3xl ${isUser ? 'ml-auto flex-row-reverse' : 'mr-auto'}`}
              >
                <div
                  className={`w-8 h-8 rounded-lg flex items-center justify-center shrink-0 mt-0.5 ${
                    isUser
                      ? 'bg-indigo-700 text-white'
                      : 'bg-white border border-slate-200 text-indigo-700'
                  }`}
                >
                  {isUser ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
                </div>

                <div className={`flex-1 min-w-0 ${isUser ? 'text-right' : ''}`}>
                  {isUser && editingMsgId === msg.id ? (
                    <div className="inline-block w-full max-w-xl text-left bg-white border border-indigo-300 rounded-xl p-3 shadow-sm space-y-2">
                      <div className="text-xs font-medium text-indigo-700">Edit your query</div>
                      <textarea
                        rows={2}
                        value={editText}
                        onChange={(e) => setEditText(e.target.value)}
                        onKeyDown={(e) => {
                          if (e.key === 'Enter' && !e.shiftKey) {
                            e.preventDefault();
                            saveEditQuery(msg.id);
                          }
                          if (e.key === 'Escape') {
                            setEditingMsgId(null);
                          }
                        }}
                        autoFocus
                        className="w-full px-3 py-2 text-sm text-slate-800 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                      />
                      <div className="flex items-center justify-end gap-2">
                        <button
                          type="button"
                          onClick={() => setEditingMsgId(null)}
                          className="inline-flex items-center gap-1 px-2.5 py-1 text-xs text-slate-600 hover:text-slate-900 rounded-md"
                        >
                          <X className="w-3.5 h-3.5" /> Cancel
                        </button>
                        <button
                          type="button"
                          disabled={!editText.trim() || sending}
                          onClick={() => saveEditQuery(msg.id)}
                          className="inline-flex items-center gap-1 px-3 py-1 bg-indigo-700 hover:bg-indigo-800 text-white text-xs font-medium rounded-md"
                        >
                          <Check className="w-3.5 h-3.5" /> Save & Resend
                        </button>
                      </div>
                    </div>
                  ) : (
                    <div className={`group ${isUser ? 'inline-flex items-start gap-1.5 flex-row-reverse' : ''}`}>
                      <div
                        className={`inline-block text-left rounded-xl px-4 py-3 ${
                          isUser
                            ? 'bg-indigo-700 text-white'
                            : 'bg-white border border-slate-200 text-slate-800 shadow-xs'
                        }`}
                      >
                        {isUser ? (
                          <div className="space-y-2">
                            <p className="text-sm whitespace-pre-wrap">{msg.content}</p>
                            {msg.attachments && msg.attachments.length > 0 && (
                              <div className="flex flex-wrap gap-2 pt-1">
                                {msg.attachments.map((att) =>
                                  att.file_kind === 'image' ? (
                                    <a
                                      key={att.id}
                                      href={filesApi.downloadUrl(att.id)}
                                      target="_blank"
                                      rel="noreferrer"
                                      className="block rounded-lg overflow-hidden border border-indigo-400/50 bg-indigo-800/40"
                                    >
                                      <img
                                        src={filesApi.downloadUrl(att.id)}
                                        alt={att.filename}
                                        className="max-h-36 max-w-[200px] object-cover"
                                      />
                                    </a>
                                  ) : (
                                    <a
                                      key={att.id}
                                      href={filesApi.downloadUrl(att.id)}
                                      target="_blank"
                                      rel="noreferrer"
                                      className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-indigo-800/60 hover:bg-indigo-800 text-xs text-white border border-indigo-400/40"
                                    >
                                      <FileText className="w-3.5 h-3.5" />
                                      <span>{att.filename}</span>
                                    </a>
                                  )
                                )}
                              </div>
                            )}
                          </div>
                        ) : (
                          <FormattedText text={msg.content} />
                        )}
                      </div>
                      {isUser && !sending && (
                        <button
                          type="button"
                          onClick={() => startEditQuery(msg)}
                          className="opacity-70 group-hover:opacity-100 p-1.5 mt-1 text-slate-400 hover:text-indigo-700 hover:bg-slate-200/70 rounded-md transition"
                          title="Edit query"
                        >
                          <Pencil className="w-3.5 h-3.5" />
                        </button>
                      )}
                    </div>
                  )}

                  {/* Feedback Buttons below AI Response */}
                  {!isUser && (
                    <div className="mt-1.5 space-y-2">
                      <div className="flex items-center gap-2">
                        <button
                          type="button"
                          disabled={submittingFeedback}
                          onClick={() => handleQuickFeedback(msg.id, 'up')}
                          className={`inline-flex items-center gap-1 px-2 py-1 rounded-md text-xs border transition ${
                            activeRating === 'up'
                              ? 'bg-emerald-50 border-emerald-300 text-emerald-700'
                              : 'bg-white border-slate-200 text-slate-500 hover:text-emerald-700 hover:border-emerald-200'
                          }`}
                          title="Helpful response"
                        >
                          <ThumbsUp className="w-3.5 h-3.5" />
                          <span>Helpful</span>
                        </button>

                        <button
                          type="button"
                          disabled={submittingFeedback}
                          onClick={() =>
                            setFeedbackOpenFor(feedbackOpenFor === msg.id ? null : msg.id)
                          }
                          className={`inline-flex items-center gap-1 px-2 py-1 rounded-md text-xs border transition ${
                            activeRating === 'down'
                              ? 'bg-amber-50 border-amber-300 text-amber-800'
                              : 'bg-white border-slate-200 text-slate-500 hover:text-amber-700 hover:border-amber-200'
                          }`}
                          title="Needs improvement"
                        >
                          <ThumbsDown className="w-3.5 h-3.5" />
                          <span>Improve</span>
                        </button>

                        {msg.used_memories && msg.used_memories.length > 0 && (
                          <span className="text-[11px] text-slate-400">
                            Used {msg.used_memories.length} memor{msg.used_memories.length === 1 ? 'y' : 'ies'}
                          </span>
                        )}
                      </div>

                      {feedbackOpenFor === msg.id && (
                        <div className="p-3 bg-white border border-slate-200 rounded-lg max-w-lg space-y-2">
                          <label className="block text-xs font-medium text-slate-700">
                            What should the assistant remember or improve?
                          </label>
                          <input
                            type="text"
                            value={feedbackNote}
                            onChange={(e) => setFeedbackNote(e.target.value)}
                            placeholder="e.g., I don't like basic projects. I prefer AI and computer vision."
                            className="w-full px-3 py-1.5 text-xs border border-slate-300 rounded-md focus:outline-none focus:ring-2 focus:ring-indigo-500"
                          />
                          <div className="flex items-center gap-2">
                            <button
                              type="button"
                              disabled={submittingFeedback}
                              onClick={() => handleQuickFeedback(msg.id, 'down', feedbackNote)}
                              className="px-3 py-1 bg-indigo-700 hover:bg-indigo-800 text-white text-xs font-medium rounded-md transition"
                            >
                              {submittingFeedback ? 'Saving...' : 'Save Feedback & Update Preferences'}
                            </button>
                            <button
                              type="button"
                              onClick={() => setFeedbackOpenFor(null)}
                              className="px-2.5 py-1 text-xs text-slate-500 hover:text-slate-700"
                            >
                              Cancel
                            </button>
                          </div>
                        </div>
                      )}

                      {localFb?.improvement_summary && (
                        <div className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-indigo-50 border border-indigo-200 text-[11px] text-indigo-800">
                          <CheckCircle2 className="w-3.5 h-3.5 shrink-0" />
                          <span>{localFb.improvement_summary}</span>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </div>
            );
          })
        )}

        {sending && (
          <div className="flex gap-3 max-w-3xl mr-auto">
            <div className="w-8 h-8 rounded-lg bg-white border border-slate-200 text-indigo-700 flex items-center justify-center shrink-0">
              <Bot className="w-4 h-4" />
            </div>
            <div className="px-4 py-3 rounded-xl bg-white border border-slate-200 text-sm text-slate-500">
              Searching memories and generating personalized response...
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Input Box */}
      <form onSubmit={handleSubmit} className="p-4 bg-white border-t border-slate-200">
        <div className="max-w-3xl mx-auto space-y-2">
          {uploadError && (
            <div className="text-xs text-red-600 bg-red-50 border border-red-200 rounded-md px-2.5 py-1.5">
              {uploadError}
            </div>
          )}

          {pendingFiles.length > 0 && (
            <div className="flex flex-wrap gap-2">
              {pendingFiles.map((f) => (
                <div
                  key={f.id}
                  className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-indigo-50 border border-indigo-200 text-xs text-indigo-800"
                >
                  {f.file_kind === 'image' ? (
                    <ImageIcon className="w-3.5 h-3.5" />
                  ) : (
                    <FileText className="w-3.5 h-3.5" />
                  )}
                  <span className="max-w-[180px] truncate">{f.filename}</span>
                  <span className="text-[10px] text-indigo-500 uppercase">{f.file_kind}</span>
                  <button
                    type="button"
                    onClick={() => setPendingFiles((prev) => prev.filter((item) => item.id !== f.id))}
                    className="text-indigo-500 hover:text-red-600"
                    title="Remove attachment"
                  >
                    <X className="w-3.5 h-3.5" />
                  </button>
                </div>
              ))}
            </div>
          )}

          <div className="flex items-end gap-2">
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.txt,.md,.csv,.json,.png,.jpg,.jpeg,.webp,.gif"
              onChange={handleFileChange}
              className="hidden"
            />
            <button
              type="button"
              disabled={uploadingFile || sending}
              onClick={() => fileInputRef.current?.click()}
              className="inline-flex items-center justify-center p-2.5 border border-slate-300 text-slate-600 hover:text-indigo-700 hover:border-indigo-300 rounded-lg transition shrink-0"
              title="Attach resume (PDF/TXT) or photo"
            >
              <Paperclip className="w-4 h-4" />
            </button>
            <textarea
              rows={1}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  handleSubmit(e);
                }
              }}
              placeholder={
                uploadingFile
                  ? 'Uploading file...'
                  : 'Ask anything, upload a resume/photo, or tell me your goals...'
              }
              className="flex-1 resize-none px-3.5 py-2.5 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
            />
            <button
              type="submit"
              disabled={(!input.trim() && pendingFiles.length === 0) || sending || uploadingFile}
              className="inline-flex items-center gap-1.5 px-4 py-2.5 bg-indigo-700 hover:bg-indigo-800 disabled:opacity-50 text-white text-sm font-medium rounded-lg transition shrink-0"
            >
              <Send className="w-4 h-4" />
              <span>Send</span>
            </button>
          </div>
        </div>
      </form>
    </div>
  );
}
