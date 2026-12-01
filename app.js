/* Pollinator City — статическая версия (GitHub Pages).
   Данные лежат в data/*.json, весь расчёт выполняется на клиенте. */
"use strict";

const $ = (selector) => document.querySelector(selector);

const state = {
  map: null,
  hexLayer: null,
  corridorLayer: null,
  sites: [],
  plants: [],
  markers: new Map(),
  selectedId: null,
  selectedSite: null,
  plan: new Set(),
  lastTotals: null,
};

const DEFAULTS = { green: 30, conn: 25, people: 20 };

const FACTOR_LABELS = {
  green_gap: "Дефицит зелени",
  connectivity: "Связность",
  water: "Близость воды",
  vacant: "Свободная территория",
  people: "Люди рядом",
  barrier: "Барьеры / дороги",
};

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;",
  }[char]));
}

function formatNumber(value) {
  return new Intl.NumberFormat("ru-RU").format(Math.round(value || 0));
}

function formatMoney(value) {
  return `${new Intl.NumberFormat("ru-RU").format(Math.round(value || 0))} ₸`;
}

function formatArea(value) {
  const area = Number(value || 0);
  if (area >= 10000) return `${(area / 10000).toFixed(1)} га`;
  return `${formatNumber(area)} м²`;
}

function scoreColor(score) {
  if (score >= 80) return "#1a9850";
  if (score >= 65) return "#91cf60";
  if (score >= 50) return "#fee08b";
  if (score >= 35) return "#fc8d59";
  return "#d73027";
}

function readWeights() {
  const green = Number($("#w-green").value) / 100;
  const connectivity = Number($("#w-conn").value) / 100;
  const people = Number($("#w-people").value) / 100;
  const water = 0.10;
  const vacant = 0.15;
  return { green, connectivity, people, water, vacant, total: green + connectivity + people + water + vacant };
}

function weightedScore(factors, weights) {
  const f = factors || {};
  const weighted =
    weights.green * (f.green_gap || 0) +
    weights.connectivity * (f.connectivity || 0) +
    weights.water * (f.water || 0) +
    weights.vacant * (f.vacant || 0) +
    weights.people * (f.people || 0);
  return Math.max(0, Math.min(100, 100 * (weighted / weights.total) * (1 - 0.5 * (f.barrier || 0))));
}

function siteScore(site) {
  return site.dynamicScore ?? site.score;
}

function hexStyle(feature) {
  const score = feature.properties.dynamicScore ?? feature.properties.score;
  return {
    color: "#ffffff",
    weight: 0.6,
    opacity: 0.55,
    fillColor: scoreColor(score),
    fillOpacity: 0.64,
  };
}

let toastTimer = null;
function toast(message) {
  const element = $("#toast");
  element.textContent = message;
  element.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => element.classList.remove("show"), 3200);
}

function updateStats(meta) {
  $("#stat-hexes").textContent = formatNumber(meta.counts.hexes);
  $("#stat-sites").textContent = formatNumber(meta.counts.sites);
  $("#stat-plants").textContent = formatNumber(meta.counts.plants);
  $("#source-badge").textContent = "демо-данные";
  $("#source-badge").className = "badge mock";
}

function renderSites() {
  const list = $("#sites-list");
  list.innerHTML = "";
  const sorted = [...state.sites].sort((a, b) => siteScore(b) - siteScore(a));

  sorted.forEach((site, index) => {
    const score = siteScore(site);
    const button = document.createElement("button");
    button.type = "button";
    button.className = "site-item";
    button.dataset.id = site.id;
    button.classList.toggle("active", site.id === state.selectedId);
    button.innerHTML = `
      <span class="rank">${index + 1}</span>
      <span class="site-main">
        <b>${escapeHtml(site.name)}</b>
        <small>${escapeHtml(site.district || "")} · ${formatArea(site.area_m2)}</small>
      </span>
      <span class="score" style="background:${scoreColor(score)}">${Math.round(score)}</span>
    `;
    button.addEventListener("click", () => selectSite(site.id));
    list.appendChild(button);
  });

  $("#sites-count").textContent = String(sorted.length);
}

function addSiteMarkers() {
  state.sites.forEach((site) => {
    const [lng, lat] = site.centroid;
    const marker = L.circleMarker([lat, lng], {
      radius: 9, color: "#ffffff", weight: 2,
      fillColor: scoreColor(siteScore(site)), fillOpacity: 1,
    }).addTo(state.map);

    marker.bindTooltip(`${escapeHtml(site.name)} · ${Math.round(siteScore(site))}`, { direction: "top", offset: [0, -6] });
    marker.on("click", () => selectSite(site.id));
    state.markers.set(site.id, marker);
  });
}

