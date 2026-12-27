// Draws the Compare and Study plots from the data embedded in the page.
(() => {
  const { colour, axis, layout, config } = plotStyle;

  function spectra(data) {
    const positive = data.curves.flatMap((c) => c.values.filter((v) => v > 0));
    const low = positive.length ? positive.reduce((a, b) => Math.min(a, b)) : 1e-6;
    const high = positive.length ? positive.reduce((a, b) => Math.max(a, b)) : 1;
    const traces = data.curves.map((c) => {
      const y = c.values.map((v) => (v > 0 ? v : low / 10));
      return { x: c.edges, y: [...y, y.at(-1)], name: c.name, mode: "lines",
               line: { shape: "hv", width: 1.5, dash: c.dash, color: colour(`--mode-${c.mode}`) } };
    });
    Plotly.react("chart", traces, layout({
      xaxis: axis("measured energy (keV)"),
      yaxis: { ...axis("fraction of decays per keV"), type: "log", exponentformat: "power",
               range: [Math.log10(low / 2), Math.log10(high * 2)] },
      shapes: [{ type: "rect", xref: "x", yref: "paper", x0: data.window[0], x1: data.window[1],
                 y0: 0, y1: 1, fillcolor: "rgba(0,0,0,0.1)", line: { width: 0 } }],
      showlegend: true, legend: { orientation: "h", y: 1.1 },
    }), config);
  }

  function study(data) {
    const trace = (points, extra) => ({
      x: points.map((p) => p.value), y: points.map((p) => p.y), ...extra,
    });
    const values = data.points.filter((p) => !p.limit);
    const limits = data.points.filter((p) => p.limit);
    const ink = colour(`--mode-${data.mode}`);
    Plotly.react("chart", [
      trace(values, { mode: "lines+markers", name: "value", line: { color: ink, width: 1.5 },
                      error_y: { array: values.map((p) => p.error), thickness: 1 } }),
      trace(limits, { mode: "markers", name: "upper limit",
                      marker: { color: ink, size: 9, symbol: "triangle-down-open" } }),
    ], layout({
      xaxis: axis(data.x), yaxis: axis(data.y),
      showlegend: limits.length > 0, legend: { orientation: "h", y: 1.1 },
    }), config);
  }

  function draw() {
    const source = document.getElementById("chart-data");
    if (!source || !document.getElementById("chart")) return;
    const data = JSON.parse(source.textContent);
    (data.kind === "study" ? study : spectra)(data);
  }

  for (const format of ["png", "svg"]) {
    document.addEventListener("click", (event) => {
      if (event.target.id === format) {
        Plotly.downloadImage("chart", { format, width: 1100, height: 520, filename: "plot" });
      }
    });
  }
  // The study page replaces its results while runs are still going.
  document.addEventListener("htmx:afterSettle", draw);
  draw();
})();
