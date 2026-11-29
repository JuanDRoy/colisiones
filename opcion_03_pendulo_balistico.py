from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SIMBOLOS_ASCII = False
_REEMPLAZOS = {
    "θ": "theta", "φ": "phi", "σ": "sigma",
    "°": "deg", "²": "^2", "±": "+/-", "−": "-",
    "·": "*", "→": "->", "≈": "~=", "√": "sqrt",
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

OUT = Path(__file__).resolve().parent / "resultados" / "opcion_03_pendulo_balistico"
OUT.mkdir(parents=True, exist_ok=True)

np.random.seed(42)

# Parametros fisicos
m_bala  = 0.010   # kg  (10 g)
M_bloque = 2.0    # kg
g = 9.81          # m/s^2
L = 1.0           # m  (longitud del pendulo)

sigma_h = 0.002   # m  (ruido en la medicion de altura, 2 mm)
N_REP = 5
v_values = [100.0, 200.0, 300.0, 400.0, 500.0]   # m/s

# Fisica directa
def velocidad_sistema(v_bala):
    return m_bala * v_bala / (m_bala + M_bloque)

def altura(v_bala):
    V = velocidad_sistema(v_bala)
    return V**2 / (2.0 * g)

def angulo_pendulo(h):
    return np.degrees(np.arccos(np.clip(1.0 - h / L, -1.0, 1.0)))

def recuperar_v(h_med):
    return (m_bala + M_bloque) / m_bala * np.sqrt(2.0 * g * h_med)

def medir_h(h_true, sigma=sigma_h):
    return max(h_true + np.random.normal(0.0, sigma), 0.0)

# Configuracion
escribir(OUT / "configuracion.txt", (
    "CONFIGURACION - Pendulo balistico\n"
    f"m_bala   = {m_bala} kg  (10 g)\n"
    f"M_bloque = {M_bloque} kg\n"
    f"g        = {g} m/s^2\n"
    f"L        = {L} m\n"
    f"sigma_h  = {sigma_h} m  (ruido de medicion)\n"
    f"v_values = {v_values} m/s\n"
    f"Repeticiones por v = {N_REP}\n"
    f"Semilla = 42\n\n"
    "FORMULAS\n"
    "  V = m*v/(m+M)          (momento conservado)\n"
    "  h = V^2/(2g)           (energia conservada tras el choque)\n"
    "  v_rec = ((m+M)/m)*sqrt(2*g*h_med)\n"
    "  E_fin/E_in = m/(m+M)   (fraccion de energia que sobrevive)\n"
    "  phi = arccos(1 - h/L)  (angulo maximo del pendulo)\n"
))

# Simulacion
rows = []
lineas = ["PENDULO BALISTICO - barrido de v (5 repeticiones por v)\n\n"]

for v_true in v_values:
    h_true = altura(v_true)
    V_true = velocidad_sistema(v_true)
    phi_true = angulo_pendulo(h_true)
    p_in_true  = m_bala * v_true
    p_fin_true = (m_bala + M_bloque) * V_true
    E_in_true  = 0.5 * m_bala * v_true**2
    E_fin_true = 0.5 * (m_bala + M_bloque) * V_true**2

    lineas.append(f"v verdadero = {v_true:.1f} m/s\n")
    lineas.append(f"  V sistema   = {V_true:.4f} m/s\n")
    lineas.append(f"  h verdadera = {h_true*100:.3f} cm   "
                  f"(angulo {phi_true:.2f}°)\n")
    lineas.append(f"  |p_in|      = {p_in_true:.5f} kg·m/s\n")
    lineas.append(f"  |p_fin|     = {p_fin_true:.5f} kg·m/s   "
                  f"(se conserva)\n")
    lineas.append(f"  E_in        = {E_in_true:.3f} J\n")
    lineas.append(f"  E_fin       = {E_fin_true:.3f} J   "
                  f"({100*E_fin_true/E_in_true:.2f}% de E_in)\n\n")

    for rep in range(1, N_REP + 1):
        h_med = medir_h(h_true)
        v_rec = recuperar_v(h_med)
        err_pct = abs(v_rec - v_true) / v_true * 100
        h_mm = h_med * 1000.0
        h_err_pct = abs(h_med - h_true) / h_true * 100

        lineas.append(f"  Rep {rep}:\n")
        lineas.append(f"    h medido = {h_mm:.2f} mm   "
                      f"(error en h = {h_err_pct:.2f}%)\n")
        lineas.append(f"    v_rec    = {v_rec:.2f} m/s   "
                      f"(error en v = {err_pct:.2f}%)\n\n")

        rows.append(dict(
            v_verdadero=v_true, repeticion=rep,
            h_true_m=h_true, h_med_m=h_med,
            V_sistema=V_true, v_recuperado=v_rec,
            err_v_pct=err_pct, err_h_pct=h_err_pct,
            p_in=p_in_true, p_fin=p_fin_true,
            E_in=E_in_true, E_fin=E_fin_true,
            frac_E=E_fin_true / E_in_true,
        ))

    # ---- Esquema de la colision para este v ----
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6))

    # Panel izq: antes/despues del choque
    ax1.plot([-0.3, 0.3], [0, 0], 'k-', lw=1)
    ax1.add_patch(plt.Rectangle((-0.25, -0.10), 0.5, 0.20,
                                color='gray', alpha=0.5))
    ax1.axhline(0, color='k', lw=0.5)
    ax1.annotate('', xy=(0.4, 0.05), xytext=(0.05, 0.05),
                 arrowprops=dict(arrowstyle='->', color='red', lw=2))
    ax1.text(0.22, 0.08, f'v = {v_true:.0f} m/s', color='red',
             ha='center', fontsize=10)
    ax1.text(0, -0.14, f'm = {m_bala*1000:.0f} g', ha='center', fontsize=9)
    ax1.text(0, 0.14, f'M = {M_bloque:.0f} kg', ha='center', fontsize=9)
    ax1.set_xlim(-0.5, 0.6); ax1.set_ylim(-0.3, 0.5)
    ax1.set_aspect('equal'); ax1.axis('off')
    ax1.set_title(f'Antes del choque (v = {v_true:.0f} m/s)')

    # Panel der: pendulo en posicion de altura maxima
    theta = np.radians(phi_true)
    x_p = L * np.sin(theta)
    y_p = L - L * np.cos(theta)
    ax2.plot([0, 0], [L, 0], 'k-', lw=1, alpha=0.2)
    ax2.plot([0, x_p], [L, L - y_p + (L - L)], 'k-', lw=1.5)  # cuerda aprox
    # Mejor: dibujar como pendulo desde pivote (0, L)
    ax2.cla()
    ax2.plot([0, x_p], [L, L - (L * (1 - np.cos(theta)))], 'k-', lw=1.5,
             label='Cuerda')
    ax2.plot(0, L, 'ko', ms=6)
    ax2.add_patch(plt.Rectangle((x_p - 0.05, L - L*(1-np.cos(theta)) - 0.05),
                                 0.10, 0.10, color='gray', alpha=0.7))
    # arco
    arco_th = np.linspace(0, theta, 50)
    ax2.plot(L*np.sin(arco_th), L - L*np.cos(arco_th), 'b--', lw=0.8, alpha=0.5)
    ax2.axhline(L - L*(1 - np.cos(theta)), color='red', ls=':', lw=1)
    ax2.text(0.05, L - L*(1 - np.cos(theta)) - 0.08,
             f'h = {h_true*100:.2f} cm', color='red', fontsize=9)
    ax2.set_xlim(-0.3, L*np.sin(np.radians(60)) + 0.2)
    ax2.set_ylim(-0.1, L + 0.1)
    ax2.set_aspect('equal'); ax2.grid(True, alpha=0.3)
    ax2.set_xlabel('x (m)'); ax2.set_ylabel('y (m)')
    ax2.set_title(f'Pendulo en altura maxima\n'
                  f'phi = {phi_true:.2f}°   h = {h_true*100:.2f} cm')

    plt.tight_layout()
    plt.savefig(OUT / f"colision_v{int(v_true):03d}.png",
                dpi=200, bbox_inches='tight')
    plt.close(fig)

