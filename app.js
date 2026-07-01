const API = "http://127.0.0.1:8000";

const map = L.map("map").setView([20, 0], 2);
L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png").addTo(map);

let geoLayer;
let activeLayer = "temperature";
let heatmapData = {};

function colorScale(v) {
  if (v == null) return "#ccc";
  if (v > 2) return "#800026";
  if (v > 1.5) return "#BD0026";
  if (v > 1) return "#E31A1C";
  if (v > 0.5) return "#FC4E2A";
  return "#FD8D3C";
}

function styleFeature(f) {
  const iso = f.properties.ADM0_A3;
  const v = heatmapData[iso];
  return {
    fillColor: colorScale(v),
    weight: 1,
    color: "#555",
    fillOpacity: 0.7
  };
}

function onEachFeature(feature, layer) {
  const iso = feature.properties.ADM0_A3;
  if (!iso || iso === "-99") return;

  layer.on("click", async () => {
    const res = await fetch(`${API}/country/${iso}`);
    if (!res.ok) {
      document.getElementById("info").innerText = "No data";
      return;
    }
    const d = await res.json();

    document.getElementById("info").innerHTML = `
      <h2>${d.country}</h2>
      <p>🌡 Temp: ${d.climate_response.temperature.mean_anomaly}</p>
      <p>🟢 CO₂: ${d.atmospheric_consumption.co2.mean_anomaly}</p>
      <p>🔵 NO₂: ${d.atmospheric_consumption.no2.mean}</p>
    `;
  });
}

async function loadHeatmap() {
  const res = await fetch(`${API}/heatmap/${activeLayer}`);
  const data = await res.json();

  if (!Array.isArray(data)) return;

  heatmapData = {};
  data.forEach(d => heatmapData[d.iso3] = d.value);

  geoLayer.setStyle(styleFeature);
}

function setLayer(layer) {
  activeLayer = layer;
  loadHeatmap();
}

fetch("world.geojson")
  .then(r => r.json())
  .then(g => {
    geoLayer = L.geoJSON(g, {
      style: styleFeature,
      onEachFeature
    }).addTo(map);

    loadHeatmap();
  });
