#!/usr/bin/env python3

import os
import threading
import time
import logging
from datetime import datetime
from flask import Flask, jsonify
import pytz
from dotenv import load_dotenv

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Cargar configuración
load_dotenv()

# Importar módulos locales
from config.cedears import get_all_cedears
from services.price_monitor import PriceMonitor
from services.alert_engine import AlertEngine
from services.telegram_notification import TelegramNotificationService

# Flask app para Cloud Run health checks
app = Flask(__name__)

# Instancias globales
bot = None
monitor_thread = None

class CEDEARAlertBot:
    def __init__(self):
        self.cedears = get_all_cedears()
        self.price_monitor = PriceMonitor()
        self.alert_engine = AlertEngine(self.price_monitor)
        self.notification_service = TelegramNotificationService()
        
        # Configuración
        self.monitoring_interval = int(os.getenv('MONITORING_INTERVAL', 60))
        self.timezone = pytz.timezone('America/Argentina/Buenos_Aires')
        self.running = False
        self.last_run = None
        self.market_was_open = False
        self.stats = {
            'total_alerts': 0,
            'recent_alerts': 0,
            'tickers_monitored': 0,
            'last_check': None
        }
        
        logger.info(f"Bot inicializado - Monitoreando {len(self.cedears)} CEDEARs")
    
    def monitor_cycle(self):
        """Ciclo principal de monitoreo"""
        try:
            start_time = datetime.now(self.timezone)
            logger.info(f"Iniciando ciclo de monitoreo - {start_time.strftime('%H:%M:%S ART')}")
            
            # Obtener precios actuales
            prices = self.price_monitor.fetch_prices(self.cedears)
            logger.info(f"Precios obtenidos para {len(prices)} tickers")
            
            # Verificar alertas
            alerts = self.alert_engine.check_all_cedears(self.cedears)
            
            if alerts:
                logger.info(f"{len(alerts)} alertas detectadas")
                self.notification_service.send_batch_alerts(alerts, self.price_monitor)
                self.stats['total_alerts'] += len(alerts)
                self.stats['recent_alerts'] = len(alerts)
            
            # Actualizar estadísticas
            alert_stats = self.alert_engine.get_alert_stats()
            self.stats.update(alert_stats)
            self.stats['last_check'] = start_time.isoformat()
            self.last_run = start_time
            
            # Log estadísticas cada 10 ciclos
            if hasattr(self, 'cycle_count'):
                self.cycle_count += 1
            else:
                self.cycle_count = 1
            
            if self.cycle_count % 10 == 0:
                self.notification_service.send_status_update(self.stats)
                logger.info(f"Stats: {self.stats}")
                
        except Exception as e:
            logger.error(f"Error en ciclo de monitoreo: {e}", exc_info=True)
    
    def run_monitoring_loop(self):
        """Loop principal de monitoreo en thread separado"""
        self.running = True
        logger.info("Loop de monitoreo iniciado")
        
        # Enviar mensaje de inicio
        try:
            self.notification_service.send_startup_message()
        except Exception as e:
            logger.error(f"Error enviando mensaje de inicio: {e}")
        
        while self.running:
            try:
                # Verificar cambios de estado del mercado
                is_open = self.is_market_open()
                
                # Detectar apertura de mercado
                if is_open and not self.market_was_open:
                    self.notification_service.send_market_open_message()
                    self.price_monitor.reset_daily_data()
                    self.market_was_open = True
                    logger.info("Mercado abierto - Datos reseteados")
                
                # Detectar cierre de mercado
                elif not is_open and self.market_was_open:
                    self.notification_service.send_market_close_message()
                    self.market_was_open = False
                    logger.info("Mercado cerrado")
                
                # Solo monitorear si el mercado está abierto
                if is_open:
                    self.monitor_cycle()
                
                time.sleep(self.monitoring_interval)
            except Exception as e:
                logger.error(f"Error en loop de monitoreo: {e}", exc_info=True)
                time.sleep(30)  # Esperar 30 segundos en caso de error
    
    def start(self):
        """Inicia el bot en un thread separado"""
        if not self.running:
            self.running = True
            monitor_thread = threading.Thread(target=self.run_monitoring_loop, daemon=True)
            monitor_thread.start()
            logger.info("Bot iniciado en thread separado")
            return True
        return False
    
    def stop(self):
        """Detiene el bot"""
        self.running = False
        try:
            self.notification_service.send_shutdown_message("Detenido por usuario")
        except Exception as e:
            logger.error(f"Error enviando mensaje de parada: {e}")
        logger.info("Bot detenido")
    
    def get_status(self):
        """Obtiene el estado actual del bot"""
        return {
            'running': self.running,
            'last_run': self.last_run.isoformat() if self.last_run else None,
            'stats': self.stats,
            'monitoring_interval': self.monitoring_interval,
            'cedears_count': len(self.cedears)
        }

# Endpoints Flask para Cloud Run
@app.route('/')
def index():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'CEDEAR Alert Bot',
        'version': '1.0.0'
    })

@app.route('/status')
def status():
    """Estado del bot"""
    if bot:
        return jsonify(bot.get_status())
    return jsonify({'error': 'Bot not initialized'}), 500

@app.route('/trigger')
def trigger():
    """Trigger manual para ejecutar un ciclo de monitoreo"""
    if bot:
        threading.Thread(target=bot.monitor_cycle, daemon=True).start()
        return jsonify({'message': 'Monitor cycle triggered'})
    return jsonify({'error': 'Bot not initialized'}), 500

@app.route('/start')
def start_bot():
    """Inicia el bot"""
    global bot
    if not bot:
        bot = CEDEARAlertBot()
    
    if bot.start():
        return jsonify({'message': 'Bot started successfully'})
    return jsonify({'message': 'Bot already running'})

@app.route('/stop')
def stop_bot():
    """Detiene el bot"""
    if bot:
        bot.stop()
        return jsonify({'message': 'Bot stopped'})
    return jsonify({'error': 'Bot not initialized'}), 500

# Inicializar bot al arrancar
def initialize():
    """Inicializa el bot al arrancar el servidor"""
    global bot
    bot = CEDEARAlertBot()
    bot.start()
    logger.info("Bot auto-iniciado con el servidor")

# Si se ejecuta directamente (no via gunicorn)
if __name__ == '__main__':
    initialize()
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=False)
else:
    # Cuando se ejecuta con gunicorn
    initialize()