const HASH = "30cf41cb464ea5489bb6a5e3e6d3629f93cd2f5e01dff9ee7c7e1021d475190e",
  $ = (id) => document.getElementById(id);
let data,
  rule = "checkpoint_half",
  family = "strong",
  T = 1024,
  ix = 0,
  log = false,
  timer = null,
  undo = null;
const labels = {
  last: "Last iterate",
  uniform_all: "All produced points",
  half: "Exact half",
  quarter: "Exact quarter",
  sqrt: "Square-root suffix",
  linear_all: "Linear weights",
  ema_09: "Exponential mean",
  checkpoint_half: "Checkpoint window",
  matched_checkpoint: "Matched exact window",
  best_produced_oracle: "Best produced · privileged",
};
const fmt = (x) => Number(x).toPrecision(6);
const cases = () => data.cases.filter((c) => c.family === family && c.T === T);
const current = () => cases()[ix];
const stop = () => {
  clearInterval(timer);
  timer = null;
  $("play").textContent = "Play saved stops";
};
function snapshot() {
  return { case_id: current().id, rule, note: $("note").value };
}
function apply(s) {
  const c = data.cases.find((c) => c.id === s.case_id);
  if (!c || !labels[s.rule])
    throw Error("Saved review does not match this study.");
  family = c.family;
  T = c.T;
  ix = cases().findIndex((x) => x.id === c.id);
  rule = s.rule;
  $("note").value = typeof s.note === "string" ? s.note : "";
  noteText = $("note").value;
  render();
}
function plot(values, selected) {
  const W = 1000,
    H = 300,
    L = 72,
    R = 20,
    B = 40,
    U = 20,
    v = values.slice(1),
    f = (y) => (log ? Math.log10(Math.max(y, 1e-20)) : y),
    lo = log ? Math.min(...v.map(f)) : 0,
    hi = Math.max(...v.map(f)),
    x = (i) => L + (i / (values.length - 1)) * (W - L - R),
    y = (n) => H - B - ((f(n) - lo) / (hi - lo || 1)) * (H - B - U);
  let path = v
    .map((n, i) => `${i ? "L" : "M"}${x(i + 1).toFixed(2)},${y(n).toFixed(2)}`)
    .join(" ");
  let markers = "";
  for (let n = 1; n < values.length; n *= 2)
    markers += `<line x1="${x(n)}" x2="${x(n)}" y1="20" y2="260" stroke="#738567" stroke-dasharray="3 6"/>`;
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Saved trajectory objective errors and selected averaging window"><rect x="${x(selected.start_produced_index)}" y="20" width="${Math.max(2, x(selected.end_produced_index) - x(selected.start_produced_index))}" height="240" fill="#c7d8b8" opacity=".65"/>${markers}<path d="${path}" fill="none" stroke="#526d83" stroke-width="3"/><text x="4" y="25" fill="currentColor">${fmt(Math.max(...v))}</text><text x="4" y="260" fill="currentColor">${log ? fmt(Math.min(...v)) : "0"}</text><text x="72" y="290" fill="currentColor">Update 1</text><text x="840" y="290" fill="currentColor">${values.length - 1} updates</text></svg>`;
}
function render() {
  const c = current(),
    m = c.methods[rule];
  $("family").value = family;
  $("horizon").value = T;
  $("stop").max = cases().length - 1;
  $("stop").value = ix;
  $("stop-label").textContent = `${c.N} / ${T} · ${c.id}`;
  $("curve").innerHTML = plot(
    data.curves.find((x) => x.key === c.trajectory_key).objective_by_update,
    m,
  );
  const trajectoryValues = data.curves.find(x => x.key === c.trajectory_key).objective_by_update.slice(1);
  const axisText = document.createElement("p");
  axisText.className = "axis-readout";
  axisText.textContent = `Produced-point errors ${fmt(Math.min(...trajectoryValues))} to ${fmt(Math.max(...trajectoryValues))}. Selected support: updates ${m.start_produced_index}–${m.end_produced_index} of ${T}. ${log ? "Logarithmic" : "Linear"} error scale.`;
  $("curve").append(axisText);
  $("scale").setAttribute("aria-pressed", log);
  if (!$("rules").children.length) $("rules").innerHTML = Object.keys(labels)
    .map(
      (k) =>
        `<button data-rule="${k}" aria-pressed="${k === rule}">${labels[k]}</button>`,
    )
    .join("");
  for (const button of $("rules").querySelectorAll("button")) button.setAttribute("aria-pressed", String(button.dataset.rule === rule));
  $("readout").textContent =
    `${labels[rule]}: ${fmt(m.objective_gap)} · exact half: ${fmt(c.methods.half.objective_gap)} · matched checkpoint window: ${fmt(c.methods.matched_checkpoint.objective_gap)}`;
  $("comparison").innerHTML = Object.entries(c.methods)
    .map(
      ([k, v]) =>
        `<tr><th scope="row">${labels[k]}</th><td>${fmt(v.objective_gap)}</td><td>${v.start_produced_index}–${v.end_produced_index} (${v.points_in_support})</td></tr>`,
    )
    .join("");
  const a = m.first32_coordinates,
    max = Math.max(...a.map(Math.abs), 1e-20);
  $("coordinates").innerHTML =
    `<svg viewBox="0 0 1000 220" role="img" aria-label="First 32 output coordinates in original order">${a.map((v, i) => `<rect x="${i * 30 + 20}" y="${110 - Math.max(0, (v / max) * 95)}" width="20" height="${Math.max(1, Math.abs((v / max) * 95))}" fill="#6f845e"/>`).join("")}<line x1="10" x2="990" y1="110" y2="110" stroke="currentColor"/></svg>`;
  $("coordinate-scope").textContent =
    `Showing ${a.length} of ${m.coordinate_preview_scope.total} coordinates, in original order. Full vectors are in the repository; this preview is not a norm or a complete vector.`;
}
async function load() {
  try {
    const r = await fetch("data.json", { cache: "no-store" });
    if (!r.ok) throw Error(`Data request failed (${r.status})`);
    const bytes = await r.arrayBuffer(),
      hash = Array.from(
        new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)),
      )
        .map((b) => b.toString(16).padStart(2, "0"))
        .join("");
    if (hash !== HASH)
      throw Error("Study checksum mismatch; results were not loaded.");
    data = JSON.parse(new TextDecoder().decode(bytes));
    $("horizon").innerHTML = data.input_spec.horizons
      .map((n) => `<option>${n}</option>`)
      .join("");
    ix = cases().findIndex((c) => c.N === 1023);
    $("status").textContent = "Verified saved results · 174 cases";
    $("workbench").hidden = false;
    render();
  } catch (e) {
    $("status").textContent = e.message + " ";
    const b = document.createElement("button");
    b.textContent = "Retry";
    b.onclick = load;
    $("status").append(b);
  }
}
let noteText = "";
let observer;
function bind() {
  if (observer) observer.disconnect();
  $("family").onchange = (e) => {
    stop();
    family = e.target.value;
    ix = Math.min(ix, cases().length - 1);
    render();
  };
  $("horizon").onchange = (e) => {
    stop();
    T = +e.target.value;
    ix = Math.min(ix, cases().length - 1);
    render();
  };
  $("stop").oninput = (e) => {
    stop();
    ix = +e.target.value;
    render();
  };
  $("rules").onclick = (e) => {
    if (e.target.dataset.rule) {
      rule = e.target.dataset.rule;
      render();
    }
  };
  $("scale").onclick = () => {
    log = !log;
    render();
  };
  $("next").onclick = () => {
    stop();
    ix = (ix + 1) % cases().length;
    render();
  };
  $("reset").onclick = () => {
    stop();
    family = "strong";
    T = 1024;
    ix = cases().findIndex((c) => c.N === 1023);
    rule = "checkpoint_half";
    render();
  };
  $("play").onclick = () => {
    if (timer) {
      stop();
      return;
    }
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
      $("next").click();
      return;
    }
    if (ix === cases().length - 1) ix = 0;
    timer = setInterval(() => {
      ix++;
      render();
      if (ix === cases().length - 1) stop();
    }, 700);
    $("play").textContent = "Pause";
  };
  observer = new IntersectionObserver(([e]) => {
    if (!e.isIntersecting) stop();
  });
  observer.observe($("curve"));
  $("note").oninput = () => {
    noteText = $("note").value;
  };
  $("save").onclick = () => {
    try {
      localStorage.setItem(
        "history-window-review",
        JSON.stringify({ hash: HASH, ...snapshot() }),
      );
      $("review-status").textContent = "Saved on this browser.";
    } catch (e) {
      $("review-status").textContent = "Local save unavailable: " + e.message;
    }
  };
  $("restore").onclick = () => {
    try {
      const s = JSON.parse(localStorage.getItem("history-window-review"));
      if (!s || s.hash !== HASH)
        throw Error("No saved review for this data revision.");
      undo = snapshot();
      stop();
      apply(s);
      $("review-status").textContent = "Review restored.";
    } catch (e) {
      $("review-status").textContent = e.message;
    }
  };
  $("undo").onclick = () => {
    if (undo) {
      apply(undo);
      undo = null;
      $("review-status").textContent = "Restore undone.";
    }
  };
  $("clear").onclick = () => {
    try {
      localStorage.removeItem("history-window-review");
      $("review-status").textContent = "Saved review cleared.";
    } catch (e) {
      $("review-status").textContent = e.message;
    }
  };
  $("export").onclick = () => {
    const c = current(),
      m = c.methods[rule],
      blob = new Blob(
        [
          JSON.stringify(
            {
              schema: 1,
              data_sha256: HASH,
              ...snapshot(),
              family,
              T,
              N: c.N,
              selected: m,
              exact_half: c.methods.half,
              matched_checkpoint: c.methods.matched_checkpoint,
              scope: data.summary.scope,
            },
            null,
            2,
          ),
        ],
        { type: "application/json" },
      ),
      url = URL.createObjectURL(blob),
      a = document.createElement("a");
    a.href = url;
    a.download = `history-window-${c.id}.json`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
}
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
bind();
document.addEventListener("study:restore", () => {
  stop();
  bind();
  if (data) {
    $("note").value = noteText;
    render();
  }
});
load();
