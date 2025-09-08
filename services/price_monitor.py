from datetime import datetime, timedelta
from collections import defaultdict
import yfinance as yf
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class PriceMonitor:
    def __init__(self):
        self.price_history = defaultdict(list)
        self.daily_open = {}
        self.last_prices = {}
        self.max_min_30 = {}
        
    def fetch_prices(self, cedears: List[Dict]) -> Dict:
        """Obtiene precios actuales de todos los CEDEARs"""
        prices = {}
        
        for cedear in cedears:
            try:
                price_data = self._fetch_single_price(cedear['byma'])
                if price_data:
                    ticker = cedear['ticker']
                    prices[ticker] = price_data
                    self._update_price_history(ticker, price_data)
            except Exception as e:
                print(f"Error obteniendo precio de {cedear['ticker']}: {e}")
                
        return prices
    
    def _fetch_single_price(self, symbol: str) -> Dict:
        """
        Obtiene precio real de un CEDEAR desde Yahoo Finance
        Los CEDEARs en Yahoo Finance tienen el sufijo .BA (Buenos Aires)
        """
        try:
            # Agregar sufijo .BA para CEDEARs en BYMA
            yahoo_symbol = f"{symbol}.BA"
            ticker = yf.Ticker(yahoo_symbol)
            
            # Obtener datos en tiempo real
            info = ticker.info
            
            # Si no hay info, intentar con datos históricos recientes
            if not info or 'regularMarketPrice' not in info:
                hist = ticker.history(period="1d", interval="1m")
                if hist.empty:
                    logger.warning(f"No se encontraron datos para {symbol}")
                    return None
                    
                last_price = hist['Close'].iloc[-1]
                volume = hist['Volume'].iloc[-1] if 'Volume' in hist else 0
            else:
                last_price = info.get('regularMarketPrice', info.get('currentPrice', 0))
                volume = info.get('regularMarketVolume', info.get('volume', 0))
            
            if last_price == 0:
                logger.warning(f"Precio 0 para {symbol}")
                return None
                
            return {
                'symbol': symbol,
                'price': round(float(last_price), 2),
                'volume': int(volume) if volume else 0,
                'timestamp': datetime.now(),
                'bid': round(float(last_price) * 0.995, 2),
                'ask': round(float(last_price) * 1.005, 2)
            }
            
        except Exception as e:
            logger.error(f"Error obteniendo precio de {symbol}: {e}")
            return None
    
    def _update_price_history(self, ticker: str, price_data: Dict):
        """Actualiza el historial de precios"""
        # Agregar al historial
        self.price_history[ticker].append({
            'price': price_data['price'],
            'timestamp': price_data['timestamp']
        })
        
        # Limpiar historial viejo (mantener últimas 2 horas)
        two_hours_ago = datetime.now() - timedelta(hours=2)
        self.price_history[ticker] = [
            p for p in self.price_history[ticker] 
            if p['timestamp'] > two_hours_ago
        ]
        
        # Actualizar precio actual
        self.last_prices[ticker] = price_data['price']
        
        # Guardar precio de apertura
        if ticker not in self.daily_open:
            self.daily_open[ticker] = price_data['price']
            
        # Actualizar máximo/mínimo de 30 minutos
        self._update_max_min_30(ticker)
    
    def _update_max_min_30(self, ticker: str):
        """Actualiza máximo y mínimo de los últimos 30 minutos"""
        thirty_min_ago = datetime.now() - timedelta(minutes=30)
        recent_prices = [
            p['price'] for p in self.price_history[ticker]
            if p['timestamp'] > thirty_min_ago
        ]
        
        if recent_prices:
            self.max_min_30[ticker] = {
                'max': max(recent_prices),
                'min': min(recent_prices),
                'timestamp': datetime.now()
            }
    
    def get_price_variation(self, ticker: str, minutes: int) -> Optional[Dict]:
        """Calcula variación de precio en N minutos"""
        if ticker not in self.price_history or len(self.price_history[ticker]) < 2:
            return None
            
        time_ago = datetime.now() - timedelta(minutes=minutes)
        history = self.price_history[ticker]
        
        # Buscar precio más cercano al tiempo objetivo
        old_price = None
        for price_point in history:
            if price_point['timestamp'] >= time_ago:
                old_price = price_point
                break
                
        if not old_price:
            return None
            
        current_price = history[-1]['price']
        old_price_value = old_price['price']
        
        return {
            'old_price': old_price_value,
            'current_price': current_price,
            'variation': ((current_price - old_price_value) / old_price_value) * 100,
            'timeframe': minutes
        }
    
    def get_variation_vs_open(self, ticker: str) -> Optional[Dict]:
        """Calcula variación vs precio de apertura"""
        if ticker not in self.daily_open or ticker not in self.last_prices:
            return None
            
        open_price = self.daily_open[ticker]
        current_price = self.last_prices[ticker]
        
        return {
            'open_price': open_price,
            'current_price': current_price,
            'variation': ((current_price - open_price) / open_price) * 100
        }
    
    def get_breakout_info(self, ticker: str) -> Optional[Dict]:
        """Detecta si hay breakout del rango de 30 minutos"""
        if ticker not in self.max_min_30 or ticker not in self.last_prices:
            return None
            
        current_price = self.last_prices[ticker]
        max_min = self.max_min_30[ticker]
        
        return {
            'current_price': current_price,
            'max_30min': max_min['max'],
            'min_30min': max_min['min'],
            'is_breakout_up': current_price > max_min['max'],
            'is_breakout_down': current_price < max_min['min']
        }
    
    def get_recent_variations(self, ticker: str) -> Dict:
        """Obtiene variaciones recientes en múltiples timeframes"""
        variations = {}
        timeframes = [10, 30, 60]  # minutos
        
        for minutes in timeframes:
            var_data = self.get_price_variation(ticker, minutes)
            if var_data:
                variations[f'{minutes}m'] = round(var_data['variation'], 2)
                
        return variations
    
    def reset_daily_data(self):
        """Resetea datos diarios (llamar al inicio del día de trading)"""
        self.daily_open.clear()
        self.price_history.clear()
        self.max_min_30.clear()