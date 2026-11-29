from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SIMBOLOS_ASCII = False
_REEMPLAZOS = {
    "θ": "theta", "φ": "phi", "σ": "sigma", "β": "beta",
    "°": "deg", "²": "^2", "±": "+/-", "−": "-",
    "·": "*", "→": "->", "≈": "~=",
}

def _a_ascii(s):
    if not SIMBOLOS_ASCII:
        return s
    for k, v in _REEMPLAZOS.items():
        s = s.replace(k, v)
    return s

def escribir(path, texto):
    with Path(path).open("w", encoding="utf-8-sig", newline="\n") as f:
        f.write(_a_ascii(texto))

OUT = Path(__file__).resolve().parent / "resultados" / "opcion_02_elasticas_inelasticas"
OUT.mkdir(parents=True, exist_ok=True)

np.random.seed(42)

# Parametros fisicos
m1, m2 = 2.0, 1.0
R1, R2 = 5.0, 5.0
v1_0_mag = 3.0
beta_deg = 30.0
sigma_v = 0.05

beta = np.radians(beta_deg)
n_vec = np.array([np.cos(beta), np.sin(beta)])
t_vec = np.array([-n_vec[1], n_vec[0]])
v1_0 = np.array([v1_0_mag, 0.0])
v2_0 = np.array([0.0, 0.0])

def collide(v1, v2, e):
    v1n, v1t = np.dot(v1, n_vec), np.dot(v1, t_vec)
    v2n, v2t = np.dot(v2, n_vec), np.dot(v2, t_vec)
    v1n_p = (m1*v1n + m2*v2n + e*m2*(v2n - v1n)) / (m1 + m2)
    v2n_p = (m1*v1n + m2*v2n + e*m1*(v1n - v2n)) / (m1 + m2)
    return v1n_p*n_vec + v1t*t_vec, v2n_p*n_vec + v2t*t_vec

def measure(v):
    return v + np.random.normal(0, sigma_v, 2)

def energy(v1, v2):
    return 0.5*m1*np.dot(v1, v1) + 0.5*m2*np.dot(v2, v2)

e_values = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
N_REP = 5

# Configuracion
escribir(OUT / "configuracion.txt", (
    "CONFIGURACION - Colision 2D elastica vs inelastica\n"
    f"m1 = {m1} kg, m2 = {m2} kg\n"
    f"R1 = {R1} cm, R2 = {R2} cm\n"
    f"v1_0 = [{v1_0[0]}, {v1_0[1]}] m/s\n"
    f"v2_0 = [{v2_0[0]}, {v2_0[1]}] m/s\n"
    f"beta (linea de centros) = {beta_deg}°\n"
    f"sigma_v = {sigma_v} m/s\n"
    f"e_values = {e_values}\n"
    f"Repeticiones por e = {N_REP}\n"
    f"Semilla = 42\n\n"
    "FORMULAS (sin friccion, impulso normal)\n"
    "v1n' = (m1*v1n + m2*v2n + e*m2*(v2n - v1n)) / (m1+m2)\n"
    "v2n' = (m1*v1n + m2*v2n + e*m1*(v1n - v2n)) / (m1+m2)\n"
    "v1t' = v1t, v2t' = v2t\n"
    "e = (v2n' - v1n') / (v1n - v2n)\n"
))

# Simulacion
rows = []
lineas = ["COLISIONES - barrido de e (5 repeticiones por e)\n\n"]

