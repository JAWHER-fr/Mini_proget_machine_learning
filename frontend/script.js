const API_BASE = window.location.protocol.startsWith("http")
  ? ""
  : "http://127.0.0.1:5000";

const PRESETS = {
  japan: {
    origin: "japan",
    cylinders: 4,
    displacement: 97,
    horsepower: 75,
    weight: 2150,
    acceleration: 16.5,
    model_year: 81,
  },
  europe: {
    origin: "europe",
    cylinders: 4,
    displacement: 121,
    horsepower: 98,
    weight: 2670,
    acceleration: 15.2,
    model_year: 79,
  },
  usa: {
    origin: "usa",
    cylinders: 8,
    displacement: 350,
    horsepower: 165,
    weight: 4200,
    acceleration: 11.5,
    model_year: 71,
  },
};

const ORIGIN_LABELS = { japan: "Japon", europe: "Europe", usa: "USA" };

const form = document.getElementById("predict-form");
const submitBtn = document.getElementById("submit-btn");
const formError = document.getElementById("form-error");
const apiStatus = document.getElementById("api-status");

const weightInput = document.getElementById("weight");
const weightHint = document.getElementById("weight-kg-hint");
const yearInput = document.getElementById("model_year");
const yearDisplay = document.getElementById("year-display");

const resultPlaceholder = document.getElementById("result-placeholder");
const resultContent = document.getElementById("result-content");
const resMpg = document.getElementById("res-mpg");
const resL100 = document.getElementById("res-l100");
const resBadge = document.getElementById("res-badge");
const gaugeFill = document.getElementById("gauge-fill");
const jsonRequestEl = document.getElementById("json-request");
const jsonResponseEl = document.getElementById("json-response");

const historyBody = document.getElementById("history-body");
const clearHistoryBtn = document.getElementById("clear-history-btn");
const sessionHistory = [];

function updateWeightHint() {
  const lbs = parseFloat(weightInput.value);
  weightHint.textContent = !Number.isNaN(lbs) && lbs > 0
    ? `≈ ${Math.round(lbs * 0.453592)} kg`
    : "";
}

function updateYearDisplay() {
  const yr = parseInt(yearInput.value, 10);
  yearDisplay.textContent = `19${yr} (${yr})`;
}

async function checkApiHealth() {
  try {
    const resp = await fetch(`${API_BASE}/health`);
    if (!resp.ok) throw new Error("API indisponible");
    const data = await resp.json();
    const r2 = data.metrics?.R2 ?? "--";
    apiStatus.textContent = `API Connectée • R² = ${r2}`;
    apiStatus.className = "status-pill status-ok";
  } catch {
    apiStatus.textContent = "API hors ligne (lancez python api/app.py)";
    apiStatus.className = "status-pill status-down";
  }
}

function applyPreset(key) {
  const preset = PRESETS[key];
  if (!preset) return;
  document.getElementById("origin").value = preset.origin;
  document.getElementById("cylinders").value = String(preset.cylinders);
  document.getElementById("displacement").value = preset.displacement;
  document.getElementById("horsepower").value = preset.horsepower;
  document.getElementById("weight").value = preset.weight;
  document.getElementById("acceleration").value = preset.acceleration;
  document.getElementById("model_year").value = preset.model_year;
  updateWeightHint();
  updateYearDisplay();
  hideError();
}

function showError(msg) {
  formError.textContent = msg;
  formError.classList.remove("hidden");
}

function hideError() {
  formError.textContent = "";
  formError.classList.add("hidden");
}

function validateClientPayload(payload) {
  if (Number.isNaN(payload.displacement) || payload.displacement < 40 || payload.displacement > 600) {
    return "La cylindrée doit être comprise entre 40 et 600 cu. in.";
  }
  if (payload.horsepower !== null && (Number.isNaN(payload.horsepower) || payload.horsepower < 30 || payload.horsepower > 400)) {
    return "La puissance moteur doit être comprise entre 30 et 400 ch (ou laissée vide).";
  }
  if (Number.isNaN(payload.weight) || payload.weight < 1000 || payload.weight > 7000) {
    return "Le poids du véhicule doit être compris entre 1000 et 7000 lbs.";
  }
  if (Number.isNaN(payload.acceleration) || payload.acceleration < 5 || payload.acceleration > 35) {
    return "L'accélération doit être comprise entre 5 et 35 secondes.";
  }
  return null;
}

