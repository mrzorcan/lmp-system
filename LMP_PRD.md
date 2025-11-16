
1. SYSTEM OVERVIEW
LMP, istasyon line maintenance operasyonlarının planlanması, ekip yönetimi, görev ataması, uçak slot durumu, günlük bakım işleri, planlı bakım aktiviteleri ve spontane on-call taleplerinin tek ekranda yönetilmesi için geliştirilen iki modüllü bir planlama ve operasyon uygulamasıdır.
Sistem iki ana modülden oluşur:
Operation Module
Shift Management Module
2. MODULE 1 — OPERATION
2.1 Purpose
Uçakların günlük bakım işlerini, planlı bakım aktivitelerini ve spontane On-Call taleplerini yönetir.
Tüm işler uçak bazında gruplanır ve timeline üzerinde slot simülasyonu yapılır.
2.2 Task Categories
A) Daily Check Tasks
Operation ekibinin rutin günlük işleri
B) On-Call Tasks
Spontane, unplanned, on-request işler
Uçak yerdeyken pilot, MCC, dispatch veya teknisyen tarafından oluşturulabilir
Timeline’a kritik iş türü olarak yansır
C) Scheduled Maintenance Tasks
Daily dışındaki tüm planlı işler
L-Check, R-Check, routine tasks
Maintenance ekibinin işleridir
2.3 Operation Module Filters
Planning Station
Unit (Operation / Maintenance)
Shift
Sub Shift
Date
Time Range
Sorting Options (AC tail, schedule start, priority, Remaining to Daily)
2.4 Job Row Data Model (Excel Parse Required Fields)
Item Type (Daily / Scheduled / On-Call)
AC (aircraft tail, büyük font solda)
A/C Type (AC altında küçük prompt)
Remaining Time to Daily (R.D., <100 ise AC yanında görünür)
Schedule Start
Schedule End
Maintenance Schedule Start / End (fallback)
Item Description (WO/TC parsing)
ATA
Priority
Defect Restriction (NO GO / CRITICAL LIMITS)
2.5 Critical Marking Rules
NO GO → kırmızı ünlem
CRITICAL LIMITS → sarı yuvarlak ikonu
Hem iş satırında hem uçak özetinde tetiklenebilir
2.6 Aircraft Header Structure
Gösterim formatı:
AC – A/C TYPE – REMAIN TIME TO DAILY – LETA – PARK POSITION – LETD
Bu blok tıklandığında açılır/kapanır.
2.7 Expanded Content Sections
Uçak satırı genişlediğinde işler şu sırayla görünür:
Daily Jobs
On-Call Requests
Scheduled Maintenance Jobs
Her kategori iş satırlarını içerir.
2.8 Timeline Slot Bar
Uçağın Arrival → Ground Time → Departure sürecini gösteren slot bar:
Toplam slot süresi
Job durations projection
Slot conflict simulation
Ekip workload conflict overlay
Slot aşımı kırmızı
Ekip çakışması turuncu
2.9 Assign Function (Operation Module)
Assign işlemi yapılırken:
Sistem ekibi değerlendirir:
Type Rating Match
Authorization Match
Shift ve Sub Shift uyumu
Availability State
Absent Reason
Workload
Slot conflict evaluation
Ekip uygunluk seviyeleri:
Yeşil (Full eligible)
Sarı (Partial)
Kırmızı (Not eligible)
Assign sonrası:
Slot bar güncellenir
Workload yüzdeleri güncellenir
Raporlama tetiklenir
3. MODULE 2 — SHIFT MANAGEMENT
3.1 Purpose
Ekip oluşturma, yoklama, personel yetkinlik ve availability yönetimi burada yapılır.
Operation modülü ekipleri sadece kullanır, oluşturmaz.
3.2 Personnel Data Model
A) Identification
Staff ID
Name / Surname
Role (Technician, CS, CQM, QMCI, QMMEC)
B) Authorizations
CS
CQM
QMCI
QMMEC
C) Type Ratings
A320
A320neo
B737NG
B737MAX
(Genişletilebilir)
D) Shift Info
Shift (A / B / C / D)
Sub-Shift (A1, A2, B1, B2, C1, C2, D1, D2)
E) Attendance
Status (Present, Late, Absent, On Break, Excused, Standby, On-Call Available)
Absent Reason (Sick Leave, Annual Leave, Training, Shift Off, Admin Leave, Unplanned Absence, Other)
F) Workload
Current workload %
Active job count
Expected finish time
Slot risk flag
G) Eligibility
Operation suitable
Maintenance suitable
NO-GO eligibility
Supervisor priority override
H) Notes
Free text notes
Last 3 tasks
3.3 Team Builder (Shift Management)
Ekip oluşturma tamamen burada yapılır:
Team Leader seç
Team Members ekle
Team Type seç (Operation/Maintenance/Mixed)
Authorization validation
Type rating validation
Shift + Sub shift validation
Availability + absent reason check
Team save
Operation modülü bu ekipleri assign ekranında kullanır.
4. ON-CALL TASK SYSTEM (FULL DEFINITION)
4.1 Definition
On-Call tasks are spontaneous, unplanned maintenance requests triggered while the aircraft is on-ground. They have higher operational priority.
4.2 Recognition
Excel parse:
ONCALL / ON CALL / ON-CALL / UNPLANNED / AOG / FAULT
Manual entry:
"+ On-Call Task" butonu üzerinden.
4.3 Manual Entry Required Fields
Fault Title
Item Description
ATA
Severity (Routine / Critical / No-Go)
Estimated Duration
Reference (Pilot report, cabin crew, etc.)
Notes
4.4 Display Rules
On-Call section aircraft expand altında ikinci sırada görünür:
Kırmızı sol border
“ONCALL / REQUEST” tag
NO-GO → kırmızı ünlem
CRITICAL → sarı daire
4.5 Timeline Integration
On-Call job timeline’a hemen yansır:
Slot risk hesaplaması
Duration projection
Conflict simulation güncellenir
4.6 Assign Rules (On-Call Priority)
Normal işlerden daha yüksek önceliklidir.
Uygun ekip sıralaması hız + yetkinlik bazlı yapılır.
5. REPORTING SYSTEM (AFTER ASSIGN)
Assign sonrası 3 rapor otomatik üretilir.
5.1 Aircraft Job Pack
Bir uçak özelinde detay rapor:
AC, A/C Type, LETA, LETD
Remaining to Daily
Assigned team
Daily + On-Call + Scheduled job listeleri
NO-GO/CRITICAL işaretleri
Estimated durations
5.2 Team Daily Work Plan
Ekip bazlı rapor:
Team leader + members
Sub-shift
Type ratings
Assigned aircraft sequence
On-Call jobs en üstte
Workload dağılımı
Timeline akışı
5.3 Supervisor Overview Report
İstasyon genel raporu:
Toplam aircraft count
Daily / On-Call / Scheduled totals
Assigned / Unassigned tasks
Slot risk matrix
En yoğun ekip
En boş ekip
Gün ortası ve gün sonu progress yüzdesi
6. WORKFLOW SUMMARY
Upload Excel
Parse tasks
Build teams in Shift Management
Operation ekranında uçakları görüntüle
Assign işlemleri yap
Slot simulation otomatik güncellenir
Raporlar üretilir
Ekip raporları WhatsApp/iMessage/PDF gönderilebilir
7. MANUAL ON-CALL WORKFLOW
Operation modülü → Aircraft select
“+ On-Call Task”
Fault detaylarını gir
Onayla
On-Call listesine düşer
Timeline güncellenir
Assign işlemi yapılır
Raporlar güncellenir
8. DATA IMPORT PIPELINE
File upload
Job type detection
AC normalization
Schedule detection
Fallback maintenance schedule
Restriction detection
RD calculation
Group by aircraft
Populate Operation UI
9. UI BEHAVIOR RULES
Aircraft rows expand/collapse
Timeline bar her zaman görünür
On-call section kırmızı temalı
İşler indent yapıda listelenir
Assign button her satırda görünür
Filtreler anında etki eder
END OF DOCUMENT
LMP — FULL PRD (MD VERSION)