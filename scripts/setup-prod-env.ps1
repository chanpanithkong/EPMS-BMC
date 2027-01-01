# EPMS-BMC Production Environment & TLS Preparation Script (Windows PowerShell)
# Generates cryptographically strong secrets into .env.production and self-signed staging certs if needed.

$ErrorActionPreference = "Stop"

function New-RandomHex([int]$Bytes = 32) {
    $buf = New-Object byte[] $Bytes
    [System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($buf)
    return ($buf | ForEach-Object { $_.ToString("x2") }) -join ""
}

$secretKey = New-RandomHex 32
$encKey = New-RandomHex 32
$pgPass = New-RandomHex 20
$minioSecret = New-RandomHex 20
$khqrSecret = New-RandomHex 24

$envContent = @"
APP_NAME=EPMS-BMC Electronics & Phone Shop POS
APP_ENV=production
DEBUG=false
SECRET_KEY=$secretKey
ENCRYPTION_KEY=$encKey
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

POSTGRES_DB=epms_prod
POSTGRES_USER=epms_admin
POSTGRES_PASSWORD=$pgPass
DATABASE_URL=postgresql+asyncpg://epms_admin:${pgPass}@postgres:5432/epms_prod
SYNC_DATABASE_URL=postgresql://epms_admin:${pgPass}@postgres:5432/epms_prod

REDIS_URL=redis://redis:6379/0

MINIO_ENDPOINT=minio:9000
MINIO_PUBLIC_ENDPOINT=pos.epms-bmc.example.com
MINIO_ACCESS_KEY=epmsprodminio
MINIO_SECRET_KEY=$minioSecret
MINIO_BUCKET=epms-evidence
MINIO_USE_SSL=true

BAKONG_MERCHANT_ID=REPLACE_WITH_LIVE_BAKONG_ID
BAKONG_WEBHOOK_SECRET=$khqrSecret
BAKONG_MODE=LIVE

DEFAULT_TIMEZONE=Asia/Phnom_Penh
BASE_CURRENCY=USD
SECONDARY_CURRENCY=KHR
DEFAULT_FX_USD_KHR=4100.00
DEFAULT_TAX_RATE=0.10
BACKUP_DIR=/backups
INTERNAL_API_URL=http://backend:8000
"@

Set-Content -Path ".env.production" -Value $envContent -Encoding UTF8
Write-Host "Generated .env.production with fresh cryptographic secrets."
Write-Host "Next steps for TLS:"
Write-Host "  1. Place your domain fullchain.pem and privkey.pem in nginx/certs/"
Write-Host "  2. Update server_name in nginx/nginx.tls.conf"
Write-Host "  3. Deploy: docker compose --env-file .env.production -f docker-compose.yml -f docker-compose.prod.yml up -d --build"
