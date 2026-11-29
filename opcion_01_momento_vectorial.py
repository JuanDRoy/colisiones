from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")           # backend sin GUI (para compilar/headless)
import matplotlib.pyplot as plt

# ============================================================
# CONFIGURACIÓN DE SÍMBOLOS
# ============================================================
SIMBOLOS_ASCII = False   # True -> "rho", "theta", "deg", "^2" en lugar de ρ θ ° ²

_REEMPLAZOS = {
    "ρ": "rho",  "θ": "theta", "φ": "phi",  "σ": "sigma", "Δ": "Delta",
    "°": "deg",  "²": "^2",    "³": "^3",   "±": "+/-",
    "→": "->",   "≈": "~=",    "·": "*",    "−": "-",
    "✓": "[ok]", "✗": "[x]",   "✅": "[OK]", "❌": "[X]",
}

def _a_ascii(s: str) -> str:
    """Reemplaza símbolos Unicode por equivalentes ASCII (solo si SIMBOLOS_ASCII=True)."""
    if not SIMBOLOS_ASCII:
        return s
    for k, v in _REEMPLAZOS.items():
        s = s.replace(k, v)
    return s

def escribir(path, texto: str):
    """Escribe un .txt con UTF-8 + BOM (Notepad-friendly) y símbolos sanitizados."""
    with Path(path).open("w", encoding="utf-8-sig", newline="\n") as f:
        f.write(_a_ascii(texto))

def imprimir(s: str, end: str = ""):
    """print() con fallback a ASCII si la consola no soporta UTF-8."""
    try:
        print(s, end=end)
    except UnicodeEncodeError:
        print(_a_ascii(s), end=end)

# ============================================================
# CARPETA DE SALIDA
# ============================================================
PROYECTO = "opcion_01_momento_vectorial"
BASE = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
OUT  = BASE / "resultados" / PROYECTO
OUT.mkdir(parents=True, exist_ok=True)

# ============================================================
# REPRODUCIBILIDAD
# ============================================================
np.random.seed(42)
plt.close("all")

# ============================================================
# PARÁMETROS "VERDADEROS" DEL EXPERIMENTO
# ============================================================
r0_true     = 52.3                # cm
phi_true    = 50.0                # grados
theta2_true = phi_true
theta1_true = phi_true - 90.0     # perpendicular a θ2

r1_true = r0_true * np.sin(np.radians(phi_true))
r2_true = r0_true * np.cos(np.radians(phi_true))

v0_true = np.array([r0_true, 0.0])
v1_true = np.array([r1_true * np.cos(np.radians(theta1_true)),
                    r1_true * np.sin(np.radians(theta1_true))])
v2_true = np.array([r2_true * np.cos(np.radians(theta2_true)),
                    r2_true * np.sin(np.radians(theta2_true))])

def medir_vector(c, s_mag=0.2, s_ang=1.0):
    """Devuelve (magnitud, ángulo) con ruido gaussiano."""
    m = np.linalg.norm(c) + np.random.normal(0, s_mag)
    a = np.degrees(np.arctan2(c[1], c[0])) + np.random.normal(0, s_ang)
    return m, a

# ============================================================
# CONFIGURACIÓN → configuracion.txt
# ============================================================
config_txt = (
    "=== CONFIGURACIÓN ===\n"
    f"r0_true      = {r0_true} cm\n"
    f"phi_true     = {phi_true}°\n"
    f"theta1_true  = {theta1_true}°   (perpendicular a θ2)\n"
    f"theta2_true  = {theta2_true}°\n"
    f"r1_true      = {r1_true:.3f} cm\n"
    f"r2_true      = {r2_true:.3f} cm\n"
    f"Verificación r1² + r2² = r0²  →  {np.hypot(r1_true, r2_true):.3f} cm\n"
    f"Ruido magnitud σ = 0.2 cm   |   ruido ángulo σ = 1.0°\n"
    f"Semilla          = 42\n"
    f"Encoding         = utf-8-sig (UTF-8 con BOM)\n"
    f"Modo ASCII       = {SIMBOLOS_ASCII}\n"
)
escribir(OUT / "configuracion.txt", config_txt)

