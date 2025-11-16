# LMP Deployment Guide

Lemi Maintenance Planning sistemi yerel, Docker ve cloud ortamlarına dağıtma rehberi.

## 📋 Table of Contents

1. [Yerel Geliştirme Ortamı](#yerel-geliştirme-ortamı)
2. [Docker ile Dağıtım](#docker-ile-dağıtım)
3. [Production Dağıtımı](#production-dağıtımı)
4. [Troubleshooting](#troubleshooting)

## 🚀 Yerel Geliştirme Ortamı

### Gereksinimler

- **Node.js**: 16.x veya daha yenisi
- **Python**: 3.8 veya daha yenisi
- **npm** veya **yarn**: Node.js package manager
- **Git**: Version control

### Kurulum Adımları

#### 1. Repository'yi Clone Et

```bash
git clone <repository-url>
cd LMP
```

#### 2. Hızlı Başlangıç (One Command)

**Linux/macOS:**
```bash
chmod +x start.sh
./start.sh
```

**Windows:**
```batch
start.bat
```

#### 3. Manuel Kurulum

**Backend Setup:**
```bash
cd backend

# Virtual environment oluştur
python -m venv venv

# Virtual environment'ı aktif et
# Linux/macOS:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Dependencies yükle
pip install -r requirements.txt

# Uygulamayı çalıştır
python app.py
```

Backend çalışacaktır: http://localhost:8000

**Frontend Setup (yeni terminal):**
```bash
cd frontend

# Dependencies yükle
npm install

# Development server'ı çalıştır
npm run dev
```

Frontend çalışacaktır: http://localhost:5173

### Make/Makefile Komutları

```bash
# Tüm dependencies'leri yükle
make install

# Frontend ve backend'i çalıştır
make dev

# Sadece frontend'i çalıştır
make dev-frontend

# Sadece backend'i çalıştır
make dev-backend

# Frontend'i production için derle
make build

# Cleanup yapılan dosyalar
make clean
```

## 🐳 Docker ile Dağıtım

### Gereksinimler

- Docker 20.10+
- Docker Compose 1.29+

### Docker Kurulumu

```bash
# Docker images'leri derle
docker-compose build

# Services'leri başlat
docker-compose up

# Background'da çalıştır
docker-compose up -d

# Services'leri durdur
docker-compose down

# Logs'ları görüntüle
docker-compose logs -f

# Belirli service'in logs'unu görüntüle
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Docker Compose File Yapısı

```yaml
services:
  frontend:
    - Vite dev server
    - Port: 5173

  backend:
    - Flask server
    - Port: 8000
```

### Docker Kullanım

**Tüm servisleri başlat:**
```bash
make docker-up
```

**Tüm servisleri durdur:**
```bash
make docker-down
```

**Sadece backend'i çalıştır:**
```bash
docker-compose up backend
```

**Sadece frontend'i çalıştır:**
```bash
docker-compose up frontend
```

## 🌐 Production Dağıtımı

### Production Build Oluştur

#### Frontend Production Build

```bash
cd frontend
npm run build
npm run preview
```

Derlenen dosyalar `dist/` klasöründe olacaktır.

#### Backend Production Setup

```bash
cd backend

# Virtual environment
python -m venv venv
source venv/bin/activate

# Dependencies
pip install -r requirements.txt

# Production ortamı değişkenleri
export FLASK_ENV=production
export FLASK_DEBUG=False

# Production server çalıştır (gunicorn)
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

### Environment Variables

**Backend Production (.env)**
```
FLASK_ENV=production
FLASK_DEBUG=False
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
CORS_ORIGINS=https://yourdomain.com
DATABASE_URL=postgresql://user:password@db:5432/lmp
```

**Frontend Production (.env)**
```
VITE_API_BASE_URL=https://api.yourdomain.com
VITE_APP_NAME=LMP
```

### Nginx Konfigürasyonu (Frontend)

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    root /var/www/lmp/frontend/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # SSL
    listen 443 ssl;
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
}
```

### Gunicorn + Nginx (Backend)

**Gunicorn Service (.service)**
```ini
[Unit]
Description=LMP Backend
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/var/www/lmp/backend
Environment="PATH=/var/www/lmp/backend/venv/bin"
ExecStart=/var/www/lmp/backend/venv/bin/gunicorn -w 4 -b 127.0.0.1:8000 app:app

[Install]
WantedBy=multi-user.target
```

### Systemd ile Otomatik Başlatma

```bash
# Service file'ı kopyala
sudo cp lmp-backend.service /etc/systemd/system/

# Service'i aktif et
sudo systemctl enable lmp-backend
sudo systemctl start lmp-backend

# Status kontrol et
sudo systemctl status lmp-backend
```

## 🔄 Continuous Deployment (CD)

### GitHub Actions Örneği

```yaml
name: Deploy LMP

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v2

    - name: Build Frontend
      run: |
        cd frontend
        npm install
        npm run build

    - name: Test Backend
      run: |
        cd backend
        pip install -r requirements.txt
        python -m pytest

    - name: Deploy to Server
      run: |
        # Deployment script
        ./scripts/deploy.sh
```

## 📊 Monitoring & Logging

### Backend Logging

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
```

### Docker Logging

```bash
# Real-time logs
docker-compose logs -f

# Son 100 satır
docker-compose logs --tail=100

# Belirli service
docker-compose logs -f backend
```

## 🔒 Security Best Practices

### 1. Environment Variables

Asla `.env` dosyasını version control'e commit etmeyin!

```bash
# .gitignore'e ekle
echo ".env" >> .gitignore
```

### 2. CORS Ayarları

```python
CORS_ORIGINS = os.getenv('CORS_ORIGINS', '').split(',')
```

### 3. SQL Injection Prevention

Parameterized queries kullan:
```python
# Yanlış
query = f"SELECT * FROM users WHERE id = {user_id}"

# Doğru
query = "SELECT * FROM users WHERE id = ?"
cursor.execute(query, (user_id,))
```

### 4. Authentication

JWT tokens kullan:
```python
from flask_jwt_extended import create_access_token

access_token = create_access_token(identity=user_id)
```

## 🆘 Troubleshooting

### Port Zaten Kullanımda

```bash
# Port 8000'i kullanan process'i bul (Linux/macOS)
lsof -i :8000

# Process'i kapat
kill -9 <PID>

# Port 5173 için
lsof -i :5173
```

### Docker Issues

```bash
# Containers'ı temizle
docker-compose down -v

# Images'leri sil
docker rmi lmp-backend lmp-frontend

# Yeniden derle
docker-compose build --no-cache
```

### Backend Connection Error

1. Backend çalışıp çalışmadığını kontrol et:
```bash
curl http://localhost:8000/api/health
```

2. CORS origin'i kontrol et:
```
CORS_ORIGINS=http://localhost:5173
```

3. Logs'u kontrol et:
```bash
docker-compose logs backend
```

### Frontend Build Error

```bash
# Cache'i temizle
cd frontend
rm -rf node_modules package-lock.json
npm install
npm run build
```

## 📚 Ek Kaynaklar

- [React Deployment](https://vitejs.dev/guide/static-deploy.html)
- [Flask Deployment](https://flask.palletsprojects.com/en/2.3.x/deploying/)
- [Docker Best Practices](https://docs.docker.com/develop/dev-best-practices/)
- [PostgreSQL Setup](https://www.postgresql.org/docs/current/install.html)

## 📞 Destek

Deployment sorunları için:
1. Logs'u kontrol et
2. Network bağlantısını test et
3. Environment variables'ı verify et
4. Firewall kurallarını kontrol et

---

**LMP Deployment Guide v1.0** - 2024
