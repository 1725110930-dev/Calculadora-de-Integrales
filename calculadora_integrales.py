import matplotlib
matplotlib.use('TkAgg')

import re
import tkinter as tk
from tkinter import ttk, messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import numpy as np
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr, 
    standard_transformations, 
    implicit_multiplication_application, 
    convert_xor
)
from latex2sympy2_extended import latex2sympy
# --- Configurar tipografía científica estilo LaTeX (Computer Modern) ---
plt.rcParams['mathtext.fontset'] = 'cm'
plt.rcParams['font.family'] = 'STIXGeneral'

# Variable simbólica principal
x = sp.Symbol('x')

# Configurar parser de SymPy para entender multiplicación implícita (ej: 2pi -> 2*pi) y exponentes (ej: e^2 -> e**2)
transformaciones = standard_transformations + (implicit_multiplication_application, convert_xor)
diccionario_locales = {
    'pi': sp.pi,
    'e': sp.E,
    'E': sp.E,
    'exp': sp.exp,
    'sin': sp.sin,
    'cos': sp.cos,
    'tan': sp.tan,
    'sqrt': sp.sqrt
}

# --- Paleta de Colores ---
COLOR_BG = "#f6f8f9"         # Fondo general
COLOR_CARD = "#ffffff"       # Fondo tarjeta
COLOR_TEXT = "#1f2937"       # Texto principal
COLOR_TITLE = "#0f766e"      # Verde esmeralda título
COLOR_BORDER = "#e5e7eb"     # Bordes suaves
COLOR_ENTRY_BG = "#f3f4f6"   # Fondo entradas

def crear_boton_degradado(parent, texto, comando, color1="#0d6848", color2="#a3e635"):
    canvas_btn = tk.Canvas(parent, height=40, bg=COLOR_CARD, bd=0, highlightthickness=0, cursor="hand2")
    
    def dibujar_degradado(event=None):
        canvas_btn.delete("all")
        ancho = canvas_btn.winfo_width()
        alto = canvas_btn.winfo_height()
        
        if ancho <= 1:
            return

        r1, g1, b1 = parent.winfo_rgb(color1)
        r2, g2, b2 = parent.winfo_rgb(color2)
        
        for i in range(ancho):
            r = int(r1 + (r2 - r1) * (i / ancho)) >> 8
            g = int(g1 + (g2 - g1) * (i / ancho)) >> 8
            b = int(b1 + (b2 - b1) * (i / ancho)) >> 8
            color_hex = f"#{r:02x}{g:02x}{b:02x}"
            canvas_btn.create_line(i, 0, i, alto, fill=color_hex)
            
        canvas_btn.create_text(
            ancho / 2, alto / 2, 
            text=texto, 
            fill="#ffffff", 
            font=("Segoe UI", 11, "bold")
        )

    canvas_btn.bind("<Configure>", dibujar_degradado)
    canvas_btn.bind("<Button-1>", lambda e: comando())
    
    return canvas_btn

def cambiar_modo():
    """Muestra u oculta los campos de límites según el tipo de integral."""
    if combo_tipo.get() == "Definida":
        frame_limites.pack(fill="x", pady=(8, 0))
    else:
        frame_limites.pack_forget()

def insertar_texto(texto):
    """Inserta comandos en la caja de texto."""
    entrada_funcion.insert(tk.END, texto)
    entrada_funcion.focus()

def parsear_expresion(texto_str):
    """Procesa e, pi, 2pi, e^2, e^pi, etc. de forma flexible."""
    texto_str = texto_str.strip()
    if not texto_str:
        return sp.Integer(0)

    # Reemplazar notación rápida de e^x por exp(x)
    texto_preprocesado = re.sub(r'\be\^([a-zA-Z0-9_\.\*\+\-\(\)]+)', r'exp(\1)', texto_str)

    try:
        # 1. Intentar parser robusto de SymPy
        return parse_expr(
            texto_preprocesado, 
            local_dict=diccionario_locales, 
            transformations=transformaciones
        )
    except Exception:
        try:
            # 2. Reintento con latex2sympy
            return latex2sympy(texto_str)
        except Exception:
            # 3. Reintento directo con sympify
            return sp.sympify(texto_str, locals=diccionario_locales)

def evaluar_vectorial(expr_sympy, valores_x):
    """Evalúa de forma segura una expresión de SymPy sobre un arreglo de NumPy."""
    f_num = sp.lambdify(x, expr_sympy, modules=['numpy', 'math'])
    y = f_num(valores_x)
    if np.isscalar(y):
        y = np.full_like(valores_x, y, dtype=float)
    return y

