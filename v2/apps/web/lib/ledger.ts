import { LabEvent, LabRun } from "./types";
import { eventsThrough } from "./replay";

export const OPENING_CASH = "10000.00";

export type MarkStatus = "flat" | "marked" | "stale" | "unavailable";

export type LedgerPosition = {
  symbol: string;
  quantity: string;
  entry: string;
  mark: string | null;
  markStatus: MarkStatus;
  value: string | null;
  unrealized: string | null;
};

export type LedgerRow = {
  sequence: number;
  clock: string;
  kind: string;
  action: string;
  cashChange: string;
  cash: string;
  fee: string;
};

export type LedgerSnapshot = {
  cursor: number;
  clock: string;
  cash: string;
  reserved: string;
  fees: string;
  holdings: string | null;
  equity: string | null;
  net: string | null;
  realized: string;
  unrealized: string | null;
  equityStatus: MarkStatus;
  positions: LedgerPosition[];
  rows: LedgerRow[];
  curve: Array<{ sequence: number; equity: string | null; status: MarkStatus }>;
  lastEvent: LabEvent | null;
  lastObservation: LabEvent | null;
  freshness: string;
  health: string;
  warnings: string[];
};

type Cents = number;

function toCents(value: string | number | null | undefined): Cents {
  if (value === null || value === undefined || value === "") return 0;
  const text = String(value);
  const negative = text.startsWith("-");
  const [whole, frac = ""] = text.replace("-", "").split(".");
  const cents = Number(whole) * 100 + Number((frac + "00").slice(0, 2));
  return negative ? -cents : cents;
}

function fromCents(value: Cents): string {
  const negative = value < 0;
  const abs = Math.abs(value);
  const whole = Math.floor(abs / 100);
  const frac = String(abs % 100).padStart(2, "0");
  return `${negative ? "-" : ""}${whole}.${frac}`;
}

function mulQty(price: string, quantity: string): Cents {
  return Math.round(Number(price) * Number(quantity) * 100);
}

function priceValue(price: string, quantity: number): number {
  return Number(price) * quantity;
}

function clockOf(event: LabEvent | null | undefined): string {
  return event?.clock || event?.event_time || event?.receipt_time || "—";
}

function actionOf(event: LabEvent): string {
  if (event.kind === "book_opened") return "Opening";
  if (event.kind === "fill") {
    return `${event.side === "sell" ? "Sell" : "Buy"} ${event.quantity} × ${event.price} (${event.symbol})`;
  }
  if (event.kind === "decision") {
    return `${event.action || "decision"} · ${event.outcome || ""}`.trim();
  }
  if (event.kind === "observation") {
    return `Quote ${event.symbol || ""} ${event.bid || "—"} / ${event.ask || "—"}`.trim();
  }
  return event.kind;
}

