"use client";

import { useRouter } from "next/navigation";
import { LogOut } from "lucide-react";
import { useAuth } from "@/context/AuthContext";

export function TopBar() {
  const { user, logout } = useAuth();
  const router = useRouter();

  function handleLogout() {
    logout();
    router.replace("/login");
  }

  const name = user?.username ?? "";
  const initials = name ? name.slice(0, 2).toUpperCase() : "U";

  return (
    <header className="flex h-16 shrink-0 items-center justify-between border-b border-slate-200/70 bg-white/80 px-6 backdrop-blur">
      <div>
        <p className="text-sm font-medium text-slate-900">
          Welcome back{name ? `, ${name}` : ""}
        </p>
        <p className="text-xs text-slate-400">Here&apos;s your financial overview</p>
      </div>
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2.5 rounded-full border border-slate-200 py-1 pl-1 pr-3">
          <span className="inline-flex h-7 w-7 items-center justify-center rounded-full bg-gradient-to-br from-indigo-500 to-violet-600 text-xs font-semibold text-white">
            {initials}
          </span>
          <span className="text-sm font-medium text-slate-700">{name || "User"}</span>
        </div>
        <button
          onClick={handleLogout}
          title="Logout"
          aria-label="Logout"
          className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 text-slate-500 transition-colors hover:bg-slate-50 hover:text-rose-600"
        >
          <LogOut size={16} />
        </button>
      </div>
    </header>
  );
}

export default TopBar;