escribir(OUT / "datos_por_v.txt", "".join(lineas))

# DataFrame y resumen tabular
df = pd.DataFrame(rows)
cols = ['v_verdadero', 'repeticion', 'h_true_m', 'h_med_m', 'V_sistema',
        'v_recuperado', 'err_v_pct', 'err_h_pct', 'frac_E']
resumen = "RESUMEN POR MEDICION (25 filas = 5 v x 5 reps)\n"
resumen += "\t".join(f"{c:>14}" for c in cols) + "\n"
for _, row in df.iterrows():
    resumen += "\t".join(f"{row[c]:>14.6f}" for c in cols) + "\n"
escribir(OUT / "resumen.txt", resumen)

# Metricas agregadas
agg = df.groupby('v_verdadero').agg(
    v_rec_medio=('v_recuperado', 'mean'),
    v_rec_std=('v_recuperado', 'std'),
    err_v_medio=('err_v_pct', 'mean'),
    err_v_std=('err_v_pct', 'std'),
    err_h_medio=('err_h_pct', 'mean'),
    h_med_medio=('h_med_m', 'mean'),
).reset_index()

metricas = "METRICAS AGREGADAS POR v (5 repeticiones)\n\n"
metricas += (f"{'v_verdadero':>12}\t{'v_recuperado':>22}\t"
             f"{'err_v (%)':>22}\t{'err_h (%)':>12}\n")