# ============================================================
# BUCLE PRINCIPAL (5 repeticiones)
# ============================================================
resumen = []
lineas_datos = ["=== DATOS EXPERIMENTALES SIMULADOS (5 REPETICIONES) ===\n\n"]

for i in range(1, 6):
    # --- Simulación de impactos ---
    d_init = np.random.normal(v0_true, [0.8, 0.8], (4, 2))
    d_inc  = np.random.normal(v1_true, [0.8, 0.8], (5, 2))
    d_tgt  = np.random.normal(v2_true, [0.8, 0.8], (5, 2))

    c_init, c_inc, c_tgt = d_init.mean(0), d_inc.mean(0), d_tgt.mean(0)

    r0, th0 = medir_vector(c_init); th0 = 0.0
    r1, th1 = medir_vector(c_inc)
    r2, th2 = medir_vector(c_tgt)

    x0, y0 = r0 * np.cos(np.radians(th0)), r0 * np.sin(np.radians(th0))
    x1, y1 = r1 * np.cos(np.radians(th1)), r1 * np.sin(np.radians(th1))
    x2, y2 = r2 * np.cos(np.radians(th2)), r2 * np.sin(np.radians(th2))

    p_final = np.hypot(x1 + x2, y1 + y2)
    err_pct = abs(r0 - p_final) / r0 * 100
    ang_12  = abs(th2 - th1)

    txt = (
        f"--- REPETICIÓN {i} ---\n"
        f"P_inicial    : r = {r0:.2f} cm, θ = {th0:.1f}°, x = {x0:.2f}, y = {y0:.2f}\n"
        f"P_incidente  : r = {r1:.2f} cm, θ = {th1:.1f}°, x = {x1:.2f}, y = {y1:.2f}\n"
        f"P_blanco     : r = {r2:.2f} cm, θ = {th2:.1f}°, x = {x2:.2f}, y = {y2:.2f}\n"
        f"Suma escalar : {r1 + r2:.2f} cm   |   P_final (vector): {p_final:.2f} cm\n"
        f"Error        : |r0 − P_final| / r0 = {err_pct:.2f}%\n"
        f"Ángulo P1↔P2 : {ang_12:.1f}°   (esperado 90°)\n\n"
    )
    lineas_datos.append(txt)
    imprimir(txt)

    resumen.append(dict(
        repeticion=i,
        r0_med=r0, th0_med=th0,
        r1_med=r1, th1_med=th1,
        r2_med=r2, th2_med=th2,
        x1=x1, y1=y1, x2=x2, y2=y2,
        p_final=p_final, error_pct=err_pct, angulo_p1_p2=ang_12,
    ))

    # ---------- GRÁFICAS ----------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Gráfica 1: puntos de impacto
    ax1.scatter(*d_init.T, c='blue',  alpha=0.6, label='P_inicial (4)')
    ax1.scatter(*d_inc.T,  c='red',   alpha=0.6, label='P_incidente (5)')
    ax1.scatter(*d_tgt.T,  c='green', alpha=0.6, label='P_blanco (5)')
    for c, col in [(c_init,'blue'), (c_inc,'red'), (c_tgt,'green')]:
        ax1.scatter(*c, c=col, marker='X', s=120, edgecolors='black')
    ax1.set_title(f'Repetición {i}: Registro en el papel')
    ax1.set_xlabel('x (cm)'); ax1.set_ylabel('y (cm)')
    ax1.axhline(0, color='k', lw=0.5); ax1.axvline(0, color='k', lw=0.5)
    ax1.grid(True, ls='--', alpha=0.5); ax1.legend()

    # Gráfica 2: vectores
    ax2.quiver(0, 0, x0, y0, angles='xy', scale_units='xy', scale=1,
               color='blue', label='P_inicial')
    ax2.quiver(0, 0, x1, y1, angles='xy', scale_units='xy', scale=1,
               color='red',  label='P_incidente')
    ax2.quiver(0, 0, x2, y2, angles='xy', scale_units='xy', scale=1,
               color='green', label='P_blanco')
    ax2.quiver(x1, y1, x2, y2, angles='xy', scale_units='xy', scale=1,
               color='green', alpha=0.3)
    ax2.quiver(x2, y2, x1, y1, angles='xy', scale_units='xy', scale=1,
               color='red',   alpha=0.3)
    ax2.quiver(0, 0, x1 + x2, y1 + y2, angles='xy', scale_units='xy', scale=1,
               color='purple', label='P_final (suma)')
    ax2.set_title(f'Repetición {i}: Suma gráfica de vectores')
    ax2.set_xlabel('x (cm)'); ax2.set_ylabel('y (cm)')
    ax2.axhline(0, color='k', lw=0.5); ax2.axvline(0, color='k', lw=0.5)
    ax2.grid(True, ls='--', alpha=0.5); ax2.legend(loc='best')

    # Límites 1:1 comunes
    px = [0, x0, x1, x2, x1+x2, *d_init[:,0], *d_inc[:,0], *d_tgt[:,0]]
    py = [0, y0, y1, y2, y1+y2, *d_init[:,1], *d_inc[:,1], *d_tgt[:,1]]
    pad = 10
    mnx, mxx = min(px) - pad, max(px) + pad
    mny, mxy = min(py) - pad, max(py) + pad
    rg = max(mxx - mnx, mxy - mny)
    cx, cy = (mxx + mnx) / 2, (mxy + mny) / 2
    for ax in (ax1, ax2):
        ax.set_xlim(cx - rg/2, cx + rg/2)
        ax.set_ylim(cy - rg/2, cy + rg/2)
        ax.set_aspect('equal')

    plt.tight_layout()
    plt.savefig(OUT / f"diagrama_rep_{i}.png", dpi=300, bbox_inches='tight')
    plt.close(fig)

