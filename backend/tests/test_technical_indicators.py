from app.services.scanner import ScannerService, demo_candles
from app.services.technical_indicators import TechnicalIndicatorService


def test_indicator_snapshot_scores_bullish_demo_data() -> None:
    snapshot = TechnicalIndicatorService().snapshot("RELIANCE", "1m", demo_candles("RELIANCE"))

    assert snapshot.symbol == "RELIANCE"
    assert snapshot.ema_9 is not None
    assert snapshot.rsi_14 is not None
    assert snapshot.bollinger_upper is not None
    assert snapshot.adx_14 is not None
    assert snapshot.obv is not None
    assert snapshot.cci_20 is not None
    assert snapshot.stochastic_rsi_14 is not None
    assert snapshot.score > 50
    assert snapshot.trend in {"bullish", "mixed"}


def test_scanner_uses_indicator_score() -> None:
    results = ScannerService().top_intraday_setups()

    assert len(results) == 3
    assert all("score" in result.indicators for result in results)
    assert results[0].success_probability >= results[-1].success_probability
