#!/usr/bin/env python3
"""F6 (Box A): orbits of a constant-shifted Yang-Chen flow started on the
unstable eigenvector of the saddle E0.

System:  x' = a (y - x),  y' = c x - x z,  z' = x y - b z - d
Parameters (a, b, c, d) = (35, 3, 35, 10).

What this script does (deterministic, no randomness):
  1. equilibria, Jacobian eigenvalues, unit real unstable eigenvector v of E0;
  2. fixed-step RK4 orbits from E0 + s r v  (s = +1, -1; r = 1e-6, 1e-4, 1e-8);
     per run: first exit time |u - E0| > 1, x-range and number of x sign
     changes over t in [50, 150];
  3. largest Lyapunov exponent (Benettin two-trajectory method) from the
     s=+1, r=1e-6 start and from (1, 1, 1);
  4. vector PDF figure  figures/pdf/F6_boxA_orbits.pdf;
  5. JSON record        figures/code/F6_boxA_orbits_results.json.

Only numpy and matplotlib are used; the integrator is a hand-written RK4 in
pure Python floats (faster than numpy for 3-vectors).
Run from anywhere:  python3 figures/code/F6_boxA_orbits.py
"""
import json
import math
import os
import time

import numpy as np
import matplotlib

matplotlib.use("pdf")
import matplotlib.pyplot as plt  # noqa: E402

# ------------------------------------------------------------------ settings
A, B, C, D = 35.0, 3.0, 35.0, 10.0
H = 0.0025            # RK4 step
T_ORBIT = 150.0       # orbit length
R_FIG = 1e-6          # displacement used in the figure
R_ALL = [1e-6, 1e-4, 1e-8]
WIN = (50.0, 150.0)   # window for x-range and sign changes
EXIT_RADIUS = 1.0
# Lyapunov (Benettin)
LY_D0, LY_TREN, LY_T, LY_TDISC = 1e-8, 1.0, 300.0, 50.0
LY_IC_PUBLISHED = (1.0, 1.0, 1.0)

HERE = os.path.dirname(os.path.abspath(__file__))
PAPER = os.path.abspath(os.path.join(HERE, "..", ".."))
PDF_PATH = os.path.join(PAPER, "figures", "pdf", "F6_boxA_orbits.pdf")
JSON_PATH = os.path.join(HERE, "F6_boxA_orbits_results.json")


# ------------------------------------------------------------------ dynamics
def f(x, y, z):
    """Vector field, pure floats."""
    return A * (y - x), C * x - x * z, x * y - B * z - D


def rk4_step(x, y, z, h=H):
    """One classical RK4 step in pure Python floats."""
    k1x, k1y, k1z = f(x, y, z)
    h2 = 0.5 * h
    k2x, k2y, k2z = f(x + h2 * k1x, y + h2 * k1y, z + h2 * k1z)
    k3x, k3y, k3z = f(x + h2 * k2x, y + h2 * k2y, z + h2 * k2z)
    k4x, k4y, k4z = f(x + h * k3x, y + h * k3y, z + h * k3z)
    h6 = h / 6.0
    return (x + h6 * (k1x + 2 * k2x + 2 * k3x + k4x),
            y + h6 * (k1y + 2 * k2y + 2 * k3y + k4y),
            z + h6 * (k1z + 2 * k2z + 2 * k3z + k4z))


def jacobian(u):
    x, y, z = u
    return np.array([[-A, A, 0.0],
                     [C - z, 0.0, -x],
                     [y, x, -B]])


def equilibria():
    q = math.sqrt(B * C + D)
    return {"E0": np.array([0.0, 0.0, -D / B]),
            "E1": np.array([q, q, C]),
            "E2": np.array([-q, -q, C])}


def unstable_vector(E0):
    """Unit real eigenvector of the single positive eigenvalue at E0."""
    w, V = np.linalg.eig(jacobian(E0))
    pos = [i for i in range(3) if w[i].real > 0]
    assert len(pos) == 1 and abs(w[pos[0]].imag) < 1e-12
    v = np.real(V[:, pos[0]])
    v = v / np.linalg.norm(v)
    if v[0] < 0:          # fix sign convention: +v has positive x component
        v = -v
    return v, float(w[pos[0]].real)


# ------------------------------------------------------------------ orbits
def integrate(u0, T=T_ORBIT, h=H):
    """RK4 orbit; returns t (n+1,) and U (n+1, 3)."""
    n = int(round(T / h))
    U = np.empty((n + 1, 3))
    x, y, z = map(float, u0)
    U[0] = (x, y, z)
    for i in range(1, n + 1):
        x, y, z = rk4_step(x, y, z, h)
        U[i] = (x, y, z)
    return np.arange(n + 1) * h, U


