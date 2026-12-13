import os

from protoprimer.primer_kernel import (
    _ConfConstEnv,
    _ConfConstGeneral,
)

# FT_06_21_47_71.windows_support.md:
# Expected `venv` paths are built from the same constants as the production code.


def compose_venv_python_abs_path(venv_dir_abs_path: str) -> str:
    return os.path.join(venv_dir_abs_path, _ConfConstGeneral.file_rel_path_venv_python)


def compose_uv_exec_abs_path(cache_dir_abs_path: str) -> str:
    return os.path.join(
        cache_dir_abs_path,
        _ConfConstEnv.default_dir_rel_path_venv,
        "uv.venv",
        _ConfConstGeneral.file_rel_path_venv_uv,
    )
