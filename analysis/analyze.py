"""Print window fractions and plot spectra. Run through scripts/analyze.sh."""
import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from resolution import Q_KEV, Resolution, fraction_in_window, load, window


def plot(samples, resolution, width, seed, output):
    """Each curve is a probability density, normalised over all decays of its mode."""
    figure, (full, zoom) = plt.subplots(2, 1, figsize=(8, 8))
    for axis, limits, bin_width in ((full, (0, 2100), 10.0), (zoom, (2000, 2060), 0.5)):
        edges = np.arange(limits[0], limits[1] + bin_width, bin_width)
        for label, data in samples:
            # A restricted sample says nothing below its lower limit.
            if axis is full and data["esum_min_keV"][0] > 0:
                continue
            energy = resolution.smear(data["edep_keV"], seed)
            weights = 1.0 / data["to_all_events"] / len(energy) / bin_width
            counts, _ = np.histogram(energy, bins=edges, weights=weights)
            esum_min = data["esum_min_keV"][0]
            if esum_min > 0:
                # Just above the generation limit the curve is shaped by the limit itself.
                valid_from = esum_min + 5 * resolution.sigma(esum_min)
                counts = np.where(edges[:-1] >= valid_from, counts, 0.0)
            if counts.any():
                axis.stairs(counts, edges, label=label)
        axis.axvspan(*window(resolution, width), alpha=0.15, color="grey")
        axis.set_yscale("log")
        axis.set_xlabel("measured energy (keV)")
        axis.set_ylabel("fraction of decays per keV")
        if axis.get_legend_handles_labels()[0]:
            axis.legend()
    figure.tight_layout()
    figure.savefig(output, dpi=150)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path, help="ROOT files from the simulator")
    parser.add_argument("--fwhm", type=float, default=2.5, help="FWHM at Q in keV")
    parser.add_argument("--a", type=float, default=1.0, help="constant term of FWHM^2 in keV^2")
    parser.add_argument("--window", type=float, default=1.0, help="window width in FWHM")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--plot", type=Path, default=Path("spectra.png"))
    args = parser.parse_args()

    resolution = Resolution(args.fwhm, args.a)
    low, high = window(resolution, args.window)
    print(f"FWHM at {Q_KEV:.0f} keV: {args.fwhm} keV, window {low:.2f} to {high:.2f} keV")

    samples = []
    for path in args.files:
        data = load(path)
        label = f"{data['mode'][0]} ({path.stem})"
        fraction, error, effective = fraction_in_window(data, resolution, args.window)
        if effective >= 20:
            print(f"{label}: fraction of all decays in window {fraction:.3g} +/- {error:.1g} "
                  f"({effective:.0f} effective events)")
        else:
            print(f"{label}: only {effective:.1f} effective events near the window, "
                  "not enough for a result (for 2nubb, use run_tail.mac)")
        samples.append((label, data))

    plot(samples, resolution, args.window, args.seed, args.plot)
    print(f"plot written to {args.plot}")


if __name__ == "__main__":
    main()
