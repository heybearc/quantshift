# QuantShift v2

**Current Version:** v2.9.0

Simulation-only Labs on CT209/CT210. Labs researches, Governance validates, and Command Paper stays disconnected until a later paper-account approval. Overview, Journal, Onboarding, Experiments, Moonshot, Arena, the leaderboard, Governance, Command, and Operations are on this tree.

Labs opens on a live Coinbase public ticker feed. Overview links straight to the Terminal. Cash, BTC hold, and discovery paper books follow up to 100 liquid USD pairs, including BTC-USD. The recorded tape stays on the original 8 pairs. Discovery buys only when a mid-price move beats fees and spread; otherwise it holds or records no opportunity. A pending sell waits for the fill instead of stacking another exit. The recorded tape stays labeled. Role buttons seek the latest recorded event for that role. Replay has speed, keyboard seek, and a reduced-motion control. Engine Performance shows labeled container timings. This is simulation only. No broker. No orders. Real capital stays off.

This tree does not talk to brokers, paid model APIs, or v1 ledgers. The working plan is `PLAN.md`. The rebuild handoff is `v2/docs/handoff/`.

## Offline tests

```bash
cd /Users/cory/Projects/quantshift/v2
PYTHONPATH=src /Users/cory/Projects/quantshift/.venv/bin/python -m pytest -q
```

## Export fixture events for the terminal

```bash
PYTHONPATH=src /Users/cory/Projects/quantshift/.venv/bin/python -m qs_v2.export_demo
```

## Labs terminal

```bash
cd apps/web
npm install
npm run dev
```

Open `http://127.0.0.1:3012/` for Overview, `/onboarding` to create an isolated workspace, and `/journal` for operating events. Labs is at `/labs`. Journal and Observation are at `/labs/journal` and `/labs/observe`. Research, Architect, and Autonomous are at `/labs/research`, `/labs/portfolios/architect`, and `/labs/portfolios/autonomous`. Experiments, Moonshot, Arena, and the leaderboard are at `/labs/experiments`, `/labs/moonshot`, `/labs/arena`, and `/labs/leaderboard`. Governance, candidates, validation, the registry, and promotions are at `/governance`, `/labs/candidates`, `/labs/validation`, `/strategies/registry`, and `/promotions`. Command Paper, mandates, interventions, and briefings are at `/command`, `/command/mandates`, `/command/interventions`, and `/command/briefings`. Operations, restore, reliability, rollout, and retirement are at `/ops`, `/ops/restore`, `/ops/reliability`, `/ops/rollout`, and `/ops/retirement`.
