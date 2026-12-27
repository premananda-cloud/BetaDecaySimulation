# User guide

You will find out whether a bigger germanium crystal catches more of the energy from a
decay. No coding is needed. Terms are explained under **Help** in the app.

## 1. Start

In a terminal, in the project folder, run `./start.sh`. A page opens in your browser.
If it does not, open <http://127.0.0.1:8000>. Keep the terminal open while you work.

## 2. Make a run

Choose **New run**. Name it `small`, set radius `1` and height `2`, then **Start run**.
The page updates by itself until the run is done.

![New run form](../images/new-run.png)

## 3. Read the result

The big number on the right is the share of decays measured close to 2039 keV. Lower down,
a sentence says how many decays left all their energy in the crystal.

![Result of one run](../images/run.png)

## 4. Compare two runs

Make a second run named `large`, radius `4` and height `8`. Choose **Runs**, tick both and
press **Compare selected**.

![Runs list](../images/runs.png)

In the table, settings that differ are marked. Look at the row **Contained (%)**: which
crystal kept more?

![Comparison](../images/compare.png)

This picture compares the two decay modes; yours will compare two crystal sizes.

## 5. Study many sizes at once

Choose **Study** and press **Run study**. It runs four sizes and draws the curve.

![Study form](../images/study-form.png)

![Study result](../images/study-results.png)

## If something goes wrong

| You see | Do this |
|---|---|
| "Port is in use" | The app is probably already open: go to the address shown |
| A run marked Failed | The run page says why and what to do |
| "Interrupted" | The app was closed during the run. Use **Re-run with changes** |
| The page does not load | Check the terminal is still open; run `./start.sh` again |
