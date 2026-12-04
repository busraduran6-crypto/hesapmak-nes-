import math
import re
import tkinter as tk


class HesapMakinesiMotoru:
    """Matematiksel ifadeleri işleyen, hata kontrolü ve işlem geçmişi tutan sınıf."""

    def __init__(self):
        self.ifade = ""
        self.ust_ifade = ""
        self.gecmis = []  # ("12 + 5", "17") formatında kayıt tutar

    def temizle(self):
        self.ifade = ""
        self.ust_ifade = ""
        return "0", ""

    def geri_al(self):
        if self.ifade:
            self.ifade = self.ifade[:-1]
        return (self.ifade if self.ifade else "0"), self.ust_ifade

    def karakter_ekle(self, karakter):
        # Ondalık nokta kontrolü: mevcut son sayıda zaten nokta varsa tekrar ekleme
        if karakter == ".":
            son_parca = self._son_sayi_parcasi()
            if "." in son_parca:
                return self._durum()
            if son_parca == "" or not son_parca[-1].isdigit():
                self.ifade += "0"

        # Operatör kontrolü (+, -, *, /, ^)
        if karakter in "+-*/^":
            if not self.ifade:
                if karakter == "-":
                    self.ifade = "-"
                return self._durum()

            if self.ifade[-1] in "+-*/^":
                self.ifade = self.ifade[:-1] + karakter
                return self._durum()

        # Kapalı parantezden veya sayıdan sonra açılan parantezde çarpma kolaylığı
        if karakter == "(" and self.ifade and (self.ifade[-1].isdigit() or self.ifade[-1] == ")"):
            self.ifade += "*"

        self.ifade += karakter
        return self._durum()

    def isaret_degistir(self):
        """Tek bir sayı varsa işaretini (+/-) değiştirir."""
        if not self.ifade or self.ifade == "-":
            return self._durum()

        temiz = self.ifade
        if temiz.startswith("-"):
            self.ifade = temiz[1:]
        elif re.fullmatch(r"\d+(\.\d+)?", temiz):
            self.ifade = "-" + temiz
        return self._durum()

    def yuzde_al(self):
        """Mevcut ifadenin sayısal değerini yüzdeye çevirir (100'e böler)."""
        if not self.ifade or self.ifade[-1] in "+-*/^(":
            return self._durum()

        try:
            deger = self._guvenli_hesapla(self.ifade)
            sonuc = deger / 100
            bicimli = self._sayiyi_bicimlendir(sonuc)
            self.ust_ifade = f"({self.ifade}) / 100"
            self.ifade = bicimli
            return self.ifade, self.ust_ifade
        except ZeroDivisionError:
            return self._hata_durumu("Sıfıra Bölünemez")
        except Exception:
            return self._hata_durumu("Geçersiz İşlem")

    def kare_al(self):
        """Mevcut ifadenin karesini alır."""
        if not self.ifade or self.ifade[-1] in "+-*/^(":
            return self._durum()

        try:
            deger = self._guvenli_hesapla(self.ifade)
            sonuc = deger ** 2
            bicimli = self._sayiyi_bicimlendir(sonuc)
            self.ust_ifade = f"({self.ifade})²"
            self.ifade = bicimli
            return self.ifade, self.ust_ifade
        except OverflowError:
            return self._hata_durumu("Sayı Çok Büyük")
        except Exception:
            return self._hata_durumu("Geçersiz İşlem")

    def karekok_al(self):
        """Mevcut ifadenin karekökünü alır."""
        if not self.ifade or self.ifade[-1] in "+-*/^(":
            return self._durum()

        try:
            deger = self._guvenli_hesapla(self.ifade)
            if deger < 0:
                return self._hata_durumu("Negatif Kök Yok")
            sonuc = math.sqrt(deger)
            bicimli = self._sayiyi_bicimlendir(sonuc)
            self.ust_ifade = f"√({self.ifade})"
            self.ifade = bicimli
            return self.ifade, self.ust_ifade
        except Exception:
            return self._hata_durumu("Geçersiz İşlem")

    def hesapla(self):
        """İfadeyi değerlendirir, geçmişe kaydeder ve sonucu döndürür."""
        if not self.ifade:
            return "0", ""

        temiz_ifade = self.ifade
        while temiz_ifade and temiz_ifade[-1] in "+-*/^":
            temiz_ifade = temiz_ifade[:-1]

        # Eksik parantezleri otomatik kapatma kolaylığı
        acik_parantez = temiz_ifade.count("(") - temiz_ifade.count(")")
        if acik_parantez > 0:
            temiz_ifade += ")" * acik_parantez

        if not temiz_ifade or temiz_ifade == "-":
            self.ifade = ""
            self.ust_ifade = ""
            return "0", ""

        try:
            sonuc = self._guvenli_hesapla(temiz_ifade)
            if isinstance(sonuc, float) and (math.isinf(sonuc) or math.isnan(sonuc)):
                raise ZeroDivisionError("Tanımsız veya sonsuz sonuç")

            bicimli_sonuc = self._sayiyi_bicimlendir(sonuc)
            kayit_ifade = temiz_ifade
            self.gecmis.insert(0, (kayit_ifade, bicimli_sonuc))
            self.gecmis = self.gecmis[:20]  # Son 20 işlemi tut

            self.ust_ifade = f"{kayit_ifade} ="
            self.ifade = bicimli_sonuc
            return self.ifade, self.ust_ifade
        except ZeroDivisionError:
            return self._hata_durumu("Sıfıra Bölünemez")
        except OverflowError:
            return self._hata_durumu("Sayı Çok Büyük")
        except Exception:
            return self._hata_durumu("Hatalı İfade")

    def _guvenli_hesapla(self, ifade):
        """Üs işaretini (^) Python üs operatörüne (**) çevirip güvenli hesaplar."""
        python_ifadesi = ifade.replace("^", "**")
        izinli_karakterler = set("0123456789+-*/().* ")
        if not set(python_ifadesi).issubset(izinli_karakterler):
            raise ValueError("İzin verilmeyen karakter")

        return eval(python_ifadesi, {"__builtins__": None}, {})

    def _hata_durumu(self, mesaj):
        self.ifade = ""
        self.ust_ifade = ""
        return mesaj, ""

    def _son_sayi_parcasi(self):
        parcalar = re.split(r"[+\-*/^()]", self.ifade)
        return parcalar[-1] if parcalar else ""

    def _sayiyi_bicimlendir(self, sayi):
        if isinstance(sayi, float):
            if sayi.is_integer() and abs(sayi) < 1e15:
                return str(int(sayi))
            return f"{round(sayi, 10):g}"
        return str(sayi)

    def _durum(self):
        return (self.ifade if self.ifade else "0"), self.ust_ifade


