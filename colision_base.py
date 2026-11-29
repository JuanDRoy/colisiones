import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# 1. CONFIGURACIÓN DE LA SIMULACIÓN
np.random.seed(42)  # Semilla para que los datos sean reproducibles

# Parámetros teóricos reales (ocultos para el estudiante)
r0_true = 52.3  # cm (Magnitud de P_inicial)
phi_true = 50.0 # grados (Ángulo de dispersión del balín blanco)
theta2_true = phi_true
theta1_true = phi_true - 90.0 # En colisión elástica de masas iguales, el ángulo entre ellos es 90°

# Cálculo de las magnitudes teóricas usando conservación (P ∝ r)
r1_true = r0_true * np.sin(np.radians(phi_true))
r2_true = r0_true * np.cos(np.radians(phi_true))

# Coordenadas teóricas (x, y) en cm
v0_true = np.array([r0_true, 0])
v1_true = np.array([r1_true * np.cos(np.radians(theta1_true)), r1_true * np.sin(np.radians(theta1_true))])
v2_true = np.array([r2_true * np.cos(np.radians(theta2_true)), r2_true * np.sin(np.radians(theta2_true))])


# 2. SIMULACIÓN DE LOS DATOS EXPERIMENTALES
# Dispersión de los impactos en el papel (desviación estándar de 0.8 cm)
# lanzamientos sin balín blanco
drops_init = np.random.normal(loc=v0_true, scale=[0.8, 0.8], size=(4, 2))

# Fase B: 5 choques válidos
drops_inc = np.random.normal(loc=v1_true, scale=[0.8, 0.8], size=(5, 2))
drops_target = np.random.normal(loc=v2_true, scale=[0.8, 0.8], size=(5, 2))

# Cálculo de los centroides (promedio de los puntos)
centroid_init = np.mean(drops_init, axis=0)
centroid_inc = np.mean(drops_inc, axis=0)
centroid_target = np.mean(drops_target, axis=0)

# Simulación de la medición con regla y transportador (añadimos error de lectura)
def medir_vector(centroid, true_theta):
    magnitud = np.linalg.norm(centroid) + np.random.normal(0, 0.2) # Error de regla ±0.2cm
    angulo = np.degrees(np.arctan2(centroid[1], centroid[0])) + np.random.normal(0, 1.0) # Error de transportador ±1°
    return magnitud, angulo

r0_meas, th0_meas = medir_vector(centroid_init, 0)
r1_meas, th1_meas = medir_vector(centroid_inc, theta1_true)
r2_meas, th2_meas = medir_vector(centroid_target, theta2_true)

# Corrección para que P_inicial esté exactamente en 0°
th0_meas = 0.0 

# 3. CÁLCULOS Y TABLAS 

def componentes(r, theta):
    x = r * np.cos(np.radians(theta))
    y = r * np.sin(np.radians(theta))
    return x, y

x0, y0 = componentes(r0_meas, th0_meas)
x1, y1 = componentes(r1_meas, th1_meas)
x2, y2 = componentes(r2_meas, th2_meas)

tabla1 = pd.DataFrame({
    "Vector": ["P_inicial", "P_incidente (después)", "P_blanco (después)"],
    "Magnitud r (cm)": [round(r0_meas, 1), round(r1_meas, 1), round(r2_meas, 1)],
    "Ángulo θ (°)": [round(th0_meas, 1), round(th1_meas, 1), round(th2_meas, 1)],
    "Componente x (cm)": [round(x0, 2), round(x1, 2), round(x2, 2)],
    "Componente y (cm)": [round(y0, 2), round(y1, 2), round(y2, 2)]
})

# Tabla 2
suma_escalar = r1_meas + r2_meas
p_final_analitico = np.sqrt((x1 + x2)**2 + (y1 + y2)**2)
# La suma gráfica tiene un pequeño error humano al trazar el paralelogramo
p_final_grafico = p_final_analitico + np.random.normal(0, 0.4) 
error_porcentual = abs(r0_meas - p_final_analitico) / r0_meas * 100
angulo_entre_p1_p2 = abs(th2_meas - th1_meas)

tabla2 = pd.DataFrame({
    "Suma Escalar (cm)": [round(suma_escalar, 1)],
    "P_final Gráfico (cm)": [round(p_final_grafico, 1)],
    "P_final Analítico (cm)": [round(p_final_analitico, 2)],
    "Error Porcentual (%)": [round(error_porcentual, 2)],
    "Ángulo entre P1 y P2 (°)": [round(angulo_entre_p1_p2, 1)]
})

print("--- TABLA 1: REGISTRO DE DATOS ---")
print(tabla1.to_markdown(index=False))
print("\n--- TABLA 2: RESULTADOS ---")
print(tabla2.to_markdown(index=False))


# 4. GENERACIÓN DE GRÁFICAS (Para el informe)
plt.figure(figsize=(12, 5))

# Gráfica 1: Puntos de impacto en el papel
plt.subplot(1, 2, 1)
plt.scatter(drops_init[:, 0], drops_init[:, 1], c='blue', label='P_inicial (4 tiros)', alpha=0.6)
plt.scatter(drops_inc[:, 0], drops_inc[:, 1], c='red', label='P_incidente (5 tiros)', alpha=0.6)
plt.scatter(drops_target[:, 0], drops_target[:, 1], c='green', label='P_blanco (5 tiros)', alpha=0.6)

# Marcar centroides
plt.scatter(*centroid_init, c='blue', marker='X', s=100, edgecolors='black')
plt.scatter(*centroid_inc, c='red', marker='X', s=100, edgecolors='black')
plt.scatter(*centroid_target, c='green', marker='X', s=100, edgecolors='black')

plt.title('Registro en el papel (Puntos y Centroides)')
plt.xlabel('x (cm)')
plt.ylabel('y (cm)')
plt.axhline(0, color='black', linewidth=0.5)
plt.axvline(0, color='black', linewidth=0.5)
plt.grid(True, linestyle='--', alpha=0.5)
plt.legend()
plt.axis('equal')

# Gráfica 2: Diagrama Vectorial
plt.subplot(1, 2, 2)
plt.quiver(0, 0, x0, y0, angles='xy', scale_units='xy', scale=1, color='blue', label='P_inicial')
plt.quiver(0, 0, x1, y1, angles='xy', scale_units='xy', scale=1, color='red', label='P_incidente')
plt.quiver(0, 0, x2, y2, angles='xy', scale_units='xy', scale=1, color='green', label='P_blanco')

# Suma gráfica (paralelogramo)
plt.quiver(x1, y1, x2, y2, angles='xy', scale_units='xy', scale=1, color='green', alpha=0.3, linestyle='--')
plt.quiver(x2, y2, x1, y1, angles='xy', scale_units='xy', scale=1, color='red', alpha=0.3, linestyle='--')

# Vector resultante
plt.quiver(0, 0, x1+x2, y1+y2, angles='xy', scale_units='xy', scale=1, color='purple', label='P_final (suma)')

plt.title('Suma Gráfica de Vectores')
plt.xlabel('x (cm)')
plt.ylabel('y (cm)')
plt.axhline(0, color='black', linewidth=0.5)
plt.axvline(0, color='black', linewidth=0.5)
plt.grid(True, linestyle='--', alpha=0.5)
plt.legend(loc='upper right')
plt.axis('equal')

plt.tight_layout()
plt.show()