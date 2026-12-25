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
  receipt_time?: string;
  policy_version?: string;
  stale?: boolean;
  missing_book?: boolean;
  halted?: boolean;
  session_open?: boolean;
  risk_outcome?: string;
  venue?: string;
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
  source?: string;
  recorded?: boolean;
  live_feed?: boolean;
  constructed_fixture?: boolean;
  captured_at?: string;
  polled_at?: string;
  stale?: boolean;
  symbols?: string[];
  notes?: string[];
  paid_calls?: boolean;
  authority_conferred?: boolean;
  screen?: string;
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

export type ExperimentBook = {
  book: string;
  feature: string;
  start_cash: string;
  cash: string;
  equity: string;
  score: { net: string; closes: number; fees: string };
  trade_count: number;
  adaptive?: boolean;
  policy_version?: string;
};

export type MoonshotSession = {
  id: string;
  kind: string;
  outcome: string;
  scheduled_start: string;
  scheduled_end: string;
  deadline: string;
  start_cash: string;
  ending_equity: string;
  net: string;
  fees: string;
};

export type ArenaRow = {
  provider: string;
  model_id: string;
  version: string;
  available: boolean;
  paid_connection: boolean;
  inference: string;
  gross: string;
  net: string;
  net_after_inference: string;
  latency_ms: number;
  failures: Array<Record<string, string | number | boolean>>;
};

export type ExperimentsBundle = {
  equal_start: {
    protocol: { id: string; start: string; end: string; initial_cash: string };
    books: Record<string, ExperimentBook>;
    ranking: string[];
    classic_isolates_adaptation: boolean;
    authority_conferred: boolean;
    smaller_loss_is_still_a_loss: boolean;
    primary_pair: { paired_difference: string; authority_conferred: boolean };
  };
  moonshot: {
    start_cash: string;
    horizon_hours: number;
    sessions: MoonshotSession[];
    kept_every_session: boolean;
    best_only: boolean;
    distribution: {
      median_net: string;
      best_net: string;
      worst_net: string;
      fraction_profitable: number;
      no_trade_sessions: number;
      bankruptcies: number;
    };
  };
  arena: {
    paid_calls: boolean;
    seed_1: ArenaRow[];
    timeout: ArenaRow;
    expensive_winner: {
      provider: string;
      gross: string;
      net: string;
      inference: string;
      net_after_inference: string;
      budget_difference: boolean;
    };
    ranking_after_costs: string[];
    variability: { note: string };
    unequal_resources_disclosed: boolean;
  };
  pilot: {
    enrollment: {
      days: number;
      start: string;
      end: string;
      frozen_before_enrollment: boolean;
      holdout_start: string;
    };
    holdout: { allowed: boolean; reason: string };
    ingestion: {
      read_only: boolean;
      future_quote: { allowed: boolean; reason: string };
      order_attempt: { allowed: boolean; reason: string };
    };
    model_knowledge_warning: string;
  };
  leaderboard: {
    equal_start: Array<{ book: string; net: string; protocol: string }>;
    moonshot: { protocol: string; median_net: string; best_only: boolean };
    arena: { protocol: string; ranking_after_costs: string[] };
    authority_conferred: boolean;
  };
};

export type GovernanceComponent = {
  id: string;
  version: string;
  digest: string;
  role: string;
  status: string;
  sample: { net: string; closes: number; label: string };
};

export type GovernanceBundle = {
  champion: string | null;
  challenger: string | null;
  rollback_target: string | null;
  authority_conferred: boolean;
  components: Record<string, GovernanceComponent>;
  candidate: {
    id: string;
    status: string;
    attractive_sample: boolean;
    sample: { net: string; closes: number };
    validation: { status: string; outcome: string };
    eligible_for_shadow: boolean;
    eligible_for_paper: boolean;
    eligible_for_live: boolean;
    eligible_for_command: boolean;
  };
  access: Record<string, { allowed: boolean; reason: string }>;
  comparison: {
    champion: string;
    challenger: string;
    champion_net: string;
    challenger_net: string;
    same_fees: boolean;
    same_risk: boolean;
    challenger_ahead: boolean;
    challenger_suitable: boolean;
    note: string;
  } | null;
  silent_deploy: { allowed: boolean; reason: string };
  diff: { changed: string[] };
  rejection: { next_experiment: { id: string } };
  operating: {
    champion: string | null;
    paused: boolean;
    health: string;
    exit_owner: string;
    positions: Array<Record<string, string | null>>;
    pending: Array<Record<string, string>>;
  } | null;
};