export function ledgerAt(run: LabRun, cursor: number): LedgerSnapshot {
  const visible = eventsThrough(run, cursor);
  let cash = toCents(OPENING_CASH);
  let fees = 0;
  let realized = 0;
  const positions = new Map<string, { quantity: number; entry: string; lastFill: string }>();
  const quotes = new Map<string, { bid: string | null; stale: boolean; missing: boolean }>();
  const rows: LedgerRow[] = [];
  const curve: LedgerSnapshot["curve"] = [];
  let lastObservation: LabEvent | null = null;
  let previousCash = cash;

  const markFor = (symbol: string, lastFill: string): { mark: string | null; status: MarkStatus } => {
    const quote = quotes.get(symbol);
    if (quote?.missing) return { mark: null, status: "unavailable" };
    const mark = quote?.bid || lastFill || null;
    if (!mark) return { mark: null, status: "unavailable" };
    return { mark, status: quote?.stale ? "stale" : "marked" };
  };

  const markSnapshot = (): { holdings: Cents | null; status: MarkStatus; equity: Cents | null } => {
    if (positions.size === 0) {
      return { holdings: 0, status: "flat", equity: cash };
    }
    let holdings = 0;
    let status: MarkStatus = "marked";
    for (const [symbol, position] of positions.entries()) {
      const marked = markFor(symbol, position.lastFill);
      if (!marked.mark) return { holdings: null, status: "unavailable", equity: null };
      holdings += mulQty(marked.mark, String(position.quantity));
      if (marked.status === "stale") status = "stale";
    }
    return { holdings, status, equity: cash + holdings };
  };

  for (const event of visible) {
    if (event.kind === "observation" && event.symbol) {
      lastObservation = event;
      quotes.set(event.symbol, {
        bid: event.missing_book ? null : event.bid || quotes.get(event.symbol)?.bid || null,
        stale: Boolean(event.stale),
        missing: Boolean(event.missing_book),
      });
    }

    if (event.kind === "fill" && event.symbol && event.quantity && event.price) {
      const qty = Number(event.quantity);
      const fee = toCents(event.fee);
      fees += fee;
      const existing = positions.get(event.symbol) || {
        quantity: 0,
        entry: "0",
        lastFill: event.price,
      };
      if (event.side === "sell") {
        const closed = Math.min(existing.quantity, qty);
        realized += mulQty(event.price, String(closed)) - Math.round(priceValue(existing.entry, closed) * 100) - fee;
        existing.quantity -= qty;
        if (existing.quantity <= 0) positions.delete(event.symbol);
        else positions.set(event.symbol, existing);
      } else {
        const nextQty = existing.quantity + qty;
        const nextEntry = nextQty === 0 ? 0 : (priceValue(existing.entry, existing.quantity) + priceValue(event.price, qty)) / nextQty;
        existing.entry = String(nextEntry);
        existing.quantity = nextQty;
        existing.lastFill = event.price;
        realized -= fee;
        positions.set(event.symbol, existing);
      }
    }

    if (event.cash) cash = toCents(event.cash);
    const cashChange = cash - previousCash;
    previousCash = cash;
    rows.push({
      sequence: event.sequence,
      clock: clockOf(event),
      kind: event.kind,
      action: actionOf(event),
      cashChange: fromCents(cashChange),
      cash: fromCents(cash),
      fee: event.fee || "0.00",
    });
    const marked = markSnapshot();
    curve.push({
      sequence: event.sequence,
      equity: marked.equity === null ? null : fromCents(marked.equity),
      status: marked.status,
    });
  }

  const marked = markSnapshot();
  const openPositions: LedgerPosition[] = [];
  let unrealized: Cents | null = 0;
  for (const [symbol, position] of positions.entries()) {
    if (position.quantity <= 0) continue;
    const markedPosition = markFor(symbol, position.lastFill);
    const mark = markedPosition.mark;
    const value = mark ? mulQty(mark, String(position.quantity)) : null;
    const positionUnrealized = value === null ? null : value - Math.round(priceValue(position.entry, position.quantity) * 100);
    if (positionUnrealized === null) unrealized = null;
    else if (unrealized !== null) unrealized += positionUnrealized;
    openPositions.push({
      symbol,
      quantity: String(position.quantity),
      entry: position.entry,
      mark,
      markStatus: markedPosition.status,
      value: value === null ? null : fromCents(value),
      unrealized: positionUnrealized === null ? null : fromCents(positionUnrealized),
    });
  }

  const lastEvent = visible.at(-1) || null;
  const warnings: string[] = [];
  if (marked.status === "unavailable") warnings.push("Mark unavailable. Equity is unknown, not zero.");
  if (marked.status === "stale") warnings.push("Last mark is stale. Figures are last-known, not fresh.");
  if (lastObservation?.halted) warnings.push("Session halted.");
  if (lastObservation && lastObservation.session_open === false) warnings.push("Exchange closed.");

  const equity = marked.equity === null ? null : fromCents(marked.equity);
  const holdings = marked.holdings === null ? null : fromCents(marked.holdings);
  const net = marked.equity === null ? null : fromCents(marked.equity - toCents(OPENING_CASH));

  return {
    cursor,
    clock: clockOf(lastEvent),
    cash: fromCents(cash),
    reserved: "0.00",
    fees: fromCents(fees),
    holdings,
    equity,
    net,
    realized: fromCents(realized),
    unrealized: unrealized === null ? null : fromCents(unrealized),
    equityStatus: marked.status,
    positions: openPositions,
    rows,
    curve,
    lastEvent,
    lastObservation,
    freshness: lastObservation ? clockOf(lastObservation) : "No observation yet",
    health: marked.status === "unavailable" ? "unknown" : "fixture",
    warnings,
  };
}

export function formatPrice(value: string | null | undefined): string {
  if (value === null || value === undefined || value === "") return "unavailable";
  const amount = Number(value);
  if (!Number.isFinite(amount)) return String(value);
  if (Math.abs(amount) >= 1) return formatUsd(Number(amount).toFixed(2));
  return `$${value}`;
}

export function formatUsd(value: string | null | undefined): string {
  if (value === null || value === undefined || value === "") return "unavailable";
  const cents = toCents(value);
  const negative = cents < 0;
  const abs = Math.abs(cents);
  const whole = Math.floor(abs / 100).toLocaleString("en-US");
  const frac = String(abs % 100).padStart(2, "0");
  return `${negative ? "−" : ""}$${whole}.${frac}`;
}

export function formatSignedUsd(value: string | null | undefined): string {
  if (value === null || value === undefined || value === "") return "unavailable";
  const cents = toCents(value);
  if (cents > 0) return `+${formatUsd(value)}`;
  return formatUsd(value);
}

export function reconcileLabel(snapshot: LedgerSnapshot): string {
  if (snapshot.equity === null || snapshot.holdings === null) return "Mark unavailable";
  const cash = toCents(snapshot.cash);
  const holdings = toCents(snapshot.holdings);
  const equity = toCents(snapshot.equity);
  return cash + holdings === equity ? "Reconciled" : "Out of balance";
}
