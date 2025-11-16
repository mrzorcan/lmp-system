# LMP - Line Maintenance Planning System

Hava taşımacılığı operasyonları için gelişmiş planlama ve ekip yönetimi sistemi.

## 🎯 Sistem Özellikleri

### Module 1: Operation
- ✈️ Günlük bakım işleri yönetimi
- 🚨 On-Call (acil) görev taleplerinin yönetimi
- 📅 Planlı bakım aktiviteleri
- 📊 Timeline slot simülasyonu
- 🔴 Kritik işaretlemeler (NO-GO, CRITICAL LIMITS)

### Module 2: Shift Management
- 👥 Personel veritabanı yönetimi
- 🤝 Ekip oluşturma ve yönetimi
- ✓ Yoklama ve availability takibi
- 📊 Yetkinlik ve yetkilendirme yönetimi
- 💼 Workload dağılımı hesaplaması

## 🛠️ Teknoloji Stack

### Frontend
- **React 18** - UI kütüphanesi
- **Vite** - Build tool ve dev server
- **Tailwind CSS** - Utility-first CSS framework
- **DaisyUI** - Tailwind CSS bileşen kütüphanesi
- **Axios** - HTTP istemcisi

### Backend
- **Python 3.8+** - Backend dili
- **Flask** - Web framework
- **Flask-CORS** - CORS desteği
- **Pandas** - Veri işleme
- **OpenPyXL** - Excel dosya işleme
- **ReportLab** - PDF rapor oluşturma

## 📁 Proje Yapısı

```
LMP/
├── frontend/
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx
│   │   ├── index.css
│   │   ├── modules/
│   │   │   ├── OperationModule.jsx
│   │   │   └── ShiftManagementModule.jsx
│   │   └── components/
│   │       ├── FileUpload.jsx
│   │       ├── FilterControls.jsx
│   │       ├── AircraftList.jsx
│   │       ├── AircraftCard.jsx
│   │       ├── JobRow.jsx
│   │       ├── TeamSelector.jsx
│   │       ├── OnCallModal.jsx
│   │       ├── PersonnelList.jsx
│   │       ├── PersonnelModal.jsx
│   │       ├── TeamBuilder.jsx
│   │       └── AttendanceTracker.jsx
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── index.html
│   └── .env
│
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   ├── .env
│   ├── .env.example
│   └── modules/
│       ├── __init__.py
│       ├── excel_parser.py
│       ├── data_processor.py
│       ├── css_generator.py
│       ├── operation.py
│       ├── shift.py
│       └── reporting.py
│
├── .gitignore
└── README.md
```

## 🚀 Başlangıç

### Gereksinimler
- Node.js 16+
- Python 3.8+
- npm veya yarn

### Frontend Kurulumu

```bash
cd frontend
npm install
npm run dev
```

Frontend http://localhost:5173 adresinde çalışacaktır.

### Backend Kurulumu

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Backend http://localhost:8000 adresinde çalışacaktır.

## 📊 Excel Dosyası Formatı

Sistem aşağıdaki sütunları içeren Excel dosyalarını destekler:

| Sütun | Açıklama | Örnek |
|-------|----------|-------|
| AC | Uçak tail numarası | TC-ABC |
| A/C Type | Uçak tipi | A320, B737NG |
| Station | İstasyon adı | IST, AYT |
| Unit | Birim | Operation, Maintenance |
| Shift | Vardiya | A, B, C, D |
| Sub-Shift | Alt vardiya | A1, A2, B1, B2 |
| Date | Tarih | 2024-01-15 |
| LETA | Kalkış zamanı | 10:30 |
| LETD | İniş zamanı | 14:15 |
| Park Position | Park pozisyonu | Stand 1 |
| Description | İş açıklaması | Daily Check |
| Work Order / WO/TC | İş numarası | WO-001 |
| ATA | ATA kodu | 70 |
| Priority | Öncelik (1-5) | 1 |
| Restriction | Kısıtlama | NO GO, CRITICAL LIMITS |
| Schedule Start | Başlama saati | 10:30 |
| Schedule End | Bitiş saati | 11:30 |
| Maintenance Schedule Start | Bakım başlama | 10:30 |
| Maintenance Schedule End | Bakım bitiş | 14:00 |
| Duration / Estimated Duration | Tahmini süre (dakika) | 60 |
| R.D. | Kalan gün sayısı | 50 |

### Otomatik Algılama

Sistem aşağıdaki anahtar kelimeleri otomatik olarak algılar:

**On-Call İşler:**
- ONCALL, ON CALL, ON-CALL
- UNPLANNED
- AOG (Aircraft on Ground)
- FAULT
- REQUEST

**Günlük İşler:**
- DAILY
- CHECK, INSPECTION
- ROUTINE

**Kısıtlamalar:**
- NO GO, NO-GO
- CRITICAL, CRITICAL LIMITS

## 🔄 İş Akışı

1. **Excel Dosyası Yükle**
   - Excel dosyasını Operation modülüne yükle
   - Sistem otomatik olarak işleri tanır ve işlemeleri yapılır

