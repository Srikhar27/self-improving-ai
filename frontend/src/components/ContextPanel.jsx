import React from 'react';
import { Cpu, Sparkles, Tag } from 'lucide-react';

const CATEGORY_BADGES = {
  personal_info: 'bg-blue-50 text-blue-700 border-blue-200',
  learning_preference: 'bg-purple-50 text-purple-700 border-purple-200',
  interest: 'bg-indigo-50 text-indigo-700 border-indigo-200',
  skill: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  goal: 'bg-amber-50 text-amber-700 border-amber-200',
  important_fact: 'bg-slate-100 text-slate-700 border-slate-200',
};

function formatCategory(cat) {
  return (cat || 'important_fact').replace(/_/g, ' ');
}

export default function ContextPanel({
  usedMemories = [],
  extractedMemories = [],
  contextSummary = '',
}) {
  return (
    <aside className="w-80 bg-white border-l border-slate-200 flex flex-col h-full shrink-0 hidden lg:flex">
      <div className="px-4 py-3.5 border-b border-slate-200 flex items-center gap-2">
        <Cpu className="w-4 h-4 text-indigo-700" />
        <h2 className="text-sm font-semibold text-slate-900">Context & Memory Panel</h2>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-5">
        {/* Context Summary */}
        <section>
          <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">
            Context Summary
          </h3>
          <div className="p-3 rounded-lg bg-slate-50 border border-slate-200 text-xs text-slate-700 leading-relaxed">
            {contextSummary ||
              'Send a message or select a conversation to inspect which long-term memories are retrieved.'}
          </div>
        </section>

        {/* Newly Extracted Memories */}
        {extractedMemories.length > 0 && (
          <section>
            <div className="flex items-center gap-1.5 mb-2">
              <Sparkles className="w-3.5 h-3.5 text-emerald-600" />
              <h3 className="text-xs font-semibold uppercase tracking-wider text-emerald-700">
                Newly Stored Memories
              </h3>
            </div>
            <div className="space-y-2">
              {extractedMemories.map((mem) => (
                <div
                  key={mem.id}
                  className="p-2.5 rounded-lg bg-emerald-50/60 border border-emerald-200 text-xs"
                >
                  <div className="flex items-center justify-between gap-2 mb-1">
                    <span className="px-1.5 py-0.5 rounded text-[10px] font-medium bg-white border border-emerald-200 text-emerald-700 capitalize">
                      {formatCategory(mem.category)}
                    </span>
                    <span className="text-[10px] text-emerald-700">Saved</span>
                  </div>
                  <p className="text-slate-800">{mem.memory_text}</p>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* Retrieved Memories Used */}
        <section>
          <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">
            Relevant Memories Used ({usedMemories.length})
          </h3>

          {usedMemories.length === 0 ? (
            <div className="p-3 rounded-lg border border-dashed border-slate-200 text-xs text-slate-500">
              No personal memories were required for this response. Unrelated memories are filtered out automatically.
            </div>
          ) : (
            <div className="space-y-2.5">
              {usedMemories.map((mem) => {
                const badgeClass =
                  CATEGORY_BADGES[mem.category] || CATEGORY_BADGES.important_fact;
                return (
                  <div
                    key={mem.id}
                    className="p-3 rounded-lg bg-white border border-slate-200 shadow-xs"
                  >
                    <div className="flex items-center justify-between gap-2 mb-1.5">
                      <span
                        className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full border text-[10px] font-medium capitalize ${badgeClass}`}
                      >
                        <Tag className="w-2.5 h-2.5" />
                        {formatCategory(mem.category)}
                      </span>
                      <span className="text-[11px] font-medium text-indigo-700">
                        {Math.round((mem.similarity || 0) * 100)}% match
                      </span>
                    </div>
                    <p className="text-xs text-slate-800 leading-relaxed">{mem.memory_text}</p>
                    <div className="mt-2 flex items-center gap-3 text-[10px] text-slate-400">
                      <span>Importance: {Math.round((mem.importance || 0) * 100)}%</span>
                      <span>Confidence: {Math.round((mem.confidence || 0) * 100)}%</span>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </section>
      </div>
    </aside>
  );
}
