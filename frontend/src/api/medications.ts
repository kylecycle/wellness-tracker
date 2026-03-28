import { api } from "./client";
import type { Medication } from "../types";

export const medicationsApi = {
  list: (userId: number, activeOnly = false) =>
    api.get<Medication[]>(
      `/api/users/${userId}/medications?active_only=${activeOnly}`
    ),
  create: (userId: number, name: string) =>
    api.post<Medication>(`/api/users/${userId}/medications`, { name }),
  update: (userId: number, medId: number, data: { name?: string; is_active?: boolean }) =>
    api.patch<Medication>(`/api/users/${userId}/medications/${medId}`, data),
};
