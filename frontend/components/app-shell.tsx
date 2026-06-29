"use client";

import type { CSSProperties } from "react";
import { useMemo, useState } from "react";
import {
  Activity,
  Bell,
  CandlestickChart,
  Gauge,
  ListFilter,
  RefreshCw,
  ShieldCheck,
  SlidersHorizontal,
  WalletCards
} from "lucide-react";
import type { ActiveTrade, BacktestSummary, Recommendation, ScannerItem } from "@/lib/api";

const candles = [42, 58, 38, 72, 64, 88, 76, 94, 82, 108, 96, 118, 92, 86, 106, 128, 116, 136];
const watchlistSymbols = ["RELIANCE", "HDFCBANK", "INFY", "TATASTEEL", "ICICIBANK"];

type DashboardData = {
  scanner: ScannerItem[];
  recommendation: Recommendation;
  trades: ActiveTrade[];
  backtest: BacktestSummary;
  backtestRunId?: string;
};

type View = "dashboard" | "scanner" | "portfolio" | "alerts" | "risk" | "backtest" | "watchlist";

type Props = {
  dashboard: DashboardData;
};

function formatPercent(value: number) {
  return `${Math.round(value * 100)}%`;
}

function formatMove(value: number) {
  return `${value > 0 ? "+" : ""}${value.toFixed(1)}%`;
}

function formatPrice(value: number) {
  return new Intl.NumberFormat("en-IN", {
    maximumFractionDigits: 2,
    minimumFractionDigits: 2
  }).format(value);
}

