import { useState, useCallback, useEffect } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import type { Mood, ActivityLevel, SleepQuality, User } from "../types";
import { entriesApi } from "../api/entries";
import { medicationsApi } from "../api/medications";
import { customItemsApi } from "../api/customItems";
import { MoodSelector } from "../components/MoodSelector";
import { ActivitySelector } from "../components/ActivitySelector";
import { SleepSelector } from "../components/SleepSelector";
import { MedicationChecklist } from "../components/MedicationChecklist";
import { CustomItemList } from "../components/CustomItemList";
import { JournalInput } from "../components/JournalInput";

function todayStr() {
  return new Date().toISOString().slice(0, 10);
}

interface AddDialogProps {
  title: string;
  placeholder: string;
  onAdd: (name: string) => void;
  onClose: () => void;
}

function AddDialog({ title, placeholder, onAdd, onClose }: AddDialogProps) {
  const [name, setName] = useState("");

  function handleAdd() {
    const trimmed = name.trim();
    if (!trimmed) return;
    onAdd(trimmed);
    onClose();
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div className="absolute inset-0 bg-black/50" onClick={onClose} />
      <div className="relative z-10 w-full max-w-sm bg-white dark:bg-gray-800 rounded-2xl shadow-xl p-6 flex flex-col gap-4">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-semibold text-gray-800 dark:text-gray-100">{title}</h2>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-200 text-xl leading-none">✕</button>
        </div>
        <input
          autoFocus
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          onKeyDown={(e) => { if (e.key === "Enter") handleAdd(); if (e.key === "Escape") onClose(); }}
          placeholder={placeholder}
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

interface Props {
  user: User;
}

export function DailyPage({ user }: Props) {
  const [selectedDate, setSelectedDate] = useState(todayStr);
  const [journalText, setJournalText] = useState("");
  const [showAddMed, setShowAddMed] = useState(false);
  const [showAddItem, setShowAddItem] = useState(false);
  const qc = useQueryClient();

  const entryKey = ["entry", user.id, selectedDate];
  const medsKey = ["medications", user.id];
  const defsKey = ["custom-item-defs", user.id];

  const { data: entry, isLoading: entryLoading } = useQuery({
    queryKey: entryKey,
    queryFn: () => entriesApi.get(user.id, selectedDate),
  });

  useEffect(() => {
    setJournalText(entry?.journal ?? "");
  }, [entry?.journal, selectedDate]);

  const { data: medications = [] } = useQuery({
    queryKey: medsKey,
    queryFn: () => medicationsApi.list(user.id, true),
  });

  const { data: customDefs = [] } = useQuery({
    queryKey: defsKey,
    queryFn: () => customItemsApi.list(user.id, true),
  });

  const ensureEntry = useCallback(async () => {
    if (entry) return entry;
    const created = await entriesApi.create(user.id, { date: selectedDate });
    qc.setQueryData(entryKey, created);
    return created;
  }, [entry, user.id, selectedDate, qc, entryKey]);

  const updateEntry = useMutation({
    mutationFn: (data: { mood?: Mood; activity_level?: ActivityLevel; sleep_quality?: SleepQuality; journal?: string }) =>
      entriesApi.update(user.id, selectedDate, data),
    onSuccess: (updated) => qc.setQueryData(entryKey, updated),
  });

  const setMedTaken = useMutation({
    mutationFn: async ({ medId, taken }: { medId: number; taken: boolean }) => {
      await ensureEntry();
      return entriesApi.setMedicationTaken(user.id, selectedDate, medId, taken);
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: entryKey }),
  });

  const toggleCustomItem = useMutation({
    mutationFn: async ({ defId, logId, completed }: { defId: number; logId: number | null; completed: boolean }) => {
      await ensureEntry();
      if (logId !== null) return entriesApi.updateCustomItemLog(user.id, selectedDate, logId, completed);
      return entriesApi.addCustomItemLog(user.id, selectedDate, defId, completed);
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: entryKey }),
  });

  const addMedication = useMutation({
    mutationFn: (name: string) => medicationsApi.create(user.id, name),
    onSuccess: () => qc.invalidateQueries({ queryKey: medsKey }),
  });

  const addCustomItem = useMutation({
    mutationFn: async (name: string) => {
      const def = await customItemsApi.create(user.id, name);
      await ensureEntry();
      await entriesApi.addCustomItemLog(user.id, selectedDate, def.id, false);
      return def;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: defsKey });
      qc.invalidateQueries({ queryKey: entryKey });
    },
  });

  const isMutating = updateEntry.isPending || setMedTaken.isPending || toggleCustomItem.isPending;

  async function handleMoodChange(mood: Mood) {
    await ensureEntry();
    updateEntry.mutate({ mood });
  }

  async function handleActivityChange(level: ActivityLevel) {
    await ensureEntry();
    updateEntry.mutate({ activity_level: level });
  }

  async function handleSleepChange(level: SleepQuality) {
    await ensureEntry();
    updateEntry.mutate({ sleep_quality: level });
  }

  async function handleJournalBlur() {
    if (journalText !== (entry?.journal ?? "")) {
      await ensureEntry();
      updateEntry.mutate({ journal: journalText });
    }
  }

  const currentMood = entry?.mood ?? null;
  const currentActivity = entry?.activity_level ?? null;
  const currentSleep = entry?.sleep_quality ?? null;

  return (
    <div className="space-y-6">
      {showAddMed && (
        <AddDialog
          title="Add Medication"
          placeholder="Medication name"
          onAdd={(name) => addMedication.mutate(name)}
          onClose={() => setShowAddMed(false)}
        />
      )}
      {showAddItem && (
        <AddDialog
          title="Add Other Item"
          placeholder="Item name"
          onAdd={(name) => addCustomItem.mutate(name)}
          onClose={() => setShowAddItem(false)}
        />
      )}

      {/* Date selector */}
      <div className="flex items-center gap-2">
        <button
          onClick={() => {
            const d = new Date(selectedDate + "T00:00:00");
            d.setDate(d.getDate() - 1);
            setSelectedDate(d.toISOString().slice(0, 10));
          }}
          className="px-2 py-1 rounded border border-gray-300 dark:border-gray-600 text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 text-sm"
        >
          ‹
        </button>
        <input
          type="date"
          value={selectedDate}
          onChange={(e) => setSelectedDate(e.target.value)}
          className="border border-gray-300 rounded px-2 py-1 text-sm focus:outline-none focus:ring-2 focus:ring-blue-300 dark:bg-gray-700 dark:border-gray-600 dark:text-gray-100"
        />
        <button
          onClick={() => {
            const d = new Date(selectedDate + "T00:00:00");
            d.setDate(d.getDate() + 1);
            setSelectedDate(d.toISOString().slice(0, 10));
          }}
          className="px-2 py-1 rounded border border-gray-300 dark:border-gray-600 text-gray-600 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 text-sm"
        >
          ›
        </button>
      </div>

      {entryLoading ? (
        <p className="text-sm text-gray-400 dark:text-gray-500">Loading...</p>
      ) : (
        <>
          {/* Medications */}
          <section>
            <div className="flex items-center gap-2 mb-2">
              <h2 className="text-sm font-semibold text-gray-700 dark:text-gray-300 uppercase tracking-wide">
                Medications
              </h2>
              <button
                onClick={() => setShowAddMed(true)}
                className="text-gray-400 hover:text-blue-500 dark:hover:text-blue-400 text-lg leading-none transition-colors"
                title="Add medication"
              >
                ＋
              </button>
            </div>
            <MedicationChecklist
              medications={medications}
              logs={entry?.medication_logs ?? []}
              onToggle={(medId, taken) => setMedTaken.mutate({ medId, taken })}
              disabled={isMutating}
            />
          </section>

          {/* Other */}
          <section>
            <div className="flex items-center gap-2 mb-2">
              <h2 className="text-sm font-semibold text-gray-700 dark:text-gray-300 uppercase tracking-wide">
                Other
              </h2>
              <button
                onClick={() => setShowAddItem(true)}
                className="text-gray-400 hover:text-purple-500 dark:hover:text-purple-400 text-lg leading-none transition-colors"
                title="Add other item"
              >
                ＋
              </button>
            </div>
            <CustomItemList
              definitions={customDefs}
              logs={entry?.custom_item_logs ?? []}
              onToggle={(defId, logId, completed) =>
                toggleCustomItem.mutate({ defId, logId, completed })
              }
              disabled={isMutating}
            />
          </section>

          {/* Activity */}
          <section>
            <h2 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2 uppercase tracking-wide">
              Activity
            </h2>
            <ActivitySelector value={currentActivity} onChange={handleActivityChange} />
          </section>

          {/* Sleep */}
          <section>
            <h2 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2 uppercase tracking-wide">
              Sleep
            </h2>
            <SleepSelector value={currentSleep} onChange={handleSleepChange} />
          </section>

          {/* Mood */}
          <section>
            <h2 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2 uppercase tracking-wide">
              Mood
            </h2>
            <MoodSelector value={currentMood} onChange={handleMoodChange} />
          </section>

          {/* Journal */}
          <section>
            <h2 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2 uppercase tracking-wide">
              Journal
            </h2>
            <JournalInput
              value={journalText}
              onChange={setJournalText}
              onBlur={handleJournalBlur}
              disabled={isMutating}
            />
          </section>
        </>
      )}
    </div>
  );
}
