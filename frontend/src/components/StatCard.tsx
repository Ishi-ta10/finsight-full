"use client";

import type { LucideIcon } from "lucide-react";
import { useCountUp } from "@/lib/useCountUp";

type Accent = "indigo" | "emerald" | "rose" | "amber" | "sky";

interface StatCardProps {
  label: string;
  value: number;
  icon: LucideIcon;
  accent?: Accent;
  format?: (v: number) => string;
  subtext?: string;
  trend?: { value: string; positive?: boolean };
}

const ACCENTS: Record<Accent, string> = {
  indigo: "bg-indigo-50 text-indigo-600",
  emerald: "bg-emerald-50 text-emerald-600",
  rose: "bg-rose-50 text-rose-600",
  amber: "bg-amber-50 text-amber-600",
  sky: "bg-sky-50 text-sky-600",
};

export function StatCard({
  label,
  value,
  icon: Icon,
  accent = "indigo",
  format,
  subtext,
  trend,
}: StatCardProps) {
  const animated = useCountUp(value);
  const display = format ? format(animated) : Math.round(animated).toLocaleString();

  return (
    <div className="group rounded-2xl border border-slate-200/70 bg-white p-5 shadow-sm transition-all duration-200 hover:-translate-y-0.5 hover:shadow-md">
      <div className="flex items-center justify-between">
        <span className={`inline-flex h-10 w-10 items-center justify-center rounded-xl ${ACCENTS[accent]}`}>
          <Icon size={20} />
        </span>
        {trend && (
          <span
            className={`rounded-full px-2 py-0.5 text-xs font-medium ${
              trend.positive
                ? "bg-emerald-50 text-emerald-600"
                : "bg-rose-50 text-rose-600"
            }`}
          >
            {trend.value}
          </span>
        )}
      </div>
      <p className="mt-4 truncate text-sm text-slate-500">{label}</p>
      <p className="mt-1 text-2xl font-semibold tracking-tight text-slate-900 tabular-nums">
        {display}
      </p>
      {subtext && <p className="mt-1 truncate text-xs text-slate-400">{subtext}</p>}
    </div>
  );
}

export default StatCard;
