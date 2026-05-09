# Monte Carlo Option Pricing: Interactive Python Simulator

Valora opciones financieras con precisión matemática utilizando simulaciones de Monte Carlo y el modelo Black-Scholes, impulsado por datos del mercado en tiempo real.

## 📖 Tabla de Contenidos

- [El Problema que Resolvemos](#el-problema-que-resolvemos)
- [Características Técnicas](#características-técnicas)
- [Stack Tecnológico](#stack-tecnológico)
- [Demostración Visual](#demostración-visual)
- [Instalación Local](#instalación-local)
- [Uso del Dashboard](#uso-del-dashboard)
- [Autor](#autor)

## 🎯 El Problema que Resolvemos

El análisis de opciones y derivados financieros suele ser opaco y requiere herramientas costosas. El **Monte Carlo Option Pricing Simulator** democratiza el acceso a la ingeniería financiera al proporcionar una plataforma open-source que compara el precio teórico del modelo de **Black-Scholes** contra una **Simulación Monte Carlo estocástica** de hasta 100,000 trayectorias de precios. Todo esto, utilizando datos bursátiles en tiempo real de Yahoo Finance.

## ✨ Características Técnicas

- **Ingesta de Datos en Tiempo Real:** Obtén precios históricos y actuales de cualquier acción mediante `yfinance` para realizar simulaciones basadas en condiciones reales del mercado.
- **Simulación Monte Carlo a Escala:** Motor de cálculo eficiente optimizado con `NumPy` para procesar y graficar hasta 100,000 caminos aleatorios del precio subyacente.
- **Cálculo Preciso de Griegas:** Evalúa la sensibilidad de tu portafolio de opciones con el cálculo instantáneo de Delta, Gamma, Theta y Vega.
- **Análisis Comparativo con Black-Scholes:** Benchmark visual y numérico entre modelos estocásticos y teóricos para calls y puts.
- **Dashboard Analítico Interactivo:** Interfaz construida en Streamlit con gráficos de Plotly que incluyen histogramas de ganancias (payoff), gráficos de velas y análisis de volatilidad.

## 🛠 Stack Tecnológico

Construido para ser escalable, rápido y altamente visual:

- **Lenguaje Base:** Python 3.12
- **Cálculo Cuantitativo:** NumPy, SciPy
- **Interfaz de Usuario:** Streamlit
- **Visualización Analítica:** Plotly
- **Datos Financieros:** yfinance

## 📊 Demostración Visual

Descubre la plataforma en acción. Las siguientes capturas detallan la profundidad analítica del simulador:

| Dashboard Interactivo | Análisis de Griegas y Volatilidad |
| :---: | :---: |
| ![Dashboard Streamlit](results/dashboard_streamlit.png) | ![Dashboard](results/dashboard_googl.png) |

| Trayectorias de Precio Estocásticas | Impacto de la Volatilidad |
| :---: | :---: |
| ![Trayectorias](results/price_paths.png) | ![Volatilidad](results/volatility_comparison.png) |

| Distribución de Payoff — CALL | Distribución de Payoff — PUT |
| :---: | :---: |
| ![Distribución CALL](results/payoff_distribution.png) | ![Distribución PUT](results/payoff_distribution_put.png) |

> **Nota:** Las imágenes de demostración se encuentran disponibles en el directorio local `results/`.

## 🚀 Instalación Local

Configurar el proyecto en tu máquina local requiere clonar el repositorio, crear un entorno aislado e instalar las dependencias.

Para comenzar, primero clona el repositorio desde GitHub y navega al directorio principal del proyecto:

```bash
# Clona el repositorio oficial de GitHub
git clone https://github.com/afmontes-dev/monte-carlo-options.git

# Ingresa al directorio creado
cd monte-carlo-options
```

Luego, crea y activa un entorno virtual en Python para aislar las librerías requeridas. En sistemas Linux o macOS, ejecuta:

```bash
# Crea un entorno virtual llamado 'venv'
python3 -m venv venv

# Activa el entorno en tu terminal
source venv/bin/activate
```

Si te encuentras en Windows, utiliza este comando alternativo para activar tu entorno:

```bash
# Activa el entorno (Windows PowerShell o CMD)
venv\Scripts\activate
```

Finalmente, instala todos los paquetes y dependencias científicos necesarios:

```bash
# Instala las dependencias definidas en el archivo de requerimientos
pip install -r requirements.txt
```

## 💻 Uso del Dashboard

Una vez finalizada la instalación de dependencias, inicializa el servidor de Streamlit para desplegar la interfaz interactiva:

```bash
# Inicia la aplicación web interactiva en tu navegador por defecto (usualmente en http://localhost:8501)
streamlit run src/app.py
```

**Flujo de trabajo paso a paso:**
1. **Selecciona el Subyacente:** Escribe el ticker bursátil de la acción de tu interés (ejemplo: `AAPL` para Apple, o `TSLA` para Tesla).
2. **Define el Contrato:** Elige el tipo de opción financiera a analizar (`CALL` o `PUT`).
3. **Ajusta Parámetros Críticos:** Configura la fecha de vencimiento deseada y el precio de ejercicio (*strike price*).
4. **Analiza Resultados:** Ejecuta la simulación y observa cómo se actualizan dinámicamente las trayectorias de precios y las griegas calculadas.

---

## 👨‍💻 Autor

Diseñado y desarrollado por **Andres Montes**.
- GitHub: [@afmontes-dev](https://github.com/afmontes-dev)
- Organización: *Nauta Systems Group*
