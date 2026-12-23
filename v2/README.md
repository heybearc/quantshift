# QuantShift v2

Local, simulation-only rebuild. Labs researches, Governance validates, Command later operates inside owner mandates.

This tree does not talk to brokers, paid model APIs, or v1 ledgers.

## Offline tests

```bash
cd /Users/cory/Projects/quantshift-v2/v2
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

Open `http://127.0.0.1:3012/labs`. Research, Architect, and Autonomous are at `/labs/research`, `/labs/portfolios/architect`, and `/labs/portfolios/autonomous`.
