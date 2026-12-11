"""RSA helpers for the request signature used by the Zendure app (stdlib only).

The public key is not stored in this repository. It is read from a local file
(see README) that contains the base64-encoded X.509 SubjectPublicKeyInfo.
"""

from __future__ import annotations

import base64
import random
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class RsaPublicKey:
    n: int
    e: int

    @property
    def size(self) -> int:
        return (self.n.bit_length() + 7) // 8


def _read_tlv(buf: bytes, pos: int) -> tuple[int, int, int]:
    """Return (tag, value_start, value_end) of the DER element at pos."""
    if pos + 2 > len(buf):
        raise ValueError("truncated DER")
    tag = buf[pos]
    length = buf[pos + 1]
    start = pos + 2
    if length & 0x80:
        count = length & 0x7F
        if start + count > len(buf):
            raise ValueError("truncated DER")
        length = int.from_bytes(buf[start : start + count], "big")
        start += count
    if start + length > len(buf):
        raise ValueError("truncated DER")
    return tag, start, start + length


def parse_spki_base64(text: str) -> RsaPublicKey:
    """Parse a base64 X.509 SubjectPublicKeyInfo for RSA."""
    der = base64.b64decode(re.sub(r"\s+", "", text))
    tag, outer_start, _ = _read_tlv(der, 0)
    if tag != 0x30:
        raise ValueError("not a DER SEQUENCE")
    tag, _, alg_end = _read_tlv(der, outer_start)  # AlgorithmIdentifier
    if tag != 0x30:
        raise ValueError("missing AlgorithmIdentifier")
    tag, bit_start, bit_end = _read_tlv(der, alg_end)  # BIT STRING
    if tag != 0x03:
        raise ValueError("missing BIT STRING")
    inner = der[bit_start + 1 : bit_end]  # skip unused-bits byte
    tag, seq_start, _ = _read_tlv(inner, 0)  # RSAPublicKey
    if tag != 0x30:
        raise ValueError("missing RSAPublicKey")
    tag, n_start, n_end = _read_tlv(inner, seq_start)
    if tag != 0x02:
        raise ValueError("missing modulus")
    tag, e_start, e_end = _read_tlv(inner, n_end)
    if tag != 0x02:
        raise ValueError("missing exponent")
    key = RsaPublicKey(
        n=int.from_bytes(inner[n_start:n_end], "big"),
        e=int.from_bytes(inner[e_start:e_end], "big"),
    )
    if key.n.bit_length() < 512 or key.e < 3 or key.e % 2 == 0:
        raise ValueError("unexpected RSA key parameters")
    return key


def pkcs1_encrypt(key: RsaPublicKey, message: bytes, rng: random.Random | None = None) -> bytes:
    """RSAES-PKCS1-v1_5 encryption with a public key (padding type 2)."""
    k = key.size
    if len(message) > k - 11:
        raise ValueError("message too long for key")
    rnd = rng or random.SystemRandom()
    ps = bytes(rnd.randint(1, 255) for _ in range(k - len(message) - 3))
    em = b"\x00\x02" + ps + b"\x00" + message
    return pow(int.from_bytes(em, "big"), key.e, key.n).to_bytes(k, "big")


def pkcs1_public_decrypt(key: RsaPublicKey, ciphertext: bytes) -> bytes:
    """Undo a padding-type-1 block with the public key (as used for the MQTT password)."""
    k = key.size
    em = pow(int.from_bytes(ciphertext, "big"), key.e, key.n).to_bytes(k, "big")
    if em[0] != 0x00 or em[1] != 0x01:
        raise ValueError("unexpected padding")
    separator = em.index(b"\x00", 2)
    return em[separator + 1 :]


def signature_header(
    key: RsaPublicKey, app_version: str, path: str, timestamp: int, rng: random.Random | None = None
) -> str:
    """Build the `sign` header value: RSA over "<version>./<path>/<timestamp>", base64 without line breaks."""
    plain = f"{app_version}./{path}/{timestamp}".encode()
    return base64.b64encode(pkcs1_encrypt(key, plain, rng)).decode("ascii")
