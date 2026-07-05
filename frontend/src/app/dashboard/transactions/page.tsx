"use client";

import { useEffect, useMemo, useState } from "react";
import { ArrowUpDown } from "lucide-react";
import { getTransactions } from "@/lib/api";
import type { Transaction } from "@/lib/types";
import Card from "@/components/Card";
import LoadingSpinner from "@/components/LoadingSpinner";

type SortKey = "transaction_date" | "amount";
type SortDir = "asc" | "desc";

export default function TransactionsPage() {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [sortKey, setSortKey] = useState<SortKey>("transaction_date");
  const [sortDir, setSortDir] = useState<SortDir>("desc");
  const [category, setCategory] = useState<string>("all");

  useEffect(() => {
    getTransactions()
      .then(setTransactions)
      .catch(() => setError("Failed to load transactions."))
      .finally(() => setLoading(false));
  }, []);

  const categories = useMemo(
    () =>
      Array.from(
        new Set(transactions.map((t) => t.category || "uncategorized")),
      ).sort(),
    [transactions],
  );

  const rows = useMemo(() => {
    const list =
      category === "all"
        ? transactions
        : transactions.filter((t) => (t.category || "uncategorized") === category);
    return [...list].sort((a, b) => {
      const cmp =
        sortKey === "amount"
          ? parseFloat(a.amount || "0") - parseFloat(b.amount || "0")
          : a.transaction_date.localeCompare(b.transaction_date);
      return sortDir === "asc" ? cmp : -cmp;
    });
  }, [transactions, category, sortKey, sortDir]);

  function toggleSort(key: SortKey) {
    if (sortKey === key) {
      setSortDir((d) => (d === "asc" ? "desc" : "asc"));
    } else {
      setSortKey(key);
      setSortDir("desc");
    }
  }

  if (loading) {
    return (
      <div className="flex justify-center py-20">
        <LoadingSpinner />
      </div>
    );
  }
  if (error) return <p className="text-red-600">{error}</p>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold tracking-tight">Transactions</h1>
        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm outline-none focus:border-indigo-500"
        >
          <option value="all">All categories</option>
          {categories.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>
      </div>

      <Card>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-left text-slate-500">
                <th className="py-2 pr-4">
                  <button
                    className="flex items-center gap-1 font-medium"
                    onClick={() => toggleSort("transaction_date")}
                  >
                    Date <ArrowUpDown size={14} />
                  </button>
                </th>
                <th className="py-2 pr-4 font-medium">Merchant</th>
                <th className="py-2 pr-4 font-medium">Category</th>
                <th className="py-2 pr-4 text-right">
                  <button
                    className="ml-auto flex items-center gap-1 font-medium"
                    onClick={() => toggleSort("amount")}
                  >
                    Amount <ArrowUpDown size={14} />
                  </button>
                </th>
                <th className="py-2 pr-4 font-medium">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {rows.map((t) => (
                <tr key={t.id} className="hover:bg-slate-50">
                  <td className="whitespace-nowrap py-2 pr-4">{t.transaction_date}</td>
                  <td className="py-2 pr-4">{t.merchant_name || "—"}</td>
                  <td className="py-2 pr-4">{t.category || "uncategorized"}</td>
                  <td className="py-2 pr-4 text-right font-medium">
                    ${parseFloat(t.amount || "0").toFixed(2)}
                  </td>
                  <td className="py-2 pr-4">
                    {t.is_flagged ? (
                      <span className="rounded-full bg-red-50 px-2 py-0.5 text-xs font-medium text-red-600">
                        Flagged
                      </span>
                    ) : (
                      <span className="text-xs text-slate-400">—</span>
                    )}
                  </td>
                </tr>
              ))}
              {rows.length === 0 && (
                <tr>
                  <td colSpan={5} className="py-6 text-center text-slate-500">
                    No transactions.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
}
