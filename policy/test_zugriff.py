from unittest import TestCase
from zugriff import (Haushalt, Sitzung, Titel, darf_sehen, darf_schneiden,
                     freigabe, rolle_uebergeben, verwaltet)

alle = frozenset(('admin', 'adult', 'child'))
h = Haushalt('admin', alle - {'child'}, frozenset(('child',)), {'tv': alle, 'pc': alle})
dad = Sitzung('admin', 'tv', True)
adult = Sitzung('adult', 'tv')
child = Sitzung('child', 'tv')


class Rechte(TestCase):
    def test_standard(self):
        self.assertTrue(darf_sehen(h, adult, Titel()))
        self.assertFalse(darf_sehen(h, child, Titel()))
        self.assertFalse(darf_sehen(h, dad, Titel(fertig=False)))

    def test_private_grenzen(self):
        t = Titel(privat=True)
        self.assertTrue(darf_sehen(h, dad, t))
        self.assertFalse(darf_sehen(h, adult, t))
        self.assertFalse(darf_sehen(h, Sitzung('admin', 'tv'), t))
        self.assertFalse(darf_sehen(h, Sitzung('admin', 'fern', True), t))
        self.assertFalse(darf_sehen(h, Sitzung('gast', 'pc'), Titel()))

    def test_kids_und_geraet(self):
        t = freigabe(h, dad, Titel(), privat=True, erwachsene=frozenset(),
                     kinder=frozenset({'child'}), geraete=frozenset({'tv'}))
        self.assertTrue(darf_sehen(h, child, t))
        self.assertFalse(darf_sehen(h, Sitzung('child', 'pc'), t))
        self.assertFalse(darf_sehen(h, adult, t))

    def test_dad_frei_waehlbar(self):
        neu = rolle_uebergeben(h, dad, 'adult')
        self.assertFalse(verwaltet(neu, dad))
        self.assertFalse(verwaltet(neu, adult))
        self.assertTrue(verwaltet(neu, Sitzung('adult', 'tv', True)))
        with self.assertRaises(PermissionError):
            rolle_uebergeben(h, dad, 'child')
        with self.assertRaises(PermissionError):
            rolle_uebergeben(h, adult, 'adult')

    def test_nur_eigene_quellen(self):
        self.assertTrue(darf_schneiden(h, adult, 'adult'))
        self.assertFalse(darf_schneiden(h, dad, 'adult'))
        self.assertFalse(darf_schneiden(h, child, 'child'))

    def test_freigabe_nur_dad(self):
        with self.assertRaises(PermissionError):
            freigabe(h, adult, Titel(), privat=False, erwachsene=frozenset(),
                     kinder=frozenset(), geraete=None)
