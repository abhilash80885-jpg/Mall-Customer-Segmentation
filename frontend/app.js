// Same origin when served by Flask (port 5000); otherwise point at the Flask server.
const API = location.port === "5000" ? "" : "http://127.0.0.1:5000";
const css = getComputedStyle(document.documentElement);
const color = (i) => css.getPropertyValue(`--c${i % 5}`).trim();
const ink = css.getPropertyValue("--ink").trim();
const muted = css.getPropertyValue("--muted").trim();
const line = css.getPropertyValue("--line").trim();
Chart.defaults.color = muted;
Chart.defaults.borderColor = line;
Chart.defaults.font.family = "Lexend, system-ui, sans-serif";

let profiles = [], scatter, predictedPoint = null;

async function get(path, opts) {
  const res = await fetch(API + path, opts);
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || `Request failed (${res.status})`);
  return data;
}

async function loadSummary() {
  const s = await get("/api/summary");
  const g = s.gender;
  document.getElementById("stats").innerHTML = [
    [s.total_customers, "customers"], [s.clusters, "segments"],
    [s.average_age, "average age"], [`$${s.average_income_k}k`, "average income"],
    [s.average_spending, "average spending score"],
    [`${g.Female || 0} / ${g.Male || 0}`, "female / male"],
  ].map(([v, l]) => `<div class="stat"><b>${v}</b><span>${l}</span></div>`).join("");
}

async function loadProfiles() {
  profiles = await get("/api/profiles");
  document.getElementById("profiles").innerHTML = profiles.map(p => `
    <div class="profile" style="--seg:${color(p.Cluster)}">
      <h3>${p.Segment_Name}</h3>
      <p>${p.Customer_Count} customers (${p.Customer_Share_Pct}%)<br>
      Age ${p.Average_Age} · Income $${p.Average_Income_k}k<br>Spending score ${p.Average_Spending}</p>
    </div>`).join("");
  const sel = document.getElementById("clusterFilter");
  profiles.forEach(p => sel.add(new Option(p.Segment_Name, p.Cluster)));

  new Chart(document.getElementById("sizeChart"), {
    type: "bar",
    data: { labels: profiles.map(p => p.Segment_Name),
      datasets: [{ data: profiles.map(p => p.Customer_Count), backgroundColor: profiles.map(p => color(p.Cluster)) }] },
    options: { maintainAspectRatio: false, plugins: { legend: { display: false } },
      scales: { y: { beginAtZero: true, title: { display: true, text: "Customers" } } } },
  });
}

async function loadScatter() {
  const gender = document.getElementById("genderFilter").value;
  const rows = await get(`/api/customers${gender ? `?gender=${gender}` : ""}`);
  const datasets = profiles.map(p => ({
    label: p.Segment_Name,
    data: rows.filter(r => r.Cluster === p.Cluster).map(r => ({ x: r.Income, y: r.Spending, age: r.Age, id: r.CustomerID })),
    backgroundColor: color(p.Cluster), pointRadius: 5,
  }));
  if (predictedPoint) datasets.push(predictedPoint);
  if (scatter) { scatter.data.datasets = datasets; scatter.update(); return; }
  scatter = new Chart(document.getElementById("scatter"), {
    type: "scatter", data: { datasets },
    options: {
      maintainAspectRatio: false,
      plugins: { tooltip: { callbacks: { label: c => c.raw.id
        ? `Customer ${c.raw.id}: age ${c.raw.age}, $${c.raw.x}k, score ${c.raw.y}`
        : `New customer: $${c.raw.x}k, score ${c.raw.y}` } } },
      scales: { x: { title: { display: true, text: "Annual income (k$)" } },
                y: { title: { display: true, text: "Spending score (1–100)" }, min: 0, max: 100 } },
    },
  });
}

async function loadEvaluation() {
  const ev = await get("/api/evaluation");
  new Chart(document.getElementById("evalChart"), {
    type: "line",
    data: { labels: ev.map(e => `k=${e.k}`),
      datasets: [{ label: "Silhouette (higher is better)", data: ev.map(e => e.silhouette),
        borderColor: color(3), backgroundColor: color(3), tension: .25 }] },
    options: { maintainAspectRatio: false },
  });
}

async function loadTable() {
  const c = document.getElementById("clusterFilter").value;
  const rows = await get(`/api/customers${c !== "" ? `?cluster=${c}` : ""}`);
  document.getElementById("customerRows").innerHTML = rows.map(r => `
    <tr><td>${r.CustomerID}</td><td>${r.Gender}</td><td>${r.Age}</td><td>${r.Income}</td><td>${r.Spending}</td>
    <td><span class="dot" style="--seg:${color(r.Cluster)}"></span>${r.Segment}</td></tr>`).join("");
}

document.getElementById("spending").addEventListener("input", e =>
  document.getElementById("spendingOut").textContent = e.target.value);
document.getElementById("genderFilter").addEventListener("change", loadScatter);
document.getElementById("clusterFilter").addEventListener("change", loadTable);

document.getElementById("predictForm").addEventListener("submit", async e => {
  e.preventDefault();
  const box = document.getElementById("result");
  const val = id => +document.getElementById(id).value;
  const body = { age: val("age"), income: val("income"), spending: val("spending") };
  try {
    const r = await get("/api/predict", { method: "POST",
      headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    box.className = "result";
    box.innerHTML = `<strong style="color:${color(r.cluster)}">${r.segment}</strong>
      Similar customers average age ${r.profile.Average_Age}, income $${r.profile.Average_Income_k}k
      and spending score ${r.profile.Average_Spending}. This group is ${r.profile.Customer_Share_Pct}% of all customers.`;
    predictedPoint = { label: "New customer", data: [{ x: body.income, y: body.spending }],
      backgroundColor: color(r.cluster), borderColor: ink, borderWidth: 2, pointStyle: "star", pointRadius: 14 };
    loadScatter();
  } catch (err) {
    box.className = "result err";
    box.textContent = err.message;
  }
});

(async () => {
  const status = document.getElementById("status");
  try {
    await loadProfiles();
    await Promise.all([loadSummary(), loadScatter(), loadEvaluation(), loadTable()]);
    status.textContent = "Backend connected"; status.className = "status ok";
  } catch (err) {
    status.textContent = "Backend not reachable. Start it with: python backend/app.py";
    status.className = "status bad";
    console.error(err);
  }
})();
