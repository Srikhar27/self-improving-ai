import React, { useEffect, useState } from 'react';
import { Database, MessageSquare, ThumbsDown, ThumbsUp } from 'lucide-react';
import { analyticsApi } from '../api/client';

export default function AnalyticsView() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    analyticsApi
      .getAnalytics()
      .then((res) => setData(res.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex-1 p-6 bg-slate-50 text-sm text-slate-500">
        Loading analytics...
      </div>
    );
  }

  if (!data) {
    return (
      <div className="flex-1 p-6 bg-slate-50 text-sm text-red-600">
        Could not load analytics.
      </div>
    );
  }

  const maxTopicCount = Math.max(...data.frequent_topics.map((t) => t.count), 1);
  const maxGrowth = Math.max(...data.memory_growth.map((g) => g.cumulative), 1);

  return (
    <div className="flex-1 overflow-y-auto bg-slate-50 p-6">
      <div className="max-w-5xl mx-auto space-y-6">
        <div>
          <h1 className="text-xl font-semibold text-slate-900">Analytics</h1>
          <p className="text-sm text-slate-500">
            Live metrics computed from your stored conversations, memories, and feedback.
          </p>
        </div>

        {/* Stat Cards */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-white border border-slate-200 rounded-xl p-4">
            <div className="flex items-center justify-between text-xs text-slate-500">
              <span>Total Conversations</span>
              <MessageSquare className="w-4 h-4 text-indigo-700" />
            </div>
            <div className="text-2xl font-semibold text-slate-900 mt-1.5">
              {data.total_conversations}
            </div>
            <div className="text-[11px] text-slate-400 mt-0.5">
              {data.total_messages} total messages
            </div>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-4">
            <div className="flex items-center justify-between text-xs text-slate-500">
              <span>Total Stored Memories</span>
              <Database className="w-4 h-4 text-indigo-700" />
            </div>
            <div className="text-2xl font-semibold text-slate-900 mt-1.5">
              {data.total_memories}
            </div>
            <div className="text-[11px] text-slate-400 mt-0.5">
              Indexed in FAISS vector store
            </div>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-4">
            <div className="flex items-center justify-between text-xs text-slate-500">
              <span>Helpful Feedback</span>
              <ThumbsUp className="w-4 h-4 text-emerald-600" />
            </div>
            <div className="text-2xl font-semibold text-emerald-700 mt-1.5">
              {data.positive_feedback}
            </div>
            <div className="text-[11px] text-slate-400 mt-0.5">
              Out of {data.total_feedback} total feedback
            </div>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-4">
            <div className="flex items-center justify-between text-xs text-slate-500">
              <span>Improvement Feedback</span>
              <ThumbsDown className="w-4 h-4 text-amber-600" />
            </div>
            <div className="text-2xl font-semibold text-amber-700 mt-1.5">
              {data.negative_feedback}
            </div>
            <div className="text-[11px] text-slate-400 mt-0.5">
              Used to refine preferences
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Memory Growth */}
          <div className="bg-white border border-slate-200 rounded-xl p-5">
            <h2 className="text-sm font-semibold text-slate-900 mb-3">Memory Growth Over Time</h2>
            {data.memory_growth.length === 0 ? (
              <p className="text-xs text-slate-400">No memories stored yet.</p>
            ) : (
              <div className="space-y-3">
                {data.memory_growth.map((point) => (
                  <div key={point.date} className="space-y-1">
                    <div className="flex justify-between text-xs">
                      <span className="text-slate-600">{point.date}</span>
                      <span className="font-medium text-slate-800">
                        +{point.count} new ({point.cumulative} total)
                      </span>
                    </div>
                    <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-indigo-700 rounded-full"
                        style={{ width: `${Math.round((point.cumulative / maxGrowth) * 100)}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Frequently Discussed Topics */}
          <div className="bg-white border border-slate-200 rounded-xl p-5">
            <h2 className="text-sm font-semibold text-slate-900 mb-3">
              Frequently Discussed Topics
            </h2>
            {data.frequent_topics.length === 0 ? (
              <p className="text-xs text-slate-400">
                Topics will appear here as you chat with the assistant.
              </p>
            ) : (
              <div className="space-y-3">
                {data.frequent_topics.map((item) => (
                  <div key={item.topic} className="space-y-1">
                    <div className="flex justify-between text-xs">
                      <span className="text-slate-700 font-medium">{item.topic}</span>
                      <span className="text-slate-500">{item.count} mention(s)</span>
                    </div>
                    <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-blue-600 rounded-full"
                        style={{ width: `${Math.round((item.count / maxTopicCount) * 100)}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Memory Breakdown by Category */}
        <div className="bg-white border border-slate-200 rounded-xl p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-3">Memories by Category</h2>
          {data.memories_by_category.length === 0 ? (
            <p className="text-xs text-slate-400">No memory categories recorded yet.</p>
          ) : (
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
              {data.memories_by_category.map((cat) => (
                <div
                  key={cat.category}
                  className="p-3 rounded-lg bg-slate-50 border border-slate-200 flex items-center justify-between"
                >
                  <span className="text-xs text-slate-700 capitalize">
                    {cat.category.replace(/_/g, ' ')}
                  </span>
                  <span className="text-sm font-semibold text-indigo-700">{cat.count}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
