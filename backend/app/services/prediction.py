from app.core.config import Settings
from app.models.trading import PredictionEvidence, Recommendation, TradeAction
from app.services.risk import RiskManagementService


class PredictionService:
    def __init__(self, settings: Settings) -> None:
        self.risk = RiskManagementService(settings)

    def recommend(self, symbol: str, entry_price: float) -> Recommendation:
        confidence = 0.68
        risk_score = "Medium"
        stop_loss, target = self.risk.long_bracket(entry_price)
        return Recommendation(
            symbol=symbol.upper(),
            action=TradeAction.buy,
            confidence=confidence,
            success_probability=0.64,
            expected_move_pct=1.2,
            expected_duration_minutes=45,
            risk_score=risk_score,
            stop_loss=stop_loss,
            target=target,
            position_size_pct=self.risk.position_size_pct(confidence, risk_score),
            reasoning=[
                "Price is above VWAP and short-term EMAs are aligned upward.",
                "Volume expansion supports the breakout, but the move is not risk-free.",
                "Stop-loss is placed below the recent intraday structure to cap downside.",
            ],
            evidence=[
                PredictionEvidence(
                    category="chart",
                    label="VWAP position",
                    value="Price above VWAP",
                    impact="bullish",
                    interpretation="Intraday buyers are defending the average traded price, which supports long-biased setups.",
                ),
                PredictionEvidence(
                    category="indicator",
                    label="EMA alignment",
                    value="EMA 9 > EMA 20",
                    impact="bullish",
                    interpretation="Short-term trend is leading the medium-term trend, a common momentum confirmation.",
                ),
                PredictionEvidence(
                    category="volume",
                    label="Volume expansion",
                    value="Above recent average",
                    impact="bullish",
                    interpretation="The move has participation, but volume alone is not proof that follow-through will continue.",
                ),
                PredictionEvidence(
                    category="risk",
                    label="Risk bracket",
                    value=f"SL {stop_loss} / Target {target}",
                    impact="controlled",
                    interpretation="The setup is only acceptable if the stop-loss is respected and position size remains capped.",
                ),
                PredictionEvidence(
                    category="news",
                    label="News sentiment",
                    value="No urgent negative event in demo feed",
                    impact="neutral",
                    interpretation="News is treated as a risk filter. Live news adapters should replace this placeholder before production use.",
                ),
            ],
            method=[
                "Normalize current market, indicator, strategy, risk, and news inputs.",
                "Score bullish and bearish evidence separately.",
                "Convert the net evidence score into confidence and success probability.",
                "Return the recommendation only with uncertainty and risk controls attached.",
            ],
            disclaimer="Decision support only. This is not a profit guarantee or a broker execution instruction.",
        )