def calcular_integral():
    expresion_texto = entrada_funcion.get().strip()
    
    if not expresion_texto:
        messagebox.showwarning("Atención", "Por favor ingresa una función.")
        return

    try:
        # 1. Parsear función f(x)
        expr = parsear_expresion(expresion_texto)
        
        # Limpiar figura
        fig.clear()
        
        # Subplots
        ax_text = fig.add_subplot(211)
        ax_plot = fig.add_subplot(212)
        
        ax_text.set_facecolor(COLOR_CARD)
        ax_text.axis('off')
        
        ax_plot.set_facecolor(COLOR_CARD)
        ax_plot.grid(True, linestyle="--", alpha=0.5)
        ax_plot.axhline(0, color='black', linewidth=0.8)
        ax_plot.axvline(0, color='black', linewidth=0.8)

        # 2. Caso Integral Indefinida
        if combo_tipo.get() == "Indefinida":
            resultado = sp.integrate(expr, x)
            latex_str = f"$\\int \\left({sp.latex(expr)}\\right) \\,\\mathrm{{d}}x = {sp.latex(resultado)} + C$"
            
            x_vals = np.linspace(-5, 5, 400)
            constantes = [-4, -2, 0, 2, 4]
            colores = plt.cm.viridis(np.linspace(0.2, 0.8, len(constantes)))
            
            for C, color in zip(constantes, colores):
                try:
                    y_vals = evaluar_vectorial(resultado + C, x_vals)
                    ax_plot.plot(x_vals, y_vals, label=f'C = {C}', color=color, linewidth=1.5)
                except Exception:
                    pass
            
            ax_plot.set_title("Familia de Antiderivadas F(x) + C", fontsize=10, color=COLOR_TEXT)
            ax_plot.legend(fontsize=7, loc='upper right')

        # 3. Caso Integral Definida
        else:
            lim_a_sym = parsear_expresion(entrada_a.get())
            lim_b_sym = parsear_expresion(entrada_b.get())

            # Garantizar la conversión limpia a float numérico sin errores de SymPy
            a_val = float(lim_a_sym.evalf())
            b_val = float(lim_b_sym.evalf())

            resultado = sp.integrate(expr, (x, lim_a_sym, lim_b_sym))
            latex_str = f"$\\int_{{{sp.latex(lim_a_sym)}}}^{{{sp.latex(lim_b_sym)}}} \\left({sp.latex(expr)}\\right) \\,\\mathrm{{d}}x = {sp.latex(resultado)}$"

            # Rango de gráfico y evaluación
            margen = max(abs(b_val - a_val) * 0.5, 1.0)
            x_vals = np.linspace(a_val - margen, b_val + margen, 400)
            x_area = np.linspace(a_val, b_val, 200)

            y_vals = evaluar_vectorial(expr, x_vals)
            y_area = evaluar_vectorial(expr, x_area)

            # Graficar f(x) y sombrear área
            ax_plot.plot(x_vals, y_vals, color="#053345", linewidth=2, label="f(x)")
            ax_plot.fill_between(x_area, y_area, color="#53eafd", alpha=0.4, label="Área")
            ax_plot.set_title(f"Área bajo f(x) de a={a_val:.2f} a b={b_val:.2f}", fontsize=10, color=COLOR_TEXT)
            ax_plot.legend(fontsize=8, loc='upper right')

        # Renderizar fórmula LaTeX
        ax_text.text(0.5, 0.5, latex_str, fontsize=15, color=COLOR_TEXT, ha='center', va='center')
        
        fig.tight_layout()
        canvas.draw()

    except Exception as e:
        messagebox.showerror("Error", f"Sintaxis incorrecta o no evaluable.\nDetalle: {e}")

# --- Ventana Principal ---
ventana = tk.Tk()
ventana.title("Calculadora de Integrales")
ventana.geometry("680x720")
ventana.configure(bg=COLOR_BG)

# --- Estilos TTK ---
style = ttk.Style()
style.theme_use('default')
style.configure("TCombobox", fieldbackground=COLOR_ENTRY_BG, background=COLOR_CARD, foreground=COLOR_TEXT, borderwidth=0, relief="flat")

# --- Encabezado ---
lbl_titulo = tk.Label(
    ventana, 
    text="Calculadora de Integrales", 
    font=("Segoe UI", 16, "bold"), 
    bg=COLOR_BG, 
    fg=COLOR_TITLE,
    bd=0
)
lbl_titulo.pack(anchor="w", padx=45, pady=(20, 10))

# --- Tarjeta Principal ---
card_frame = tk.Frame(
    ventana, 
    bg=COLOR_CARD, 
    bd=0, 
    relief="flat",
    highlightthickness=0,
    padx=25, 
    pady=20
)
card_frame.pack(fill="both", expand=True, padx=40, pady=(0, 20))

