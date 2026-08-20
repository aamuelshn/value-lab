const profiles = {
  batter: [
    ["age", "Age", 18, 45, 27, 1], ["plate_appearances", "Plate appearances", 1, 800, 620, 1],
    ["hits", "Hits", 0, 300, 160, 1], ["home_runs", "Home runs", 0, 80, 28, 1],
    ["runs", "Runs", 0, 220, 88, 1], ["rbi", "RBI", 0, 220, 92, 1],
    ["walks", "Walks", 0, 250, 65, 1], ["strikeouts", "Strikeouts", 0, 300, 135, 1],
    ["stolen_bases", "Stolen bases", 0, 100, 12, 1], ["ops", "OPS", .3, 1.5, .835, .001]
  ],
  pitcher: [
    ["age", "Age", 18, 48, 28, 1], ["games", "Games", 1, 100, 31, 1],
    ["innings_pitched", "Innings pitched", 1, 350, 175, .1], ["era", "ERA", 0, 15, 3.45, .01],
    ["strikeouts", "Strikeouts", 0, 400, 190, 1], ["walks", "Walks", 0, 200, 52, 1],
    ["home_runs_allowed", "Home runs allowed", 0, 80, 20, 1], ["wins", "Wins", 0, 30, 13, 1],
    ["saves", "Saves", 0, 70, 0, 1]
  ]
};

let role = "batter";
const fields = document.querySelector("#fields");
const form = document.querySelector("#profileForm");
const money = value => new Intl.NumberFormat("en-US", {style:"currency", currency:"USD", maximumFractionDigits:0}).format(value);

function drawFields() {
  fields.innerHTML = profiles[role].map(([name,label,min,max,value,step]) => `
    <label class="field"><span>${label}</span><div class="input-wrap"><input name="${name}" type="number" min="${min}" max="${max}" value="${value}" step="${step}" required></div></label>
  `).join("");
}

document.querySelectorAll(".tab").forEach(button => button.addEventListener("click", () => {
  role = button.dataset.role;
  document.querySelectorAll(".tab").forEach(tab => tab.classList.toggle("active", tab === button));
  drawFields();
  document.querySelector("#result").hidden = true;
  document.querySelector("#emptyResult").hidden = false;
}));

form.addEventListener("submit", async event => {
  event.preventDefault();
  const button = form.querySelector("button[type=submit]");
  button.disabled = true; button.firstChild.textContent = "Calculating… ";
  const payload = {role};
  for (const [key, value] of new FormData(form)) payload[key] = Number(value);
  try {
    const response = await fetch("/api/estimate", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(payload)});
    const body = await response.json();
    if (!response.ok) throw new Error(body.detail?.[0]?.msg || "The profile could not be estimated.");
    const estimate = body.estimate;
    document.querySelector("#tier").textContent = estimate.tier;
    document.querySelector("#midpoint").textContent = money(estimate.midpoint);
    document.querySelector("#low").textContent = money(estimate.low);
    document.querySelector("#high").textContent = money(estimate.high);
    document.querySelector("#factors").innerHTML = estimate.factors.map(f => `<div class="factor"><div><span>${f.label}</span><strong>${Math.round(f.value)}</strong></div><div class="meter"><i style="width:${f.value}%"></i></div><small>${f.note}</small></div>`).join("");
    document.querySelector("#emptyResult").hidden = true;
    document.querySelector("#result").hidden = false;
  } catch (error) { alert(error.message); }
  finally { button.disabled = false; button.firstChild.textContent = "Estimate annual value "; }
});

drawFields();