for e_true in e_values:
    v1p_true, v2p_true = collide(v1_0, v2_0, e_true)
    p_in_true = m1*v1_0 + m2*v2_0
    p_fin_true = m1*v1p_true + m2*v2p_true
    E_in_true = energy(v1_0, v2_0)
    E_fin_true = energy(v1p_true, v2p_true)

    lineas.append(f"e verdadero = {e_true:.2f}\n")
    lineas.append(f"  v1 antes   : [{v1_0[0]:.3f}, {v1_0[1]:.3f}] m/s\n")
    lineas.append(f"  v2 antes   : [{v2_0[0]:.3f}, {v2_0[1]:.3f}] m/s\n")
    lineas.append(f"  v1 despues : [{v1p_true[0]:.3f}, {v1p_true[1]:.3f}] m/s\n")
    lineas.append(f"  v2 despues : [{v2p_true[0]:.3f}, {v2p_true[1]:.3f}] m/s\n")
    lineas.append(f"  |p_in|     = {np.linalg.norm(p_in_true):.4f} kg·m/s\n")
    lineas.append(f"  |p_fin|    = {np.linalg.norm(p_fin_true):.4f} kg·m/s\n")
    lineas.append(f"  E_in       = {E_in_true:.4f} J\n")
    lineas.append(f"  E_fin      = {E_fin_true:.4f} J "
                  f"(perdida {100*(E_in_true-E_fin_true)/E_in_true:.2f}%)\n\n")

    for rep in range(1, N_REP + 1):
        v1m, v2m = measure(v1_0), measure(v2_0)
        v1pm, v2pm = measure(v1p_true), measure(v2p_true)

        p_in = m1*v1m + m2*v2m
        p_fin = m1*v1pm + m2*v2pm
        E_in = energy(v1m, v2m)
        E_fin = energy(v1pm, v2pm)
        err_p = np.linalg.norm(p_in - p_fin) / np.linalg.norm(p_in) * 100
        E_perd = (E_in - E_fin) / E_in * 100

        v1n = np.dot(v1m, n_vec);  v2n = np.dot(v2m, n_vec)
        v1pn = np.dot(v1pm, n_vec); v2pn = np.dot(v2pm, n_vec)
        den = v1n - v2n
        e_med = (v2pn - v1pn) / den if abs(den) > 1e-9 else np.nan

        lineas.append(f"  Rep {rep}:\n")
        lineas.append(f"    |p_in|  = {np.linalg.norm(p_in):.4f}  "
                      f"|p_fin| = {np.linalg.norm(p_fin):.4f}  "
                      f"err = {err_p:.4f}%\n")
        lineas.append(f"    E_in    = {E_in:.4f}  E_fin = {E_fin:.4f}  "
                      f"perdida = {E_perd:.2f}%\n")
        lineas.append(f"    e medido = {e_med:.4f} (verdadero {e_true:.2f})\n\n")

        rows.append(dict(
            e_verdadero=e_true, repeticion=rep,
            p_in_mag=np.linalg.norm(p_in), p_fin_mag=np.linalg.norm(p_fin),
            err_p=err_p, E_in=E_in, E_fin=E_fin,
            E_perdida_pct=E_perd, frac_E_final=E_fin / E_in,
            e_medido=e_med,
        ))

    # Grafica de la colision
    fig, ax = plt.subplots(figsize=(8, 8))
    pos1 = np.array([0.0, 0.0])
    pos2 = (R1 + R2) * n_vec

    ax.add_patch(plt.Circle(pos1, R1, color='blue', alpha=0.25, ec='blue', lw=2))
    ax.add_patch(plt.Circle(pos2, R2, color='red', alpha=0.25, ec='red', lw=2))
    ax.plot([0, pos2[0]], [0, pos2[1]], 'k--', lw=0.8, alpha=0.5,
            label='Linea de centros')

    s = 5
    ax.quiver(*pos1, *(v1_0*s), angles='xy', scale_units='xy', scale=1,
              color='blue', width=0.008, label='v1 antes')
    ax.quiver(*pos2, *(v2_0*s), angles='xy', scale_units='xy', scale=1,
              color='red', width=0.008, label='v2 antes')
    ax.quiver(*pos1, *(v1p_true*s), angles='xy', scale_units='xy', scale=1,
              color='cyan', width=0.008, label='v1 despues')
    ax.quiver(*pos2, *(v2p_true*s), angles='xy', scale_units='xy', scale=1,
              color='orange', width=0.008, label='v2 despues')

    pts = [pos1, pos2, pos1 + v1_0*s, pos2 + v2_0*s,
           pos1 + v1p_true*s, pos2 + v2p_true*s]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    pad = 6
    ax.set_xlim(min(xs) - pad, max(xs) + pad)
    ax.set_ylim(min(ys) - pad, max(ys) + pad)
    ax.set_aspect('equal'); ax.grid(True, alpha=0.3)
    ax.set_title(f"Colision con e = {e_true:.2f}\n"
                 f"E_fin/E_in = {E_fin_true/E_in_true:.3f}   "
                 f"|p_fin - p_in| = {np.linalg.norm(p_fin_true - p_in_true):.2e}")
    ax.set_xlabel('x (cm)'); ax.set_ylabel('y (cm)')
    ax.legend(loc='upper left', fontsize=8)
    plt.tight_layout()
    plt.savefig(OUT / f"colision_e{int(round(e_true*100)):03d}.png",
                dpi=200, bbox_inches='tight')
    plt.close(fig)

escribir(OUT / "datos_por_e.txt", "".join(lineas))

# Resumen tabular
df = pd.DataFrame(rows)
cols = ['e_verdadero', 'repeticion', 'p_in_mag', 'p_fin_mag', 'err_p',
        'E_in', 'E_fin', 'E_perdida_pct', 'frac_E_final', 'e_medido']
