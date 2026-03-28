import type { Mood } from "../types";

const MOODS: { value: Mood; emoji: string; label: string }[] = [
  { value: "VERY_SICK", emoji: "😵", label: "Rotten" },
  { value: "SICK", emoji: "😞", label: "Bad" },
  { value: "NEUTRAL", emoji: "😐", label: "Neutral" },
  { value: "HAPPY", emoji: "🙂", label: "Ok" },
  { value: "VERY_HAPPY", emoji: "😄", label: "Good" },
];

interface Props {
  value: Mood | null;
  onChange: (mood: Mood) => void;
}

export function MoodSelector({ value, onChange }: Props) {
  return (
    <div className="flex gap-2 justify-around">
      {MOODS.map((m) => (
        <button
          key={m.value}
          onClick={() => onChange(m.value)}
          title={m.label}
          className={`flex flex-col items-center gap-1 p-2 rounded-lg transition-colors ${
            value === m.value
              ? "bg-blue-100 ring-2 ring-blue-400 dark:bg-blue-900/40 dark:ring-blue-500"
              : "hover:bg-gray-100 dark:hover:bg-gray-700"
          }`}
        >
          <span className="text-2xl">{m.emoji}</span>
          <span className="text-xs text-gray-500 dark:text-gray-400">{m.label}</span>
        </button>
      ))}
    </div>
  );
}
