import { useEffect, useState } from "react";

import { ApiError, apiGet, apiPost } from "./api";

interface Wallet {
  id: number;
  chain: string;
  address: string;
  label?: string | null;
  created_at: string;
}

interface WalletActivity {
  id: number;
  wallet_id: number;
  chain: string;
  tx_hash: string;
  event_type: string;
  direction: string;
  asset?: string | null;
  amount?: number | null;
  counterparty?: string | null;
  block_number?: number | null;
  occurred_at?: string | null;
  raw: Record<string, unknown>;
  created_at: string;
}

interface AppFlags {
  mock_scoring: boolean;
  mock_signals: boolean;
  mock_backtesting: boolean;
  mock_paper_trading: boolean;
  paper_trading_only: boolean;
  read_only_ingestion: boolean;
}

interface AppConfig {
  allowed_chains: string[];
  providers: Record<string, string[]>;
  ethereum_ingestion_configured: boolean;
  app_flags: AppFlags;
}

interface Score {
  id: number;
  wallet_id: number;
  score: number;
  explanation?: string | null;
  created_at: string;
}

interface Signal {
  id: number;
  wallet_id: number;
  wallet_address?: string | null;
  signal_type: string;
  score: number;
  confidence: number;
  explanation?: string | null;
  created_at: string;
}

interface Backtest {
  id: number;
  strategy_name: string;
  params: Record<string, unknown>;
  metrics?: Record<string, unknown> | null;
  started_at: string;
  finished_at?: string | null;
}

interface PaperTrade {
  id: number;
  strategy_name: string;
  side: string;
  quantity: number;
  price?: number | null;
  status: string;
  extra?: Record<string, unknown> | null;
  created_at: string;
}

const EVM_ADDRESS_RE = /^0x[a-fA-F0-9]{40}$/;
const SOL_ADDRESS_RE = /^[1-9A-HJ-NP-Za-km-z]{32,44}$/;

function validateWalletInput(
  chain: string,
  address: string,
  allowedChains: string[] = []
): string | null {
  if (!chain) {
    return "Chain is required.";
  }
  if (allowedChains.length > 0 && !allowedChains.includes(chain)) {
    return "Selected chain is not allowed by the backend.";
  }
  if (!address) {
    return "Wallet address is required.";
  }
  if (chain === "ethereum" && !EVM_ADDRESS_RE.test(address)) {
    return "Invalid ethereum address format (0x + 40 hex chars).";
  }
  if (chain === "solana" && !SOL_ADDRESS_RE.test(address)) {
    return "Invalid solana address format (base58, length 32-44).";
  }
  return null;
}

