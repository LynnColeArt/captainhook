"""Callback matching shared by the action and filter registries."""

from types import BuiltinMethodType, MethodType
from typing import Callable


def same_callback(registered: Callable, candidate: Callable) -> bool:
    """Match fresh bound-method lookups without comparing arbitrary user objects."""
    if registered is candidate:
        return True
    if type(registered) is type(candidate) is MethodType:
        return registered.__self__ is candidate.__self__ and registered.__func__ is candidate.__func__
    if type(registered) is type(candidate) is BuiltinMethodType:
        # Built-in methods compare by receiver identity and the underlying C function.
        return registered == candidate
    return False
