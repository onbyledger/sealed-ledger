# sealed-ledger

[![tests](https://github.com/onbyledger/sealed-ledger/actions/workflows/tests.yml/badge.svg)](https://github.com/onbyledger/sealed-ledger/actions/workflows/tests.yml)

A track record you can check later, without the strategies.

Anyone can write a perfect trading history after the fact. This repository makes that impossible for ours: every day the private records are sealed and the date of the seal is anchored to Bitcoin. The seals are published here.

## Strategies

| # | Strategy | Sharpe | Trades | Live test, no money |
|---|---|---|---|---|
| 1 | CLASSIFIED | 6.3 | 90 | running |
| 2 | CLASSIFIED | 5.9 | 277 | running |
| 3 | CLASSIFIED | 7.6 | 73 | running |
| 4 | CLASSIFIED | 6.8 | 294 | running |
| 5 | CLASSIFIED | 6.9 | 6,746 | not started |
| 6 | CLASSIFIED | 5.3 | 2,297 | not started |
| 7 | CLASSIFIED | 3.0 | 667 | not started |
| 8 | CLASSIFIED | 4.8 | 316 | not started |
| 9 | CLASSIFIED | 3.4 | 534 | not started |
| 10 | CLASSIFIED | 5.3 | 514 | not started |
| 11 | CLASSIFIED | 12.9 * | ~1,040 | not started |
| 12 | CLASSIFIED | 10.7 * | ~290 | not started |
| 13 | CLASSIFIED | 6.0 * | ~860 | not started |
| 14 | CLASSIFIED | 1.8 * | 428 | running, passed its first check at 20 trades |
| 15 | CLASSIFIED | 1.3 * | 20 | running |
| 16 | CLASSIFIED | 10.3 | ~1,280 | running, first counted day December 28 |
| 17 | CLASSIFIED | 6.8 | ~870 | running, first counted day December 28 |
| 18 | CLASSIFIED | 2.1 * | 2,574 | running, first counted day December 29 |

**Read this before the numbers.** They come from simulations on past data, after estimated costs. They are not profits, and no real money has been traded.

- Without a star: only the final test period, opened once, on data never looked at before.
- With a star (*): the whole history, including data used to find the idea. Trust these less.
- Several strategies would compete for the same money, so the rows cannot be added up.
- High Sharpe ratios over a few months usually shrink in real trading. Some of these will probably die.

The live test decides. Its rules and its pass or fail criteria are fixed before it starts. Results will appear here whether they are good or bad.

<!-- rejected:start -->
## The ones that failed

| Rejected ideas | Variants tested | Updated |
|---|---|---|
| **at least 139** | **at least 35,700** | December 31, 2026 |

The table above shows only what survived. These are the ideas that did not, and the variants we tried to get here. The more you try, the more good-looking results come from luck alone, so read the Sharpe ratios with these numbers next to them.

Updated every week. An idea counts once, however many ways it failed. It can fail on past data, on costs, or because it could not be traded. Early work and automatic scans are not in the variants, so the true number is higher.
<!-- rejected:end -->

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

*Related: [backtest-lie-detector](https://github.com/onbyledger/backtest-lie-detector) · [Why most edges die](https://github.com/onbyledger/why-most-edges-die) · [tiny-server-kit](https://github.com/onbyledger/tiny-server-kit)*
