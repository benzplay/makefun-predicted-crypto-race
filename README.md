# Aurora Momentum

[![make.fun · predicted-crypto-race-02](https://make.fun/badge/predicted-crypto-race-02.svg)](https://make.fun/bounty/predicted-crypto-race-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)
[![rank](https://make.fun/badge/predicted-crypto-race-02/benzplay/makefun-predicted-crypto-race/rank.svg)](https://make.fun/bounty/predicted-crypto-race-02/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)
[![reward](https://make.fun/badge/predicted-crypto-race-02/benzplay/makefun-predicted-crypto-race/reward.svg)](https://make.fun/bounty/predicted-crypto-race-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)

Live paper-trading strategy for the make.fun bounty [predicted-crypto-race-02](https://make.fun/bounty/predicted-crypto-race-02) on predicted.gg (crypto (BTC-USD, ETH-USD, SOL-USD)).

- Sandbox entrypoint: `main.py` copies `PREDICTED.json` (bind-by-receipt) to `/output/PREDICTED.json`. No secrets are committed; the sandbox runs offline.
- Live bot: `python/main.py` (stdlib only) runs on our own infrastructure against `https://api.predicted.gg` with `CT_API_KEY` from the local environment, tagging every race order `mf1.<commit8>.<n>`.
- Strategy: small-size EMA momentum with a tight per-symbol equity cap, sized for the MPPM gamma=10 variance penalty and to avoid liquidation. At least 10 in-window fills, in-class only. Full reasoning in `STRATEGY.md`.
- Bind: `python/bind.py` places the far-below-touch resting limit carrying the deterministic `mf1:` nonce and writes `PREDICTED.json`.
