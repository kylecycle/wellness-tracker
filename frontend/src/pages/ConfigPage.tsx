import { useState, useRef, useCallback } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { usersApi } from "../api/users";
import { medicationsApi } from "../api/medications";
import { customItemsApi } from "../api/customItems";
import { configApi } from "../api/config";
import { versionApi } from "../api/version";
import type { User, Medication, CustomItemDefinition } from "../types";

// ── Import Dialog ────────────────────────────────────────────────────────────

interface ImportDialogProps {
  onClose: () => void;
  onImported: () => void;
}

function ImportDialog({ onClose, onImported }: ImportDialogProps) {
  const [json, setJson] = useState("");
  const [dragging, setDragging] = useState(false);
  const [result, setResult] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const importConfig = useMutation({
    mutationFn: async () => {
      const data = JSON.parse(json);
      return configApi.import(data);
    },
    onSuccess: (res) => {
      setResult(
        `Imported: ${res.families} families, ${res.users} users, ${res.medications} medications, ${res.custom_items} custom items.`
      );
      setError(null);
      onImported();
    },
    onError: (e) => {
      setError(String(e));
      setResult(null);
    },
  });

  function readFile(file: File) {
    const reader = new FileReader();
    reader.onload = (e) => setJson((e.target?.result as string) ?? "");
    reader.readAsText(file);
  }

  const onDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) readFile(file);
  }, []);

  const onFileChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) readFile(file);
  }, []);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      {/* Backdrop */}
      <div
        className="absolute inset-0 bg-black/50"
        onClick={onClose}
      />

      {/* Dialog */}
      <div className="relative z-10 w-full max-w-lg bg-white dark:bg-gray-800 rounded-2xl shadow-xl flex flex-col gap-4 p-6">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-semibold text-gray-800 dark:text-gray-100">
            Import Config
          </h2>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-200 text-xl leading-none"
          >
            ✕
          </button>
        </div>

        {/* Drop zone */}
        <div
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onDrop={onDrop}
          className={`flex flex-col items-center justify-center gap-2 border-2 border-dashed rounded-xl p-6 transition-colors cursor-pointer ${
            dragging
              ? "border-blue-400 bg-blue-50 dark:bg-blue-900/20"
              : "border-gray-300 dark:border-gray-600 hover:border-gray-400 dark:hover:border-gray-500"
          }`}
          onClick={() => fileInputRef.current?.click()}
        >
          <span className="text-2xl">📂</span>
          <p className="text-sm text-gray-600 dark:text-gray-400 text-center">
            Drag & drop a JSON config file here, or{" "}
            <span className="text-blue-500 font-medium">browse</span>
          </p>
          <input
            ref={fileInputRef}
            type="file"
            accept=".json,application/json"
            className="hidden"
            onChange={onFileChange}
          />
        </div>

        {/* JSON textarea */}
        <textarea
          value={json}
          onChange={(e) => { setJson(e.target.value); setResult(null); setError(null); }}
          rows={8}
          placeholder={`{\n  "families": [{\n    "name": "My Family",\n    "users": [{"name": "Alice", "medications": [{"name": "Vitamin D"}]}]\n  }]\n}`}
          className="w-full font-mono text-xs border border-gray-300 dark:border-gray-600 rounded-lg p-3 focus:outline-none focus:ring-2 focus:ring-gray-300 resize-y dark:bg-gray-700 dark:text-gray-100 dark:placeholder-gray-500"
        />

        {result && <p className="text-sm text-green-600 dark:text-green-400">{result}</p>}
        {error && <p className="text-sm text-red-500 dark:text-red-400">{error}</p>}

        <div className="flex gap-2 justify-end">
          <button
            onClick={onClose}
            className="px-4 py-1.5 text-sm text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 rounded"
          >
            Cancel
          </button>
          <button
            onClick={() => importConfig.mutate()}
            disabled={!json.trim() || importConfig.isPending}
            className="px-4 py-1.5 bg-gray-700 dark:bg-gray-600 text-white text-sm rounded hover:bg-gray-800 dark:hover:bg-gray-500 disabled:opacity-40"
          >
            {importConfig.isPending ? "Importing…" : "Import"}
          </button>
        </div>
      </div>
    </div>
  );
}

// ── User Section ─────────────────────────────────────────────────────────────

