import type { SleepQuality } from "../types";

const SLEEP_LEVELS: { value: SleepQuality; emoji: string; label: string }[] = [
  { value: "VERY_POOR", emoji: "😵", label: "Terrible" },
  { value: "POOR",      emoji: "😪", label: "Poor" },
  { value: "FAIR",      emoji: "😴", label: "Fair" },
  { value: "GOOD",      emoji: "🙂", label: "Good" },
  { value: "EXCELLENT", emoji: "😄", label: "Excellent" },
];

interface Props {
  value: SleepQuality | null;
  onChange: (level: SleepQuality) => void;
}

export function SleepSelector({ value, onChange }: Props) {
  return (
    <div className="flex gap-2 justify-around">
      {SLEEP_LEVELS.map((s) => (
        <button
          key={s.value}
          onClick={() => onChange(s.value)}
          title={s.label}
          className={`flex flex-col items-center gap-1 p-2 rounded-lg transition-colors ${
            value === s.value
              ? "bg-indigo-100 ring-2 ring-indigo-400 dark:bg-indigo-900/40 dark:ring-indigo-500"
              : "hover:bg-gray-100 dark:hover:bg-gray-700"
          }`}
        >
          <span className="text-2xl">{s.emoji}</span>
          <span className="text-xs text-gray-500 dark:text-gray-400">{s.label}</span>
        </button>
      ))}
    </div>
  );
}
