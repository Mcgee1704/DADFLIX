"""PIN checks for the standalone policy example. Store records on the server only."""
from dataclasses import dataclass, field, replace
import hashlib
import hmac
import re
import secrets


def _derive(pin: str, salt: bytes) -> bytes:
    if not isinstance(pin, str) or not re.fullmatch(r"[0-9]{6,12}", pin):
        raise ValueError("A PIN needs 6 to 12 digits")
    return hashlib.scrypt(pin.encode("ascii"), salt=salt, n=65536, r=8, p=1,
                          maxmem=100 * 1024**2, dklen=32)


@dataclass(frozen=True)
class PinRecord:
    profile: str
    salt: bytes = field(repr=False)
    digest: bytes = field(repr=False)

    @classmethod
    def enroll(cls, profile: str, pin: str):
        """The caller must authorize enrollment before creating a record."""
        salt = secrets.token_bytes(16)
        return cls(profile, salt, _derive(pin, salt))

    def unlock(self, household, session, pin: str):
        """The caller supplies a server-side session and rate limits attempts."""
        if (self.profile != household.dad or session.profile != self.profile
                or self.profile not in household.devices.get(session.device, ())):
            raise PermissionError("PIN unlock denied")
        if not hmac.compare_digest(self.digest, _derive(pin, self.salt)):
            raise PermissionError("PIN unlock denied")
        return replace(session, unlocked=True)