def orbit_record(t, U, E0):
    dist = np.linalg.norm(U - E0, axis=1)
    out = np.nonzero(dist > EXIT_RADIUS)[0]
    t_exit = float(t[out[0]]) if out.size else None
    m = (t >= WIN[0] - 1e-12) & (t <= WIN[1] + 1e-12)
    xw = U[m, 0]
    sgn = np.sign(xw)
    sgn = sgn[sgn != 0]
    n_sign = int(np.count_nonzero(sgn[1:] != sgn[:-1]))
    return {"t_exit_dist_gt_1": t_exit,
            "x_min_50_150": float(xw.min()),
            "x_max_50_150": float(xw.max()),
            "x_sign_changes_50_150": n_sign,
            "u_final": [float(c) for c in U[-1]]}


# ------------------------------------------------------------------ Lyapunov
def lyapunov_benettin(u0, d0=LY_D0, t_ren=LY_TREN, T=LY_T, t_disc=LY_TDISC,
                      h=H):
    """Largest Lyapunov exponent, two-trajectory Benettin method.
    The reference and the perturbed orbit are both integrated with RK4; every
    t_ren the separation is measured and rescaled to d0 along its current
    direction. Log-growth is summed only after t_disc."""
    x, y, z = map(float, u0)
    e = 1.0 / math.sqrt(3.0)              # fixed initial separation direction
    px, py, pz = x + d0 * e, y + d0 * e, z + d0 * e
    n_ren = int(round(t_ren / h))
    n_blocks = int(round(T / t_ren))
    n_disc = int(round(t_disc / t_ren))
    s = 0.0
    for k in range(n_blocks):
        for _ in range(n_ren):
            x, y, z = rk4_step(x, y, z, h)
            px, py, pz = rk4_step(px, py, pz, h)
        dx, dy, dz = px - x, py - y, pz - z
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)
        if k >= n_disc:
            s += math.log(dist / d0)
        sc = d0 / dist
        px, py, pz = x + sc * dx, y + sc * dy, z + sc * dz
    return s / ((n_blocks - n_disc) * t_ren)


# ------------------------------------------------------------------ figure
OKABE = {"plus": "#0072B2", "minus": "#D55E00", "saddle": "#E69F00",
         "stable": "#009E73"}


