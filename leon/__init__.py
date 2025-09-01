import logging
from functools import cache
from pathlib import Path
from typing import Sequence

import pyalpm

from leon.types import AlpmPkg, Soname, is_version_string, split_version_string
from leon.utils import prompt

DEFAULT_WORKDIR = Path.home() / ".local" / "share" / "leon"


logging.basicConfig(format="[%(levelname)s] [%(name)s] %(message)s")
logger = logging.getLogger(__package__)
logger.setLevel(logging.DEBUG)


class Leon:
    """Manages an instance of a Leon environment"""

    _workdir: Path
    _user_root: Path
    _alpm_db: Path
    _alpm_cache: Path

    def __init__(self, workdir: str, repos: Sequence[tuple[str, list[str]]]) -> None:
        self._workdir = Path(workdir).absolute()
        self._user_root = self._workdir / "leon-root"
        self._alpm_db = self._workdir / "alpm" / "db"
        self._alpm_cache = Path.home() / ".cache" / "leon"
        self._alpm_cache.mkdir(parents=True, exist_ok=True)

        if not self._workdir.exists():
            if not prompt("Setup Leon?", "y"):
                raise KeyboardInterrupt()
            self.setup_workdir()

        self._alpm_handle = pyalpm.Handle(str(self._user_root), str(self._alpm_db))
        self._alpm_handle.add_cachedir(str(self._alpm_cache))

        self._dbs: dict[str, pyalpm.DB] = {}
        for repo, servers in repos:
            db = self._alpm_handle.register_syncdb(repo, pyalpm.SIG_DATABASE_OPTIONAL)
            db.servers = servers
            logger.info(f"Updating '{repo}' repository...")
            db.update(False)
            self._dbs[repo] = db

    def setup_workdir(self):
        self._workdir.mkdir(parents=True, exist_ok=True)
        self._user_root.mkdir(parents=True, exist_ok=True)
        self._alpm_db.mkdir(parents=True, exist_ok=True)

    def find_pkg(self, name: str) -> AlpmPkg | None:
        for repo, db in self._dbs.items():
            logger.debug(f"Trying '{repo}' for '{name}'...")

            if (pkg := db.get_pkg(name)) is not None:
                logger.debug(f"Found '{name}' in '{repo}'")
                return AlpmPkg(pkg)

        logger.warning(
            f"Could not find exact match for '{name}'. Trying providers for '{name}'..."
        )

        for repo, db in self._dbs.items():
            if (pkg := pyalpm.find_satisfier(db.pkgcache, name)) is not None:
                logger.debug(f"Found '{name}' provider '{pkg.name}' in '{repo}'")
                return AlpmPkg(pkg)

            # return AlpmPkg(pkg)

    def get_deps(self, pkg: AlpmPkg) -> set[AlpmPkg]:
        out: set[AlpmPkg] = set()

        def inner(_pkg, pkgs: set[AlpmPkg]):
            for dep in _pkg.depends:

                if any(dep == p for p in pkgs):
                    logger.debug(f"Skipping '{dep}', already found!")
                    continue

                if Soname.is_soname(dep):
                    logger.debug(f"Skipping SONAME '{dep}'")
                    continue

                if is_version_string(dep):
                    name, op, ver = split_version_string(dep)
                    logger.debug(f"Versioned dependency: '{name}' - needs {op}{ver}")
                    p = self.find_pkg(name)
                    if p is not None:
                        logger.debug(f"Needed {name}{op}{ver}: got {p.name}{p.version}")
                    else:
                        raise RuntimeError(
                            f"Could not find '{name}' dependency from '{_pkg.name}'"
                        )
                else:
                    p = self.find_pkg(dep)

                if p is None:
                    raise RuntimeError(
                        f"Could not find '{dep}' dependency from '{_pkg.name}'"
                    )
                pkgs.add(p)
                inner(p, pkgs)

        inner(pkg, out)
        return out

    @cache
    def get_already_installed(self) -> set[AlpmPkg]:
        return {AlpmPkg(pkg) for pkg in self._alpm_handle.get_localdb().pkgcache}


# logger.debug(f"Trying '{repo}' for '{name}'...")
# pkgs = pyalpm.find
# if not pkgs:
#     continue
# elif len(pkgs) == 1:
#     pkg = pkgs[0]
# else:
#     print("Found ")
#     print([f"({i}) {pkg.name}\n" for i, pkg in enumerate(pkgs)])
#     choice = input(f"Choose provider for '{name}': ")
#     pkg = pkgs[0 if choice == "" else int(choice)]
