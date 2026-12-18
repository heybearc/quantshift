import { TrendingUp, TrendingDown } from "lucide-react";

interface ExpectancyCardProps {
  expectancy: number | null;
  profitFactor: number | null;
  totalTrades: number;
  formatCurrency: (value: number) => string;
}

export function ExpectancyCard({
  expectancy,
  profitFactor,
  totalTrades,
  formatCurrency,
}: ExpectancyCardProps) {
  const positive = expectancy != null && expectancy > 0;

  return (
    <div className="bg-slate-800/50 backdrop-blur-sm rounded-xl p-5 border border-slate-700">
      <div className="flex items-center justify-between mb-3">
        <span className="text-slate-400 text-sm">Expectancy</span>
        {positive ? (
          <TrendingUp className="h-5 w-5 text-green-500" />
        ) : (
          <TrendingDown className="h-5 w-5 text-red-500" />
        )}
      </div>
      <p className={`text-3xl font-bold mb-2 ${positive ? "text-green-500" : "text-white"}`}>
        {expectancy == null ? "—" : formatCurrency(expectancy)}
      </p>
      <div className="flex items-center gap-2 text-sm text-slate-400">
        <span>Per closed trade</span>
        <span className="text-slate-500">•</span>
        <span>{totalTrades} trades</span>
        {profitFactor != null && (
          <>
            <span className="text-slate-500">•</span>
            <span>PF {profitFactor.toFixed(2)}</span>
          </>
        )}
      </div>
    </div>
  );
}
