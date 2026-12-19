export interface PerformanceBook {
  account: number;
  start: number | null;
  fromStart: number | null;
  closedPnl: number;
  openPnl: number;
  result: number;
  estimatedCost: number;
  afterCost: number;
}

const BOOKS = [
  { id: "quantshift-equity", label: "Equity" },
  { id: "quantshift-crypto", label: "Crypto" },
  { id: "quantshift-kraken", label: "Kraken" },
  { id: "quantshift-kraken-sprint", label: "Sprint" },
] as const;

function signed(value: number, fmt: (value: number) => string) {
  const text = `${value >= 0 ? "+" : ""}${fmt(value)}`;
  return <span className={value >= 0 ? "text-green-400" : "text-red-400"}>{text}</span>;
}

export function PerformanceBooks({
  books,
  formatCurrency,
  title = "Performance",
  note = "Closed trades plus the open book. The cost is an estimate and is not taken from the account. Equity is 1 bp of slippage. Coinbase is 60 bp. Kraken is 40 bp.",
  labels,
}: {
  books: {
    closedPnl: number;
    openPnl: number;
    result: number;
    estimatedCost: number;
    afterCost: number;
    byBot: Record<string, PerformanceBook>;
  };
  formatCurrency: (value: number) => string;
  title?: string;
  note?: string;
  labels?: Record<string, string>;
}) {
  const rows = (labels
    ? Object.entries(labels).map(([id, label]) => ({ id, label }))
    : BOOKS.map(({ id, label }) => ({ id, label }))
  ).flatMap(({ id, label }) => {
    const book = books.byBot[id];
    return book ? [{ label, book }] : [];
  });

  return (
    <div className="bg-slate-800/50 rounded-xl border border-slate-700 overflow-hidden">
      <div className="px-5 py-4 border-b border-slate-700">
        <p className="text-white font-semibold">{title}</p>
        <p className="text-slate-400 text-xs mt-1">{note}</p>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="text-slate-500 text-xs">
              <th className="text-left font-medium px-5 py-3">Book</th>
              <th className="text-right font-medium px-3 py-3">Account</th>
              <th className="text-right font-medium px-3 py-3">From start</th>
              <th className="text-right font-medium px-3 py-3">Closed</th>
              <th className="text-right font-medium px-3 py-3">Open</th>
              <th className="text-right font-medium px-3 py-3">Result</th>
              <th className="text-right font-medium px-3 py-3">Est. cost</th>
              <th className="text-right font-medium px-5 py-3">After cost</th>
            </tr>
          </thead>
          <tbody>
            {rows.map(({ label, book }) => (
              <tr key={label} className="border-t border-slate-700/80">
                <td className="px-5 py-3 text-white">{label}</td>
                <td className="px-3 py-3 text-right text-slate-200">{formatCurrency(book.account)}</td>
                <td className="px-3 py-3 text-right">
                  {book.fromStart == null ? <span className="text-slate-500">—</span> : signed(book.fromStart, formatCurrency)}
                </td>
                <td className="px-3 py-3 text-right">{signed(book.closedPnl, formatCurrency)}</td>
                <td className="px-3 py-3 text-right">{signed(book.openPnl, formatCurrency)}</td>
                <td className="px-3 py-3 text-right font-semibold">{signed(book.result, formatCurrency)}</td>
                <td className="px-3 py-3 text-right text-slate-300">{formatCurrency(book.estimatedCost)}</td>
                <td className="px-5 py-3 text-right font-semibold">{signed(book.afterCost, formatCurrency)}</td>
              </tr>
            ))}
            <tr className="border-t border-slate-600">
              <td className="px-5 py-3 text-white font-semibold">Total</td>
              <td className="px-3 py-3 text-right text-white font-semibold">
                {formatCurrency(rows.reduce((sum, row) => sum + row.book.account, 0))}
              </td>
              <td className="px-3 py-3 text-right text-slate-500">—</td>
              <td className="px-3 py-3 text-right font-semibold">{signed(books.closedPnl, formatCurrency)}</td>
              <td className="px-3 py-3 text-right font-semibold">{signed(books.openPnl, formatCurrency)}</td>
              <td className="px-3 py-3 text-right font-semibold">{signed(books.result, formatCurrency)}</td>
              <td className="px-3 py-3 text-right font-semibold text-slate-200">{formatCurrency(books.estimatedCost)}</td>
              <td className="px-5 py-3 text-right font-semibold">{signed(books.afterCost, formatCurrency)}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  );
}
