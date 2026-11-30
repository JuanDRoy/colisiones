from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ============================================================
# CONFIGURACIÓN DE SÍMBOLOS
# ============================================================
SIMBOLOS_ASCII = False

_REEMPLAZOS = {
    "ρ": "rho",  "θ": "theta", "φ": "phi",  "σ": "sigma", "Δ": "Delta",
    "°": "deg",  "²": "^2",    "³": "^3",   "±": "+/-",
    "→": "->",   "≈": "~=",    "·": "*",    "−": "-",
}

def _a_ascii(s: str) -> str:
    if not SIMBOLOS_ASCII:
        return s
    for k, v in _REEMPLAZOS.items():
        s = s.replace(k, v)
    return s

def escribir(path, texto: str):
    with Path(path).open("w", encoding="utf-8-sig", newline="\n") as f:
        f.write(_a_ascii(texto))

def imprimir(s: str, end: str = ""):
    try:
        print(s, end=end)
    except UnicodeEncodeError:
        print(_a_ascii(s), end=end)

# ============================================================
# CARPETA DE SALIDA
# ============================================================
PROYECTO = "opcion_05_explosion"
BASE = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
OUT  = BASE / "resultados" / PROYECTO
OUT.mkdir(parents=True, exist_ok=True)

# ============================================================
# REPRODUCIBILIDAD
# ============================================================
np.random.seed(42)
plt.close("all")

# ============================================================
# PARÁMETROS VERDADEROS
# ============================================================
M         = 2.0       # masa total del objeto
Q_REF     = 10.0      # energía liberada (J) en el caso de referencia
FRAC_REF  = 0.5       # m1/M en el caso de referencia
SIGMA_V   = 0.05      # ruido de medición por velocidad (m/s)
N_REP     = 5         # repeticiones por configuración

m1_ref = FRAC_REF * M
m2_ref = M - m1_ref
v1_ref = np.sqrt(2.0 * Q_REF * m2_ref / (m1_ref * M))
v2_ref = -np.sqrt(2.0 * Q_REF * m1_ref / (m2_ref * M))

# ============================================================
# FÍSICA: SOLUCIÓN ANALÍTICA
# ============================================================
def analitico_1d(M, m1, Q, v0=0.0):
    """Explosión 1D: M -> m1 + (M - m1), en el marco CM suma cero."""
    m2 = M - m1
    if m2 <= 0:
        raise ValueError("m1 debe ser menor que M")
    v1_cm = np.sqrt(2.0 * Q * m2 / (m1 * M))
    v2_cm = -np.sqrt(2.0 * Q * m1 / (m2 * M))
    return v1_cm + v0, v2_cm + v0

def analitico_2d(M, masas, angulos, Q, v0=(0.0, 0.0)):
    """Explosión 2D en 3 fragmentos con ángulos dados (rad)."""
    masas = np.asarray(masas, dtype=float)
    angulos = np.asarray(angulos, dtype=float)
    if not np.isclose(masas.sum(), M):
        raise ValueError("sum(masas) debe ser igual a M")
    m1, m2, m3 = masas
    th1, th2, th3 = angulos
    det = m1 * m2 * np.sin(th2 - th1)
    if abs(det) < 1e-12:
        raise ValueError("Ángulos degenerados (sin(θ2-θ1) ≈ 0)")
    c1 = (m3 / m1) * np.sin(th3 - th2) / np.sin(th2 - th1)
    c2 = (m3 / m2) * np.sin(th1 - th3) / np.sin(th2 - th1)
    coef = 0.5 * (m1 * c1**2 + m2 * c2**2 + m3)
    v3 = np.sqrt(Q / coef)
    rapidez = np.array([c1 * v3, c2 * v3, v3])
    vel = np.column_stack([rapidez * np.cos(angulos),
                           rapidez * np.sin(angulos)])
    vel[:, 0] += v0[0]
    vel[:, 1] += v0[1]
    return vel