function updateMarkerStyles() {
  state.sites.forEach((site) => {
    const marker = state.markers.get(site.id);
    if (!marker) return;
    const score = siteScore(site);
    marker.setStyle({ fillColor: scoreColor(score) });
    marker.setTooltipContent(`${escapeHtml(site.name)} · ${Math.round(score)}`);
  });
  highlightMarker(state.selectedId);
}

function highlightMarker(siteId) {
  state.markers.forEach((marker, id) => {
    if (id === siteId) {
      marker.setStyle({ radius: 13, weight: 3, color: "#1d2a22" });
      marker.bringToFront();
    } else {
      marker.setStyle({ radius: 9, weight: 2, color: "#ffffff" });
    }
  });
}

function sitePlants(site) {
  const catalog = Object.fromEntries(state.plants.map((p) => [p.id, p]));
  return (site.plants || [])
    .map((ref) => (catalog[ref.id] ? { ...catalog[ref.id], share: ref.share } : null))
    .filter(Boolean);
}

function renderCard(site) {
  const plants = sitePlants(site);
  const factors = Object.entries(FACTOR_LABELS).map(([key, label]) => {
    const raw = Number(site.factors?.[key] || 0);
    const value = Math.round(Math.max(0, Math.min(1, raw)) * 100);
    const color = key === "barrier" ? "#d97706" : "#1f7a4d";
    return `
      <div class="factor">
        <span>${label}</span>
        <div class="bar"><i style="width:${value}%;background:${color}"></i></div>
        <b>${value}%</b>
      </div>
    `;
  }).join("");

  const plantRows = plants.length
    ? plants.map((plant) => `
        <div class="plant">
          <span>${escapeHtml(plant.name)} <small>${escapeHtml(plant.latin || "")}</small></span>
          <span>${Math.round(Number(plant.share || 0) * 100)}%</span>
        </div>
      `).join("")
    : `<div class="plant"><span>Подбор растений появится после данных Ч1</span></div>`;

  const impact = site.impact || {};
  const inPlan = state.plan.has(site.id);
  const score = siteScore(site);

  $("#card").innerHTML = `
    <div class="card-head">
      <div>
        <div class="card-kicker">${escapeHtml(site.district || "Алматы")}</div>
        <h2 class="card-title">${escapeHtml(site.name)}</h2>
      </div>
      <div class="card-head-right">
        <span class="card-score" style="background:${scoreColor(score)}">${Math.round(score)}</span>
        <button class="close" type="button" data-close aria-label="Закрыть">×</button>
      </div>
    </div>
    <div class="card-body">
      <p class="desc">${escapeHtml(site.description || "")}</p>
      ${factors}
      <div class="impact">
        <div><b>${formatNumber(impact.trees)}</b><span>деревьев</span></div>
        <div><b>${formatNumber(impact.co2_kg_year)} кг</b><span>CO₂ / год</span></div>
        <div><b>−${Number(impact.cooling_c || 0).toFixed(1)} °C</b><span>охлаждение</span></div>
      </div>
      <div class="cost">
        <span>Ориентировочный бюджет</span>
        <b>${formatMoney(site.cost_kzt)}</b>
      </div>
      <div class="plants">
        <h4>Что посадить</h4>
        ${plantRows}
      </div>
      <button class="btn ${inPlan ? "secondary" : ""}" type="button" data-add>
        ${inPlan ? "Убрать из плана" : "Добавить в план"}
      </button>
    </div>
  `;
  $("#card").classList.add("open");

  $("#card").querySelector("[data-close]").addEventListener("click", closeCard);
  $("#card").querySelector("[data-add]").addEventListener("click", () => togglePlan(site.id));
}

function closeCard() {
  $("#card").classList.remove("open");
  state.selectedId = null;
  state.selectedSite = null;
  highlightMarker(null);
  document.querySelectorAll(".site-item").forEach((item) => item.classList.remove("active"));
}

function selectSite(siteId) {
  const site = state.sites.find((s) => s.id === siteId);
  if (!site) return;
  state.selectedId = siteId;
  state.selectedSite = site;
  site.dynamicScore = weightedScore(site.factors, readWeights());
  document.querySelectorAll(".site-item").forEach((item) => {
    item.classList.toggle("active", item.dataset.id === siteId);
  });
  const [lng, lat] = site.centroid;
  state.map.flyTo([lat, lng], Math.max(state.map.getZoom(), 13.5), { duration: 0.6 });
  highlightMarker(siteId);
  renderCard(site);
}

