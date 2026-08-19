from dataclasses import dataclass

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


@dataclass(frozen=True)
class CreatorRecord:
    """Public creator metadata that can be cryptographically verified."""

    name: str
    profile_url: str
    signature: bytes

    def payload(self) -> bytes:
        """Return the canonical bytes that were signed."""
        return f"{self.name}\n{self.profile_url}".encode("utf-8")


def verify_creator_record(
    record: CreatorRecord,
    public_key: Ed25519PublicKey,
) -> bool:
    """Verify that creator metadata was signed by the trusted key."""
    try:
        public_key.verify(
            record.signature,
            record.payload(),
        )
    except InvalidSignature:
        return False

    return True
