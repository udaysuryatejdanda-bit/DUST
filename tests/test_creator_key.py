from cryptography.hazmat.primitives import serialization

from dust_core.creator_key import CreatorKey
from dust_core.creator_metadata import (
    CREATOR_LINKEDIN,
    CREATOR_NAME,
)


def test_creator_key_generation():
    creator_key = CreatorKey.generate()

    identity = creator_key.public_identity()

    assert identity.name == CREATOR_NAME
    assert identity.profile_url == CREATOR_LINKEDIN
    assert identity.public_key


def test_creator_key_sign_and_verify():
    creator_key = CreatorKey.generate()

    installation_id = (
        "12345678-1234-5678-1234-567812345678"
    )

    signature = (
        creator_key.sign_creator_authorization(
            installation_id
        )
    )

    CreatorKey.verify_creator_authorization(
        creator_key.public_key,
        installation_id,
        signature,
    )


def test_creator_key_rejects_tampered_installation():
    creator_key = CreatorKey.generate()

    signature = (
        creator_key.sign_creator_authorization(
            "installation-a"
        )
    )

    try:
        CreatorKey.verify_creator_authorization(
            creator_key.public_key,
            "installation-b",
            signature,
        )
    except ValueError:
        return

    raise AssertionError(
        "Tampered installation ID should fail verification."
    )


def test_creator_private_key_export_and_reload():
    creator_key = CreatorKey.generate()

    exported = creator_key.export_private_key(
        b"test-password"
    )

    loaded = CreatorKey.load_private_key(
        exported,
        b"test-password",
    )

    payload = b"DUST creator key test"

    original_signature = creator_key.sign(
        payload
    )

    loaded.public_key.verify(
        __import__(
            "base64"
        ).b64decode(original_signature),
        payload,
    )


def test_creator_private_key_is_pem():
    creator_key = CreatorKey.generate()

    exported = creator_key.export_private_key(
        b"test-password"
    )

    assert exported.startswith(
        b"-----BEGIN ENCRYPTED PRIVATE KEY-----"
    )

    key = serialization.load_pem_private_key(
        exported,
        password=b"test-password",
    )

    assert key is not None