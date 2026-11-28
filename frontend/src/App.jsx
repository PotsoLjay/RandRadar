import { useCallback, useEffect, useState } from "react";
import { analyse, correct, getCategories, upload } from "./api";
import {
  AnomalyCard,
  CategoryBars,
  FeesCard,
  ForecastCard,
  RecurringCard,
  StatCards,
  TransactionsTable,
  TrendChart,
  UploadCard,
} from "./components";

export default function App() {
  const [file, setFile] = useState(null);
  const [insights, setInsights] = useState(null);
  const [transactions, setTransactions] = useState([]);
  const [bank, setBank] = useState("");
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(false);
  const [savingKey, setSavingKey] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getCategories()
      .then(setCategories)
      .catch(() => {});
  }, []);

  const run = useCallback(async (selected) => {
    const [analysis, uploaded] = await Promise.all([
      analyse(selected),
      upload(selected),
    ]);
    setInsights(analysis.insights);
    setBank(analysis.bank);
    setTransactions(
      [...uploaded.transactions].sort((a, b) => b.date.localeCompare(a.date)),
    );
  }, []);

  const handleFile = async (selected) => {
    setLoading(true);
    setError("");
    try {
      setFile(selected);
      await run(selected);
    } catch (err) {
      setInsights(null);
      setTransactions([]);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleDemo = async () => {
    const res = await fetch(`${import.meta.env.BASE_URL}demo_statement.csv`);
    const blob = await res.blob();
    handleFile(new File([blob], "demo_statement.csv", { type: "text/csv" }));
  };

  const handleCorrect = async (tx, category) => {
    setSavingKey(tx.description);
    setError("");
    try {
      await correct(tx.description, category);
      await run(file);
    } catch (err) {
      setError(err.message);
    } finally {
      setSavingKey(null);
    }
  };

  return (
    <div className="page">
      <header className="top">
        <div>
          <h1>
            <span className="dot" /> RandRadar
          </h1>
          <p className="muted">
            See where your rands go. Works with South African bank statements.
          </p>
        </div>
        {bank && <span className="pill">Detected: {bank}</span>}
      </header>

      <UploadCard
        onFile={handleFile}
        onDemo={handleDemo}
        loading={loading}
        fileName={file?.name}
      />

      {error && (
        <div className="error" role="alert">
          {error}
        </div>
      )}

      {insights && (
        <>
          <StatCards insights={insights} />
          <div className="grid two">
            <TrendChart
              trend={insights.monthly_trend}
              forecast={insights.forecast}
            />
            <CategoryBars totals={insights.category_totals} />
          </div>
          <div className="grid three">
            <RecurringCard recurring={insights.recurring} />
            <FeesCard fees={insights.fees} />
            <ForecastCard forecast={insights.forecast} />
          </div>
          <AnomalyCard anomalies={insights.anomalies} />
          <TransactionsTable
            transactions={transactions}
            categories={categories}
            onCorrect={handleCorrect}
            savingKey={savingKey}
          />
        </>
      )}

      <footer className="muted small">
        Statements are processed in memory and never stored. Corrections are the
        only thing saved.
      </footer>
    </div>
  );
}