export function TradingAppShell({ dashboard }: Props) {
  const [view, setView] = useState<View>("dashboard");
  const [showFilters, setShowFilters] = useState(false);
  const [selectedSymbol, setSelectedSymbol] = useState("RELIANCE");
  const [alertsArmed, setAlertsArmed] = useState(false);
  const [refreshCount, setRefreshCount] = useState(0);

  const topSignal = dashboard.scanner[0];
  const recommendation = dashboard.recommendation;
  const backtest = dashboard.backtest;
  const filteredScanner = useMemo(() => {
    if (!showFilters) {
      return dashboard.scanner;
    }
    return dashboard.scanner.filter((stock) => stock.action !== "Hold");
  }, [dashboard.scanner, showFilters]);

  function refreshDashboard() {
    setRefreshCount((value) => value + 1);
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <button className="brand brand-button" type="button" onClick={() => setView("dashboard")} aria-label="Go to dashboard">
          <div className="mark">AI</div>
          <div>
            <h1>AITA</h1>
            <p>Intraday probability desk</p>
          </div>
        </button>
        <div className="status-pill" aria-label="Market status">
          <span className="status-dot" />
          Live market
        </div>
      </header>

      <nav className="desktop-nav" aria-label="Workspace">
        <button className={view === "dashboard" ? "active" : ""} type="button" onClick={() => setView("dashboard")}>
          <CandlestickChart size={18} /> Dashboard
        </button>
        <button className={view === "scanner" ? "active" : ""} type="button" onClick={() => setView("scanner")}>
          <Activity size={18} /> Scanner
        </button>
        <button className={view === "backtest" ? "active" : ""} type="button" onClick={() => setView("backtest")}>
          <SlidersHorizontal size={18} /> Backtest
        </button>
        <button className={view === "watchlist" ? "active" : ""} type="button" onClick={() => setView("watchlist")}>
          <WalletCards size={18} /> Watchlist
        </button>
        <button className={view === "risk" ? "active" : ""} type="button" onClick={() => setView("risk")}>
          <Gauge size={18} /> Risk
        </button>
      </nav>

      {view === "dashboard" && (
        <section className="grid" aria-label="Trading dashboard">
          <SignalPanel recommendation={recommendation} onRefresh={refreshDashboard} onFilter={() => setShowFilters((value) => !value)} refreshCount={refreshCount} />
          <ScannerPanel scanner={filteredScanner} showFilters={showFilters} onSelectSymbol={setSelectedSymbol} onOpenScanner={() => setView("scanner")} />
          <TradesPanel trades={dashboard.trades} />
          <BacktestPanel backtest={backtest} runId={dashboard.backtestRunId} onOpenBacktest={() => setView("backtest")} />
          <RiskPanel topSignal={topSignal} alertsArmed={alertsArmed} onToggleAlerts={() => setAlertsArmed((value) => !value)} />
          <WatchlistPanel selectedSymbol={selectedSymbol} onSelectSymbol={setSelectedSymbol} />
        </section>
      )}

      {view === "scanner" && (
        <section className="single-view">
          <ScannerPanel scanner={filteredScanner} showFilters={showFilters} onSelectSymbol={setSelectedSymbol} onOpenScanner={() => setView("scanner")} expanded />
          <SignalPanel recommendation={recommendation} onRefresh={refreshDashboard} onFilter={() => setShowFilters((value) => !value)} refreshCount={refreshCount} compact />
        </section>
      )}

      {view === "portfolio" && (
        <section className="single-view">
          <TradesPanel trades={dashboard.trades} expanded />
          <WatchlistPanel selectedSymbol={selectedSymbol} onSelectSymbol={setSelectedSymbol} />
        </section>
      )}

      {view === "alerts" && (
        <section className="single-view">
          <RiskPanel topSignal={topSignal} alertsArmed={alertsArmed} onToggleAlerts={() => setAlertsArmed((value) => !value)} expanded />
          <section className="panel">
            <div className="panel-header">
              <div>
                <h2>Alerts</h2>
                <p>{alertsArmed ? "Monitoring stop-loss, target, momentum, and news signals" : "Alerts are paused"}</p>
              </div>
              <Bell size={20} aria-hidden="true" />
            </div>
            <div className="panel-body trade-list">
              {["Stop-loss probability rising", "Momentum weakening", "Target reached", "Breaking news filter"].map((alert) => (
                <article className="trade-row" key={alert}>
                  <div className="trade-top">
                    <span className="symbol">{alert}</span>
                    <span className={`tag ${alertsArmed ? "" : "warn"}`}>{alertsArmed ? "Armed" : "Paused"}</span>
                  </div>
                </article>
              ))}
            </div>
          </section>
        </section>
      )}

      {view === "risk" && (
        <section className="single-view">
          <RiskPanel topSignal={topSignal} alertsArmed={alertsArmed} onToggleAlerts={() => setAlertsArmed((value) => !value)} expanded />
          <BacktestPanel backtest={backtest} runId={dashboard.backtestRunId} onOpenBacktest={() => setView("backtest")} />
        </section>
      )}

      {view === "backtest" && (
        <section className="single-view">
          <BacktestPanel backtest={backtest} runId={dashboard.backtestRunId} onOpenBacktest={() => setView("backtest")} expanded />
          <section className="panel">
            <div className="panel-header">
              <div>
                <h2>Backtest controls</h2>
                <p>Configured for RELIANCE / momentum breakout</p>
              </div>
              <SlidersHorizontal size={20} aria-hidden="true" />
            </div>
            <div className="panel-body control-grid">
              {["Strategy: Momentum Breakout", "Timeframe: 1m", "Risk: 0.5%", "Costs: 0.05%", "Slippage: 0.03%"].map((item) => (
                <button className="symbol-chip" type="button" key={item}>{item}</button>
              ))}
            </div>
          </section>
        </section>
      )}

      {view === "watchlist" && (
        <section className="single-view">
          <WatchlistPanel selectedSymbol={selectedSymbol} onSelectSymbol={setSelectedSymbol} expanded />
          <ScannerPanel scanner={filteredScanner} showFilters={showFilters} onSelectSymbol={setSelectedSymbol} onOpenScanner={() => setView("scanner")} />
        </section>
      )}

      <nav className="bottom-nav" aria-label="Primary">
        <button className={view === "dashboard" ? "active" : ""} type="button" aria-label="Dashboard" onClick={() => setView("dashboard")}><CandlestickChart size={21} /></button>
        <button className={view === "scanner" ? "active" : ""} type="button" aria-label="Scanner" onClick={() => setView("scanner")}><Activity size={21} /></button>
        <button className={view === "portfolio" ? "active" : ""} type="button" aria-label="Portfolio" onClick={() => setView("portfolio")}><WalletCards size={21} /></button>
        <button className={view === "alerts" ? "active" : ""} type="button" aria-label="Alerts" onClick={() => setView("alerts")}><Bell size={21} /></button>
        <button className={view === "risk" ? "active" : ""} type="button" aria-label="Risk" onClick={() => setView("risk")}><Gauge size={21} /></button>
      </nav>
    </main>
  );
}

