from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SIMBOLOS_ASCII = False
_REEMPLAZOS = {
    "θ": "theta", "φ": "phi", "σ": "sigma", "μ": "mu", "β": "beta",
    "ω": "omega", "τ": "tau", "Δ": "Delta", "ρ": "rho",
    "°": "deg", "²": "^2", "³": "^3", "±": "+/-", "·": "*",
    "→": "->", "≈": "~=", "−": "-",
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

OUT = Path(__file__).resolve().parent / "resultados" / "opcion_04_billar_rotacion"
OUT.mkdir(parents=True, exist_ok=True)

np.random.seed(42)

# Parametros fisicos
m  = 0.170       # kg (bola de billar)
R  = 0.028575    # m (radio, 57.15 mm diametro)
I  = 0.4 * m * R**2
v0 = 2.0         # m/s
e_n = 0.95

mu_vals   = [0.0, 0.05, 0.10, 0.20, 0.30]
betas_deg = [0, 10, 20, 30, 40, 50, 60, 70, 80]
N_REP     = 5
sigma_v   = 0.02   # m/s
sigma_w   = 0.5    # rad/s

# ------------------------------------------------------------------
# Colision con friccion tangencial
# ------------------------------------------------------------------
def collide_billiards(v1, v2, w1, w2, n_hat, e, mu):
    """Colision 2D de dos esferas iguales con impulso normal + tangencial."""
    t_hat = np.array([-n_hat[1], n_hat[0]])

    v_rel = v1 - v2
    v_rel_n = float(np.dot(v_rel, n_hat))

    # Posicion del punto de contacto relativa a cada centro
    r1_c = R * n_hat
    r2_c = -R * n_hat

    def w_cross(w_, r_):
        # w z_hat x r en 2D
        return np.array([-w_ * r_[1], w_ * r_[0]])

    v_slip = (v1 + w_cross(w1, r1_c)) - (v2 + w_cross(w2, r2_c))
    v_slip_t = float(np.dot(v_slip, t_hat))

    # Normal
    m_eff_n = m / 2.0
    J_n = -(1.0 + e) * m_eff_n * v_rel_n

    # Tangencial
    inv_m_eff_t = 7.0 / m
    m_eff_t = 1.0 / inv_m_eff_t
    J_t_stick = -m_eff_t * v_slip_t
    J_t_max   = mu * abs(J_n)
    if abs(J_t_stick) <= J_t_max:
        J_t = J_t_stick
        modo = "sticking"
    else:
        J_t = np.sign(J_t_stick) * J_t_max
        modo = "sliding"

    J = J_n * n_hat + J_t * t_hat

    v1_p = v1 + J / m
    v2_p = v2 - J / m

    def cross_z(r_, F_):
        return r_[0] * F_[1] - r_[1] * F_[0]

    tau1 = cross_z(r1_c,  J)
    tau2 = cross_z(r2_c, -J)
    w1_p = w1 + tau1 / I
    w2_p = w2 + tau2 / I

    return dict(v1_p=v1_p, v2_p=v2_p, w1_p=w1_p, w2_p=w2_p,
                J_n=J_n, J_t=J_t, modo=modo, n_hat=n_hat)

def cross_z2(a, b):
    return a[0] * b[1] - a[1] * b[0]

def L_total(v1_, v2_, w1_, w2_, r1_, r2_):
    return m * cross_z2(r1_, v1_) + m * cross_z2(r2_, v2_) + I * (w1_ + w2_)

# ------------------------------------------------------------------
# Configuracion
# ------------------------------------------------------------------
escribir(OUT / "configuracion.txt", (
    "CONFIGURACION - Billar 2D con rotacion y friccion\n"
    f"m = {m} kg, R = {R} m, I = 2/5 m R^2 = {I:.4e} kg·m^2\n"
    f"v0 = {v0} m/s (bola 1 en +x, bola 2 en reposo)\n"
    f"e (rest. normal) = {e_n}\n"
    f"mu_bola: {mu_vals}\n"
    f"beta: {betas_deg} grados\n"
    f"N_REP = {N_REP}, sigma_v = {sigma_v} m/s, sigma_w = {sigma_w} rad/s\n"
    f"Semilla = 42\n\n"
    "MODELO DE IMPULSO\n"
    "  n = (cos b, sin b)        linea de centros\n"
    "  t = (-sin b, cos b)       tangente\n"
    "  r1c = R n, r2c = -R n     contacto relativo a cada centro\n"
    "  vslip = (v1 + w1 x r1c) - (v2 + w2 x r2c)\n"
    "  Jn = -(1+e) * (m/2) * (v1-v2).n\n"
    "  Jt = stick si |Jt_stick| <= mu|Jn|, sliding si no\n"
    "  m_eff_t = m/7             para esferas iguales\n"
    "  v' = v + J/m, w' = w + (r x J)/I\n"
))

# ------------------------------------------------------------------
# Bucle principal
# ------------------------------------------------------------------
filas = []
lineas = ["BILLAR 2D - barrido beta x mu (5 repeticiones por celda)\n\n"]

for beta_deg in betas_deg:
    beta = np.radians(beta_deg)
    n_hat = np.array([np.cos(beta), np.sin(beta)])

    lineas.append(f"===== beta = {beta_deg}° =====\n")
    for mu in mu_vals:
        v1 = np.array([v0, 0.0])
        v2 = np.zeros(2)
        res = collide_billiards(v1, v2, 0.0, 0.0, n_hat, e_n, mu)

        v1_p = res["v1_p"]; v2_p = res["v2_p"]
        w1_p = res["w1_p"]; w2_p = res["w2_p"]

        theta2 = np.degrees(np.arctan2(v2_p[1], v2_p[0]))
        E_in  = 0.5 * m * np.dot(v1, v1)
        E_out = (0.5 * m * np.dot(v1_p, v1_p) + 0.5 * m * np.dot(v2_p, v2_p)
                 + 0.5 * I * (w1_p**2 + w2_p**2))
        E_loss_pct = (E_in - E_out) / E_in * 100

        r1 = np.zeros(2)
        r2 = 2.0 * R * n_hat
        L_in  = L_total(v1, v2, 0.0, 0.0, r1, r2)
        L_out = L_total(v1_p, v2_p, w1_p, w2_p, r1, r2)

        # 5 repeticiones con ruido
        theta2_r, w2_r, E_loss_r, L_out_r = [], [], [], []
        for _ in range(N_REP):
            v1_m = v1_p + np.random.normal(0, sigma_v, 2)
            v2_m = v2_p + np.random.normal(0, sigma_v, 2)
            w1_m = w1_p + np.random.normal(0, sigma_w)
            w2_m = w2_p + np.random.normal(0, sigma_w)

            theta2_r.append(np.degrees(np.arctan2(v2_m[1], v2_m[0])))
            w2_r.append(w2_m)
            E_out_m = (0.5 * m * np.dot(v1_m, v1_m) + 0.5 * m * np.dot(v2_m, v2_m)
                       + 0.5 * I * (w1_m**2 + w2_m**2))
            E_loss_r.append((E_in - E_out_m) / E_in * 100)
            L_out_r.append(L_total(v1_m, v2_m, w1_m, w2_m, r1, r2))

        filas.append(dict(
            beta_deg=beta_deg, mu=mu, modo=res["modo"],
            theta2_ideal=theta2,
            theta2_mean=float(np.mean(theta2_r)),
            theta2_std=float(np.std(theta2_r, ddof=1)),
            w2_ideal=float(w2_p),
            w2_mean=float(np.mean(w2_r)),
            w2_std=float(np.std(w2_r, ddof=1)),
            E_loss_ideal_pct=float(E_loss_pct),
            E_loss_mean_pct=float(np.mean(E_loss_r)),
            E_loss_std_pct=float(np.std(E_loss_r, ddof=1)),
            L_in=float(L_in),
            L_out_ideal=float(L_out),
            L_out_mean=float(np.mean(L_out_r)),
            L_out_std=float(np.std(L_out_r, ddof=1)),
        ))

        lineas.append(f"  mu={mu:.2f} [{res['modo']:8s}]  "
                      f"theta2={theta2:+7.3f}°  "
                      f"w2={float(w2_p):+8.4f} rad/s  "
                      f"E_loss={E_loss_pct:6.3f}%  "
                      f"dL={float(L_out - L_in):+.2e}\n")
    lineas.append("\n")

escribir(OUT / "datos_beta_mu.txt", "".join(lineas))

# ------------------------------------------------------------------
# Tabla tabulada + metricas agregadas
# ------------------------------------------------------------------
df = pd.DataFrame(filas)

resumen = "RESUMEN IDEAL POR (beta, mu)\n"
resumen += ("beta_deg\tmu\tmodo\t\ttheta2_ideal\tw2_ideal\tE_loss_ideal_pct\tL_out_ideal\n")
for _, r in df.iterrows():
    resumen += (f"{r['beta_deg']:>3d}\t{r['mu']:.2f}\t{r['modo']:8s}\t"
                f"{r['theta2_ideal']:>10.3f}\t{r['w2_ideal']:>10.4f}\t"
                f"{r['E_loss_ideal_pct']:>10.4f}\t{r['L_out_ideal']:>+12.3e}\n")
escribir(OUT / "resumen.txt", resumen)

agg = df.groupby(['beta_deg', 'mu']).agg(
    theta2_mean=('theta2_mean', 'mean'),
    theta2_std=('theta2_std', 'mean'),
    w2_mean=('w2_mean', 'mean'),
    w2_std=('w2_std', 'mean'),
    E_loss_mean=('E_loss_mean_pct', 'mean'),
    E_loss_std=('E_loss_std_pct', 'mean'),
    L_out_mean=('L_out_mean', 'mean'),
    L_out_std=('L_out_std', 'mean'),
).reset_index()

txt = "METRICAS AGREGADAS (mean +/- std de las 5 reps por celda)\n\n"
txt += "beta\tmu\ttheta2_mean+/-std\tw2_mean+/-std\t\tE_loss_mean+/-std\t\tL_out_mean+/-std\n"
for _, r in agg.iterrows():
    txt += (f"{r['beta_deg']:>3.0f}\t{r['mu']:.2f}\t"
            f"{r['theta2_mean']:>+7.3f} +/- {r['theta2_std']:>4.2f}\t"
            f"{r['w2_mean']:>+8.4f} +/- {r['w2_std']:>5.3f}\t"
            f"{r['E_loss_mean']:>6.3f} +/- {r['E_loss_std']:>4.2f} %\t"
            f"{r['L_out_mean']:>+10.3e} +/- {r['L_out_std']:>2.2e}\n")

# Interpretacion resumida
modos_por_mu = df.groupby('mu')['modo'].unique().to_dict()
txt += "\nInterpretacion:\n"
txt += "  L_in = 0 para todas las celdas (r1=0, v2=0)\n"
txt += "  L_out debe ser ~ 0 (dentro del ruido) en todas las celdas\n"
for mu in mu_vals:
    modos = modos_por_mu.get(mu, [])
    txt += f"  mu = {mu:.2f}: modos observados = {list(modos)}\n"
escribir(OUT / "metricas_resumen.txt", txt)

# ------------------------------------------------------------------
# Esquema del setup
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 8))
n30 = np.array([np.cos(np.radians(30)), np.sin(np.radians(30))])
pos2 = 2 * R * n30
# Bolas en el momento del choque (exageradas para visibilidad)
scale = 30
ax.add_patch(plt.Circle((0, 0), R*scale, color='blue', alpha=0.35, ec='blue', lw=2))
ax.add_patch(plt.Circle(pos2, R*scale, color='red', alpha=0.35, ec='red', lw=2))
# Vector velocidad inicial
ax.annotate('', xy=(R*scale*0.7, 0), xytext=(-R*scale*2, 0),
            arrowprops=dict(arrowstyle='->', color='blue', lw=2))
