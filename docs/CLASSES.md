# Classes in factorframe

Made by `class_diagrams.py` from the code (do not edit by hand; run it again after code changes).
One diagram per package. `A <|-- B`: B inherits from A. `A --> B`: A holds or is given a B.
Methods shown are the public ones (and `__init__`); private helpers are left out.

## src/factorframe/backtest

`Backtest` (backtest.py)

```mermaid
classDiagram
    class Backtest {
        +__init__()
        +execute()
    }
    Backtest --> BasePortfolio
```

## src/factorframe/factor

`BaseFactor` (base_factor.py), `SingleFactor` (single_factor.py)

```mermaid
classDiagram
    class BaseFactor {
        +timeframe()
        +factor_delay()
        +factor_memory()
        +calculate()
    }
    class SingleFactor {
        +name()
        +dependency_schema()
        +validate()
        +factor_shift()
        +calculate()
        +factor_calculations()
    }
    BaseFactor <|-- SingleFactor
```

## src/factorframe/factor/composite

`CompositeFactor` (composite_factor.py), `CorrCompositeFactor` (corr_composite.py), `MeanCompositeFactor` (mean_composite.py), `RegressionCompositeFactor` (regression_composite.py)

```mermaid
classDiagram
    class CompositeFactor {
        +__init__()
        +timeframe()
    }
    class CorrCompositeFactor {
        +__init__()
        +timeframe()
        +factor_delay()
        +factor_memory()
        +safe_corr()
        +calculate()
    }
    class MeanCompositeFactor {
        +__init__()
        +timeframe()
        +factor_delay()
        +factor_memory()
        +calculate()
    }
    class RegressionCompositeFactor {
        +__init__()
        +timeframe()
        +factor_delay()
        +factor_memory()
        +calculate()
    }
    BaseFactor <|-- CompositeFactor
    CompositeFactor --> TimeFrame
    CompositeFactor <|-- CorrCompositeFactor
    CorrCompositeFactor --> TimeFrame
    CompositeFactor <|-- MeanCompositeFactor
    MeanCompositeFactor --> TimeFrame
    CompositeFactor <|-- RegressionCompositeFactor
    RegressionCompositeFactor --> TimeFrame
```

## src/factorframe/metric

`MetricsInputSchema` (metric.py), `MetricType` (metric.py), `MetricStrategy` and concrete metric strategies, `Metrics` (metric.py)

```mermaid
classDiagram
    class MetricsInputSchema {
        date
        ticker
        price
        weight
    }
    class Metrics {
        +__init__()
        +calculate()
    }
    class MetricStrategy {
        +calculate()
    }
    class TotalReturns
    class AnnualizedVolatility
    class SharpeRatio
    class MaxDrawdown
    class TickerTotalReturns
    class TickerAnnualizedVolatility
    class TickerSharpeRatio
    class TickerMaxDrawdown
    class TickerAverageReturn
    class TickerAverageWeight
    MetricStrategy <|-- TotalReturns
    MetricStrategy <|-- AnnualizedVolatility
    MetricStrategy <|-- SharpeRatio
    MetricStrategy <|-- MaxDrawdown
    MetricStrategy <|-- TickerTotalReturns
    MetricStrategy <|-- TickerAnnualizedVolatility
    MetricStrategy <|-- TickerSharpeRatio
    MetricStrategy <|-- TickerMaxDrawdown
    MetricStrategy <|-- TickerAverageReturn
    MetricStrategy <|-- TickerAverageWeight
    Metrics --> MetricStrategy
```

## src/factorframe/portfolio

`AllocationType` (allocation_type.py), `PortfolioSchema` (base_portfolio.py), `BasePortfolio` (base_portfolio.py), `FactorPortfolio` (factor_portfolio.py), `WeightingType` (weighting.py)

```mermaid
classDiagram
    class AllocationType {
        +__init__()
    }
    class PortfolioSchema {
        date
        ticker
        weight
    }
    class BasePortfolio {
        +timeframe()
        +weighting()
        +allocation()
        +calculate()
    }
    class FactorPortfolio {
        +__init__()
        +timeframe()
        +weighting()
        +allocation()
        +calculate()
    }
    class WeightingType {
        +__init__()
    }
    BasePortfolio <|-- FactorPortfolio
    FactorPortfolio --> AllocationType
    FactorPortfolio --> TimeFrame
    FactorPortfolio --> WeightingType
```

## src/factorframe/stresstest

`BaseStressTest` (base_stresstest.py)

```mermaid
classDiagram
    class BaseStressTest {
        +portfolio()
        +execute()
    }
```

## src/factorframe/utils

`DataProcessor` (data_processor.py), `TimeFrame` (timeframe.py)

```mermaid
classDiagram
    class DataProcessor {
        +last_market_date()
        +to_utc_date()
        +extract_calendar_horizons()
        +safe_merge()
        +choose_merge_timeframe()
    }
    class TimeFrame {
    }
```
