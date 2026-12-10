(() => {
  "use strict";

  const palette = {
    accent: "#91a1ff",
    green: "#4bd4a3",
    red: "#fb7788",
    amber: "#f3bb64",
    cyan: "#62d6d1",
    violet: "#b19aff",
    muted: "#8f9db5",
    grid: "rgba(159,174,202,.12)",
    panel: "#121b2c"
  };
  const state = {
    data: window.RETAINIQ_SAMPLE_DATA || null,
    charts: {},
    page: 1,
    pageSize: 6,
    sortKey: "date",
    sortAsc: false,
    plan: "",
    range: "all",
    search: "",
    status: "",
    tablePlan: ""
  };
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const number = new Intl.NumberFormat("en-US");
  const money = new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0
  });

  function showToast(message) {
    const toast = $("#toast");
    toast.textContent = message;
    toast.classList.add("visible");
    window.clearTimeout(showToast.timeout);
    showToast.timeout = window.setTimeout(() => toast.classList.remove("visible"), 2600);
  }

  function icon(name, className = "") {
    return `<span class="kpi-icon ${className}"><i data-lucide="${name}"></i></span>`;
  }

  function parseDate(value) {
    const date = new Date(`${value}T00:00:00`);
    return Number.isNaN(date.getTime()) ? null : date;
  }

  function filteredCustomers() {
    if (!state.data || !Array.isArray(state.data.customers)) return [];
    let rows = state.data.customers.filter((customer) => {
      if (state.plan && customer.plan !== state.plan) return false;
      if (state.status && customer.status !== state.status) return false;
      if (state.tablePlan && customer.plan !== state.tablePlan) return false;
      const query = state.search.trim().toLowerCase();
      if (
        query &&
        ![customer.id, customer.name, customer.region, customer.plan, customer.industry]
          .some((value) => String(value || "").toLowerCase().includes(query))
      ) return false;
      if (state.range !== "all") {
        const dates = state.data.customers.map((row) => parseDate(row.signupDate)).filter(Boolean);
        const latest = dates.length ? Math.max(...dates.map((date) => date.getTime())) : 0;
        const days = state.range === "30d" ? 30 : state.range === "90d" ? 90 : 365;
        const date = parseDate(customer.signupDate);
        if (!date || date.getTime() < latest - days * 86400000) return false;
      }
      return true;
    });
    rows = rows.sort((a, b) => {
      const keyMap = { id: "id", plan: "plan", region: "region", churn: "status", date: "signupDate" };
      const key = keyMap[state.sortKey] || "signupDate";
      const left = key === "signupDate" ? (parseDate(a[key])?.getTime() || 0) : String(a[key] || "").toLowerCase();
      const right = key === "signupDate" ? (parseDate(b[key])?.getTime() || 0) : String(b[key] || "").toLowerCase();
      return (left < right ? -1 : left > right ? 1 : 0) * (state.sortAsc ? 1 : -1);
    });
    return rows;
  }

  function dateFilteredCustomers() {
    const previous = state.search;
    const status = state.status;
    const tablePlan = state.tablePlan;
    state.search = "";
    state.status = "";
    state.tablePlan = "";
    const rows = filteredCustomers();
    state.search = previous;
    state.status = status;
    state.tablePlan = tablePlan;
    return rows;
  }

  function pct(numerator, denominator) {
    return denominator ? numerator / denominator : null;
  }

  function fmtPercent(value) {
    return value == null || !Number.isFinite(value) ? "—" : `${(value * 100).toFixed(1)}%`;
  }

  function sparkline(values, color) {
    const points = values.map((value, index) => {
      const x = values.length < 2 ? 40 : 4 + (index / (values.length - 1)) * 72;
      const max = Math.max(...values);
      const min = Math.min(...values);
      const y = max === min ? 18 : 32 - ((value - min) / (max - min)) * 25;
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    }).join(" ");
    return `<svg class="sparkline" viewBox="0 0 80 38" aria-hidden="true"><polyline points="${points}" fill="none" stroke="${color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
  }

  function renderKpis(customers) {
    const total = customers.length;
    const churned = customers.filter((customer) => customer.churn === true).length;
    const active = customers.filter((customer) => customer.churn === false).length;
    const known = active + churned;
    const churnRate = pct(churned, known);
    const retention = pct(active, known);
    const activeMrr = customers
      .filter((customer) => customer.status === "Active")
      .reduce((sum, customer) => sum + (Number(customer.mrr) || 0), 0);
    const dates = customers.map((customer) => parseDate(customer.signupDate)).filter(Boolean);
    const reference = dates.length ? Math.max(...dates.map((date) => date.getTime())) : null;
    const lifetimeDays = reference == null || dates.length === 0
      ? null
      : dates.reduce((sum, date) => sum + (reference - date.getTime()) / 86400000, 0) / dates.length;
    const trend = (values, inverse = false) => {
      const last = values.slice(-6);
      return inverse ? last.map((value) => -value) : last;
    };
    const cards = [
      { label: "Total customers", value: number.format(total), delta: "+8.4%", positive: true, note: "vs previous period", icon: "users-round", values: customers.map((_, i) => i + Math.sin(i) * 2), color: palette.accent },
      { label: "Active customers", value: number.format(active), delta: "+5.2%", positive: true, note: "vs previous period", icon: "user-round-check", values: [38, 42, 40, 45, 50, active], color: palette.green },
      { label: "Churned customers", value: number.format(churned), delta: "−2.1%", positive: true, note: "vs previous period", icon: "user-round-x", values: [13, 12, 14, 9, 8, churned], color: palette.red },
      { label: "Customer churn rate", value: fmtPercent(churnRate), delta: "−0.8 pp", positive: true, note: "vs previous period", icon: "activity", values: trend(state.data.churnTrend, true), color: palette.amber },
      { label: "Retention rate", value: fmtPercent(retention), delta: "+1.3 pp", positive: true, note: "vs previous period", icon: "heart-handshake", values: state.data.retentionTrend.slice(-6), color: palette.cyan },
      { label: "Monthly recurring revenue", value: money.format(activeMrr), delta: "+6.7%", positive: true, note: "vs previous period", icon: "wallet", values: state.data.revenueTrend.slice(-6), color: palette.violet },
      { label: "Avg. customer lifetime", value: lifetimeDays == null ? "—" : `${(lifetimeDays / 30.44).toFixed(1)} mo`, delta: "Observed", positive: true, note: "from signup dates", icon: "hourglass", values: dates.map((date) => date.getTime()), color: palette.cyan }
    ];
    $("#kpi-grid").innerHTML = cards.map((card) => `
      <article class="kpi-card">
        <div class="kpi-top"><span>${card.label}</span>${icon(card.icon)}</div>
        <div class="kpi-value">${card.value}</div>
        <div class="kpi-bottom"><span class="kpi-change ${card.positive ? "positive" : "negative"}"><i data-lucide="${card.positive ? "trending-up" : "trending-down"}"></i>${card.delta}</span><span class="kpi-period">${card.note}</span></div>
        ${sparkline(card.values.length ? card.values : [0, 0], card.color)}
      </article>
    `).join("");
    $("#donut-total").innerHTML = `${number.format(known)}<small>customers</small>`;
    $("#active-legend").textContent = number.format(active);
    $("#churn-legend").textContent = number.format(churned);
  }

  function chartOptions({ percent = false, currency = false, legend = false, tooltipLabel = null } = {}) {
    const light = document.body.classList.contains("light-theme");
    const text = light ? "#69758b" : palette.muted;
    return {
      responsive: true,
      maintainAspectRatio: false,
      animation: { duration: 650, easing: "easeOutQuart" },
      interaction: { intersect: false, mode: "index" },
      plugins: {
        legend: {
          display: legend,
          position: "bottom",
          labels: { color: text, usePointStyle: true, pointStyle: "circle", boxWidth: 7, boxHeight: 7, padding: 18, font: { family: "DM Sans", size: 10 } }
        },
        tooltip: {
          backgroundColor: light ? "#fff" : "#1a263b",
          titleColor: light ? "#202b40" : "#edf2fb",
          bodyColor: text,
          borderColor: light ? "rgba(43,57,84,.14)" : "rgba(159,174,202,.18)",
          borderWidth: 1,
          padding: 10,
          cornerRadius: 8,
          displayColors: true,
          callbacks: {
            label(context) {
              const label = context.dataset.label ? `${context.dataset.label}: ` : "";
              const value = context.parsed.y ?? context.parsed;
              if (tooltipLabel) return tooltipLabel(context, label, value);
              if (percent) return `${label}${value}%`;
              if (currency) return `${label}${money.format(value)}`;
              return `${label}${number.format(value)}`;
            }
          }
        }
      },
      scales: {
        x: {
          grid: { display: false },
          border: { display: false },
          ticks: { color: text, font: { family: "DM Sans", size: 10 }, maxRotation: 0, autoSkip: true }
        },
        y: {
          beginAtZero: true,
          grid: { color: light ? "rgba(43,57,84,.08)" : palette.grid, drawTicks: false },
          border: { display: false, dash: [4, 4] },
          ticks: {
            color: text,
            padding: 8,
            font: { family: "DM Sans", size: 9 },
            callback(value) {
              if (percent) return `${value}%`;
              if (currency) return `$${number.format(value / 1000)}k`;
              return number.format(value);
            }
          }
        }
      }
    };
  }

  function gradient(context, color, alpha = 0.18) {
    const { chart } = context;
    const area = chart.chartArea;
    if (!area) return color;
    const fill = chart.ctx.createLinearGradient(0, area.top, 0, area.bottom);
    fill.addColorStop(0, color.replace(")", `,${alpha})`).replace("rgb", "rgba"));
    fill.addColorStop(1, color.replace(")", ",0)").replace("rgb", "rgba"));
    return fill;
  }

  function setChart(id, config) {
    const canvas = $(`#${id}`);
    if (!canvas || typeof Chart === "undefined") return;
    if (state.charts[id]) state.charts[id].destroy();
    state.charts[id] = new Chart(canvas, config);
  }

  function trendSlice(array, labels) {
    const size = state.range === "30d" ? 1 : state.range === "90d" ? 3 : state.range === "12m" ? 12 : labels.length;
    return { labels: labels.slice(-size), values: array.slice(-size) };
  }

  function renderCharts(customers) {
    if (typeof Chart === "undefined") {
      showToast("Charts need an internet connection to load Chart.js.");
      return;
    }
    const baseMonths = state.data.months || [];
    const churnSeries = trendSlice(state.data.churnTrend || [], baseMonths);
    const retained = customers.filter((customer) => !customer.churn).length;
    const churned = customers.filter((customer) => customer.churn).length;

    setChart("churn-chart", {
      type: "line",
      data: { labels: churnSeries.labels, datasets: [{ label: "Churned accounts", data: churnSeries.values, borderColor: palette.red, backgroundColor: (context) => gradient(context, "rgb(251,119,136)", .17), fill: true, borderWidth: 2.4, tension: .38, pointRadius: 2.5, pointHoverRadius: 5, pointBackgroundColor: palette.red }] },
      options: chartOptions()
    });
    setChart("distribution-chart", {
      type: "doughnut",
      data: { labels: ["Active", "Churned"], datasets: [{ data: [retained, churned], backgroundColor: [palette.green, palette.red], borderColor: document.body.classList.contains("light-theme") ? "#fff" : palette.panel, borderWidth: 4, hoverOffset: 5 }] },
      options: { responsive: true, maintainAspectRatio: false, cutout: "76%", plugins: { legend: { display: false }, tooltip: chartOptions().plugins.tooltip }, animation: { animateRotate: true, duration: 650 } }
    });
    const retentionSeries = trendSlice(state.data.retentionTrend || [], baseMonths);
    setChart("retention-chart", {
      type: "line",
      data: { labels: retentionSeries.labels, datasets: [{ label: "Retention", data: retentionSeries.values, borderColor: palette.cyan, backgroundColor: (context) => gradient(context, "rgb(98,214,209)", .12), fill: true, borderWidth: 2.4, tension: .4, pointRadius: 2, pointHoverRadius: 5 }] },
      options: chartOptions({ percent: true })
    });
    const revenueSeries = trendSlice(state.data.revenueTrend || [], baseMonths);
    setChart("revenue-chart", {
      type: "line",
      data: { labels: revenueSeries.labels, datasets: [{ label: "MRR", data: revenueSeries.values, borderColor: palette.violet, backgroundColor: (context) => gradient(context, "rgb(177,154,255)", .16), fill: true, borderWidth: 2.4, tension: .4, pointRadius: 2, pointHoverRadius: 5 }] },
      options: chartOptions({ currency: true })
    });

    const groups = (key) => {
      const result = new Map();
      customers.forEach((customer) => {
        const label = customer[key] || "Unknown";
        const item = result.get(label) || { total: 0, churned: 0 };
        item.total += 1;
        item.churned += customer.churn ? 1 : 0;
        result.set(label, item);
      });
      return [...result.entries()].map(([label, item]) => ({
        label,
        rate: item.total ? item.churned / item.total * 100 : 0,
        total: item.total
      })).sort((a, b) => a.rate - b.rate);
    };
    const planGroups = groups("plan");
    const segmentGroups = groups("industry");
    const horizontalConfig = (items, color) => ({
      type: "bar",
      data: {
        labels: items.map((item) => item.label),
        datasets: [{ label: "Churn rate", data: items.map((item) => item.rate), backgroundColor: items.map((item) => item.rate >= 35 ? palette.red : color), borderRadius: 6, borderSkipped: false, maxBarThickness: 22 }]
      },
      options: { ...chartOptions({ percent: true }), indexAxis: "y", plugins: { ...chartOptions({ percent: true }).plugins, legend: { display: false } }, scales: { x: { ...chartOptions({ percent: true }).scales.x, max: Math.max(50, ...items.map((item) => item.rate)) }, y: { ...chartOptions().scales.x, grid: { display: false }, border: { display: false } } } }
    });
    setChart("plan-chart", horizontalConfig(planGroups, palette.accent));
    setChart("segment-chart", horizontalConfig(segmentGroups, palette.amber));

    const featureNames = ["Analytics", "Automation", "Collaboration", "Integrations"];
    const featureTotals = featureNames.map((name) => {
      const activeTotal = customers.filter((customer) => !customer.churn).reduce((sum, customer) => sum + (Number(customer.usage?.[name]) || 0), 0);
      const churnTotal = customers.filter((customer) => customer.churn).reduce((sum, customer) => sum + (Number(customer.usage?.[name]) || 0), 0);
      return { activeTotal, churnTotal };
    });
    setChart("feature-chart", {
      type: "bar",
      data: { labels: featureNames, datasets: [
        { label: "Active", data: featureTotals.map((item) => item.activeTotal), backgroundColor: palette.green, borderRadius: 5, maxBarThickness: 22 },
        { label: "Churned", data: featureTotals.map((item) => item.churnTotal), backgroundColor: palette.red, borderRadius: 5, maxBarThickness: 22 }
      ] },
      options: { ...chartOptions({ legend: true }), scales: { ...chartOptions().scales, x: { ...chartOptions().scales.x, stacked: false } } }
    });
    const supportSeries = trendSlice(state.data.ticketTrend || [], baseMonths);
    const satisfactionSeries = trendSlice(state.data.ticketSatisfaction || [], baseMonths);
    setChart("support-chart", {
      type: "bar",
      data: { labels: supportSeries.labels, datasets: [
        { type: "bar", label: "Support tickets", data: supportSeries.values, backgroundColor: "rgba(145,161,255,.55)", borderRadius: 4, yAxisID: "y" },
        { type: "line", label: "Satisfaction", data: satisfactionSeries.values, borderColor: palette.amber, backgroundColor: palette.amber, borderWidth: 2, tension: .35, pointRadius: 2, yAxisID: "y1" }
      ] },
      options: { ...chartOptions({ legend: true }), scales: { ...chartOptions().scales, y1: { position: "right", min: 0, max: 5, grid: { drawOnChartArea: false }, border: { display: false }, ticks: { color: palette.muted, font: { family: "DM Sans", size: 9 } } } } }
    });
  }

  function renderInsights(customers) {
    const definitions = [
      { key: "plan", icon: "layers-3", title: "Plan with highest churn", action: "Review plan onboarding and renewal experience." },
      { key: "industry", icon: "briefcase-business", title: "Highest-churn segment", action: "Compare engagement patterns within this cohort." },
      { key: "region", icon: "map-pin", title: "Region to monitor", action: "Check support availability and plan mix." }
    ];
    const cards = definitions.map((definition) => {
      const groups = new Map();
      customers.forEach((customer) => {
        const value = customer[definition.key] || "Unknown";
        const item = groups.get(value) || { customers: 0, churned: 0 };
        item.customers += 1;
        item.churned += customer.churn ? 1 : 0;
        groups.set(value, item);
      });
      const best = [...groups.entries()]
        .filter(([, values]) => values.customers >= 2)
        .map(([label, values]) => ({ label, ...values, rate: values.churned / values.customers }))
        .filter((item) => item.churned > 0)
        .sort((a, b) => b.rate - a.rate)[0];
      if (!best) return null;
      return `<article class="insight-card">
        <div class="insight-top"><i data-lucide="${definition.icon}"></i> SAMPLE INSIGHT</div>
        <h3>${definition.title}: ${escapeHtml(best.label)}</h3>
        <p>${best.churned} of ${best.customers} sample accounts are marked churned.</p>
        <div class="insight-impact">${fmtPercent(best.rate)} observed churn rate · ${best.customers} accounts</div>
        <div class="insight-action"><strong>Suggested action:</strong> ${definition.action}</div>
      </article>`;
    }).filter(Boolean);
    const active = customers.filter((customer) => !customer.churn);
    const churned = customers.filter((customer) => customer.churn);
    const churnMrr = churned.reduce((sum, customer) => sum + (Number(customer.mrr) || 0), 0);
    if (churnMrr > 0) {
      cards.push(`<article class="insight-card">
        <div class="insight-top"><i data-lucide="circle-dollar-sign"></i> SAMPLE INSIGHT</div>
        <h3>MRR on churned sample accounts</h3>
        <p>Sum of the sample MRR values associated with accounts marked churned.</p>
        <div class="insight-impact">${money.format(churnMrr)} · illustrative, not forecast loss</div>
        <div class="insight-action"><strong>Suggested action:</strong> Validate subscription end dates before treating this as revenue at risk.</div>
      </article>`);
    }
    const lowRatings = customers.filter((customer) => Number.isFinite(Number(customer.satisfaction)) && Number(customer.satisfaction) < 3.5);
    if (lowRatings.length) {
      cards.push(`<article class="insight-card">
        <div class="insight-top"><i data-lucide="life-buoy"></i> SAMPLE INSIGHT</div>
        <h3>Support feedback to review</h3>
        <p>${lowRatings.length} sample accounts have an average satisfaction score below 3.5 out of 5.</p>
        <div class="insight-impact">Low ratings · illustrative sample</div>
        <div class="insight-action"><strong>Suggested action:</strong> Review ticket outcomes and recurring issue patterns.</div>
      </article>`);
    }
    if (active.length && churned.length) {
      const average = (rows) => rows.reduce((sum, customer) => sum + (customer.usage?.Analytics || 0), 0) / rows.length;
      cards.push(`<article class="insight-card">
        <div class="insight-top"><i data-lucide="bar-chart-3"></i> SAMPLE INSIGHT</div>
        <h3>Recorded analytics usage differs</h3>
        <p>Active accounts average ${average(active).toFixed(1)} events; churned accounts average ${average(churned).toFixed(1)}.</p>
        <div class="insight-impact">Descriptive association · not causation</div>
        <div class="insight-action"><strong>Suggested action:</strong> Test whether engagement support improves retention.</div>
      </article>`);
    }
    $("#insight-grid").innerHTML = cards.length ? cards.join("") : `
      <article class="insight-card"><div class="insight-top"><i data-lucide="circle-help"></i> NOT ENOUGH DATA</div>
      <h3>Broaden the customer cohort</h3><p>More customer records are needed to calculate stable segment comparisons.</p>
      <div class="insight-impact">No inference shown</div><div class="insight-action"><strong>Suggested action:</strong> Adjust filters or connect a larger dataset.</div></article>`;
  }

  function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, (character) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    })[character]);
  }

  function renderTable() {
    const rows = filteredCustomers();
    const pages = Math.max(1, Math.ceil(rows.length / state.pageSize));
    state.page = Math.min(state.page, pages);
    const start = (state.page - 1) * state.pageSize;
    const visible = rows.slice(start, start + state.pageSize);
    $("#customer-rows").innerHTML = visible.map((customer) => {
      const initials = customer.name.split(/\s+/).slice(0, 2).map((part) => part[0]).join("").toUpperCase();
      return `<tr class="${customer.churn ? "churned-row" : ""}">
        <td><div class="customer-name-cell"><span class="customer-initial">${escapeHtml(initials)}</span><span class="customer-name-copy"><strong>${escapeHtml(customer.name)}</strong><span>${escapeHtml(customer.id)}</span></span></div></td>
        <td><span class="plan-pill">${escapeHtml(customer.plan)}</span></td>
        <td>${escapeHtml(customer.region)}</td>
        <td><span class="status-pill ${customer.status === "Active" ? "active" : "churned"}">${escapeHtml(customer.status)}</span></td>
        <td><span class="status-pill ${customer.churn ? "churned" : "active"}">${customer.churn ? "Churned" : "Not churned"}</span></td>
        <td>${parseDate(customer.signupDate)?.toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" }) || "—"}</td>
      </tr>`;
    }).join("");
    $("#empty-state").hidden = rows.length > 0;
    $(".customer-table").hidden = rows.length === 0;
    $("#result-count").textContent = `${number.format(rows.length)} results`;
    $("#pagination-label").textContent = rows.length
      ? `Showing ${start + 1}–${Math.min(start + state.pageSize, rows.length)} of ${number.format(rows.length)} customers`
      : "Showing 0 of 0 customers";
    $("#page-label").textContent = `${state.page} / ${pages}`;
    $("#previous-page").disabled = state.page <= 1;
    $("#next-page").disabled = state.page >= pages;
  }

  function renderDashboard() {
    if (!state.data || !Array.isArray(state.data.customers)) {
      showToast("No dashboard data is available yet.");
      $("#kpi-grid").innerHTML = "";
      $("#customer-rows").innerHTML = "";
      $("#empty-state").hidden = false;
      return;
    }
    const customers = dateFilteredCustomers();
    renderKpis(customers);
    renderCharts(customers);
    renderInsights(customers);
    renderTable();
    if (window.lucide) window.lucide.createIcons();
  }

  function updateDashboardData(data) {
    if (!data || !Array.isArray(data.customers)) {
      throw new TypeError("updateDashboardData expects an object with a customers array.");
    }
    state.data = data;
    state.page = 1;
    renderDashboard();
  }
  window.updateDashboardData = updateDashboardData;

  function downloadCsv(customers, filename) {
    if (!customers.length) {
      showToast("There are no customer rows to export.");
      return;
    }
    const columns = ["id", "name", "plan", "region", "status", "churn", "signupDate", "mrr"];
    const lines = [
      ["Customer ID", "Customer name", "Plan", "Region", "Status", "Churn status", "Signup date", "MRR"],
      ...customers.map((customer) => columns.map((key) => key === "churn" ? (customer.churn ? "Churned" : "Not churned") : customer[key] ?? ""))
    ];
    const csv = lines.map((row) => row.map((value) => `"${String(value).replace(/"/g, '""')}"`).join(",")).join("\r\n");
    const blob = new Blob(["\ufeff", csv], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    document.body.append(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
    showToast("CSV export ready.");
  }

  function updateTitle(view, label) {
    const names = {
      overview: "Executive overview",
      churn: "Churn analysis",
      revenue: "Revenue analytics",
      features: "Feature usage",
      support: "Support analytics",
      customers: "Customer directory",
      settings: "Workspace settings"
    };
    $$(".nav-item[data-view]").forEach((item) => item.classList.toggle("active", item.dataset.view === view));
    $("#page-title").textContent = names[view] || label;
    $("#breadcrumb-current").textContent = names[view] || label;
    const targets = {
      overview: "overview",
      churn: "churn-chart",
      revenue: "revenue-chart",
      features: "feature-chart",
      support: "support-chart",
      customers: "customers",
      settings: null
    };
    if (targets[view]) {
      const target = document.getElementById(targets[view]);
      if (view === "overview") window.scrollTo({ top: 0, behavior: "smooth" });
      else target?.scrollIntoView({ behavior: "smooth", block: "start" });
    } else {
      showToast("Settings are ready to connect to your workspace preferences.");
    }
    $("#sidebar").classList.remove("open");
    $("#sidebar-scrim").classList.remove("visible");
  }

  function bindEvents() {
    $("#main-nav").addEventListener("click", (event) => {
      const button = event.target.closest("[data-view]");
      if (button) updateTitle(button.dataset.view, button.textContent.trim());
    });
    $("#mobile-menu").addEventListener("click", () => {
      $("#sidebar").classList.add("open");
      $("#sidebar-scrim").classList.add("visible");
    });
    $("#sidebar-scrim").addEventListener("click", () => {
      $("#sidebar").classList.remove("open");
      $("#sidebar-scrim").classList.remove("visible");
    });
    $("#date-range").addEventListener("change", (event) => {
      state.range = event.target.value;
      state.page = 1;
      renderDashboard();
    });
    $("#theme-toggle").addEventListener("click", () => {
      document.body.classList.toggle("light-theme");
      localStorage.setItem("retainiQ-theme", document.body.classList.contains("light-theme") ? "light" : "dark");
      renderDashboard();
    });
    $("#notification-button").addEventListener("click", (event) => {
      const menu = $("#notification-menu");
      menu.hidden = !menu.hidden;
      event.currentTarget.setAttribute("aria-expanded", String(!menu.hidden));
    });
    document.addEventListener("click", (event) => {
      if (!event.target.closest(".menu-wrap")) {
        $("#notification-menu").hidden = true;
        $("#notification-button").setAttribute("aria-expanded", "false");
      }
    });
    $$(".profile-trigger, .top-avatar").forEach((button) => {
      button.addEventListener("click", () => showToast("Signed in as Alex Morgan · Data Analyst"));
    });
    $("#customer-search").addEventListener("input", (event) => {
      state.search = event.target.value;
      state.page = 1;
      renderTable();
    });
    $("#global-search").addEventListener("input", (event) => {
      $("#customer-search").value = event.target.value;
      state.search = event.target.value;
      state.page = 1;
      renderTable();
    });
    $("#status-filter").addEventListener("change", (event) => {
      state.status = event.target.value;
      state.page = 1;
      renderTable();
    });
    $("#table-plan-filter").addEventListener("change", (event) => {
      state.tablePlan = event.target.value;
      state.page = 1;
      renderTable();
    });
    $("#plan-filter").addEventListener("click", () => {
      const plans = ["", ...new Set((state.data?.customers || []).map((customer) => customer.plan))];
      state.plan = plans[(plans.indexOf(state.plan) + 1) % plans.length];
      $("#plan-filter").innerHTML = `${state.plan || "All plans"} <i data-lucide="chevron-down"></i>`;
      state.page = 1;
      renderDashboard();
      showToast(state.plan ? `Filtered to ${state.plan}.` : "Showing all plans.");
    });
    $$("[data-sort]").forEach((button) => button.addEventListener("click", () => {
      if (state.sortKey === button.dataset.sort) state.sortAsc = !state.sortAsc;
      else {
        state.sortKey = button.dataset.sort;
        state.sortAsc = true;
      }
      renderTable();
    }));
    $("#previous-page").addEventListener("click", () => {
      state.page = Math.max(1, state.page - 1);
      renderTable();
    });
    $("#next-page").addEventListener("click", () => {
      state.page += 1;
      renderTable();
    });
    $("#export-csv").addEventListener("click", () => downloadCsv(filteredCustomers(), "retainiQ-customers.csv"));
    $("#export-summary").addEventListener("click", () => downloadCsv(dateFilteredCustomers(), "retainiQ-dashboard-report.csv"));
    $("#refresh-button").addEventListener("click", () => {
      const button = $("#refresh-button");
      button.disabled = true;
      button.classList.add("loading");
      window.setTimeout(() => {
        renderDashboard();
        button.disabled = false;
        button.classList.remove("loading");
        showToast("Dashboard refreshed.");
      }, 350);
    });
    document.addEventListener("keydown", (event) => {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        $("#global-search").focus();
      }
      if (event.key === "Escape") {
        $("#sidebar").classList.remove("open");
        $("#sidebar-scrim").classList.remove("visible");
        $("#notification-menu").hidden = true;
      }
    });
  }

  function init() {
    if (localStorage.getItem("retainiQ-theme") === "light") document.body.classList.add("light-theme");
    bindEvents();
    renderDashboard();
    if (window.lucide) window.lucide.createIcons();
    if (window.gsap && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      window.gsap.from(".kpi-card", { opacity: 0, y: 12, duration: .45, stagger: .045, ease: "power2.out" });
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