function UserSection({ user }: { user: User }) {
  const qc = useQueryClient();
  const [editingName, setEditingName] = useState(false);
  const [nameInput, setNameInput] = useState(user.name);
  const [editingMedId, setEditingMedId] = useState<number | null>(null);
  const [medNameInput, setMedNameInput] = useState("");
  const [newMedName, setNewMedName] = useState("");
  const [newItemName, setNewItemName] = useState("");
  const [confirmDelete, setConfirmDelete] = useState(false);

  const { data: medications = [] } = useQuery({
    queryKey: ["medications", user.id],
    queryFn: () => medicationsApi.list(user.id),
  });

  const { data: customDefs = [] } = useQuery({
    queryKey: ["custom-item-defs", user.id],
    queryFn: () => customItemsApi.list(user.id),
  });

  const updateUser = useMutation({
    mutationFn: (name: string) => usersApi.update(user.id, name),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["users"] });
      setEditingName(false);
    },
  });

  const deleteUser = useMutation({
    mutationFn: () => usersApi.delete(user.id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["users"] }),
  });

  const addMed = useMutation({
    mutationFn: (name: string) => medicationsApi.create(user.id, name),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["medications", user.id] });
      setNewMedName("");
    },
  });

  const renameMed = useMutation({
    mutationFn: ({ medId, name }: { medId: number; name: string }) =>
      medicationsApi.update(user.id, medId, { name }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["medications", user.id] });
      setEditingMedId(null);
    },
  });

  const toggleMed = useMutation({
    mutationFn: (med: Medication) =>
      medicationsApi.update(user.id, med.id, { is_active: !med.is_active }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["medications", user.id] }),
  });

  const addItem = useMutation({
    mutationFn: (name: string) => customItemsApi.create(user.id, name),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["custom-item-defs", user.id] });
      setNewItemName("");
    },
  });

  const toggleItem = useMutation({
    mutationFn: (def: CustomItemDefinition) =>
      customItemsApi.update(user.id, def.id, { is_active: !def.is_active }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["custom-item-defs", user.id] }),
  });

  return (
    <div className="border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 rounded-xl p-4 space-y-4">
      {/* User name + actions */}
      <div className="flex items-center gap-2">
        {editingName ? (
          <>
            <input
              autoFocus
              value={nameInput}
              onChange={(e) => setNameInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") updateUser.mutate(nameInput);
                if (e.key === "Escape") setEditingName(false);
              }}
              className="border border-gray-300 dark:border-gray-600 rounded px-2 py-1 text-sm flex-1 dark:bg-gray-700 dark:text-gray-100"
            />
            <button
              onClick={() => updateUser.mutate(nameInput)}
              className="text-sm px-2 py-1 bg-blue-500 text-white rounded"
            >
              Save
            </button>
            <button
              onClick={() => setEditingName(false)}
              className="text-sm px-2 py-1 text-gray-500 dark:text-gray-400"
            >
              Cancel
            </button>
          </>
        ) : (
          <>
            <span className="font-semibold text-gray-800 dark:text-gray-100 flex-1">{user.name}</span>
            <button
              onClick={() => { setNameInput(user.name); setEditingName(true); setConfirmDelete(false); }}
              className="text-xs text-blue-500 hover:underline"
            >
              Edit
            </button>
            {confirmDelete ? (
              <>
                <span className="text-xs text-gray-500 dark:text-gray-400">Delete all data?</span>
                <button
                  onClick={() => deleteUser.mutate()}
                  className="text-xs px-2 py-0.5 bg-red-500 text-white rounded hover:bg-red-600"
                >
                  Confirm
                </button>
                <button
                  onClick={() => setConfirmDelete(false)}
                  className="text-xs text-gray-500 dark:text-gray-400 hover:underline"
                >
                  Cancel
                </button>
              </>
            ) : (
              <button
                onClick={() => { setConfirmDelete(true); setEditingName(false); }}
                className="text-xs text-red-400 hover:text-red-600 hover:underline"
              >
                Delete
              </button>
            )}
          </>
        )}
      </div>

      {/* Medications */}
      <div>
        <h3 className="text-xs font-semibold uppercase tracking-wide text-gray-500 dark:text-gray-400 mb-2">
          Medications
        </h3>
        <ul className="space-y-1 mb-2">
          {medications.map((med) => (
            <li key={med.id} className="flex items-center gap-2 text-sm">
              {editingMedId === med.id ? (
                <>
                  <input
                    autoFocus
                    value={medNameInput}
                    onChange={(e) => setMedNameInput(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === "Enter" && medNameInput.trim()) renameMed.mutate({ medId: med.id, name: medNameInput.trim() });
                      if (e.key === "Escape") setEditingMedId(null);
                    }}
                    className="flex-1 border border-gray-300 dark:border-gray-600 rounded px-2 py-0.5 text-sm dark:bg-gray-700 dark:text-gray-100"
                  />
                  <button
                    onClick={() => medNameInput.trim() && renameMed.mutate({ medId: med.id, name: medNameInput.trim() })}
                    className="text-xs px-2 py-0.5 bg-blue-500 text-white rounded"
                  >
                    Save
                  </button>
                  <button
                    onClick={() => setEditingMedId(null)}
                    className="text-xs text-gray-500 dark:text-gray-400"
                  >
                    Cancel
                  </button>
                </>
              ) : (
                <>
                  <span className={`flex-1 ${med.is_active ? "text-gray-800 dark:text-gray-200" : "line-through text-gray-400 dark:text-gray-500"}`}>
                    {med.name}
                  </span>
                  <button
                    onClick={() => { setMedNameInput(med.name); setEditingMedId(med.id); }}
                    className="text-xs text-blue-500 hover:underline"
                  >
                    Edit
                  </button>
                  <button
                    onClick={() => toggleMed.mutate(med)}
                    className={`text-xs px-2 py-0.5 rounded ${
                      med.is_active
                        ? "bg-red-50 text-red-500 hover:bg-red-100 dark:bg-red-900/30 dark:text-red-400 dark:hover:bg-red-900/50"
                        : "bg-green-50 text-green-600 hover:bg-green-100 dark:bg-green-900/30 dark:text-green-400 dark:hover:bg-green-900/50"
                    }`}
                  >
                    {med.is_active ? "Deactivate" : "Reactivate"}
                  </button>
                </>
              )}
            </li>
          ))}
        </ul>
        <div className="flex gap-2">
          <input
            type="text"
            value={newMedName}
            onChange={(e) => setNewMedName(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && newMedName.trim() && addMed.mutate(newMedName.trim())}
            placeholder="Add medication..."
            className="flex-1 text-sm border border-gray-300 dark:border-gray-600 rounded px-2 py-1 focus:outline-none focus:ring-1 focus:ring-blue-300 dark:bg-gray-700 dark:text-gray-100 dark:placeholder-gray-500"
          />
          <button
            onClick={() => newMedName.trim() && addMed.mutate(newMedName.trim())}
            disabled={!newMedName.trim()}
            className="text-sm px-3 py-1 bg-blue-500 text-white rounded hover:bg-blue-600 disabled:opacity-40"
          >
            Add
          </button>
        </div>
      </div>

      {/* Other */}
      <div>
        <h3 className="text-xs font-semibold uppercase tracking-wide text-gray-500 dark:text-gray-400 mb-2">
          Other
        </h3>
        <ul className="space-y-1 mb-2">
          {customDefs.map((def) => (
            <li key={def.id} className="flex items-center justify-between gap-2 text-sm">
              <span className={def.is_active ? "text-gray-800 dark:text-gray-200" : "line-through text-gray-400 dark:text-gray-500"}>
                {def.name}
              </span>
              <button
                onClick={() => toggleItem.mutate(def)}
                className={`text-xs px-2 py-0.5 rounded ${
                  def.is_active
                    ? "bg-red-50 text-red-500 hover:bg-red-100 dark:bg-red-900/30 dark:text-red-400 dark:hover:bg-red-900/50"
                    : "bg-green-50 text-green-600 hover:bg-green-100 dark:bg-green-900/30 dark:text-green-400 dark:hover:bg-green-900/50"
                }`}
              >
                {def.is_active ? "Deactivate" : "Reactivate"}
              </button>
            </li>
          ))}
        </ul>
        <div className="flex gap-2">
          <input
            type="text"
            value={newItemName}
            onChange={(e) => setNewItemName(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && newItemName.trim() && addItem.mutate(newItemName.trim())}
            placeholder="Add custom item..."
            className="flex-1 text-sm border border-gray-300 dark:border-gray-600 rounded px-2 py-1 focus:outline-none focus:ring-1 focus:ring-purple-300 dark:bg-gray-700 dark:text-gray-100 dark:placeholder-gray-500"
          />
          <button
            onClick={() => newItemName.trim() && addItem.mutate(newItemName.trim())}
            disabled={!newItemName.trim()}
            className="text-sm px-3 py-1 bg-purple-500 text-white rounded hover:bg-purple-600 disabled:opacity-40"
          >
            Add
          </button>
        </div>
      </div>
    </div>
  );
}

