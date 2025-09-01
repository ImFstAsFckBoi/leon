import logging
import re
from dataclasses import dataclass
from typing import Any

from pyalpm import Package

_soname_pat = re.compile(r"([-@._+a-zA-Z0-9]+)\.so=(\d+)-(\d+)")
_ver_spec_pat = re.compile(r"([-@._+a-zA-Z0-9]+)(=|[<>]=|[<>])(\S+)")


@dataclass
class Soname:
    name: str
    version: str
    arch: str

    @staticmethod
    def is_soname(pkg: str) -> bool:
        return re.fullmatch(_soname_pat, pkg) is not None

    @staticmethod
    def parse(pkg: str) -> "Soname":
        m = re.fullmatch(_soname_pat, pkg)
        if m is None:
            raise ValueError(f"'{pkg}' is not an soname")

        g = m.groups()
        if len(g) != 3:
            raise ValueError(f"'{pkg}' could not be parsed correctly")

        return Soname(*g)


class AlpmPkg:
    """`pyalpm.Package` wrapper with comparison and hashing support"""

    pkg: Package

    def __init__(self, pkg: Package) -> None:
        self.pkg = pkg

    def __eq__(self, other: object) -> bool:
        if isinstance(other, (AlpmPkg, Package)):
            return self.pkg.sha256sum == self.pkg.sha256sum
        elif isinstance(other, str):
            return self.pkg.name == other
        else:
            return False

    def __hash__(self) -> int:
        return hash(str(self))

    def __getattr__(self, name: str) -> Any:
        attr = self.__dict__.get(name, None)
        if attr:
            return attr

        return getattr(self.pkg, name)

    def __repr__(self) -> str:
        return f"AlpmPkg({self})"

    def __str__(self) -> str:
        return f"{self.pkg.name}-{self.pkg.version}"


def is_version_string(string: str) -> bool:
    return re.fullmatch(_ver_spec_pat, string) is not None


_comp_func_map = {
    ">=": "__ge__",
    "<=": "__le__",
    ">": "__gt__",
    "<": "__lt__",
    "=": "__eq__",
}


def get_comp_func(op: str) -> str:
    """Maps comparsion operator to dunder method name::

    get_comp_func(">=") -> '__ge__'
    """
    return _comp_func_map[op]


def split_version_string(string: str) -> tuple[str, str, str]:
    m = re.fullmatch(_ver_spec_pat, string)
    if m is None:
        raise ValueError(f"'{string}' is not a version string")

    g = m.groups()
    if len(g) != 3:
        raise ValueError(f"'{string}' could not be parsed correctly")

    return g