# Fila 1: Selección Tipo
frame_tipo = tk.Frame(card_frame, bg=COLOR_CARD, bd=0)
frame_tipo.pack(anchor="w", pady=(0, 15))

tk.Label(
    frame_tipo, 
    text="TIPO:", 
    font=("Segoe UI", 9, "bold"), 
    bg=COLOR_CARD, 
    fg="#6b7280",
    bd=0
).pack(side=tk.LEFT, padx=(0, 10))

combo_tipo = ttk.Combobox(frame_tipo, values=["Indefinida", "Definida"], state="readonly", width=12, font=("Segoe UI", 10))
combo_tipo.set("Indefinida")
combo_tipo.pack(side=tk.LEFT)
combo_tipo.bind("<<ComboboxSelected>>", lambda e: cambiar_modo())

# Fila 2: Entrada f(x)
frame_fun = tk.Frame(card_frame, bg=COLOR_CARD, bd=0)
frame_fun.pack(fill="x", pady=(0, 10))

tk.Label(
    frame_fun, 
    text="f(x) =", 
    font=("Segoe UI", 13, "bold"), 
    bg=COLOR_CARD, 
    fg=COLOR_TEXT,
    bd=0
).pack(side=tk.LEFT, padx=(0, 15))

entrada_funcion = tk.Entry(
    frame_fun, 
    font=("Consolas", 13), 
    bg=COLOR_ENTRY_BG, 
    fg=COLOR_TEXT, 
    insertbackground=COLOR_TEXT, 
    bd=0, 
    relief="flat",
    highlightthickness=0
)
entrada_funcion.insert(0, "x**2 + cos(x)")
entrada_funcion.pack(side=tk.LEFT, fill="x", expand=True, ipady=6, padx=0)

# Fila 3: Límites (Ocultos por defecto)
frame_limites = tk.Frame(card_frame, bg=COLOR_CARD, bd=0)

tk.Label(frame_limites, text="Límite a:", font=("Segoe UI", 9), bg=COLOR_CARD, fg=COLOR_TEXT, bd=0).pack(side=tk.LEFT, padx=(0, 5))
entrada_a = tk.Entry(frame_limites, font=("Consolas", 10), width=8, bg=COLOR_ENTRY_BG, fg=COLOR_TEXT, bd=0, relief="flat", highlightthickness=0)
entrada_a.insert(0, "0")
entrada_a.pack(side=tk.LEFT, padx=(0, 15))

tk.Label(frame_limites, text="Límite b:", font=("Segoe UI", 9), bg=COLOR_CARD, fg=COLOR_TEXT, bd=0).pack(side=tk.LEFT, padx=(0, 5))
entrada_b = tk.Entry(frame_limites, font=("Consolas", 10), width=8, bg=COLOR_ENTRY_BG, fg=COLOR_TEXT, bd=0, relief="flat", highlightthickness=0)
entrada_b.insert(0, "pi")
entrada_b.pack(side=tk.LEFT)

# Fila 4: Botones rápidos
frame_botones_rapidos = tk.Frame(card_frame, bg=COLOR_CARD, bd=0)
frame_botones_rapidos.pack(anchor="w", pady=(0, 15))

simbolos = [("**2", "x²"), ("**", "^"), ("sin(x)", "sin"), ("cos(x)", "cos"), ("exp(x)", "eˣ"), ("sqrt(x)", "√")]
for cmd, txt in simbolos:
    btn_s = tk.Button(
        frame_botones_rapidos, 
        text=txt, 
        font=("Segoe UI", 9), 
        bg=COLOR_ENTRY_BG, 
        fg=COLOR_TEXT, 
        activebackground=COLOR_BORDER, 
        bd=0, 
        relief="flat",
        command=lambda c=cmd: insertar_texto(c), 
        width=4,
        height=1
    )
    btn_s.pack(side=tk.LEFT, padx=3)

# Fila 5: Botón Calcular
btn_calcular = crear_boton_degradado(
    card_frame, 
    texto="Calcular", 
    comando=calcular_integral,
    color1="#0d6848", 
    color2="#a3e635"  
)
btn_calcular.pack(fill="x", pady=(0, 10))

# --- Figura de Matplotlib ---
fig = plt.Figure(figsize=(5, 3.8), facecolor=COLOR_CARD)
canvas = FigureCanvasTkAgg(fig, master=card_frame)
canvas.get_tk_widget().configure(bg=COLOR_CARD, bd=0, highlightthickness=0)
canvas.get_tk_widget().pack(fill="both", expand=True)

ventana.mainloop()
