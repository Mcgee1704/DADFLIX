from unittest import TestCase
from access import (Household, Session, Title, can_view, can_edit,
                     set_access, transfer_role, is_admin)

everyone = frozenset(('admin', 'adult', 'child'))
h = Household('admin', everyone - {'child'}, frozenset(('child',)), {'tv': everyone, 'pc': everyone})
dad = Session('admin', 'tv', True)
adult = Session('adult', 'tv')
child = Session('child', 'tv')


class Permissions(TestCase):
    def test_standard(self):
        self.assertTrue(can_view(h, adult, Title()))
        self.assertFalse(can_view(h, child, Title()))
        self.assertFalse(can_view(h, dad, Title(ready=False)))

    def test_access_boundaries(self):
        t = Title(private=True)
        self.assertTrue(can_view(h, dad, t))
        self.assertFalse(can_view(h, adult, t))
        self.assertFalse(can_view(h, Session('admin', 'tv'), t))
        self.assertFalse(can_view(h, Session('admin', 'remote', True), t))
        self.assertFalse(can_view(h, Session('guest', 'pc'), Title()))

    def test_kids_and_devices(self):
        t = set_access(h, dad, Title(), private=True, adults=frozenset(),
                     children=frozenset({'child'}), devices=frozenset({'tv'}))
        self.assertTrue(can_view(h, child, t))
        self.assertFalse(can_view(h, Session('child', 'pc'), t))
        self.assertFalse(can_view(h, adult, t))

    def test_role_transfer(self):
        successor = transfer_role(h, dad, 'adult')
        self.assertFalse(is_admin(successor, dad))
        self.assertFalse(is_admin(successor, adult))
        self.assertTrue(is_admin(successor, Session('adult', 'tv', True)))
        with self.assertRaises(PermissionError):
            transfer_role(h, dad, 'child')
        with self.assertRaises(PermissionError):
            transfer_role(h, adult, 'adult')

    def test_only_own_sources(self):
        self.assertTrue(can_edit(h, adult, 'adult'))
        self.assertFalse(can_edit(h, dad, 'adult'))
        self.assertFalse(can_edit(h, child, 'child'))

    def test_only_admin_can_grant_access(self):
        with self.assertRaises(PermissionError):
            set_access(h, adult, Title(), private=False, adults=frozenset(),
                     children=frozenset(), devices=None)
