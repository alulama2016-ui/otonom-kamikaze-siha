#include <WiFi.h>
#include <WebServer.h>
#include <ESP32Servo.h>

// --- YENİ SUPERBOX AĞ BİLGİLERİ ---
const char* ssid = "ag adi";
const char* password = "ag sifresi";

WebServer server(80);
Servo servoSag;
Servo servoSol;
Servo escMotor;

const int SERVO_SAG_PIN = 14;
const int SERVO_SOL_PIN = 12;
const int MOTOR_ESC_PIN = 21; 

// Uçuş Modu Hız Ayarları (1000: Dur, 2000: Tam Gaz)
const int HIZ_DUR = 1000;
const int HIZ_SEYIR = 2000;   // %100 Tam Gaz (Fırlatma ve uçuş hızı)
const int HIZ_SALDIRI = 2000; // %100 Tam Gaz (Dalışta da tam gaz devam)

void setup() {
  Serial.begin(115200);

  // SERVOLARI KUR VE MERKEZLE (Nötr Pozisyon)
  servoSag.attach(SERVO_SAG_PIN);
  servoSol.attach(SERVO_SOL_PIN);
  servoSag.write(90);               
  servoSol.write(90);               

  // ESC KİLİT KIRMA (ARMING) İŞLEMİ
  escMotor.attach(MOTOR_ESC_PIN, 1000, 2000);
  escMotor.writeMicroseconds(HIZ_DUR); 
  Serial.println("ESC Kilit Aciliyor... Lutfen Bekleyin.");
  delay(3000); 

  // WİFİ BAĞLANTISI
  Serial.println("aga'a baglaniliyor...");
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nag Baglandi! Ana Kart IP Adresi: ");
  Serial.println(WiFi.localIP());

  // GÜVENLİ KALKIŞ: FIRLATMA İÇİN ZAMAN TANIMA
  Serial.println("DIKKAT: 5 Saniye icinde motor TAM GAZ calisacak! Uzaklasin!");
  delay(5000); 
  
  // SEYİR MODUNU BAŞLAT (%100 GAZ)
  Serial.println("MOTOR CALISTI: SEYIR MODU AKTIF (%100 Tam Gaz)");
  escMotor.writeMicroseconds(HIZ_SEYIR); 

  // KOMUT SUNUCUSU
  server.on("/", []() {
    server.send(200, "text/plain", "Ucus Kontrolcusu Hazir, Tam Gaz Seyir Halinde!");
  });

  server.on("/saldir", []() {
    server.send(200, "text/plain", "Emir Alindi: Dalisi Basliyor!");
    Serial.println("!!! YAPAY ZEKA SALDIRI EMRİ ALINDI !!!");
    
    // Sadece Kanatçıkları (Servoları) Dalış Pozisyonuna Getir
    servoSag.write(45);  
    servoSol.write(135); 
    
    // Motor zaten tam gazda, o şekilde devam etmesini sağla
    escMotor.writeMicroseconds(HIZ_SALDIRI); 
    Serial.println("DALIŞ BAŞLADI - MOTOR TAM GAZ İLERİ!");
  });

  server.begin();
}

void loop() {
  server.handleClient();
}