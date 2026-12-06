"""
AC/DC power supply lab simulation (transformer -> diode bridge -> C1 -> regulator).

Matches the lab parts:
  Part C : multimeter readings at A-B, C-D, C-F, C-E, C-G  (printed table)
  Part D : oscilloscope traces at A-B, C-D, C-F            (figure 1)
  Part E : which diodes conduct in each half cycle          (figure 2)

NOTE: your handout doesn't give component values, so the numbers in the
PARAMETERS section are ASSUMPTIONS. Replace them with what you measure/read
from your board (transformer secondary, C1, load, pot position).
"""
import numpy as np
import matplotlib.pyplot as plt

# ---------------------------------------------------------------- PARAMETERS
F_LINE = 60.0          # Hz, US mains
V_SEC_RMS = 12.0       # V rms across the transformer secondary (A-B)  [assumed]
V_DIODE = 0.7          # V drop across each silicon diode
C1 = 1000e-6           # F, filter capacitor                           [assumed]
R_LOAD = 100.0         # ohm, load seen at the output (R3 + anything)   [assumed]
V_REF = 12.0           # V available to the pot P1 divider              [assumed]
WIPER = 0.6            # pot position, 0..1 (turn P1 to change it)
V_BE = 0.7             # base-emitter drop of Q1
RIPPLE_REJECTION = 50  # how much the regulator shrinks C1's ripple     [assumed]

# ---------------------------------------------------------------- time axis
N_PERIODS = 6
dt = 1 / (F_LINE * 2000)                      # 2000 samples per period
t = np.arange(0, N_PERIODS / F_LINE, dt)


# ------------------------------------------------------------ the circuit
def simulate():
    # A-B: sinusoid from the transformer secondary
    v_ab = np.sqrt(2) * V_SEC_RMS * np.sin(2 * np.pi * F_LINE * t)

    # Bridge: 2 diodes conduct at a time (see Part E), so we lose 2 diode drops.
    # The output can't go below 0, so we clip.
    v_rect = np.maximum(np.abs(v_ab) - 2 * V_DIODE, 0.0)

    # C1 across the bridge output (C-D). The diodes only conduct when the
    # rectified voltage is higher than the capacitor; otherwise C1 discharges
    # into the load.
    v_c1 = np.zeros_like(t)
    v = 0.0
    for i in range(len(t)):
        discharged = v - (v / R_LOAD) / C1 * dt      # dV = -I*dt/C
        v = max(v_rect[i], discharged)
        v_c1[i] = v

    # Regulator: Q1 is an emitter follower. Base voltage is set by the pot,
    # output follows one V_BE below it, as long as C1 has enough voltage.
    v_base = WIPER * V_REF                            # checkpoint G (no ripple)
    v_set = v_base - V_BE                             # wanted output
    v_f = np.minimum(v_set, v_c1 - 0.5)               # can't exceed the input
    ripple = v_c1 - v_c1.mean()
    v_f = v_f + ripple / RIPPLE_REJECTION             # a little ripple leaks through
    v_f = np.clip(v_f, 0, None)

    return v_ab, v_rect, v_c1, v_f, v_base


v_ab, v_rect, v_c1, v_f, v_base = simulate()

# ------------------------------------------------------------ Part C table
# Use the last few periods so C1 has settled.
settled = t > 2 / F_LINE
ac_rms = np.sqrt(np.mean(v_ab[settled] ** 2))      # meter on AC range = rms
dc = lambda x: np.mean(x[settled])                  # meter on DC range = average

print("Part C - multimeter readings")
print(f"{'Checkpoint':<11}{'Voltage':>10}   Alternating or Direct?")
print(f"{'A-B':<11}{ac_rms:>9.2f}V   Alternating (rms)")
print(f"{'C-D':<11}{dc(v_c1):>9.2f}V   Direct (with ripple)")
print(f"{'C-F':<11}{dc(v_f):>9.2f}V   Direct")
print(f"{'C-E':<11}{dc(v_c1):>9.2f}V   Direct   (assumed ~ C1 voltage)")
print(f"{'C-G':<11}{v_base:>9.2f}V   Direct   (assumed = pot wiper voltage)")
print(f"\nC-D ripple (peak-to-peak): {np.ptp(v_c1[settled]):.2f} V")
print(f"C-F ripple (peak-to-peak): {np.ptp(v_f[settled]) * 1000:.0f} mV")

# ------------------------------------------------------------ Part D scope
fig1, axes = plt.subplots(3, 1, sharex=True, figsize=(8, 8))
t_ms = t * 1e3
for ax, y, name in zip(axes, [v_ab, v_c1, v_f], ["A-B", "C-D", "C-F"]):
    ax.plot(t_ms, y)
    ax.set_ylabel("V")
    ax.set_title(f"Checkpoint {name}")
    ax.grid(True, alpha=0.3)
axes[-1].set_xlabel("time (ms)")
period_ms = 1000 / F_LINE
axes[0].annotate("", xy=(period_ms, 0), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="<->", color="gray"))
axes[0].text(period_ms / 2, 1, f"T = {period_ms:.1f} ms", ha="center")
fig1.tight_layout()
fig1.savefig("ps_scope_traces.png", dpi=150)

# ------------------------------------------------------------ Part E bridge
# With + at D and - at C:
#   A higher than B  -> current A -> D2 -> D -> load -> C -> D3 -> B
#   B higher than A  -> current B -> D4 -> D -> load -> C -> D1 -> A
mask = t < 2 / F_LINE                                   # two periods
fig2, ax = plt.subplots(figsize=(9, 4))
ax.plot(t_ms[mask], v_ab[mask], "k", label="A-B")
pos = (v_ab > 0) & mask
neg = (v_ab < 0) & mask
ax.fill_between(t_ms, 0, v_ab, where=pos, color="tab:blue", alpha=0.3,
                label="A>B: D2 + D3 conduct")
ax.fill_between(t_ms, 0, v_ab, where=neg, color="tab:red", alpha=0.3,
                label="B>A: D4 + D1 conduct")
ax.set_xlim(0, 2 * period_ms)
ax.set_xlabel("time (ms)")
ax.set_ylabel("V(A-B)")
ax.set_title("Which diode pair conducts (check against your own bridge drawing)")
ax.legend(loc="lower right")
ax.grid(True, alpha=0.3)
fig2.tight_layout()
fig2.savefig("ps_bridge_paths.png", dpi=150)

plt.show()
