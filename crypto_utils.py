import base64
import json
import secrets
import socket
import struct
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def load_config(path: str = "config.json") -> dict:
    with open(path, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    key = bytes.fromhex(cfg["aes_key_hex"])
    if len(key) != 32:
        raise ValueError("AES-256 anahtarı 32 byte (64 hex karakter) olmalıdır.")
    cfg["key"] = key
    return cfg


def xor_bytes(data: bytes, mask: bytes) -> bytes:
    if len(data) != len(mask):
        raise ValueError("XOR işlemi için veri ve maske aynı byte uzunluğunda olmalıdır.")
    return bytes(a ^ b for a, b in zip(data, mask))


def encrypt_message(plaintext: str, key: bytes) -> dict:
    # 1. Mesajı byte'a çevir ve aynı byte uzunluğunda yeni RNG dizisi üret
    msg_bytes = plaintext.encode("utf-8")
    rn = secrets.token_bytes(len(msg_bytes))

    # 2. Byte bazında XOR maskeleme
    masked_message = xor_bytes(msg_bytes, rn)

    # 3. AES-256-GCM şifreleme (12-byte ayrı nonce, RN yerine geçmez)
    nonce = secrets.token_bytes(12)
    aesgcm = AESGCM(key)
    ct_with_tag = aesgcm.encrypt(nonce, masked_message, None)
    ciphertext, tag = ct_with_tag[:-16], ct_with_tag[-16:]

    packet = {
        "rn": base64.b64encode(rn).decode("ascii"),
        "nonce": base64.b64encode(nonce).decode("ascii"),
        "ciphertext": base64.b64encode(ciphertext).decode("ascii"),
        "tag": base64.b64encode(tag).decode("ascii"),
    }

    return {
        "packet": packet,
        "msg_bytes": msg_bytes,
        "rn": rn,
        "masked_message": masked_message,
        "nonce": nonce,
        "ciphertext": ciphertext,
        "tag": tag,
    }


def decrypt_message(packet: dict, key: bytes) -> dict:
    # 1. Gelen alanları Base64'ten çöz
    rn = base64.b64decode(packet["rn"])
    nonce = base64.b64decode(packet["nonce"])
    ciphertext = base64.b64decode(packet["ciphertext"])
    tag = base64.b64decode(packet["tag"])

    # 2. AES-256-GCM şifre çözme -> MaskedMessage
    aesgcm = AESGCM(key)
    masked_message = aesgcm.decrypt(nonce, ciphertext + tag, None)

    # 3. Byte bazında XOR ile maskeyi kaldırma -> OriginalMessage
    original_bytes = xor_bytes(masked_message, rn)
    original_message = original_bytes.decode("utf-8")

    return {
        "rn": rn,
        "nonce": nonce,
        "ciphertext": ciphertext,
        "tag": tag,
        "masked_message": masked_message,
        "original_message": original_message,
    }


def send_packet(sock: socket.socket, packet: dict) -> None:
    payload = json.dumps(packet).encode("utf-8")
    # 4-byte uzunluk öneki (big-endian unsigned int) ile mesaj sınırı belirlenir
    header = struct.pack("!I", len(payload))
    sock.sendall(header + payload)


def recv_exact(sock: socket.socket, n: int) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("Karşı taraf bağlantıyı kapattı.")
        buf.extend(chunk)
    return bytes(buf)


def recv_packet(sock: socket.socket) -> dict:
    header = recv_exact(sock, 4)
    length = struct.unpack("!I", header)[0]
    payload = recv_exact(sock, length)
    return json.loads(payload.decode("utf-8"))