function renderResult(payload, data) {
  resultPlaceholder.classList.add("hidden");
  resultContent.classList.remove("hidden");
  resMpg.textContent = `${data.predicted_mpg.toFixed(2)}`;
  resL100.textContent = `${data.liters_per_100km.toFixed(2)}`;
  resBadge.textContent = data.efficiency_class;
  resBadge.className = `eff-badge eff-${data.efficiency_code}`;

  const pct = Math.min(100, Math.max(5, ((data.predicted_mpg - 8) / (46 - 8)) * 100));
  gaugeFill.style.width = `${pct.toFixed(1)}%`;

  jsonRequestEl.textContent = JSON.stringify(payload, null, 2);
  jsonResponseEl.textContent = JSON.stringify(data, null, 2);
}

function addHistoryRow(payload, data) {
  sessionHistory.unshift({
    origin: ORIGIN_LABELS[payload.origin] || payload.origin,
    cylinders: payload.cylinders,
    weight: payload.weight,
    horsepower: payload.horsepower ?? "Imputé",
    year: `19${payload.model_year}`,
    mpg: data.predicted_mpg.toFixed(2),
    l100: data.liters_per_100km.toFixed(2),
    efficiency: data.efficiency_class,
    code: data.efficiency_code,
  });
  renderHistory();
}

function renderHistory() {
  if (sessionHistory.length === 0) {
    historyBody.innerHTML =
      '<tr class="empty-row"><td colspan="8">Aucune prédiction effectuée pour le moment.</td></tr>';
    return;
  }
  historyBody.innerHTML = sessionHistory
    .map(
      (item) => `
      <tr>
        <td>${item.origin}</td>
        <td>${item.cylinders}</td>
        <td>${item.weight}</td>
        <td>${item.horsepower}</td>
        <td>${item.year}</td>
        <td><strong>${item.mpg} mpg</strong></td>
        <td>${item.l100} L</td>
        <td><span class="eff-badge eff-${item.code}">${item.efficiency}</span></td>
      </tr>
    `
    )
    .join("");
}

document.querySelectorAll(".btn-preset").forEach((btn) => {
  btn.addEventListener("click", () => applyPreset(btn.dataset.preset));
});

weightInput.addEventListener("input", updateWeightHint);
yearInput.addEventListener("input", updateYearDisplay);

form.addEventListener("reset", () => {
  setTimeout(() => {
    updateWeightHint();
    updateYearDisplay();
    hideError();
  }, 0);
});

clearHistoryBtn.addEventListener("click", () => {
  sessionHistory.length = 0;
  renderHistory();
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  hideError();

  const hpRaw = document.getElementById("horsepower").value.trim();
  const payload = {
    origin: document.getElementById("origin").value,
    cylinders: parseInt(document.getElementById("cylinders").value, 10),
    displacement: parseFloat(document.getElementById("displacement").value),
    horsepower: hpRaw === "" ? null : parseFloat(hpRaw),
    weight: parseFloat(document.getElementById("weight").value),
    acceleration: parseFloat(document.getElementById("acceleration").value),
    model_year: parseInt(document.getElementById("model_year").value, 10),
  };

  const clientError = validateClientPayload(payload);
  if (clientError) {
    showError(clientError);
    return;
  }

  submitBtn.disabled = true;
  submitBtn.textContent = "Calcul en cours…";

  try {
    const resp = await fetch(`${API_BASE}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await resp.json();
    if (!resp.ok) {
      const details = Array.isArray(data.details) ? data.details.join(" ") : data.error;
      showError(details || "Erreur lors de la prédiction.");
      return;
    }
    renderResult(payload, data);
    addHistoryRow(payload, data);
  } catch {
    showError("Impossible de contacter l'API Flask. Vérifiez que le serveur tourne sur http://127.0.0.1:5000.");
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Prédire la consommation";
  }
});

updateWeightHint();
updateYearDisplay();
checkApiHealth();
