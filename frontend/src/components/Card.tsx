import type { ReactNode } from "react";

interface CardProps {
  title?: string;
  subtitle?: string;
  action?: ReactNode;
  children: ReactNode;
  className?: string;
}

export function Card({ title, subtitle, action, children, className = "" }: CardProps) {
  const hasHeader = Boolean(title || action);
  return (
    <div
      className={`rounded-2xl border border-slate-200/70 bg-white p-5 shadow-sm ${className}`}
    >
      {hasHeader && (
        <div className="flex items-start justify-between gap-3">
          <div>
            {title && (
              <h3 className="text-sm font-semibold text-slate-800">{title}</h3>
            )}
            {subtitle && <p className="mt-0.5 text-xs text-slate-400">{subtitle}</p>}
          </div>
          {action}
        </div>
      )}
      <div className={hasHeader ? "mt-4" : ""}>{children}</div>
    </div>
  );
}

export default Card;
