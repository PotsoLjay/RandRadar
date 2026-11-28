import { useState } from "react";
import { monthLabel, zar, zarCents } from "./format";

export function UploadCard({ onFile, onDemo, loading, fileName }) {
  const [dragging, setDragging] = useState(false);

  const handleDrop = (event) => {
    event.preventDefault();
    setDragging(false);
    const file = event.dataTransfer.files?.[0];
    if (file) onFile(file);
  };

  return (
    <section
      className={`card upload ${dragging ? "dragging" : ""}`}
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={handleDrop}
    >
      <div>
        <h2>Upload a bank statement</h2>
        <p className="muted">
          Drop a CSV here. RandRadar detects the bank, categorises every
          transaction and works out where your money goes.{" "}
          {fileName && <strong>Loaded: {fileName}</strong>}
        </p>
      </div>
      <div className="upload-actions">
        <label className="button primary">
          {loading ? "Analysing..." : "Choose CSV"}
          <input
            type="file"
            accept=".csv,text/csv"
            hidden
            disabled={loading}
            onChange={(e) => e.target.files?.[0] && onFile(e.target.files[0])}
          />
        </label>
        <button className="button" onClick={onDemo} disabled={loading}>
          Try the demo statement
        </button>
      </div>
    </section>
  );
}

export function StatCards({ insights }) {
  const trend = insights.monthly_trend;
  const totalIn = trend.reduce((sum, m) => sum + Number(m.money_in), 0);
  const totalOut = trend.reduce((sum, m) => sum + Number(m.money_out), 0);
  const forecast = insights.forecast;

  const cards = [
    {
      label: "Money in",
      value: zar(totalIn),
      note: `${trend.length} month(s)`,
    },
    { label: "Money out", value: zar(totalOut), note: "all debits" },
    {
      label: "Bank fees",
      value: zarCents(insights.fees.total),
      note: `${insights.fees.count} charges`,
    },
    {
      label: "Fixed monthly costs",
      value: zar(insights.recurring.monthly_total),
      note: `${insights.recurring.items.length} recurring debits`,
    },
    {
      label: "Forecast spend",
      value: forecast ? zar(forecast.total) : "n/a",
      note: forecast ? monthLabel(forecast.next_month) : "not enough data",
    },
  ];

  return (
    <div className="stats">
      {cards.map((c) => (
        <div className="card stat" key={c.label}>
          <span className="muted small">{c.label}</span>
          <strong>{c.value}</strong>
          <span className="muted small">{c.note}</span>
        </div>
      ))}
    </div>
  );
}

export function TrendChart({ trend, forecast }) {
  const rows = trend.map((m) => ({
    key: m.month,
    moneyIn: Number(m.money_in),
    moneyOut: Number(m.money_out),
    forecast: false,
  }));
  if (forecast) {
    rows.push({
      key: forecast.next_month,
      moneyIn: 0,
      moneyOut: Number(forecast.total),
      forecast: true,
    });
  }

  const width = 640;
  const height = 240;
  const pad = { top: 16, right: 12, bottom: 34, left: 56 };
  const innerW = width - pad.left - pad.right;
  const innerH = height - pad.top - pad.bottom;
  const max =
    Math.max(1, ...rows.flatMap((r) => [r.moneyIn, r.moneyOut])) * 1.1;
  const slot = innerW / rows.length;
  const barW = Math.min(34, slot * 0.34);
  const y = (v) => pad.top + innerH - (v / max) * innerH;
  const ticks = [0, 0.5, 1].map((t) => t * max);

  return (
    <section className="card">
      <div className="card-head">
        <h2>Money in vs out</h2>
        <div className="legend">
          <span>
            <i className="swatch in" /> In
          </span>
          <span>
            <i className="swatch out" /> Out
          </span>
          {forecast && (
            <span>
              <i className="swatch fc" /> Forecast
            </span>
          )}
        </div>
      </div>
      <svg
        viewBox={`0 0 ${width} ${height}`}
        role="img"
        aria-label="Monthly money in and money out"
      >
        {ticks.map((t) => (
          <g key={t}>
            <line
              x1={pad.left}
              x2={width - pad.right}
              y1={y(t)}
              y2={y(t)}
              className="gridline"
            />
            <text
              x={pad.left - 8}
              y={y(t) + 4}
              textAnchor="end"
              className="axis"
            >
              {t >= 1000 ? `${Math.round(t / 1000)}k` : Math.round(t)}
            </text>
          </g>
        ))}
        {rows.map((r, i) => {
          const cx = pad.left + slot * i + slot / 2;
          return (
            <g key={r.key}>
              {!r.forecast && (
                <rect
                  x={cx - barW - 2}
                  y={y(r.moneyIn)}
                  width={barW}
                  height={y(0) - y(r.moneyIn)}
                  rx="3"
                  className="bar-in"
                >
                  <title>{`${monthLabel(r.key)} in: ${zar(r.moneyIn)}`}</title>
                </rect>
              )}
              <rect
                x={r.forecast ? cx - barW / 2 : cx + 2}
                y={y(r.moneyOut)}
                width={barW}
                height={y(0) - y(r.moneyOut)}
                rx="3"
                className={r.forecast ? "bar-fc" : "bar-out"}
              >
                <title>{`${monthLabel(r.key)} ${r.forecast ? "forecast" : "out"}: ${zar(r.moneyOut)}`}</title>
              </rect>
              <text x={cx} y={height - 12} textAnchor="middle" className="axis">
                {monthLabel(r.key)}
              </text>
            </g>
          );
        })}
      </svg>
    </section>
  );
}