/* Локальный аналог POST /api/simulate */
function simulateLocal(ids) {
  const byId = Object.fromEntries(state.sites.map((s) => [s.id, s]));
  const unique = [...new Set(ids)];
  const selected = unique.map((id) => byId[id]).filter(Boolean);

  let totalArea = 0, totalCost = 0, totalPlants = 0, totalCo2 = 0, wCool = 0, wPoll = 0;
  for (const s of selected) {
    const imp = s.impact || {};
    const area = Number(s.area_m2 || 0);
    totalArea += area;
    totalCost += Number(s.cost_kzt || 0);
    totalPlants += Number(s.plants_count || 0);
    totalCo2 += Number(imp.co2_kg_year || 0);
    wCool += Number(imp.cooling_c || 0) * area;
    wPoll += Number(imp.pollinator_index || 0) * area;
  }
  const avgCool = totalArea ? wCool / totalArea : 0;
  const cooling = Math.min(3, avgCool * (1 + 0.05 * (selected.length - 1)));
  const pollinator = totalArea ? wPoll / totalArea : 0;

  return {
    site_ids: unique,
    area_m2: Math.round(totalArea * 10) / 10,
    plants_count: totalPlants,
    cost_kzt: totalCost,
    co2_kg_year: Math.round(totalCo2 * 10) / 10,
    cooling_c: Math.round(cooling * 10) / 10,
    pollinator_index: Math.round(pollinator * 100) / 100,
    breakdown: selected.map((s) => {
      const imp = s.impact || {};
      return {
        id: s.id,
        name: s.name,
        area_m2: Number(s.area_m2 || 0),
        cost_kzt: Number(s.cost_kzt || 0),
        plants_count: Number(s.plants_count || 0),
        co2_kg_year: Number(imp.co2_kg_year || 0),
        cooling_c: Number(imp.cooling_c || 0),
        pollinator_index: Number(imp.pollinator_index || 0),
      };
    }),
  };
}

function togglePlan(siteId) {
  if (state.plan.has(siteId)) state.plan.delete(siteId);
  else state.plan.add(siteId);
  updatePlan();
  if (state.selectedId === siteId) {
    const button = document.querySelector("#card [data-add]");
    if (button) {
      const inPlan = state.plan.has(siteId);
      button.textContent = inPlan ? "Убрать из плана" : "Добавить в план";
      button.classList.toggle("secondary", inPlan);
    }
  }
}

function updatePlan() {
  const bar = $("#plan-bar");
  if (!state.plan.size) {
    state.lastTotals = null;
    bar.classList.remove("open");
    bar.innerHTML = "";
    return;
  }

  const totals = simulateLocal([...state.plan]);
  state.lastTotals = totals;

  bar.innerHTML = `
    <div class="plan-metric"><b>${state.plan.size}</b><span>участков</span></div>
    <div class="plan-metric"><b>${formatArea(totals.area_m2)}</b><span>площадь</span></div>
    <div class="plan-metric"><b>${formatNumber(totals.plants_count)}</b><span>растений</span></div>
    <div class="plan-metric"><b>${formatMoney(totals.cost_kzt)}</b><span>бюджет</span></div>
    <div class="plan-metric"><b>−${Number(totals.cooling_c || 0).toFixed(1)} °C</b><span>охлаждение</span></div>
    <div class="plan-actions">
      <button id="plan-export" type="button">CSV</button>
      <button id="plan-clear" type="button">Очистить</button>
    </div>
  `;
  bar.classList.add("open");
  $("#plan-clear").addEventListener("click", clearPlan);
  $("#plan-export").addEventListener("click", exportPlan);
}

function exportPlan() {
  const totals = state.lastTotals;
  if (!totals) return;

  const rows = [["Участок", "Площадь, м2", "Растений", "Бюджет, ₸", "CO2, кг/год", "Охлаждение, °C"]];
  totals.breakdown.forEach((item) => {
    rows.push([item.name, item.area_m2, item.plants_count, item.cost_kzt, item.co2_kg_year, item.cooling_c]);
  });
  rows.push(["ИТОГО", totals.area_m2, totals.plants_count, totals.cost_kzt, totals.co2_kg_year, totals.cooling_c]);

  const csv = "\uFEFF" + rows
    .map((row) => row.map((cell) => `"${String(cell).replace(/"/g, '""')}"`).join(";"))
    .join("\r\n");
  const url = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = "pollinator-plan.csv";
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  toast(`Смета скачана: ${totals.breakdown.length} участков`);
}

