import { useState } from "react";
import { Routes, Route, NavLink, useLocation, useNavigate } from "react-router";
import { useQuery } from "@tanstack/react-query";
import { usersApi } from "./api/users";
import { DailyPage } from "./pages/DailyPage";
import { HistoryPage } from "./pages/HistoryPage";
import { ConfigPage } from "./pages/ConfigPage";
import type { User } from "./types";

export function App() {
  const { data: users = [], isLoading } = useQuery({
    queryKey: ["users"],
    queryFn: () => usersApi.list(),
  });

  const [selectedUser, setSelectedUser] = useState<User | null>(null);
  const location = useLocation();
  const navigate = useNavigate();

  const activeUser =
    selectedUser && users.find((u) => u.id === selectedUser.id)
      ? selectedUser
      : users[0] ?? null;

  const isConfig = location.pathname === "/settings";

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-screen text-gray-400 dark:bg-gray-900">
        Loading...
      </div>
    );
  }

  return (
    <div className="flex flex-col min-h-screen bg-gray-50 dark:bg-gray-900">

      {/* ── Single top bar ── */}
      <header className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 px-3 py-2 flex items-center gap-2">

        {/* Title */}
        <span className="text-sm font-bold text-gray-800 dark:text-gray-100 shrink-0 mr-1">
          Wellness Tracker
        </span>

        {/* User pills — scrollable, fills available space */}
        <div className="flex-1 overflow-x-auto min-w-0">
          <div className="flex gap-1">
            {users.map((u) => (
              <button
                key={u.id}
                onClick={() => { setSelectedUser(u); if (isConfig) navigate("/"); }}
                className={`whitespace-nowrap px-3 py-1 rounded-full text-sm transition-colors shrink-0 ${
                  activeUser?.id === u.id && !isConfig
                    ? "bg-blue-500 text-white font-semibold"
                    : "bg-gray-100 text-gray-600 hover:bg-gray-200 dark:bg-gray-700 dark:text-gray-300 dark:hover:bg-gray-600"
                }`}
              >
                {u.name}
              </button>
            ))}
          </div>
        </div>

        {/* Right controls */}
        <div className="flex items-center shrink-0">
          <NavLink
            to="/"
            end
            title="Entry"
            className={({ isActive }) =>
              `p-1.5 text-xl leading-none transition-colors ${
                isActive
                  ? "text-blue-500"
                  : "text-gray-500 hover:text-gray-800 dark:text-gray-400 dark:hover:text-gray-100"
              }`
            }
          >
            📝
          </NavLink>
          <NavLink
            to="/history"
            title="History"
            className={({ isActive }) =>
              `p-1.5 text-xl leading-none transition-colors ${
                isActive
                  ? "text-blue-500"
                  : "text-gray-500 hover:text-gray-800 dark:text-gray-400 dark:hover:text-gray-100"
              }`
            }
          >
            📊
          </NavLink>
          <NavLink
            to="/settings"
            title="Settings"
            className={({ isActive }) =>
              `p-1.5 text-lg leading-none transition-colors ${
                isActive
                  ? "text-blue-500"
                  : "text-gray-500 hover:text-gray-800 dark:text-gray-400 dark:hover:text-gray-100"
              }`
            }
          >
            ⚙️
          </NavLink>
        </div>
      </header>

      {/* ── Main content ── */}
      <main className="flex-1 px-4 py-5 max-w-2xl w-full mx-auto">
        {users.length === 0 && !isConfig ? (
          <div className="text-center py-12 space-y-2">
            <p className="text-gray-500 dark:text-gray-400">No users yet.</p>
            <p className="text-sm text-gray-400 dark:text-gray-500">
              Tap ⚙️ to add your first user.
            </p>
          </div>
        ) : (
          <Routes>
            <Route
              path="/"
              element={
                activeUser ? (
                  <DailyPage user={activeUser} />
                ) : (
                  <p className="text-gray-400 dark:text-gray-500 text-sm">Select or create a user.</p>
                )
              }
            />
            <Route
              path="/history"
              element={
                activeUser ? (
                  <HistoryPage user={activeUser} />
                ) : (
                  <p className="text-gray-400 dark:text-gray-500 text-sm">Select or create a user.</p>
                )
              }
            />
            <Route path="/settings" element={<ConfigPage />} />
          </Routes>
        )}
      </main>
    </div>
  );
}
