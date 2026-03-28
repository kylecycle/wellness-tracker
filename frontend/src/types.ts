export type Mood = "VERY_SICK" | "SICK" | "NEUTRAL" | "HAPPY" | "VERY_HAPPY";
export type ActivityLevel =
  | "VERY_LAZY"
  | "LAZY"
  | "NORMAL"
  | "ACTIVE"
  | "VERY_ACTIVE";
export type SleepQuality =
  | "VERY_POOR"
  | "POOR"
  | "FAIR"
  | "GOOD"
  | "EXCELLENT";

export interface User {
  id: number;
  family_id: number;
  name: string;
  created_at: string;
}

export interface Medication {
  id: number;
  user_id: number;
  name: string;
  is_active: boolean;
  created_at: string;
}

export interface MedicationLog {
  id: number;
  daily_entry_id: number;
  medication_id: number;
  medication_name: string;
  taken: boolean;
  created_at: string;
}

export interface CustomItemDefinition {
  id: number;
  user_id: number;
  name: string;
  is_active: boolean;
  created_at: string;
}

export interface CustomItemLog {
  id: number;
  daily_entry_id: number;
  custom_item_definition_id: number;
  custom_item_name: string;
  completed: boolean;
  created_at: string;
}

export interface DailyEntry {
  id: number;
  user_id: number;
  date: string;
  mood: Mood | null;
  activity_level: ActivityLevel | null;
  sleep_quality: SleepQuality | null;
  journal: string | null;
  medication_logs: MedicationLog[];
  custom_item_logs: CustomItemLog[];
  created_at: string;
  updated_at: string;
}

export interface DailyHistoryItem {
  date: string;
  mood: Mood | null;
  activity_level: ActivityLevel | null;
  sleep_quality: SleepQuality | null;
  journal: string | null;
  medication_logs: MedicationLog[];
  custom_item_logs: CustomItemLog[];
}

export interface WeeklyHistoryItem {
  week_start: string;
  avg_mood: number | null;
  avg_activity: number | null;
  avg_sleep: number | null;
}

export interface MonthlyHistoryItem {
  week_number: number;
  week_start: string;
  avg_mood: number | null;
  avg_activity: number | null;
  avg_sleep: number | null;
}
