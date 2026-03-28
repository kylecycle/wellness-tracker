import { api } from "./client";
import type { User } from "../types";

export const usersApi = {
  list: () => api.get<User[]>("/api/users"),
  create: (name: string) => api.post<User>("/api/users", { name }),
  update: (id: number, name: string) =>
    api.patch<User>(`/api/users/${id}`, { name }),
  delete: (id: number) => api.delete<void>(`/api/users/${id}`),
};
