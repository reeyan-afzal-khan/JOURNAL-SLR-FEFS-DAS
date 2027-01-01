"""Twelve starting features for one window of DAS data, in hertz, seconds and meters.

    from lean_features import lean_features
    values = lean_features(window, rate=1000, spacing=5.0, band=(5, 80))

window    samples in rows, channels in columns, in any unit (strain, strain rate or phase)
rate      samples per second
spacing   distance between channels in meters
band      lowest and highest frequency of the source in hertz. The sheet "10 Source Bands" of the
          workbook has examples.

The function needs NumPy only and one pair of Fourier transforms per channel, plus one per pair of
neighbors. It returns a dictionary in the order of NAMES.

Run the file for a demonstration on simulated signals:

    python scripts/lean_features.py

The signals in it are simulated. They show what the numbers mean and that the units do their job.
They say nothing about accuracy on real recordings.
"""
import numpy as np

NAMES = ("band_energy_db", "band_share", "low_share", "mid_share", "high_share", "centroid_hz",
         "crest_factor", "duration_s", "footprint_m", "coherence", "moveout_s_per_m", "coincidence")


def lean_features(window, rate, spacing, band, wide=(1, 100), reach=10.0, slowest=5.0):
    """wide: the fixed band in hertz that the source band is compared with. Keep it the same for every
    unit, because the total power of a recording depends on its sampling rate. reach: distance in
    meters over which channels are compared. slowest: lowest speed in m/s that is looked for when two
    channels are aligned."""
    x = np.asarray(window, float)
    if x.ndim == 1:
        x = x[:, None]
    samples, channels = x.shape
    low, high = band
    if not 0 < low < high <= rate / 2:
        raise ValueError(f"The band {band} must lie between 0 and half the sampling rate ({rate / 2} Hz).")
    x = x - x.mean(axis=0)

    # one spectrum serves all spectral values, the filter and the envelope
    spectrum = np.fft.fft(x, axis=0)
    freq = np.fft.fftfreq(samples, 1 / rate)
    inside = (freq >= low) & (freq <= high)
    power = 2 * np.abs(spectrum[inside]) ** 2 / samples ** 2      # adds up to the mean square
    around = (freq >= min(low, wide[0])) & (freq <= max(high, wide[1]))
    total = 2 * (np.abs(spectrum[around]) ** 2).sum(axis=0) / samples ** 2
    f = freq[inside]
    analytic = np.zeros_like(spectrum)
    analytic[inside] = 2 * spectrum[inside]
    wave = np.fft.ifft(analytic, axis=0)
    signal, envelope = wave.real, np.abs(wave)

    # channels that respond: at least half of the largest amplitude in the band
    energy = power.sum(axis=0)
    eps = np.finfo(float).tiny
    on = energy >= energy.max() / 4
    top = int(energy.argmax())
    mean_power = power[:, on].mean(axis=1)
    in_band = mean_power.sum() + eps
    edges = np.linspace(low, high, 4)
    third = np.clip(np.searchsorted(edges, f, side="right") - 1, 0, 2)
    share = [mean_power[third == k].sum() / in_band for k in range(3)]

    # the envelope is smoothed over four times its own resolution before times are read from it
    width = max(1, int(round(4 * rate / (high - low))))
    steps = np.cumsum(np.pad(envelope, ((width // 2 + 1, (width - 1) // 2), (0, 0))), axis=0)
    smooth = (steps[width:] - steps[:-width]) / width
    active = smooth >= smooth.max(axis=0) / 2
    time = np.arange(samples) / rate
    place = np.arange(channels) * spacing

    # arrival time of each channel, then its slope along the cable
    weight = np.where(active, smooth ** 2, 0)
    arrival = (weight * time[:, None]).sum(axis=0) / (weight.sum(axis=0) + eps)
    moveout = 0.0
    if on.sum() > 2:
        w = energy[on] / energy[on].sum()
        px, pt = place[on], arrival[on]
        dx, dt = px - (w * px).sum(), pt - (w * pt).sum()
        moveout = float((w * dx * dt).sum() / (w * dx * dx).sum())

    # largest correlation between channels a fixed distance apart
    step = max(1, int(round(reach / spacing)))
    coherence = 0.0
    if channels > step:
        i = np.arange(channels - step)
        pair = i[on[i] | on[i + step]]
        cross = np.fft.ifft(analytic[:, pair] * np.conj(analytic[:, pair + step]), axis=0).real
        norm = np.sqrt((np.abs(analytic[:, pair]) ** 2).sum(axis=0) * (np.abs(analytic[:, pair + step]) ** 2).sum(axis=0)) / samples
        lag = np.abs(np.fft.fftfreq(samples, 1 / samples)) / rate <= step * spacing / slowest
        coherence = float((cross[lag].max(axis=0) / (norm + eps)).mean())

    together = active[:, on]
    busy = together.any(axis=1)
    values = (
        10 * np.log10(in_band),
        float(mean_power.sum() / (total[on].mean() + eps)),
        *map(float, share),
        float((f * mean_power).sum() / in_band),
        float(np.abs(signal[:, top]).max() / (np.sqrt((signal[:, top] ** 2).mean()) + eps)),
        float(active[:, top].sum() / rate),
        float(on.sum() * spacing),
        coherence,
        moveout,
        float(together[busy].mean()) if busy.any() else 0.0,
    )
    return dict(zip(NAMES, map(float, values)))


# ---------------------------------------------------------------- simulated signals
def simulate(kind, rng, rate=1000, spacing=2.5, channels=48, seconds=4.0, v=None):
    """A crude picture of a source near a buried cable: digging, vehicle, machine or noise."""
    t = np.arange(int(rate * seconds)) / rate
    x = np.arange(channels) * spacing
    speed, damp = rng.uniform(200, 400), rng.uniform(15, 40)
    middle, offset = rng.uniform(.3, .7) * x[-1], rng.uniform(2, 12)
    out = np.zeros((t.size, x.size))
    if kind in ("digging", "machine"):
        r = np.hypot(x - middle, offset)
        gain = np.exp(-r / damp) / np.sqrt(r)
        delay = r / speed
    if kind == "digging":
        for start in np.arange(rng.uniform(.2, .6), seconds - .4, rng.uniform(.5, .9)):
            f0, size = rng.uniform(15, 40), rng.uniform(.6, 1)
            u = np.pi * f0 * (t[:, None] - start - delay)
            out += size * gain * (1 - 2 * u ** 2) * np.exp(-u ** 2)
    elif kind == "machine":
        f0 = rng.uniform(10, 24)
        for k in range(1, 4):
            out += gain / k * np.sin(2 * np.pi * k * f0 * (t[:, None] - delay) + rng.uniform(0, 6.3))
    elif kind == "vehicle":
        v = v or rng.uniform(8, 25) * rng.choice([-1, 1])       # m/s, positive toward higher channels
        rough = np.fft.rfft(rng.standard_normal(t.size))
        f = np.fft.rfftfreq(t.size, 1 / rate)
        rough = np.fft.irfft(rough * np.exp(-((f - 15) / 8) ** 2), t.size)
        r = np.hypot(x - middle - v * (t[:, None] - seconds / 2), 4)
        out = np.exp(-r / 8) / np.sqrt(r) * rough[:, None] / rough.std()
    noise = rng.standard_normal(out.shape)
    if kind == "noise":
        return noise
    return out / np.abs(out).max() * 10 ** (rng.uniform(5, 20) / 20) * 2 + noise


def other_unit(window, rate, slower=4, wider=2):
    """The same ground motion as a unit with a lower pulse rate and wider channels would store it."""
    spectrum = np.fft.rfft(window, axis=0)
    f = np.fft.rfftfreq(window.shape[0], 1 / rate)
    spectrum[f > .45 * rate / slower] = 0
    return np.fft.irfft(spectrum, window.shape[0], axis=0)[::slower, ::wider]


def check(each=50, seed=7, band=(5, 80), fixed=True):
    """How far do the twelve values move when the same signal is stored at another setting?

    The change of a value is given relative to its spread, the range that holds the middle 80% of
    all signals. With fixed=False the band share is taken over the whole recorded spectrum, which
    shows why the wider band has to be fixed in hertz.
    """
    rng = np.random.default_rng(seed)
    fine, coarse, kinds = [], [], []
    for kind in ("digging", "vehicle", "machine", "noise"):
        for _ in range(each):
            w = simulate(kind, rng)
            around = [(1, 100)] * 2 if fixed else [(0, 500), (0, 125)]
            fine.append(list(lean_features(w, 1000, 2.5, band, around[0]).values()))
            coarse.append(list(lean_features(other_unit(w, 1000), 250, 5.0, band, around[1]).values()))
            kinds.append(kind)
    fine, coarse, kinds = np.array(fine), np.array(coarse), np.array(kinds)
    spread = np.quantile(fine, .9, axis=0) - np.quantile(fine, .1, axis=0)
    change = np.median(np.abs(fine - coarse), axis=0) / spread
    return fine, coarse, kinds, dict(zip(NAMES, change))


if __name__ == "__main__":
    from time import perf_counter
    fine, coarse, kinds, change = check()
    print("Median of each feature for 50 simulated signals of each kind, and its change relative to the spread")
    print("when the sampling rate falls from 1,000 to 250 Hz and the channel spacing grows from 2.5 to 5 m\n")
    groups = list(dict.fromkeys(kinds))
    print(f"{'':18s}" + "".join(f"{g:>10s}" for g in groups) + f"{'change':>10s}")
    for i, name in enumerate(NAMES):
        print(f"{name:18s}" + "".join(f"{np.median(fine[kinds == g, i]):10.3g}" for g in groups) + f"{change[name]:10.1%}")
    w = simulate("digging", np.random.default_rng(1), channels=16)
    runs = []
    for _ in range(200):
        t0 = perf_counter()
        lean_features(w, 1000, 2.5, (5, 80))
        runs.append(perf_counter() - t0)
    print(f"\nOne window of 4 s and 16 channels at 1,000 Hz takes {1000 * np.median(runs):.1f} ms on this computer.")
