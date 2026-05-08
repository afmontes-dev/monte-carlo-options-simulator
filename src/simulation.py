import numpy as np

def simulate_price_paths(S, T, r, sigma, n_simulations=100000, n_steps=252):
    """
    Simula trayectorias de precios usando Movimiento Browniano Geométrico.
    
    La metáfora: imagina 100.000 universos paralelos donde el precio
    del activo se mueve diferente cada día. Este código los simula todos.
    
    Parámetros:
    -----------
    S            : Precio actual del activo
    T            : Tiempo hasta vencimiento en años
    r            : Tasa libre de riesgo anual
    sigma        : Volatilidad anual
    n_simulations: Cantidad de trayectorias a simular
    n_steps      : Pasos de tiempo (252 = días hábiles en un año)
    
    Retorna:
    --------
    Matrix de precios shape (n_steps, n_simulations)
    """
    dt = T / n_steps
    
    # Genera números aleatorios con distribución normal
    # Cada número representa el movimiento diario del precio
    Z = np.random.standard_normal((n_steps, n_simulations))
    
    # Fórmula del Movimiento Browniano Geométrico
    # Modela cómo se mueven los precios en la realidad
    daily_returns = np.exp((r - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * Z)
    
    # Construye las trayectorias acumulando los retornos diarios
    price_paths = np.zeros((n_steps + 1, n_simulations))
    price_paths[0] = S
    
    for t in range(1, n_steps + 1):
        price_paths[t] = price_paths[t-1] * daily_returns[t-1]
    
    return price_paths


def monte_carlo_option_price(S, K, T, r, sigma, option_type='call', n_simulations=100000):
    """
    Calcula el precio de una opción usando simulación Monte Carlo.
    
    Parámetros:
    -----------
    S            : Precio actual del activo
    K            : Strike price
    T            : Tiempo hasta vencimiento en años
    r            : Tasa libre de riesgo anual
    sigma        : Volatilidad anual
    option_type  : 'call' o 'put'
    n_simulations: Cantidad de simulaciones
    
    Retorna:
    --------
    Diccionario con precio, error estándar e intervalo de confianza
    """
    # Simula todas las trayectorias
    price_paths = simulate_price_paths(S, T, r, sigma, n_simulations)
    
    # Toma solo el precio final de cada trayectoria
    final_prices = price_paths[-1]
    
    # Calcula el payoff — cuánto ganas en cada escenario
    if option_type == 'call':
        # Call gana si el precio final supera el strike
        payoffs = np.maximum(final_prices - K, 0)
    else:
        # Put gana si el precio final cae por debajo del strike
        payoffs = np.maximum(K - final_prices, 0)
    
    # Descuenta el valor al presente
    discounted_payoffs = np.exp(-r * T) * payoffs
    
    # El precio es el promedio de todos los escenarios
    price = np.mean(discounted_payoffs)
    
    # Error estándar — mide la precisión de la estimación
    std_error = np.std(discounted_payoffs) / np.sqrt(n_simulations)
    
    # Intervalo de confianza del 95%
    confidence_interval = (
        round(price - 1.96 * std_error, 4),
        round(price + 1.96 * std_error, 4)
    )
    
    return {
        'price'               : round(price, 4),
        'std_error'           : round(std_error, 4),
        'confidence_interval' : confidence_interval,
        'n_simulations'       : n_simulations
    }