function clearPlan() {
  state.plan.clear();
  state.lastTotals = null;
  $("#plan-bar").classList.remove("open");
  $("#plan-bar").innerHTML = "";
  if (state.selectedId) {
    const button = document.querySelector("#card [data-add]");
    if (button) {
      button.textContent = "Добавить в план";
      button.classList.remove("secondary");
    }
  }
}

/* Пересчёт с троттлингом через requestAnimationFrame, чтобы не дёргать DOM
   на каждое событие input при перетаскивании ползунка. */
let recalcQueued = false;
function recalcScores() {
  if (recalcQueued) return;
  recalcQueued = true;
  requestAnimationFrame(() => {
    recalcQueued = false;
    applyRecalc();
  });
}

function applyRecalc() {
  const weights = readWeights();

  $("#w-green-out").textContent = `${Math.round(weights.green * 100)}%`;
  $("#w-conn-out").textContent = `${Math.round(weights.connectivity * 100)}%`;
  $("#w-people-out").textContent = `${Math.round(weights.people * 100)}%`;

  state.sites.forEach((site) => {
    site.dynamicScore = weightedScore(site.factors, weights);
  });

  renderSites();
  updateMarkerStyles();

  if (state.selectedSite) {
    const score = weightedScore(state.selectedSite.factors, weights);
    state.selectedSite.dynamicScore = score;
    const chip = document.querySelector("#card .card-score");
    if (chip) {
      chip.textContent = Math.round(score);
      chip.style.background = scoreColor(score);
    }
  }

  if (state.hexLayer) {
    state.hexLayer.eachLayer((layer) => {
      const properties = layer.feature.properties;
      properties.dynamicScore = weightedScore(properties.factors, weights);
      layer.setStyle(hexStyle(layer.feature));
      if (layer.getTooltip()) {
        layer.setTooltipContent(`Оценка ${Math.round(properties.dynamicScore)}`);
      }
    });
  }
}

async function loadJSON(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${response.status} ${response.statusText} для ${url}`);
  return response.json();
}

async function init() {
  try {
    const [meta, grid, sites, plants, corridors] = await Promise.all([
      loadJSON("data/meta.json"),
      loadJSON("data/hexes.json"),
      loadJSON("data/sites.json"),
      loadJSON("data/plants.json"),
      loadJSON("data/corridors.json"),
    ]);

    state.sites = sites;
    state.plants = plants;
    updateStats(meta);
    renderSites();

    state.map = L.map("map", { zoomControl: false, preferCanvas: true });
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
      attribution: "© OpenStreetMap",
    }).addTo(state.map);
    L.control.zoom({ position: "bottomright" }).addTo(state.map);

    if (meta.bbox) {
      const [west, south, east, north] = meta.bbox;
      state.map.fitBounds([[south, west], [north, east]], { padding: [24, 24] });
    } else {
      state.map.setView([meta.center[1], meta.center[0]], 12);
    }

    state.hexLayer = L.geoJSON(grid, {
      style: hexStyle,
      onEachFeature: (feature, layer) => {
        layer.bindTooltip(`Оценка ${Math.round(feature.properties.score)}`, { sticky: true });
      },
    }).addTo(state.map);

    state.corridorLayer = L.geoJSON(corridors, {
      style: { color: "#1f7a4d", weight: 3, opacity: 0.85, dashArray: "6 8" },
    }).addTo(state.map);

    addSiteMarkers();

    $("#toggle-corridors").addEventListener("change", (event) => {
      if (event.target.checked) state.corridorLayer.addTo(state.map);
      else state.corridorLayer.remove();
    });

    ["w-green", "w-conn", "w-people"].forEach((id) => {
      $(`#${id}`).addEventListener("input", recalcScores);
    });

    $("#reset-weights").addEventListener("click", () => {
      $("#w-green").value = DEFAULTS.green;
      $("#w-conn").value = DEFAULTS.conn;
      $("#w-people").value = DEFAULTS.people;
      recalcScores();
      toast("Веса сброшены к базовым");
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && state.selectedId) closeCard();
    });

    applyRecalc();
    $("#loading").classList.add("hidden");
    setTimeout(() => $("#loading")?.remove(), 400);
  } catch (error) {
    $("#source-badge").textContent = "нет связи";
    $("#source-badge").className = "badge mock";
    $("#loading").innerHTML = `
      <div style="text-align:center;max-width:340px;padding:20px">
        <div style="font-size:30px;margin-bottom:8px">⚠️</div>
        <b style="color:#1d2a22">Не удалось загрузить данные</b>
        <p style="margin:8px 0 0">${escapeHtml(error.message)}</p>
        <p style="margin:8px 0 0">Проверьте соединение и обновите страницу.</p>
      </div>
    `;
  }
}

init();