for _, r in agg.iterrows():
    metricas += (f"{r['v_verdadero']:>12.1f}\t"
                 f"{r['v_rec_medio']:>10.2f} ± {r['v_rec_std']:>7.2f}\t"
                 f"{r['err_v_medio']:>9.2f} ± {r['err_v_std']:>6.2f}\t"
                 f"{r['err_h_medio']:>11.3f}\n")

frac_E_val = float(df['frac_E'].iloc[0])
metricas += f"\nFraccion de energia conservada (constante): {frac_E_val:.5f}\n"
metricas += f"  = m/(m+M) = {m_bala/(m_bala+M_bloque):.5f}\n"
metricas += "\nInterpretacion:\n"
metricas += "  El momento se conserva exactamente; la energia NO.\n"
metricas += "  El error en v crece cuando h es pequena (baja v),\n"
metricas += "  porque delta_v/v = 0.5 * delta_h/h  (propagacion sqrt).\n"
escribir(OUT / "metricas_resumen.txt", metricas)

# Analisis de sensibilidad: barrer sigma_h
sigmas = np.array([0.0001, 0.0002, 0.0005, 0.001,
                   0.002, 0.005, 0.010])
N_SENS = 200    # repeticiones por punto (Monte Carlo rapido)

sens_rows = []
for s in sigmas:
    for v_true in v_values:
        h_true = altura(v_true)
        h_sim = np.maximum(h_true + np.random.normal(0.0, s, N_SENS), 0.0)
        v_sim = (m_bala + M_bloque) / m_bala * np.sqrt(2.0 * g * h_sim)
        err = np.abs(v_sim - v_true) / v_true * 100
        sens_rows.append(dict(sigma_h=s, v_verdadero=v_true,
                              err_medio=err.mean(),
                              err_std=err.std(ddof=1)))

sens = pd.DataFrame(sens_rows)
txt = "ANALISIS DE SENSIBILIDAD - barrido de sigma_h (200 mediciones por punto)\n\n"
for v_true in v_values:
    sub = sens[sens['v_verdadero'] == v_true]
    txt += f"v = {v_true:.0f} m/s  (h_teorica = {altura(v_true)*100:.3f} cm)\n"
    txt += f"{'sigma_h (mm)':>12}\t{'err_v medio (%)':>20}\n"
    for _, r in sub.iterrows():
        txt += f"{r['sigma_h']*1000:>12.3f}\t"
        txt += f"{r['err_medio']:>10.3f} ± {r['err_std']:>6.3f}\n"
    txt += "\n"
escribir(OUT / "analisis_sensibilidad.txt", txt)

# ---- Grafica v recuperado vs v verdadero ----
fig, ax = plt.subplots(figsize=(7, 7))
ax.errorbar(agg['v_verdadero'], agg['v_rec_medio'], yerr=agg['v_rec_std'],
            fmt='o', color='blue', capsize=5, ms=8, label='Medido')
v_min, v_max = 80, 520
ax.plot([v_min, v_max], [v_min, v_max], 'k--', lw=1, label='Ideal')
ax.set_xlabel('v verdadero (m/s)')
ax.set_ylabel('v recuperado (m/s)')
ax.set_title('Recuperacion de la velocidad de la bala')
ax.grid(True, alpha=0.3); ax.legend()
ax.set_aspect('equal')
plt.tight_layout()
plt.savefig(OUT / "grafica_v_recuperado.png", dpi=200, bbox_inches='tight')
plt.close(fig)

# ---- Grafica error % vs v ----
fig, ax = plt.subplots(figsize=(8, 5))
ax.errorbar(agg['v_verdadero'], agg['err_v_medio'], yerr=agg['err_v_std'],
            fmt='s', color='red', capsize=5, ms=8, label='Error medido')