export type CommandBundle = {
  mode: string;
  sample: boolean;
  realCapital: boolean;
  denial_line: string;
  mandate: {
    id: string;
    version: string;
    state: string;
    maxLiveCapital: string;
    defaultDecision: string;
    approvedVersionIds: string[];
    canExecute: boolean;
  };
  draft_mandate: {
    id: string;
    state: string;
    maxLiveCapital: string;
    defaultDecision: string;
  };
  agents: Array<{ id: string; role: string; status: string; model: string; running: boolean }>;
  strategies: Record<string, { id: string; status: string; allocation: string; rationale: string }>;
  portfolio: {
    cash: string;
    positions: Record<string, { quantity: string; mark: string }>;
    reservations: Array<{ intent: string; notional: string }>;
    residual_risk: { exposure: string; reserved: string; cash: string };
  };
  candidate_184_command: { allowed: boolean; reason: string };
  live_access: { allowed: boolean; reason: string };
  arbitration: {
    correlated: { allowed: boolean; nets: Array<{ action: string; quantity: string; sources: Array<{ strategy: string }> }> };
    opposite: { nets: Array<{ action: string; quantity: string }> };
    capped: { allowed: boolean; veto: { reason: string; by: string } | null };
  };
  shadow: { mode: string; hypothetical: boolean; cash: string };
  paper: { mode: string; cash: string };
  revocation: { dispatch: { allowed: boolean; reason: string } };
  stop: { stop: boolean; cancelled: Array<{ id: string }>; residual_risk: { exposure: string }; protective_exits_allowed: boolean };
  research_request: {
    id: string;
    status: string;
    question: string;
    outOfScope: string[];
    evidence: { claim: string; cost_share: string; feed: string };
    policy_replaced: boolean;
  };
  briefing: {
    mandate_status: string;
    market_conditions: string;
    active: string;
    research_request: string | null;
    live_capital: string;
    pause_visible: boolean;
    drill: Record<string, string>;
  };
  isolation: { blocked_imports: string[]; credentials_in_export: boolean };
  binding: { before: boolean; mutations: Record<string, boolean> };
};

export type OpsBundle = {
  mode: string;
  sample: boolean;
  realCapital: boolean;
  denial_line: string;
  inventory: {
    dirty: string[];
    untracked: string[];
    submodule_dirty: boolean;
    scaffold_clean: boolean;
    original_intact: boolean;
    label: string;
  };
  targets: {
    v2_hosts: string[];
    forbidden_v1_hosts: string[];
    stale_v1_target: boolean;
    site_root: string;
    branch: string;
  };
  security: {
    identities: Record<string, string[]>;
    research_approve: { allowed: boolean; reason: string };
    execution_live: { allowed: boolean; reason: string };
    execution_paper: { allowed: boolean; reason: string };
  };
  restore: {
    web_revision_before: string;
    web_revision_after_rollback: string;
    strategy_version: string;
    ledger_independent_of_web: boolean;
    cash_before: string;
    cash_after_restart: string;
    cash_after_restore: string;
    replay_cash: string;
    duplicate_fill: boolean;
    data_loss: string;
    health: string;
    idempotent: boolean;
    recovery_ms: number;
  };
  reliability: {
    suspended: boolean;
    new_exposure_blocked: boolean;
    exit_owner_preserved: boolean;
    recovered: boolean;
    stale_writer_rejected: boolean;
    stop_independent_of_model: boolean;
    stale_feed: string;
  };
  retirement: {
    backup_restorable: boolean;
    dirty_work_intact: boolean;
    simultaneous_writers: boolean;
    shared_service_deleted: boolean;
    v1_hosts_started: boolean;
    runbook_tested: boolean;
    alerts: Record<string, { fired: boolean; detail: string }>;
  };
  live_path: {
    allowed: boolean;
    reason: string;
    live_mode: boolean;
    max_live_capital: string;
    ci_authorizes_capital: boolean;
  };
  runbook: Array<{ step: string; done: boolean }>;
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
  experiments: ExperimentsBundle;
  governance: GovernanceBundle;
  command: CommandBundle;
  ops: OpsBundle;
  candidate: {
    id: string;
    status: string;
    eligibleForCommand: boolean;
  };
};
