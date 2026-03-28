import { api } from "./client";

export const versionApi = {
  get: () => api.get<{ version: string }>("/api/version"),
};
