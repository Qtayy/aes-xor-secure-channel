# Kurulum ve Çalıştırma Rehberi (Windows - İki Laptop)

Bu rehber, iki Windows bilgisayarın aynı yerel ağ (veya telefon hotspot'u) üzerinden şifreli olarak haberleşmesi için gereken adım adım kurulum ve başlatma işlemlerini içerir.

---

## 1. Ortak Hazırlık (İki Laptopta da Yapılacak)

1. **Projeyi İndir:** GitHub deposundan **Code → Download ZIP** ile dosyaları indirip klasöre çıkar.
2. **Ağa Bağlan:** İki bilgisayarı da aynı Wi-Fi ağına (veya aynı telefonun hotspot'una) bağla.
3. **Python Kurulumu:** Yüklü değilse [python.org](https://www.python.org/downloads/) adresinden **Python 3.x** sürümünü indirip kur.
   > **Önemli:** Kurulum ekranının en altındaki **"Add python.exe to PATH"** seçeneğini mutlaka işaretle.
4. **Python Sürümünü Doğrula:** Proje klasöründe CMD açıp sürümü kontrol et:
   ```cmd
   py --version
   ```
5. **Gerekli Kütüphaneyi Kur:** Aynı CMD penceresinde `cryptography` paketini yükle:
   ```cmd
   pip install cryptography
   ```
   *(Eğer `pip` komutu tanınmazsa aşağıdaki alternatifi kullan)*:
   ```cmd
   py -m pip install cryptography
   ```

> Bu adımlar tamamlandığında her iki laptop da haberleşmeye hazırdır.

---

## 2. Alıcı Laptop (Server) Kurulumu

### 2.1. Yerel IP Adresini Öğren
CMD üzerinden aşağıdaki komutu çalıştır:
```cmd
ipconfig
```
Çıktıda **`Wireless LAN adapter Wi-Fi`** (veya *Kablosuz LAN bağdaştırıcısı Wi-Fi*) başlığının altındaki **IPv4 Address** değerini not et *(örnek: `192.168.43.15`)*.

### 2.2. Güvenlik Duvarında 5050 Portuna İzin Ver
**PowerShell**'i **Yönetici olarak çalıştır (Run as administrator)** ve şu komutu gir:
```powershell
New-NetFirewallRule -DisplayName "CryptoSock5050" -Direction Inbound -Protocol TCP -LocalPort 5050 -Action Allow
```
Bu komut, TCP **5050** portundan gelen bağlantılara izin verir.

### 2.3. Alıcıyı Başlat
Proje klasöründe açtığın CMD penceresinde sunucuyu çalıştır:
```cmd
python receiver.py
```
*(Gerekirse `py receiver.py` komutunu kullan.)*

**Beklenen Çıktı:**
```text
[ALICI HAZIR] Yerel IP: 192.168.x.x | Port: 5050
Gönderici bağlantısı bekleniyor...
```

---

## 3. Gönderici Laptop (Client) Kurulumu

### 3.1. Bağlantıyı Test Et (Ping)
CMD penceresinden alıcı laptopun IP adresine ping at:
```cmd
ping <ALICI_IP>
```
*(Örnek: `ping 192.168.43.15`)*

**Beklenen Çıktı:**
```text
Reply from 192.168.43.15: bytes=32 time=...ms
```

### 3.2. Göndericiyi Başlat ve Mesajlaş
Proje klasöründe açtığın CMD penceresinde istemciyi çalıştır:
```cmd
python sender.py
```
*(Gerekirse `py sender.py` komutunu kullan.)*

Ekrana gelen IP sorusuna alıcı laptopun IP adresini yazıp **Enter**'a bas:
```text
Alıcı Laptop IP: <ALICI_IP>
```

Bağlantı sağlandığında `Mesaj yaz >` satırından şifreli mesaj göndermeye başlayabilirsin. Çıkmak için `q` yazıp **Enter**'a basman yeterlidir.
