import base64
import random
from tests import _client  # noqa: F401  (loads the library)
import unittest

from zendure_client.crypto import (RsaPublicKey, parse_spki_base64, pkcs1_encrypt,
                               pkcs1_public_decrypt, signature_header)

# Test-only RSA key built from two Mersenne primes (2^521-1, 2^607-1). Not a secret.
P = 2**521 - 1
Q = 2**607 - 1
N = P * Q
E = 65537
PHI = (P - 1) * (Q - 1)
D = pow(E, -1, PHI)
PUB = RsaPublicKey(n=N, e=E)


def _tlv(tag: int, body: bytes) -> bytes:
    return bytes([tag]) + _len(len(body)) + body


def _len(n: int) -> bytes:
    if n < 128:
        return bytes([n])
    raw = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(raw)]) + raw


def _int(value: int) -> bytes:
    raw = value.to_bytes((value.bit_length() + 8) // 8, "big")
    return _tlv(0x02, raw)


def build_spki_base64(n: int, e: int) -> str:
    rsa_public_key = _tlv(0x30, _int(n) + _int(e))
    alg = _tlv(0x30, bytes.fromhex("06092a864886f70d0101010500"))
    bit_string = _tlv(0x03, b"\x00" + rsa_public_key)
    return base64.b64encode(_tlv(0x30, alg + bit_string)).decode("ascii")


class CryptoTest(unittest.TestCase):
    def test_spki_roundtrip(self):
        parsed = parse_spki_base64(build_spki_base64(N, E))
        self.assertEqual(parsed, PUB)

    def test_encrypt_then_private_decrypt(self):
        message = b"7.2.0./device/solarFlow/detail/1765350000"[:PUB.size - 11]
        cipher = pkcs1_encrypt(PUB, message, random.Random(1))
        em = pow(int.from_bytes(cipher, "big"), D, N).to_bytes(PUB.size, "big")
        self.assertEqual(em[:2], b"\x00\x02")
        self.assertEqual(em[em.index(b"\x00", 2) + 1:], message)

    def test_public_decrypt_of_type1_block(self):
        message = b"secret-ish"
        k = PUB.size
        em = b"\x00\x01" + b"\xff" * (k - len(message) - 3) + b"\x00" + message
        cipher = pow(int.from_bytes(em, "big"), D, N).to_bytes(k, "big")
        self.assertEqual(pkcs1_public_decrypt(PUB, cipher), message)

    def test_signature_header_is_base64_without_breaks(self):
        header = signature_header(PUB, "7.2.0", "auth/app/token", 1765350000, random.Random(2))
        self.assertNotIn("\n", header)
        self.assertEqual(len(base64.b64decode(header)), PUB.size)

    def test_message_too_long_is_rejected(self):
        with self.assertRaises(ValueError):
            pkcs1_encrypt(PUB, b"x" * PUB.size)


if __name__ == "__main__":
    unittest.main()

