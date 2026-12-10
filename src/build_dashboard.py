"""Build self-contained interactive executive HTML dashboard from dashboard_data.json."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DASHBOARD_DIR = ROOT / "dashboard"
DATA_JSON = DASHBOARD_DIR / "dashboard_data.json"
OUT_HTML = DASHBOARD_DIR / "index.html"

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Retail Margin Leakage &amp; Retention Analytics | Ayush Jawale</title>
<style>
  :root {
    --bg-canvas: #f8fafc;
    --bg-card: #ffffff;
    --border: #e2e8f0;
    --text-primary: #0f172a;
    --text-muted: #475569;
    --brand: #1e3a8a;
    --brand-soft: #eff6ff;
    --profit: #059669;
    --profit-soft: #ecfdf5;
    --warning: #d97706;
    --leakage: #dc2626;
    --leakage-soft: #fef2f2;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
    background: var(--bg-canvas);
    color: var(--text-primary);
    line-height: 1.45;
  }
  .container {
    max-width: 1360px;
    margin: 0 auto;
    padding: 20px 24px 36px;
  }
  .topbar {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px 20px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    margin-bottom: 18px;
  }
  .title-block h1 {
    margin: 0;
    font-size: 20px;
    font-weight: 700;
    color: var(--text-primary);
  }
  .title-block p {
    margin: 3px 0 0;
    font-size: 12.5px;
    color: var(--text-muted);
  }
  .filters {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
  }
  .filter-group {
    display: flex;
    flex-direction: column;
    gap: 3px;
  }
  .filter-group label {
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.4px;
    color: var(--text-muted);
  }
  select, button.reset-btn {
    padding: 7px 11px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: #fff;
    font-size: 13px;
    color: var(--text-primary);
    cursor: pointer;
  }
  button.reset-btn {
    margin-top: 15px;
    background: var(--brand);
    color: #fff;
    border-color: var(--brand);
    font-weight: 600;
  }
  button.reset-btn:hover { opacity: 0.92; }

  .kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 16px;
    margin-bottom: 18px;
  }
  .kpi-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 16px 18px;
  }
  .kpi-label {
    font-size: 12px;
    font-weight: 600;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.35px;
  }
  .kpi-val {
    font-size: 26px;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
    margin: 6px 0 4px;
    color: var(--text-primary);
  }
  .kpi-sub {
    font-size: 12px;
    color: var(--text-muted);
  }
  .badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 600;
  }
  .badge-green { background: var(--profit-soft); color: var(--profit); }
  .badge-red { background: var(--leakage-soft); color: var(--leakage); }
  .badge-blue { background: var(--brand-soft); color: var(--brand); }

  .grid-2 {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 16px;
    margin-bottom: 18px;
  }
  .card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 18px 20px;
  }
  .card h2 {
    margin: 0;
    font-size: 15px;
    font-weight: 700;
    color: var(--text-primary);
  }
  .card .subtitle {
    margin: 3px 0 14px;
    font-size: 12px;
    color: var(--text-muted);
  }

  .bar-row {
    display: grid;
    grid-template-columns: 145px 1fr 125px;
    align-items: center;
    gap: 10px;
    margin-bottom: 10px;
    font-size: 12.5px;
  }
  .bar-label {
    font-weight: 600;
    color: var(--text-primary);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .bar-track {
    height: 18px;
    background: #f1f5f9;
    border-radius: 6px;
    overflow: hidden;
    position: relative;
  }
  .bar-fill {
    height: 100%;
    border-radius: 6px;
    transition: width 0.25s ease;
  }
  .bar-metric {
    text-align: right;
    font-variant-numeric: tabular-nums;
    font-weight: 600;
    font-size: 12px;
  }

  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 12.5px;
    font-variant-numeric: tabular-nums;
  }
  th, td {
    padding: 8px 8px;
    border-bottom: 1px solid var(--border);
    text-align: left;
  }
  th {
    font-size: 11px;
    text-transform: uppercase;
    color: var(--text-muted);
    letter-spacing: 0.3px;
  }
  td.num, th.num { text-align: right; }
  .neg { color: var(--leakage); font-weight: 700; }
  .pos { color: var(--profit); font-weight: 700; }

  .rec-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 16px;
  }
  .rec-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-left: 4px solid var(--brand);
    border-radius: 10px;
    padding: 14px 16px;
  }
  .rec-card h3 { margin: 0 0 6px; font-size: 13.5px; color: var(--brand); }
  .rec-card p { margin: 0; font-size: 12.5px; color: var(--text-muted); }

  @media (max-width: 980px) {
    .kpi-grid, .grid-2, .rec-grid { grid-template-columns: 1fr; }
  }
</style>
</head>
<body>
<div class="container">
  <div class="topbar">
    <div class="title-block">
      <h1>Retail Margin Leakage &amp; Retention Intelligence</h1>
      <p>9,994 Transactions (2014–2017) &bull; SQLite Star Schema + Figma Design Tokens &bull; By Ayush Bapusaheb Jawale</p>
    </div>
    <div class="filters">
      <div class="filter-group">
        <label for="fYear">Order Year</label>
        <select id="fYear">
          <option value="ALL">All Years (2014–2017)</option>
          <option value="2014">2014</option>
          <option value="2015">2015</option>
          <option value="2016">2016</option>
          <option value="2017">2017</option>
        </select>
      </div>
      <div class="filter-group">
        <label for="fRegion">Region</label>
        <select id="fRegion">
          <option value="ALL">All Regions</option>
          <option value="West">West</option>
          <option value="East">East</option>
          <option value="Central">Central</option>
          <option value="South">South</option>
        </select>
      </div>
      <div class="filter-group">
        <label for="fSegment">Customer Segment</label>
        <select id="fSegment">
          <option value="ALL">All Segments</option>
          <option value="Consumer">Consumer</option>
          <option value="Corporate">Corporate</option>
          <option value="Home Office">Home Office</option>
        </select>
      </div>
      <button class="reset-btn" id="resetBtn">Reset Filters</button>
    </div>
  </div>

  <div class="kpi-grid">
    <div class="kpi-card">
      <div class="kpi-label">Total Revenue</div>
      <div class="kpi-val" id="kRevenue">-</div>
      <div class="kpi-sub" id="kRevSub">-</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Net Profit &amp; Margin</div>
      <div class="kpi-val" id="kProfit">-</div>
      <div class="kpi-sub" id="kProfSub">-</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Gross Margin Leakage</div>
      <div class="kpi-val" id="kLeakage" style="color: var(--leakage);">-</div>
      <div class="kpi-sub" id="kLeakSub">-</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Avg Fulfillment Lead Time</div>
      <div class="kpi-val" id="kShip">-</div>
      <div class="kpi-sub">Target SLA across ship modes</div>
    </div>
  </div>

  <div class="grid-2">
    <div class="card">
      <h2>Profitability Collapse by Discount Band</h2>
      <p class="subtitle">Items discounted &gt;20% shift sharply into net loss; 100% of &gt;40% orders lost money overall.</p>
      <div id="discountBars"></div>
    </div>
    <div class="card">
      <h2>Sub-Category Profit Leaders vs. Margin Drains</h2>
      <p class="subtitle">Top 5 profit contributors alongside bottom 5 lowest-margin / loss-making sub-categories.</p>
      <div id="subcatBars"></div>
    </div>
  </div>

  <div class="grid-2">
    <div class="card">
      <h2>Category &amp; Region Performance Breakdown</h2>
      <p class="subtitle">Dynamically filtered revenue, net profit, margin %, and loss item volume.</p>
      <table>
        <thead>
          <tr>
            <th>Category</th>
            <th class="num">Items</th>
            <th class="num">Revenue</th>
            <th class="num">Net Profit</th>
            <th class="num">Margin %</th>
            <th class="num">Loss Items</th>
          </tr>
        </thead>
        <tbody id="catTableBody"></tbody>
      </table>
    </div>
    <div class="card">
      <h2>Customer RFM Value Concentration (793 Unique Customers)</h2>
      <p class="subtitle">Lifetime SQL snapshot (2014–2017). 141 At-Risk High-Value buyers hold $528.4K historical sales.</p>
      <table>
        <thead>
          <tr>
            <th>RFM Segment</th>
            <th class="num">Customers</th>
            <th class="num">Avg Recency</th>
            <th class="num">Revenue Share</th>
            <th class="num">Total Profit</th>
          </tr>
        </thead>
        <tbody id="rfmTableBody"></tbody>
      </table>
    </div>
  </div>

  <div class="rec-grid">
    <div class="rec-card">
      <h3>1. Cap Standard Discounts at 20%</h3>
      <p>Discounts above 20% drove 1,348 loss-making items and -$135.4K net loss overall. Require manager sign-off above 20%, starting in Central &amp; East states.</p>
    </div>
    <div class="rec-card">
      <h3>2. Reprice Tables &amp; Enterprise Machines</h3>
      <p>Tables lost -$17.7K at 26.1% average discount, while Machines leaked $30.1K on discounted hardware. Replace deep markdowns with bundled service tiers.</p>
    </div>
    <div class="rec-card">
      <h3>3. Win Back 141 At-Risk High-Value Buyers</h3>
      <p>Customers averaging 7.55 orders haven't purchased in ~225 days—representing $90.9K in historical profit. Target with modest 10%–15% loyalty perks.</p>
    </div>
  </div>
</div>

<script id="dashboard-data" type="application/json">__PAYLOAD_JSON__</script>
<script>
(function() {
  const DATA = JSON.parse(document.getElementById('dashboard-data').textContent);
  const BAND_ORDER = ['0% (Full Price)', '1%-20% (Low)', '21%-40% (Moderate)', '>40% (Heavy)'];

  const fmtMoney = (n) => {
    const sign = n < 0 ? '-' : '';
    const abs = Math.abs(n);
    return sign + '$' + abs.toLocaleString('en-US', { maximumFractionDigits: 0 });
  };

  function getFiltered() {
    const yr = document.getElementById('fYear').value;
    const reg = document.getElementById('fRegion').value;
    const seg = document.getElementById('fSegment').value;
    return DATA.cube.filter(r =>
      (yr === 'ALL' || String(r.order_year) === yr) &&
      (reg === 'ALL' || r.region === reg) &&
      (seg === 'ALL' || r.segment === seg)
    );
  }

  function render() {
    const rows = getFiltered();
    let sales = 0, profit = 0, items = 0, units = 0, lossItems = 0, grossLoss = 0, shipWeighted = 0;
    for (const r of rows) {
      sales += r.sales;
      profit += r.profit;
      items += r.line_items;
      units += r.units;
      lossItems += r.loss_items;
      grossLoss += r.gross_loss;
      shipWeighted += r.avg_ship_days * r.line_items;
    }
    const margin = sales > 0 ? (profit * 100 / sales) : 0;
    const lossRate = items > 0 ? (lossItems * 100 / items) : 0;
    const avgShip = items > 0 ? (shipWeighted / items) : 0;

    document.getElementById('kRevenue').textContent = fmtMoney(sales);
    document.getElementById('kRevSub').textContent = `${items.toLocaleString()} line items | ${units.toLocaleString()} units`;

    document.getElementById('kProfit').textContent = fmtMoney(profit);
    document.getElementById('kProfit').style.color = profit >= 0 ? 'var(--text-primary)' : 'var(--leakage)';
    document.getElementById('kProfSub').innerHTML = `<span class="badge ${margin >= 10 ? 'badge-green' : 'badge-red'}">${margin.toFixed(2)}% Margin</span>`;

    document.getElementById('kLeakage').textContent = fmtMoney(Math.abs(grossLoss));
    document.getElementById('kLeakSub').innerHTML = `<span class="badge badge-red">${lossItems.toLocaleString()} loss items (${lossRate.toFixed(1)}%)</span>`;

    document.getElementById('kShip').textContent = `${avgShip.toFixed(2)} days`;

    // Discount Bands
    const discMap = new Map(BAND_ORDER.map(b => [b, { profit: 0, sales: 0, items: 0, loss: 0 }]));
    for (const r of rows) {
      const b = discMap.get(r.discount_band);
      if (b) {
        b.profit += r.profit;
        b.sales += r.sales;
        b.items += r.line_items;
        b.loss += r.loss_items;
      }
    }
    const maxAbsBand = Math.max(1, ...Array.from(discMap.values()).map(v => Math.abs(v.profit)));
    document.getElementById('discountBars').innerHTML = BAND_ORDER.map(band => {
      const d = discMap.get(band);
      const pct = Math.min(100, Math.abs(d.profit) * 100 / maxAbsBand);
      const lr = d.items > 0 ? (d.loss * 100 / d.items) : 0;
      const color = d.profit >= 0 ? 'var(--profit)' : 'var(--leakage)';
      return `
        <div class="bar-row">
          <div class="bar-label" title="${band}">${band}</div>
          <div class="bar-track"><div class="bar-fill" style="width:${pct.toFixed(1)}%;background:${color};"></div></div>
          <div class="bar-metric" style="color:${color};">${fmtMoney(d.profit)} <span style="color:var(--text-muted);font-weight:400;">(${lr.toFixed(0)}% loss)</span></div>
        </div>
      `;
    }).join('');

    // Sub-Categories (Top 5 + Bottom 5)
    const subMap = new Map();
    for (const r of rows) {
      const cur = subMap.get(r.sub_category) || { name: r.sub_category, profit: 0, sales: 0 };
      cur.profit += r.profit;
      cur.sales += r.sales;
      subMap.set(r.sub_category, cur);
    }
    const subs = Array.from(subMap.values()).sort((a, b) => b.profit - a.profit);
    const picked = subs.length > 10 ? [...subs.slice(0, 5), ...subs.slice(-5)] : subs;
    const maxAbsSub = Math.max(1, ...picked.map(s => Math.abs(s.profit)));
    document.getElementById('subcatBars').innerHTML = picked.map(s => {
      const pct = Math.min(100, Math.abs(s.profit) * 100 / maxAbsSub);
      const color = s.profit >= 0 ? 'var(--brand)' : 'var(--leakage)';
      return `
        <div class="bar-row">
          <div class="bar-label">${s.name}</div>
          <div class="bar-track"><div class="bar-fill" style="width:${pct.toFixed(1)}%;background:${color};"></div></div>
          <div class="bar-metric" style="color:${color};">${fmtMoney(s.profit)}</div>
        </div>
      `;
    }).join('');

    // Category Table
    const catMap = new Map();
    for (const r of rows) {
      const cur = catMap.get(r.category) || { name: r.category, items: 0, sales: 0, profit: 0, loss: 0 };
      cur.items += r.line_items;
      cur.sales += r.sales;
      cur.profit += r.profit;
      cur.loss += r.loss_items;
      catMap.set(r.category, cur);
    }
    const cats = Array.from(catMap.values()).sort((a, b) => b.profit - a.profit);
    document.getElementById('catTableBody').innerHTML = cats.map(c => {
      const m = c.sales > 0 ? (c.profit * 100 / c.sales) : 0;
      return `
        <tr>
          <td><strong>${c.name}</strong></td>
          <td class="num">${c.items.toLocaleString()}</td>
          <td class="num">${fmtMoney(c.sales)}</td>
          <td class="num ${c.profit >= 0 ? 'pos' : 'neg'}">${fmtMoney(c.profit)}</td>
          <td class="num">${m.toFixed(2)}%</td>
          <td class="num">${c.loss.toLocaleString()}</td>
        </tr>
      `;
    }).join('');
  }

  // Static RFM Table
  document.getElementById('rfmTableBody').innerHTML = DATA.rfm.map(r => `
    <tr>
      <td><strong>${r.rfm_segment}</strong></td>
      <td class="num">${r.customers} (${r.share_of_customers_pct}%)</td>
      <td class="num">${r.avg_recency_days}d</td>
      <td class="num">${r.share_of_revenue_pct}%</td>
      <td class="num pos">${fmtMoney(r.total_profit)}</td>
    </tr>
  `).join('');

  ['fYear', 'fRegion', 'fSegment'].forEach(id => {
    document.getElementById(id).addEventListener('change', render);
  });
  document.getElementById('resetBtn').addEventListener('click', () => {
    document.getElementById('fYear').value = 'ALL';
    document.getElementById('fRegion').value = 'ALL';
    document.getElementById('fSegment').value = 'ALL';
    render();
  });

  render();
})();
</script>
</body>
</html>
"""

def main() -> None:
    payload_text = DATA_JSON.read_text(encoding="utf-8").replace("</", "<\\/")
    OUT_HTML.write_text(HTML_TEMPLATE.replace("__PAYLOAD_JSON__", payload_text), encoding="utf-8")
    print(f"Built self-contained dashboard: {OUT_HTML} ({OUT_HTML.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
