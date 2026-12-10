import socket
from cryptography.exceptions import InvalidTag
from crypto_utils import decrypt_message, load_config, recv_packet


def get_local_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def main():
    cfg = load_config()
    key = cfg["key"]
    port = cfg["port"]

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("0.0.0.0", port))
    server.listen(5)

    print("=" * 55)
    print(f"[ALICI HAZIR] Yerel IP: {get_local_ip()} | Port: {port}")
    print("Gönderici bağlantısı bekleniyor...")
    print("=" * 55)

    try:
        while True:
            conn, addr = server.accept()
            print(f"\n[+] Bağlantı kabul edildi: {addr[0]}:{addr[1]}")
            with conn:
                while True:
                    try:
                        packet = recv_packet(conn)
                    except ConnectionError:
                        print(f"[-] Bağlantı kapandı: {addr[0]}")
                        break

                    try:
                        res = decrypt_message(packet, key)
                        print("\n--- YENİ ŞİFRELİ PAKET ALINDI ---")
                        print(f"1. Gelen Ciphertext (hex)    : {res['ciphertext'].hex()}")
                        print(f"2. Gelen Nonce / Tag (hex)   : {res['nonce'].hex()} | {res['tag'].hex()}")
                        print(f"3. Gelen RN Maskesi (hex)    : {res['rn'].hex()}")
                        print(f"4. AES Çözümü -> Masked (hex): {res['masked_message'].hex()}")
                        print(f"5. XOR Sonrası Orijinal Mesaj: {res['original_message']}")
                        print("-" * 55)
                    except InvalidTag:
                        print("\n[HATA] AES çözümü başarısız! (Yanlış anahtar veya bozulmuş veri)")
                    except Exception as e:
                        print(f"\n[HATA] Paket işlenemedi: {e}")
    except KeyboardInterrupt:
        print("\nAlıcı kapatılıyor.")
    finally:
        server.close()


if __name__ == "__main__":
    main()
