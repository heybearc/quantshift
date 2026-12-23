export type LabEvent = {
  kind: string;
  sequence: number;
  book_id?: string;
  clock?: string | null;
  symbol?: string;
  action?: string;
  outcome?: string;
  reason?: string;
  next_review?: string;
  decision_id?: string;
  price?: string;
  quantity?: string;
  fee?: string;
  cash?: string;
  side?: string;
  bid?: string | null;
  ask?: string | null;
  event_time?: string;
  policy_version?: string;
};

export type LabRun = {
  book_id: string;
  cash: string;
  equity: string;
  equity_status: string;
  fees: string;
  events: LabEvent[];
  positions: Array<Record<string, string | null>>;
  score: {
    net: string;
    fees: string;
    ending_cash: string;
    max_drawdown_pct: number;
    closes: number;
  };
  label: string;
  mode: string;
  venue?: string;
};

export type ResearchNote = {
  text: string;
  recorded_at: string;
  arm: string;
};

export type ResearchArmView = {
  arm: string;
  adaptive: boolean;
  model: string;
  snapshot_id: string;
  policy_version: string;
  initial_policy: {
    version: string;
    author: string;
    rules: Record<string, string>;
  };
  genealogy: Array<{
    version: string;
    parent: string | null;
    author: string;
    frozen: boolean;
    effective_from: string | null;
  }>;
  revisions: string[];
  memory: ResearchNote[];
  budget: {
    version: string;
    calls: number;
    calls_used: number;
    inference_cost: string;
    failures: Array<Record<string, string | number | boolean>>;
  };
  book: LabRun;
  score: LabRun["score"];
  costs: {
    inference: string;
    net: string;
    net_after_inference: string;
    calls: number;
  };
  charter: string;
  events: Array<Record<string, string | number | boolean | null>>;
};

export type ResearchPair = {
  mode: string;
  sample: boolean;
  charter: string;
  architect: ResearchArmView;
  autonomous: ResearchArmView & {
    revision_event: {
      cash_before: string;
      cash_after: string;
      effective: string;
      previous: string;
      policy_version: string;
    };
  };
  architect_read_sibling: { allowed: boolean; reason: string };
  paired: {
    architect_net: string;
    autonomous_net: string;
    paired_difference: string;
    authority_conferred: boolean;
  };
  costs: {
    failed_calls: number;
    inference: string;
    net: string;
    net_after_inference: string;
    budget_label: string;
    failures: Array<{ outcome: string; latency_ms: number; cost: string }>;
  };
  hypothesis: {
    id: string;
    parent: string;
    state: string;
    question: string;
    result: string;
  };
  denied: { allowed: boolean; sanitized: string };
  robustness: {
    smaller_loss_is_still_a_loss: boolean;
    ranking_confers_authority: boolean;
    winner: string;
    cash_comparison: { cash_net: string };
    without_top_trade: { net: string };
    concentration: { top_trade: string; trade_count: number };
    double_cost: { net: string };
  };
};

export type DemoBundle = {
  mode: string;
  sample: boolean;
  realCapital: boolean;
  runs: Record<string, LabRun>;
  comparison: {
    left_net: string;
    right_net: string;
    paired_difference: string;
    authority_conferred: boolean;
  };
  research: ResearchPair;
  candidate: {
    id: string;
    status: string;
    eligibleForCommand: boolean;
  };
};