ax.text(-R*scale*1.5, R*scale*0.15, 'v0', color='blue', fontsize=12)
# Linea de centros
ax.plot([0, pos2[0]], [0, pos2[1]], 'k--', lw=1)
ax.text(pos2[0]*0.5, pos2[1]*0.5 + R*scale*0.3, 'linea de centros', fontsize=10)
# Angulo beta
import matplotlib.patches as mpatches
arc = mpatches.Arc((0, 0), 6*R*scale, 6*R*scale, angle=0, theta1=0, theta2=30)
ax.add_patch(arc)
ax.text(3.5*R*scale, 0.6*R*scale, 'beta = 30°', fontsize=11)
ax.set_xlim(-3*R*scale, 4*R*scale)
ax.set_ylim(-2*R*scale, 3*R*scale)
ax.set_aspect('equal'); ax.axis('off')
ax.set_title('Setup: bola 1 -> bola 2, linea de centros a angulo beta')
plt.tight_layout()
plt.savefig(OUT / "esquema_setup.png", dpi=200, bbox_inches='tight')
plt.close(fig)

# ------------------------------------------------------------------
# Grafica 1: desviacion de bola 2 vs beta, por mu
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 6))
ax.plot(betas_deg, betas_deg, 'k--', lw=1, label='sin friccion (theta2 = beta)')
cmap = plt.cm.viridis(np.linspace(0.1, 0.9, len(mu_vals)))
for color, mu in zip(cmap, mu_vals):
    sub = agg[agg['mu'] == mu].sort_values('beta_deg')
    ax.errorbar(sub['beta_deg'], sub['theta2_mean'], yerr=sub['theta2_std'],
                fmt='o-', color=color, capsize=4, ms=6, label=f'mu = {mu:.2f}')
