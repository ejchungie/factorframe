# factorframe architecture

The short tour for someone taking over the code. More detail is in:
- [README.md](../README.md): install, quickstart, how it fits together and how to extend it.
- [CODEMAP.md](../CODEMAP.md): every file and where to change what.

## What it does
factorframe is a small framework for factor investing on pandas DataFrames:
- **Factors** score stocks from statements and prices. You subclass `SingleFactor`, or combine factors with a composite.
- **Portfolios** turn scores into weights for each rebalance period.
- **Backtests** apply those weights to prices.
- **Metrics** summarize the results.

It reads and writes nothing itself: no files, databases or network. Data comes in as DataFrames that match its schemas.

## Layers

```mermaid
flowchart LR
    subgraph Base
        u[utils<br/>TimeFrame, DataProcessor] --> d[data_definitions<br/>input schemas]
    end
    subgraph Scoring
        f[factor<br/>BaseFactor, SingleFactor] --> c[factor/composite<br/>mean, corr, regression]
    end
    subgraph Results
        p[portfolio<br/>weights per period] --> b[backtest<br/>weights on prices] --> m[metric<br/>performance]
    end
    d --> f
    f --> p
    p --> s[stresstest<br/>contract only]
```

Imports only point down this chain.

| Package | Owns | Change it for |
|---|---|---|
| `utils/` | `TimeFrame` (periods), `DataProcessor` (calendar horizons, cleaning) | Rebalance period handling |
| `data_definitions/` | Input schemas: `FinancialsDataSchema`, prices, stocks | A new input field |
| `factor/` | `BaseFactor`, `SingleFactor` (checks the input, sorts and applies `factor_delay`), `FactorSchema` | The factor contract |
| `factor/composite/` | `CompositeFactor` and its mean, correlation and regression versions | Combining factor columns |
| `portfolio/` | `FactorPortfolio`, `weighting.py` (scores to weights), `AllocationType` (grouping) | How scores become weights |
| `backtest/` | Applying weights to prices | How weights meet prices |
| `metric/` | `MetricType` plus metric strategies behind the `Metrics` facade | A new statistic |
| `stresstest/` | The interface only | |

**Writing a factor:** subclass `SingleFactor` in your own package and implement `factor_calculations`. factorframe
handles validation, sorting and the delay. The README shows a full example.

## Run and test
```
poetry install
pytest
pre-commit run --all-files
```
There are no environment variables, keys or services. A few composite and index-portfolio tests are marked xfail as known limits (see the README's "Known limits").

## Releases
- Branches: `main` (releases), `ai_dev` (agents) and `dev` (maintainer). `ai_dev` merges into `main` with `--no-ff`, on the maintainer's OK.
- SemVer tags `vX.Y.Z` with a CHANGELOG entry. A tag on `main` publishes to PyPI.
- Packages built on factorframe pin a release tag.

## Where to start
1. The README quickstart.
2. `src/factorframe/factor/single_factor.py`: the factor contract.
3. `src/factorframe/portfolio/factor_portfolio.py` and `src/factorframe/backtest/backtest.py`: from scores to returns.
4. Class diagrams: [CLASSES.md](CLASSES.md).
