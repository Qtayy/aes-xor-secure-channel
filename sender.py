import socket
from crypto_utils import encrypt_message, load_config, send_packet


def main():
    cfg = load_config()
    key = cfg["key"]
    port = cfg["port"]

    target_ip = input("Alıcı Laptop IP (yerel test için boş bırak -> 127.0.0.1): ").strip()
    if not target_ip:
        target_ip = "127.0.0.1"

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    print(f"[*] {target_ip}:{port} adresine bağlanılıyor...")
    sock.connect((target_ip, port))
    print("[+] Bağlantı başarılı! Çıkmak için 'q' yaz.\n")

    try:
        while True:
            msg = input("Mesaj yaz > ")
            if msg.lower() == "q":
                break
            if not msg:
                continue

            res = encrypt_message(msg, key)
            send_packet(sock, res["packet"])

            print("\n--- MESAJ ŞİFRELENDİ VE GÖNDERİLDİ ---")
            print(f"1. Orijinal Mesaj ({len(res['msg_bytes'])} byte) : {msg}")
            print(f"2. Üretilen RN (hex)         : {res['rn'].hex()}")
            print(f"3. XOR -> MaskedMessage (hex): {res['masked_message'].hex()}")
            print(f"4. AES Nonce / Tag (hex)     : {res['nonce'].hex()} | {res['tag'].hex()}")
            print(f"5. AES Ciphertext (hex)      : {res['ciphertext'].hex()}")
            print("-" * 55 + "\n")
    except KeyboardInterrupt:
        pass
    finally:
        sock.close()
        print("Bağlantı kapatıldı.")


if __name__ == "__main__":
    main()
