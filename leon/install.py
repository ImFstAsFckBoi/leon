from leon import Leon, logger
from leon.utils import prompt


def install(self: Leon, *packages: str):
    """Leon CLI Install method"""
    pkgs = set()

    for pkg_name in packages:
        pkg = self.find_pkg(pkg_name)
        assert pkg
        if pkg.has_scriptlet:
            print("SCRIPTLET!")
            exit(1)
        pkgs.add(pkg)
        pkgs.update(self.get_deps(pkg))

    local = self.get_already_installed()
    needed = pkgs.difference(local)

    if not needed:
        print("Nothing to install.")
        exit(1)

    print("To install:\n  ", end="")
    for pkg in pkgs.difference(local):
        print(f"{pkg}", end=", ")
    print()

    if not prompt("Proceed with installation?", "y"):
        exit(1)

    logger.info("Initializing transaction...")
    trans = self._alpm_handle.init_transaction(needed=True, nodeps=False)

    try:
        for pkg in needed:
            trans.add_pkg(pkg.pkg)

        logger.info("Preparing transaction...")
        trans.prepare()

        if not prompt("Commit transaction?", "y"):
            exit(1)

        logger.info("Commiting...")
        trans.commit()
        logger.info("Done!")
    except Exception as e:
        logger.error("Exception occurred during transaction!", exc_info=e)
    finally:
        trans.release()
