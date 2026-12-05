import cv2
import time
import requests
from ultralytics import YOLO

# --- AĞ AYARLARI ---
HEDEF_IP = "http://192.168.1.6/saldir"
KAMERA_YAYIN_URL = "http://192.168.1.5:81/stream"

print("YOLO Modeli Yukleniyor...")
model = YOLO('yolov8n.pt') 

cap = cv2.VideoCapture(KAMERA_YAYIN_URL)

FRAME_WIDTH = 640
FRAME_HEIGHT = 480

kilitlenme_baslangic = 0
son_gorulme_zamani = 0  # Tolerans için hafıza değişkeni
hedef_takipte = False
saldiri_emri_verildi = False

print("Sistem Hazir. Goruntu Analizi Basliyor...")
cv2.namedWindow("Kamikaze GCS Ekrani", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Kamikaze GCS Ekrani", 800, 600)

while True:
    ret, frame = cap.read()
    if not ret:
        continue # Görüntü koparsa çökmek yerine yeni kareyi bekler

    frame = cv2.resize(frame, (FRAME_WIDTH, FRAME_HEIGHT))

    # Merkez Nişangahı
    merkez_x, merkez_y = FRAME_WIDTH // 2, FRAME_HEIGHT // 2
    cv2.drawMarker(frame, (merkez_x, merkez_y), (0, 255, 0), cv2.MARKER_CROSS, 20, 2)

    results = model(frame, stream=True, verbose=False)
    hedef_bulundu = False

    for r in results:
        boxes = r.boxes
        for box in boxes:
            cls_id = int(box.cls[0])
            if cls_id == 0: # İnsan algılandı
                hedef_bulundu = True
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
                cv2.putText(frame, "HEDEF", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)

    su_an = time.time()

    # Eğer hedef o an ekrandaysa, son görülme zamanını tazele
    if hedef_bulundu and not saldiri_emri_verildi:
        son_gorulme_zamani = su_an
        if not hedef_takipte:
            kilitlenme_baslangic = su_an
            hedef_takipte = True

    # KİLİT HAFIZASI MANTIĞI: Hedef ekranda yoksa bile 1.5 saniye boyunca sayacı sıfırlama
    if hedef_takipte and not saldiri_emri_verildi:
        gecen_sure = su_an - kilitlenme_baslangic
        
        # Hedef 1.5 saniyeden uzun süredir yoksa kilidi tamamen bırak
        if su_an - son_gorulme_zamani > 1.5:
            hedef_takipte = False
            print("Hedef gozden kayboldu, kilitlenme iptal!")
        else:
            # Tolerans süresi içindeysek saymaya devam et
            cv2.putText(frame, f"KILITLENIYOR: {gecen_sure:.1f} sn", (20, 50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
            
            if gecen_sure >= 4.0:
                print("!!! HEDEFE KİLİTLENDİ - DALIŞ EMRİ GÖNDERİLİYOR !!!")
                try:
                    requests.get(HEDEF_IP, timeout=2)
                    saldiri_emri_verildi = True
                except Exception as e:
                    print("Komut gonderilemedi, baglanti koptu:", e)
                    
    if saldiri_emri_verildi:
        cv2.putText(frame, "SALDIRI BASLADI! (MOTOR TAM GAZ)", (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)

    cv2.imshow("Kamikaze GCS Ekrani", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()