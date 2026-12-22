# Aurora Momentum: strategy notes

Paper-trading entry for the make.fun bounty `predicted-crypto-race-02` on
predicted.gg. The agent trades a $100k paper account; no real money is at
risk anywhere in this setup, and no API key is stored in this repository
(the live bot reads its key from the local environment at runtime).

## What the score rewards, and what that implies

The race score is an MPPM-style measure with a strong variance penalty
(gamma = 10), a floor that requires finishing above par, at least ten
in-window fills, at least 80% of fills carrying this repo's commit tag,
and zero fills outside the crypto asset class. That combination shapes
every choice below:

- **Variance is the enemy, not missed upside.** With gamma this high, a
  wild equity curve scores worse than a boring one with the same mean.
  So position sizes stay tiny (roughly half to one percent of equity per
  order) and leverage and shorting are off the table entirely, which
  also makes liquidation a non-event.
- **Fills are a requirement, not a side effect.** Ten tagged fills is a
  hard gate, so the plan deliberately schedules a dozen or more small
  round trips instead of one heroic position. Every race order is
  tagged `mf1.<commit8>.<n>` so the tagged share stays well above 80%
  even counting the resting bind order.
- **Cash is a position.** Ending mostly in cash, or with one small long,
  protects the par floor. The final trims matter as much as the entries.

## Instruments and rhythm

Only the three liquid majors: BTC-USD, ETH-USD, SOL-USD. Crypto trades
around the clock, so there is no session clock to race; the constraint
is simply to finish the tagged fills well before the deadline and then
stop touching the account. The rhythm is alternating small buys and
partial trims across the three symbols (for example a small BTC buy, a
small ETH buy, a small SOL buy, then trimming each back), which spreads
the fills over time and symbols instead of concentrating them in one
price move.

## Signal flavour

The directional bias is plain EMA momentum with a tight per-symbol
equity cap: lean long when short-term trend is up, stay in cash when it
is not, never average down aggressively. Honestly, at these sizes the
signal is secondary. The dominant term in the score is variance
control, so the strategy is mostly a risk budget with a momentum tint,
not a return-maximising system. A flat-to-slightly-positive, low-variance
finish beats a coin-flip swing.

## Binding and bookkeeping

`PREDICTED.json` is the signed bind receipt: a far-below-touch resting
BTC-USD limit order that is never expected to fill, carrying the
deterministic nonce that ties this repository to the Aurora Momentum
agent. `main.py` in the repo root is the offline sandbox entrypoint; it
validates the receipt's shape and copies it byte for byte to the output
directory. The live trading code under `python/` runs on our own
infrastructure, tags every order with the submission commit, and keeps
its credentials outside the repo.

## Failure modes we guard against

- Submitting a commit different from the one used in the order tags
  (the tag prefix must match the submitted commit).
- Amending the commit after tagging orders, which would orphan the tags.
- Accidentally trading an out-of-class symbol, which zeroes that gate.
- Leaving a large open position into the deadline, inviting a variance
  spike exactly when the window closes.
