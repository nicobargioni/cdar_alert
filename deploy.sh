#!/bin/bash

# Script de deployment para Google Cloud Run

# Configuración
PROJECT_ID="your-project-id"
SERVICE_NAME="cedears-alert-bot"
REGION="us-central1"
IMAGE_NAME="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"

echo "🚀 Iniciando deployment de CEDEAR Alert Bot a Cloud Run..."

# 1. Configurar proyecto
echo "📋 Configurando proyecto ${PROJECT_ID}..."
gcloud config set project ${PROJECT_ID}

# 2. Habilitar APIs necesarias
echo "🔧 Habilitando APIs..."
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com

# 3. Build de la imagen
echo "🏗️ Construyendo imagen Docker..."
gcloud builds submit --tag ${IMAGE_NAME}

# 4. Deploy a Cloud Run
echo "☁️ Desplegando a Cloud Run..."
gcloud run deploy ${SERVICE_NAME} \
    --image ${IMAGE_NAME} \
    --platform managed \
    --region ${REGION} \
    --allow-unauthenticated \
    --memory 512Mi \
    --cpu 1 \
    --timeout 3600 \
    --max-instances 1 \
    --min-instances 1 \
    --set-env-vars "TELEGRAM_BOT_TOKEN=${TELEGRAM_BOT_TOKEN}" \
    --set-env-vars "TELEGRAM_CHAT_ID=${TELEGRAM_CHAT_ID}" \
    --set-env-vars "MONITORING_INTERVAL=60" \
    --set-env-vars "THRESHOLD_VS_OPEN=2.0" \
    --set-env-vars "THRESHOLD_SHORT_TERM=1.0" \
    --set-env-vars "SHORT_TERM_MINUTES=10" \
    --set-env-vars "ALERT_COOLDOWN=5"

# 5. Configurar Cloud Scheduler para trigger periódico
echo "⏰ Configurando Cloud Scheduler..."
gcloud scheduler jobs create http cedears-monitor-trigger \
    --location ${REGION} \
    --schedule "*/1 * * * *" \
    --uri "https://${SERVICE_NAME}-${REGION}.run.app/trigger" \
    --http-method GET \
    --time-zone "America/Argentina/Buenos_Aires"

echo "✅ Deployment completado!"
echo "🌐 URL del servicio: https://${SERVICE_NAME}-${REGION}.run.app"
echo "📊 Dashboard: https://${SERVICE_NAME}-${REGION}.run.app/status"