def make_figure(eq, runs_fig):
    plt.rcParams.update({"font.family": "serif", "font.size": 8,
                         "axes.linewidth": 0.6, "lines.linewidth": 0.5,
                         "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                         "pdf.fonttype": 42})
    fig, (axa, axb) = plt.subplots(1, 2, figsize=(6.3, 2.7),
                                   gridspec_kw={"width_ratios": [1.0, 1.25]})
    styles = [(+1, OKABE["plus"], r"$+v$"), (-1, OKABE["minus"], r"$-v$")]
    t0 = 20.0
    for s, col, lab in styles:
        t, U = runs_fig[s]
        early = t <= t0
        late = t >= t0
        axa.plot(U[early, 0], U[early, 2], color=col, lw=0.4, alpha=0.35)
        axa.plot(U[late, 0], U[late, 2], color=col, lw=0.35, alpha=0.9,
                 label=lab)
        axb.plot(t, U[:, 0], color=col, lw=0.4, alpha=0.9, label=lab)
    # equilibria
    E0, E1, E2 = eq["E0"], eq["E1"], eq["E2"]
    axa.plot(E0[0], E0[2], marker="D", ms=5, mfc=OKABE["saddle"], mec="k",
             mew=0.6, ls="none", zorder=5)
    for E in (E1, E2):
        axa.plot(E[0], E[2], marker="o", ms=5, mfc=OKABE["stable"], mec="k",
                 mew=0.6, ls="none", zorder=5)
    axa.annotate(r"$E_0$", (E0[0], E0[2]), xytext=(6, 1),
                 textcoords="offset points")
    axa.annotate(r"$E_1$", (E1[0], E1[2]), xytext=(5, 3),
                 textcoords="offset points")
    axa.annotate(r"$E_2$", (E2[0], E2[2]), xytext=(-13, 3),
                 textcoords="offset points")
    axa.set_xlabel(r"$x$")
    axa.set_ylabel(r"$z$")
    # legend above the axes so it does not cover the orbit
    axa.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2,
               frameon=False, fontsize=7, handlelength=1.5,
               columnspacing=1.0, borderaxespad=0.2,
               title=r"start $E_0 \pm r\,v$, $r=10^{-6}$",
               title_fontsize=7)
    axb.set_xlabel(r"$t$")
    axb.set_ylabel(r"$x(t)$")
    axb.set_xlim(0, T_ORBIT)
    for ax, letter in ((axa, "(a)"), (axb, "(b)")):
        ax.text(-0.22, 1.0, letter, transform=ax.transAxes, fontsize=8,
                va="bottom", ha="left")
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    # leave room at the top for the legend placed above panel (a)
    fig.tight_layout(pad=0.4, w_pad=1.5, rect=(0, 0, 1, 0.92))
    fig.savefig(PDF_PATH)
    plt.close(fig)


# ------------------------------------------------------------------ main
def main():
    t_start = time.perf_counter()
    eq = equilibria()
    eig = {}
    for name, E in eq.items():
        w = np.linalg.eigvals(jacobian(E))
        w = w[np.argsort(-w.real)]
        eig[name] = w
        print(f"{name} = {np.round(E, 6).tolist()}  eigenvalues: "
              + ", ".join(f"{z.real:+.6f}{z.imag:+.6f}j" for z in w))
    v, lam_u = unstable_vector(eq["E0"])
    print(f"unstable eigenvalue of E0 = {lam_u:.6f}, v = {v.tolist()}")

    # orbits
    runs, runs_fig = [], {}
    for r in R_ALL:
        for s in (+1, -1):
            t, U = integrate(eq["E0"] + s * r * v)
            rec = {"s": s, "r": r, **orbit_record(t, U, eq["E0"])}
            runs.append(rec)
            print(f"s={s:+d} r={r:.0e}: t_exit={rec['t_exit_dist_gt_1']}, "
                  f"x in [{rec['x_min_50_150']:.4f}, "
                  f"{rec['x_max_50_150']:.4f}] on [50,150], "
                  f"sign changes={rec['x_sign_changes_50_150']}")
            if r == R_FIG:
                runs_fig[s] = (t, U)
    t_orbits = time.perf_counter() - t_start

    # Lyapunov
    ly_v = lyapunov_benettin(eq["E0"] + R_FIG * v)
    ly_p = lyapunov_benettin(LY_IC_PUBLISHED)
    print(f"largest Lyapunov exponent (Benettin), start E0+1e-6 v: {ly_v:.4f}")
    print(f"largest Lyapunov exponent (Benettin), start (1,1,1):   {ly_p:.4f}")

    make_figure(eq, runs_fig)
    runtime = time.perf_counter() - t_start
    print(f"runtime {runtime:.1f} s (orbits {t_orbits:.1f} s)")

    def cplx(w):
        return [[float(z.real), float(z.imag)] for z in w]

    record = {
        "description": ("F6 Box A: constant-shifted Yang-Chen flow "
                        "x'=a(y-x), y'=cx-xz, z'=xy-bz-d; equilibria, "
                        "eigenvalues, RK4 orbits from E0 +/- r v (v unit "
                        "unstable eigenvector of E0, sign chosen so v_x>0), "
                        "Benettin largest Lyapunov exponent."),
        "parameters": {"a": A, "b": B, "c": C, "d": D},
        "solver": {"method": "classical RK4, fixed step", "h": H},
        "T_orbit": T_ORBIT, "r_values": R_ALL, "r_figure": R_FIG,
        "window_stats": list(WIN), "exit_radius": EXIT_RADIUS,
        "equilibria": {k: E.tolist() for k, E in eq.items()},
        "eigenvalues_re_im": {k: cplx(w) for k, w in eig.items()},
        "E0_unstable_eigenvalue": lam_u,
        "E0_unstable_eigenvector_unit": v.tolist(),
        "runs": runs,
        "lyapunov": {"method": "Benettin two-trajectory",
                     "d0": LY_D0, "renormalise_every": LY_TREN, "T": LY_T,
                     "discard": LY_TDISC,
                     "initial_separation_direction": "(1,1,1)/sqrt(3)",
                     "from_E0_plus_1e-6_v": ly_v,
                     "from_(1,1,1)": ly_p},
        "numpy_version": np.__version__,
        "matplotlib_version": matplotlib.__version__,
        "runtime_s": runtime,
        "figure": os.path.relpath(PDF_PATH, PAPER),
    }
    with open(JSON_PATH, "w") as fh:
        json.dump(record, fh, indent=2)
    print(f"wrote {PDF_PATH}\nwrote {JSON_PATH}")


if __name__ == "__main__":
    main()
