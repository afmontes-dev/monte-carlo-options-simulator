import streamlit as st
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_fetcher import get_stock_data, get_risk_free_rate, suggest_strike_prices
from simulation import monte_carlo_option_price, simulate_price_paths
from black_scholes import black_scholes, option_greeks

# ─── CONFIGURACIÓN DE PÁGINA ──────────────────────────────────
st.set_page_config(
    page_title="Monte Carlo Option Pricing",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── ESTILOS CSS ──────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #0f0f1a; }
    .stApp { background-color: #0f0f1a; }
    
    .metric-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 1px solid #444466;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        margin: 5px 0;
    }
    .metric-value {
        font-size: 28px;
        font-weight: bold;
        color: #00d4ff;
    }
    .metric-label {
        font-size: 12px;
        color: #aaaacc;
        margin-top: 5px;
    }
    .metric-delta {
        font-size: 14px;
        margin-top: 5px;
    }
    .positive { color: #00ff88; }
    .negative { color: #ff6b6b; }
    .neutral  { color: #ffd700; }
    
    .kpi-section {
        background: linear-gradient(135deg, #16213e 0%, #0f3460 100%);
        border: 1px solid #0f3460;
        border-radius: 12px;
        padding: 15px;
        margin: 10px 0;
    }
    
    h1, h2, h3 { color: white !important; }
    .stSelectbox label { color: #aaaacc !important; }
    .stSlider label { color: #aaaacc !important; }
    .stRadio label { color: #aaaacc !important; }
</style>
""", unsafe_allow_html=True)


# ─── FUNCIONES DE GRÁFICAS ────────────────────────────────────

def plot_price_paths(paths, S, K, ticker):
    days  = np.arange(paths.shape[0])
    fig   = go.Figure()
    
    for i in range(min(150, paths.shape[1])):
        fig.add_trace(go.Scatter(
            x=days, y=paths[:, i],
            mode='lines',
            line=dict(color='rgba(0, 212, 255, 0.06)', width=0.5),
            showlegend=False, hoverinfo='skip'
        ))
    
    mean_path = np.mean(paths, axis=1)
    fig.add_trace(go.Scatter(
        x=days, y=mean_path,
        mode='lines',
        line=dict(color='#ff6b6b', width=2.5),
        name='Precio promedio'
    ))
    fig.add_hline(y=K, line_dash='dash', line_color='#ffd700',
                  line_width=2, annotation_text=f'Strike ${K:.2f}',
                  annotation_font_color='#ffd700')
    fig.add_hline(y=S, line_dash='dash', line_color='#00ff88',
                  line_width=2, annotation_text=f'Precio actual ${S:.2f}',
                  annotation_font_color='#00ff88')
    
    fig.update_layout(
        title=dict(text=f'Trayectorias de Precio Simuladas — {ticker}',
                   font=dict(color='white', size=14)),
        paper_bgcolor='#0f0f1a', plot_bgcolor='#1a1a2e',
        font=dict(color='#aaaacc'),
        xaxis=dict(title='Días de trading', gridcolor='#444466'),
        yaxis=dict(title='Precio ($)', gridcolor='#444466'),
        legend=dict(bgcolor='#1a1a2e', bordercolor='#444466'),
        height=380
    )
    return fig


def plot_payoff_distribution(S, K, T, r, sigma, option_type, n_sims, mc_price):
    paths        = simulate_price_paths(S, T, r, sigma, n_simulations=n_sims)
    final        = paths[-1]
    
    if option_type == 'call':
        payoffs = np.maximum(final - K, 0)
    else:
        payoffs = np.maximum(K - final, 0)
    
    disc     = np.exp(-r * T) * payoffs
    pct_win  = np.sum(payoffs > 0) / n_sims * 100
    positive = disc[disc > 0]
    
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=positive, nbinsx=80,
        marker_color='#00ff88', opacity=0.75,
        name='Ganancias'
    ))
    fig.add_vline(x=mc_price, line_dash='dash', line_color='#ff6b6b',
                  line_width=2,
                  annotation_text=f'Precio opción: ${mc_price:.2f}',
                  annotation_font_color='#ff6b6b')
    
    fig.update_layout(
        title=dict(
            text=f'Distribución de Ganancias {option_type.upper()} — {pct_win:.1f}% en ganancia',
            font=dict(color='white', size=14)),
        paper_bgcolor='#0f0f1a', plot_bgcolor='#1a1a2e',
        font=dict(color='#aaaacc'),
        xaxis=dict(title='Ganancia ($)', gridcolor='#444466'),
        yaxis=dict(title='Frecuencia', gridcolor='#444466'),
        height=380
    )
    return fig


def plot_volatility_comparison(S, K, T, r, sigma, option_type):
    sigmas    = np.linspace(0.05, 0.70, 20)
    mc_prices = [monte_carlo_option_price(S, K, T, r, s, option_type, 5000)['price']
                 for s in sigmas]
    bs_prices = [black_scholes(S, K, T, r, s, option_type) for s in sigmas]
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=sigmas * 100, y=mc_prices,
        mode='lines+markers',
        line=dict(color='#00d4ff', width=2),
        marker=dict(size=6), name='Monte Carlo'
    ))
    fig.add_trace(go.Scatter(
        x=sigmas * 100, y=bs_prices,
        mode='lines+markers',
        line=dict(color='#ff6b6b', width=2, dash='dash'),
        marker=dict(size=6, symbol='square'), name='Black-Scholes'
    ))
    fig.add_vline(x=sigma * 100, line_dash='dot', line_color='#ffd700',
                  line_width=2,
                  annotation_text=f'Vol actual: {sigma*100:.0f}%',
                  annotation_font_color='#ffd700')
    
    fig.update_layout(
        title=dict(text='Precio de Opción vs Volatilidad',
                   font=dict(color='white', size=14)),
        paper_bgcolor='#0f0f1a', plot_bgcolor='#1a1a2e',
        font=dict(color='#aaaacc'),
        xaxis=dict(title='Volatilidad (%)', gridcolor='#444466'),
        yaxis=dict(title='Precio ($)', gridcolor='#444466'),
        legend=dict(bgcolor='#1a1a2e', bordercolor='#444466'),
        height=380
    )
    return fig


def plot_price_history(history, ticker):
    fig = go.Figure()
    fig.add_trace(go.Candlestick(
        x=history.index,
        open=history['Open'],
        high=history['High'],
        low=history['Low'],
        close=history['Close'],
        name=ticker,
        increasing_line_color='#00ff88',
        decreasing_line_color='#ff6b6b'
    ))
    fig.update_layout(
        title=dict(text=f'Historial de Precio — {ticker} (1 año)',
                   font=dict(color='white', size=14)),
        paper_bgcolor='#0f0f1a', plot_bgcolor='#1a1a2e',
        font=dict(color='#aaaacc'),
        xaxis=dict(title='Fecha', gridcolor='#444466',
                   rangeslider=dict(visible=False)),
        yaxis=dict(title='Precio ($)', gridcolor='#444466'),
        height=380
    )
    return fig


# ─── SIDEBAR ──────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Parámetros")
    st.markdown("---")
    
    ticker = st.text_input(
        "Símbolo de la acción",
        value="GOOGL",
        help="Ejemplos: AAPL, TSLA, MSFT, AMZN, NVDA"
    ).upper()
    
    st.markdown("### Opción")
    option_type = st.radio(
        "Tipo de opción",
        options=['call', 'put'],
        format_func=lambda x: f"{'📈 CALL — apostar a que sube' if x == 'call' else '📉 PUT — apostar a que baja'}"
    )
    
    meses = st.slider(
        "Vencimiento (meses)",
        min_value=1, max_value=12, value=3
    )
    
    strike_pct = st.slider(
        "Strike price (% sobre precio actual)",
        min_value=-20, max_value=20, value=5,
        help="0% = at the money | +5% = out of the money | -5% = in the money"
    )
    
    n_sims = st.select_slider(
        "Número de simulaciones",
        options=[5000, 10000, 25000, 50000, 100000],
        value=10000
    )
    
    st.markdown("---")
    run_btn = st.button("▶  EJECUTAR SIMULACIÓN", use_container_width=True)
    
    st.markdown("---")
    st.markdown("### 📚 Tickers populares")
    col1, col2 = st.columns(2)
    with col1:
        st.code("AAPL\nGOOGL\nMSFT\nAMZN")
    with col2:
        st.code("TSLA\nNVDA\nMETA\nSPY")


# ─── MAIN ─────────────────────────────────────────────────────
st.markdown("# 📈 Monte Carlo Option Pricing Simulator")
st.markdown("**Nauta Systems** — Simulador de opciones financieras con datos reales")
st.markdown("---")

if 'data' not in st.session_state or run_btn or st.session_state.get('ticker') != ticker:
    
    with st.spinner(f'Cargando datos de {ticker}...'):
        try:
            stock = get_stock_data(ticker)
            r     = get_risk_free_rate()
            
            S     = stock['price']
            sigma = stock['volatility']
            T     = meses / 12
            K     = round(S * (1 + strike_pct / 100), 2)
            
            mc     = monte_carlo_option_price(S, K, T, r, sigma, option_type, n_sims)
            bs     = black_scholes(S, K, T, r, sigma, option_type)
            greeks = option_greeks(S, K, T, r, sigma)
            paths  = simulate_price_paths(S, T, r, sigma, n_simulations=500)
            
            st.session_state.data    = stock
            st.session_state.mc      = mc
            st.session_state.bs      = bs
            st.session_state.greeks  = greeks
            st.session_state.paths   = paths
            st.session_state.params  = dict(S=S, K=K, T=T, r=r,
                                             sigma=sigma, option_type=option_type,
                                             n_sims=n_sims)
            st.session_state.ticker  = ticker
            
        except Exception as e:
            st.error(f"❌ Error cargando {ticker}: {e}")
            st.stop()

# ─── CARGAR ESTADO ────────────────────────────────────────────
stock   = st.session_state.data
mc      = st.session_state.mc
bs      = st.session_state.bs
greeks  = st.session_state.greeks
paths   = st.session_state.paths
params  = st.session_state.params
S, K, T, r, sigma = params['S'], params['K'], params['T'], params['r'], params['sigma']
opt     = params['option_type']
n_sims  = params['n_sims']

# ─── HEADER INFO ──────────────────────────────────────────────
hist    = stock['history']
change  = float(hist['Close'].pct_change().iloc[-1] * 100)
ch_icon = "▲" if change >= 0 else "▼"
ch_col  = "positive" if change >= 0 else "negative"

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">${S:.2f}</div>
        <div class="metric-label">{stock['company']}</div>
        <div class="metric-delta {ch_col}">{ch_icon} {abs(change):.2f}% hoy</div>
    </div>""", unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value" style="color:#00ff88">${mc['price']:.2f}</div>
        <div class="metric-label">Precio Opción (MC)</div>
        <div class="metric-delta neutral">{opt.upper()}</div>
    </div>""", unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value" style="color:#ff6b6b">${bs:.2f}</div>
        <div class="metric-label">Precio Opción (BS)</div>
        <div class="metric-delta neutral">Diferencia: ${abs(mc['price']-bs):.4f}</div>
    </div>""", unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value" style="color:#ffd700">{sigma*100:.1f}%</div>
        <div class="metric-label">Volatilidad Histórica</div>
        <div class="metric-delta neutral">Anualizada</div>
    </div>""", unsafe_allow_html=True)

with col5:
    pct_win = 0
    try:
        p_paths  = simulate_price_paths(S, T, r, sigma, n_simulations=5000)
        p_final  = p_paths[-1]
        p_pays   = np.maximum(p_final - K, 0) if opt == 'call' else np.maximum(K - p_final, 0)
        pct_win  = np.sum(p_pays > 0) / 5000 * 100
    except:
        pass
    
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-value" style="color:#00d4ff">{pct_win:.1f}%</div>
        <div class="metric-label">Probabilidad de Ganancia</div>
        <div class="metric-delta neutral">{n_sims:,} simulaciones</div>
    </div>""", unsafe_allow_html=True)

st.markdown("---")

# ─── KPIs ─────────────────────────────────────────────────────
st.markdown("### 📊 KPIs de la Opción")

k1, k2, k3, k4, k5, k6 = st.columns(6)

high_52 = float(hist['High'].max())
low_52  = float(hist['Low'].min())
rng_pct = (S - low_52) / (high_52 - low_52) * 100

moneyness = "🟢 In the Money" if (
    (opt == 'call' and S > K) or (opt == 'put' and S < K)
) else "🔴 Out of the Money" if (
    (opt == 'call' and S < K) or (opt == 'put' and S > K)
) else "🟡 At the Money"

with k1:
    st.metric("Strike Price", f"${K:.2f}",
              delta=f"{strike_pct:+.0f}% del precio")
with k2:
    st.metric("Vencimiento", f"{meses} meses",
              delta=f"{int(T*252)} días hábiles")
with k3:
    st.metric("IC 95% Low", f"${mc['confidence_interval'][0]}")
with k4:
    st.metric("IC 95% High", f"${mc['confidence_interval'][1]}")
with k5:
    st.metric("Máx 52 semanas", f"${high_52:.2f}")
with k6:
    st.metric("Mín 52 semanas", f"${low_52:.2f}")

st.markdown(f"**Estado de la opción:** {moneyness} &nbsp;|&nbsp; "
            f"**Rango 52 sem:** {rng_pct:.0f}% desde el mínimo &nbsp;|&nbsp; "
            f"**Error estándar MC:** ${mc['std_error']:.4f}")

st.markdown("---")

# ─── GRIEGAS ──────────────────────────────────────────────────
st.markdown("### 🔢 Griegas")
g1, g2, g3, g4 = st.columns(4)

with g1:
    st.metric("Delta Δ", greeks['delta'],
              help="Si la acción sube $1, la opción sube este valor")
with g2:
    st.metric("Gamma Γ", greeks['gamma'],
              help="Velocidad de cambio del Delta")
with g3:
    st.metric("Theta Θ", greeks['theta'],
              help="Pérdida de valor por día que pasa")
with g4:
    st.metric("Vega ν", greeks['vega'],
              help="Cambio en precio si volatilidad sube 1%")

st.markdown("---")

# ─── GRÁFICAS ─────────────────────────────────────────────────
st.markdown("### 📈 Análisis Visual")

tab1, tab2, tab3, tab4 = st.tabs([
    "🌊 Trayectorias",
    "📊 Distribución de Ganancias",
    "📉 Volatilidad vs Precio",
    "🕯️ Historial de Precio"
])

with tab1:
    st.plotly_chart(
        plot_price_paths(paths, S, K, ticker),
        use_container_width=True
    )

with tab2:
    st.plotly_chart(
        plot_payoff_distribution(S, K, T, r, sigma, opt, n_sims, mc['price']),
        use_container_width=True
    )

with tab3:
    st.plotly_chart(
        plot_volatility_comparison(S, K, T, r, sigma, opt),
        use_container_width=True
    )

with tab4:
    st.plotly_chart(
        plot_price_history(stock['history'], ticker),
        use_container_width=True
    )

# ─── FOOTER ───────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<div style='text-align:center; color:#444466; font-size:12px'>"
    "Monte Carlo Option Pricing Simulator · Nauta Systems · Andres Montes"
    "</div>",
    unsafe_allow_html=True
)
