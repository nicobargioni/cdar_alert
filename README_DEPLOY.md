# Deployment a Google Cloud Run

## Configuración Inicial

### 1. Crear Bot de Telegram

1. Hablar con [@BotFather](https://t.me/botfather) en Telegram
2. Crear un nuevo bot con `/newbot`
3. Guardar el **BOT TOKEN**
4. Obtener tu **CHAT ID**:
   - Enviar un mensaje a tu bot
   - Visitar: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
   - Buscar el `chat_id` en la respuesta

### 2. Configurar Google Cloud

```bash
# Instalar Google Cloud SDK
# https://cloud.google.com/sdk/docs/install

# Login
gcloud auth login

# Crear proyecto (si no existe)
gcloud projects create cedears-alert-bot --name="CEDEAR Alert Bot"

# Configurar proyecto
gcloud config set project cedears-alert-bot
```

## Deployment

### Opción 1: Deploy Manual

```bash
# 1. Setear variables de entorno
export TELEGRAM_BOT_TOKEN="tu_bot_token"
export TELEGRAM_CHAT_ID="tu_chat_id"
export PROJECT_ID="tu-project-id"

# 2. Editar deploy.sh con tu PROJECT_ID

# 3. Ejecutar deployment
chmod +x deploy.sh
./deploy.sh
```

### Opción 2: Deploy con Cloud Build

```bash
# 1. Configurar secretos en Google Secret Manager
gcloud secrets create telegram-bot-token --data-file=- <<< "tu_bot_token"
gcloud secrets create telegram-chat-id --data-file=- <<< "tu_chat_id"

# 2. Trigger build
gcloud builds submit --config cloudbuild.yaml
```

### Opción 3: Deploy Directo

```bash
# Build local
docker build -t gcr.io/[PROJECT-ID]/cedears-alert-bot .

# Push a Container Registry
docker push gcr.io/[PROJECT-ID]/cedears-alert-bot

# Deploy a Cloud Run
gcloud run deploy cedears-alert-bot \
    --image gcr.io/[PROJECT-ID]/cedears-alert-bot \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --set-env-vars TELEGRAM_BOT_TOKEN=[TOKEN] \
    --set-env-vars TELEGRAM_CHAT_ID=[CHAT_ID]
```

## Configuración de Horarios con Cloud Scheduler

Cloud Scheduler ejecutará el bot automáticamente:

```bash
# Crear job que ejecuta cada minuto durante horario de mercado
gcloud scheduler jobs create http cedears-check \
    --location us-central1 \
    --schedule "*/1 11-18 * * 1-5" \
    --uri "https://cedears-alert-bot-xxxxx.run.app/trigger" \
    --http-method GET \
    --time-zone "America/Argentina/Buenos_Aires"
```

### Horarios Importantes (Hora Argentina)
- **Pre-apertura**: 10:30 - 11:00
- **Mercado Regular**: 11:00 - 18:00
- **Post-cierre**: 18:00 - 18:30

## Endpoints Disponibles

- `GET /` - Health check
- `GET /status` - Estado del bot y estadísticas
- `GET /trigger` - Ejecutar ciclo de monitoreo manual
- `GET /start` - Iniciar bot
- `GET /stop` - Detener bot

## Monitoreo

### Logs en Cloud Console
```bash
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=cedears-alert-bot" --limit 50
```

### Métricas
- CPU y Memoria: Cloud Console > Cloud Run > cedears-alert-bot > Metrics
- Alertas enviadas: Check `/status` endpoint

## Costos Estimados (USD/mes)

- **Cloud Run**: 
  - CPU: ~$5 (1 vCPU, always-on)
  - Memory: ~$2 (512MB)
  - Requests: ~$0.40 (1 req/min)
- **Cloud Scheduler**: ~$0.10
- **Total**: ~$8/mes

## Troubleshooting

### Bot no envía mensajes
1. Verificar TOKEN y CHAT_ID
2. Check logs: `gcloud logging read ...`
3. Verificar que el bot esté iniciado: `/status`

### Precios no se actualizan
1. Yahoo Finance puede tener límites de rate
2. Verificar conectividad: logs del servicio
3. Algunos CEDEARs pueden no tener sufijo .BA correcto

### Alertas duplicadas
1. Ajustar `ALERT_COOLDOWN` (default 5 min)
2. Verificar que no haya múltiples instancias

## Seguridad

- Nunca commitar tokens en el código
- Usar Secret Manager para producción
- Limitar acceso con IAM roles
- Considerar VPC connector para mayor seguridad