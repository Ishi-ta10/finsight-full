import {
  Car,
  Clapperboard,
  Plug,
  Receipt,
  Repeat,
  ShoppingBag,
  ShoppingCart,
  UtensilsCrossed,
  type LucideIcon,
} from "lucide-react";

export interface CategoryVisual {
  icon: LucideIcon;
  bg: string; // soft background (icon chip)
  text: string; // icon color
  bar: string; // solid bar color
  hex: string; // hex for charts
}

const MAP: Record<string, CategoryVisual> = {
  groceries: { icon: ShoppingCart, bg: "bg-emerald-50", text: "text-emerald-600", bar: "bg-emerald-500", hex: "#10b981" },
  dining: { icon: UtensilsCrossed, bg: "bg-orange-50", text: "text-orange-600", bar: "bg-orange-500", hex: "#f97316" },
  transport: { icon: Car, bg: "bg-sky-50", text: "text-sky-600", bar: "bg-sky-500", hex: "#0ea5e9" },
  subscriptions: { icon: Repeat, bg: "bg-violet-50", text: "text-violet-600", bar: "bg-violet-500", hex: "#8b5cf6" },
  entertainment: { icon: Clapperboard, bg: "bg-pink-50", text: "text-pink-600", bar: "bg-pink-500", hex: "#ec4899" },
  utilities: { icon: Plug, bg: "bg-amber-50", text: "text-amber-600", bar: "bg-amber-500", hex: "#f59e0b" },
  shopping: { icon: ShoppingBag, bg: "bg-indigo-50", text: "text-indigo-600", bar: "bg-indigo-500", hex: "#6366f1" },
};

const FALLBACK: CategoryVisual = {
  icon: Receipt,
  bg: "bg-slate-100",
  text: "text-slate-500",
  bar: "bg-slate-400",
  hex: "#94a3b8",
};

export function getCategoryVisual(category: string | null | undefined): CategoryVisual {
  if (!category) return FALLBACK;
  return MAP[category.toLowerCase()] ?? FALLBACK;
}
