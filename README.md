# aes-xor-secure-channel

A lightweight two-layer encrypted TCP messaging tool built in Python. It combines per-message CSPRNG byte-wise XOR masking with AES-256-GCM authenticated encryption over length-prefixed JSON frames.

## Cryptographic Pipeline

Each message passes through two distinct cryptographic stages before transmission:

```text
[Sender]
  Plaintext (UTF-8)
       │
       ├──► CSPRNG (secrets.token_bytes) ──► RN (len == len(Plaintext))
       ▼
  Byte-wise XOR (Plaintext ⊕ RN) ────────► MaskedMessage
       │
       ├──► AES-256-GCM (Key + 12B Nonce) ► Ciphertext + 16B Auth Tag
       ▼
  Base64 JSON Payload + 4-Byte Length Header ──► TCP Socket

[Receiver]
  TCP Socket ──► Read 4-Byte Length Header ──► Parse JSON Payload
       │
       ├──► AES-256-GCM Decrypt & Verify Tag ──► MaskedMessage
       ▼
  Byte-wise XOR (MaskedMessage ⊕ RN) ──────────► Recovered Plaintext
```

### Security & Protocol Design
* **Per-Message XOR Masking:** A fresh cryptographically secure random byte sequence (`RN`) matching the exact byte length of the UTF-8 payload is generated via `secrets.token_bytes()` for every message.
* **Authenticated Encryption (AES-256-GCM):** The XOR-masked payload is encrypted using a 256-bit pre-shared key (`aes_key_hex`) and an independent 96-bit (`12-byte`) random nonce. The 128-bit (`16-byte`) GCM authentication tag ensures ciphertext integrity and authenticity.
* **TCP Stream Framing:** Because TCP is a byte-stream protocol, each JSON packet is prefixed with a 4-byte big-endian unsigned integer (`!I`) specifying the exact payload length in bytes.

## Repository Structure

```text
cryptosock-aes-gcm/
├── config.json       # Pre-shared 256-bit AES key (hex) and TCP port configuration
├── crypto_utils.py   # CSPRNG, XOR masking, AES-256-GCM routines, and TCP framing
├── receiver.py       # TCP server that receives, decrypts, and unmasks messages
├── sender.py         # TCP client that masks, encrypts, and transmits messages
└── README.md         # Setup, architecture, and usage documentation
```

## Prerequisites & Installation

* **Python:** 3.10 or higher
* **Dependency:** `cryptography`

1. Clone the repository on both machines:
   ```bash
   git clone [https://github.com/](https://github.com/)<your-username>/cryptosock-aes-gcm.git
   cd cryptosock-aes-gcm
   ```

2. Install the required package:
   ```bash
   pip install cryptography
   ```

## Configuration

Both devices must share the exact same `config.json` file before establishing a connection:

```json
{
  "aes_key_hex": "3a7f9c12e4b805d6f1a2c3e4b5d607891a2b3c4d5e6f708192a3b4c5d6e7f809",
  "port": 5050
}
```

To generate a new 256-bit (32-byte) hex key:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

## Usage

### Option A: Single-Machine Localhost Test
1. Open **Terminal 1** and start the receiver:
   ```bash
   python receiver.py
   ```
2. Open **Terminal 2**, start the sender, and press `Enter` to use `127.0.0.1`:
   ```bash
   python sender.py
   ```

### Option B: Two-Laptop LAN / Mobile Hotspot Test
1. Connect both laptops to the same local network or mobile hotspot.
2. Allow inbound TCP traffic on port `5050` on the **receiver** machine:
   * **Windows (Administrator PowerShell):**
     ```powershell
     New-NetFirewallRule -DisplayName "CryptoSock5050" -Direction Inbound -Protocol TCP -LocalPort 5050 -Action Allow
     ```
   * **Linux (`ufw`):**
     ```bash
     sudo ufw allow 5050/tcp
     ```
3. Start the receiver on Laptop A and note the printed local IPv4 address:
   ```bash
   python receiver.py
   ```
4. Start the sender on Laptop B, enter Laptop A's IPv4 address, and send messages:
   ```bash
   python sender.py
   ```
   Type `q` and press `Enter` to close the connection.

## Verification Scenarios

* **Per-Message Randomness:** Sending the identical plaintext twice produces completely different `RN`, `MaskedMessage`, `Nonce`, and `Ciphertext` hex outputs on every transmission.
* **Integrity & Key Verification:** Modifying a single hex character in `aes_key_hex` on either peer causes GCM tag verification to fail and raises `[HATA] AES çözümü başarısız!`.