# ============================================================
# DATOS COMPLETOS → datos_5_repeticiones.txt
# ============================================================
escribir(OUT / "datos_5_repeticiones.txt", "".join(lineas_datos))

# ============================================================
# RESUMEN POR REPETICIÓN → resumen.txt (tabulado, legible)
# ============================================================
df = pd.DataFrame(resumen)
cols = ["repeticion", "r0_med", "th0_med", "r1_med", "th1_med",
        "r2_med", "th2_med", "p_final", "error_pct", "angulo_p1_p2"]

resumen_txt  = "=== RESUMEN POR REPETICIÓN ===\n"
resumen_txt += "\t".join(f"{c:>12}" for c in cols) + "\n"
for _, row in df.iterrows():
    resumen_txt += "\t".join(f"{row[c]:>12.4f}" for c in cols) + "\n"
escribir(OUT / "resumen.txt", resumen_txt)

# ============================================================
# MÉTRICAS AGREGADAS → metricas_resumen.txt
# ============================================================
metricas = (
    "=== MÉTRICAS AGREGADAS (5 repeticiones) ===\n"
    f"Error porcentual medio   : {df['error_pct'].mean():.3f} % "
    f"± {df['error_pct'].std(ddof=1):.3f}\n"
    f"Ángulo medio P1↔P2       : {df['angulo_p1_p2'].mean():.2f}° "
    f"± {df['angulo_p1_p2'].std(ddof=1):.2f}   (esperado 90°)\n"
    f"Error máximo / mínimo    : {df['error_pct'].max():.3f} % / "
    f"{df['error_pct'].min():.3f} %\n"
    f"P_final medio            : {df['p_final'].mean():.3f} cm "
    f"± {df['p_final'].std(ddof=1):.3f}\n"
    f"Desviación media |r0 − P_final| : "
    f"{(df['r0_med'] - df['p_final']).abs().mean():.3f} cm\n"
)
escribir(OUT / "metricas_resumen.txt", metricas)

imprimir(f"\n[OK] Resultados guardados en: {OUT}\n")