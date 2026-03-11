# Jarvis Reels Edition - El Jestleri ile Sosyal Medya Kontrolü

Bu proje, bir web kamerası aracılığıyla el hareketlerinizi algılayarak bilgisayar farenizi kontrol etmenizi ve Reels/Shorts gibi platformlarda el jestleriyle (Swipe/Scroll) video kaydırmanızı sağlar.

## 🚀 Öne Çıkan Özellikler
- **Gerçek Zamanlı El İzleme:** MediaPipe Tasks API ile düşük gecikmeli koordinat takibi.
- **Akıllı Jest Analizi:** Pinch (Tıklama), Swipe Up/Down (Kaydırma) ve Mouse Smoothing.
- **SOLID Mimari:** Tamamen modüler, genişletilebilir ve arayüz odaklı tasarım.
- **Bellek Dostu:** OpenCV ve MediaPipe kaynaklarını optimize ederek sızıntıları (leak) önler.
- **Görsel Geri Bildirim:** "Jarvis" ekranı ile elinizi ve algılanan jestleri canlı görün.

## 🛠 Kurulum

### 1. Gereksinimler
- Python 3.10 veya üzeri.
- Bir adet USB veya entegre web kamerası.

### 2. Bağımlılıkları Yükleyin
Proje dizininde bir sanal ortam oluşturup paketleri yükleyin:
```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## 🎮 Kullanım

Uygulamayı başlatmak için:
```powershell
python main.py
```

### Kontroller
- **Fare Hareketi:** Elinizi kameraya gösterin, işaret parmağınızın kök noktası imleci hareket ettirir.
- **Tıklama (Click):** İşaret parmağınızı baş parmağınıza dokundurun (Pinch).
- **Video Kaydırma (Reels/Shorts):**
    - **Yukarı Swipe:** Elinizi hızla yukarı kaydırın (Sonraki Video).
    - **Aşağı Swipe:** Elinizi hızla aşağı kaydırın (Önceki Video).
- **Geri/İleri (Browser):** Sağ veya Sol swipe hareketlerini kullanın.

## 📁 Dosya Yapısı
- `core/`: Evrensel arayüzler ve modeller.
- `domain/`: Matematiksel jest hesaplama stratejileri.
- `infrastructure/`: Kamera, MediaPipe ve OS (PyAutoGUI) implementasyonları.
- `application/`: Ana uygulama mantığı ve görselleştirme.

## ⚠️ Dikkat
Uygulamayı kapatmak için terminalde `Ctrl+C` tuş kombinasyonunu kullanın veya görsel penceredeyken `ESC` tuşuna basın. Donanım kaynakları otomatik olarak temizlenecektir.
