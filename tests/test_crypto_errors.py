import base64
import random

import pytest
from tests import _client  # noqa: F401  (loads the library)
from tests.test_crypto import D, E, N, PUB, _int, _tlv, build_spki_base64
from zendure_client.crypto import (
    RsaPublicKey,
    parse_spki_base64,
    pkcs1_encrypt,
    pkcs1_public_decrypt,
)

ALGORITHM = _tlv(0x30, bytes.fromhex("06092a864886f70d0101010500"))


def _spki_with(rsa: bytes) -> str:
    """SubjectPublicKeyInfo whose BIT STRING holds the given RSAPublicKey bytes."""
    bit_string = _tlv(0x03, b"\x00" + rsa)
    return base64.b64encode(_tlv(0x30, ALGORITHM + bit_string)).decode("ascii")


def _private_block(em: bytes) -> bytes:
    """Encrypt an encoded block with the private key, as the cloud does for the broker password."""
    return pow(int.from_bytes(em, "big"), D, N).to_bytes(PUB.size, "big")


@pytest.mark.parametrize(
    "text",
    ["", "AA==", "not-base64!!", "MA==", base64.b64encode(b"\x30\x80").decode()],
    ids=["empty", "single-zero", "non-base64", "sequence-tag-only", "indefinite-length"],
)
def test_unreadable_key_text_raises_one_of_the_handled_errors(text):
    with pytest.raises((ValueError, IndexError)):
        parse_spki_base64(text)


@pytest.mark.parametrize("cut", [1, 3, 10, 40, -1], ids=lambda cut: f"cut-{cut}")
def test_truncated_key_is_rejected(cut):
    valid = base64.b64decode(build_spki_base64(N, E))
    truncated = base64.b64encode(valid[:cut]).decode("ascii")
    with pytest.raises((ValueError, IndexError)):
        parse_spki_base64(truncated)


@pytest.mark.parametrize(
    ("text", "message"),
    [
        (base64.b64encode(b"\x31\x00").decode(), "not a DER SEQUENCE"),
        (base64.b64encode(b"\x30\x02\x31\x00").decode(), "missing AlgorithmIdentifier"),
        (base64.b64encode(b"\x30\x04\x30\x00\x31\x00").decode(), "missing BIT STRING"),
        (
            base64.b64encode(
                _tlv(0x30, ALGORITHM + _tlv(0x03, b"\x00" + _tlv(0x02, b"\x01")))
            ).decode(),
            "missing RSAPublicKey",
        ),
        (_spki_with(_tlv(0x30, _tlv(0x04, b"\x01") + _int(E))), "missing modulus"),
        (_spki_with(_tlv(0x30, _int(N) + _tlv(0x04, b"\x01"))), "missing exponent"),
    ],
    ids=[
        "not-sequence",
        "no-algorithm",
        "no-bit-string",
        "no-rsa-sequence",
        "no-modulus",
        "no-exponent",
    ],
)
def test_wrong_der_structure_is_rejected(text, message):
    with pytest.raises(ValueError, match=message):
        parse_spki_base64(text)


@pytest.mark.parametrize("exponent", [1, 2, 4], ids=["one", "two", "four"])
def test_unusable_public_exponent_is_rejected(exponent):
    with pytest.raises(ValueError, match="unexpected RSA key parameters"):
        parse_spki_base64(build_spki_base64(N, exponent))


def test_modulus_of_511_bits_is_rejected():
    with pytest.raises(ValueError, match="unexpected RSA key parameters"):
        parse_spki_base64(build_spki_base64((1 << 511) - 1, E))


def test_modulus_of_512_bits_is_accepted():
    modulus = (1 << 511) | 1
    assert parse_spki_base64(build_spki_base64(modulus, E)) == RsaPublicKey(n=modulus, e=E)


def test_key_text_with_line_breaks_is_accepted():
    text = build_spki_base64(N, E)
    wrapped = "\n".join(text[i : i + 64] for i in range(0, len(text), 64))
    assert parse_spki_base64(wrapped) == PUB


@pytest.mark.parametrize(
    "em",
    [
        b"\x00\x00" + b"\xff" * 30 + b"\x00" + b"msg",
        b"\x00\x02" + b"\xff" * 30 + b"\x00" + b"msg",
        b"\x01\x01" + b"\xff" * 30 + b"\x00" + b"msg",
        b"\x00\x01" + b"\xff" * (PUB.size - 2),
    ],
    ids=["zero-type", "type-two", "bad-lead-byte", "no-separator"],
)
def test_bad_padding_block_is_rejected(em):
    em = em + b"\x00" * (PUB.size - len(em))
    with pytest.raises(ValueError):
        pkcs1_public_decrypt(PUB, _private_block(em))


def test_all_zero_block_is_rejected():
    with pytest.raises(ValueError, match="unexpected padding"):
        pkcs1_public_decrypt(PUB, bytes(PUB.size))


def test_empty_message_in_type_one_block_is_returned_as_empty_bytes():
    em = b"\x00\x01" + b"\xff" * (PUB.size - 3) + b"\x00"
    assert pkcs1_public_decrypt(PUB, _private_block(em)) == b""


def test_longest_message_that_fits_is_encrypted():
    cipher = pkcs1_encrypt(PUB, b"m" * (PUB.size - 11), random.Random(3))
    assert len(cipher) == PUB.size


def test_message_one_byte_too_long_is_rejected():
    with pytest.raises(ValueError, match="message too long"):
        pkcs1_encrypt(PUB, b"m" * (PUB.size - 10), random.Random(3))
