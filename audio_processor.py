# audio_processor.py
import speech_recognition as sr
import threading

class AudioProcessor:
    def __init__(self, parca_suresi=120):
        self.parca_suresi = parca_suresi
        self.recognizer = sr.Recognizer()

    def process_audio(self, dosya_yolu, status_callback, text_callback, success_callback, error_callback, progress_callback):
        """İşlemi arka planda başlatır ve ilerleme yüzdesini hesaplar."""
        def run_process():
            son_metin = ""
            try:
                with sr.AudioFile(dosya_yolu) as source:
                    toplam_sure = int(source.DURATION) 
                    
                    baslangic = 0
                    while baslangic < toplam_sure:
                        # --- YÜZDE HESAPLAMA ---
                        yuzde = int((baslangic / toplam_sure) * 100)
                        progress_callback(yuzde) # Yüzdeyi arayüze gönder
                        
                        # --- SANİYE BİLGİSİ ---
                        status_callback(f"İşleniyor: {baslangic} - {baslangic + self.parca_suresi} saniye arası / Toplam: {toplam_sure} sn")
                        
                        audio = self.recognizer.record(source, duration=self.parca_suresi)

                        try:
                            text = self.recognizer.recognize_google(audio, language="tr-TR")
                            son_metin += text + "\n"
                            text_callback(text + "\n")
                            
                        except sr.UnknownValueError:
                            hata_notu = f"[{baslangic}-{baslangic + self.parca_suresi} saniye arasında anlaşılamayan ses var]\n"
                            son_metin += hata_notu
                            text_callback(hata_notu)
                            
                        except sr.RequestError as e:
                            hata_notu = f"\n[API bağlantısı koptu. Hata detayı: {e}]\n"
                            son_metin += hata_notu
                            text_callback(hata_notu)
                            break 

                        baslangic += self.parca_suresi

                # İşlem bittiğinde %100 yap ve başarı mesajını gönder
                progress_callback(100)
                status_callback(f"İşlem Tamamlandı. Toplam: {toplam_sure} saniye.")
                success_callback(son_metin)

            except Exception as e:
                error_callback(str(e))

        threading.Thread(target=run_process, daemon=True).start()