ax.set_xlabel('beta (°)')
ax.set_ylabel('theta2 de bola 2 (°)')
ax.set_title('Desviacion de bola 2 vs angulo de la linea de centros')
ax.grid(True, alpha=0.3); ax.legend()
ax.set_aspect('equal')
plt.tight_layout()
plt.savefig(OUT / "grafica_desviacion.png", dpi=200, bbox_inches='tight')
plt.close(fig)

# ------------------------------------------------------------------
# Grafica 2: spin w2 vs beta, por mu
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 6))
for color, mu in zip(cmap, mu_vals):
    sub = agg[agg['mu'] == mu].sort_values('beta_deg')
    ax.errorbar(sub['beta_deg'], sub['w2_mean'], yerr=sub['w2_std'],
                fmt='o-', color=color, capsize=4, ms=6, label=f'mu = {mu:.2f}')
ax.set_xlabel('beta (°)')
ax.set_ylabel('omega2 de bola 2 (rad/s)')
ax.set_title('Spin generado en bola 2 vs angulo de la linea de centros')
ax.grid(True, alpha=0.3); ax.legend()
plt.tight_layout()
plt.savefig(OUT / "grafica_spin.png", dpi=200, bbox_inches='tight')
plt.close(fig)

# ------------------------------------------------------------------
# Grafica 3: energia perdida vs beta, por mu
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 6))
for color, mu in zip(cmap, mu_vals):
    sub = agg[agg['mu'] == mu].sort_values('beta_deg')
    ax.errorbar(sub['beta_deg'], sub['E_loss_mean'], yerr=sub['E_loss_std'],
                fmt='o-', color=color, capsize=4, ms=6, label=f'mu = {mu:.2f}')