resumen = "RESUMEN POR COLISION (30 filas = 6 e x 5 reps)\n"
resumen += "\t".join(f"{c:>14}" for c in cols) + "\n"
for _, row in df.iterrows():
    resumen += "\t".join(f"{row[c]:>14.4f}" for c in cols) + "\n"
escribir(OUT / "resumen.txt", resumen)

# Metricas agregadas
agg = df.groupby('e_verdadero').agg(
    err_p_medio=('err_p', 'mean'),
    err_p_std=('err_p', 'std'),
    E_perdida_medio=('E_perdida_pct', 'mean'),
    E_perdida_std=('E_perdida_pct', 'std'),
    frac_E_medio=('frac_E_final', 'mean'),
    frac_E_std=('frac_E_final', 'std'),
    e_medido_medio=('e_medido', 'mean'),
    e_medido_std=('e_medido', 'std'),
).reset_index()

metricas = "METRICAS AGREGADAS POR e (5 repeticiones)\n\n"
metricas += f"{'e_verdadero':>12}\t{'err_p (%)':>22}\t{'E_perdida (%)':>22}\t{'e_medido':>22}\n"
for _, r in agg.iterrows():
    metricas += (f"{r['e_verdadero']:>12.2f}\t"
                 f"{r['err_p_medio']:>9.3f} ± {r['err_p_std']:>6.3f}\t"
                 f"{r['E_perdida_medio']:>9.2f} ± {r['E_perdida_std']:>6.2f}\t"
                 f"{r['e_medido_medio']:>9.4f} ± {r['e_medido_std']:>6.4f}\n")
metricas += "\nInterpretacion:\n"
metricas += "  err_p ~ 0 en todo e   ->  momento se conserva siempre\n"
metricas += "  E_perdida = 0 en e=1  ->  crece al reducir e\n"
metricas += "  e_medido = e_verdadero dentro del ruido\n"
escribir(OUT / "metricas_resumen.txt", metricas)

# Graficas resumen
fig, ax = plt.subplots(figsize=(8, 5))
e_th = np.linspace(0, 1, 51)
frac_th = [energy(*collide(v1_0, v2_0, e)) / energy(v1_0, v2_0) for e in e_th]
ax.plot(e_th, frac_th, 'k-', lw=2, label='Teoria (sin ruido)')
ax.errorbar(agg['e_verdadero'], agg['frac_E_medio'], yerr=agg['frac_E_std'],
            fmt='o', color='red', capsize=5, ms=8, label='Medido (5 reps)')
ax.set_xlabel('Coeficiente de restitucion e')
ax.set_ylabel('E_final / E_inicial')
ax.set_title('Fraccion de energia conservada vs e')
ax.grid(True, alpha=0.3); ax.legend()
plt.tight_layout()
plt.savefig(OUT / "grafica_energia_vs_e.png", dpi=200, bbox_inches='tight')
plt.close(fig)

fig, ax = plt.subplots(figsize=(6, 6))
ax.errorbar(agg['e_verdadero'], agg['e_medido_medio'], yerr=agg['e_medido_std'],
            fmt='o', color='blue', capsize=5, ms=8, label='Medido')
ax.plot([0, 1], [0, 1], 'k--', lw=1, label='Ideal')
ax.set_xlabel('e verdadero'); ax.set_ylabel('e medido')
ax.set_title('Recuperacion del coeficiente de restitucion')
ax.grid(True, alpha=0.3); ax.legend()
ax.set_aspect('equal'); ax.set_xlim(-0.05, 1.05); ax.set_ylim(-0.05, 1.05)
plt.tight_layout()
plt.savefig(OUT / "grafica_e_recuperado.png", dpi=200, bbox_inches='tight')
plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 5))
ax.errorbar(agg['e_verdadero'], agg['err_p_medio'], yerr=agg['err_p_std'],
            fmt='s', color='green', capsize=5, ms=8)
ax.axhline(0, color='black', lw=0.5, ls='--')
ax.set_xlabel('e'); ax.set_ylabel('Error en |p| (%)')
ax.set_title('Conservacion de momento lineal')
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(OUT / "grafica_conservacion_momento.png", dpi=200, bbox_inches='tight')
plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 5))
ax.errorbar(agg['e_verdadero'], agg['E_perdida_medio'],
            yerr=agg['E_perdida_std'],
            fmt='D', color='purple', capsize=5, ms=8)
ax.set_xlabel('e'); ax.set_ylabel('Perdida de energia (%)')
ax.set_title('Energia perdida en la colision vs e')
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(OUT / "grafica_perdida_energia.png", dpi=200, bbox_inches='tight')
plt.close(fig)

print(f"Resultados en: {OUT}")