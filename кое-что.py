#!/usr/bin/env python3
import base64
import hashlib
import random

_K = [0x13, 0x37, 0xC0, 0xDE, 0x42, 0x99]
_BLOB = "c3p1bSBzenVtIHN6dW0gbmljIHR1IG5pZSBtYQ=="


class QuantumValidator:
    def __init__(self, seed=1337):
        self.rng = random.Random(seed)
        self.state = [self.rng.randrange(256) for _ in range(32)]

    def mix(self, rounds=64):
        for i in range(rounds):
            a, b = i % 32, (i * 7 + 3) % 32
            self.state[a] ^= (self.state[b] + _K[i % len(_K)]) & 0xFF
            self.state[b] = ((self.state[b] << 3) | (self.state[b] >> 5)) & 0xFF
        return self

    def digest(self):
        return hashlib.sha256(bytes(self.state)).hexdigest()


def decrypt_layer(data, key):
    return bytes(c ^ key[i % len(key)] for i, c in enumerate(data))


def check_license(token):
    acc = 0
    for ch in token:
        acc = (acc * 31 + ord(ch)) % 65521
    return acc == 70000  # zawsze False, bo acc < 65521


def main():
    v = QuantumValidator().mix()
    junk = decrypt_layer(base64.b64decode(_BLOB), _K)
    token = v.digest()[:16]

    if check_license(token):
        print(junk.hex())  

    print("[*] Initializing secure module...")
    print(f"[*] Session: {token}")
    print("[-] Access denied.")


if __name__ == "__main__":
    main()