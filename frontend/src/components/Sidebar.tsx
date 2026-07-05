"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  ArrowLeftRight,
  Bot,
  LayoutDashboard,
  LineChart,
  Target,
  Wallet,
} from "lucide-react";

const LINKS = [
  { href: "/dashboard", label: "Overview", icon: LayoutDashboard },
  { href: "/dashboard/transactions", label: "Transactions", icon: ArrowLeftRight },
  { href: "/dashboard/budgets", label: "Budgets", icon: Wallet },
  { href: "/dashboard/goals", label: "Goals", icon: Target },
  { href: "/dashboard/assistant", label: "Assistant", icon: Bot },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="flex h-full w-64 shrink-0 flex-col border-r border-slate-200/70 bg-white">
      <div className="flex items-center gap-2.5 px-6 py-5">
        <span className="inline-flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 text-white shadow-sm">
          <LineChart size={18} />
        </span>
        <span className="text-lg font-semibold tracking-tight text-slate-900">FinSight</span>
      </div>

      <p className="px-6 pb-2 pt-3 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
        Menu
      </p>
      <nav className="flex-1 space-y-1 px-3">
        {LINKS.map(({ href, label, icon: Icon }) => {
          const active =
            href === "/dashboard"
              ? pathname === href
              : pathname.startsWith(href);
          return (
            <Link
              key={href}
              href={href}
              className={`group relative flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all ${
                active
                  ? "bg-indigo-50 text-indigo-700"
                  : "text-slate-600 hover:bg-slate-50 hover:text-slate-900"
              }`}
            >
              {active && (
                <span className="absolute left-0 top-1/2 h-5 w-1 -translate-y-1/2 rounded-r-full bg-indigo-600" />
              )}
              <Icon
                size={18}
                className={active ? "text-indigo-600" : "text-slate-400 group-hover:text-slate-600"}
              />
              {label}
            </Link>
          );
        })}
      </nav>

      <div className="p-4">
        <div className="rounded-xl bg-gradient-to-br from-slate-50 to-indigo-50/60 p-3">
          <p className="text-xs font-semibold text-slate-700">Customer workspace</p>
          <p className="mt-0.5 text-xs text-slate-400">Your data stays private to you.</p>
        </div>
      </div>
    </aside>
  );
}

export default Sidebar;
