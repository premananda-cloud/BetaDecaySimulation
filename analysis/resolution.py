"""Energy resolution and region of interest for Ge-76."""
import math

import numpy as np
import uproot

Q_KEV = 2039.0
FWHM_PER_SIGMA = 2.0 * math.sqrt(2.0 * math.log(2.0))


class Resolution:
    """FWHM(E) = sqrt(a + b*E), with b fixed by the FWHM wanted at Q."""

    def __init__(self, fwhm_at_q=2.5, a=1.0):
        if not 0.0 <= a <= fwhm_at_q**2 or fwhm_at_q <= 0.0:
            raise ValueError("need fwhm > 0 and 0 <= a <= fwhm^2")
        self.fwhm_at_q = fwhm_at_q
        self.a = a
        self.b = (fwhm_at_q**2 - a) / Q_KEV

    def sigma(self, energy):
        return np.sqrt(self.a + self.b * np.asarray(energy)) / FWHM_PER_SIGMA

    def smear(self, energy, seed=1):
        """One random measured energy per event. No deposit stays zero."""
        energy = np.asarray(energy, dtype=float)
        noise = np.random.default_rng(seed).standard_normal(energy.shape)
        return np.where(energy > 0, energy + noise * self.sigma(energy), 0.0)


def window(resolution, width_in_fwhm=1.0):
    half = 0.5 * width_in_fwhm * resolution.fwhm_at_q
    return Q_KEV - half, Q_KEV + half


def probability_in_window(energy, resolution, width_in_fwhm=1.0):
    """Chance that each deposit is measured inside the window (no random noise)."""
    low, high = window(resolution, width_in_fwhm)
    energy = np.asarray(energy, dtype=float)
    result = np.zeros(energy.shape)
    hit = energy > 0
    scale = resolution.sigma(energy[hit]) * math.sqrt(2.0)
    # math.erf is scalar. erfc differences keep precision far out in the tail.
    erfc = np.vectorize(math.erfc, otypes=[float])
    if hit.any():
        result[hit] = 0.5 * (erfc((low - energy[hit]) / scale) - erfc((high - energy[hit]) / scale))
    return result


def load(path, columns=None):
    with uproot.open(path) as file:
        return file["events"].arrays(columns, library="np")


def spectrum(data, resolution, edges, seed=1):
    """Fraction of ALL decays per keV in each bin, from one smearing of each event.

    For a restricted (tail) sample, bins shaped by the generation limit are set to zero.
    """
    energy = resolution.smear(data["edep_keV"], seed)
    widths = np.diff(edges)
    weights = 1.0 / data["to_all_events"] / len(energy)
    values = np.histogram(energy, bins=edges, weights=weights)[0] / widths
    esum_min = data["esum_min_keV"][0]
    if esum_min > 0:
        valid_from = esum_min + 5 * resolution.sigma(esum_min)
        values = np.where(edges[:-1] >= valid_from, values, 0.0)
    return values


def fraction_in_window(data, resolution, width_in_fwhm=1.0):
    """Fraction of ALL decays of this mode in the window.

    Returns (fraction, statistical error, effective events). The last number says how many
    events really carry the estimate; below about 20, neither value can be trusted.
    """
    low, _ = window(resolution, width_in_fwhm)
    esum_min = data["esum_min_keV"][0]
    # A restricted sample must start well below the window.
    if esum_min > 0 and esum_min > low - 6 * resolution.sigma(low):
        raise ValueError(f"esumMin {esum_min} keV is too close to the window")
    weighted = probability_in_window(data["edep_keV"], resolution, width_in_fwhm)
    weighted = weighted / data["to_all_events"]
    n = len(weighted)
    squares = np.sum(weighted**2)
    effective = weighted.sum() ** 2 / squares if squares > 0 else 0.0
    return weighted.mean(), weighted.std() / math.sqrt(n), effective