2. **Personel Yönetimi**
   - Shift Management → Personnel'de personel ekle
   - Yetkilendirmeler ve type ratings atama

3. **Ekip Oluştur**
   - Team Builder'da ekip oluştur
   - Team Leader ve üyeleri seç

4. **İşleri Ata**
   - Operation modülünde uçak seç
   - İş satırında Assign buttonuna tıkla
   - Uygun ekibi seç (sistem eligibility gösterir)

5. **On-Call Görevleri**
   - Aircraft Card'da "+ Create On-Call Task" butonuna tıkla
   - Fault detaylarını doldur ve onayla

6. **Raporları Görüntüle**
   - Aircraft Job Pack
   - Team Daily Work Plan
   - Supervisor Overview Report

## 📈 Veri İşleme (Python)

### ExcelParser
Excel dosyasından veri okur ve işler:
- Job type detection
- AC normalization
- Schedule detection
- Restriction detection (NO-GO, CRITICAL LIMITS)
- RD (Remaining to Daily) hesaplama

### DataProcessor
Veri dönüşümleri ve hesaplamaları yapır:
- Aircraft styling calculations
- Slot metrics computation
- Workload distribution
- Team eligibility assessment
- Assignment recommendations
- Progress calculations

### CSSGenerator
Frontend için CSS ve styling üretir:
- Tailwind CSS classes
- Inline styles
- Color mappings
- Responsive design
- Status badges
- Timeline visualizations

## 🎨 Frontend Tasarımı

### Renk Şeması
- **Critical (Kırmızı)**: NO-GO işler, Acil durumlar
- **Warning (Turuncu)**: CRITICAL LIMITS, Yüksek workload
- **Success (Yeşil)**: Normal durum, Uygunluk
- **Info (Mavi)**: Bilgilendirme, Default

### Responsive Design
- Mobile-first approach
- Tablet ve desktop optimized
- Dark mode desteği

## 📝 API Endpoints

### Operation Module

```
POST /api/operation/upload
- Excel dosyası yükleme

GET /api/operation/aircrafts
- Tüm uçakları listele

POST /api/operation/assign
- İşi ekibe ata

POST /api/operation/oncall
- On-Call görev oluştur

GET /api/operation/reports/aircraft-pack/<aircraft_id>
- Aircraft Job Pack raporu
```

### Shift Management

```
GET /api/shift/personnel
- Tüm personeli listele

POST /api/shift/personnel
- Yeni personel ekle

GET /api/shift/teams
- Tüm ekipleri listele

POST /api/shift/teams
- Yeni ekip oluştur

PUT /api/shift/attendance
- Yoklama güncelle
```

### Reporting

```
POST /api/reporting/supervisor-overview
- Supervisor overview raporu

POST /api/reporting/export/<format>
- Rapor dışa aktarma (json, pdf, csv)
```

## 🔧 Konfigürasyon

### Backend (.env)
```
FLASK_ENV=development
FLASK_DEBUG=True
SERVER_PORT=8000
CORS_ORIGINS=http://localhost:5173
MAX_FILE_SIZE=52428800
ENABLE_REPORTING=true
```

### Frontend (.env)
```
VITE_API_BASE_URL=http://localhost:8000/api
VITE_APP_NAME=LMP
VITE_ENABLE_DARK_MODE=true
```

## 📚 Dokümantasyon

Tüm modüller ve fonksiyonlar detaylı docstring'lerle belgelenmiştir.

### Python Modülleri

**excel_parser.py**
- ExcelParser sınıfı ile Excel işleme
- Otomatik job type detection
- Data validation

**data_processor.py**
- DataProcessor sınıfı ile veri işleme
- CSS styling calculations
- Team eligibility assessment

**css_generator.py**
- CSSGenerator sınıfı ile CSS üretimi
- Tailwind classes
- Responsive styles

## 🐛 Troubleshooting

### CORS Hatası
Frontend ve backend CORS'a izin verdiğinden emin olun.
`.env` dosyasında `CORS_ORIGINS` kontrol edin.

### File Upload Hatası
- Dosya formatını kontrol edin (Excel)
- Dosya boyutunu kontrol edin (max 50MB)
- Backend logs'u kontrol edin

### API Bağlantısı
- Backend çalışıp çalışmadığını kontrol edin
- `http://localhost:8000/api/health` test edin
- Frontend API URL'sini `.env`'de kontrol edin

## 📞 Destek

Sorunlar için lütfen:
1. Logs'u kontrol edin
2. .env dosyalarını kontrol edin
3. Dependencies'leri güncelle
4. Cache'i temizle ve restart et

## 📄 Lisans

ISC License

## 👨‍💻 Geliştirme

Proje geliştirme modunda çalışmaktadır. Yeni özellikleri test edin ve feedback sağlayın.

### Planlanan Özellikleri
- [ ] Veritabanı entegrasyonu (PostgreSQL)
- [ ] Kullanıcı authentication
- [ ] WhatsApp/iMessage bildirim entegrasyonu
- [ ] Offline mode
- [ ] Mobile app
- [ ] Advanced analytics dashboard

---

**LMP v1.0.0** - 2024
