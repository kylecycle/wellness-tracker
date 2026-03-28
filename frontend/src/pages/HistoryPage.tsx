import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import type { User, Mood, ActivityLevel } from "../types";
import { historyApi } from "../api/history";

const SLEEP_ICONS: Record<string, string> = {
  VERY_POOR: "😵",
  POOR: "😞",
  FAIR: "😐",
  GOOD: "🙂",
  EXCELLENT: "😄",
};

const SLEEP_LABELS: Record<string, string> = {
  VERY_POOR: "😵 Terrible",
  POOR: "😞 Poor",
  FAIR: "😐 Fair",
  GOOD: "🙂 Good",
  EXCELLENT: "😄 Excellent",
};

const MOOD_ICONS: Record<Mood, string> = {
  VERY_SICK: "😵",
  SICK: "😞",
  NEUTRAL: "😐",
  HAPPY: "🙂",
  VERY_HAPPY: "😄",
};

const MOOD_LABELS: Record<Mood, string> = {
  VERY_SICK: "😵 Rotten",
  SICK: "😞 Bad",
  NEUTRAL: "😐 Neutral",
  HAPPY: "🙂 Ok",
  VERY_HAPPY: "😄 Good",
};

const ACTIVITY_ICONS: Record<ActivityLevel, string> = {
  VERY_LAZY: "😵",
  LAZY: "😞",
  NORMAL: "😐",
  ACTIVE: "🙂",
  VERY_ACTIVE: "😄",
};

const ACTIVITY_LABELS: Record<ActivityLevel, string> = {
  VERY_LAZY: "😵 Very lazy",
  LAZY: "😞 Lazy",
  NORMAL: "😐 Normal",
  ACTIVE: "🙂 Active",
  VERY_ACTIVE: "😄 Very active",
};

function avgLabel(avg: number | null): string {
  if (avg === null) return "—";
  const rounded = Math.round(avg);
  const moodKeys: Mood[] = ["VERY_SICK", "SICK", "NEUTRAL", "HAPPY", "VERY_HAPPY"];
  return `${MOOD_ICONS[moodKeys[rounded - 1]] ?? "?"} ${avg.toFixed(1)}`;
}

function activityAvgLabel(avg: number | null): string {
  if (avg === null) return "—";
  const rounded = Math.round(avg);
  const actKeys: ActivityLevel[] = ["VERY_LAZY", "LAZY", "NORMAL", "ACTIVE", "VERY_ACTIVE"];
  return `${ACTIVITY_ICONS[actKeys[rounded - 1]] ?? "?"} ${avg.toFixed(1)}`;
}

function sleepAvgLabel(avg: number | null): string {
  if (avg === null) return "—";
  const rounded = Math.round(avg);
  const sleepKeys = ["VERY_POOR", "POOR", "FAIR", "GOOD", "EXCELLENT"] as const;
  return `${SLEEP_ICONS[sleepKeys[rounded - 1]] ?? "?"} ${avg.toFixed(1)}`;
}

type View = "daily" | "weekly" | "monthly";

interface Props {
  user: User;
}

