import tkinter as tk
from tkinter import filedialog
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime
import numpy as np

from src.run_model import run_model

def selecionar_arquivo(entry, filetypes=None):
    caminho = filedialog.askopenfilename(filetypes=filetypes)
    if caminho:
        entry.delete(0, tk.END)
        entry.insert(0, caminho)

def executar_modelo():
    try:
        caminho_dados = entry_caminho.get()
        caminho_modelo = entry_modelo.get()
        caminho_normalizacao = entry_normalizacao.get()

        data_min = entry_data_min.get()
        data_max = entry_data_max.get()
        ganho = entry_ganho.get()
        considerar_ganho = bool(var_ganho.get())

        if ganho.strip() == "":
            ganho = None
        else:
            ganho = float(ganho)

        df_resultado = run_model(
            caminho_dados,
            caminho_modelo,
            caminho_normalizacao,
            data_min=data_min,
            data_max=data_max,
            ganho=ganho,
            considerar_ganho=considerar_ganho
        )

        fig.clear()
        ax = fig.add_subplot(111)
        ax.plot(df_resultado['Data'], df_resultado['Previsao'], marker='o', color='blue')
        ax.set_title("Previsão do Modelo")
        ax.set_xlabel("Data")
        ax.set_ylabel("Previsão")
        fig.autofmt_xdate()
        canvas.draw()

        text_saida.delete(1.0, tk.END)
        text_saida.insert(tk.END, "Previsão plotada com sucesso!\n")
        text_saida.insert(tk.END, f"Arquivo: {caminho_dados}\nModelo: {caminho_modelo}\nNormalização: {caminho_normalizacao}")

    except Exception as e:
        text_saida.delete(1.0, tk.END)
        text_saida.insert(tk.END, f"Erro: {str(e)}")

# ==== INTERFACE ====
root = tk.Tk()
root.title("Plotar Gráfico com Modelo")
root.geometry("1000x600")

# === GRÁFICO ===
frame_plot = tk.Frame(root)
frame_plot.pack(pady=5)

fig = plt.Figure(figsize=(9, 2), dpi=100)
canvas = FigureCanvasTkAgg(fig, master=frame_plot)
canvas.get_tk_widget().pack()

# === CAMPOS ===
frame_form = tk.Frame(root)
frame_form.pack(pady=5)

# Caminho do Arquivo
tk.Label(frame_form, text="Caminho do Arquivo:").grid(row=0, column=0, sticky='w')
entry_caminho = tk.Entry(frame_form, width=70)
entry_caminho.grid(row=0, column=1, padx=5)
tk.Button(frame_form, text="Selecionar", command=lambda: selecionar_arquivo(entry_caminho, filetypes=[("Planilhas Excel", "*.xlsx")])).grid(row=0, column=2)

# Caminho do Modelo
tk.Label(frame_form, text="Caminho do Modelo:").grid(row=1, column=0, sticky='w')
entry_modelo = tk.Entry(frame_form, width=70)
entry_modelo.grid(row=1, column=1, padx=5)
tk.Button(frame_form, text="Selecionar", command=lambda: selecionar_arquivo(entry_modelo, filetypes=[("Modelos HDF5", "*.h5")])).grid(row=1, column=2)

# Caminho da Normalização
tk.Label(frame_form, text="Caminho da Normalização:").grid(row=2, column=0, sticky='w')
entry_normalizacao = tk.Entry(frame_form, width=70)
entry_normalizacao.grid(row=2, column=1, padx=5)
tk.Button(frame_form, text="Selecionar", command=lambda: selecionar_arquivo(entry_normalizacao, filetypes=[("Pickle Files", "*.pkl")])).grid(row=2, column=2)

# Data Min
tk.Label(frame_form, text="Data Min (dd/mm/yyyy):").grid(row=3, column=0, sticky='w')
entry_data_min = tk.Entry(frame_form, width=15)
entry_data_min.grid(row=3, column=1, sticky='w')
entry_data_min.insert(0, "")

# Data Max
tk.Label(frame_form, text="Data Max (dd/mm/yyyy):").grid(row=3, column=1, padx=(140, 0))
entry_data_max = tk.Entry(frame_form, width=15)
entry_data_max.grid(row=3, column=1, sticky='e')
entry_data_max.insert(0, "")

# Ganho
tk.Label(frame_form, text="Ganho (0 - 20):").grid(row=4, column=0, sticky='w')
entry_ganho = tk.Entry(frame_form, width=10)
entry_ganho.grid(row=4, column=1, sticky='w')

# Checkbox
var_ganho = tk.IntVar()
check_ganho = tk.Checkbutton(frame_form, text="Considerar Ganho", variable=var_ganho)
check_ganho.grid(row=4, column=1, sticky='e', padx=(0, 80))

# === BOTÃO ===
frame_botao = tk.Frame(root)
frame_botao.pack(pady=5)
tk.Button(frame_botao, text="Executar Modelo e Plotar", command=executar_modelo).pack()

# === SAÍDA ===
text_saida = tk.Text(root, height=8, font=("Courier New", 10))
text_saida.pack(fill=tk.X, padx=10, pady=10)

root.mainloop()