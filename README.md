# sealed-ledger

A track record you can check later, without the strategies.

Anyone can write a perfect trading history after the fact. This repository makes that impossible for ours: every day the private records are sealed and the date of the seal is anchored to Bitcoin. The seals are published here.

## Strategies

| # | Strategy | Sharpe | Trades | Live test, no money |
|---|---|---|---|---|
| 1 | CLASSIFIED | 6.3 | 90 | running |
| 2 | CLASSIFIED | 5.9 | 277 | running |
| 3 | CLASSIFIED | 7.6 | 73 | running |
| 4 | CLASSIFIED | 6.8 | 200 | running |

**Read this before the numbers.** Sharpe and Trades come from a simulation on past data, after estimated costs, over a final test period that was opened once. They are not profits. High Sharpe ratios over a few months usually shrink in real trading. No real money has been traded.

The live test decides. Its rules and its pass or fail criteria were fixed before it started. Results appear here from the fortieth trade, whether they are good or bad.

## How a seal works

1. Every day a private manifest lists the size and SHA-256 of every live-test record, including the tests that are losing.
2. The seal is `SHA-256(random salt + manifest)`. It reveals nothing, and it cannot be guessed.
3. Each seal contains the previous one, so a day cannot be removed or added later.
4. The public file is timestamped with [OpenTimestamps](https://opentimestamps.org), so its date does not depend on us or on GitHub.

If we ever show the records of a day to someone, they can check that they are the ones we had on that day.

```
python seal.py check seals            the chain is unbroken
ots verify seals/2026-12-24.txt.ots   the date, with the OpenTimestamps client
python seal.py reveal ...             the records match the seal (needs the private files)
```

## What it does not prove

- That real orders would have been filled at the recorded prices.
- That the records are complete: only that they have not been changed since they were sealed.
- That the strategies will keep working.

Not investment advice.
