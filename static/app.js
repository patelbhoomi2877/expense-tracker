let chart;
document.getElementById("date").valueAsDate = new Date();

async function api(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (res.status === 401) { location.href = "/login"; return; }
  return res.json();
}

async function load() {
  const [expenses, summary] = await Promise.all([
    api("/api/expenses"),
    api("/api/summary"),
  ]);
  document.getElementById("total").textContent = "₹" + summary.total.toFixed(2);
  document.getElementById("month").textContent = "₹" + summary.this_month.toFixed(2);

  document.getElementById("rows").innerHTML = expenses.map(e => `
    <tr>
      <td>${e.date}</td>
      <td>${escapeHtml(e.title)}</td>
      <td>${e.category}</td>
      <td>₹${e.amount.toFixed(2)}</td>
      <td><button class="danger" onclick="removeExpense(${e.id})">✕</button></td>
    </tr>`).join("") || `<tr><td colspan="5">Haji koi expense nathi</td></tr>`;

  drawChart(summary.by_category);
}

function drawChart(data) {
  const ctx = document.getElementById("chart");
  if (chart) chart.destroy();
  chart = new Chart(ctx, {
    type: "doughnut",
    data: {
      labels: data.map(d => d.category),
      datasets: [{ data: data.map(d => d.total) }],
    },
  });
}

async function addExpense() {
  const msg = document.getElementById("msg");
  const data = await api("/api/expenses", {
    method: "POST",
    body: JSON.stringify({
      title: document.getElementById("title").value,
      amount: document.getElementById("amount").value,
      category: document.getElementById("category").value,
      date: document.getElementById("date").value,
    }),
  });
  if (data.error) { msg.textContent = data.error; return; }
  msg.textContent = "";
  document.getElementById("title").value = "";
  document.getElementById("amount").value = "";
  load();
}

async function removeExpense(id) {
  await api("/api/expenses/" + id, { method: "DELETE" });
  load();
}

async function logout() {
  await api("/api/logout", { method: "POST" });
  location.href = "/login";
}

function escapeHtml(s) {
  return s.replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}

load();
