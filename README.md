# Aurora Momentum

[![make.fun](https://img.shields.io/badge/make.fun-predicted-crypto-race-02-black)](https://make.fun/bounty/predicted-crypto-race-02)

Live paper-trading strategy for the make.fun bounty [predicted-crypto-race-02](https://make.fun/bounty/predicted-crypto-race-02) on predicted.gg (crypto (BTC-USD, ETH-USD, SOL-USD)).

- Sandbox entrypoint: `main.py` copies `PREDICTED.json` (bind-by-receipt) to `/output/PREDICTED.json`. No secrets are committed; the sandbox runs offline.
- Live bot: `python/main.py` (stdlib only) runs on our own infrastructure against `https://api.predicted.gg` with `CT_API_KEY` from the local environment, tagging every race order `mf1.<commit8>.<n>`.
- Strategy: small-size EMA momentum with a tight per-symbol equity cap, sized for the MPPM gamma=10 variance penalty and to avoid liquidation. At least 10 in-window fills, in-class only.
- Bind: `python/bind.py` places the far-below-touch resting limit carrying the deterministic `mf1:` nonce and writes `PREDICTED.json`.
