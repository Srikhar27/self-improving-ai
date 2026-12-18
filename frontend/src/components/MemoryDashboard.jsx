import React, { useEffect, useRef, useState } from 'react';
import { Check, Download, FileText, Pencil, Plus, Search, Trash2, Upload, X } from 'lucide-react';
import { filesApi, memoryApi } from '../api/client';

const CATEGORIES = [
  { id: 'all', label: 'All' },
  { id: 'personal_info', label: 'Personal Info' },
  { id: 'learning_preference', label: 'Learning Preferences' },
  { id: 'interest', label: 'Interests' },
  { id: 'skill', label: 'Skills' },
  { id: 'goal', label: 'Goals' },
  { id: 'important_fact', label: 'Important Facts' },
];

export default function MemoryDashboard() {
  const [memories, setMemories] = useState([]);
  const [allMemories, setAllMemories] = useState([]);
  const [activeCategory, setActiveCategory] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(true);

  const [newText, setNewText] = useState('');
  const [newCategory, setNewCategory] = useState('important_fact');
  const [newImportance, setNewImportance] = useState(0.8);
  const [showAddForm, setShowAddForm] = useState(false);

  const [editingId, setEditingId] = useState(null);
  const [editText, setEditText] = useState('');
  const [editCategory, setEditCategory] = useState('important_fact');

  // User files & resumes
  const [files, setFiles] = useState([]);
  const [uploadingFile, setUploadingFile] = useState(false);
  const [fileError, setFileError] = useState('');
  const fileInputRef = useRef(null);

  const fetchFiles = async () => {
    try {
      const res = await filesApi.list();
      setFiles(res.data);
    } catch {
      setFiles([]);
    }
  };

  useEffect(() => {
    fetchFiles();
  }, []);

  const handleDashboardFileUpload = async (e) => {
    const file = e.target.files?.[0];
    e.target.value = '';
    if (!file) return;
    setFileError('');
    setUploadingFile(true);
    try {
      await filesApi.upload(file);
      await Promise.all([fetchFiles(), fetchMemories(activeCategory)]);
    } catch (err) {
      setFileError(err.response?.data?.detail || 'Upload failed.');
    } finally {
      setUploadingFile(false);
    }
  };

  const handleDeleteFile = async (fileId) => {
    await filesApi.remove(fileId);
    fetchFiles();
  };

  const fetchMemories = async (cat = activeCategory) => {
    setLoading(true);
    try {
      const [allRes, filteredRes] = await Promise.all([
        memoryApi.list('all'),
        cat === 'all' ? Promise.resolve(null) : memoryApi.list(cat),
      ]);
      setAllMemories(allRes.data);
      setMemories(filteredRes ? filteredRes.data : allRes.data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!searchQuery.trim()) {
      fetchMemories(activeCategory);
    }
  }, [activeCategory]);

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!searchQuery.trim()) {
      fetchMemories(activeCategory);
      return;
    }
    setLoading(true);
    try {
      const res = await memoryApi.search(searchQuery.trim());
      setMemories(
        res.data.map((item) => ({
          ...item.memory,
          similarity: item.similarity,
        }))
      );
    } finally {
      setLoading(false);
    }
  };

  const handleClearSearch = () => {
    setSearchQuery('');
    fetchMemories(activeCategory);
  };

  const handleAddMemory = async (e) => {
    e.preventDefault();
    if (!newText.trim()) return;
    await memoryApi.create({
      memory_text: newText.trim(),
      category: newCategory,
      importance: Number(newImportance),
      confidence: 0.95,
    });
    setNewText('');
    setShowAddForm(false);
    fetchMemories(activeCategory);
  };

  const startEdit = (mem) => {
    setEditingId(mem.id);
    setEditText(mem.memory_text);
    setEditCategory(mem.category);
  };

  const saveEdit = async (id) => {
    if (!editText.trim()) return;
    await memoryApi.update(id, {
      memory_text: editText.trim(),
      category: editCategory,
    });
    setEditingId(null);
    fetchMemories(activeCategory);
  };

  const handleDelete = async (id) => {
    await memoryApi.remove(id);
    fetchMemories(activeCategory);
  };

  const personalCount = allMemories.filter((m) => m.category === 'personal_info').length;
  const prefCount = allMemories.filter((m) => m.category === 'learning_preference').length;
  const skillInterestCount = allMemories.filter(
    (m) => m.category === 'skill' || m.category === 'interest'
  ).length;

  return (
    <div className="flex-1 overflow-y-auto bg-slate-50 p-6">
      <div className="max-w-5xl mx-auto space-y-6">
        {/* Header */}
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-xl font-semibold text-slate-900">Memory Dashboard</h1>
            <p className="text-sm text-slate-500">
              View, search, edit, and manage your persistent long-term AI memories.
            </p>
          </div>
          <button
            onClick={() => setShowAddForm((prev) => !prev)}
            className="inline-flex items-center gap-1.5 px-4 py-2 bg-indigo-700 hover:bg-indigo-800 text-white text-sm font-medium rounded-lg transition"
          >
            <Plus className="w-4 h-4" />
            Add Memory
          </button>
        </div>

        {/* Summary Cards */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-white border border-slate-200 rounded-xl p-4">
            <div className="text-xs text-slate-500">Total Memories</div>
            <div className="text-2xl font-semibold text-slate-900 mt-1">{allMemories.length}</div>
          </div>
          <div className="bg-white border border-slate-200 rounded-xl p-4">
            <div className="text-xs text-slate-500">Personal Info</div>
            <div className="text-2xl font-semibold text-blue-700 mt-1">{personalCount}</div>
          </div>
          <div className="bg-white border border-slate-200 rounded-xl p-4">
            <div className="text-xs text-slate-500">Learning Preferences</div>
            <div className="text-2xl font-semibold text-purple-700 mt-1">{prefCount}</div>
          </div>
          <div className="bg-white border border-slate-200 rounded-xl p-4">
            <div className="text-xs text-slate-500">Skills & Interests</div>
            <div className="text-2xl font-semibold text-indigo-700 mt-1">{skillInterestCount}</div>
          </div>
        </div>

        {/* Add Memory Form */}
        {showAddForm && (
          <form
            onSubmit={handleAddMemory}
            className="bg-white border border-indigo-200 rounded-xl p-4 space-y-3"
          >
            <div className="text-sm font-semibold text-slate-900">Create New Memory</div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              <input
                type="text"
                required
                value={newText}
                onChange={(e) => setNewText(e.target.value)}
                placeholder="e.g., User prefers PyTorch for computer vision projects"
                className="md:col-span-2 px-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
              <select
                value={newCategory}
                onChange={(e) => setNewCategory(e.target.value)}
                className="px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
              >
                {CATEGORIES.filter((c) => c.id !== 'all').map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.label}
                  </option>
                ))}
              </select>
            </div>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <label className="flex items-center gap-2 text-xs text-slate-600">
                Importance:
                <input
                  type="range"
                  min="0.2"
                  max="1"
                  step="0.1"
                  value={newImportance}
                  onChange={(e) => setNewImportance(e.target.value)}
                />
                <span className="font-medium">{Math.round(newImportance * 100)}%</span>
              </label>
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={() => setShowAddForm(false)}
                  className="px-3 py-1.5 text-xs text-slate-600 hover:text-slate-900"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-1.5 bg-indigo-700 hover:bg-indigo-800 text-white text-xs font-medium rounded-lg"
                >
                  Save Memory
                </button>
              </div>
            </div>
          </form>
        )}

        {/* Search & Category Filters */}
        <div className="bg-white border border-slate-200 rounded-xl p-4 space-y-3">
          <form onSubmit={handleSearch} className="flex gap-2">
            <div className="relative flex-1">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Semantic search memories (e.g., computer vision, education, Python)..."
                className="w-full pl-9 pr-3 py-2 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
            <button
              type="submit"
              className="px-4 py-2 bg-slate-900 hover:bg-slate-800 text-white text-sm font-medium rounded-lg"
            >
              Search
            </button>
            {searchQuery && (
              <button
                type="button"
                onClick={handleClearSearch}
                className="px-3 py-2 border border-slate-300 text-slate-600 hover:bg-slate-50 text-sm rounded-lg"
              >
                Reset
              </button>
            )}
          </form>

          <div className="flex flex-wrap gap-1.5">
            {CATEGORIES.map((cat) => (
              <button
                key={cat.id}
                onClick={() => {
                  setSearchQuery('');
                  setActiveCategory(cat.id);
                }}
                className={`px-3 py-1 rounded-full text-xs font-medium transition ${
                  activeCategory === cat.id && !searchQuery
                    ? 'bg-indigo-700 text-white'
                    : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                }`}
              >
                {cat.label}
              </button>
            ))}
          </div>
        </div>

        {/* Memories List */}
        {loading ? (
          <div className="text-sm text-slate-500">Loading memories...</div>
        ) : memories.length === 0 ? (
          <div className="bg-white border border-slate-200 rounded-xl p-8 text-center text-sm text-slate-500">
            No memories found. Chat with the assistant or click "Add Memory" to store facts and preferences.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {memories.map((mem) => (
              <div
                key={mem.id}
                className="bg-white border border-slate-200 rounded-xl p-4 flex flex-col justify-between gap-3"
              >
                {editingId === mem.id ? (
                  <div className="space-y-2">
                    <textarea
                      rows={2}
                      value={editText}
                      onChange={(e) => setEditText(e.target.value)}
                      className="w-full px-2.5 py-1.5 text-sm border border-indigo-400 rounded-lg focus:outline-none"
                    />
                    <div className="flex items-center justify-between gap-2">
                      <select
                        value={editCategory}
                        onChange={(e) => setEditCategory(e.target.value)}
                        className="px-2 py-1 text-xs border border-slate-300 rounded-md bg-white"
                      >
                        {CATEGORIES.filter((c) => c.id !== 'all').map((c) => (
                          <option key={c.id} value={c.id}>
                            {c.label}
                          </option>
                        ))}
                      </select>
                      <div className="flex gap-1.5">
                        <button
                          onClick={() => saveEdit(mem.id)}
                          className="inline-flex items-center gap-1 px-2.5 py-1 bg-emerald-600 text-white text-xs rounded-md"
                        >
                          <Check className="w-3.5 h-3.5" /> Save
                        </button>
                        <button
                          onClick={() => setEditingId(null)}
                          className="inline-flex items-center gap-1 px-2.5 py-1 bg-slate-100 text-slate-600 text-xs rounded-md"
                        >
                          <X className="w-3.5 h-3.5" /> Cancel
                        </button>
                      </div>
                    </div>
                  </div>
                ) : (
                  <>
                    <div>
                      <div className="flex items-center justify-between gap-2 mb-2">
                        <span className="px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200 text-[11px] font-medium capitalize">
                          {mem.category.replace(/_/g, ' ')}
                        </span>
                        <div className="flex items-center gap-1">
                          {mem.similarity !== undefined && (
                            <span className="text-[11px] font-medium text-emerald-700 mr-1">
                              {Math.round(mem.similarity * 100)}% match
                            </span>
                          )}
                          <button
                            onClick={() => startEdit(mem)}
                            className="p-1 text-slate-400 hover:text-indigo-700 rounded"
                            title="Edit memory"
                          >
                            <Pencil className="w-3.5 h-3.5" />
                          </button>
                          <button
                            onClick={() => handleDelete(mem.id)}
                            className="p-1 text-slate-400 hover:text-red-600 rounded"
                            title="Delete memory"
                          >
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                        </div>
                      </div>
                      <p className="text-sm text-slate-800">{mem.memory_text}</p>
                    </div>
                    <div className="flex items-center justify-between text-[11px] text-slate-400 pt-2 border-t border-slate-100">
                      <span>
                        Importance: {Math.round(mem.importance * 100)}% · Confidence:{' '}
                        {Math.round(mem.confidence * 100)}%
                      </span>
                      <span>{new Date(mem.created_at).toLocaleDateString()}</span>
                    </div>
                  </>
                )}
              </div>
            ))}
          </div>
        )}

        {/* Saved Files, Photos & Resumes */}
        <div className="bg-white border border-slate-200 rounded-xl p-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-base font-semibold text-slate-900">Saved Files, Photos & Resumes</h2>
              <p className="text-xs text-slate-500">
                Keep resumes (PDF/TXT) and photos here. Text from uploaded resumes is automatically indexed into memory.
              </p>
            </div>
            <div>
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,.txt,.md,.csv,.json,.png,.jpg,.jpeg,.webp,.gif"
                onChange={handleDashboardFileUpload}
                className="hidden"
              />
              <button
                type="button"
                disabled={uploadingFile}
                onClick={() => fileInputRef.current?.click()}
                className="inline-flex items-center gap-1.5 px-3.5 py-2 bg-slate-900 hover:bg-slate-800 disabled:opacity-60 text-white text-xs font-medium rounded-lg transition"
              >
                <Upload className="w-3.5 h-3.5" />
                <span>{uploadingFile ? 'Uploading...' : 'Upload File / Resume / Photo'}</span>
              </button>
            </div>
          </div>

          {fileError && (
            <div className="text-xs text-red-600 bg-red-50 border border-red-200 rounded-md px-3 py-2">
              {fileError}
            </div>
          )}

          {files.length === 0 ? (
            <div className="text-xs text-slate-400 border border-dashed border-slate-200 rounded-lg p-6 text-center">
              No files or photos saved yet. Upload a resume or photo here or directly inside AI Chat.
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
              {files.map((f) => (
                <div
                  key={f.id}
                  className="border border-slate-200 rounded-lg p-3 bg-slate-50 flex flex-col justify-between gap-2.5"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <span className="inline-block px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200 text-[10px] font-medium uppercase mb-1">
                        {f.file_kind}
                      </span>
                      <div className="text-xs font-medium text-slate-800 truncate">{f.filename}</div>
                      <div className="text-[11px] text-slate-400">
                        {Math.max(1, Math.round(f.size_bytes / 1024))} KB ·{' '}
                        {new Date(f.created_at).toLocaleDateString()}
                      </div>
                    </div>
                    <div className="flex items-center gap-1 shrink-0">
                      <a
                        href={filesApi.downloadUrl(f.id)}
                        target="_blank"
                        rel="noreferrer"
                        className="p-1 text-slate-500 hover:text-indigo-700 rounded"
                        title="View / Download"
                      >
                        <Download className="w-3.5 h-3.5" />
                      </a>
                      <button
                        type="button"
                        onClick={() => handleDeleteFile(f.id)}
                        className="p-1 text-slate-400 hover:text-red-600 rounded"
                        title="Delete file"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>

                  {f.file_kind === 'image' ? (
                    <a
                      href={filesApi.downloadUrl(f.id)}
                      target="_blank"
                      rel="noreferrer"
                      className="block rounded-md overflow-hidden border border-slate-200 bg-white"
                    >
                      <img
                        src={filesApi.downloadUrl(f.id)}
                        alt={f.filename}
                        className="w-full h-28 object-cover"
                      />
                    </a>
                  ) : (
                    <div className="flex items-center gap-1.5 text-[11px] text-slate-600 bg-white border border-slate-200 rounded-md px-2.5 py-2">
                      <FileText className="w-3.5 h-3.5 text-indigo-700 shrink-0" />
                      <span className="truncate">
                        {f.has_extracted_text ? 'Text indexed into memory' : 'Stored file'}
                      </span>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