// ── Theme Selector ────────────────────────────────────────────────────────────

type Theme = "light" | "dark" | "system";

function applyTheme(theme: Theme) {
  if (theme === "dark") {
    document.documentElement.classList.add("dark");
    localStorage.setItem("theme", "dark");
  } else if (theme === "light") {
    document.documentElement.classList.remove("dark");
    localStorage.setItem("theme", "light");
  } else {
    localStorage.removeItem("theme");
    const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    document.documentElement.classList.toggle("dark", prefersDark);
  }
}

function getStoredTheme(): Theme {
  const stored = localStorage.getItem("theme");
  if (stored === "dark" || stored === "light") return stored;
  return "system";
}

function ThemeSelector() {
  const [theme, setTheme] = useState<Theme>(getStoredTheme);

  function handleChange(next: Theme) {
    setTheme(next);
    applyTheme(next);
  }

  const options: { value: Theme; label: string; icon: string }[] = [
    { value: "light", label: "Light", icon: "☀️" },
    { value: "dark", label: "Dark", icon: "🌙" },
    { value: "system", label: "System", icon: "💻" },
  ];

  return (
    <div>
      <h2 className="text-sm font-semibold uppercase tracking-wide text-gray-700 dark:text-gray-300 mb-3">
        Appearance
      </h2>
      <div className="flex gap-2">
        {options.map((opt) => (
          <button
            key={opt.value}
            onClick={() => handleChange(opt.value)}
            className={`flex-1 flex flex-col items-center gap-1 py-2.5 rounded-xl border text-sm transition-colors ${
              theme === opt.value
                ? "border-blue-500 bg-blue-50 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400 font-semibold"
                : "border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-700"
            }`}
          >
            <span className="text-xl">{opt.icon}</span>
            {opt.label}
          </button>
        ))}
      </div>
    </div>
  );
}

