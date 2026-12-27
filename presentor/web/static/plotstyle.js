// The look shared by every plot.
const plotStyle = (() => {
  const colour = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  const axis = (title) => ({
    title: { text: title }, showline: true, linecolor: colour("--ink"),
    ticks: "outside", showgrid: false, zeroline: false,
  });
  const layout = (extra) => ({
    font: { family: '"IBM Plex Sans", sans-serif', size: 12, color: colour("--ink") },
    margin: { l: 70, r: 10, t: 10, b: 50 }, paper_bgcolor: "white", plot_bgcolor: "white", ...extra,
  });
  return { colour, axis, layout, config: { displayModeBar: false, responsive: true } };
})();