def medir(v_true, sigma=SIGMA_V, n=N_REP):
    """Devuelve n mediciones con ruido gaussiano.
       Escalar -> shape (n,)
       Vector  -> shape (n, len(v_true))
    """
    v_true = np.asarray(v_true, dtype=float)
    ruido = np.random.normal(0.0, sigma, size=(n,) + v_true.shape)
    return v_true[None, ...] + ruido

# ============================================================
# CONFIGURACIÓN (txt)
# ============================================================
p_cm = m1_ref * v1_ref + m2_ref * v2_ref
K_cm = 0.5 * m1_ref * v1_ref**2 + 0.5 * m2_ref * v2_ref**2

config_txt = (
    "=== CONFIGURACIÓN — CASO 5: EXPLOSIÓN / FRAGMENTACIÓN ===\n"
    f"Masa total M               = {M:.3f} kg\n"
    f"Energía liberada Q (ref)   = {Q_REF:.3f} J\n"
    f"Fracción de referencia m1/M = {FRAC_REF:.3f}\n"
    f"m1_ref                     = {m1_ref:.3f} kg\n"
    f"m2_ref                     = {m2_ref:.3f} kg\n"
    f"v1 (analítica, ref)        = {v1_ref:+.4f} m/s\n"
    f"v2 (analítica, ref)        = {v2_ref:+.4f} m/s\n"
    f"Conservación p:  m1 v1 + m2 v2 = {p_cm:.3e} kg·m/s (≈0)\n"
    f"Conservación K:  K_final - K_inicial - Q = {K_cm - Q_REF:.3e} J (≈0)\n"
    f"Ruido de velocidad σ       = {SIGMA_V} m/s\n"
    f"Repeticiones por config.   = {N_REP}\n"
    f"Semilla                    = 42\n"
    f"Encoding                   = utf-8-sig (UTF-8 con BOM)\n"
    f"Modo ASCII                 = {SIMBOLOS_ASCII}\n"
)
escribir(OUT / "configuracion.txt", config_txt)

# ============================================================
# 1) BARRIDO DE m1/M CON Q FIJO
# ============================================================
fracciones = np.linspace(0.10, 0.90, 9)
filas_masa = []
detalle_masa = ["=== BARRIDO DE m1/M  (M = {:.2f} kg, Q = {:.2f} J) ===\n\n".format(M, Q_REF)]

for f in fracciones:
    m1 = f * M
    m2 = M - m1
    v1_t, v2_t = analitico_1d(M, m1, Q_REF)

    v1s = medir(v1_t, SIGMA_V)          # shape (N_REP,)
    v2s = medir(v2_t, SIGMA_V)          # shape (N_REP,)

    Qs = 0.5 * m1 * v1s**2 + 0.5 * m2 * v2s**2
    ps = m1 * v1s + m2 * v2s

    filas_masa.append(dict(
        fraccion=f,
        v1_teo=v1_t, v2_teo=v2_t,
        v1_med=v1s.mean(), v1_std=v1s.std(ddof=1),
        v2_med=v2s.mean(), v2_std=v2s.std(ddof=1),
        Q_med=Qs.mean(), Q_std=Qs.std(ddof=1),
        p_med=ps.mean(), p_std=ps.std(ddof=1),
        v1_reps=v1s, v2_reps=v2s,
    ))

    bloque = (
        f"--- m1/M = {f:.3f} ---\n"
        f"  v1 teórica = {v1_t:+.4f} m/s   |   v1 medidas = "
        + ", ".join(f"{v:+.4f}" for v in v1s) + "\n"
        f"  v2 teórica = {v2_t:+.4f} m/s   |   v2 medidas = "
        + ", ".join(f"{v:+.4f}" for v in v2s) + "\n"
        f"  v1 media = {v1s.mean():+.4f} ± {v1s.std(ddof=1):.4f} m/s\n"
        f"  v2 media = {v2s.mean():+.4f} ± {v2s.std(ddof=1):.4f} m/s\n"
        f"  Q recuperada = {Qs.mean():.4f} ± {Qs.std(ddof=1):.4f} J  "
        f"(verdadera {Q_REF:.4f} J)\n"
        f"  p residual   = {ps.mean():+.3e} ± {ps.std(ddof=1):.3e} kg·m/s\n\n"
    )
    detalle_masa.append(bloque)
    imprimir(bloque)

