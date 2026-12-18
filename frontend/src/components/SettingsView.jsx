import React, { useEffect, useState } from 'react';
import { CheckCircle2, Cpu, Database, ShieldCheck } from 'lucide-react';
import { analyticsApi } from '../api/client';
import { useAuth } from '../context/AuthContext';

export default function SettingsView() {
  const { user } = useAuth();
  const [status, setStatus] = useState(null);

  useEffect(() => {
    analyticsApi.getSystemStatus().then((res) => setStatus(res.data));
  }, []);

  return (
    <div className="flex-1 overflow-y-auto bg-slate-50 p-6">
      <div className="max-w-3xl mx-auto space-y-6">
        <div>
          <h1 className="text-xl font-semibold text-slate-900">Settings & Architecture</h1>
          <p className="text-sm text-slate-500">
            Active account details, vector search configuration, and how self-improvement works.
          </p>
        </div>

        {/* Account Info */}
        <div className="bg-white border border-slate-200 rounded-xl p-5 space-y-3">
          <div className="flex items-center gap-2 text-sm font-semibold text-slate-900">
            <ShieldCheck className="w-4 h-4 text-indigo-700" />
            <span>Account & Memory Isolation</span>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">
            <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
              <div className="text-xs text-slate-500">Username</div>
              <div className="font-medium text-slate-900">{user?.username}</div>
            </div>
            <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
              <div className="text-xs text-slate-500">Email</div>
              <div className="font-medium text-slate-900">{user?.email}</div>
            </div>
          </div>
        </div>

        {/* System Status */}
        <div className="bg-white border border-slate-200 rounded-xl p-5 space-y-3">
          <div className="flex items-center gap-2 text-sm font-semibold text-slate-900">
            <Cpu className="w-4 h-4 text-indigo-700" />
            <span>AI & Memory Pipeline Status</span>
          </div>

          {!status ? (
            <p className="text-xs text-slate-500">Loading engine status...</p>
          ) : (
            <div className="space-y-2.5 text-sm">
              <div className="flex items-center justify-between py-2 border-b border-slate-100">
                <span className="text-slate-600">Response Generation Mode</span>
                <span className="inline-flex items-center gap-1.5 font-medium text-indigo-700">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                  {status.openai_configured
                    ? `OpenAI (${status.openai_model})`
                    : 'Local Contextual Engine (set OPENAI_API_KEY in backend/.env for OpenAI)'}
                </span>
              </div>
              <div className="flex items-center justify-between py-2 border-b border-slate-100">
                <span className="text-slate-600">Embedding Model</span>
                <span className="font-medium text-slate-900">{status.embedding_model}</span>
              </div>
              <div className="flex items-center justify-between py-2 border-b border-slate-100">
                <span className="text-slate-600">Semantic Vector Store</span>
                <span className="font-medium text-slate-900">{status.vector_store}</span>
              </div>
              <div className="flex items-center justify-between py-2">
                <span className="text-slate-600">Database Persistence</span>
                <span className="font-medium text-slate-900">
                  {status.database} ({status.user_memory_count} stored memories)
                </span>
              </div>
            </div>
          )}
        </div>

        {/* How Self-Improvement Works */}
        <div className="bg-white border border-slate-200 rounded-xl p-5 space-y-2">
          <div className="flex items-center gap-2 text-sm font-semibold text-slate-900">
            <Database className="w-4 h-4 text-indigo-700" />
            <span>How Self-Improvement Works</span>
          </div>
          <p className="text-xs text-slate-600 leading-relaxed">
            The underlying language model weights are never retrained. Instead, MemoMind AI improves
            over time by extracting structured user facts and preferences, indexing them as dense
            embeddings in FAISS, capturing explicit corrections from thumbs-up/thumbs-down feedback,
            and retrieving only relevant context before generating each new response.
          </p>
        </div>
      </div>
    </div>
  );
}