function SignalPanel({
  recommendation,
  onRefresh,
  onFilter,
  refreshCount,
  compact = false
}: {
  recommendation: Recommendation;
  onRefresh: () => void;
  onFilter: () => void;
  refreshCount: number;
  compact?: boolean;
}) {
  return (
    <div className="panel">
      <div className="panel-header">
        <div>
          <h2>NIFTY 50 signal map</h2>
          <p>Probability-based decision support. No profit guarantees.</p>
        </div>
        <div className="toolbar">
          <button className="icon-button" type="button" title="Refresh scanner" aria-label="Refresh scanner" onClick={onRefresh}>
            <RefreshCw size={18} />
          </button>
          <button className="icon-button" type="button" title="Filter scanner" aria-label="Filter scanner" onClick={onFilter}>
            <ListFilter size={18} />
          </button>
        </div>
      </div>
      <div className="panel-body">
        {!compact && (
          <div className="chart" aria-label="Illustrative candlestick chart">
            {candles.map((height, index) => (
              <span
                className="candle"
                key={`${height}-${index}`}
                style={{
                  "--h": `${height}px`,
                  "--c": index % 5 === 2 ? "var(--red)" : "var(--green)"
                } as CSSProperties}
              />
            ))}
          </div>
        )}

        <div className="signal-grid">
          <div className="metric">
            <span>AI confidence</span>
            <strong>{formatPercent(recommendation.confidence)}</strong>
          </div>
          <div className="metric">
            <span>Risk score</span>
            <strong>{recommendation.risk_score}</strong>
          </div>
          <div className="metric">
            <span>Expected move</span>
            <strong>{formatMove(recommendation.expected_move_pct)}</strong>
          </div>
        </div>
        {refreshCount > 0 && <p className="trade-meta refresh-note">Refreshed {refreshCount} time{refreshCount === 1 ? "" : "s"} this session</p>}

        <ul className="reason-list">
          {recommendation.reasoning.map((reason) => (
            <li key={reason}>{reason}</li>
          ))}
        </ul>

        <div className="evidence-panel" aria-label="Prediction evidence">
          <div className="evidence-head">
            <h3>Prediction proof</h3>
            <span>{formatPercent(recommendation.confidence)} confidence</span>
          </div>
          <div className="evidence-grid">
            {recommendation.evidence.map((item) => (
              <article className="evidence-item" key={`${item.category}-${item.label}`}>
                <div>
                  <span className="evidence-category">{item.category}</span>
                  <strong>{item.label}</strong>
                </div>
                <p>{item.value}</p>
                <small>{item.interpretation}</small>
              </article>
            ))}
          </div>
          <ol className="method-list">
            {recommendation.method.map((step) => (
              <li key={step}>{step}</li>
            ))}
          </ol>
        </div>
      </div>
    </div>
  );
}

function ScannerPanel({
  scanner,
  showFilters,
  onSelectSymbol,
  onOpenScanner,
  expanded = false
}: {
  scanner: ScannerItem[];
  showFilters: boolean;
  onSelectSymbol: (symbol: string) => void;
  onOpenScanner: () => void;
  expanded?: boolean;
}) {
  return (
    <aside className="panel">
      <div className="panel-header">
        <div>
          <h2>Scanner</h2>
          <p>{showFilters ? "Showing actionable signals" : "Ranked opportunities"}</p>
        </div>
        <button className="icon-button" type="button" aria-label="Open scanner" title="Open scanner" onClick={onOpenScanner}>
          <Activity size={20} />
        </button>
      </div>
      <div className={`panel-body watchlist ${expanded ? "expanded-list" : ""}`}>
        {scanner.map((stock) => (
          <button className="stock-row stock-button" type="button" key={stock.symbol} onClick={() => onSelectSymbol(stock.symbol)}>
            <div className="stock-top">
              <span className="symbol">{stock.symbol}</span>
              <span className={`tag ${stock.action === "Sell" ? "sell" : stock.action === "Hold" ? "warn" : ""}`}>{stock.action}</span>
            </div>
            <div className="trade-meta">
              {stock.setup} / expected {formatMove(stock.expected_move_pct)}
            </div>
            <div className="trade-meta">
              Score {Math.round(stock.indicators.score ?? 0)} / RSI {Math.round(stock.indicators.rsi_14 ?? 0)} / ADX {Math.round(stock.indicators.adx_14 ?? 0)}
            </div>
            <div className="indicator-strip" aria-label={`${stock.symbol} indicator context`}>
              <span>{stock.indicators.trend ?? "mixed"}</span>
              <span>{stock.indicators.momentum ?? "neutral"}</span>
              <span>{stock.indicators.supertrend ?? "supertrend n/a"}</span>
            </div>
            <div className="probability" aria-label={`${formatPercent(stock.success_probability)} probability`}>
              <span style={{ "--p": formatPercent(stock.success_probability) } as CSSProperties} />
            </div>
          </button>
        ))}
      </div>
    </aside>
  );
}

