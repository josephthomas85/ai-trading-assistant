export type ScannerItem = {
  symbol: string;
  action: "Buy" | "Hold" | "Sell";
  success_probability: number;
  expected_move_pct: number;
  risk_score: string;
  setup: string;
  indicators: {
    score?: number;
    rsi_14?: number | null;
    adx_14?: number | null;
    cci_20?: number | null;
    stochastic_rsi_14?: number | null;
    supertrend?: string | null;
    trend?: string;
    momentum?: string;
  };
};

export type Recommendation = {
  confidence: number;
  risk_score: string;
  expected_move_pct: number;
  reasoning: string[];
  evidence: Array<{
    category: string;
    label: string;
    value: string;
    impact: string;
    interpretation: string;
  }>;
  method: string[];
};

export type ActiveTrade = {
  symbol: string;
  entry: number;
  stop_loss: number;
  target: number;
  monitor_action: string;
};

export type BacktestSummary = {
  symbol: string;
  strategy: string;
  win_rate: number;
  profit_factor: number;
  max_drawdown: number;
  expectancy: number;
  total_pnl: number;
  trades: Array<{ pnl: number; exit_reason: string }>;
};

export type BacktestResponse = {
  backtest: BacktestSummary;
  run_id?: string;
};

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export const fallbackScanner: ScannerItem[] = [
  {
    symbol: "RELIANCE",
    action: "Buy",
    success_probability: 0.68,
    expected_move_pct: 1.4,
    risk_score: "Medium",
    setup: "EMA/VWAP momentum continuation",
    indicators: { score: 72, rsi_14: 61, adx_14: 24, cci_20: 118, stochastic_rsi_14: 68, supertrend: "bullish", trend: "bullish", momentum: "expanding" }
  },
  {
    symbol: "HDFCBANK",
    action: "Hold",
    success_probability: 0.54,
    expected_move_pct: 0.3,
    risk_score: "Low",
    setup: "Mixed signal, wait for confirmation",
    indicators: { score: 55, rsi_14: 52, adx_14: 18, cci_20: 24, stochastic_rsi_14: 48, supertrend: "neutral", trend: "mixed", momentum: "neutral" }
  },
  {
    symbol: "INFY",
    action: "Sell",
    success_probability: 0.61,
    expected_move_pct: -0.8,
    risk_score: "Medium",
    setup: "Relative weakness below moving averages",
    indicators: { score: 34, rsi_14: 41, adx_14: 22, cci_20: -96, stochastic_rsi_14: 30, supertrend: "bearish", trend: "bearish", momentum: "fading" }
  }
];

export const fallbackRecommendation: Recommendation = {
  confidence: 0.68,
  risk_score: "Medium",
  expected_move_pct: 1.2,
  reasoning: [
    "Price reclaimed VWAP while sector strength improved over the last 15 minutes.",
    "RSI is rising without an overbought reading; volume is above the 20-period average.",
    "Risk is capped below the opening range low with a 1:2.1 projected reward ratio."
  ],
  evidence: [
    {
      category: "chart",
      label: "VWAP position",
      value: "Price above VWAP",
      impact: "bullish",
      interpretation: "Intraday buyers are defending the average traded price."
    },
    {
      category: "indicator",
      label: "EMA alignment",
      value: "EMA 9 > EMA 20",
      impact: "bullish",
      interpretation: "Short-term trend is leading the medium-term trend."
    },
    {
      category: "news",
      label: "News sentiment",
      value: "No urgent negative event",
      impact: "neutral",
      interpretation: "News is used as a risk filter before trade confirmation."
    }
  ],
  method: [
    "Normalize chart, indicator, news, strategy, and risk inputs.",
    "Score bullish and bearish evidence separately.",
    "Convert net evidence into probability with risk controls attached."
  ]
};

export const fallbackTrades: ActiveTrade[] = [
  { symbol: "TATASTEEL", entry: 184.2, stop_loss: 181.8, target: 188.9, monitor_action: "Trail Stop" },
  { symbol: "ICICIBANK", entry: 1124.5, stop_loss: 1111, target: 1151, monitor_action: "Hold" }
];

export const fallbackBacktest: BacktestSummary = {
  symbol: "RELIANCE",
  strategy: "momentum_breakout",
  win_rate: 0.58,
  profit_factor: 1.42,
  max_drawdown: 0.036,
  expectancy: 420,
  total_pnl: 5040,
  trades: [{ pnl: 840, exit_reason: "target" }, { pnl: -500, exit_reason: "stop_loss" }]
};

async function getJson<T>(path: string, fallback: T, init?: RequestInit): Promise<T> {
  try {
    const response = await fetch(`${API_URL}${path}`, {
      ...init,
      cache: "no-store",
      headers: {
        "content-type": "application/json",
        ...init?.headers
      }
    });
    if (!response.ok) {
      return fallback;
    }
    return (await response.json()) as T;
  } catch {
    return fallback;
  }
}

export async function getDashboardData() {
  const [scanner, recommendation, trades, backtest] = await Promise.all([
    getJson<{ results: ScannerItem[] }>("/api/scanner", { results: fallbackScanner }),
    getJson<{ recommendation: Recommendation }>(
      "/api/recommendation",
      { recommendation: fallbackRecommendation },
      {
        method: "POST",
        body: JSON.stringify({ symbol: "RELIANCE", capital: 100000, entry_price: 2500 })
      }
    ),
    getJson<{ trades: ActiveTrade[] }>("/api/trades/active", { trades: fallbackTrades }),
    getJson<BacktestResponse>(
      "/api/backtests/run",
      { backtest: fallbackBacktest },
      {
        method: "POST",
        body: JSON.stringify({
          symbol: "RELIANCE",
          strategy: "momentum_breakout",
          timeframe: "1m",
          limit: 240,
          initial_capital: 100000,
          risk_per_trade_pct: 0.5,
          slippage_pct: 0.03,
          costs_pct: 0.05
        })
      }
    )
  ]);

  return {
    scanner: scanner.results,
    recommendation: recommendation.recommendation,
    trades: trades.trades,
    backtest: backtest.backtest,
    backtestRunId: backtest.run_id
  };
}
