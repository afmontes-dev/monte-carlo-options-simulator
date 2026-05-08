import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.widgets import TextBox, Button, RadioButtons
import warnings
warnings.filterwarnings('ignore')

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_fetcher import get_stock_data, get_risk_free_rate, suggest_strike_prices
from simulation import monte_carlo_option_price, simulate_price_paths
from black_scholes import black_scholes, option_greeks


class OptionDashboard:
    def __init__(self):
        self.ticker   = 'GOOGL'
        self.stock    = None
        self.S        = None
        self.K        = None
        self.T        = 0.25
        self.r        = 0.05
        self.sigma    = None
        self.opt_type = 'call'
        self.n_sims   = 10000
        
        self._load_stock(self.ticker)
        self._build_dashboard()
    
    def _load_stock(self, ticker):
        print(f"\nCargando datos de {ticker}...")
        self.stock = get_stock_data(ticker)
        self.S     = self.stock['price']
        self.sigma = self.stock['volatility']
        self.K     = round(self.S * 1.05, 2)
        self.r     = get_risk_free_rate()
        print(f"✅ {self.stock['company']} — Precio: ${self.S} | Volatilidad: {self.sigma*100:.1f}%")
    
    def _build_dashboard(self):
        self.fig = plt.figure(figsize=(18, 12))
        self.fig.patch.set_facecolor('#0f0f1a')
        self.fig.suptitle(
            f'Monte Carlo Option Pricing — {self.stock["company"]} ({self.ticker})',
            fontsize=16, color='white', fontweight='bold', y=0.98
        )
        
        gs = gridspec.GridSpec(
            3, 3,
            figure=self.fig,
            hspace=0.45,
            wspace=0.35,
            top=0.93,
            bottom=0.12
        )
        
        self.ax_paths   = self.fig.add_subplot(gs[0, :2])
        self.ax_dist    = self.fig.add_subplot(gs[1, :2])
        self.ax_vol     = self.fig.add_subplot(gs[2, :2])
        self.ax_info    = self.fig.add_subplot(gs[0, 2])
        self.ax_results = self.fig.add_subplot(gs[1, 2])
        self.ax_greeks  = self.fig.add_subplot(gs[2, 2])
        
        for ax in [self.ax_paths, self.ax_dist, self.ax_vol,
                   self.ax_info, self.ax_results, self.ax_greeks]:
            ax.set_facecolor('#1a1a2e')
            for spine in ax.spines.values():
                spine.set_color('#444466')
        
        # Controles
        ax_ticker = plt.axes([0.05, 0.04, 0.10, 0.04])
        ax_strike = plt.axes([0.20, 0.04, 0.08, 0.04])
        ax_time   = plt.axes([0.33, 0.04, 0.08, 0.04])
        ax_btn    = plt.axes([0.46, 0.04, 0.10, 0.04])
        ax_radio  = plt.axes([0.60, 0.02, 0.10, 0.08])
        
        for ax in [ax_ticker, ax_strike, ax_time, ax_btn, ax_radio]:
            ax.set_facecolor('#1a1a2e')
        
        self.tb_ticker = TextBox(ax_ticker, 'Ticker:', initial=self.ticker,
                                  color='#1a1a2e', hovercolor='#2a2a4e')
        self.tb_strike = TextBox(ax_strike, 'Strike:', initial=str(self.K),
                                  color='#1a1a2e', hovercolor='#2a2a4e')
        self.tb_time   = TextBox(ax_time, 'Meses:', initial='3',
                                  color='#1a1a2e', hovercolor='#2a2a4e')
        self.btn_run   = Button(ax_btn, '▶  SIMULAR',
                                 color='#16213e', hovercolor='#0f3460')
        self.radio     = RadioButtons(ax_radio, ['call', 'put'],
                                       active=0)
        
        self.tb_ticker.label.set_color('white')
        self.tb_strike.label.set_color('white')
        self.tb_time.label.set_color('white')
        self.btn_run.label.set_color('#00d4ff')
        self.btn_run.label.set_fontweight('bold')
        
        for label in self.radio.labels:
            label.set_color('white')
        
        self.btn_run.on_clicked(self._on_run)
        self.radio.on_clicked(self._on_radio)
        
        self._run_simulation()
    
    def _on_run(self, event):
        try:
            new_ticker = self.tb_ticker.text.strip().upper()
            if new_ticker != self.ticker:
                self.ticker = new_ticker
                self._load_stock(self.ticker)
                self.fig.suptitle(
                    f'Monte Carlo Option Pricing — {self.stock["company"]} ({self.ticker})',
                    fontsize=16, color='white', fontweight='bold', y=0.98
                )
            self.K = float(self.tb_strike.text)
            self.T = float(self.tb_time.text) / 12
            self._run_simulation()
        except Exception as e:
            print(f"Error: {e}")
    
    def _on_radio(self, label):
        self.opt_type = label
        self._run_simulation()
    
    def _run_simulation(self):
        print(f"\n🎲 Simulando {self.n_sims} trayectorias para {self.ticker}...")
        
        mc     = monte_carlo_option_price(self.S, self.K, self.T, self.r,
                                           self.sigma, self.opt_type, self.n_sims)
        bs     = black_scholes(self.S, self.K, self.T, self.r,
                                self.sigma, self.opt_type)
        greeks = option_greeks(self.S, self.K, self.T, self.r, self.sigma)
        paths  = simulate_price_paths(self.S, self.T, self.r,
                                       self.sigma, n_simulations=200)
        
        self._plot_paths(paths)
        self._plot_distribution(mc)
        self._plot_volatility()
        self._plot_info()
        self._plot_results(mc, bs)
        self._plot_greeks(greeks)
        
        self.fig.canvas.draw_idle()
        print(f"✅ MC: ${mc['price']} | BS: ${bs:.4f}")
    
    def _plot_paths(self, paths):
        ax = self.ax_paths
        ax.clear()
        ax.set_facecolor('#1a1a2e')
        
        ax.plot(paths, alpha=0.08, color='#00d4ff', linewidth=0.5)
        ax.plot(np.mean(paths, axis=1), color='#ff6b6b',
                linewidth=2, label='Promedio')
        ax.axhline(y=self.K, color='#ffd700', linestyle='--',
                   linewidth=1.5, label=f'Strike: ${self.K}')
        ax.axhline(y=self.S, color='#00ff88', linestyle='--',
                   linewidth=1.5, label=f'Precio actual: ${self.S}')
        
        ax.set_title('Trayectorias de Precio Simuladas',
                     color='white', fontsize=11, pad=8)
        ax.set_xlabel('Días', color='#aaaacc', fontsize=9)
        ax.set_ylabel('Precio ($)', color='#aaaacc', fontsize=9)
        ax.tick_params(colors='#aaaacc', labelsize=8)
        ax.legend(fontsize=8, facecolor='#1a1a2e',
                  labelcolor='white', framealpha=0.8)
        ax.grid(True, alpha=0.15, color='#444466')
    
    def _plot_distribution(self, mc):
        ax = self.ax_dist
        ax.clear()
        ax.set_facecolor('#1a1a2e')
        
        paths       = simulate_price_paths(self.S, self.T, self.r,
                                            self.sigma, n_simulations=self.n_sims)
        final       = paths[-1]
        
        if self.opt_type == 'call':
            payoffs = np.maximum(final - self.K, 0)
        else:
            payoffs = np.maximum(self.K - final, 0)
        
        disc    = np.exp(-self.r * self.T) * payoffs
        pct_win = np.sum(payoffs > 0) / self.n_sims * 100
        
        ax.hist(disc[disc > 0], bins=80, color='#00d4ff',
                alpha=0.7, edgecolor='none')
        ax.axvline(x=mc['price'], color='#ff6b6b', linestyle='--',
                   linewidth=2, label=f"Precio: ${mc['price']}")
        
        ax.set_title(f'Distribución de Ganancias — {self.opt_type.upper()} '
                     f'({pct_win:.1f}% en ganancia)',
                     color='white', fontsize=11, pad=8)
        ax.set_xlabel('Ganancia ($)', color='#aaaacc', fontsize=9)
        ax.set_ylabel('Frecuencia', color='#aaaacc', fontsize=9)
        ax.tick_params(colors='#aaaacc', labelsize=8)
        ax.legend(fontsize=8, facecolor='#1a1a2e',
                  labelcolor='white', framealpha=0.8)
        ax.grid(True, alpha=0.15, color='#444466')
    
    def _plot_volatility(self):
        ax = self.ax_vol
        ax.clear()
        ax.set_facecolor('#1a1a2e')
        
        sigmas    = np.linspace(0.05, 0.60, 15)
        mc_prices = [monte_carlo_option_price(self.S, self.K, self.T,
                      self.r, s, self.opt_type, 5000)['price'] for s in sigmas]
        bs_prices = [black_scholes(self.S, self.K, self.T,
                      self.r, s, self.opt_type) for s in sigmas]
        
        ax.plot(sigmas * 100, mc_prices, 'o-', color='#00d4ff',
                linewidth=2, markersize=4, label='Monte Carlo')
        ax.plot(sigmas * 100, bs_prices, 's--', color='#ff6b6b',
                linewidth=2, markersize=4, label='Black-Scholes')
        ax.axvline(x=self.sigma * 100, color='#ffd700', linestyle=':',
                   linewidth=1.5, label=f'Vol actual: {self.sigma*100:.0f}%')
        
        ax.set_title('Precio de Opción vs Volatilidad',
                     color='white', fontsize=11, pad=8)
        ax.set_xlabel('Volatilidad (%)', color='#aaaacc', fontsize=9)
        ax.set_ylabel('Precio ($)', color='#aaaacc', fontsize=9)
        ax.tick_params(colors='#aaaacc', labelsize=8)
        ax.legend(fontsize=8, facecolor='#1a1a2e',
                  labelcolor='white', framealpha=0.8)
        ax.grid(True, alpha=0.15, color='#444466')
    
    def _plot_info(self):
        ax = self.ax_info
        ax.clear()
        ax.set_facecolor('#1a1a2e')
        ax.axis('off')
        
        hist   = self.stock['history']
        price  = self.S
        high   = float(hist['High'].max())
        low    = float(hist['Low'].min())
        change = float(hist['Close'].pct_change().iloc[-1] * 100)
        color  = '#00ff88' if change >= 0 else '#ff6b6b'
        
        ax.text(0.5, 0.95, self.stock['company'],
                transform=ax.transAxes, fontsize=10,
                color='white', fontweight='bold', ha='center', va='top')
        ax.text(0.5, 0.82, f'${price:.2f}',
                transform=ax.transAxes, fontsize=22,
                color='#00d4ff', fontweight='bold', ha='center')
        ax.text(0.5, 0.70, f'{"▲" if change >= 0 else "▼"} {abs(change):.2f}% hoy',
                transform=ax.transAxes, fontsize=11,
                color=color, ha='center')
        
        items = [
            ('Volatilidad', f'{self.sigma*100:.1f}%'),
            ('Máx 1 año',   f'${high:.2f}'),
            ('Mín 1 año',   f'${low:.2f}'),
            ('Strike',      f'${self.K}'),
            ('Vencimiento', f'{self.T*12:.1f} meses'),
            ('Tasa libre',  f'{self.r*100:.2f}%'),
        ]
        
        for i, (label, value) in enumerate(items):
            y = 0.55 - i * 0.09
            ax.text(0.05, y, label, transform=ax.transAxes,
                    fontsize=9, color='#aaaacc')
            ax.text(0.95, y, value, transform=ax.transAxes,
                    fontsize=9, color='white', ha='right', fontweight='bold')
        
        ax.set_title('Información del Activo',
                     color='white', fontsize=11, pad=8)
    
    def _plot_results(self, mc, bs):
        ax = self.ax_results
        ax.clear()
        ax.set_facecolor('#1a1a2e')
        ax.axis('off')
        
        diff = abs(mc['price'] - bs)
        
        ax.text(0.5, 0.95, 'Resultados',
                transform=ax.transAxes, fontsize=11,
                color='white', fontweight='bold', ha='center', va='top')
        
        items = [
            ('Monte Carlo',   f"${mc['price']:.4f}",  '#00d4ff'),
            ('Black-Scholes', f'${bs:.4f}',            '#ff6b6b'),
            ('Diferencia',    f'${diff:.4f}',           '#ffd700'),
            ('Error std',     f"${mc['std_error']:.4f}",'#aaaacc'),
            ('IC 95% low',    f"${mc['confidence_interval'][0]}", '#aaaacc'),
            ('IC 95% high',   f"${mc['confidence_interval'][1]}", '#aaaacc'),
            ('Simulaciones',  f"{mc['n_simulations']:,}", '#00ff88'),
        ]
        
        for i, (label, value, color) in enumerate(items):
            y = 0.82 - i * 0.11
            ax.text(0.05, y, label, transform=ax.transAxes,
                    fontsize=9, color='#aaaacc')
            ax.text(0.95, y, value, transform=ax.transAxes,
                    fontsize=9, color=color, ha='right', fontweight='bold')
    
    def _plot_greeks(self, greeks):
        ax = self.ax_greeks
        ax.clear()
        ax.set_facecolor('#1a1a2e')
        ax.axis('off')
        
        ax.text(0.5, 0.95, 'Griegas',
                transform=ax.transAxes, fontsize=11,
                color='white', fontweight='bold', ha='center', va='top')
        
        descriptions = {
            'delta': 'Si acción +$1 → opción',
            'gamma': 'Cambio en Delta',
            'theta': 'Pérdida por día',
            'vega' : 'Si vol +1% → opción',
        }
        
        for i, (greek, value) in enumerate(greeks.items()):
            y     = 0.78 - i * 0.18
            color = '#00ff88' if float(value) >= 0 else '#ff6b6b'
            ax.text(0.05, y, greek.upper(),
                    transform=ax.transAxes, fontsize=10,
                    color='#00d4ff', fontweight='bold')
            ax.text(0.95, y, str(value),
                    transform=ax.transAxes, fontsize=11,
                    color=color, ha='right', fontweight='bold')
            ax.text(0.05, y - 0.07, descriptions[greek],
                    transform=ax.transAxes, fontsize=8,
                    color='#aaaacc')
    
    def show(self):
        plt.show()


if __name__ == '__main__':
    dashboard = OptionDashboard()
    dashboard.show()
