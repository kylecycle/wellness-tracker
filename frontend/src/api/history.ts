import { api } from "./client";
import type { DailyHistoryItem, WeeklyHistoryItem, MonthlyHistoryItem } from "../types";

export const historyApi = {
  daily: (userId: number, start: string, end: string) =>
    api.get<DailyHistoryItem[]>(
      `/api/users/${userId}/history/daily?start=${start}&end=${end}`
    ),
  weekly: (userId: number, start: string, end: string) =>
    api.get<WeeklyHistoryItem[]>(
      `/api/users/${userId}/history/weekly?start=${start}&end=${end}`
    ),
  monthly: (userId: number, year: number, month: number) =>
    api.get<MonthlyHistoryItem[]>(
      `/api/users/${userId}/history/monthly?year=${year}&month=${month}`
    ),
};
