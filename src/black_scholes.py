import numpy as np
from scipy.stats import norm

def black_scholes(S, K, T, r, sigma, option_type='call'):
    """
    Calcula el precio de una opción usando Black-Scholes.
    
    Parámetros:
    -----------
    S     : Precio actual del activo (ej: $150)
    K     : Strike price — precio acordado (ej: $155)
    T     : Tiempo hasta vencimiento en años (ej: 0.25 = 3 meses)
    r     : Tasa libre de riesgo anual (ej: 0.05 = 5%)
    sigma : Volatilidad anual del activo (ej: 0.20 = 20%)
    option_type: 'call' o 'put'
    
    Retorna:
    --------
    Precio justo de la opción
    """
    
    # d1 y d2 son los componentes matemáticos de la fórmula
    # Miden qué tan probable es que la opción termine en ganancia
    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    
    if option_type == 'call':
        # Call: derecho a comprar
        price = S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    else:
        # Put: derecho a vender
        price = K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
    
    return price


def option_greeks(S, K, T, r, sigma):
    """
    Calcula las 'griegas' — sensibilidades de la opción.
    
    Delta : cuánto cambia el precio de la opción si el activo sube $1
    Gamma : cuánto cambia Delta si el activo sube $1
    Theta : cuánto pierde la opción por día que pasa
    Vega  : cuánto cambia el precio si la volatilidad sube 1%
    """
    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    
    delta = norm.cdf(d1)
    gamma = norm.pdf(d1) / (S * sigma * np.sqrt(T))
    theta = (-(S * norm.pdf(d1) * sigma) / (2 * np.sqrt(T)) 
             - r * K * np.exp(-r * T) * norm.cdf(d2)) / 365
    vega  = S * norm.pdf(d1) * np.sqrt(T) / 100
    
    return {
        'delta': round(delta, 4),
        'gamma': round(gamma, 4),
        'theta': round(theta, 4),
        'vega' : round(vega, 4)
    }
