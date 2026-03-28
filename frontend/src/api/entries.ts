import { api } from "./client";
import type {
  DailyEntry,
  MedicationLog,
  CustomItemLog,
  Mood,
  ActivityLevel,
  SleepQuality,
} from "../types";

export const entriesApi = {
  get: (userId: number, date: string) =>
    api.get<DailyEntry | null>(`/api/users/${userId}/entries?entry_date=${date}`),

  create: (
    userId: number,
    data: { date: string; mood?: Mood; activity_level?: ActivityLevel; sleep_quality?: SleepQuality; journal?: string }
  ) => api.post<DailyEntry>(`/api/users/${userId}/entries`, data),

  update: (
    userId: number,
    date: string,
    data: { mood?: Mood; activity_level?: ActivityLevel; sleep_quality?: SleepQuality; journal?: string }
  ) => api.patch<DailyEntry>(`/api/users/${userId}/entries/${date}`, data),

  setMedicationTaken: (
    userId: number,
    date: string,
    medicationId: number,
    taken: boolean
  ) =>
    api.patch<MedicationLog>(
      `/api/users/${userId}/entries/${date}/medications/${medicationId}`,
      { taken }
    ),

  addCustomItemLog: (
    userId: number,
    date: string,
    definitionId: number,
    completed: boolean
  ) =>
    api.post<CustomItemLog>(
      `/api/users/${userId}/entries/${date}/custom-items`,
      { custom_item_definition_id: definitionId, completed }
    ),

  updateCustomItemLog: (
    userId: number,
    date: string,
    logId: number,
    completed: boolean
  ) =>
    api.patch<CustomItemLog>(
      `/api/users/${userId}/entries/${date}/custom-items/${logId}`,
      { completed }
    ),

  deleteEntry: (userId: number, date: string) =>
    api.delete<void>(`/api/users/${userId}/entries/${date}`),
};