function TradesPanel({ trades, expanded = false }: { trades: ActiveTrade[]; expanded?: boolean }) {
  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <h2>Active trades</h2>
          <p>Monitoring every few seconds after confirmation</p>
        </div>
        <ShieldCheck size={20} aria-hidden="true" />
      </div>
      <div className={`panel-body trade-list ${expanded ? "expanded-list" : ""}`}>
        {trades.map((trade) => (
          <article className="trade-row" key={trade.symbol}>
            <div className="trade-top">
              <span className="symbol">{trade.symbol}</span>
              <span className="tag">{trade.monitor_action}</span>
            </div>
            <div className="risk-row">
              <span>Entry</span>
              <strong>{formatPrice(trade.entry)}</strong>
            </div>
            <div className="risk-row">
              <span>Stop / Target</span>
              <strong>{formatPrice(trade.stop_loss)} / {formatPrice(trade.target)}</strong>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}

function BacktestPanel({ backtest, runId, onOpenBacktest, expanded = false }: { backtest: BacktestSummary; runId?: string; onOpenBacktest: () => void; expanded?: boolean }) {
  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <h2>Backtest</h2>
          <p>{backtest.symbol} / {backtest.strategy.replaceAll("_", " ")}</p>
        </div>
        <button className="icon-button" type="button" aria-label="Open backtest" title="Open backtest" onClick={onOpenBacktest}>
          <CandlestickChart size={20} />
        </button>
      </div>
      <div className="panel-body">
        <div className="risk-row">
          <span>Win rate</span>
          <strong>{formatPercent(backtest.win_rate)}</strong>
        </div>
        <div className="risk-row">
          <span>Profit factor</span>
          <strong>{backtest.profit_factor.toFixed(2)}</strong>
        </div>
        <div className="risk-row">
          <span>Max drawdown</span>
          <strong>{formatPercent(backtest.max_drawdown)}</strong>
        </div>
        <div className="risk-row">
          <span>Total PnL</span>
          <strong>{formatPrice(backtest.total_pnl)}</strong>
        </div>
        {expanded && (
          <div className="trade-list mini-trades">
            {backtest.trades.slice(0, 5).map((trade, index) => (
              <article className="trade-row" key={`${trade.exit_reason}-${index}`}>
                <div className="trade-top">
                  <span className="symbol">{trade.exit_reason}</span>
                  <span className={`tag ${trade.pnl >= 0 ? "" : "sell"}`}>{formatPrice(trade.pnl)}</span>
                </div>
              </article>
            ))}
          </div>
        )}
        <div className="trade-meta saved-run">
          {runId ? `Saved run ${runId}` : "Run storage ready"}
        </div>
      </div>
    </section>
  );
}

function RiskPanel({ topSignal, alertsArmed, onToggleAlerts, expanded = false }: { topSignal?: ScannerItem; alertsArmed: boolean; onToggleAlerts: () => void; expanded?: boolean }) {
  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <h2>Risk controls</h2>
          <p>Position sizing and daily loss guardrails</p>
        </div>
        <Gauge size={20} aria-hidden="true" />
      </div>
      <div className="panel-body">
        <div className="risk-row">
          <span>Risk per trade</span>
          <strong>0.5%</strong>
        </div>
        <div className="risk-row">
          <span>Daily loss limit</span>
          <strong>2.0%</strong>
        </div>
        <div className="risk-row">
          <span>Open exposure</span>
          <strong>{topSignal ? `${Math.round(topSignal.success_probability * 25)}%` : "0%"}</strong>
        </div>
        {expanded && (
          <div className="risk-row">
            <span>Alert state</span>
            <strong>{alertsArmed ? "Armed" : "Paused"}</strong>
          </div>
        )}
        <button className="primary-button" type="button" onClick={onToggleAlerts}>
          <Bell size={18} />
          {alertsArmed ? "Pause alerts" : "Arm alerts"}
        </button>
      </div>
    </section>
  );
}

function WatchlistPanel({ selectedSymbol, onSelectSymbol, expanded = false }: { selectedSymbol: string; onSelectSymbol: (symbol: string) => void; expanded?: boolean }) {
  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <h2>Watchlist</h2>
          <p>{expanded ? `Selected ${selectedSymbol}` : "Database-backed endpoint ready"}</p>
        </div>
        <WalletCards size={20} aria-hidden="true" />
      </div>
      <div className="panel-body symbol-grid">
        {watchlistSymbols.map((symbol) => (
          <button className={`symbol-chip ${selectedSymbol === symbol ? "selected" : ""}`} type="button" key={symbol} onClick={() => onSelectSymbol(symbol)}>
            {symbol}
          </button>
        ))}
      </div>
    </section>
  );
}
