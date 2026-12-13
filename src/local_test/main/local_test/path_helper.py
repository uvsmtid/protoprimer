import os

# FT_06_21_47_71.windows_support.md:
# A POSIX-style literal is not an absolute path on Windows.


def abs_path(posix_abs_path: str) -> str:
    """
    Convert a POSIX-style absolute path literal (e.g. `/ref_root/dst`) into an absolute path of the running platform.

    It is the identity on POSIX (for a normalized path).
    """
    return os.path.abspath(posix_abs_path)
