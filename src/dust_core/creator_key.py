from __future__ import annotations

import base64
import json
from dataclasses import dataclass

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

from .creator_metadata import (
    CREATOR_LINKEDIN,
    CREATOR_NAME,
)


@dataclass(frozen=True)
class CreatorPublicIdentity:
    """Public cryptographic identity of the DUST creator."""

    name: str
    profile_url: str
    public_key: str


class CreatorKey:
    """Manage the DUST creator Ed25519 signing key."""

    ALGORITHM = "Ed25519"
    SCHEMA_VERSION = 1

    def __init__(
        self,
        private_key: Ed25519PrivateKey,
    ) -> None:
        self._private_key = private_key

    @classmethod
    def generate(cls) -> "CreatorKey":
        """Generate a new creator signing key."""
        return cls(
            Ed25519PrivateKey.generate()
        )

    @property
    def public_key(self) -> Ed25519PublicKey:
        """Return the corresponding public key."""
        return self._private_key.public_key()

    def public_identity(self) -> CreatorPublicIdentity:
        """Return the canonical creator identity plus public key."""
        public_bytes = self.public_key.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )

        return CreatorPublicIdentity(
            name=CREATOR_NAME,
            profile_url=CREATOR_LINKEDIN,
            public_key=base64.b64encode(
                public_bytes
            ).decode("ascii"),
        )

    def sign(
        self,
        payload: bytes,
    ) -> str:
        """Sign bytes and return a base64-encoded signature."""
        signature = self._private_key.sign(payload)

        return base64.b64encode(
            signature
        ).decode("ascii")

    def sign_creator_authorization(
        self,
        installation_id: str,
    ) -> str:
        """Sign canonical creator authorization data."""
        payload = self._authorization_payload(
            installation_id
        )

        return self.sign(payload)

    def export_private_key(
        self,
        password: bytes,
    ) -> bytes:
        """Export the private key as encrypted PKCS#8."""
        if not password:
            raise ValueError(
                "Creator key password cannot be empty."
            )

        return self._private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=(
                serialization.BestAvailableEncryption(
                    password
                )
            ),
        )

    @classmethod
    def load_private_key(
        cls,
        pem_data: bytes,
        password: bytes,
    ) -> "CreatorKey":
        """Load an encrypted PKCS#8 creator private key."""
        if not pem_data:
            raise ValueError(
                "Creator private key data cannot be empty."
            )

        if not password:
            raise ValueError(
                "Creator key password cannot be empty."
            )

        key = serialization.load_pem_private_key(
            pem_data,
            password=password,
        )

        if not isinstance(
            key,
            Ed25519PrivateKey,
        ):
            raise ValueError(
                "The supplied key is not an Ed25519 private key."
            )

        return cls(key)

    @classmethod
    def verify_creator_authorization(
        cls,
        public_key: Ed25519PublicKey,
        installation_id: str,
        signature: str,
    ) -> None:
        """Verify a creator authorization signature."""
        payload = cls._authorization_payload(
            installation_id
        )

        try:
            signature_bytes = base64.b64decode(
                signature,
                validate=True,
            )
        except ValueError as exc:
            raise ValueError(
                "Invalid creator signature encoding."
            ) from exc

        try:
            public_key.verify(
                signature_bytes,
                payload,
            )
        except Exception as exc:
            raise ValueError(
                "Creator authorization signature is invalid."
            ) from exc

    @staticmethod
    def _authorization_payload(
        installation_id: str,
    ) -> bytes:
        """Return canonical bytes for creator authorization."""
        payload = {
            "schema_version": CreatorKey.SCHEMA_VERSION,
            "algorithm": CreatorKey.ALGORITHM,
            "creator_name": CREATOR_NAME,
            "creator_profile_url": CREATOR_LINKEDIN,
            "installation_id": installation_id,
        }

        return json.dumps(
            payload,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")