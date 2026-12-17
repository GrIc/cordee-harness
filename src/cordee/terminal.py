"""The human's terminal: what it can show, and whether they type in it, so that an agent cannot answer the quiz in
their place."""
import os
import re

FILE_NAME_INFO = 2


def readable(text, place):
    """Markdown for the terminal, which shows a Mermaid diagram as code: place is the file to open to see it."""
    return re.sub(r"^ *```+ *mermaid.*?^ *```+ *$", lambda _: f"Diagram: open {place}", text, flags=re.M | re.S)


def mintty_pipe(name):
    """The name the MSYS2 and Cygwin runtimes give a pty's pipes (fhandler/pipe.cc and fhandler/pty.cc), with the
    "-nat" pipes newer runtimes hand native programs."""
    return re.fullmatch(r"\\(msys|cygwin)-[0-9a-f]{16}-pty\d+-(from|to)-master(-nat)?", name) is not None


def human():
    if os.name != "nt":
        return os.isatty(0)
    import ctypes
    import msvcrt
    from ctypes import wintypes
    # os.isatty is true for NUL, which an agent's tool may give as standard input: only a console counts.
    kernel32 = ctypes.WinDLL("kernel32")
    kernel32.GetConsoleMode.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD))
    kernel32.GetFileInformationByHandleEx.argtypes = (wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD)
    try:
        handle = msvcrt.get_osfhandle(0)
    except OSError:
        return False
    if kernel32.GetConsoleMode(handle, ctypes.byref(wintypes.DWORD())):
        return True
    # Git Bash's mintty, without its pseudo console option, hands native programs a named pipe instead of a console.
    info = ctypes.create_string_buffer(4 + 2 * 1024)
    if not kernel32.GetFileInformationByHandleEx(handle, FILE_NAME_INFO, info, len(info)):
        return False
    size = int.from_bytes(info.raw[:4], "little")
    return mintty_pipe(info.raw[4:4 + size].decode("utf-16-le"))