class HesapMakinesiUygulamasi:
    """Tkinter ile tema destekli, işlem geçmişli hesap makinesi arayüzü."""

    TEMALAR = {
        "koyu": {
            "pencere_bg": "#181825",
            "ekran_bg": "#242438",
            "ust_yazi": "#A6ADC8",
            "ana_yazi": "#FFFFFF",
            "tus_sayi": "#2E2E46",
            "tus_sayi_fg": "#F5F5F7",
            "tus_fonk": "#3C3C5A",
            "tus_fonk_fg": "#E2E8F0",
            "tus_islem": "#F59E0B",
            "tus_islem_fg": "#111827",
            "tus_esittir": "#10B981",
            "tus_esittir_fg": "#111827",
            "tus_temizle": "#EF4444",
            "tus_temizle_fg": "#FFFFFF",
            "gecmis_bg": "#1E1E2E",
            "gecmis_kart": "#2A2A40",
        },
        "acik": {
            "pencere_bg": "#F1F5F9",
            "ekran_bg": "#FFFFFF",
            "ust_yazi": "#64748B",
            "ana_yazi": "#0F172A",
            "tus_sayi": "#E2E8F0",
            "tus_sayi_fg": "#0F172A",
            "tus_fonk": "#CBD5E1",
            "tus_fonk_fg": "#0F172A",
            "tus_islem": "#F59E0B",
            "tus_islem_fg": "#FFFFFF",
            "tus_esittir": "#059669",
            "tus_esittir_fg": "#FFFFFF",
            "tus_temizle": "#DC2626",
            "tus_temizle_fg": "#FFFFFF",
            "gecmis_bg": "#E2E8F0",
            "gecmis_kart": "#FFFFFF",
        },
    }

    def __init__(self, pencere):
        self.pencere = pencere
        self.pencere.title("Python Gelişmiş Hesap Makinesi")
        self.pencere.geometry("560x560")
        self.pencere.minsize(520, 520)

        self.aktif_tema = "koyu"
        self.motor = HesapMakinesiMotoru()

        self.ana_ekran_metni = tk.StringVar(value="0")
        self.ust_ekran_metni = tk.StringVar(value="")

        self._arayuzu_olustur()
        self._temayi_uygula()
        self._klavye_bagla()

    def _arayuzu_olustur(self):
        # Sol taraf: Hesap makinesi | Sağ taraf: İşlem geçmişi
        self.sol_panel = tk.Frame(self.pencere, padx=10, pady=10)
        self.sol_panel.pack(side="left", fill="both", expand=True)

        self.sag_panel = tk.Frame(self.pencere, width=185, padx=10, pady=10)
        self.sag_panel.pack(side="right", fill="y")
        self.sag_panel.pack_propagate(False)

        # Üst araç çubuğu (Tema değiştirme)
        ust_bar = tk.Frame(self.sol_panel)
        ust_bar.pack(fill="x", pady=(0, 6))

        self.tema_butonu = tk.Button(
            ust_bar,
            text="☀ Açık Tema",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
            command=self._tema_degistir,
        )
        self.tema_butonu.pack(side="right")

        # Ekran alanı
        self.ekran_kutu = tk.Frame(self.sol_panel, padx=12, pady=10)
        self.ekran_kutu.pack(fill="x", pady=(0, 10))

        self.ust_etiket = tk.Label(
            self.ekran_kutu,
            textvariable=self.ust_ekran_metni,
            font=("Segoe UI", 11),
            anchor="e",
        )
        self.ust_etiket.pack(fill="x")

        self.ana_etiket = tk.Label(
            self.ekran_kutu,
            textvariable=self.ana_ekran_metni,
            font=("Segoe UI", 26, "bold"),
            anchor="e",
            pady=4,
        )
        self.ana_etiket.pack(fill="x")

        # Tuş takımı alanı (6 satır x 4 sütun)
        self.tus_kutu = tk.Frame(self.sol_panel)
        self.tus_kutu.pack(fill="both", expand=True)

        for r in range(6):
            self.tus_kutu.rowconfigure(r, weight=1)
        for c in range(4):
            self.tus_kutu.columnconfigure(c, weight=1)

        # (Metin, Satır, Sütun, Tür, Komut)
        tus_plani = [
            ("C", 0, 0, "temizle", self._temizle),
            ("⌫", 0, 1, "fonk", self._geri_al),
            ("%", 0, 2, "fonk", self._yuzde),
            ("/", 0, 3, "islem", lambda: self._karakter("/")),

            ("x²", 1, 0, "fonk", self._kare),
            ("√x", 1, 1, "fonk", self._karekok),
            ("^", 1, 2, "fonk", lambda: self._karakter("^")),
            ("*", 1, 3, "islem", lambda: self._karakter("*")),

            ("7", 2, 0, "sayi", lambda: self._karakter("7")),
            ("8", 2, 1, "sayi", lambda: self._karakter("8")),
            ("9", 2, 2, "sayi", lambda: self._karakter("9")),
            ("-", 2, 3, "islem", lambda: self._karakter("-")),

            ("4", 3, 0, "sayi", lambda: self._karakter("4")),
            ("5", 3, 1, "sayi", lambda: self._karakter("5")),
            ("6", 3, 2, "sayi", lambda: self._karakter("6")),
            ("+", 3, 3, "islem", lambda: self._karakter("+")),

            ("1", 4, 0, "sayi", lambda: self._karakter("1")),
            ("2", 4, 1, "sayi", lambda: self._karakter("2")),
            ("3", 4, 2, "sayi", lambda: self._karakter("3")),
            ("(", 4, 3, "fonk", lambda: self._karakter("(")),

            ("±", 5, 0, "fonk", self._isaret_degistir),
            ("0", 5, 1, "sayi", lambda: self._karakter("0")),
            (".", 5, 2, "sayi", lambda: self._karakter(".")),
            ("=", 5, 3, "esittir", self._hesapla),
        ]

        self.butonlar = []
        for metin, satir, sutun, tur, komut in tus_plani:
            btn = tk.Button(
                self.tus_kutu,
                text=metin,
                font=("Segoe UI", 14, "bold"),
                relief="flat",
                bd=0,
                cursor="hand2",
                command=komut,
            )
            btn.grid(row=satir, column=sutun, sticky="nsew", padx=3, pady=3)
            self.butonlar.append((btn, tur))

        # Sağ panel: İşlem Geçmişi
        gecmis_ust = tk.Frame(self.sag_panel)
        gecmis_ust.pack(fill="x", pady=(0, 8))

        self.gecmis_baslik = tk.Label(
            gecmis_ust,
            text="Geçmiş",
            font=("Segoe UI", 12, "bold"),
        )
        self.gecmis_baslik.pack(side="left")

        self.gecmis_sil_btn = tk.Button(
            gecmis_ust,
            text="Temizle",
            font=("Segoe UI", 8, "bold"),
            relief="flat",
            bd=0,
            padx=6,
            pady=2,
            cursor="hand2",
            command=self._gecmis_temizle,
        )
        self.gecmis_sil_btn.pack(side="right")

        self.gecmis_liste_kutu = tk.Frame(self.sag_panel)
        self.gecmis_liste_kutu.pack(fill="both", expand=True)

    def _temayi_uygula(self):
        t = self.TEMALAR[self.aktif_tema]

        self.pencere.configure(bg=t["pencere_bg"])
        self.sol_panel.configure(bg=t["pencere_bg"])
        self.sag_panel.configure(bg=t["gecmis_bg"])
        self.gecmis_liste_kutu.configure(bg=t["gecmis_bg"])

        self.ekran_kutu.configure(bg=t["ekran_bg"])
        self.ust_etiket.configure(bg=t["ekran_bg"], fg=t["ust_yazi"])
        self.ana_etiket.configure(bg=t["ekran_bg"], fg=t["ana_yazi"])

        self.tus_kutu.configure(bg=t["pencere_bg"])
        self.gecmis_baslik.configure(bg=t["gecmis_bg"], fg=t["ana_yazi"])

        if self.aktif_tema == "koyu":
            self.tema_butonu.configure(text="☀ Açık Tema", bg="#3C3C5A", fg="#FFFFFF")
            self.gecmis_sil_btn.configure(bg="#3C3C5A", fg="#E2E8F0")
        else:
            self.tema_butonu.configure(text="🌙 Koyu Tema", bg="#CBD5E1", fg="#0F172A")
            self.gecmis_sil_btn.configure(bg="#CBD5E1", fg="#0F172A")

        renk_haritasi = {
            "sayi": (t["tus_sayi"], t["tus_sayi_fg"]),
            "fonk": (t["tus_fonk"], t["tus_fonk_fg"]),
            "islem": (t["tus_islem"], t["tus_islem_fg"]),
            "esittir": (t["tus_esittir"], t["tus_esittir_fg"]),
            "temizle": (t["tus_temizle"], t["tus_temizle_fg"]),
        }

        for btn, tur in self.butonlar:
            bg_r, fg_r = renk_haritasi[tur]
            btn.configure(bg=bg_r, fg=fg_r, activebackground=bg_r, activeforeground=fg_r)

        self._gecmis_yenile()

    def _gecmis_yenile(self):
        for widget in self.gecmis_liste_kutu.winfo_children():
            widget.destroy()

        t = self.TEMALAR[self.aktif_tema]

        if not self.motor.gecmis:
            bos_etiket = tk.Label(
                self.gecmis_liste_kutu,
                text="Henüz işlem yok",
                font=("Segoe UI", 9),
                bg=t["gecmis_bg"],
                fg=t["ust_yazi"],
            )
            bos_etiket.pack(pady=20)
            return

        for ifade, sonuc in self.motor.gecmis[:10]:
            kart = tk.Button(
                self.gecmis_liste_kutu,
                text=f"{ifade}\n= {sonuc}",
                font=("Segoe UI", 9),
                justify="right",
                anchor="e",
                bg=t["gecmis_kart"],
                fg=t["ana_yazi"],
                activebackground=t["gecmis_kart"],
                activeforeground=t["ana_yazi"],
                relief="flat",
                bd=0,
                padx=8,
                pady=6,
                cursor="hand2",
                command=lambda s=sonuc: self._gecmisten_yukle(s),
            )
            kart.pack(fill="x", pady=(0, 6))

    def _gecmisten_yukle(self, deger):
        self.motor.ifade = str(deger)
        self.motor.ust_ifade = "Geçmişten yüklendi"
        self._ekrani_guncelle(self.motor.ifade, self.motor.ust_ifade)

    def _gecmis_temizle(self):
        self.motor.gecmis.clear()
        self._gecmis_yenile()

    def _tema_degistir(self):
        self.aktif_tema = "acik" if self.aktif_tema == "koyu" else "koyu"
        self._temayi_uygula()

    def _ekrani_guncelle(self, ana, ust):
        self.ana_ekran_metni.set(ana)
        self.ust_ekran_metni.set(ust)

    def _karakter(self, k):
        ana, ust = self.motor.karakter_ekle(k)
        self._ekrani_guncelle(ana, ust)

    def _temizle(self):
        ana, ust = self.motor.temizle()
        self._ekrani_guncelle(ana, ust)

    def _geri_al(self):
        ana, ust = self.motor.geri_al()
        self._ekrani_guncelle(ana, ust)

    def _isaret_degistir(self):
        ana, ust = self.motor.isaret_degistir()
        self._ekrani_guncelle(ana, ust)

    def _yuzde(self):
        ana, ust = self.motor.yuzde_al()
        self._ekrani_guncelle(ana, ust)

    def _kare(self):
        ana, ust = self.motor.kare_al()
        self._ekrani_guncelle(ana, ust)

    def _karekok(self):
        ana, ust = self.motor.karekok_al()
        self._ekrani_guncelle(ana, ust)

    def _hesapla(self):
        ana, ust = self.motor.hesapla()
        self._ekrani_guncelle(ana, ust)
        self._gecmis_yenile()

    def _klavye_bagla(self):
        self.pencere.bind("<Key>", self._klavye_olayi)
        self.pencere.bind("<Return>", lambda e: self._hesapla())
        self.pencere.bind("<BackSpace>", lambda e: self._geri_al())
        self.pencere.bind("<Escape>", lambda e: self._temizle())

    def _klavye_olayi(self, event):
        tus = event.char
        if tus in "0123456789+-*/^().":
            self._karakter(tus)
        elif tus == "%":
            self._yuzde()


if __name__ == "__main__":
    pencere = tk.Tk()
    uygulama = HesapMakinesiUygulamasi(pencere)
    pencere.mainloop()