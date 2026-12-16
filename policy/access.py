"""Standalone authorization rules for a future family server.
A server session supplies identity and device status. The browser demo
does not enforce these rules.
"""
from dataclasses import dataclass, field, replace
from typing import FrozenSet, Mapping


@dataclass(frozen=True)
class Household:
    dad: str
    adults: FrozenSet[str]
    children: FrozenSet[str]
    devices: Mapping[str, FrozenSet[str]]  # Device ID to allowed profiles

    def __post_init__(self):
        if self.dad not in self.adults or self.adults & self.children:
            raise ValueError("Invalid household roles")


@dataclass(frozen=True)
class Session:
    profile: str
    device: str
    unlocked: bool = False  # The user entered the DAD PIN in this session


@dataclass(frozen=True)
class Title:
    private: bool = False
    adults: FrozenSet[str] = field(default_factory=frozenset)
    children: FrozenSet[str] = field(default_factory=frozenset)
    # None allows every paired device. An empty set allows none.
    devices: FrozenSet[str] | None = None
    ready: bool = True
    kids_only: bool = False
    local_only: bool = False


def authenticated(h: Household, s: Session) -> bool:
    return (s.profile in h.adults | h.children
            and s.profile in h.devices.get(s.device, ())
            and (s.profile != h.dad or s.unlocked))


def is_admin(h: Household, s: Session) -> bool:
    return authenticated(h, s) and s.profile == h.dad and s.unlocked


def can_view(h: Household, s: Session, t: Title) -> bool:
    if not authenticated(h, s) or not t.ready:
        return False
    if is_admin(h, s):
        return True
    if t.private:
        return False
    if t.devices is not None and s.device not in t.devices:
        return False
    if s.profile in h.children:
        return s.profile in t.children
    return not t.kids_only and (not t.adults or s.profile in t.adults)


def can_publish(h: Household, s: Session, t: Title, *, sources=()) -> bool:
    # Resolve all source titles on the server, including original episodes for shorts.
    return is_admin(h, s) and all(
        item.ready and not (item.private or item.local_only or item.kids_only)
        for item in (t, *sources)
    )


def can_edit(h: Household, s: Session, owner: str) -> bool:
    # The DAD role does not grant access to another adult’s sources.
    return (authenticated(h, s) and s.profile in h.adults
            and s.profile == owner)


def transfer_role(h: Household, s: Session, successor: str) -> Household:
    if not is_admin(h, s) or successor not in h.adults or successor == h.dad:
        raise PermissionError("Role transfer denied")
    # Revoke prior sessions in the same transaction.
    return replace(h, dad=successor)


def set_access(h: Household, s: Session, title: Title, *, private: bool,
             adults: FrozenSet[str], children: FrozenSet[str],
             devices: FrozenSet[str] | None) -> Title:
    if not is_admin(h, s) or not title.ready:
        raise PermissionError("Access change denied")
    if (not adults <= h.adults or not children <= h.children
            or (devices is not None and not devices <= h.devices.keys())):
        raise ValueError("Unknown profiles or devices")
    return replace(title, private=private,
                   adults=frozenset() if private else frozenset(adults),
                   children=frozenset() if private else frozenset(children),
                   devices=None if devices is None else frozenset(devices))
