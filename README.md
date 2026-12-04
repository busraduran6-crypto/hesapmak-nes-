# Python Gelişmiş Hesap Makinesi

Bu proje, Python programlama dili ve `tkinter` kütüphanesi kullanılarak geliştirilmiş; açık/koyu tema desteği, işlem geçmişi ve klavye kısayollarına sahip bir masaüstü hesap makinesi uygulamasıdır.

## Projenin Amacı ve Özellikleri
Uygulama, temel ve bilimsel hesaplamaları modern bir arayüz üzerinden hatasız gerçekleştirmek amacıyla tasarlanmıştır. Başlıca özellikleri şunlardır:
* **Matematiksel İşlemler:** Dört işlemin yanı sıra üs alma (`^`), kare alma (`x²`), karekök (`√x`), yüzde hesaplama (`%`), işaret değiştirme (`±`) ve iç içe parantezli işlemleri destekler.
* **İşlem Geçmişi:** Yapılan son 20 işlemi sağ panelde saklar. Geçmişteki herhangi bir sonuca tıklandığında o değer ekrana yüklenerek yeni işlemlerde kullanılabilir.
* **Tema Seçeneği:** Kullanıcı tek tuşla koyu ve açık renk temaları arasında geçiş yapabilir.
* **Klavye Kısayolları:** Fare kullanımına ek olarak klavyeden rakamlar, operatörler, `Enter` (hesapla), `Backspace` (geri al) ve `Esc` (temizle) tuşlarıyla kontrol edilebilir.
* **Hata Kontrolü:** Sıfıra bölme, negatif sayının karekökünü alma veya eksik parantez bırakma gibi durumları algılayarak programın çökmesini engeller ve kullanıcıyı uyarır.

## Nasıl Çalıştırılır?
Proje yalnızca Python'ın kendi standart kütüphanelerini (`tkinter`, `math`, `re`) kullanır; dışarıdan ekstra bir paket veya kütüphane kurulumu gerektirmez.

1. Bilgisayarınızda **Python 3** yüklü olduğundan emin olun.
2. Proje dosyalarını bilgisayarınıza indirin (veya GitHub deposunu klonlayın).
3. Terminal veya komut istemcisini (CMD) proje klasörünün içinde açıp şu komutu çalıştırın:
   ```bash
   python hesap_makinesi.py