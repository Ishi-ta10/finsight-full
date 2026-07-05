interface ProgressBarProps {
  value: number;
  max: number;
  className?: string;
}

export function ProgressBar({ value, max, className = "" }: ProgressBarProps) {
  const pct = max > 0 ? Math.min((value / max) * 100, 100) : 0;
  const over = value > max;
  return (
    <div
      className={`h-2 w-full overflow-hidden rounded-full bg-slate-100 ${className}`}
    >
      <div
        className={`h-full rounded-full transition-[width] duration-700 ease-out ${
          over
            ? "bg-gradient-to-r from-rose-500 to-rose-600"
            : "bg-gradient-to-r from-indigo-500 to-violet-500"
        }`}
        style={{ width: `${pct}%` }}
      />
    </div>
  );
}

export default ProgressBar;
