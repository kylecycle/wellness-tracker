import { api } from "./client";
import type { CustomItemDefinition } from "../types";

export const customItemsApi = {
  list: (userId: number, activeOnly = false) =>
    api.get<CustomItemDefinition[]>(
      `/api/users/${userId}/custom-item-definitions?active_only=${activeOnly}`
    ),
  create: (userId: number, name: string) =>
    api.post<CustomItemDefinition>(
      `/api/users/${userId}/custom-item-definitions`,
      { name }
    ),
  update: (
    userId: number,
    defId: number,
    data: { name?: string; is_active?: boolean }
  ) =>
    api.patch<CustomItemDefinition>(
      `/api/users/${userId}/custom-item-definitions/${defId}`,
      data
    ),
};
