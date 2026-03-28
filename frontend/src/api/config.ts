import { api } from "./client";

export interface ConfigMedication { name: string; is_active?: boolean }
export interface ConfigCustomItem { name: string; is_active?: boolean }
export interface ConfigUser {
  name: string;
  medications?: ConfigMedication[];
  custom_items?: ConfigCustomItem[];
}
export interface ConfigFamily { name: string; users?: ConfigUser[] }
export interface ConfigImport { families: ConfigFamily[] }
export interface ConfigImportResult {
  families: number;
  users: number;
  medications: number;
  custom_items: number;
}

export const configApi = {
  import: (data: ConfigImport) =>
    api.post<ConfigImportResult>("/api/config/import", data),
};