escribir(OUT / "datos_barrido_masa.txt", "".join(detalle_masa))
df_masa = pd.DataFrame(filas_masa)

# --- GRÁFICA 1: barrido de masa con dispersión de ruido ---
fig, ax = plt.subplots(figsize=(10, 6))
for _, row in df_masa.iterrows():
    ax.scatter(np.full(N_REP, row["fraccion"]), row["v1_reps"],
               color="blue", alpha=0.25, s=18)
    ax.scatter(np.full(N_REP, row["fraccion"]), row["v2_reps"],
               color="red",  alpha=0.25, s=18)
ax.plot(df_masa["fraccion"], df_masa["v1_med"], "-X", color="blue",
        ms=10, mec="black", label="v₁ media", zorder=3)
ax.plot(df_masa["fraccion"], df_masa["v2_med"], "-X", color="red",
        ms=10, mec="black", label="v₂ media", zorder=3)
ax.axhline(0, color="k", lw=0.6)
ax.set_xlabel("fracción de masa  m₁/M")
ax.set_ylabel("velocidad tras la explosión  (m/s)")
ax.set_title("Velocidades de los fragmentos vs m₁/M")
ax.grid(True, ls="--", alpha=0.5)
ax.legend(loc="best")
plt.tight_layout()
plt.savefig(OUT / "grafica_barrido_masa.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# ============================================================
# 2) BARRIDO DE Q CON m1/M FIJO
# ============================================================
Q_vals = np.linspace(2.0, 40.0, 10)
filas_Q = []
detalle_Q = ["=== BARRIDO DE Q  (M = {:.2f} kg, m1/M = {:.2f}) ===\n\n".format(M, FRAC_REF)]

for q in Q_vals:
    v1_t, v2_t = analitico_1d(M, m1_ref, q)

    v1s = medir(v1_t, SIGMA_V)
    v2s = medir(v2_t, SIGMA_V)

    Qs = 0.5 * m1_ref * v1s**2 + 0.5 * m2_ref * v2s**2
    ps = m1_ref * v1s + m2_ref * v2s

    filas_Q.append(dict(
        Q=q,
        v1_teo=v1_t, v2_teo=v2_t,
        v1_med=v1s.mean(), v1_std=v1s.std(ddof=1),
        v2_med=v2s.mean(), v2_std=v2s.std(ddof=1),
        Q_med=Qs.mean(), Q_std=Qs.std(ddof=1),
        p_med=ps.mean(), p_std=ps.std(ddof=1),
        v1_reps=v1s, v2_reps=v2s,
    ))

    bloque = (
        f"--- Q = {q:.3f} J ---\n"
        f"  v1 teórica = {v1_t:+.4f} m/s   |   v1 medidas = "
        + ", ".join(f"{v:+.4f}" for v in v1s) + "\n"
        f"  v2 teórica = {v2_t:+.4f} m/s   |   v2 medidas = "
        + ", ".join(f"{v:+.4f}" for v in v2s) + "\n"
        f"  v1 media = {v1s.mean():+.4f} ± {v1s.std(ddof=1):.4f} m/s\n"
        f"  v2 media = {v2s.mean():+.4f} ± {v2s.std(ddof=1):.4f} m/s\n"
        f"  Q recuperada = {Qs.mean():.4f} ± {Qs.std(ddof=1):.4f} J  "
        f"(verdadera {q:.4f} J)\n"
        f"  p residual   = {ps.mean():+.3e} ± {ps.std(ddof=1):.3e} kg·m/s\n\n"
    )
    detalle_Q.append(bloque)
    imprimir(bloque)

escribir(OUT / "datos_barrido_Q.txt", "".join(detalle_Q))
df_Q = pd.DataFrame(filas_Q)

# --- GRÁFICA 2: barrido de Q con dispersión de ruido ---
fig, ax = plt.subplots(figsize=(10, 6))
for _, row in df_Q.iterrows():
    ax.scatter(np.full(N_REP, row["Q"]), row["v1_reps"],
               color="blue", alpha=0.25, s=18)
    ax.scatter(np.full(N_REP, row["Q"]), row["v2_reps"],
               color="red",  alpha=0.25, s=18)
ax.plot(df_Q["Q"], df_Q["v1_med"], "-X", color="blue",
        ms=10, mec="black", label="v₁ media", zorder=3)
ax.plot(df_Q["Q"], df_Q["v2_med"], "-X", color="red",
        ms=10, mec="black", label="v₂ media", zorder=3)
ax.axhline(0, color="k", lw=0.6)
ax.set_xlabel("energía liberada  Q (J)")
ax.set_ylabel("velocidad tras la explosión  (m/s)")
ax.set_title("Velocidades de los fragmentos vs Q  (∝ √Q)")
ax.grid(True, ls="--", alpha=0.5)
ax.legend(loc="best")
plt.tight_layout()
plt.savefig(OUT / "grafica_barrido_Q.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# ============================================================
# 3) CASO 2D: TRES FRAGMENTOS A 120°
# ============================================================
M_2D     = 3.0
MASAS_2D = np.array([1.0, 1.0, 1.0])
ANG_2D   = np.deg2rad([0.0, 120.0, 240.0])
Q_2D     = 12.0

vel_teo_2d = analitico_2d(M_2D, MASAS_2D, ANG_2D, Q_2D)

detalle_2d = [
    "=== CASO 2D: M = {:.2f} kg, tres fragmentos iguales a 120° ===\n".format(M_2D),
    "Energía liberada Q = {:.3f} J\n\n".format(Q_2D),
]
reps_2d = []
for i in range(1, N_REP + 1):
    vel = medir(vel_teo_2d, SIGMA_V, n=1)[0]   # (3, 2): una repetición
    momenta = MASAS_2D[:, None] * vel          # (3, 2)
    p_fin = momenta.sum(axis=0)                # (2,)
    K_fin = 0.5 * float(np.sum(MASAS_2D * np.sum(vel * vel, axis=1)))

    detalle_2d.append(
        f"--- REPETICIÓN {i} ---\n"
        f"  v1 = ({vel[0,0]:+.4f}, {vel[0,1]:+.4f}) m/s\n"
        f"  v2 = ({vel[1,0]:+.4f}, {vel[1,1]:+.4f}) m/s\n"
        f"  v3 = ({vel[2,0]:+.4f}, {vel[2,1]:+.4f}) m/s\n"
        f"  Σp = ({p_fin[0]:+.3e}, {p_fin[1]:+.3e}) kg·m/s\n"
        f"  K_final = {K_fin:.4f} J   (K_inicial + Q = {Q_2D:.4f} J)\n\n"
    )
    reps_2d.append(dict(rep=i, vel=vel, p=momenta,
                        p_sum=p_fin, K=K_fin))

escribir(OUT / "datos_2d.txt", "".join(detalle_2d))

# --- GRÁFICA 3: polígono de momentos 2D ---
# --- GRÁFICA 3: dos paneles (vectores / polígono cabeza-cola) ---
colores = ["blue", "red", "green"]

p_reps  = np.array([r["p"] for r in reps_2d])       # (N_REP, 3, 2)
p_medio = p_reps.mean(axis=0)                        # (3, 2)
p_std   = p_reps.std(axis=0, ddof=1)                 # (3, 2)

R      = float(np.mean(np.linalg.norm(p_medio, axis=1)))
pts_m  = np.vstack([[0, 0], np.cumsum(p_medio, axis=0)])
residuo = p_medio.sum(axis=0)
norm_res = float(np.linalg.norm(residuo))

fig, (axA, axB) = plt.subplots(1, 2, figsize=(14, 7))

# ------- Panel A: vectores de momento desde el origen -------
theta_c = np.linspace(0, 2 * np.pi, 400)
axA.plot(R * np.cos(theta_c), R * np.sin(theta_c),
         "k:", lw=1, alpha=0.5, label=f"|p| = {R:.2f} kg·m/s")

for k in range(3):
    axA.quiver(0, 0, p_medio[k, 0], p_medio[k, 1],
               angles="xy", scale_units="xy", scale=1,
               color=colores[k], alpha=0.85, width=0.008,
               label=f"fragmento {k+1}")
    axA.errorbar(p_medio[k, 0], p_medio[k, 1],
                 xerr=p_std[k, 0], yerr=p_std[k, 1],
                 fmt="X", color=colores[k], ms=10, mec="black",
                 capsize=4, lw=1.2)
    axA.annotate(f"p{k+1}",
                 xy=(p_medio[k, 0], p_medio[k, 1]),
                 xytext=(12, 8), textcoords="offset points",
                 fontsize=12, color=colores[k], fontweight="bold")

axA.axhline(0, color="k", lw=0.6)
axA.axvline(0, color="k", lw=0.6)
axA.set_aspect("equal")
axA.grid(True, ls="--", alpha=0.5)
axA.set_xlabel("p_x  (kg·m/s)")
axA.set_ylabel("p_y  (kg·m/s)")
axA.set_title("Vectores de momento individuales\n(desde el origen)")
axA.legend(loc="upper right", fontsize=9)

# ------- Panel B: polígono cabeza-cola, Σp = 0 -------
# 5 repeticiones en gris (muestran la dispersión)
for r in reps_2d:
    pts = np.vstack([[0, 0], np.cumsum(r["p"], axis=0)])
    axB.plot(pts[:, 0], pts[:, 1], "-", color="gray", alpha=0.35, lw=1)

# polígono medio con flechas
for k in range(3):
    ini = pts_m[k]
    fin = pts_m[k + 1]
    axB.annotate("",
                 xy=(fin[0], fin[1]), xytext=(ini[0], ini[1]),
                 arrowprops=dict(arrowstyle="-|>", color=colores[k],
                                 lw=2.2, mutation_scale=20))
    mid = 0.5 * (ini + fin)
    axB.annotate(f"p{k+1}", xy=mid, fontsize=12, color=colores[k],
                 fontweight="bold", ha="center", va="center",
                 bbox=dict(boxstyle="round,pad=0.25", fc="white",
                           ec=colores[k], alpha=0.95))

# marca del origen / cierre
axB.plot(0, 0, "o", color="black", ms=10, mfc="yellow",
         mec="black", mew=1.5, zorder=5, label="origen (inicio y cierre)")

# anotación del residuo
axB.annotate(
    f"Σp = ({residuo[0]:+.2e}, {residuo[1]:+.2e}) kg·m/s\n"
    f"|Σp| = {norm_res:.2e} kg·m/s  ≈ 0\n"
    f"(residuo por ruido de medición)",
    xy=(0.02, 0.98), xycoords="axes fraction",
    ha="left", va="top", fontsize=10,
    bbox=dict(boxstyle="round", fc="lightyellow", ec="gray"),
)

axB.axhline(0, color="k", lw=0.4)
axB.axvline(0, color="k", lw=0.4)
axB.set_aspect("equal")
axB.grid(True, ls="--", alpha=0.5)
axB.set_xlabel("suma acumulada  x  (kg·m/s)")
axB.set_ylabel("suma acumulada  y  (kg·m/s)")
axB.set_title("Suma cabeza-cola de los momentos\nΣ p = 0")
axB.legend(loc="lower right", fontsize=9)

# mismo rango en ambos paneles para poder comparar
lim = max(np.max(np.linalg.norm(p_medio, axis=1)) + 3 * np.max(p_std),
          np.max(np.abs(pts_m))) * 1.35
for ax in (axA, axB):
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)

plt.tight_layout()
plt.savefig(OUT / "grafica_momentos_2d.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# ============================================================
# 4) VERIFICACIÓN: Q RECUPERADA vs Q VERDADERA
# ============================================================
fig, ax = plt.subplots(figsize=(7, 6))
ax.errorbar(df_Q["Q"], df_Q["Q_med"],
            yerr=df_Q["Q_std"], fmt="o",
            color="purple", mec="black", capsize=4, label="Q recuperada")
ax.plot([df_Q["Q"].min(), df_Q["Q"].max()],
        [df_Q["Q"].min(), df_Q["Q"].max()],
        "k--", lw=1, label="y = x  (ideal)")
ax.set_xlabel("Q verdadera  (J)")
ax.set_ylabel("Q recuperada  (J)")
ax.set_title("Energía liberada recuperada vs energía verdadera")
ax.grid(True, ls="--", alpha=0.5)
ax.legend(loc="best")
plt.tight_layout()
plt.savefig(OUT / "grafica_verificacion.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# ============================================================
# RESUMEN Y MÉTRICAS (txt)
# ============================================================
def tabla_df(df, columnas, decimales):
    out = "\t".join(f"{c:>14}" for c in columnas) + "\n"
    for _, row in df.iterrows():
        out += "\t".join(f"{row[c]:>14.{decimales}f}" for c in columnas) + "\n"
    return out

cols_masa = ["fraccion", "v1_med", "v1_std", "v2_med", "v2_std",
             "Q_med", "Q_std", "p_med"]
cols_Q    = ["Q", "v1_med", "v1_std", "v2_med", "v2_std",
             "Q_med", "Q_std", "p_med"]

resumen_txt = (
    "=== RESUMEN — BARRIDO DE m1/M (Q = {:.2f} J) ===\n".format(Q_REF)
    + tabla_df(df_masa, cols_masa, 4)
    + "\n=== RESUMEN — BARRIDO DE Q (m1/M = {:.2f}) ===\n".format(FRAC_REF)
    + tabla_df(df_Q, cols_Q, 4)
)
escribir(OUT / "resumen.txt", resumen_txt)

err_p_masa = np.abs(df_masa["p_med"])
err_K_masa = np.abs(df_masa["Q_med"] - Q_REF)
err_p_Q    = np.abs(df_Q["p_med"])
err_Q_Q    = np.abs(df_Q["Q_med"] - df_Q["Q"])

p_sum_2d = np.array([r["p_sum"] for r in reps_2d])
K_sum_2d = np.array([r["K"]     for r in reps_2d])

metricas = (
    "=== MÉTRICAS AGREGADAS ===\n\n"
    "[Barrido de m1/M]\n"
    f"  |p residual| medio      : {err_p_masa.mean():.3e} kg·m/s\n"
    f"  |p residual| máximo     : {err_p_masa.max():.3e} kg·m/s\n"
    f"  |Q recuperada - Q| medio: {err_K_masa.mean():.3f} J\n\n"
    "[Barrido de Q]\n"
    f"  |p residual| medio      : {err_p_Q.mean():.3e} kg·m/s\n"
    f"  |Q recuperada - Q| medio: {err_Q_Q.mean():.3f} J\n"
    f"  |Q recuperada - Q| máx  : {err_Q_Q.max():.3f} J\n\n"
    "[Caso 2D: 3 fragmentos a 120°]\n"
    f"  |Σ p| medio             : {np.linalg.norm(p_sum_2d, axis=1).mean():.3e} kg·m/s\n"
    f"  |Σ p| máximo            : {np.linalg.norm(p_sum_2d, axis=1).max():.3e} kg·m/s\n"
    f"  K_final medio           : {K_sum_2d.mean():.3f} J  (Q = {Q_2D:.3f} J)\n"
    f"  |K_final - Q| medio     : {np.abs(K_sum_2d - Q_2D).mean():.3f} J\n"
)
escribir(OUT / "metricas_resumen.txt", metricas)

imprimir(f"\nResultados guardados en: {OUT}\n")