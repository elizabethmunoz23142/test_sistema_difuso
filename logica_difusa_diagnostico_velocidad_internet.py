import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt


velocidad = ctrl.Antecedent(np.arange(0, 101, 1), 'velocidad')
latencia = ctrl.Antecedent(np.arange(0, 201, 1), 'latencia')
perdida = ctrl.Antecedent(np.arange(0, 21, 1), 'perdida')

diagnostico = ctrl.Consequent(np.arange(0, 101, 1), 'diagnostico')

# --- Funciones
velocidad['lenta'] = fuzz.trapmf(velocidad.universe, [0, 0, 10, 25])
velocidad['normal'] = fuzz.trapmf(velocidad.universe, [15, 30, 60, 75])
velocidad['rapida'] = fuzz.trapmf(velocidad.universe, [65, 85, 100, 100])

latencia['baja'] = fuzz.trapmf(latencia.universe, [0, 0, 20, 60])
latencia['media'] = fuzz.trapmf(latencia.universe, [40, 70, 110, 140])
latencia['alta'] = fuzz.trapmf(latencia.universe, [120, 160, 200, 200])

perdida['nula'] = fuzz.trapmf(perdida.universe, [0, 0, 0.5, 2])
perdida['leve'] = fuzz.trapmf(perdida.universe, [1, 3, 7, 12])
perdida['grave'] = fuzz.trapmf(perdida.universe, [10, 15, 20, 20])

diagnostico['lento'] = fuzz.trapmf(diagnostico.universe, [0, 0, 20, 45])
diagnostico['normal'] = fuzz.trapmf(diagnostico.universe, [35, 50, 60, 75])
diagnostico['rapido'] = fuzz.trapmf(diagnostico.universe, [65, 80, 100, 100])

# --- Reglas
reglas = [
    ctrl.Rule(velocidad['lenta'] | latencia['alta'] | perdida['grave'], diagnostico['lento']),
    ctrl.Rule(velocidad['normal'] & latencia['media'] & perdida['leve'], diagnostico['normal']),
    ctrl.Rule(velocidad['rapida'] & latencia['baja'] & perdida['nula'], diagnostico['rapido']),
    ctrl.Rule(velocidad['rapida'] & perdida['leve'], diagnostico['normal']),
    ctrl.Rule(velocidad['normal'] & latencia['baja'] & perdida['nula'], diagnostico['normal'])
]

sistema_ctrl = ctrl.ControlSystem(reglas)
sistema = ctrl.ControlSystemSimulation(sistema_ctrl)


def diagnosticar():
    try:
        vel = float(entrada_velocidad.get())
        lat = float(entrada_latencia.get())
        per = float(entrada_perdida.get())

        sistema.input['velocidad'] = vel
        sistema.input['latencia'] = lat
        sistema.input['perdida'] = per
        sistema.compute()

        resultado = sistema.output['diagnostico']

        if resultado < 40:
            texto = "Internet LENTO"
        elif resultado < 70:
            texto = "Internet NORMAL"
        else:
            texto = "Internet RÁPIDO"

        text_area.delete("1.0", tk.END)
        text_area.insert(tk.END, f"Entrada:\n")
        text_area.insert(tk.END, f"- Velocidad: {vel} Mbps\n")
        text_area.insert(tk.END, f"- Latencia: {lat} ms\n")
        text_area.insert(tk.END, f"- Pérdida: {per} %\n\n")
        text_area.insert(tk.END, f"Diagnóstico: {texto}\n")
        text_area.insert(tk.END, f"(Valor difuso: {resultado:.2f})\n")

        # Mostrar gráficas
        velocidad.view()
        latencia.view()
        perdida.view()   
        diagnostico.view(sim=sistema)
        plt.show()


    except Exception as e:
        messagebox.showerror("Error", f"Entrada inválida: {e}")

def limpiar():
    entrada_velocidad.delete(0, tk.END)
    entrada_latencia.delete(0, tk.END)
    entrada_perdida.delete(0, tk.END)
    text_area.delete("1.0", tk.END)

# --- Interfaz gráfica ---
root = tk.Tk()
root.title("Diagnóstico Difuso de Velocidad de Internet")
root.geometry("850x400")

frame_izq = tk.Frame(root)
frame_izq.pack(side="left", padx=20, pady=20)

frame_der = tk.Frame(root)
frame_der.pack(side="right", padx=20, pady=20, fill="both", expand=True)

# Entradas
tk.Label(frame_izq, text="Velocidad (Mbps):").grid(row=0, column=0, sticky="w")
entrada_velocidad = ttk.Entry(frame_izq)
entrada_velocidad.grid(row=0, column=1)

tk.Label(frame_izq, text="Latencia (ms):").grid(row=1, column=0, sticky="w")
entrada_latencia = ttk.Entry(frame_izq)
entrada_latencia.grid(row=1, column=1)

tk.Label(frame_izq, text="Pérdida (%) :").grid(row=2, column=0, sticky="w")
entrada_perdida = ttk.Entry(frame_izq)
entrada_perdida.grid(row=2, column=1)

# Botones
ttk.Button(frame_izq, text="Diagnosticar", command=diagnosticar).grid(row=3, column=0, pady=10)
ttk.Button(frame_izq, text="Limpiar", command=limpiar).grid(row=3, column=1, pady=10)

# Área de resultados
tk.Label(frame_der, text="Reglas activadas y diagnóstico:").pack(anchor="w")
text_area = tk.Text(frame_der, width=50, height=20)
text_area.pack(fill="both", expand=True)

root.mainloop()
