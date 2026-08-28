# main_gui.py
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import shutil
import math
import random
from datetime import datetime
from audio_processor import AudioProcessor 

class SesCeviriciApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Transcriptor")
        self.root.geometry("750x680")
        
        # Renk Paleti Ayarları
        self.root_bg = "#150B60"       # 💖 En dış pencere arka planı
        self.bg_color = "#565870"      # İç panellerin arka planı 
        self.white = "#565870"         
        self.primary_color = "#282064" 
        self.secondary_color = "#282064" 
        
        # En dış pencerenin arka planını pembe yapıyoruz
        self.root.configure(bg=self.root_bg)
        
        self.dosya_yolu = ""
        self.son_metin = ""
        self.processor = AudioProcessor(parca_suresi=180)

        # Arşiv klasörü kontrolü
        self.arsiv_klasoru = "Arsiv"
        if not os.path.exists(self.arsiv_klasoru):
            os.makedirs(self.arsiv_klasoru)

        self.setup_tabs()

    def setup_tabs(self):
        style = ttk.Style()
        # 'clam' teması, notebook ve tab arka plan renklerinin tam olarak uygulanmasını sağlar
        style.theme_use('clam')
        
        style.configure("TNotebook", background=self.root_bg, borderwidth=0)
        style.configure("TNotebook.Tab", background=self.root_bg, borderwidth=0)
        
        # Sekme Tasarımı: Üst kısmı pembe arka plana tam uyumlu hale getirdik
        style.configure(
            "TNotebook.Tab", 
            font=("Segoe UI", 10, "bold"), 
            padding=[16, 10], 
            background="#7F74F1",  # Pasif sekme arkası (Koyu pembe tonu)
            foreground="#FFFFFF",  # Yazı rengi beyaz
            borderwidth=0
        )
        style.map(
            "TNotebook.Tab", 
            background=[("selected", self.white)],    # Seçili sekme beyaz kart gibi durur
            foreground=[("selected", self.primary_color)] # Seçili sekme yazısı pembe olur
        )
        
        style.configure("TProgressbar", thickness=16, background=self.primary_color, troughcolor="#E9ECEF", borderwidth=0)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)


        self.tab_islem = tk.Frame(self.notebook, bg=self.bg_color)
        self.tab_arsiv = tk.Frame(self.notebook, bg=self.bg_color)

        self.notebook.add(self.tab_islem, text="📚 Transkriptasyon İşlemi")
        self.notebook.add(self.tab_arsiv, text="📂 Geçmiş Arşiv")

        self.setup_islem_tab()
        self.setup_arsiv_tab()

    # ================= 1. SEKME: İŞLEM =================
    def setup_islem_tab(self):
        frame_top = tk.Frame(self.tab_islem, bg=self.bg_color)
        frame_top.pack(fill=tk.X, pady=(15, 10))

        self.btn_select = tk.Button(
            frame_top, text="WAV DOSYASI SEÇ", command=self.select_file, 
            width=22, height=2, bg=self.primary_color, fg=self.white,
            activebackground=self.secondary_color, activeforeground=self.white,
            font=("Segoe UI", 10, "bold"), relief="flat", cursor="hand2",
            highlightthickness=0, takefocus=0
        )
        self.btn_select.pack(side=tk.LEFT, padx=(0, 20))

        self.lbl_status = tk.Label(
            frame_top, text="Dönüştürmek istediğiniz .wav dosyasını seçin.", 
            font=("Segoe UI", 10, "bold"), bg=self.bg_color, fg="#333333"
        )
        self.lbl_status.pack(side=tk.LEFT, fill=tk.X, expand=True)

        frame_progress = tk.Frame(self.tab_islem, bg=self.bg_color)
        frame_progress.pack(fill=tk.X, pady=(0, 15))

        self.progress_bar = ttk.Progressbar(frame_progress, style="TProgressbar", orient="horizontal", mode="determinate")
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

        self.lbl_percent = tk.Label(frame_progress, text="%0", font=("Segoe UI", 10, "bold"), bg=self.bg_color, fg=self.primary_color)
        self.lbl_percent.pack(side=tk.RIGHT)

        frame_text = tk.Frame(self.tab_islem, bg=self.bg_color, highlightbackground="#A194C9", highlightthickness=1)
        frame_text.pack(fill=tk.BOTH, expand=True)

        self.text_output = tk.Text(
            frame_text, font=("Segoe UI", 10), bg=self.white, fg="#212529",
            relief="flat", wrap=tk.WORD, padx=12, pady=12, highlightthickness=0
        )
        self.text_output.pack(fill=tk.BOTH, expand=True)

        self.btn_save = tk.Button(
            self.tab_islem, text="METNİ FARKLI KAYDET", command=self.save_text, 
            width=25, height=2, bg=self.secondary_color, fg=self.white,
            activebackground=self.primary_color, activeforeground=self.white,
            font=("Segoe UI", 10, "bold"), relief="flat", cursor="hand2", state=tk.DISABLED,
            highlightthickness=0, takefocus=0
        )
        self.btn_save.pack(pady=(15, 5))

    # ================= 2. SEKME: ARŞİV =================
    def setup_arsiv_tab(self):
        self.frame_list_container = tk.Frame(self.tab_arsiv, bg=self.bg_color, width=320)
        self.frame_list_container.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10), pady=10)
        self.frame_list_container.pack_propagate(False)

        lbl_liste = tk.Label(self.frame_list_container, text="Kayıtlı Çeviriler", font=("Segoe UI", 11, "bold"), bg=self.bg_color, fg="#212529")
        lbl_liste.pack(anchor="w", pady=(0, 10))

        self.canvas_arsiv = tk.Canvas(self.frame_list_container, bg=self.bg_color, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.frame_list_container, orient="vertical", command=self.canvas_arsiv.yview)
        self.scrollable_frame = tk.Frame(self.canvas_arsiv, bg=self.bg_color)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas_arsiv.configure(scrollregion=self.canvas_arsiv.bbox("all"))
        )

        self.canvas_arsiv.create_window((0, 0), window=self.scrollable_frame, anchor="nw", width=300)
        self.canvas_arsiv.configure(yscrollcommand=self.scrollbar.set)

        self.canvas_arsiv.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        frame_icerik = tk.Frame(self.tab_arsiv, bg=self.bg_color)
        frame_icerik.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, pady=10)

        lbl_icerik = tk.Label(frame_icerik, text="Dosya İçeriği", font=("Segoe UI", 11, "bold"), bg=self.bg_color, fg="#212529")
        lbl_icerik.pack(anchor="w", pady=(0, 10))

        self.text_arsiv = tk.Text(
            frame_icerik, font=("Segoe UI", 10), bg=self.white, fg="#212529",
            relief="flat", wrap=tk.WORD, padx=15, pady=15, state=tk.DISABLED, highlightthickness=0
        )
        self.text_arsiv.pack(fill=tk.BOTH, expand=True)

        self.arsiv_listesini_guncelle()

    

    # ================= İŞLEM FONKSİYONLARI =================
    def select_file(self):
        self.dosya_yolu = filedialog.askopenfilename(title="Ses Dosyası Seç", filetypes=[("WAV Dosyaları", "*.wav")])
        if self.dosya_yolu:
            self.btn_select.config(state=tk.DISABLED, bg="#D3D3D3")
            self.btn_save.config(state=tk.DISABLED, bg="#D3D3D3")
            self.text_output.delete("1.0", tk.END)
            self.son_metin = ""
            self.progress_bar["value"] = 0
            self.lbl_percent.config(text="%0")
            
            self.processor.process_audio(
                dosya_yolu=self.dosya_yolu,
                status_callback=self.update_status,
                text_callback=self.append_text,
                success_callback=self.on_success,
                error_callback=self.on_error,
                progress_callback=self.update_progress
            )

    def update_status(self, message: str):
        self.root.after(0, lambda: self.lbl_status.config(text=message))

    def update_progress(self, percent: int):
        self.root.after(0, lambda: self.progress_bar.config(value=percent))
        self.root.after(0, lambda: self.lbl_percent.config(text=f"%{percent}"))

    def append_text(self, text: str):
        self.root.after(0, lambda: self.text_output.insert(tk.END, text))
        self.root.after(0, lambda: self.text_output.see(tk.END))

    def on_success(self, final_text: str):
        self.son_metin = final_text
        self.root.after(0, lambda: self.btn_select.config(state=tk.NORMAL, bg=self.primary_color))
        self.root.after(0, lambda: self.btn_save.config(state=tk.NORMAL, bg=self.secondary_color))
        self.otomatik_arsivle(final_text)

    def on_error(self, error_message: str):
        self.update_status("İşlem başarısız oldu.")
        self.root.after(0, lambda: messagebox.showerror("Hata", f"Bir sorun oluştu:\n{error_message}"))
        self.root.after(0, lambda: self.btn_select.config(state=tk.NORMAL, bg=self.primary_color))

    def save_text(self):
        save_path = filedialog.asksaveasfilename(
            defaultextension=".txt", initialfile="ses_dokumu.txt",
            title="Metni Farklı Kaydet", filetypes=[("Text Dosyaları", "*.txt")]
        )
        if save_path:
            with open(save_path, 'w', encoding='utf-8') as f:
                f.write(self.son_metin)
            messagebox.showinfo("Başarılı", f"Dosya kaydedildi:\n{save_path}")

    # ================= ARŞİV FONKSİYONLARI =================
    def otomatik_arsivle(self, metin):
        # Orijinal dosya adını al ve uzantısını .txt olarak değiştir
        orijinal_isim = os.path.basename(self.dosya_yolu)
        txt_adi = os.path.splitext(orijinal_isim)[0] + ".txt"
        txt_yolu = os.path.join(self.arsiv_klasoru, txt_adi)
        
        try:
            with open(txt_yolu, 'w', encoding='utf-8') as f:
                f.write(metin)
            self.root.after(0, self.arsiv_listesini_guncelle)
        except Exception as e:
            print(f"Arşivleme hatası: {e}")

    def arsiv_listesini_guncelle(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        try:
            # Dosyaları okuyup değiştirilme tarihine göre sıralıyoruz (En yeni çeviri en üstte olsun diye)
            dosyalar = [d for d in os.listdir(self.arsiv_klasoru) if d.endswith(".txt")]
            dosyalar.sort(key=lambda x: os.path.getmtime(os.path.join(self.arsiv_klasoru, x)), reverse=True)

            for txt_dosya in dosyalar:
                txt_yolu = os.path.join(self.arsiv_klasoru, txt_dosya)
                
                # Sadece .txt kısmını silip orijinal başlığı bırakıyoruz
                baslik_metni = txt_dosya.replace(".txt", "")

                kutu = tk.Frame(self.scrollable_frame, bg=self.white, highlightbackground="#CED4DA", highlightthickness=1)
                kutu.pack(fill=tk.X, pady=6, padx=5)

                # Yanına belge ikonu ekledik
                lbl_baslik = tk.Label(kutu, text=f"📄 {baslik_metni}", font=("Segoe UI", 9, "bold"), bg=self.white, fg="#212529")
                lbl_baslik.pack(anchor="w", padx=10, pady=(10, 5))

                btn_frame = tk.Frame(kutu, bg=self.white)
                btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

                btn_oku = tk.Button(
                    btn_frame, text="📖 Metni Oku", command=lambda t=txt_yolu: self.arsiv_oku(t),
                    bg="#E9ECEF", fg="#212529", relief="flat", cursor="hand2", font=("Segoe UI", 8, "bold"),
                    highlightthickness=0, takefocus=0
                )
                btn_oku.pack(side=tk.LEFT)

                right_action_frame = tk.Frame(btn_frame, bg=self.white)
                right_action_frame.pack(side=tk.RIGHT)

                btn_sil = tk.Button(
                    right_action_frame, text="🗑️", command=lambda t=txt_yolu: self.arsivden_sil(t),
                    bg="#FFEBEE", fg="#C62828", relief="flat", cursor="hand2", font=("Segoe UI", 9, "bold"),
                    highlightthickness=0, takefocus=0
                )
                btn_sil.pack(side=tk.TOP, fill=tk.X, pady=(0, 4))

                btn_metin_indir = tk.Button(
                    right_action_frame, text="📥 Metni İndir", command=lambda t=txt_yolu: self.metni_indir(t),
                    bg="#E3F2FD", fg="#1565C0", relief="flat", cursor="hand2", font=("Segoe UI", 8, "bold"),
                    highlightthickness=0, takefocus=0
                )
                btn_metin_indir.pack(side=tk.BOTTOM)

        except Exception as e:
            print(f"Arşiv okuma hatası: {e}")

    def arsivden_sil(self, txt_yolu):
        cevap = messagebox.askyesno("Emin misiniz?", "Silmek istediğinizden emin misiniz?")
        if cevap:
            try:
                if os.path.exists(txt_yolu):
                    os.remove(txt_yolu)
                
                self.text_arsiv.config(state=tk.NORMAL)
                self.text_arsiv.delete("1.0", tk.END)
                self.text_arsiv.config(state=tk.DISABLED)
                
                self.arsiv_listesini_guncelle()
            except Exception as e:
                messagebox.showerror("Hata", f"Dosya silinemedi:\n{str(e)}")

    def arsiv_oku(self, txt_yolu):
        try:
            with open(txt_yolu, 'r', encoding='utf-8') as f:
                icerik = f.read()
                
            self.text_arsiv.config(state=tk.NORMAL)
            self.text_arsiv.delete("1.0", tk.END)
            self.text_arsiv.insert(tk.END, icerik)
            self.text_arsiv.config(state=tk.DISABLED)
        except Exception as e:
            messagebox.showerror("Hata", f"Metin okunamadı:\n{str(e)}")

    def metni_indir(self, kaynak_txt):
        kaydedilecek_yer = filedialog.asksaveasfilename(
            defaultextension=".txt", 
            initialfile=os.path.basename(kaynak_txt),
            title="Metni Bilgisayara İndir", 
            filetypes=[("Text Dosyaları", "*.txt")]
        )
        if kaydedilecek_yer:
            try:
                with open(kaynak_txt, 'r', encoding='utf-8') as f:
                    icerik = f.read()
                with open(kaydedilecek_yer, 'w', encoding='utf-8') as f:
                    f.write(icerik)
                messagebox.showinfo("Başarılı", "Metin dosyası başarıyla indirildi!")
            except Exception as e:
                messagebox.showerror("Hata", f"Dosya indirilemedi:\n{str(e)}")

if __name__ == "__main__":
    main_window = tk.Tk()
    app = SesCeviriciApp(main_window)
    main_window.mainloop()