# curva teorica: err_v/v = 0.5 * sigma_h / h(v)
v_th = np.linspace(v_values[0]*0.8, v_values[-1]*1.1, 200)
h_th = np.array([altura(v) for v in v_th])
err_th = 0.5 * sigma_h / h_th * 100
ax.plot(v_th, err_th, 'k-', lw=1.5,
        label='Teoria: 0.5 * sigma_h / h')
ax.set_xlabel('v verdadero (m/s)')
ax.set_ylabel('Error relativo en v (%)')
ax.set_title(f'Propagacion del error (sigma_h = {sigma_h*1000:.1f} mm)')
ax.grid(True, alpha=0.3); ax.legend()
ax.set_yscale('log')
plt.tight_layout()
plt.savefig(OUT / "grafica_error_vs_v.png", dpi=200, bbox_inches='tight')
plt.close(fig)

# ---- Grafica de energia ----
fig, ax = plt.subplots(figsize=(8, 5))
E_in_arr  = np.array([0.5*m_bala*v**2 for v in v_values])
E_fin_arr = np.array([0.5*(m_bala+M_bloque)*velocidad_sistema(v)**2
                      for v in v_values])
ax.plot(v_values, E_in_arr,  'o-', color='blue',
        label='E_in = 1/2 * m * v^2')
ax.plot(v_values, E_fin_arr, 's-', color='red',
        label='E_fin = 1/2 * (m+M) * V^2')
ax.fill_between(v_values, E_fin_arr, E_in_arr,
                color='orange', alpha=0.2, label='Energia disipada')
ax.set_xlabel('v verdadero (m/s)')
ax.set_ylabel('Energia (J)')
ax.set_title(f'Energia antes y despues del choque  '
             f'(sobrevive {100*m_bala/(m_bala+M_bloque):.2f}%)')
ax.grid(True, alpha=0.3); ax.legend()
plt.tight_layout()
plt.savefig(OUT / "grafica_energia.png", dpi=200, bbox_inches='tight')
plt.close(fig)

# ---- Grafica de sensibilidad ----
fig, ax = plt.subplots(figsize=(8, 5))
colores = plt.cm.viridis(np.linspace(0.15, 0.85, len(v_values)))
for color, v_true in zip(colores, v_values):
    sub = sens[sens['v_verdadero'] == v_true]
    ax.errorbar(sub['sigma_h']*1000, sub['err_medio'],
                yerr=sub['err_std'], fmt='o-', color=color,
                capsize=3, ms=6, label=f'v = {v_true:.0f} m/s')
ax.set_xlabel('sigma_h (mm)')
ax.set_ylabel('Error relativo medio en v (%)')
ax.set_title('Sensibilidad del error en v al ruido de altura')
ax.set_xscale('log'); ax.set_yscale('log')
ax.grid(True, alpha=0.3, which='both'); ax.legend()
plt.tight_layout()
plt.savefig(OUT / "grafica_sensibilidad_sigma.png",
            dpi=200, bbox_inches='tight')
plt.close(fig)

# ---- Esquema general del pendulo ----
fig, ax = plt.subplots(figsize=(7, 7))
for frac in np.linspace(0.0, 1.0, 6):
    ang = np.radians(phi_true) * frac
    x = L * np.sin(ang)
    y = L - L * np.cos(ang)
    ax.plot([0, x], [L, y], 'k-', lw=0.8, alpha=0.4)
    ax.plot(x, y, 'o', color='gray', ms=6, alpha=0.6)
ax.plot(0, L, 'ko', ms=8)
# Estado final resaltado
ang = np.radians(phi_true)
xf, yf = L*np.sin(ang), L - L*np.cos(ang)
ax.plot([0, xf], [L, yf], 'b-', lw=2)
ax.plot(xf, yf, 'ro', ms=12)
ax.axhline(yf, color='red', ls=':', lw=1)
ax.text(0.05, yf - 0.05, f'h = {altura(300)*100:.2f} cm (v=300 m/s)',
        color='red', fontsize=9)
ax.axhline(0, color='k', lw=0.5)
ax.set_xlim(-0.1, L*np.sin(np.radians(max(phi_true, 15))) + 0.2)
ax.set_ylim(-0.1, L + 0.1)
ax.set_aspect('equal'); ax.grid(True, alpha=0.3)
ax.set_xlabel('x (m)'); ax.set_ylabel('y (m)')
ax.set_title('Esquema del pendulo balistico')
plt.tight_layout()
plt.savefig(OUT / "esquema_pendulo.png", dpi=200, bbox_inches='tight')
plt.close(fig)

print(f"Resultados en: {OUT}")