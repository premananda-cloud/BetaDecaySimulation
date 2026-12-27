// Side view of the crystal, its volume and the expected statistical uncertainty.
(() => {
  const field = (id) => parseFloat(document.getElementById(id).value);
  const drawing = document.querySelector("#crystal path");
  const [radiusText, heightText] = document.querySelectorAll("#crystal text");

  function update() {
    const r = field("radius"), h = field("height"), n = field("events");
    const valid = r > 0 && h > 0;
    for (const part of [drawing, radiusText, heightText]) part.style.display = valid ? "" : "none";
    if (valid) {
      // Leave room for the end caps (a quarter of the width in total) and the labels.
      const scale = Math.min(180 / (2 * r), 220 / (h + 0.5 * r));
      const rx = r * scale, ry = rx / 4, tall = h * scale;
      const left = 130 - rx, right = 130 + rx, top = 130 - tall / 2, bottom = 130 + tall / 2;
      drawing.setAttribute("d",
        `M${left} ${top} a${rx} ${ry} 0 1 0 ${2 * rx} 0 a${rx} ${ry} 0 1 0 ${-2 * rx} 0 ` +
        `V${bottom} a${rx} ${ry} 0 0 0 ${2 * rx} 0 V${top} ` +
        `M130 ${top} H${right} M${right + 16} ${top} V${bottom} ` +
        `M${right + 10} ${top} h12 M${right + 10} ${bottom} h12`);
      radiusText.textContent = `r = ${r} cm`;
      radiusText.setAttribute("x", 134);
      radiusText.setAttribute("y", top - 4);
      heightText.textContent = `${h} cm`;
      heightText.setAttribute("x", right + 24);
      heightText.setAttribute("y", 134);
    }
    document.getElementById("volume").textContent =
      valid ? (Math.PI * r * r * h).toFixed(1) + " cm³" : "–";
    document.getElementById("uncertainty").textContent = n > 0
      ? `Statistical uncertainty on a fraction near 90 %: about ± ${(100 * Math.sqrt(0.09 / n)).toPrecision(1)} percentage points.`
      : "";
  }
  ["radius", "height", "events"].forEach((id) => document.getElementById(id).addEventListener("input", update));
  update();
})();
