from datetime import datetime, timedelta
from typing import List, Dict, Optional
import os
from dotenv import load_dotenv

load_dotenv()

class AlertEngine:
    def __init__(self, price_monitor):
        self.price_monitor = price_monitor
        self.alert_history = {}
        
        # Configuración de umbrales
        self.threshold_vs_open = float(os.getenv('THRESHOLD_VS_OPEN', 2.0))
        self.threshold_short_term = float(os.getenv('THRESHOLD_SHORT_TERM', 1.0))
        self.short_term_minutes = int(os.getenv('SHORT_TERM_MINUTES', 10))
        self.alert_cooldown = int(os.getenv('ALERT_COOLDOWN', 5)) * 60  # en segundos
        
    def check_alerts(self, ticker: str, cedear: Dict) -> List[Dict]:
        """Verifica todas las reglas de alerta para un ticker"""
        alerts = []
        
        # Verificar cooldown
        if self._is_in_cooldown(ticker):
            return alerts
            
        # Regla 1: Variación vs apertura
        vs_open = self.price_monitor.get_variation_vs_open(ticker)
        if vs_open and abs(vs_open['variation']) >= self.threshold_vs_open:
            alerts.append({
                'type': 'variation_vs_open',
                'ticker': ticker,
                'cedear': cedear,
                'data': vs_open,
                'reason': f"{'📈' if vs_open['variation'] > 0 else '📉'} {vs_open['variation']:.2f}% vs apertura",
                'severity': 'high' if abs(vs_open['variation']) > 5 else 'medium'
            })
            
        # Regla 2: Variación en N minutos
        short_term = self.price_monitor.get_price_variation(ticker, self.short_term_minutes)
        if short_term and abs(short_term['variation']) >= self.threshold_short_term:
            alerts.append({
                'type': 'short_term_variation',
                'ticker': ticker,
                'cedear': cedear,
                'data': short_term,
                'reason': f"{'🚀' if short_term['variation'] > 0 else '💥'} {short_term['variation']:.2f}% en {short_term['timeframe']} minutos",
                'severity': 'high' if abs(short_term['variation']) > 2 else 'medium'
            })
            
        # Regla 3: Breakout
        breakout = self.price_monitor.get_breakout_info(ticker)
        if breakout and (breakout['is_breakout_up'] or breakout['is_breakout_down']):
            if breakout['is_breakout_up']:
                reason = f"⬆️ Rompió máximo de 30min (${breakout['max_30min']:.2f})"
            else:
                reason = f"⬇️ Rompió mínimo de 30min (${breakout['min_30min']:.2f})"
                
            alerts.append({
                'type': 'breakout',
                'ticker': ticker,
                'cedear': cedear,
                'data': breakout,
                'reason': reason,
                'severity': 'high'
            })
            
        # Si hay alertas, actualizar historial
        if alerts:
            self._update_alert_history(ticker)
            
        return alerts
    
    def check_all_cedears(self, cedears: List[Dict]) -> List[Dict]:
        """Verifica alertas para todos los CEDEARs"""
        all_alerts = []
        
        for cedear in cedears:
            ticker = cedear['ticker']
            if ticker in self.price_monitor.last_prices:
                alerts = self.check_alerts(ticker, cedear)
                all_alerts.extend(alerts)
                
        return all_alerts
    
    def _is_in_cooldown(self, ticker: str) -> bool:
        """Verifica si un ticker está en período de cooldown"""
        if ticker not in self.alert_history:
            return False
            
        last_alert = self.alert_history[ticker]
        return (datetime.now() - last_alert).total_seconds() < self.alert_cooldown
    
    def _update_alert_history(self, ticker: str):
        """Actualiza el historial de alertas"""
        self.alert_history[ticker] = datetime.now()
        
    def get_alert_stats(self) -> Dict:
        """Obtiene estadísticas de alertas"""
        now = datetime.now()
        last_hour = now - timedelta(hours=1)
        
        recent_alerts = sum(
            1 for time in self.alert_history.values()
            if time > last_hour
        )
        
        return {
            'total_alerts': len(self.alert_history),
            'recent_alerts': recent_alerts,
            'tickers_monitored': len(self.price_monitor.last_prices)
        }