import type { ActivityLevel } from "../types";

const ACTIVITIES: { value: ActivityLevel; emoji: string; label: string }[] = [
  { value: "VERY_LAZY", emoji: "😵", label: "Very lazy" },
  { value: "LAZY", emoji: "😞", label: "Lazy" },
  { value: "NORMAL", emoji: "😐", label: "Normal" },
  { value: "ACTIVE", emoji: "🙂", label: "Active" },
  { value: "VERY_ACTIVE", emoji: "😄", label: "Very active" },
];

interface Props {
  value: ActivityLevel | null;
  onChange: (level: ActivityLevel) => void;
}

export function ActivitySelector({ value, onChange }: Props) {
  return (
    <div className="flex gap-2 justify-around">
      {ACTIVITIES.map((a) => (
        <button
          key={a.value}
          onClick={() => onChange(a.value)}
          title={a.label}
          className={`flex flex-col items-center gap-1 p-2 rounded-lg transition-colors ${
            value === a.value
              ? "bg-green-100 ring-2 ring-green-400 dark:bg-green-900/40 dark:ring-green-500"
              : "hover:bg-gray-100 dark:hover:bg-gray-700"
          }`}
        >
          <span className="text-2xl">{a.emoji}</span>
          <span className="text-xs text-gray-500 dark:text-gray-400">{a.label}</span>
        </button>
      ))}
    </div>
  );
}
