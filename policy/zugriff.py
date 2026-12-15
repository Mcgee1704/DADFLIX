"""Fachregeln für den späteren Familienserver. Kein Netzwerkzugriff.
Die Identität und der Gerätestatus stammen aus der serverseitigen Sitzung.
Die Demo im Browser hat ausdrücklich keine Sicherheitsfunktion.
"""
from dataclasses import dataclass, field, replace
from typing import FrozenSet, Mapping


@dataclass(frozen=True)
class Haushalt:
    dad: str
    erwachsene: FrozenSet[str]
    kinder: FrozenSet[str]
    geraete: Mapping[str, FrozenSet[str]]  # Geräte-ID -> angemeldete Profile

    def __post_init__(self):
        if self.dad not in self.erwachsene or self.erwachsene & self.kinder:
            raise ValueError("Ungültige Rollenverteilung")


@dataclass(frozen=True)
class Sitzung:
    profil: str
    geraet: str
    entsperrt: bool = False  # DAD-PIN in dieser Sitzung bestätigt


@dataclass(frozen=True)
class Titel:
    privat: bool = False
    erwachsene: FrozenSet[str] = field(default_factory=frozenset)
    kinder: FrozenSet[str] = field(default_factory=frozenset)
    # None bezeichnet alle gekoppelten Geräte, eine leere Menge sperrt alle.
    geraete: FrozenSet[str] | None = None
    fertig: bool = True


def angemeldet(h: Haushalt, s: Sitzung) -> bool:
    return (s.profil in h.erwachsene | h.kinder
            and s.profil in h.geraete.get(s.geraet, ())
            and (s.profil != h.dad or s.entsperrt))


def verwaltet(h: Haushalt, s: Sitzung) -> bool:
    return angemeldet(h, s) and s.profil == h.dad and s.entsperrt


def darf_sehen(h: Haushalt, s: Sitzung, t: Titel) -> bool:
    if not angemeldet(h, s) or not t.fertig:
        return False
    if verwaltet(h, s):
        return True
    if t.geraete is not None and s.geraet not in t.geraete:
        return False
    if s.profil in h.kinder:
        return s.profil in t.kinder
    return not t.privat or s.profil in t.erwachsene


def darf_schneiden(h: Haushalt, s: Sitzung, eigentuemer: str) -> bool:
    # Die DAD-Rolle gibt keinen Zugriff auf fremde Schnittquellen.
    return (angemeldet(h, s) and s.profil in h.erwachsene
            and s.profil == eigentuemer)


def rolle_uebergeben(h: Haushalt, s: Sitzung, neu: str) -> Haushalt:
    if not verwaltet(h, s) or neu not in h.erwachsene or neu == h.dad:
        raise PermissionError("Übergabe nicht erlaubt")
    # Persistenzschicht muss alte Sitzungen im selben Vorgang widerrufen.
    return replace(h, dad=neu)


def freigabe(h: Haushalt, s: Sitzung, titel: Titel, *, privat: bool,
             erwachsene: FrozenSet[str], kinder: FrozenSet[str],
             geraete: FrozenSet[str] | None) -> Titel:
    if not verwaltet(h, s) or not titel.fertig:
        raise PermissionError("Freigabe nicht erlaubt")
    if (not erwachsene <= h.erwachsene or not kinder <= h.kinder
            or (geraete is not None and not geraete <= h.geraete.keys())):
        raise ValueError("Unbekannte Profile oder Geräte")
    return replace(titel, privat=privat, erwachsene=frozenset(erwachsene),
                   kinder=frozenset(kinder),
                   geraete=None if geraete is None else frozenset(geraete))
