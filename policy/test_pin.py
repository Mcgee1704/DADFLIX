import secrets
from unittest import TestCase
from access import Household, Session, Title, can_view, is_admin
from pin import PinRecord


class PinChecks(TestCase):
    def setUp(self):
        self.house = Household("manager", frozenset({"manager"}), frozenset({"child"}),
                               {"paired": frozenset({"manager", "child"})})
        self.session = Session("manager", "paired")
        self.code = "".join(secrets.choice("0123456789") for _ in range(8))

    def test_locked_until_verified(self):
        record = PinRecord.enroll(self.session.profile, self.code)
        self.assertFalse(can_view(self.house, self.session, Title(private=True)))
        with self.assertRaises(PermissionError):
            record.unlock(self.house, self.session, self.code + "0")
        verified = record.unlock(self.house, self.session, self.code)
        self.assertTrue(is_admin(self.house, verified))
        self.assertFalse(is_admin(self.house, self.session))

    def test_no_default_or_cross_device_unlock(self):
        for invalid in ("", "short", "123", "0" * 13, None):
            with self.assertRaises(ValueError):
                PinRecord.enroll("manager", invalid)
        record = PinRecord.enroll("manager", self.code)
        self.assertNotEqual(record.digest, PinRecord.enroll("manager", self.code).digest)
        for session in (Session("manager", "unpaired"), Session("child", "paired")):
            with self.assertRaises(PermissionError):
                record.unlock(self.house, session, self.code)
