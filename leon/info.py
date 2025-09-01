from leon import Leon


def info(self: Leon, package: str):
    pkg = self.find_pkg(package)
    if not pkg:
        print(f"No package '{package}'")
        exit(1)

    print(f"Packge: '{package}'")
    for attr in dir(pkg.pkg):
        v = getattr(pkg.pkg, attr)
        if getattr(v, "__call__", None):
            continue
        print(f"{attr}={v}")
