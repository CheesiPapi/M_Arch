"""
RC low-pass / high-pass filter lab simulation.

Follows the lab procedure:
  1. corner frequency      -> fc = 1 / (2*pi*R*C)
  2-3. theory Bode plots   -> magnitude and phase from H(s)
  4-9. "measurements"      -> fake scope readings (Vin, Vout, delta-t) with noise
  10-11. same for high-pass

Sign convention from the lab: delta_t > 0 if Vout is EARLIER than Vin (Vout leads).
delta_phi = 2*pi*f*delta_t = phi_out - phi_in
"""
import numpy as np
import matplotlib.pyplot as plt

# ---------------------------------------------------------------- parameters
R = 10e3          # ohms   (change to match your variable resistor setting)
C = 10e-9         # farads (change to match your capacitor)
V_IN = 5.0        # volts, amplitude of function generator output

RC = R * C
w_c = 1 / RC                 # corner frequency, rad/s
f_c = w_c / (2 * np.pi)      # corner frequency, Hz
print(f"Corner frequency: {w_c:.1f} rad/s = {f_c:.1f} Hz")


# ---------------------------------------------------------- transfer functions
# s = j*omega for sinusoidal steady state, so H(s) becomes a complex number.
# |H| is Vout/Vin and angle(H) is the phase shift phi_out - phi_in.
def H_lowpass(f):
    s = 1j * 2 * np.pi * f
    return 1 / (1 + RC * s)


def H_highpass(f):
    s = 1j * 2 * np.pi * f
    return RC * s / (1 + RC * s)


# ------------------------------------------------------- fake "lab measurements"
def simulate_measurements(H, freqs, rng, amp_err=0.02, time_err=0.02):
    """
    Pretend to read the oscilloscope.
    amp_err  : fractional error on the amplitude readings (2% = 0.02)
    time_err : error on delta_t as a fraction of one period
    Returns Vin, Vout, delta_t, delta_phi (radians).
    """
    h = H(freqs)

    v_in = V_IN * (1 + rng.normal(0, amp_err, freqs.size))
    v_out = V_IN * np.abs(h) * (1 + rng.normal(0, amp_err, freqs.size))

    # True time shift: delta_phi = 2*pi*f*delta_t  ->  delta_t = delta_phi / (2*pi*f)
    dt_true = np.angle(h) / (2 * np.pi * freqs)
    period = 1 / freqs
    dt_meas = dt_true + rng.normal(0, time_err, freqs.size) * period

    dphi_meas = 2 * np.pi * freqs * dt_meas
    return v_in, v_out, dt_meas, dphi_meas


# ------------------------------------------------------------------- plotting
def bode_figure(name, H, rng):
    # at least two decades below and above the corner frequency
    f_meas = np.logspace(np.log10(f_c) - 2, np.log10(f_c) + 2, 25)
    f_theory = np.logspace(np.log10(f_c) - 2.5, np.log10(f_c) + 2.5, 500)

    v_in, v_out, dt, dphi = simulate_measurements(H, f_meas, rng)

    # print a table like you'd record in your lab notebook
    print(f"\n{name}")
    print(f"{'f (Hz)':>10} {'Vin (V)':>9} {'Vout (V)':>9} {'dt (us)':>10} {'dphi (deg)':>11}")
    for row in zip(f_meas, v_in, v_out, dt * 1e6, np.degrees(dphi)):
        print(f"{row[0]:10.1f} {row[1]:9.3f} {row[2]:9.3f} {row[3]:10.2f} {row[4]:11.1f}")

    fig, (ax_mag, ax_ph) = plt.subplots(2, 1, sharex=True, figsize=(7, 7))
    fig.suptitle(f"{name}  (R={R:.0f} ohm, C={C*1e9:.0f} nF, fc={f_c:.0f} Hz)")

    # magnitude: Vout/Vin vs frequency (log-log)
    ax_mag.loglog(f_theory, np.abs(H(f_theory)), label="theory")
    ax_mag.loglog(f_meas, v_out / v_in, "o", label="data point")
    ax_mag.axvline(f_c, color="gray", ls="--", lw=0.8)
    ax_mag.axhline(1 / np.sqrt(2), color="gray", ls=":", lw=0.8)  # -3 dB point
    ax_mag.set_ylabel("Vout / Vin")
    ax_mag.legend()
    ax_mag.grid(True, which="both", alpha=0.3)

    # phase: delta_phi vs frequency (semilog x), in degrees
    ax_ph.semilogx(f_theory, np.degrees(np.angle(H(f_theory))), label="theory")
    ax_ph.semilogx(f_meas, np.degrees(dphi), "o", label="data point")
    ax_ph.axvline(f_c, color="gray", ls="--", lw=0.8)
    ax_ph.set_xlabel("Frequency (Hz)")
    ax_ph.set_ylabel("Phase shift (degrees)")
    ax_ph.legend()
    ax_ph.grid(True, which="both", alpha=0.3)

    fig.tight_layout()
    return fig


def scope_view(name, H, f, ax):
    """Time-domain picture of what the oscilloscope would show at frequency f."""
    t = np.linspace(0, 3 / f, 1000)
    h = H(f)
    v_in = V_IN * np.sin(2 * np.pi * f * t)
    v_out = V_IN * np.abs(h) * np.sin(2 * np.pi * f * t + np.angle(h))
    ax.plot(t * 1e3, v_in, label="Vin (CH1)")
    ax.plot(t * 1e3, v_out, label="Vout (CH2)")
    ax.set_title(f"{name} at f = {f:.0f} Hz")
    ax.set_xlabel("time (ms)")
    ax.set_ylabel("voltage (V)")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right")


if __name__ == "__main__":
    rng = np.random.default_rng(42)   # fixed seed so results are repeatable

    fig_lp = bode_figure("Low-pass filter", H_lowpass, rng)
    fig_hp = bode_figure("High-pass filter", H_highpass, rng)

    # oscilloscope-style traces at three frequencies for each filter
    fig_s, axes = plt.subplots(2, 3, figsize=(13, 6))
    for col, f in enumerate([f_c / 10, f_c, f_c * 10]):
        scope_view("Low-pass", H_lowpass, f, axes[0, col])
        scope_view("High-pass", H_highpass, f, axes[1, col])
    fig_s.tight_layout()

    fig_lp.savefig("rc_lowpass_bode.png", dpi=150)
    fig_hp.savefig("rc_highpass_bode.png", dpi=150)
    fig_s.savefig("rc_scope_traces.png", dpi=150)
    plt.show()
