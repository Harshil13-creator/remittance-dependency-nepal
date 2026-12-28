"use strict";

const $ = (id) => document.getElementById(id);
const colors = { NPL: "#2d5946", PHL: "#778baf", BGD: "#a07840", LKA: "#926b7b", IND: "#697877" };
const fmt = (value, decimals = 1) => Number(value).toFixed(decimals);

function svgNode(tag, attributes = {}, text) {
  const element = document.createElementNS("http://www.w3.org/2000/svg", tag);
  Object.entries(attributes).forEach(([name, value]) => element.setAttribute(name, value));
  if (text !== undefined) element.textContent = text;
  return element;
}

function drawBars(countries, year) {
  const entries = Object.entries(countries).sort((a, b) => b[1].values[year] - a[1].values[year]);
  const max = Math.ceil(Math.max(...entries.map(([, c]) => c.values[year])) / 5) * 5 || 5;
  $("bars").replaceChildren(...entries.map(([code, country]) => {
    const row = document.createElement("div");
    row.className = `bar-row${code === "NPL" ? " nepal" : ""}`;
    const label = document.createElement("span");
    label.textContent = country.name;
    const track = document.createElement("div");
    track.className = "bar-track";
    track.setAttribute("aria-hidden", "true");
    const fill = document.createElement("div");
    fill.className = "bar-fill";
    fill.style.width = `${country.values[year] / max * 100}%`;
    track.append(fill);
    const value = document.createElement("span");
    value.className = "bar-value";
    value.textContent = `${fmt(country.values[year])}%`;
    row.append(label, track, value);
    return row;
  }));
}

function drawTrend(countries, start, end) {
  const chart = $("trend");
  chart.replaceChildren(
    svgNode("title", { id: "trend-svg-title" }, `Remittances as a share of GDP, ${start}–${end}`),
    svgNode("desc", { id: "trend-svg-desc" }, "Annual series for Nepal and four peer economies. Exact values are in the expandable data table below.")
  );
  const left = 44, right = 934, top = 18, bottom = 296;
  const series = Object.entries(countries).map(([code, country]) => ({ code, ...country, points: Object.entries(country.values).map(([year, value]) => [Number(year), value]).filter(([year]) => year >= start && year <= end).sort((a, b) => a[0] - b[0]) }));
  const maximum = Math.ceil(Math.max(...series.flatMap((c) => c.points.map((p) => p[1]))) / 5) * 5 || 5;
  const x = (year) => left + (year - start) / Math.max(1, end - start) * (right - left);
  const y = (value) => bottom - value / maximum * (bottom - top);
  for (let value = 0; value <= maximum; value += 5) {
    chart.append(svgNode("line", { x1: left, x2: right, y1: y(value), y2: y(value), stroke: "#d9ddd5", "stroke-width": 1 }));
    chart.append(svgNode("text", { x: left - 12, y: y(value) + 4, "text-anchor": "end" }, `${value}%`));
  }
  const ticks = [...new Set([start, ...Array.from({ length: end - start + 1 }, (_, i) => start + i).filter((v) => v % 5 === 0), end])].filter((v) => v === end || end - v >= 2);
  ticks.forEach((year) => chart.append(svgNode("text", { x: x(year), y: bottom + 28, "text-anchor": "middle" }, year)));
  // Draw Nepal last so its line remains visible at intersections.
  [...series].sort((a, b) => Number(a.code === "NPL") - Number(b.code === "NPL")).forEach((country) => {
    let previous;
    const path = country.points.map(([year, value]) => {
      const command = previous === year - 1 ? "L" : "M";
      previous = year;
      return `${command}${x(year)},${y(value)}`;
    }).join(" ");
    chart.append(svgNode("path", { d: path, fill: "none", stroke: colors[country.code] || "#697877", "stroke-width": country.code === "NPL" ? 3 : 1.8, "stroke-linejoin": "round" }));
    country.points.forEach(([year, value]) => {
      const dot = svgNode("circle", { cx: x(year), cy: y(value), r: 3, fill: colors[country.code] || "#697877" });
      dot.append(svgNode("title", {}, `${country.name}, ${year}: ${fmt(value, 2)}%`));
      chart.append(dot);
    });
  });
  const table = $("history-table");
  table.replaceChildren();
  const caption = table.createCaption();
  caption.textContent = "Personal remittances received (% of GDP). A dash indicates no observation.";
  const head = table.createTHead().insertRow();
  ["Year", ...series.map((c) => c.name)].forEach((label) => {
    const cell = document.createElement("th"); cell.scope = "col"; cell.textContent = label; head.append(cell);
  });
  const body = table.createTBody();
  for (let year = end; year >= start; year--) {
    const row = body.insertRow();
    const label = document.createElement("th"); label.scope = "row"; label.textContent = year; row.append(label);
    series.forEach((country) => { row.insertCell().textContent = country.values[year] === undefined ? "—" : fmt(country.values[year], 2); });
  }
}

async function init() {
  try {
    const response = await fetch("data.json");
    if (!response.ok) throw new Error("Snapshot unavailable");
    const data = await response.json();
    const countries = data.countries;
    const latest = data.comparison_years.at(-1);
    const nepal = countries.NPL.values[latest];
    $("headline-value").textContent = `${fmt(nepal)}%`;
    $("headline-year").textContent = latest;
    $("finding").textContent = `In ${latest}, remittances received by Nepal were equivalent to ${fmt(nepal)}% of its GDP. That ratio was ${fmt(nepal / countries.BGD.values[latest])} times Bangladesh’s and ${fmt(nepal / countries.IND.values[latest])} times India’s.`;
    $("year").replaceChildren(...[...data.comparison_years].reverse().map((year) => new Option(year, year)));
    $("year").addEventListener("change", () => drawBars(countries, Number($("year").value)));
    drawBars(countries, latest);
    $("legend").replaceChildren(...Object.entries(countries).map(([code, country]) => {
      const item = document.createElement("span");
      const swatch = document.createElement("i"); swatch.className = "swatch"; swatch.style.setProperty("--series-color", colors[code]); swatch.setAttribute("aria-hidden", "true");
      item.append(swatch, document.createTextNode(country.name)); return item;
    }));
    const lastObservation = Math.max(...Object.values(countries).flatMap((country) => Object.keys(country.values).map(Number)));
    $("start-year").addEventListener("change", () => drawTrend(countries, Number($("start-year").value), lastObservation));
    drawTrend(countries, 2000, lastObservation);
    $("scenario-year").textContent = latest;
    function updateScenario() {
      const shock = Number($("shock").value);
      $("shock-value").textContent = `${shock}%`;
      $("loss").textContent = fmt(nepal * shock / 100, 2);
      $("remaining").textContent = `${fmt(nepal * (1 - shock / 100), 2)}%`;
    }
    $("shock").addEventListener("input", updateScenario);
    updateScenario();
    const captured = new Date(data.captured_at).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
    $("snapshot-note").textContent = `Saved on ${captured} (UTC). The headline uses ${latest}, the latest year shared by all five economies in this snapshot. This page does not fetch live updates.`;
    $("dashboard").hidden = false;
    $("load-status").hidden = true;
  } catch (error) {
    $("load-status").textContent = "The saved data could not be loaded. Please reload the page or download the CSV below.";
    const link = document.createElement("a"); link.href = "snapshot.csv"; link.textContent = "Download the snapshot (CSV)";
    $("load-status").append(document.createElement("br"), link);
    console.error("Dashboard loading failed", error);
  }
}

init();
