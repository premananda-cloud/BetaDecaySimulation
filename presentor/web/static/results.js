// Draws the spectrum, window fraction and decay positions of a finished run.
(() => {
  const root = document.getElementById("results");
  const form = document.getElementById("controls");
  const problem = document.getElementById("problem");
  const run = root.dataset.run;
  let view = root.dataset.view;
  let latest = 0;

  const colour = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  const query = () => new URLSearchParams({
    fwhm: form.elements.fwhm.value, window: form.elements.window.value, view,
  });
  const axis = (title) => ({
    title: { text: title }, showline: true, linecolor: colour("--ink"),
    ticks: "outside", showgrid: false, zeroline: false,
  });
  const layout = (extra) => ({
    font: { family: '"IBM Plex Sans", sans-serif', size: 12, color: colour("--ink") },
    margin: { l: 70, r: 10, t: 10, b: 50 }, paper_bgcolor: "white", plot_bgcolor: "white", ...extra,
  });
  const config = { displayModeBar: false, responsive: true };

  function drawSpectrum(data) {
    const positive = data.values.filter((v) => v > 0);
    const low = positive.length ? Math.min(...positive) : 1;
    const high = positive.length ? Math.max(...positive) : 10;
    // A log axis cannot show zero, so empty bins are placed just below the axis.
    const y = data.values.map((v) => (v > 0 ? v : low / 10));
    Plotly.react("spectrum", [{
      x: data.edges, y: [...y, y[y.length - 1]], mode: "lines",
      line: { shape: "hv", width: 1.5, color: colour(`--mode-${data.mode}`) },
      hovertemplate: "from %{x:.1f} keV: %{y:.3g}<extra></extra>",
    }], layout({
      xaxis: { ...axis("measured energy (keV)"), range: [data.edges[0], data.edges.at(-1)] },
      yaxis: { ...axis(data.unit), type: "log", exponentformat: "power",
               range: [Math.log10(low / 2), Math.log10(high * 2)] },
      shapes: [{ type: "rect", xref: "x", yref: "paper", x0: data.window[0], x1: data.window[1],
                 y0: 0, y1: 1, fillcolor: "rgba(0,0,0,0.1)", line: { width: 0 } }],
    }), config);
  }

  function drawFraction(data) {
    const f = data.fraction;
    document.getElementById("fraction").textContent =
      f.kind === "too_few" ? "Too few events" : `${data.text} %`;
    const notes = {
      value: `${Math.round(f.effective).toLocaleString("en")} effective events of ${f.events.toLocaleString("en")}.`,
      limit: `95 % upper limit: none of ${f.events.toLocaleString("en")} decays reached the window.`,
      too_few: `Only ${(f.effective ?? 0).toFixed(1)} effective events near the window, below the 20 needed. Use an endpoint tail run.`,
    };
    document.getElementById("fraction-note").textContent = notes[f.kind];
  }

  function drawPositions(p) {
    const points = (group, name, marker) => ({
      x: group.r, y: group.z, mode: "markers", type: "scatter", name, marker, hoverinfo: "skip",
    });
    Plotly.react("positions", [
      points(p.contained, "all energy kept", { size: 3, color: "#9a9ca0" }),
      points(p.escaped, "some escaped", { size: 6, color: colour("--ink"), symbol: "x-thin-open" }),
    ], layout({
      // Equal scales, shrinking the plot area rather than widening the range into r < 0.
      xaxis: { ...axis("distance from axis (cm)"), rangemode: "nonnegative", constrain: "domain" },
      yaxis: { ...axis("height (cm)"), scaleanchor: "x", constrain: "domain" },
      legend: { orientation: "h", y: 1.08 }, showlegend: true,
    }), config);
    document.getElementById("shown").textContent =
      `${(100 * p.contained_fraction).toFixed(1)} % of decays left all their energy in the crystal. ` +
      `Showing ${p.shown.toLocaleString("en")} of ${p.total.toLocaleString("en")}. ` +
      "Fewer points near the axis is expected: there is less volume there.";
  }

  async function update() {
    const request = ++latest;
    root.querySelectorAll("button[data-view]").forEach(
      (b) => b.setAttribute("aria-pressed", b.dataset.view === view));
    let message = "";
    try {
      const reply = await fetch(`/runs/${run}/results?${query()}`);
      const data = await reply.json();
      if (request !== latest) return; // a newer request has been made
      if (reply.ok) {
        drawSpectrum(data);
        drawFraction(data);
        drawPositions(data.positions);
        document.getElementById("csv").href = `/runs/${run}/spectrum.csv?${query()}`;
      } else {
        message = typeof data.detail === "string" ? data.detail : "Enter numbers for resolution and window.";
      }
    } catch {
      message = "Could not load the results. Is the server still running?";
    }
    problem.textContent = message;
    problem.hidden = !message;
    // Old numbers must not sit next to an error.
    if (message) {
      document.getElementById("fraction").textContent = "–";
      document.getElementById("fraction-note").textContent = "";
      Plotly.purge("spectrum");
    }
  }

  form.addEventListener("submit", (event) => { event.preventDefault(); update(); });
  root.querySelectorAll("button[data-view]").forEach((button) =>
    button.addEventListener("click", () => { view = button.dataset.view; update(); }));
  for (const format of ["png", "svg"]) {
    document.getElementById(format).addEventListener("click", () =>
      Plotly.downloadImage("spectrum", { format, width: 1100, height: 520, filename: `run${run}-spectrum` }));
  }
  update();
})();