export function HistoryPage({ user }: Props) {
  const [view, setView] = useState<View>("daily");
  const today = new Date();
  const [year, setYear] = useState(today.getFullYear());
  const [month, setMonth] = useState(today.getMonth() + 1);
  const [rangeStart, setRangeStart] = useState(() => {
    const d = new Date(today);
    d.setDate(d.getDate() - 30);
    return d.toISOString().slice(0, 10);
  });
  const [rangeEnd, setRangeEnd] = useState(today.toISOString().slice(0, 10));

  const dailyQuery = useQuery({
    queryKey: ["history-daily", user.id, rangeStart, rangeEnd],
    queryFn: () => historyApi.daily(user.id, rangeStart, rangeEnd),
    enabled: view === "daily",
  });

  const weeklyQuery = useQuery({
    queryKey: ["history-weekly", user.id, rangeStart, rangeEnd],
    queryFn: () => historyApi.weekly(user.id, rangeStart, rangeEnd),
    enabled: view === "weekly",
  });

  const monthlyQuery = useQuery({
    queryKey: ["history-monthly", user.id, year, month],
    queryFn: () => historyApi.monthly(user.id, year, month),
    enabled: view === "monthly",
  });

  return (
    <div className="space-y-4">
      {/* View tabs */}
      <div className="flex gap-1 bg-gray-100 dark:bg-gray-700 p-1 rounded-lg">
        {(["daily", "weekly", "monthly"] as View[]).map((v) => (
          <button
            key={v}
            onClick={() => setView(v)}
            className={`flex-1 py-1.5 text-sm rounded-md capitalize transition-colors ${
              view === v
                ? "bg-white dark:bg-gray-600 font-semibold shadow-sm dark:text-gray-100"
                : "text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200"
            }`}
          >
            {v}
          </button>
        ))}
      </div>

      {/* Date controls */}
      {view !== "monthly" && (
        <div className="flex gap-3 items-center flex-wrap">
          <label className="text-sm text-gray-600 dark:text-gray-400">
            From{" "}
            <input
              type="date"
              value={rangeStart}
              onChange={(e) => setRangeStart(e.target.value)}
              className="ml-1 border border-gray-300 rounded px-2 py-0.5 text-sm dark:bg-gray-700 dark:border-gray-600 dark:text-gray-100"
            />
          </label>
          <label className="text-sm text-gray-600 dark:text-gray-400">
            To{" "}
            <input
              type="date"
              value={rangeEnd}
              onChange={(e) => setRangeEnd(e.target.value)}
              className="ml-1 border border-gray-300 rounded px-2 py-0.5 text-sm dark:bg-gray-700 dark:border-gray-600 dark:text-gray-100"
            />
          </label>
        </div>
      )}
      {view === "monthly" && (
        <div className="flex gap-3 items-center flex-wrap">
          <label className="text-sm text-gray-600 dark:text-gray-400">
            Year{" "}
            <input
              type="number"
              value={year}
              onChange={(e) => setYear(Number(e.target.value))}
              className="ml-1 w-20 border border-gray-300 rounded px-2 py-0.5 text-sm dark:bg-gray-700 dark:border-gray-600 dark:text-gray-100"
            />
          </label>
          <label className="text-sm text-gray-600 dark:text-gray-400">
            Month{" "}
            <select
              value={month}
              onChange={(e) => setMonth(Number(e.target.value))}
              className="ml-1 border border-gray-300 rounded px-2 py-0.5 text-sm dark:bg-gray-700 dark:border-gray-600 dark:text-gray-100"
            >
              {Array.from({ length: 12 }, (_, i) => (
                <option key={i + 1} value={i + 1}>
                  {new Date(2000, i).toLocaleString("default", { month: "long" })}
                </option>
              ))}
            </select>
          </label>
        </div>
      )}

      {/* Daily view */}
      {view === "daily" && (
        <div className="space-y-3">
          {dailyQuery.isLoading && <p className="text-sm text-gray-400 dark:text-gray-500">Loading...</p>}
          {dailyQuery.data?.length === 0 && (
            <p className="text-sm text-gray-400 dark:text-gray-500 italic">No entries in this range.</p>
          )}
          {dailyQuery.data?.map((item) => (
            <div key={item.date} className="border border-gray-200 dark:border-gray-700 rounded-lg p-3 space-y-2">
              <div className="flex items-center justify-between flex-wrap gap-2">
                <span className="font-medium text-gray-800 dark:text-gray-100">{item.date}</span>
                <div className="flex gap-3 text-sm text-gray-500 dark:text-gray-400 flex-wrap">
                  {item.activity_level && <span>{ACTIVITY_ICONS[item.activity_level]} Activity</span>}
                  {item.sleep_quality && <span>{SLEEP_ICONS[item.sleep_quality]} Sleep</span>}
                  {item.mood && <span>{MOOD_ICONS[item.mood]} Mood</span>}
                </div>
              </div>
              {item.medication_logs.some((l) => l.taken) && (
                <div className="flex flex-wrap gap-1.5">
                  {item.medication_logs.filter((l) => l.taken).map((log) => (
                    <span
                      key={log.id}
                      className="flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-medium bg-blue-500 text-white"
                    >
                      {log.medication_name}
                    </span>
                  ))}
                </div>
              )}
              {item.custom_item_logs.some((l) => l.completed) && (
                <div className="flex flex-wrap gap-1.5">
                  {item.custom_item_logs.filter((l) => l.completed).map((log) => (
                    <span
                      key={log.id}
                      className="flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-medium bg-purple-700 text-white"
                    >
                      {log.custom_item_name}
                    </span>
                  ))}
                </div>
              )}
              {item.journal && (
                <p className="text-sm text-gray-600 dark:text-gray-400 italic truncate">{item.journal}</p>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Weekly view */}
      {view === "weekly" && (
        <div className="overflow-x-auto">
          {weeklyQuery.isLoading && <p className="text-sm text-gray-400 dark:text-gray-500">Loading...</p>}
          {weeklyQuery.data?.length === 0 && (
            <p className="text-sm text-gray-400 dark:text-gray-500 italic">No entries in this range.</p>
          )}
          {weeklyQuery.data && weeklyQuery.data.length > 0 && (
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-gray-500 dark:text-gray-400 border-b dark:border-gray-700">
                  <th className="pb-2 font-medium">Week of</th>
                  <th className="pb-2 font-medium">Avg Mood</th>
                  <th className="pb-2 font-medium">Avg Activity</th>
                  <th className="pb-2 font-medium">Avg Sleep</th>
                </tr>
              </thead>
              <tbody>
                {weeklyQuery.data.map((item) => (
                  <tr key={item.week_start} className="border-b border-gray-100 dark:border-gray-700 dark:text-gray-300">
                    <td className="py-2">{item.week_start}</td>
                    <td className="py-2">{avgLabel(item.avg_mood)}</td>
                    <td className="py-2">{activityAvgLabel(item.avg_activity)}</td>
                    <td className="py-2">{sleepAvgLabel(item.avg_sleep)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}

      {/* Monthly view */}
      {view === "monthly" && (
        <div className="overflow-x-auto">
          {monthlyQuery.isLoading && <p className="text-sm text-gray-400 dark:text-gray-500">Loading...</p>}
          {monthlyQuery.data?.length === 0 && (
            <p className="text-sm text-gray-400 dark:text-gray-500 italic">No entries this month.</p>
          )}
          {monthlyQuery.data && monthlyQuery.data.length > 0 && (
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-gray-500 dark:text-gray-400 border-b dark:border-gray-700">
                  <th className="pb-2 font-medium">Week</th>
                  <th className="pb-2 font-medium">Week of</th>
                  <th className="pb-2 font-medium">Avg Mood</th>
                  <th className="pb-2 font-medium">Avg Activity</th>
                  <th className="pb-2 font-medium">Avg Sleep</th>
                </tr>
              </thead>
              <tbody>
                {monthlyQuery.data.map((item) => (
                  <tr key={item.week_start} className="border-b border-gray-100 dark:border-gray-700 dark:text-gray-300">
                    <td className="py-2">W{item.week_number}</td>
                    <td className="py-2">{item.week_start}</td>
                    <td className="py-2">{avgLabel(item.avg_mood)}</td>
                    <td className="py-2">{activityAvgLabel(item.avg_activity)}</td>
                    <td className="py-2">{sleepAvgLabel(item.avg_sleep)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </div>
  );
}
