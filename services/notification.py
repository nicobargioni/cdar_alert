import os
import requests
from datetime import datetime
from tabulate import tabulate
import pytz
from typing import Dict, List
from dotenv import load_dotenv

load_dotenv()

class NotificationService:
    def __init__(self):
        self.webhook_url = os.getenv('WEBHOOK_URL')
        self.timezone = pytz.timezone('America/Argentina/Buenos_Aires')
        
    def format_alert(self, alert: Dict, variations: Dict) -> str:
        """Formatea una alerta con todos los datos requeridos"""
        cedear = alert['cedear']
        data = alert['data']
        
        # Hora local Argentina
        hora_art = datetime.now(self.timezone).strftime('%H:%M:%S ART')
        
        # Construir mensaje
        lines = [
            f"🔔 **ALERTA CEDEAR**",
            f"",
            f"**Ticker:** {cedear['ticker']}",
            f"**Sector:** {cedear['sector']}",
            f"**Empresa:** {cedear['nombre']}",
            f"**Descripción:** {cedear['descripcion']}",
            f"",
            f"**Motivo:** {alert['reason']}",
            f"**Precio Actual:** ${data['current_price']:.2f}",
        ]
        
        # Agregar precio de referencia según tipo de alerta
        if alert['type'] == 'variation_vs_open':
            lines.append(f"**Precio Apertura:** ${data['open_price']:.2f}")
        elif alert['type'] == 'short_term_variation':
            lines.append(f"**Precio Anterior ({data['timeframe']}m):** ${data['old_price']:.2f}")
        elif alert['type'] == 'breakout':
            lines.append(f"**Rango 30min:** ${data['min_30min']:.2f} - ${data['max_30min']:.2f}")
            
        # Tabla de variaciones recientes
        if variations:
            lines.append(f"")
            lines.append(f"**Variaciones Recientes:**")
            
            table_data = []
            for timeframe, variation in variations.items():
                sign = '+' if variation > 0 else ''
                table_data.append([timeframe, f"{sign}{variation:.2f}%"])
                
            table = tabulate(table_data, headers=['Período', 'Variación'], 
                           tablefmt='simple', disable_numparse=True)
            lines.append(f"```\n{table}\n```")
            
        lines.append(f"")
        lines.append(f"⏰ **Hora:** {hora_art}")
        
        return '\n'.join(lines)
    
    def send_alert(self, alert: Dict, variations: Dict) -> bool:
        """Envía una alerta formateada al webhook"""
        if not self.webhook_url:
            # Si no hay webhook, imprimir en consola
            message = self.format_alert(alert, variations)
            print("\n" + "="*50)
            print(message)
            print("="*50 + "\n")
            return True
            
        try:
            message = self.format_alert(alert, variations)
            
            # Detectar tipo de webhook y enviar apropiadamente
            if 'discord' in self.webhook_url:
                payload = {'content': message}
            elif 'slack' in self.webhook_url:
                payload = {'text': message}
            elif 'telegram' in self.webhook_url:
                # Para Telegram necesitarías parsear el chat_id del URL
                payload = {'text': message, 'parse_mode': 'Markdown'}
            else:
                # Formato genérico
                payload = {'text': message, 'content': message}
                
            response = requests.post(self.webhook_url, json=payload, timeout=10)
            response.raise_for_status()
            return True
            
        except Exception as e:
            print(f"Error enviando notificación: {e}")
            return False
    
    def send_batch_alerts(self, alerts: List[Dict], price_monitor) -> List[bool]:
        """Envía múltiples alertas"""
        results = []
        
        for alert in alerts:
            ticker = alert['ticker']
            variations = price_monitor.get_recent_variations(ticker)
            result = self.send_alert(alert, variations)
            results.append(result)
            
        return results
    
    def send_status_update(self, stats: Dict):
        """Envía actualización de estado del bot"""
        hora_art = datetime.now(self.timezone).strftime('%H:%M:%S ART')
        
        message = (
            f"📊 **Estado del Bot**\n"
            f"Tickers monitoreados: {stats['tickers_monitored']}\n"
            f"Alertas totales: {stats['total_alerts']}\n"
            f"Alertas última hora: {stats['recent_alerts']}\n"
            f"Hora: {hora_art}"
        )
        
        if not self.webhook_url:
            print(message)
        else:
            try:
                if 'discord' in self.webhook_url:
                    payload = {'content': message}
                else:
                    payload = {'text': message}
                    
                requests.post(self.webhook_url, json=payload, timeout=10)
            except Exception as e:
                print(f"Error enviando estado: {e}")