import os
import asyncio
from datetime import datetime
from tabulate import tabulate
import pytz
from typing import Dict, List
from dotenv import load_dotenv
from telegram import Bot
from telegram.constants import ParseMode
import logging

load_dotenv()
logger = logging.getLogger(__name__)

class TelegramNotificationService:
    def __init__(self):
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.chat_id = os.getenv('TELEGRAM_CHAT_ID')
        self.timezone = pytz.timezone('America/Argentina/Buenos_Aires')
        
        if self.bot_token and self.chat_id:
            self.bot = Bot(token=self.bot_token)
            logger.info("Telegram bot configurado correctamente")
        else:
            self.bot = None
            logger.warning("Telegram no configurado. Falta BOT_TOKEN o CHAT_ID")
    
    def format_alert(self, alert: Dict, variations: Dict) -> str:
        """Formatea una alerta para Telegram con Markdown"""
        cedear = alert['cedear']
        data = alert['data']
        
        # Hora local Argentina
        hora_art = datetime.now(self.timezone).strftime('%H:%M:%S')
        
        # Construir mensaje con formato Telegram Markdown
        lines = [
            "🔔 *ALERTA CEDEAR*",
            "",
            f"*Ticker:* {cedear['ticker']}",
            f"*Sector:* {cedear['sector']}",
            f"*Empresa:* {cedear['nombre']}",
            f"*Descripción:* _{cedear['descripcion']}_",
            "",
            f"*Motivo:* {alert['reason']}",
            f"*Precio Actual:* ${data['current_price']:.2f}",
        ]
        
        # Agregar precio de referencia según tipo de alerta
        if alert['type'] == 'variation_vs_open':
            lines.append(f"*Precio Apertura:* ${data['open_price']:.2f}")
        elif alert['type'] == 'short_term_variation':
            lines.append(f"*Precio Anterior ({data['timeframe']}m):* ${data['old_price']:.2f}")
        elif alert['type'] == 'breakout':
            lines.append(f"*Rango 30min:* ${data['min_30min']:.2f} - ${data['max_30min']:.2f}")
        
        # Tabla de variaciones recientes
        if variations:
            lines.append("")
            lines.append("*Variaciones Recientes:*")
            lines.append("```")
            
            # Crear tabla simple
            for timeframe, variation in variations.items():
                sign = '+' if variation > 0 else ''
                lines.append(f"{timeframe:5} {sign}{variation:6.2f}%")
                
            lines.append("```")
        
        lines.append("")
        lines.append(f"⏰ *Hora:* {hora_art} ART")
        
        # Agregar tags para filtros
        severity_emoji = "🔴" if alert['severity'] == 'high' else "🟡"
        lines.append(f"\n{severity_emoji} #{cedear['ticker']} #{cedear['sector'].replace(' ', '')}")
        
        return '\n'.join(lines)
    
    async def send_alert_async(self, alert: Dict, variations: Dict) -> bool:
        """Envía una alerta a Telegram de forma asíncrona"""
        if not self.bot:
            # Si no hay bot configurado, imprimir en consola
            message = self.format_alert(alert, variations)
            print("\n" + "="*50)
            print(message.replace('*', '').replace('_', '').replace('`', ''))
            print("="*50 + "\n")
            return True
        
        try:
            message = self.format_alert(alert, variations)
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode=ParseMode.MARKDOWN
            )
            logger.info(f"Alerta enviada para {alert['ticker']}")
            return True
            
        except Exception as e:
            logger.error(f"Error enviando alerta Telegram: {e}")
            return False
    
    def send_alert(self, alert: Dict, variations: Dict) -> bool:
        """Wrapper síncrono para enviar alertas"""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        return loop.run_until_complete(self.send_alert_async(alert, variations))
    
    def send_batch_alerts(self, alerts: List[Dict], price_monitor) -> List[bool]:
        """Envía múltiples alertas"""
        results = []
        
        for alert in alerts:
            ticker = alert['ticker']
            variations = price_monitor.get_recent_variations(ticker)
            result = self.send_alert(alert, variations)
            results.append(result)
            
        return results
    
    async def send_status_update_async(self, stats: Dict):
        """Envía actualización de estado del bot"""
        hora_art = datetime.now(self.timezone).strftime('%H:%M:%S')
        
        message = (
            "📊 *Estado del Bot*\n\n"
            f"• Tickers monitoreados: {stats['tickers_monitored']}\n"
            f"• Alertas totales: {stats['total_alerts']}\n"
            f"• Alertas última hora: {stats['recent_alerts']}\n"
            f"• Hora: {hora_art} ART"
        )
        
        if not self.bot:
            print(message.replace('*', ''))
        else:
            try:
                await self.bot.send_message(
                    chat_id=self.chat_id,
                    text=message,
                    parse_mode=ParseMode.MARKDOWN
                )
            except Exception as e:
                logger.error(f"Error enviando estado: {e}")
    
    def send_status_update(self, stats: Dict):
        """Wrapper síncrono para enviar estado"""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        loop.run_until_complete(self.send_status_update_async(stats))
    
    async def send_startup_message_async(self):
        """Envía mensaje de inicio del bot"""
        hora_art = datetime.now(self.timezone).strftime('%H:%M:%S')
        
        message = (
            "🚀 *Bot de Alertas CEDEARs INICIADO*\n\n"
            "✅ Sistema activo y monitoreando\n"
            f"📊 27 CEDEARs en vigilancia\n"
            f"⏱️ Intervalo: 60 segundos\n"
            f"🎯 Umbrales: ±2% apertura, ±1% 10min\n"
            f"⏰ Hora: {hora_art} ART\n\n"
            "_Comenzando monitoreo de mercado..._"
        )
        
        if not self.bot:
            print(message.replace('*', '').replace('_', ''))
        else:
            try:
                await self.bot.send_message(
                    chat_id=self.chat_id,
                    text=message,
                    parse_mode=ParseMode.MARKDOWN
                )
                logger.info("Mensaje de inicio enviado")
            except Exception as e:
                logger.error(f"Error enviando mensaje de inicio: {e}")
    
    def send_startup_message(self):
        """Wrapper síncrono para mensaje de inicio"""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        loop.run_until_complete(self.send_startup_message_async())
    
    async def send_shutdown_message_async(self, reason="Manual"):
        """Envía mensaje de parada del bot"""
        hora_art = datetime.now(self.timezone).strftime('%H:%M:%S')
        
        message = (
            "🛑 *Bot de Alertas CEDEARs DETENIDO*\n\n"
            f"📍 Razón: {reason}\n"
            f"⏰ Hora: {hora_art} ART\n\n"
            "_El monitoreo ha sido suspendido_"
        )
        
        if not self.bot:
            print(message.replace('*', '').replace('_', ''))
        else:
            try:
                await self.bot.send_message(
                    chat_id=self.chat_id,
                    text=message,
                    parse_mode=ParseMode.MARKDOWN
                )
                logger.info("Mensaje de parada enviado")
            except Exception as e:
                logger.error(f"Error enviando mensaje de parada: {e}")
    
    def send_shutdown_message(self, reason="Manual"):
        """Wrapper síncrono para mensaje de parada"""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        loop.run_until_complete(self.send_shutdown_message_async(reason))
    
    async def send_market_open_message_async(self):
        """Envía mensaje cuando abre el mercado"""
        hora_art = datetime.now(self.timezone).strftime('%H:%M:%S')
        
        message = (
            "🔔 *APERTURA DE MERCADO*\n\n"
            "🏛️ BYMA ha iniciado operaciones\n"
            f"⏰ Hora: {hora_art} ART\n"
            "📈 Monitoreando movimientos de precios\n\n"
            "_Las alertas están activas_"
        )
        
        if not self.bot:
            print(message.replace('*', '').replace('_', ''))
        else:
            try:
                await self.bot.send_message(
                    chat_id=self.chat_id,
                    text=message,
                    parse_mode=ParseMode.MARKDOWN
                )
            except Exception as e:
                logger.error(f"Error enviando mensaje de apertura: {e}")
    
    def send_market_open_message(self):
        """Wrapper síncrono para mensaje de apertura"""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        loop.run_until_complete(self.send_market_open_message_async())
    
    async def send_market_close_message_async(self):
        """Envía mensaje cuando cierra el mercado"""
        hora_art = datetime.now(self.timezone).strftime('%H:%M:%S')
        
        message = (
            "🔔 *CIERRE DE MERCADO*\n\n"
            "🏛️ BYMA ha finalizado operaciones\n"
            f"⏰ Hora: {hora_art} ART\n"
            "😴 Bot en espera hasta próxima apertura\n\n"
            "_Alertas suspendidas hasta mañana_"
        )
        
        if not self.bot:
            print(message.replace('*', '').replace('_', ''))
        else:
            try:
                await self.bot.send_message(
                    chat_id=self.chat_id,
                    text=message,
                    parse_mode=ParseMode.MARKDOWN
                )
            except Exception as e:
                logger.error(f"Error enviando mensaje de cierre: {e}")
    
    def send_market_close_message(self):
        """Wrapper síncrono para mensaje de cierre"""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        loop.run_until_complete(self.send_market_close_message_async())