export function CategoryBars({ totals }) {
  const max = Math.max(1, ...totals.map((t) => Number(t.total)));
  const sum = totals.reduce((s, t) => s + Number(t.total), 0) || 1;
  return (
    <section className="card">
      <h2>Where it went</h2>
      <ul className="bars">
        {totals.map((t) => (
          <li key={t.category}>
            <div className="bar-row">
              <span>{t.category}</span>
              <span>
                {zar(t.total)}{" "}
                <span className="muted small">
                  {Math.round((Number(t.total) / sum) * 100)}%
                </span>
              </span>
            </div>
            <div className="track">
              <div
                className="fill"
                style={{ width: `${(Number(t.total) / max) * 100}%` }}
              />
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}

export function RecurringCard({ recurring }) {
  return (
    <section className="card">
      <div className="card-head">
        <h2>Recurring debits</h2>
        <span className="muted small">
          {zarCents(recurring.monthly_total)} / month
        </span>
      </div>
      {recurring.items.length === 0 ? (
        <p className="muted">None found. Upload at least two months of data.</p>
      ) : (
        <ul className="rows">
          {recurring.items.map((r) => (
            <li key={r.description}>
              <div>
                <strong>{r.description}</strong>
                <span className="muted small">
                  {r.category} · seen in {r.months_seen} months
                </span>
              </div>
              <span>{zarCents(r.typical_amount)}</span>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

export function FeesCard({ fees }) {
  return (
    <section className="card">
      <div className="card-head">
        <h2>Bank fees</h2>
        <span className="muted small">{zarCents(fees.total)} total</span>
      </div>
      {fees.items.length === 0 ? (
        <p className="muted">No fees found.</p>
      ) : (
        <ul className="rows">
          {fees.items.map((f, i) => (
            <li key={`${f.date}-${i}`}>
              <div>
                <strong>{f.description}</strong>
                <span className="muted small">{f.date}</span>
              </div>
              <span>{zarCents(f.amount)}</span>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

export function AnomalyCard({ anomalies }) {
  return (
    <section className="card">
      <h2>Unusual spending</h2>
      {anomalies.length === 0 ? (
        <p className="muted">Nothing stands out.</p>
      ) : (
        <ul className="rows">
          {anomalies.map((a, i) => (
            <li key={`${a.date}-${i}`} className="flag">
              <div>
                <strong>{a.description}</strong>
                <span className="muted small">
                  {a.date} · {a.reason}
                </span>
              </div>
              <span>{zarCents(a.amount)}</span>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

export function ForecastCard({ forecast }) {
  if (!forecast) return null;
  return (
    <section className="card">
      <div className="card-head">
        <h2>Next month forecast</h2>
        <span className="muted small">{monthLabel(forecast.next_month)}</span>
      </div>
      <p className="big">{zar(forecast.total)}</p>
      <p className="muted small">
        Method: {forecast.method}. A simple average, so treat it as a guide.
      </p>
      <ul className="rows compact">
        {forecast.by_category.slice(0, 5).map((c) => (
          <li key={c.category}>
            <span>{c.category}</span>
            <span>{zar(c.amount)}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}

export function TransactionsTable({
  transactions,
  categories,
  onCorrect,
  savingKey,
}) {
  const [showAll, setShowAll] = useState(false);
  const visible = showAll ? transactions : transactions.slice(0, 12);

  return (
    <section className="card">
      <div className="card-head">
        <h2>Transactions</h2>
        <span className="muted small">
          Wrong category? Change it and RandRadar learns.
        </span>
      </div>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Date</th>
              <th>Description</th>
              <th className="num">Amount</th>
              <th>Category</th>
            </tr>
          </thead>
          <tbody>
            {visible.map((tx, i) => {
              const key = `${tx.date}-${tx.description}-${i}`;
              const options = categories.includes(tx.category)
                ? categories
                : [...categories, tx.category];
              return (
                <tr key={key}>
                  <td className="nowrap">{tx.date}</td>
                  <td>{tx.description}</td>
                  <td className={`num ${tx.direction}`}>
                    {tx.direction === "debit" ? "-" : "+"}
                    {zarCents(tx.amount)}
                  </td>
                  <td>
                    <select
                      value={tx.category}
                      disabled={savingKey === tx.description}
                      onChange={(e) => onCorrect(tx, e.target.value)}
                      aria-label={`Category for ${tx.description}`}
                      className={
                        tx.category === "Uncategorised" ? "unknown" : ""
                      }
                    >
                      {options.map((c) => (
                        <option key={c} value={c}>
                          {c}
                        </option>
                      ))}
                    </select>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      {transactions.length > 12 && (
        <button className="button link" onClick={() => setShowAll((v) => !v)}>
          {showAll ? "Show fewer" : `Show all ${transactions.length}`}
        </button>
      )}
    </section>
  );
}
