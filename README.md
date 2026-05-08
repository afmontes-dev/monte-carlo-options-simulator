# Monte Carlo Option Pricing Simulator

Simulador interactivo de opciones financieras usando simulación Monte Carlo y modelo Black-Scholes, con datos reales del mercado.

## Demo

### Dashboard Interactivo
![Dashboard Streamlit](results/dashboard_streamlit.png)

### Análisis Completo
![Dashboard](results/dashboard_googl.png)

### Trayectorias de Precio Simuladas
![Trayectorias](results/price_paths.png)

### Distribución de Ganancias — CALL
![Distribución CALL](results/payoff_distribution.png)

### Distribución de Ganancias — PUT
![Distribución PUT](results/payoff_distribution_put.png)

### Precio de Opción vs Volatilidad
![Volatilidad](results/volatility_comparison.png) 

## Features

- Datos reales de cualquier acción vía Yahoo Finance
- Simulación Monte Carlo con hasta 100,000 trayectorias
- Modelo Black-Scholes como referencia comparativa
- Dashboard interactivo con KPIs y gráficas dinámicas
- Cálculo de Griegas (Delta, Gamma, Theta, Vega)
- Historial de precios con gráfica de velas

## Stack

- Python 3.12
- NumPy / SciPy
- Streamlit
- Plotly
- yfinance

## Instalación

```bash
git clone https://github.com/afmontes-dev/monte-carlo-options.git
cd monte-carlo-options
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run src/app.py
```

## Uso

1. Escribe el símbolo de cualquier acción (AAPL, TSLA, MSFT, etc.)
2. Selecciona tipo de opción — CALL o PUT
3. Ajusta vencimiento y strike price
4. Ejecuta la simulación

## Autor

Andres Montes — [afmontes-dev](https://github.com/afmontes-dev)  
Nauta Systems Group
