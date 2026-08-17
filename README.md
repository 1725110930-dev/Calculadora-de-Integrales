---

# 🧮 Calculadora de Integrales

Una aplicación de escritorio moderna e intuitiva construida en **Python** con **Tkinter**, **SymPy** y **Matplotlib**. Permite calcular integrales definidas e indefinidas, interpretar sintaxis matemática tradicional o en formato **LaTeX**, y visualizar tanto las funciones como las áreas sombreadas o familias de curvas.

---

### ✨ Características Principales

* **Entrada de Expresiones Flexible:**
* Soporta sintaxis de código tradicional (`x**2`, `sqrt(x)`, `sin(x)`).
* Soporta comandos directos en **LaTeX** (`\frac{x}{2}`, `\sqrt{x}`, `\sin(x)`).
* Interpretación inteligente de constantes y multiplicaciones implícitas (`pi`, `2pi`, `0.5pi`, `e^2`, `e^pi`).


* **Cálculo Avanzado:**
* **Integrales Indefinidas:** Resuelve la antiderivada simbólica e incluye la constante de integración $+ C$.
* **Integrales Definidas:** Evalúa el valor exacto en el intervalo $[a, b]$.


* **Visualización Gráfica Interactiva:**
* Renderizado de la fórmula con **tipografía científica estilo LaTeX** (Computer Modern / STIX).
* **Área Sombreada:** Gráfica interactiva de la función con sombreado bajo la curva para integrales definidas.
* **Familia de Antiderivadas:** Muestra curvas para distintas constantes ($C = -4, -2, 0, 2, 4$) en integrales indefinidas.


* **Interfaz de Usuario Limpia:**
* Diseño moderno sin bordes recargados, panel desplegable de límites y botones de inserción rápida para funciones comunes.



---

### 🚀 Descarga e Instalación

No necesitas tener Python instalado para usar la aplicación. Puedes descargar el ejecutable directamente desde los lanzamientos del repositorio:


👉 [**Descargar Calculadora de Integrales v1.0.0**](https://github.com/1725110930-dev/Calculadora-de-Integrales/releases/latest)

1. Ve a la sección de **Releases**.
2. Descarga el ejecutable para tu sistema operativo (`calculadora_integrales.exe` o `calculadora_integrales`).
3. Ejecuta el archivo y comienza a usarla.

---

### 🛠️ Tecnologías Utilizadas

* **Python 3.11+**
* **Tkinter & TTK** (Interfaz Gráfica)
* **SymPy & latex2sympy2** (Cálculo simbólico y parseo de LaTeX)
* **Matplotlib & NumPy** (Renderizado matemático y generación de gráficas)

---

### ⚙️ Ejecución desde el Código Fuente

Si prefieres ejecutar el proyecto de manera local mediante código fuente:

1. **Clonar el repositorio:**
```bash
git clone https://github.com/TU_USUARIO/TU_REPOSITORIO.git
cd TU_REPOSITORIO

```


2. **Instalar dependencias:**
```bash
pip install matplotlib sympy numpy latex2sympy2

```


3. **Iniciar la aplicación:**
```bash
python calculadora_integrales.py

```


