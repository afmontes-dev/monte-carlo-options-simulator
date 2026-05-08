import numpy as np
import sys
import os

# Agrega src al path para importar los módulos
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from black_scholes import black_scholes, option_greeks
from simulation import monte_carlo_option_price
from visualizer import plot_price_paths, plot_payoff_distribution, plot_comparison

def main():
    print("=" * 60)
    print("   MONTE CARLO OPTION PRICING SIMULATOR")
    print("   Nauta Systems — Andres Montes")
    print("=" * 60)
    
    # ─── PARÁMETROS DEL ACTIVO ───────────────────────────────────
    S     = 150.0   # Precio actual de la acción (ej: Apple $150)
    K     = 155.0   # Strike price — precio al que quieres comprar
    T     = 0.25    # Tiempo hasta vencimiento (0.25 = 3 meses)
    r     = 0.05    # Tasa libre de riesgo anual (5%)
    sigma = 0.20    # Volatilidad anual (20%)
    
    print(f"\n📊 PARÁMETROS:")
    print(f"   Precio actual (S)     : ${S}")
    print(f"   Strike price  (K)     : ${K}")
    print(f"   Vencimiento   (T)     : {T*12:.0f} meses")
    print(f"   Tasa libre riesgo (r) : {r*100:.0f}%")
    print(f"   Volatilidad (sigma)   : {sigma*100:.0f}%")
    
    # ─── BLACK-SCHOLES ────────────────────────────────────────────
    print(f"\n{'─'*60}")
    print("📐 BLACK-SCHOLES (fórmula exacta):")
    
    bs_call = black_scholes(S, K, T, r, sigma, 'call')
    bs_put  = black_scholes(S, K, T, r, sigma, 'put')
    greeks  = option_greeks(S, K, T, r, sigma)
    
    print(f"   Precio CALL : ${bs_call:.4f}")
    print(f"   Precio PUT  : ${bs_put:.4f}")
    print(f"\n   Griegas:")
    print(f"   Delta : {greeks['delta']}  (si el activo sube $1, la opción sube ${greeks['delta']})")
    print(f"   Gamma : {greeks['gamma']}")
    print(f"   Theta : {greeks['theta']}  (la opción pierde ${abs(greeks['theta']):.4f} por día)")
    print(f"   Vega  : {greeks['vega']}   (si volatilidad sube 1%, opción sube ${greeks['vega']})")
    
    # ─── MONTE CARLO ─────────────────────────────────────────────
    print(f"\n{'─'*60}")
    print("🎲 MONTE CARLO (100,000 simulaciones):")
    
    mc_call = monte_carlo_option_price(S, K, T, r, sigma, 'call')
    mc_put  = monte_carlo_option_price(S, K, T, r, sigma, 'put')
    
    print(f"   Precio CALL : ${mc_call['price']:.4f}")
    print(f"   Error std   : ${mc_call['std_error']:.4f}")
    print(f"   IC 95%      : ${mc_call['confidence_interval'][0]} — ${mc_call['confidence_interval'][1]}")
    
    print(f"\n   Precio PUT  : ${mc_put['price']:.4f}")
    print(f"   Error std   : ${mc_put['std_error']:.4f}")
    print(f"   IC 95%      : ${mc_put['confidence_interval'][0]} — ${mc_put['confidence_interval'][1]}")
    
    # ─── COMPARACIÓN ─────────────────────────────────────────────
    print(f"\n{'─'*60}")
    print("📈 COMPARACIÓN Black-Scholes vs Monte Carlo:")
    print(f"   CALL — BS: ${bs_call:.4f} | MC: ${mc_call['price']:.4f} | "
          f"Diferencia: ${abs(bs_call - mc_call['price']):.4f}")
    print(f"   PUT  — BS: ${bs_put:.4f}  | MC: ${mc_put['price']:.4f}  | "
          f"Diferencia: ${abs(bs_put - mc_put['price']):.4f}")
    
    # ─── GRÁFICAS ────────────────────────────────────────────────
    print(f"\n{'─'*60}")
    print("🖼️  Generando gráficas...")
    
    plot_price_paths(S, T, r, sigma, n_paths=500)
    plot_payoff_distribution(S, K, T, r, sigma, 'call')
    plot_payoff_distribution(S, K, T, r, sigma, 'put', 
                             save_path='results/payoff_distribution_put.png')
    
    sigmas = np.linspace(0.05, 0.60, 20)
    plot_comparison(S, K, T, r, sigmas)
    
    print(f"\n✅ Simulación completa.")
    print(f"   Resultados guardados en results/")
    print("=" * 60)

if __name__ == "__main__":
    main()