function App() {
  const [health, setHealth] = useState<string>("checking...");
  const [config, setConfig] = useState<AppConfig | null>(null);
  const [wallets, setWallets] = useState<Wallet[]>([]);
  const [chain, setChain] = useState("ethereum");
  const [address, setAddress] = useState("");
  const [label, setLabel] = useState("");
  const [activityCounts, setActivityCounts] = useState<Record<number, number | null>>(
    {}
  );
  const [ingestResults, setIngestResults] = useState<Record<number, number>>({});
  const [scoresByWallet, setScoresByWallet] = useState<Record<number, Score>>({});
  const [lastScore, setLastScore] = useState<Score | null>(null);
  const [lastSignals, setLastSignals] = useState<Signal[]>([]);
  const [lastBacktest, setLastBacktest] = useState<Backtest | null>(null);
  const [lastTrade, setLastTrade] = useState<PaperTrade | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadWallets = async () => {
    const data = await apiGet<Wallet[]>("/wallets");
    setWallets(data);
    await loadActivityCounts(data);
  };

  const loadActivityCounts = async (items: Wallet[]) => {
    const entries = await Promise.all(
      items.map(async (wallet) => {
        try {
          const activity = await apiGet<WalletActivity[]>(
            `/wallets/${wallet.id}/activity`
          );
          return [wallet.id, activity.length] as const;
        } catch {
          return [wallet.id, null] as const;
        }
      })
    );
    const next: Record<number, number | null> = {};
    for (const [walletId, count] of entries) {
      next[walletId] = count;
    }
    setActivityCounts((prev) => ({ ...prev, ...next }));
  };

  useEffect(() => {
    const boot = async () => {
      try {
        const cfg = await apiGet<AppConfig>("/config");
        setConfig(cfg);
        setChain((current) =>
          cfg.allowed_chains.includes(current) ? current : cfg.allowed_chains[0] || ""
        );
      } catch (err) {
        setError(err instanceof ApiError ? err.message : "Unknown error");
      }

      try {
        const data = await apiGet<{ status: string }>("/health");
        setHealth(data.status);
        await loadWallets();
      } catch (err) {
        setError(err instanceof ApiError ? err.message : "Unknown error");
        setHealth("offline");
      }
    };

    void boot();
  }, []);

  const handleCreateWallet = async (event: React.FormEvent) => {
    event.preventDefault();
    setError(null);
    const trimmedAddress = address.trim();
    const trimmedLabel = label.trim();
    const validationError = validateWalletInput(
      chain,
      trimmedAddress,
      config?.allowed_chains
    );
    if (validationError) {
      setError(validationError);
      return;
    }
    try {
      await apiPost<Wallet>("/wallets", {
        chain,
        address: trimmedAddress,
        label: trimmedLabel ? trimmedLabel : undefined,
      });
      setAddress("");
      setLabel("");
      await loadWallets();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unknown error");
    }
  };

  const handleScoreWallet = async (walletId: number) => {
    setError(null);
    try {
      const score = await apiGet<Score>(`/wallets/${walletId}/score`);
      setScoresByWallet((prev) => ({ ...prev, [walletId]: score }));
      setLastScore(score);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unknown error");
    }
  };

  const handleSignalsWallet = async (walletId: number) => {
    setError(null);
    try {
      const signals = await apiGet<Signal[]>(`/wallets/${walletId}/signals`);
      setLastSignals(signals);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unknown error");
    }
  };

  const formatSignal = (signal: Signal) => {
    const confidencePct = Math.round(signal.confidence * 100);
    const timestamp = new Date(signal.created_at).toLocaleString();
    return {
      type: signal.signal_type,
      confidence: `${confidencePct}%`,
      explanation: signal.explanation || "No explanation provided.",
      wallet: signal.wallet_address || "Unknown wallet",
      timestamp,
    };
  };

  const handleIngestActivity = async (wallet: Wallet) => {
    setError(null);
    if (!config?.providers?.[wallet.chain]?.length) {
      setError(`Ingestion unavailable for ${wallet.chain}.`);
      return;
    }
    try {
      const ingested = await apiPost<WalletActivity[]>(
        `/wallets/${wallet.id}/activity/ingest?limit=25`
      );
      setIngestResults((prev) => ({ ...prev, [wallet.id]: ingested.length }));
      const activity = await apiGet<WalletActivity[]>(
        `/wallets/${wallet.id}/activity`
      );
      setActivityCounts((prev) => ({ ...prev, [wallet.id]: activity.length }));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unknown error");
    }
  };

  const activityStatus = (walletId: number) => {
    const count = activityCounts[walletId];
    if (count === null || count === undefined) {
      return "Activity: not loaded";
    }
    if (count === 0) {
      return "No activity ingested yet";
    }
    return `Activity: ${count} events`;
  };

  const handleBacktest = async () => {
    setError(null);
    try {
      const backtest = await apiPost<Backtest>("/backtests", {
        strategy_name: "demo-momentum",
        params: { horizon_days: 30, min_score: 50 },
      });
      setLastBacktest(backtest);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unknown error");
    }
  };

  const handlePaperTrade = async () => {
    setError(null);
    try {
      const trade = await apiPost<PaperTrade>("/paper-trades", {
        strategy_name: "demo-momentum",
        side: "buy",
        quantity: 1,
        price: 0,
        extra: { note: "demo paper trade" },
      });
      setLastTrade(trade);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unknown error");
    }
  };

  return (
    <div className="page">
      <header className="hero">
        <div>
          <p className="eyebrow">Wallet Intelligence MVP</p>
          <h1>Track wallet behavior and test signals fast.</h1>
          <p className="subhead">
            Minimal MVP scaffold to ingest wallets, score activity, generate signals,
            and run paper trading loops.
          </p>
        </div>
        <div className="status">
          <span className={health === "ok" ? "dot ok" : "dot"}></span>
          <span>API status: {health}</span>
        </div>
      </header>

      {error && <div className="card error">{error}</div>}
      {config && !config.ethereum_ingestion_configured && (
        <div className="card error">
          Ethereum ingestion is not configured. Set ALCHEMY_API_KEY in the backend
          environment to enable ingestion.
        </div>
      )}

      <section className="grid">
        <div className="card">
          <h2>Wallet Ingestion</h2>
          {config && (
            <p className="muted">
              Ethereum ingestion:{" "}
              {config.ethereum_ingestion_configured ? "available" : "not configured"}
            </p>
          )}
          <form onSubmit={handleCreateWallet} className="form">
            <select
              value={chain}
              onChange={(event) => setChain(event.target.value)}
              required
              disabled={!config?.allowed_chains?.length}
            >
              {config?.allowed_chains?.length ? (
                config.allowed_chains.map((item) => (
                  <option key={item} value={item}>
                    {item}
                  </option>
                ))
              ) : (
                <option value="">Loading chains...</option>
              )}
            </select>
            <input
              placeholder="Wallet address"
              value={address}
              onChange={(event) => setAddress(event.target.value)}
              required
            />
            <input
              placeholder="Label (optional)"
              value={label}
              onChange={(event) => setLabel(event.target.value)}
            />
            <button type="submit">Add Wallet</button>
          </form>
          <ul className="list">
            {wallets.map((wallet) => {
              const canIngest = Boolean(config?.providers?.[wallet.chain]?.length);
              return (
                <li key={wallet.id}>
                  <div>
                    <strong>{wallet.label || "Unlabeled"}</strong>
                    <span className="mono">
                      {wallet.chain} - {wallet.address}
                    </span>
                    <span className="muted">{activityStatus(wallet.id)}</span>
                    {ingestResults[wallet.id] !== undefined && (
                      <span className="muted">
                        Ingested {ingestResults[wallet.id]} new events
                      </span>
                    )}
                  {scoresByWallet[wallet.id] ? (
                    <>
                      <span className="muted">
                        Latest score: {scoresByWallet[wallet.id].score}
                      </span>
                      {scoresByWallet[wallet.id].explanation && (
                        <span className="muted">
                          Explanation: {scoresByWallet[wallet.id].explanation}
                        </span>
                      )}
                    </>
                  ) : (
                    <span className="muted">Latest score: not computed</span>
                  )}
                  {activityCounts[wallet.id] === 0 && (
                    <span className="muted">
                      Score may be low until activity is ingested.
                    </span>
                  )}
                    {config && !canIngest && (
                      <span className="muted">
                        Ingestion unavailable for this chain.
                      </span>
                    )}
                  </div>
                  <div className="actions">
                    <button onClick={() => handleIngestActivity(wallet)} disabled={!canIngest}>
                      Ingest Activity
                    </button>
                    <button onClick={() => handleScoreWallet(wallet.id)}>Score</button>
                    <button onClick={() => handleSignalsWallet(wallet.id)}>Signals</button>
                  </div>
                </li>
              );
            })}
          </ul>
        </div>

        <div className="card">
          <h2>Scoring + Signals</h2>
          <p className="muted">Latest scoring and signal output from the API.</p>
          <div className="list">
            {!lastScore && (
              <div className="muted">No score yet. Ingest activity, then score.</div>
            )}
            {lastScore && (
              <div className="signal">
                <div>
                  <strong>Score: {lastScore.score}</strong>
                  <span className="muted">
                    {new Date(lastScore.created_at).toLocaleString()}
                  </span>
                </div>
                {lastScore.explanation && (
                  <div className="muted">
                    Explanation: {lastScore.explanation}
                  </div>
                )}
              </div>
            )}
          </div>
          <div className="list">
            {lastSignals.length === 0 && (
              <div className="muted">
                No signals yet. Ingest activity, then score to generate signals.
              </div>
            )}
            {lastSignals.map((signal) => {
              const summary = formatSignal(signal);
              return (
                <div key={signal.id} className="signal">
                  <div>
                    <strong>{summary.type.toUpperCase()}</strong>
                    <span className="muted">Confidence: {summary.confidence}</span>
                    <span className="muted">Wallet: {summary.wallet}</span>
                    <span className="muted">{summary.timestamp}</span>
                  </div>
                  <div className="muted">Explanation: {summary.explanation}</div>
                </div>
              );
            })}
          </div>
        </div>

        <div className="card">
          <h2>Backtesting</h2>
          <p className="muted">Run a demo backtest to validate signal logic.</p>
          <button onClick={handleBacktest}>Run Demo Backtest</button>
          <div className="codeblock">
            <pre>{JSON.stringify(lastBacktest, null, 2)}</pre>
          </div>
        </div>

        <div className="card">
          <h2>Paper Trading</h2>
          <p className="muted">Simulated order placement only (no real trades).</p>
          <button onClick={handlePaperTrade}>Place Demo Paper Trade</button>
          <div className="codeblock">
            <pre>{JSON.stringify(lastTrade, null, 2)}</pre>
          </div>
        </div>
      </section>
    </div>
  );
}

export default App;


