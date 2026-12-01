import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit


# --- Setup (units: mm everywhere, so wavelengths in mm: 632.4 nm = 632.4e-6 mm) ---
x = np.linspace(-40, 40, 4000)               # screen position in mm

NM = 1e-6                                    # 1 nm in mm

CURVE_COLOR = "#1f77b4"

def intensity(x, wavelength, a, d, N, b=0.0, L=1050.0):
    """Return I/I0 for an N-slit Fraunhofer pattern.

    Your job: build this from the formula above.
      1. envelope = (single-slit term)**2   -> uses a
      2. if N == 1: return envelope
      3. otherwise compute the interference term -> uses d and N
         (watch out for the 0/0 points described above)
      4. return envelope * interference**2
    """
    u = (x - b) / ( wavelength * L)
    
    envelope = np.sinc(a * u) ** 2
    
    if N == 1 :
        return envelope

    interference = np.sinc(N*d*u) / np.sinc(d*u)

    I = envelope * interference ** 2
    return I



HENE = 632.8e-6                     # mm
x_fake = np.linspace(-40, 40, 2000)

true_L, true_b, true_base, true_A = 1050.0, 0.7, 0.05, 0.9    # change these if you like
y_clean = true_base + true_A * intensity(x_fake, HENE, 0.040, 0.25, 2, b=true_b, L=true_L)

def model(x, L, b, base, A):
    return base + A * intensity(x, HENE, a=0.04, d=0.25, N=2, b=b, L=L)

pulls = []
for seed in range(200):
    rng = np.random.default_rng()
    y_fake = y_clean + rng.normal(0, 0.01, size=x_fake.size)                # a bit of noise
    p0=[true_L, x_fake[np.argmax(y_fake)], np.min(y_fake), np.max(y_fake) - np.min(y_fake)]
    # start making everything fit
    popt, pcov = curve_fit(model, x_fake, y_fake, p0=p0)
    perr = np.sqrt(np.diag(pcov))       #uncertainty (1 standard error) on each parameter
    pulls.append((popt[0] - true_L) / perr[0])


def model(x, L, b, base, A):
    print(f"L = {L}")
    return base + A * intensity(x, HENE, a=-1.04, d=0.25, N=2, b=b, L=L)

print(f"popt = {popt}")
print(f"perr = {perr}")
print(f"mean pulls = {np.mean(pulls)}, std = {np.std(pulls)}")

# --- Panel definitions: each curve is a dict of parameters + a label ---
panels = {
    "(a) Double Slits: Multi-wavelength scans": [  #  done 
        dict(wavelength=685 * NM, a=0.040, d=0.25, N=2, label="685 nm, a=0.040, d=0.25, N=2"),
        dict(wavelength=520 * NM, a=0.040, d=0.25, N=2, label="520 nm, a=0.040, d=0.25, N=2"),
        dict(wavelength=445 * NM, a=0.040, d=0.25, N=2, label="445 nm, a=0.040, d=0.25, N=2"),
        dict(wavelength=685 * NM, a=0.080, d=0.5, N=2, label="685 nm, a=0.080, d=0.5, N=2"),
        dict(wavelength=520 * NM, a=0.080, d=0.5, N=2, label="520 nm, a=0.080, d=0.5, N=2"),
        dict(wavelength=445 * NM, a=0.080, d=0.5, N=2, label="445 nm, a=0.080, d=0.5, N=2"),
    ],

    "(b) Single Slit: Multi-wavelength scans": [  #  done 
        dict(wavelength=685 * NM, a=0.020, d=0, N=1, label="685 nm, N=1"),
        dict(wavelength=520 * NM, a=0.020, d=0, N=1, label="520 nm, N=1"),
        dict(wavelength=445 * NM, a=0.020, d=0., N=1, label="445 nm, N=1"),
        dict(wavelength=685 * NM, a=0.160, d=0, N=1, label="685 nm, N=1"),
        dict(wavelength=520 * NM, a=0.160, d=0, N=1, label="520 nm, N=1"),
        dict(wavelength=445 * NM, a=0.160, d=0, N=1, label="445 nm, N=1"),
    ],

    "(c) Number of slits\n(520nm, a=0.04, d=0.125)": [  #  done
        dict(wavelength=520 * NM, a=0.040, d=0.125, N=n, label=f"N = {n}")
        for n in (5, 4, 3, 2)
    ],

    # "(c) Slit width": [
    #     dict(wavelength=632.8 * NM, a=a, d=0.125, N=1, label=f"a = {a:.3f} mm")
    #     for a in (0.020, 0.040, 0.080, 0.160)
    # ],
    # "(d) Slit width and spacing": [
    #     dict(wavelength=632.8 * NM, a=a, d=d, N=2, label=f"a = {a:.3f} mm, d = {d:.2f} mm")
    #     for a, d in ((0.040, 0.25), (0.080, 0.25), (0.040, 0.50), (0.080, 0.50))
    # ],
}

# --- Plotting: one subplot per panel, curves stacked with a vertical offset ---
fig, axes = plt.subplots(1, 3, figsize=(14, 9))

for ax, (title, curves) in zip(axes.flat, panels.items()):
    n = len(curves)
    for i, c in enumerate(curves):                       # no reversed()
        offset = n - 1 - i                               # i = 0 gets the highest offset, so it's on top
        params = {k: v for k, v in c.items() if k not in ("label", "color")}
        y = intensity(x, **params)
        ax.plot(x, y + offset, color=CURVE_COLOR, linewidth=2)
        ax.text(-39, offset + 0.6, c["label"], fontsize=9, va="center")
    ax.set_title(title, fontweight="bold")
    ax.set_xlabel("Position (mm)")
    ax.set_ylabel("Intensity (I/I0, with offset)")
    ax.grid(alpha=0.35)

fig.tight_layout()
plt.savefig("fraunhofer.png", dpi=300)
plt.show()