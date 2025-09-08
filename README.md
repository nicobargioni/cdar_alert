# 🚀 Bot de Alertas CEDEARs - BYMA

Bot de monitoreo inteligente para CEDEARs en el mercado argentino (BYMA). Envía alertas automáticas vía **Telegram** basadas en movimientos significativos de precios.

## ✨ Características

- 📊 **Monitoreo en tiempo real** de 27 CEDEARs principales
- 📈 **Alertas inteligentes**: variación vs apertura (±2%), movimientos rápidos (±1% en 10min), breakouts
- 🤖 **Telegram nativo**: mensajes formateados con toda la información relevante
- ☁️ **Cloud Ready**: optimizado para Google Cloud Run
- 💰 **Yahoo Finance**: datos reales del mercado
- 🛡️ **Cooldown**: previene spam de alertas
- 🇦🇷 **Zona horaria Argentina**: fechas y horas locales

## CEDEARs Monitoreados

### Tecnología
- AAPL (Apple)
- MSFT (Microsoft)
- NVDA (NVIDIA)
- AMZN (Amazon)
- GOOGL (Alphabet/Google)
- META (Meta)
- AMD (AMD)
- TSLA (Tesla)
- MELI (MercadoLibre)
- GLOB (Globant)

### Salud
- JNJ (Johnson & Johnson)
- PFE (Pfizer)

### Consumo Defensivo
- KO (Coca-Cola)
- PG (Procter & Gamble)
- WMT (Walmart)

### Energía / Materias Primas
- XOM (Exxon Mobil)
- CVX (Chevron)
- VALE (Vale)
- PBR (Petrobras)
- GOLD (Barrick Gold)

### Financiero
- JPM (JPMorgan)
- BRK.B (Berkshire Hathaway)
- BAC (Bank of America)
- C (Citigroup)
- GS (Goldman Sachs)

## 🚀 Instalación

### Configuración Local

```bash
# 1. Clonar repositorio
git clone https://github.com/tu-usuario/cedears-alert-bot.git
cd cedears-alert-bot

# 2. Crear entorno virtual
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar variables
cp .env.example .env
# Editar .env con tus credenciales de Telegram
```

### Despliegue en Google Cloud Run

Ver [`README_DEPLOY.md`](README_DEPLOY.md) para instrucciones detalladas de deployment en la nube.

## ⚙️ Configuración

### Telegram Bot Setup

1. **Crear bot**: Hablar con [@BotFather](https://t.me/botfather) en Telegram
2. **Comando**: `/newbot` y seguir instrucciones
3. **Guardar token**: El bot te dará un token como `123456789:ABCD...`

### Obtener Chat ID

1. Enviar un mensaje a tu bot
2. Visitar: `https://api.telegram.org/bot<TU_TOKEN>/getUpdates`
3. Buscar el valor de `chat_id` en la respuesta JSON

### Variables de entorno (`.env`)

```env
# Credenciales Telegram (OBLIGATORIO)
TELEGRAM_BOT_TOKEN=tu_bot_token_aqui
TELEGRAM_CHAT_ID=tu_chat_id_aqui

# Configuración opcional
MONITORING_INTERVAL=60        # segundos entre verificaciones
THRESHOLD_VS_OPEN=2.0        # % para alerta vs apertura
THRESHOLD_SHORT_TERM=1.0     # % para alerta rápida
SHORT_TERM_MINUTES=10        # minutos para alerta rápida
ALERT_COOLDOWN=5             # minutos de cooldown entre alertas
```

## 💻 Uso

### Ejecución Local

```bash
# Activar entorno virtual
source venv/bin/activate

# Ejecutar bot
python app.py
```

### Endpoints disponibles (local: http://localhost:8080)

- `GET /` - Health check
- `GET /status` - Estado y estadísticas del bot
- `GET /trigger` - Ejecutar verificación manual
- `GET /start` - Iniciar monitoreo
- `GET /stop` - Detener monitoreo

## 📱 Formato de Alertas en Telegram

Cada alerta incluye información completa:

```
🔔 ALERTA CEDEAR

Ticker: NVDA
Sector: Tecnología  
Empresa: NVIDIA
Descripción: GPUs y plataforma de cómputo para IA y data centers

Motivo: 📈 +3.45% vs apertura
Precio Actual: $147.42
Precio Apertura: $142.50

Variaciones Recientes:
10m    +1.04%
30m    +2.41%
60m    +3.45%

⏰ Hora: 15:23:45 ART

🔴 #NVDA #Tecnología
```

## 🏗️ Estructura del Proyecto

```
cedears-alert-bot/
├── config/
│   ├── __init__.py
│   └── cedears.py                    # Configuración de CEDEARs
├── services/
│   ├── __init__.py
│   ├── price_monitor.py             # Monitoreo con Yahoo Finance
│   ├── alert_engine.py              # Motor de alertas
│   └── telegram_notification.py    # Servicio Telegram
├── app.py                          # Aplicación principal (Flask)
├── requirements.txt                # Dependencias Python
├── Dockerfile                      # Container para Cloud Run
├── cloudbuild.yaml                 # CI/CD Google Cloud
├── deploy.sh                       # Script de deployment
├── .env.example                    # Variables de entorno
├── .gitignore                      # Archivos ignorados
├── README.md                       # Documentación principal
└── README_DEPLOY.md                # Guía de deployment
```

## 📊 Fuente de Datos

- **Yahoo Finance**: Datos en tiempo real de CEDEARs (sufijo .BA)
- **Cobertura**: Todos los CEDEARs principales listados en BYMA
- **Frecuencia**: Cada 60 segundos (configurable)

## 🤝 Contribuir

1. Fork del repositorio
2. Crear branch para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit cambios (`git commit -am 'Agregar nueva funcionalidad'`)
4. Push al branch (`git push origin feature/nueva-funcionalidad`)
5. Crear Pull Request

## 📄 Licencia

MIT License - Ver archivo LICENSE para detalles.

## 🐛 Issues

Si encuentras problemas o tienes sugerencias, por favor abre un [issue](https://github.com/tu-usuario/cedears-alert-bot/issues).