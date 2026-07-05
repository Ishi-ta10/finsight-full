"use client";

import { useEffect, useState } from "react";
import { getGoals } from "@/lib/api";
import type { Goal } from "@/lib/types";
import Card from "@/components/Card";
import ProgressBar from "@/components/ProgressBar";
import LoadingSpinner from "@/components/LoadingSpinner";

export default function GoalsPage() {
  const [goals, setGoals] = useState<Goal[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getGoals()
      .then(setGoals)
      .catch(() => setError("Failed to load goals."))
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

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold tracking-tight">Goals</h1>

      <div className="grid gap-4 sm:grid-cols-2">
        {goals.map((g) => {
          const current = parseFloat(g.current_amount || "0");
          const target = parseFloat(g.target_amount || "0");
          const pct = target > 0 ? Math.min((current / target) * 100, 100) : 0;
          return (
            <Card key={g.id}>
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-semibold">
                  {g.goal_name || "Untitled goal"}
                </h3>
                {g.target_date && (
                  <span className="text-xs text-slate-500">by {g.target_date}</span>
                )}
              </div>
              <p className="mt-2 text-lg font-semibold">
                ${current.toFixed(2)}{" "}
                <span className="text-sm font-normal text-slate-400">
                  / ${target.toFixed(2)}
                </span>
              </p>
              <div className="mt-3">
                <ProgressBar value={current} max={target} />
              </div>
              <p className="mt-1 text-xs text-slate-500">{pct.toFixed(0)}% complete</p>
            </Card>
          );
        })}
        {goals.length === 0 && (
          <Card>
            <p className="text-sm text-slate-500">No goals yet.</p>
          </Card>
        )}
      </div>
    </div>
  );
}
