# Masaüstü Ses Tanıma ve Transkripsiyon Sistemi

Bu proje, `.wav` formatındaki uzun süreli ses kayıtlarını akıllı parçalama (chunking) yöntemiyle analiz eden, Google Speech-to-Text motoru üzerinden metne dönüştüren ve yerel olarak arşivleyen Python tabanlı bir masaüstü GUI uygulamasıdır.

Çoklu iş parçacığı (Multithreading) mimarisi sayesinde ses dönüştürme ve API istekleri arka planda yürütülür; bu sayede arayüz donmadan gerçek zamanlı durum ve yüzde takibi yapılabilir.

---

## Kurulum ve Kullanım:

- **1. Aşama:** Repoyu klonlayın.
- **2. Aşama:** Gerekli kütüphaneleri bilgisayarınıza indirin ve kodu çalıştırın.
- **3. Aşama:** Ses dosyası ".wav" formatında değilse kod çalışmaz, ücretsiz şekilde ses formatını değiştiren herhangi bir web sitesinden ses formatını değiştirin.
- **4. Aşama:** Uygulama içinden wav dosyası seç butonuna basarak ses dosyasını seçin, işlem bittikten sonra "Geçmiş Arşiv" sekmesinden "txt" dosyasını indirebilirsiniz.

---

## 🛠️ Kullanılan Teknolojiler

- **Programlama Dili:** Python 3.12+
- **Kullanıcı Arayüzü (GUI):** Tkinter (`ttk`, `filedialog`, `messagebox`)
- **Ses Tanıma Motoru:** SpeechRecognition (Google Speech-to-Text API)
- **Eşzamanlılık (Concurrency):** `threading` (Arka plan iş parçacığı yönetimi)
- **Dosya ve Dizin Yönetimi:** `os`, `shutil`

---
