from flask import Flask, jsonify, request
from flask_cors import CORS
import yfinance as yf
import pandas as pd
import numpy as np
import os

app = Flask(__name__)
CORS(app)  # Permite chamadas do Google Sheets

def calculate_rsi(prices, period=14):
    """Calcula o RSI"""
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi.iloc[-1]

@app.route('/')
def home():
    """Página inicial"""
    return jsonify({
        'status': 'online',
        'endpoints': {
            'rsi': '/rsi?ticker=AAPL&period=14&days=100',
            'health': '/health'
        }
    })

@app.route('/health')
def health():
    """Endpoint de saúde"""
    return jsonify({'status': 'healthy'})

@app.route('/rsi')
def get_rsi():
    """Endpoint para calcular RSI"""
    ticker = request.args.get('ticker', 'AAPL').upper()
    periodo = int(request.args.get('period', 14))
    dias = int(request.args.get('days', 100))
    
    try:
        # Buscar dados
        acao = yf.Ticker(ticker)
        hist = acao.history(period=f"{dias}d")
        
        if hist.empty or len(hist) < periodo:
            return jsonify({
                'error': f'Dados insuficientes para {ticker}',
                'rsi': None
            }), 404
            
        rsi_value = calculate_rsi(hist['Close'], periodo)
        
        return jsonify({
            'ticker': ticker,
            'rsi': round(rsi_value, 2),
            'period': periodo,
            'days': dias,
            'price': round(hist['Close'].iloc[-1], 2),
            'date': hist.index[-1].strftime('%Y-%m-%d')
        })
    
    except Exception as e:
        return jsonify({
            'error': str(e),
            'ticker': ticker,
            'rsi': None
        }), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)