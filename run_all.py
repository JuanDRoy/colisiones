import subprocess
import sys
from pathlib import Path

script_dir = Path(__file__).resolve().parent

scripts = [
    "opcion_01_momento_vectorial.py",
    "opcion_02_elasticas_inelasticas.py",
    "opcion_03_pendulo_balistico.py",
    "opcion_04_billar_rotacion.py",
]

print("Iniciando compilacion de todas las simulaciones...\n")

for script in scripts:
    print(f"Ejecutando {script}...")
    resultado = subprocess.run([sys.executable, str(script_dir / script)])
    if resultado.returncode != 0:
        print(f"Error al ejecutar {script}. Abortando.")
        sys.exit(1)

print("\nTodas las simulaciones se han ejecutado correctamente.")
print("Revisa la carpeta 'resultados/' para ver los datos y graficas.")