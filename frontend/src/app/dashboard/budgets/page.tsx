"use client";

import { useEffect, useState } from "react";
import { getBudgets, getTransactions } from "@/lib/api";
import type { Budget, Transaction } from "@/lib/types";
import Card from "@/components/Card";
import ProgressBar from "@/components/ProgressBar";
import LoadingSpinner from "@/components/LoadingSpinner";

function isCurrentMonth(dateStr: string): boolean {
  const d = new Date(dateStr);
  const now = new Date();
  return (
    d.getFullYear() === now.getFullYear() && d.getMonth() === now.getMonth()
  );
}

export default function BudgetsPage() {
  const [budgets, setBudgets] = useState<Budget[]>([]);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([getBudgets(), getTransactions()])
      .then(([b, t]) => {
        setBudgets(b);
        setTransactions(t);
      })
      .catch(() => setError("Failed to load budgets."))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex justify-center py-20">
        <LoadingSpinner />
      </div>
    );
  }
  if (error) return <p className="text-red-600">{error}</p>;

  const spentByCategory: Record<string, number> = {};
  transactions
    .filter((t) => isCurrentMonth(t.transaction_date))
    .forEach((t) => {
      const c = t.category || "uncategorized";
      spentByCategory[c] = (spentByCategory[c] || 0) + parseFloat(t.amount || "0");
    });

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold tracking-tight">Budgets</h1>

      <div className="space-y-4">
        {budgets.map((b) => {
          const limit = parseFloat(b.monthly_limit || "0");
          const spent = spentByCategory[b.category] || 0;
          const over = spent > limit;
          return (
            <Card key={b.id}>
              <div className="mb-2 flex items-center justify-between">
                <span className="text-sm font-medium capitalize">{b.category}</span>
                <span className={`text-sm ${over ? "text-red-600" : "text-slate-500"}`}>
                  ${spent.toFixed(2)} / ${limit.toFixed(2)}
                </span>
              </div>
              <ProgressBar value={spent} max={limit} />
              {over && (
                <p className="mt-2 text-xs text-red-600">
                  Over budget by ${(spent - limit).toFixed(2)}
                </p>
              )}
            </Card>
          );
        })}
        {budgets.length === 0 && (
          <Card>
            <p className="text-sm text-slate-500">No budgets defined yet.</p>
          </Card>
        )}
      </div>
    </div>
  );
}
