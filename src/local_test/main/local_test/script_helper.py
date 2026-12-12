import sys
from typing import List

from protoprimer.primer_kernel import _ConfConstGeneral

# TODO: TODO_50_98_96_87.support_windows.md: "Entry script: `chmod +x` and the shebang line are POSIX-only concepts":


def script_args(cli_args: List[str]) -> List[str]:
    """
    Run a script (the first arg) via `python` on Windows (there is no shebang support), as it is on POSIX otherwise.
    """
    return [sys.executable, *cli_args] if _ConfConstGeneral.is_os_windows else cli_args


def venv_pip_name() -> str:
    return "pip" + _ConfConstGeneral.name_windows_executable_ext if _ConfConstGeneral.is_os_windows else "pip"