// ── Config Page ──────────────────────────────────────────────────────────────

function AddUserDialog({ onClose, onAdd }: { onClose: () => void; onAdd: (name: string) => void }) {
  const [name, setName] = useState("");

  function handleAdd() {
    if (name.trim()) {
      onAdd(name.trim());
      onClose();
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div className="absolute inset-0 bg-black/50" onClick={onClose} />
      <div className="relative z-10 w-full max-w-sm bg-white dark:bg-gray-800 rounded-2xl shadow-xl p-6 flex flex-col gap-4">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-semibold text-gray-800 dark:text-gray-100">Add User</h2>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-200 text-xl leading-none">✕</button>
        </div>
        <input
          autoFocus
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleAdd()}
          placeholder="User name"
          className="border border-gray-300 dark:border-gray-600 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-300 dark:bg-gray-700 dark:text-gray-100 dark:placeholder-gray-500"
        />
        <div className="flex gap-2 justify-end">
          <button onClick={onClose} className="px-4 py-1.5 text-sm text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 rounded">
            Cancel
          </button>
          <button
            onClick={handleAdd}
            disabled={!name.trim()}
            className="px-4 py-1.5 bg-blue-500 text-white text-sm rounded hover:bg-blue-600 disabled:opacity-40"
          >
            Add
          </button>
        </div>
      </div>
    </div>
  );
}

export function ConfigPage() {
  const qc = useQueryClient();
  const [showAddUser, setShowAddUser] = useState(false);
  const [showImport, setShowImport] = useState(false);

  const { data: users = [] } = useQuery({
    queryKey: ["users"],
    queryFn: () => usersApi.list(),
  });

  const addUser = useMutation({
    mutationFn: (name: string) => usersApi.create(name),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["users"] }),
  });

  return (
    <>
      {showImport && (
        <ImportDialog
          onClose={() => setShowImport(false)}
          onImported={() => {
            qc.invalidateQueries({ queryKey: ["users"] });
          }}
        />
      )}
      {showAddUser && (
        <AddUserDialog
          onClose={() => setShowAddUser(false)}
          onAdd={(name) => addUser.mutate(name)}
        />
      )}

      <div className="space-y-6">
        {/* Header row */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <h2 className="text-sm font-semibold uppercase tracking-wide text-gray-700 dark:text-gray-300">
              Users
            </h2>
            <button
              onClick={() => setShowAddUser(true)}
              className="text-sm px-3 py-1 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
            >
              + Add User
            </button>
          </div>
          <button
            onClick={() => setShowImport(true)}
            className="text-sm px-3 py-1.5 border border-gray-300 dark:border-gray-600 rounded-lg text-gray-600 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
          >
            📥 Import Config
          </button>
        </div>

        {/* Users */}
        <div className="space-y-4">
          {users.map((u) => (
            <UserSection key={u.id} user={u} />
          ))}
        </div>

        <ThemeSelector />

        <VersionDisplay />
      </div>
    </>
  );
}

function VersionDisplay() {
  const { data } = useQuery({
    queryKey: ["version"],
    queryFn: () => versionApi.get(),
    staleTime: Infinity,
  });

  return (
    <p className="text-center text-xs text-gray-400 dark:text-gray-600">
      Wellness Tracker | Frontend: v{__APP_VERSION__} | Backend: {data ? `v${data.version}` : "…"}
    </p>
  );
}
