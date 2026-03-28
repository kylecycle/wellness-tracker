import { useState } from "react";
import type { CustomItemDefinition, CustomItemLog } from "../types";

interface Props {
  definitions: CustomItemDefinition[];
  logs: CustomItemLog[];
  onToggle: (definitionId: number, logId: number | null, completed: boolean) => void;
  onAdd?: (name: string) => void;
  disabled?: boolean;
}

export function CustomItemList({ definitions, logs, onToggle, onAdd, disabled }: Props) {
  const [newName, setNewName] = useState("");

  function handleAdd() {
    const trimmed = newName.trim();
    if (!trimmed || !onAdd) return;
    onAdd(trimmed);
    setNewName("");
  }

  return (
    <div className="space-y-3">
      {definitions.length === 0 && (
        <p className="text-sm text-gray-400 dark:text-gray-500 italic">No custom items yet.</p>
      )}
      <div className="flex flex-wrap gap-2">
        {definitions.map((def) => {
          const log = logs.find((l) => l.custom_item_definition_id === def.id);
          const completed = log?.completed ?? false;
          return (
            <button
              key={def.id}
              onClick={() => onToggle(def.id, log?.id ?? null, !completed)}
              disabled={disabled}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full text-sm font-medium transition-colors disabled:opacity-50 ${
                completed
                  ? "bg-purple-700 text-white"
                  : "border border-gray-300 dark:border-gray-600 text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700"
              }`}
            >
              {completed && <span className="text-xs">✓</span>}
              {def.name}
            </button>
          );
        })}
      </div>

      {onAdd && (
        <div className="flex gap-2">
          <input
            type="text"
            value={newName}
            onChange={(e) => setNewName(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleAdd()}
            placeholder="Add custom item..."
            disabled={disabled}
            className="flex-1 text-sm border border-gray-300 dark:border-gray-600 rounded px-2 py-1 focus:outline-none focus:ring-2 focus:ring-purple-300 dark:bg-gray-700 dark:text-gray-100 dark:placeholder-gray-500"
          />
          <button
            onClick={handleAdd}
            disabled={disabled || !newName.trim()}
            className="text-sm px-3 py-1 bg-purple-700 text-white rounded hover:bg-purple-800 disabled:opacity-40"
          >
            Add
          </button>
        </div>
      )}
    </div>
  );
}
