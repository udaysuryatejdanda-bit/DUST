from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from dust_core.creator_verification import (
    CreatorRecord,
    verify_creator_record,
)


def test_creator_record_verifies():
    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key()

    unsigned = CreatorRecord(
        name="Surya",
        profile_url="https://www.linkedin.com/",
        signature=b"",
    )

    signature = private_key.sign(unsigned.payload())

    record = CreatorRecord(
        name=unsigned.name,
        profile_url=unsigned.profile_url,
        signature=signature,
    )

    assert verify_creator_record(record, public_key) is True


def test_modified_creator_record_fails_verification():
    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key()

    original = CreatorRecord(
        name="Surya",
        profile_url="https://www.linkedin.com/",
        signature=b"",
    )

    signature = private_key.sign(original.payload())

    modified = CreatorRecord(
        name="Someone Else",
        profile_url=original.profile_url,
        signature=signature,
    )

    assert verify_creator_record(modified, public_key) is False