ax.set_xlabel('beta (°)')
ax.set_ylabel('Perdida de energia (%)')
ax.set_title('Energia disipada vs angulo (e=0.95, friccion adicional)')
ax.grid(True, alpha=0.3); ax.legend()
plt.tight_layout()
plt.savefig(OUT / "grafica_energia.png", dpi=200, bbox_inches='tight')
plt.close(fig)

# ------------------------------------------------------------------
# Grafica 4: L_out (deberia ser ~0) vs beta, por mu
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 6))
for color, mu in zip(cmap, mu_vals):
    sub = agg[agg['mu'] == mu].sort_values('beta_deg')
    ax.errorbar(sub['beta_deg'], sub['L_out_mean'], yerr=sub['L_out_std'],
                fmt='o-', color=color, capsize=4, ms=6, label=f'mu = {mu:.2f}')
ax.axhline(0, color='k', lw=0.5, ls='--')
ax.set_xlabel('beta (°)')
ax.set_ylabel('L_out (kg·m²/s)')
ax.set_title('Momento angular medido post-colision (deberia ser 0)')
ax.grid(True, alpha=0.3); ax.legend()
plt.tight_layout()
plt.savefig(OUT / "grafica_L_conservacion.png", dpi=200, bbox_inches='tight')
plt.close(fig)

