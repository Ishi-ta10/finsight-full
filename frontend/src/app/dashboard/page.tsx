"use client";

import { useEffect, useMemo, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import Link from "next/link";
import { ArrowUpRight, Landmark, Receipt, Target, Wallet } from "lucide-react";
import { getAccounts, getBudgets, getGoals, getTransactions } from "@/lib/api";
import type { Account, Budget, Goal, Transaction } from "@/lib/types";
import Card from "@/components/Card";
import StatCard from "@/components/StatCard";
import Skeleton from "@/components/Skeleton";
import { formatCurrency } from "@/lib/format";
import { getCategoryVisual } from "@/lib/categories";

type Period = "month" | "3m" | "6m";

function monthsAgo(n: number): Date {
  const d = new Date();
  d.setMonth(d.getMonth() - n);
  d.setHours(0, 0, 0, 0);
  return d;
}

function inPeriod(dateStr: string, period: Period): boolean {
  const d = new Date(dateStr);
  const now = new Date();
  if (period === "month") {
    return d.getFullYear() === now.getFullYear() && d.getMonth() === now.getMonth();
  }
  return d >= monthsAgo(period === "3m" ? 3 : 6);
}

function periodLabel(p: Period): string {
  return p === "month" ? "This month" : p === "3m" ? "Last 3 months" : "Last 6 months";
}

export default function OverviewPage() {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [budgets, setBudgets] = useState<Budget[]>([]);
  const [goals, setGoals] = useState<Goal[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [period, setPeriod] = useState<Period>("month");

  useEffect(() => {
    Promise.all([getAccounts(), getTransactions(), getBudgets(), getGoals()])
      .then(([a, t, b, g]) => {
        setAccounts(a);
        setTransactions(t);
        setBudgets(b);
        setGoals(g);
      })
      .catch(() => setError("Failed to load dashboard data."))
      .finally(() => setLoading(false));
  }, []);

  const totalBalance = useMemo(
    () => accounts.reduce((s, a) => s + parseFloat(a.balance || "0"), 0),
    [accounts],
  );

  const monthTx = useMemo(
    () => transactions.filter((t) => inPeriod(t.transaction_date, "month")),
    [transactions],
  );
  const monthSpend = useMemo(
    () => monthTx.reduce((s, t) => s + parseFloat(t.amount || "0"), 0),
    [monthTx],
  );

  const categoryData = useMemo(() => {
    const totals: Record<string, number> = {};
    transactions
      .filter((t) => inPeriod(t.transaction_date, period))
      .forEach((t) => {
        const c = t.category || "uncategorized";
        totals[c] = (totals[c] || 0) + parseFloat(t.amount || "0");
      });
    return Object.entries(totals)
      .map(([category, total]) => ({ category, total: Number(total.toFixed(2)) }))
      .sort((a, b) => b.total - a.total);
  }, [transactions, period]);

  const topCategories = categoryData.slice(0, 5);
  const maxCategory = topCategories[0]?.total ?? 0;

  const recent = useMemo(
    () =>
      [...transactions]
        .sort((a, b) => b.transaction_date.localeCompare(a.transaction_date))
        .slice(0, 6),
    [transactions],
  );

  const topGoal = goals[0];
  const goalCurrent = topGoal ? parseFloat(topGoal.current_amount || "0") : 0;
  const goalTarget = topGoal ? parseFloat(topGoal.target_amount || "0") : 0;
  const goalPct = goalTarget > 0 ? Math.min((goalCurrent / goalTarget) * 100, 100) : 0;

  if (loading) return <OverviewSkeleton />;
  if (error) {
    return (
      <div className="rounded-2xl border border-rose-200 bg-rose-50 p-6 text-sm text-rose-700">
        {error}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-900">Overview</h1>
          <p className="mt-1 text-sm text-slate-500">
            A snapshot of your accounts, spending, and goals.
          </p>
        </div>
        <PeriodToggle period={period} onChange={setPeriod} />
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          label="Total balance"
          value={totalBalance}
          icon={Landmark}
          accent="indigo"
          format={formatCurrency}
          subtext={`${accounts.length} linked account${accounts.length === 1 ? "" : "s"}`}
        />
        <StatCard
          label="Spent this month"
          value={monthSpend}
          icon={Receipt}
          accent="rose"
          format={formatCurrency}
          subtext={`${monthTx.length} transaction${monthTx.length === 1 ? "" : "s"}`}
        />
        <StatCard
          label="Active budgets"
          value={budgets.length}
          icon={Wallet}
          accent="amber"
          format={(v) => Math.round(v).toString()}
          subtext="Across categories"
        />
        <StatCard
          label={topGoal?.goal_name || "Savings goal"}
          value={goalPct}
          icon={Target}
          accent="emerald"
          format={(v) => `${Math.round(v)}%`}
          subtext={
            topGoal
              ? `${formatCurrency(goalCurrent)} of ${formatCurrency(goalTarget)}`
              : "No goal set"
          }
        />
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2" title="Spending by category" subtitle={periodLabel(period)}>
          {categoryData.length === 0 ? (
            <EmptyState message="No spending recorded for this period." />
          ) : (
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={categoryData} margin={{ top: 8, right: 8, left: -12, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#eef2f6" />
                  <XAxis
                    dataKey="category"
                    tick={{ fontSize: 12, fill: "#94a3b8" }}
                    axisLine={false}
                    tickLine={false}
                  />
                  <YAxis
                    tick={{ fontSize: 12, fill: "#94a3b8" }}
                    axisLine={false}
                    tickLine={false}
                    tickFormatter={(v) => `$${v}`}
                  />
                  <Tooltip cursor={{ fill: "rgba(99,102,241,0.06)" }} content={<ChartTooltip />} />
                  <Bar dataKey="total" radius={[6, 6, 0, 0]} maxBarSize={56}>
                    {categoryData.map((d) => (
                      <Cell key={d.category} fill={getCategoryVisual(d.category).hex} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </Card>

        <Card title="Top categories" subtitle={periodLabel(period)}>
          {topCategories.length === 0 ? (
            <EmptyState message="Nothing to show yet." />
          ) : (
            <ul className="space-y-4">
              {topCategories.map((c) => {
                const v = getCategoryVisual(c.category);
                const Icon = v.icon;
                const pct = maxCategory > 0 ? (c.total / maxCategory) * 100 : 0;
                return (
                  <li key={c.category}>
                    <div className="mb-1.5 flex items-center justify-between">
                      <span className="flex items-center gap-2 text-sm text-slate-700">
                        <span className={`inline-flex h-7 w-7 items-center justify-center rounded-lg ${v.bg} ${v.text}`}>
                          <Icon size={15} />
                        </span>
                        <span className="capitalize">{c.category}</span>
                      </span>
                      <span className="text-sm font-medium text-slate-900 tabular-nums">
                        {formatCurrency(c.total)}
                      </span>
                    </div>
                    <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-100">
                      <div
                        className={`h-full rounded-full ${v.bar}`}
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                  </li>
                );
              })}
            </ul>
          )}
        </Card>
      </div>

      <Card
        title="Recent transactions"
        subtitle="Your latest activity"
        action={
          <Link
            href="/dashboard/transactions"
            className="inline-flex items-center gap-1 text-sm font-medium text-indigo-600 transition-colors hover:text-indigo-700"
          >
            View all <ArrowUpRight size={14} />
          </Link>
        }
      >
        {recent.length === 0 ? (
          <EmptyState message="No transactions yet." />
        ) : (
          <ul className="divide-y divide-slate-100">
            {recent.map((t) => {
              const v = getCategoryVisual(t.category);
              const Icon = v.icon;
              return (
                <li
                  key={t.id}
                  className="-mx-2 flex items-center justify-between rounded-lg px-2 py-3 transition-colors hover:bg-slate-50/70"
                >
                  <div className="flex items-center gap-3">
                    <span className={`inline-flex h-10 w-10 items-center justify-center rounded-xl ${v.bg} ${v.text}`}>
                      <Icon size={18} />
                    </span>
                    <div>
                      <p className="text-sm font-medium text-slate-900">
                        {t.merchant_name || "—"}
                      </p>
                      <p className="text-xs text-slate-400">
                        {new Date(t.transaction_date).toLocaleDateString(undefined, {
                          month: "short",
                          day: "numeric",
                        })}
                        <span className="mx-1.5">·</span>
                        <span className="capitalize">{t.category || "uncategorized"}</span>
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    {t.is_flagged && (
                      <span className="inline-flex items-center gap-1 rounded-full bg-rose-50 px-2 py-0.5 text-xs font-medium text-rose-600">
                        <span className="h-1.5 w-1.5 rounded-full bg-rose-500" />
                        Flagged
                      </span>
                    )}
                    <span className="text-sm font-semibold text-slate-900 tabular-nums">
                      {formatCurrency(parseFloat(t.amount || "0"))}
                    </span>
                  </div>
                </li>
              );
            })}
          </ul>
        )}
      </Card>
    </div>
  );
}

function PeriodToggle({
  period,
  onChange,
}: {
  period: Period;
  onChange: (p: Period) => void;
}) {
  const opts: { key: Period; label: string }[] = [
    { key: "month", label: "Month" },
    { key: "3m", label: "3M" },
    { key: "6m", label: "6M" },
  ];
  return (
    <div className="inline-flex rounded-xl border border-slate-200 bg-white p-1">
      {opts.map((o) => (
        <button
          key={o.key}
          onClick={() => onChange(o.key)}
          className={`rounded-lg px-3 py-1.5 text-xs font-medium transition-colors ${
            period === o.key
              ? "bg-indigo-600 text-white shadow-sm"
              : "text-slate-500 hover:text-slate-800"
          }`}
        >
          {o.label}
        </button>
      ))}
    </div>
  );
}

function ChartTooltip({
  active,
  payload,
  label,
}: {
  active?: boolean;
  payload?: Array<{ value?: number | string }>;
  label?: string;
}) {
  if (!active || !payload || payload.length === 0) return null;
  return (
    <div className="rounded-lg border border-slate-200 bg-white px-3 py-2 shadow-md">
      <p className="text-xs font-medium capitalize text-slate-500">{label}</p>
      <p className="text-sm font-semibold text-slate-900">
        {formatCurrency(Number(payload[0]?.value ?? 0))}
      </p>
    </div>
  );
}

function EmptyState({ message }: { message: string }) {
  return (
    <div className="flex flex-col items-center justify-center py-10 text-center">
      <span className="mb-2 inline-flex h-10 w-10 items-center justify-center rounded-full bg-slate-100 text-slate-400">
        <Receipt size={18} />
      </span>
      <p className="text-sm text-slate-400">{message}</p>
    </div>
  );
}

function OverviewSkeleton() {
  return (
    <div className="space-y-6">
      <Skeleton className="h-9 w-48" />
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <Skeleton key={i} className="h-32 rounded-2xl" />
        ))}
      </div>
      <div className="grid gap-4 lg:grid-cols-3">
        <Skeleton className="h-80 rounded-2xl lg:col-span-2" />
        <Skeleton className="h-80 rounded-2xl" />
      </div>
      <Skeleton className="h-64 rounded-2xl" />
    </div>
  );
}
