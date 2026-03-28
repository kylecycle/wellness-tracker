import type { Medication, MedicationLog } from "../types";

interface Props {
  medications: Medication[];
  logs: MedicationLog[];
  onToggle: (medicationId: number, taken: boolean) => void;
  disabled?: boolean;
}

export function MedicationChecklist({ medications, logs, onToggle, disabled }: Props) {
  if (medications.length === 0) {
    return (
      <p className="text-sm text-gray-400 dark:text-gray-500 italic">No medications configured.</p>
    );
  }

  return (
    <div className="flex flex-wrap gap-2">
      {medications.map((med) => {
        const log = logs.find((l) => l.medication_id === med.id);
        const taken = log?.taken ?? false;
        return (
          <button
            key={med.id}
            onClick={() => onToggle(med.id, !taken)}
            disabled={disabled}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-full text-sm font-medium transition-colors disabled:opacity-50 ${
              taken
                ? "bg-blue-500 text-white"
                : "border border-gray-300 dark:border-gray-600 text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700"
            }`}
          >
            {taken && <span className="text-xs">✓</span>}
            {med.name}
          </button>
        );
      })}
    </div>
  );
}