# ------------------------------------------------------------------
# Trayectoria ejemplo: beta = 30, mu = 0.10
# ------------------------------------------------------------------
beta_plot = 30
mu_plot   = 0.10
n_plot = np.array([np.cos(np.radians(beta_plot)), np.sin(np.radians(beta_plot))])

res_plot = collide_billiards(np.array([v0, 0.0]), np.zeros(2), 0.0, 0.0,
                             n_plot, e_n, mu_plot)
v1_p = res_plot["v1_p"]; v2_p = res_plot["v2_p"]
pos1_0 = np.zeros(2)
pos2_0 = 2 * R * n_plot

def trayecto_recto(p0, v, tmax=0.5, mu_cloth=0.02, N=200):
    """Movimiento recto con desaceleracion por friccion con el pano."""
    t = np.linspace(0, tmax, N)
    speed = np.linalg.norm(v)
    if speed < 1e-9:
        return np.tile(p0, (N, 1)), t
    g = 9.81
    a_dec = mu_cloth * g
    t_stop = speed / a_dec
    s = np.where(t < t_stop, speed*t - 0.5*a_dec*t**2, speed**2/(2*a_dec))
    unit = v / speed
    pos = p0 + np.outer(s, unit)
    return pos, t

traj1, _ = trayecto_recto(pos1_0, v1_p)
traj2, _ = trayecto_recto(pos2_0, v2_p)

fig, ax = plt.subplots(figsize=(10, 8))
ax.annotate('', xy=(0, 0), xytext=(-0.20, 0),
            arrowprops=dict(arrowstyle='->', color='blue', lw=2, alpha=0.6))
ax.text(-0.18, 0.02, 'v0', color='blue', fontsize=11)

ax.plot(0, 0, 'o', color='blue', ms=14, alpha=0.7, label='bola 1 (contacto)')
ax.plot(pos2_0[0], pos2_0[1], 'o', color='red', ms=14, alpha=0.7, label='bola 2 (contacto)')

ax.plot(traj1[:, 0], traj1[:, 1], 'b-', lw=1.8, label='bola 1 (despues)')
ax.plot(traj2[:, 0], traj2[:, 1], 'r-', lw=1.8, label='bola 2 (despues)')

ax.plot([0, pos2_0[0]], [0, pos2_0[1]], 'k:', lw=1, alpha=0.5, label='linea de centros')

ax.set_xlabel('x (m)'); ax.set_ylabel('y (m)')
ax.set_title(f'Trayectoria post-colision  (beta={beta_plot}°, mu={mu_plot}, '
             f'modo={res_plot["modo"]})')
ax.set_aspect('equal'); ax.grid(True, alpha=0.3); ax.legend()
plt.tight_layout()
plt.savefig(OUT / "trayectoria_beta30_mu010.png", dpi=200, bbox_inches='tight')
plt.close(fig)

print(f"Resultados en: {OUT}")