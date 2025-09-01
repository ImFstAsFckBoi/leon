import ctypes

from leon import Leon
from leon.info import info

core = ("core", ["https://ftp.lysator.liu.se/pub/archlinux/core/os/x86_64"])
extra = ("extra", ["https://ftp.lysator.liu.se/pub/archlinux/extra/os/x86_64"])


leon = Leon("./", (core, extra))


class PyObject_HEAD(ctypes.Structure):
    _fields_ = [
        ("ob_refcnt", ctypes.c_ssize_t),
        ("ob_type", ctypes.c_void_p),
    ]


class C_PyAlpmlHandle(ctypes.Structure):
    _fields_ = [
        ("ob_base", PyObject_HEAD),
        ("c_data", ctypes.c_void_p),
    ]


handle = ctypes.cast(id(leon._alpm_handle), ctypes.POINTER(C_PyAlpmlHandle)).contents


print(handle.c_data)
