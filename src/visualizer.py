import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from simulation import simulate_price_paths

def plot_price_paths(S, T, r, sigma, n_paths=200, save_path='results/price_paths.png'):
    """
    Grafica trayectorias de precios simuladas.
    Muestra cómo puede evolucionar el precio en diferentes escenarios.
    """
    price_paths = simulate_price_paths(S, T, r, sigma, n_simulations=n_paths)
    
    plt.figure(figsize=(12, 6))
    plt.plot(price_paths, alpha=0.1, color='steelblue', linewidth=0.5)
    plt.plot(np.mean(price_paths, axis=1), color='red', 
             linewidth=2, label='Precio promedio')
    plt.axhline(y=S, color='green', linestyle='--', 
                linewidth=1.5, label=f'Precio inicial: ${S}')
    
    plt.title(f'Trayectorias de Precio Simuladas (Monte Carlo)\n'
              f'Volatilidad: {sigma*100:.0f}% | {n_paths} simulaciones', 
              fontsize=14)
    plt.xlabel('Días de trading', fontsize=12)
    plt.ylabel('Precio ($)', fontsize=12)
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f'Gráfica guardada en {save_path}')


def plot_payoff_distribution(S, K, T, r, sigma, 
                              option_type='call', 
                              n_simulations=100000,
                              save_path='results/payoff_distribution.png'):
    """
    Grafica la distribución de payoffs — cuánto ganas en cada escenario.
    """
    price_paths = simulate_price_paths(S, T, r, sigma, n_simulations)
    final_prices = price_paths[-1]
    
    if option_type == 'call':
        payoffs = np.maximum(final_prices - K, 0)
    else:
        payoffs = np.maximum(K - final_prices, 0)
    
    discounted_payoffs = np.exp(-r * T) * payoffs
    price = np.mean(discounted_payoffs)
    profitable = np.sum(payoffs > 0) / n_simulations * 100
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # Distribución de precios finales
    ax1.hist(final_prices, bins=100, color='steelblue', 
             alpha=0.7, edgecolor='white', linewidth=0.3)
    ax1.axvline(x=K, color='red', linestyle='--', 
                linewidth=2, label=f'Strike: ${K}')
    ax1.axvline(x=S, color='green', linestyle='--', 
                linewidth=2, label=f'Precio actual: ${S}')
    ax1.set_title('Distribución de Precios Finales', fontsize=13)
    ax1.set_xlabel('Precio final ($)', fontsize=11)
    ax1.set_ylabel('Frecuencia', fontsize=11)
    ax1.legend(fontsize=10)
    ax1.grid(True, alpha=0.3)
    
    # Distribución de payoffs
    positive_payoffs = discounted_payoffs[discounted_payoffs > 0]
    ax2.hist(positive_payoffs, bins=100, color='green', 
             alpha=0.7, edgecolor='white', linewidth=0.3)
    ax2.axvline(x=price, color='red', linestyle='--', 
                linewidth=2, label=f'Precio opción: ${price:.2f}')
    ax2.set_title(f'Distribución de Ganancias ({option_type.upper()})\n'
                  f'{profitable:.1f}% de simulaciones terminan en ganancia', 
                  fontsize=13)
    ax2.set_xlabel('Ganancia ($)', fontsize=11)
    ax2.set_ylabel('Frecuencia', fontsize=11)
    ax2.legend(fontsize=10)
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f'Gráfica guardada en {save_path}')


def plot_comparison(S, K, T, r, sigmas,
                    save_path='results/volatility_comparison.png'):
    """
    Compara precios de opciones para diferentes niveles de volatilidad.
    Demuestra cómo la volatilidad afecta el valor de la opción.
    """
    from simulation import monte_carlo_option_price
    from black_scholes import black_scholes
    
    mc_prices = []
    bs_prices = []
    
    for sigma in sigmas:
        mc = monte_carlo_option_price(S, K, T, r, sigma)
        bs = black_scholes(S, K, T, r, sigma)
        mc_prices.append(mc['price'])
        bs_prices.append(bs)
    
    plt.figure(figsize=(10, 6))
    plt.plot(sigmas * 100, mc_prices, 'o-', color='steelblue', 
             linewidth=2, markersize=6, label='Monte Carlo')
    plt.plot(sigmas * 100, bs_prices, 's--', color='red', 
             linewidth=2, markersize=6, label='Black-Scholes')
    
    plt.title('Precio de Opción vs Volatilidad\nMonte Carlo vs Black-Scholes', 
              fontsize=14)
    plt.xlabel('Volatilidad (%)', fontsize=12)
    plt.ylabel('Precio de la opción ($)', fontsize=12)
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f'Gráfica guardada en {save_path}')
