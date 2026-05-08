import yfinance as yf
import numpy as np
from datetime import datetime, timedelta

def get_stock_data(ticker, period='1y'):
    """
    Descarga datos reales de una acción.
    
    Parámetros:
    -----------
    ticker : Símbolo de la acción (ej: 'GOOGL', 'AAPL', 'TSLA')
    period : Período histórico ('1y', '2y', '6mo')
    
    Retorna:
    --------
    Diccionario con precio actual, volatilidad histórica y datos
    """
    stock = yf.Ticker(ticker)
    hist  = stock.history(period=period)
    info  = stock.info
    
    if hist.empty:
        raise ValueError(f"No se encontraron datos para {ticker}")
    
    # Precio actual
    current_price = hist['Close'].iloc[-1]
    
    # Volatilidad histórica anualizada
    # Calculada como desviación estándar de retornos logarítmicos diarios
    log_returns = np.log(hist['Close'] / hist['Close'].shift(1)).dropna()
    historical_volatility = log_returns.std() * np.sqrt(252)
    
    # Nombre de la empresa
    company_name = info.get('longName', ticker)
    
    return {
        'ticker'    : ticker,
        'company'   : company_name,
        'price'     : round(float(current_price), 2),
        'volatility': round(float(historical_volatility), 4),
        'history'   : hist,
        'returns'   : log_returns
    }


def get_risk_free_rate():
    """
    Obtiene la tasa libre de riesgo actual (US Treasury 10Y).
    Si falla usa un valor por defecto.
    """
    try:
        tnx = yf.Ticker('^TNX')
        rate = tnx.history(period='5d')['Close'].iloc[-1] / 100
        return round(float(rate), 4)
    except:
        return 0.05  # 5% por defecto


def suggest_strike_prices(current_price, n=5):
    """
    Sugiere strike prices alrededor del precio actual.
    """
    strikes = []
    for i in range(-2, 3):
        strike = round(current_price * (1 + i * 0.05), 2)
        strikes.append(strike)
    return strikes
