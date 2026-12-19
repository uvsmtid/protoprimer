#!/usr/bin/env python3
################################################################################
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
################################################################################
# This is a (proto) copy of `protoprimer.primer_kernel` updated automatically.
# It is supposed to be versioned
# (to be available in the target client repo on clone),
# but it should not be linted
# (as its content/style is governed by the source repo).
################################################################################
#
# A bootstrap script that starts with a **wild** `python` version
# to invoke code from a configured `venv` using the **required** `python` version.
# Documentation: https://protoprimer.readthedocs.io/
# Source: https://github.com/uvsmtid/protoprimer
# SPDX-License-Identifier: MIT
# Copyright (C) 2025 Alexey Pakseykin
#
# TODO: TODO_91_75_37_57.implement_shebang_update.md / FT_02_89_37_65.shebang_line.md
#       Be able to generate any shebang for `proto_code`.
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# FT_84_11_73_28.supported_python_versions.md: tested for `python` 3.7 min and above.
from __future__ import annotations

import argparse
import contextvars
import datetime
import enum
import importlib
import json
import logging
import os
import pathlib
import shlex
import shutil
import signal
import stat
import subprocess
import sys
import textwrap
import typing
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
# The release process ensures that content in this file matches the version below while tagging the release commit
# (otherwise, if the file comes from a different commit, the version is irrelevant):
__version__ = "0.15.2"

_logger: logging.Logger = logging.getLogger()

_log_stride = contextvars.ContextVar("state_stride")

_ValueType = typing.TypeVar("_ValueType")
_DataValueType = typing.TypeVar("_DataValueType")

# FT_96_50_58_75.context_propagation.md:
# It is only set on `_EntryFunc.func_start_app` as default for `_EntryFunc.func_call_lib`.
# `_EnvContext._forced_proto_kernel_abs_path` overrides it.
_proto_kernel_abs_path: str | None = None


def _run_process(env_ctx: _EnvContext) -> None:
    import atexit

    # See UC_10_80_27_57.extend_DAG.md
    try:
        _ensure_min_python_version()
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        state_everything_executed: bool = env_ctx.eval_state(_TargetState.target_everything_executed.value.name)
        assert state_everything_executed
        atexit.register(lambda: env_ctx.print_exit_line(0))

    except subprocess.CalledProcessError as subproc_error:
        # Convert the list of arguments into a single shell-escaped string:
        if isinstance(subproc_error.cmd, list):
            executable_str = " ".join(shlex.quote(arg) for arg in subproc_error.cmd)
        else:
            executable_str = subproc_error.cmd
        exit_code = subproc_error.returncode
        # NOTE: orig `exit_code` is only part of the message, but `RuntimError` will exit with 1:
        atexit.register(lambda: env_ctx.print_exit_line(1))
        raise RuntimeError(f"command failed with `exit_code` [{exit_code}]:\n{executable_str}") from subproc_error

    except SystemExit as sys_exit:
        if sys_exit.code is None or sys_exit.code == 0:
            atexit.register(lambda: env_ctx.print_exit_line(0))
        else:
            exit_code: int = sys_exit.code if isinstance(sys_exit.code, int) else 1
            atexit.register(lambda: env_ctx.print_exit_line(exit_code))
        # We only catch `SystemExit` to print the status line.
        # The actual exit code is already in-flight with `SystemExit`, propagate it:
        raise
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    except:
        atexit.register(lambda: env_ctx.print_exit_line(1))
        raise


def _ensure_min_python_version():
    """
    Ensure the running Python interpreter is >= (major, minor, patch).
    """

    # FT_84_11_73_28.supported_python_versions.md:
    version_tuple: tuple[int, int, int] = (3, 7, 0)

    if sys.version_info < version_tuple:
        raise AssertionError(f"The version of Python used [{sys.version_info}] is below the min required [{version_tuple}]")


class _StateStride(enum.IntEnum):
    """
    Monotonically increasing "stride"-s (a milestone within the DAG of `_EnvState`-s).
    Several `_EnvState`-s are normally required to transition between each `_StateStride`-s.
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    If the current `python` executable has to be (re-)started during the bootstrap process,
    the `_StateStride` enum item name is communicated via `EnvVar.var_PROTOPRIMER_PY_EXEC`.

    See FT_72_45_12_06.python_executable.md
    """

    # No value for `EnvVar.var_PROTOPRIMER_PY_EXEC` -> `python` executable has not been categorized yet:
    stride_py_unknown = -1

    # To run `proto_code` by `python` outside any `venv` (to identify `proto_kernel` abs path):
    stride_py_arbitrary = 1

    # To run `python` of specific version (to create `venv` using that `python`):
    stride_py_required = 2

    # To use dedicated `venv` (to install packages):
    stride_py_venv = 3

    # To use the latest `protoprimer` package:
    stride_deps_updated = 4
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # To use the latest `proto_code` sources:
    stride_src_updated = 5

    def __str__(self):
        return f"{self.name}[{self.value}]"


class _TermColor(enum.Enum):
    """
    ANSI escape codes for terminal text colors:

    Reference:
    *   https://pkg.go.dev/github.com/whitedevops/colors
    *   https://gist.github.com/vratiu/9780109
    """

    # Direct colors:
    # do not use them directly, use semantic colors instead (below).

    back_dark_red = "\033[41m"
    back_dark_green = "\033[42m"
    back_dark_yellow = "\033[43m"
    back_dark_blue = "\033[44m"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    fore_dark_black = "\033[30m"
    fore_dark_red = "\033[31m"
    fore_dark_green = "\033[32m"
    fore_dark_yellow = "\033[33m"
    fore_dark_cyan = "\033[36m"

    fore_bright_green = "\033[92m"
    fore_bright_yellow = "\033[93m"
    fore_bright_blue = "\033[94m"
    fore_bright_white = "\033[97m"

    fore_bold_dark_red = "\033[1;31m"

    # Semantic colors:

    config_comment = f"{fore_bright_green}"
    config_missing = f"{fore_bright_blue}"
    config_unused = f"{fore_bright_yellow}"

    reset_style = "\033[0m"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

class _TopDir(enum.Enum):
    """
    FT_20_13_95_11.reusable_dir.md
    """

    dir_var = "var"
    dir_tmp = "tmp"
    dir_log = "log"
    dir_run = "run"
    # TODO: TODO_04_67_81_16.refactor_reusable_dirs.md: add support for `net` dir.
    dir_net = "net"
    dir_venv = "venv"
    # TODO: TODO_04_67_81_16.refactor_reusable_dirs.md: use `gen` instead of `cache`.
    dir_cache = "cache"


class _ConfLeap(enum.Enum):
    """
    See FT_89_41_35_82.conf_leap.md
    """
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # surrogate: no associated config file:
    leap_input = "input"

    leap_primer = "primer"

    # TODO: TODO_39_94_67_54.rename_client_env_to_global_local.md:
    # TODO: Rename, use `global` instead:
    #       FT_23_37_64_44.global_vs_local.md
    #       FT_89_41_35_82.conf_leap.md
    leap_client = "client"

    # TODO: TODO_39_94_67_54.rename_client_env_to_global_local.md:
    # TODO: Remove, use `local` instead:
    #       FT_23_37_64_44.global_vs_local.md
    #       FT_89_41_35_82.conf_leap.md
    leap_env = "env"

    # surrogate: no associated config file:
    leap_derived = "derived"

    # TODO: TODO_39_94_67_54.rename_client_env_to_global_local.md:
    # TODO: Consolidate `leap_global` and `leap_local` are not really `_ConfLeap`-s.
    #       Instead, see `leap_client` and `leap_env`.
    leap_global = "global"
    leap_local = "local"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

class _PrimerRuntime(enum.Enum):
    """
    See FT_14_52_73_23.primer_runtime.md
    """

    runtime_proto = "proto"

    runtime_meta = "meta"


class _EntryFunc(enum.Enum):
    """
    Specifies how `proto_kernel` was started (which API was the entry point).

    FT_25_62_13_55.entry_func.md
    """

    # FT_85_17_35_21.boot_env.md
    func_boot_env = "boot_env"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # FT_05_08_64_67.start_app.md
    func_start_app = "start_app"

    # FT_85_17_35_21.call_lib.md:
    # A lib function call (e.g. `get_config`):
    func_call_lib = "call_lib"

    # Direct CLI execution via (e.g.) `./proto_kernel.py` executing `__main__` section:
    func_run_main = "run_main"


class _ExecMode(enum.Enum):
    """
    TODO: FT_77_15_06_50.dynamic_DAG.md:
          Add items, explain and add FT_*.

    FT_31_04_70_72.exec_mode.md
    """

    mode_cli = "cli"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    mode_api = "api"


class _ExecOperation(enum.Enum):
    """
    Various exec operations the script can be run with.

    See FT_11_27_29_83.exec_operation.md
    """

    op_boot = "boot"

    op_start = "start"

    # FT_42_03_79_73.reset_env.md
    # UC_61_12_90_59.upgrade_venv.md
    op_reset = "reset"

    # FT_00_22_19_59.derived_config.md
    # FT_19_44_42_19.effective_config.md
    op_eval = "eval"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # FT_99_89_51_06.venv_shell.md
    op_shell = "shell"

    # TODO: TODO_73_71_31_84.exec_operation_check_or_info.md: maybe merge `info` and `check` use cases?
    #       If we specify which `_StateStride` or which `_EnvState` to check things for, it might be useful.
    # TODO: implement? It must find its application to check things before `venv`.
    op_check = "check"

    # UC_71_59_90_97.generated_entry_script.md
    op_wrap = "wrap"


class _FilesystemObject(enum.Enum):

    fs_object_file = "file"

    fs_object_dir = "dir"

    # FT_92_51_35_07.local_env_pointer.md: a file with the path to the selected env
    fs_object_pointer = "pointer"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

class _PathType(enum.Enum):

    # If both paths are possible (absolute or relative):
    path_any = "any_path"

    # Relative path:
    path_rel = "rel_path"

    # Absolute path:
    path_abs = "abs_path"


class EnvVar(enum.Enum):
    """
    See FT_08_92_69_92.env_var.md
    """

    # FT_87_17_49_36.proto_kernel.md
    var_PROTOPRIMER_PROTO_KERNEL = "PROTOPRIMER_PROTO_KERNEL"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # FT_58_74_37_70.boot_vs_start.md
    # Selects the main function to run, for example, "sup_module.sub_module:some_main".
    var_PROTOPRIMER_MAIN_FUNC = "PROTOPRIMER_MAIN_FUNC"

    var_PROTOPRIMER_STDERR_LOG_LEVEL = "PROTOPRIMER_STDERR_LOG_LEVEL"

    var_PROTOPRIMER_PY_EXEC = "PROTOPRIMER_PY_EXEC"

    var_PROTOPRIMER_CONF_BASENAME = "PROTOPRIMER_CONF_BASENAME"

    var_PROTOPRIMER_START_ID = "PROTOPRIMER_START_ID"

    var_PROTOPRIMER_VENV_DRIVER = "PROTOPRIMER_VENV_DRIVER"

    var_PROTOPRIMER_MOCKED_RESTART = "PROTOPRIMER_MOCKED_RESTART"
    """
    See: FT_39_94_24_00.fat_mock.md
    """

    # FT_41_45_81_49.trace_mode.md
    var_PROTOPRIMER_TRACE_EXECUTION = "PROTOPRIMER_TRACE_EXECUTION"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

class _ConfDst(enum.Enum):
    """
    See FT_23_37_64_44.global_vs_local.md

    TODO: TODO_39_94_67_54.rename_client_env_to_global_local.md:
    TODO: Is this supposed to be called conf src (instead of `conf dst`)?
    """

    dst_shebang = "shebang"

    dst_global = "gconf"

    dst_local = "lconf"


class _ValueName(enum.Enum):

    value_stderr_log_level = "stderr_log_level"

    value_exec_operation = "exec_operation"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    value_final_state = "final_state"

    value_py_exec = "py_exec"

    value_primer_runtime = "primer_runtime"

    value_start_id = "start_id"

    value_project_descriptors = "project_descriptors"

    value_install_specs = "install_specs"

    value_install_group = "install_group"

    value_install_extras = "install_extras"

    value_extra_command_args = "extra_command_args"

    value_venv_driver = "venv_driver"

    value_python = "python"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    value_version = "version"

    value_file_basename = "file_basename"

    value_version_constraints = "version_constraints"


class _PathName(enum.Enum):

    path_proto_kernel = "proto_kernel"

    # TODO: TODO_90_53_85_78.proto_dir_path_name.md:
    # TODO: use another suffix (not `dir`) as `dir` is specified by `_FilesystemObject.fs_object_dir`
    # TODO: TODO_90_53_85_78.proto_dir_path_name.md:
    # TODO: make use of it in naming states (instead of using only `path_proto_kernel`):
    path_proto_dir = "proto_dir"

    # TODO: TODO_56_99_72_68.feature_topic_for_ref_root.md:
    # TODO: Add a `feature_topic` for `ref root` (explaining how everything is relative to it):
    path_ref_root = "ref_root"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # See FT_89_41_35_82.conf_leap.md / primer
    path_primer_conf = f"{_ConfLeap.leap_primer.value}_conf"

    # TODO: TODO_39_94_67_54.rename_client_env_to_global_local.md:
    # TODO: Instead of `path_conf_client`, use `path_global_conf`:
    # See FT_89_41_35_82.conf_leap.md / client
    path_conf_client = f"conf_{_ConfLeap.leap_client.value}"
    path_global_conf = f"{_ConfLeap.leap_global.value}_conf"

    # TODO: TODO_39_94_67_54.rename_client_env_to_global_local.md:
    # TODO: Instead of `path_conf_env`, use `path_local_conf`:
    # See FT_89_41_35_82.conf_leap.md / env
    path_conf_env = f"conf_{_ConfLeap.leap_env.value}"
    path_local_conf = f"{_ConfLeap.leap_local.value}_conf"

    path_default_env = "default_env"

    path_selected_env = f"selected_env"

    # FT_03_31_63_70.environment_selection.md
    path_env_selector = "env_selector"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    path_required_python = "required_python"

    # FT_72_45_12_06.python_executable.md
    path_python_selector = "python_selector"

    path_selected_python = "selected_python"

    path_local_venv = "local_venv"

    path_local_log = "local_log"

    path_local_run = "local_run"

    path_local_tmp = "local_tmp"

    path_local_cache = "local_cache"

    path_build_root = "build_root"


class _ParsedArg(enum.Enum):
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    name_selected_env_dir = f"{_PathName.path_selected_env.value}_{_FilesystemObject.fs_object_dir.value}"

    name_shell_command = "shell_command"

    name_exec_operation = str(_ValueName.value_exec_operation.value)

    # UC_71_59_90_97.generated_entry_script.md
    name_entry_func = "entry_func"
    name_entry_script_path = "entry_script_path"
    name_main_func = "main_func"

    # FT_05_08_64_67.start_app.md
    name_target_args = "target_args"


class _LogLevel(enum.Enum):
    name_quiet = "quiet"
    name_verbose = "verbose"


class _SyntaxArg:
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    arg_h = "-h"
    arg_help = "--help"

    # FT_05_08_64_67.start_app.md
    arg_double_dash = "--"

    arg_c = "-c"
    arg_command = "--command"

    arg_q = "-q"
    arg_quiet = f"--{_LogLevel.name_quiet.value}"
    dest_quiet = f"{_ValueName.value_stderr_log_level.value}_{_LogLevel.name_quiet.value}"

    arg_v = "-v"
    arg_verbose = f"--{_LogLevel.name_verbose.value}"
    dest_verbose = f"{_ValueName.value_stderr_log_level.value}_{_LogLevel.name_verbose.value}"

    arg_e = "-e"
    arg_env = "--env"

    # UC_71_59_90_97.generated_entry_script.md
    arg_s = "-s"
    arg_entry_script_path = f"--{_ParsedArg.name_entry_script_path.value}"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    arg_m = "-m"
    arg_main_func = f"--{_ParsedArg.name_main_func.value}"


class _SelectorFunc(enum.Enum):
    """
    Lists selector functions (called from standalone `python` scripts).
    """

    # FT_72_45_12_06.python_executable.md
    # A function of this signature:
    # def select_python_file_abs_path(required_version: tuple[int, int, int]) -> str | None:
    select_python_file_abs_path = "select_python_file_abs_path"

    # FT_03_31_63_70.environment_selection.md
    # A function of this signature:
    # def select_env_dir_rel_path() -> str | None:
    select_env_dir_rel_path = "select_env_dir_rel_path"


class ConfField(enum.Enum):
    """
    Lists all conf fields from persisted files for every `_ConfLeap.*`.
    """
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    ####################################################################################################################
    # `_ConfLeap.leap_primer`-specific

    # state_ref_root_dir_abs_path_inited:
    field_ref_root_dir_rel_path = f"{_PathName.path_ref_root.value}_{_FilesystemObject.fs_object_dir.value}_{_PathType.path_rel.value}"

    # state_global_conf_dir_abs_path_inited
    field_global_conf_dir_rel_path = f"{_PathName.path_global_conf.value}_{_FilesystemObject.fs_object_dir.value}_{_PathType.path_rel.value}"

    ####################################################################################################################
    # `_ConfLeap.leap_client`-specific

    # FT_92_51_35_07.local_env_pointer.md: pointer file path:
    # state_local_conf_dir_abs_path_inited:
    field_local_conf_pointer_rel_path = f"{_PathName.path_local_conf.value}_{_FilesystemObject.fs_object_pointer.value}_{_PathType.path_rel.value}"

    # FT_92_51_35_07.local_env_pointer.md: default pointer content:
    # state_selected_env_dir_rel_path_inited:
    field_default_env_dir_rel_path = f"{_PathName.path_default_env.value}_{_FilesystemObject.fs_object_dir.value}_{_PathType.path_rel.value}"

    # FT_03_31_63_70.environment_selection.md: automatic selection of the env (unless `--env` is given):
    # state_selected_env_dir_rel_path_inited:
    field_env_selector_file_rel_path = f"{_PathName.path_env_selector.value}_{_FilesystemObject.fs_object_file.value}_{_PathType.path_rel.value}"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    ####################################################################################################################
    # `_ConfLeap.leap_env`-specific

    # None at the moment.

    ####################################################################################################################
    # Common overridable `global` and `local` fields: FT_23_37_64_44.global_vs_local.md

    # state_required_python_version_inited:
    field_required_python_version = f"{_PathName.path_required_python.value}_{_ValueName.value_version.value}"

    # FT_72_45_12_06.python_executable.md
    # state_python_selector_file_abs_path_inited:
    field_python_selector_file_rel_path = f"{_PathName.path_python_selector.value}_{_FilesystemObject.fs_object_file.value}_{_PathType.path_rel.value}"

    # state_local_venv_dir_abs_path_inited:
    field_local_venv_dir_rel_path = f"{_PathName.path_local_venv.value}_{_FilesystemObject.fs_object_dir.value}_{_PathType.path_rel.value}"

    # TODO: TODO_04_67_81_16.refactor_reusable_dirs.md:
    # TODO: combine by parent dir (~ `./var`):
    # state_local_log_dir_abs_path_inited:
    field_local_log_dir_rel_path = f"{_PathName.path_local_log.value}_{_FilesystemObject.fs_object_dir.value}_{_PathType.path_rel.value}"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # TODO: TODO_04_67_81_16.refactor_reusable_dirs.md:
    # TODO: combine by parent dir (~ `./var`):
    # state_local_run_dir_abs_path_inited:
    field_local_run_dir_rel_path = f"{_PathName.path_local_run.value}_{_FilesystemObject.fs_object_dir.value}_{_PathType.path_rel.value}"

    # TODO: TODO_04_67_81_16.refactor_reusable_dirs.md:
    # TODO: combine by parent dir (~ `./var`):
    # state_local_tmp_dir_abs_path_inited:
    field_local_tmp_dir_rel_path = f"{_PathName.path_local_tmp.value}_{_FilesystemObject.fs_object_dir.value}_{_PathType.path_rel.value}"

    # TODO: TODO_04_67_81_16.refactor_reusable_dirs.md:
    # TODO: combine by parent dir (~ `./var`):
    # state_local_cache_dir_abs_path_inited:
    field_local_cache_dir_rel_path = f"{_PathName.path_local_cache.value}_{_FilesystemObject.fs_object_dir.value}_{_PathType.path_rel.value}"

    # state_venv_driver_inited:
    field_venv_driver = f"{_ValueName.value_venv_driver.value}"

    # state_version_constraints_file_basename_inited:
    field_version_constraints_file_basename = f"{_ValueName.value_version_constraints.value}_{_ValueName.value_file_basename.value}"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # parent of `field_build_root_dir_rel_path` & `field_install_extras`:
    # state_project_descriptors_inited:
    field_project_descriptors = f"{_ValueName.value_project_descriptors.value}"

    field_install_specs = f"{_ValueName.value_install_specs.value}"

    ####################################################################################################################

    # child of `field_project_descriptors`:
    field_build_root_dir_rel_path = f"{_PathName.path_build_root.value}_{_FilesystemObject.fs_object_dir.value}_{_PathType.path_rel.value}"

    # child of `field_project_descriptors`:
    field_install_extras = f"{_ValueName.value_install_extras.value}"

    # child of `field_project_descriptors`:
    field_install_group = f"{_ValueName.value_install_group.value}"

    ####################################################################################################################

    # child of `field_install_specs`:
    field_extra_command_args = f"{_ValueName.value_extra_command_args.value}"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

########################################################################################################################


class _VenvDriverBase:

    def get_type(self) -> VenvDriverType:
        raise NotImplementedError()

    def is_mine_venv(
        self,
        local_venv_dir_abs_path: str,
    ) -> bool:
        return self.get_type() == _get_venv_type(local_venv_dir_abs_path)

    def create_venv(
        self,
        local_venv_dir_abs_path: str,
        constraints_file_abs_path: str,
    ) -> None:
        _logger.info(f"creating `venv` [{local_venv_dir_abs_path}]")
        self._create_venv_impl(local_venv_dir_abs_path, constraints_file_abs_path)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _create_venv_impl(
        self,
        local_venv_dir_abs_path: str,
        constraints_file_abs_path: str,
    ) -> None:
        raise NotImplementedError()

    def install_packages(
        self,
        selected_python_file_abs_path: str,
        given_packages: list[str],
    ):
        """
        Install packages (which are not necessarily listed in any of the `pyproject.toml` files).

        This is against UC_78_58_06_54.no_stray_packages.md (in relation to the main `venv`),
        but it is required for separate non-main `venv`-s created for tools (like `uv`).
        """
        sub_proc_args: list[str] = self.get_install_dependencies_cmd(selected_python_file_abs_path)
        sub_proc_args.extend(given_packages)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        _logger.info(f"installing packages: {' '.join(sub_proc_args)}")

        subprocess.check_call(sub_proc_args)

    def install_dependencies(
        self,
        ref_root_dir_abs_path: str,
        venv_python_file_abs_path: str,
        constraints_file_abs_path: str,
        project_descriptors: list[dict],
        extra_command_args: list[str],
    ) -> None:
        """
        Install each project from the `project_descriptors`.

        The assumption is that they use `pyproject.toml`.

        See also:
        *   UC_78_58_06_54.no_stray_packages.md
        *   FT_46_37_27_11.editable_install.md
        """
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        editable_project_install_args = []
        for project_descriptor in project_descriptors:
            project_build_root_dir_rel_path = project_descriptor[ConfField.field_build_root_dir_rel_path.value]
            project_build_root_dir_abs_path = os.path.join(
                ref_root_dir_abs_path,
                project_build_root_dir_rel_path,
            )

            install_extras: list[str]
            if ConfField.field_install_extras.value in project_descriptor:
                install_extras = project_descriptor[ConfField.field_install_extras.value]
            else:
                install_extras = []

            editable_project_install_args.append("--editable")
            if len(install_extras) > 0:
                editable_project_install_args.append(f"{project_build_root_dir_abs_path}[{','.join(install_extras)}]")
            else:
                editable_project_install_args.append(f"{project_build_root_dir_abs_path}")

        sub_proc_args = self.get_install_dependencies_cmd(venv_python_file_abs_path)
        sub_proc_args.extend(
            [
                "--constraint",
                constraints_file_abs_path,
            ]
        )
        sub_proc_args.extend(extra_command_args)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        sub_proc_args.extend(editable_project_install_args)

        _logger.info(f"installing projects: {' '.join(sub_proc_args)}")

        env_vars = os.environ.copy()

        # Adding `venv/bin` is required for `uv` to access `keyring`.
        # See: FT_17_41_51_83.private_artifact_repo.md
        env_vars[_ConfConstInput.ext_env_var_PATH] = f"{os.path.dirname(venv_python_file_abs_path)}{os.pathsep}{env_vars[_ConfConstInput.ext_env_var_PATH]}"

        subprocess.check_call(
            sub_proc_args,
            env=env_vars,
        )

    def get_install_dependencies_cmd(
        self,
        venv_python_file_abs_path: str,
    ) -> list[str]:
        raise NotImplementedError()
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    @staticmethod
    def _list_installed_pkg_names(
        venv_python_file_abs_path: str,
    ) -> list[str]:
        """
        Returns names (without versions) of all packages currently
        installed in the `venv` behind `venv_python_file_abs_path`.

        Used to re-pin with `--constraint` whatever
        a `venv`-seeding mechanism (`ensurepip`, `uv --seed`, ...)
        happens to install (e.g. `pip`/`setuptools`/`wheel`).
        """
        freeze_output = subprocess.check_output(
            [
                venv_python_file_abs_path,
                "-m",
                "pip",
                "list",
                "--format=freeze",
                "--exclude-editable",
            ]
        )
        return [
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
            output_line.split("==")[0]
            for output_line in freeze_output.decode().splitlines()
            if output_line.strip()
        ]

    def pin_versions(
        self,
        venv_python_file_abs_path: str,
        constraints_file_abs_path: str,
    ) -> None:
        _logger.info(f"generating version constraints file [{constraints_file_abs_path}]")
        with open(constraints_file_abs_path, "w", encoding=_ConfConstGeneral.encoding_text, newline=_ConfConstGeneral.text_eol) as f:
            subprocess.check_call(
                self._get_pin_versions_cmd(venv_python_file_abs_path),
                stdout=f,
            )

    def _get_pin_versions_cmd(
        self,
        venv_python_file_abs_path: str,
    ) -> list[str]:
        raise NotImplementedError()
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

class _VenvDriverPip(_VenvDriverBase):

    def __init__(
        self,
        required_python_version: str,
        selected_python_file_abs_path: str,
        state_local_venv_dir_abs_path_inited: str,
        enforce_version_match: bool,
    ):
        self.required_python_version: str = required_python_version
        self.selected_python_file_abs_path: str = selected_python_file_abs_path
        self.state_local_venv_dir_abs_path_inited: str = state_local_venv_dir_abs_path_inited
        self.enforce_version_match: bool = enforce_version_match

    def get_type(self) -> VenvDriverType:
        return VenvDriverType.venv_pip

    def _create_venv_impl(
        self,
        # TODO: TODO_87_26_62_66.clean_up_venv_driver_args.md:
        # TODO: Do we need this arg if we have `state_local_venv_dir_abs_path_inited`?
        local_venv_dir_abs_path: str,
        constraints_file_abs_path: str,
    ) -> None:
        if self.enforce_version_match:
            _assert_python_version_matches(
                self.selected_python_file_abs_path,
                self.required_python_version,
            )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        # Some distros ship `python` without `venv`/`ensurepip` (e.g. Debian/Ubuntu need `python3-venv`):
        venv_module_probe = subprocess.run(
            [
                self.selected_python_file_abs_path,
                "-c",
                "import venv, ensurepip",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        assert venv_module_probe.returncode == 0, f"`python` [{self.selected_python_file_abs_path}] cannot import `venv` and `ensurepip` modules: install the package which provides them (e.g. `python3-venv` on Debian/Ubuntu)."

        subprocess.check_call(
            [
                self.selected_python_file_abs_path,
                "-m",
                _ConfConstEnv.default_dir_rel_path_venv,
                local_venv_dir_abs_path,
            ]
        )
        # Use the python executable within the created `venv`:
        venv_python_executable = os.path.join(
            local_venv_dir_abs_path,
            _ConfConstGeneral.file_rel_path_venv_python,
        )
        pip_upgrade_cmd = [
            venv_python_executable,
            "-m",
            "pip",
            "install",
            "--no-input",
            "--upgrade",
        ] + self._list_installed_pkg_names(venv_python_executable)
        if os.path.exists(constraints_file_abs_path):
            pip_upgrade_cmd.extend(
                [
                    # Respect the committed constraints (if any)
                    # so a fresh `venv` does not silently drift
                    # seeded packages past the pinned version:
                    "--constraint",
                    constraints_file_abs_path,
                ]
            )
        subprocess.check_call(pip_upgrade_cmd)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def get_install_dependencies_cmd(
        self,
        # TODO: TODO_87_26_62_66.clean_up_venv_driver_args.md:
        # TODO: Do we need this arg if we have `state_local_venv_dir_abs_path_inited`?
        venv_python_file_abs_path: str,
    ) -> list[str]:
        return [
            venv_python_file_abs_path,
            "-m",
            "pip",
            "install",
        ]

    def _get_pin_versions_cmd(
        self,
        # TODO: TODO_87_26_62_66.clean_up_venv_driver_args.md:
        # TODO: Do we need this arg if we have `state_local_venv_dir_abs_path_inited`?
        venv_python_file_abs_path: str,
    ) -> list[str]:
        return [
            venv_python_file_abs_path,
            "-m",
            "pip",
            "freeze",
            "--exclude-editable",
            "--all",
        ]
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

class _VenvDriverUv(_VenvDriverBase):

    def __init__(
        self,
        required_python_version: str,
        selected_python_file_abs_path: str,
        state_local_venv_dir_abs_path_inited: str,
        state_local_cache_dir_abs_path_inited: str,
    ):
        self.required_python_version: str = required_python_version
        self.selected_python_file_abs_path: str = selected_python_file_abs_path
        self.state_local_venv_dir_abs_path_inited: str = state_local_venv_dir_abs_path_inited
        self.uv_venv_abs_path: str = os.path.join(
            # TODO: TODO_04_67_81_16.refactor_reusable_dirs.md:
            # TODO: make it relative to "cache/venv" specifically (instead of directly to "cache"):
            state_local_cache_dir_abs_path_inited,
            _ConfConstEnv.default_dir_rel_path_venv,
            # TODO: TODO_20_07_74_69.configure_dirs_at_client_level.md:
            # TODO: take from config (or default constant):
            "uv.venv",
        )
        self.uv_exec_abs_path: str = os.path.join(
            self.uv_venv_abs_path,
            _ConfConstGeneral.file_rel_path_venv_uv,
        )
        self.venv_python_file_abs_path: str = os.path.join(
            self.state_local_venv_dir_abs_path_inited,
            _ConfConstGeneral.file_rel_path_venv_python,
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def get_type(self) -> VenvDriverType:
        return VenvDriverType.venv_uv

    def _ensure_uv_is_available(self):
        if not os.path.exists(self.uv_exec_abs_path):
            # To use `VenvDriverType.venv_uv`, use `VenvDriverType.venv_pip` to install `uv` first:
            pip_driver = _VenvDriverPip(
                required_python_version=self.required_python_version,
                # TODO: TODO_65_18_47_30.uv_bootstrap_venv_python_version.md:
                # TODO: assert python version suitable for `uv` (because this `venv` will be used to install `uv`).
                # NOTE: Create this `venv` (to install `uv`) with whatever `python` runs now:
                selected_python_file_abs_path=self.selected_python_file_abs_path,
                # Instead of `self.state_local_venv_dir_abs_path_inited`,
                # this intermediate driver uses ` self.uv_venv_abs_path`:
                state_local_venv_dir_abs_path_inited=self.uv_venv_abs_path,
                # This scratch `venv` intentionally uses whatever `python` is currently selected
                # (only needs to be new enough for `uv` itself, see TODO above) -
                # it is not supposed to satisfy `required_python_version`:
                enforce_version_match=False,
            )
            # NOTE: This is a throwaway `venv` used only to install `uv` itself -
            #       it is not governed by the project's `version_constraints.txt`:
            pip_driver.create_venv(self.uv_venv_abs_path, "")
            uv_exec_venv_python_abs_path = os.path.join(
                self.uv_venv_abs_path,
                _ConfConstGeneral.file_rel_path_venv_python,
            )
            pip_driver.install_packages(
                uv_exec_venv_python_abs_path,
                [
                    _ConfConstGeneral.name_uv_package,
                ],
            )
        else:
            # Verify `self.uv_exec_abs_path` is functional:
            subprocess.check_call(
                [
                    self.uv_exec_abs_path,
                    "python",
                    "dir",
                ]
            )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        assert os.path.isfile(self.uv_exec_abs_path)

    def _create_venv_impl(
        self,
        # TODO: TODO_87_26_62_66.clean_up_venv_driver_args.md:
        # TODO: Do we need this arg if we have `state_local_venv_dir_abs_path_inited`?
        local_venv_dir_abs_path: str,
        constraints_file_abs_path: str,
    ) -> None:

        self._ensure_uv_is_available()

        subprocess.check_call(
            [
                self.uv_exec_abs_path,
                "python",
                "install",
                self.required_python_version,
            ]
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        subprocess.check_call(
            [
                self.uv_exec_abs_path,
                _ConfConstEnv.default_dir_rel_path_venv,
                # Creates `venv` with the standard `pip`:
                "--seed",
                "--python",
                self.required_python_version,
                local_venv_dir_abs_path,
            ]
        )

        if os.path.exists(constraints_file_abs_path):
            seeded_venv_python_abs_path = os.path.join(
                local_venv_dir_abs_path,
                _ConfConstGeneral.file_rel_path_venv_python,
            )
            subprocess.check_call(
                [
                    self.uv_exec_abs_path,
                    "pip",
                    "install",
                    "--python",
                    seeded_venv_python_abs_path,
                    # Respect the committed constraints (if any)
                    # so a fresh `venv` does not silently drift
                    # seeded packages past the pinned version:
                    "--constraint",
                    constraints_file_abs_path,
                ]
                + self._list_installed_pkg_names(seeded_venv_python_abs_path)
            )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def get_install_dependencies_cmd(
        self,
        # TODO: TODO_87_26_62_66.clean_up_venv_driver_args.md:
        # TODO: Do we need this arg if we have `state_local_venv_dir_abs_path_inited`?
        venv_python_file_abs_path: str,
    ) -> list[str]:

        self._ensure_uv_is_available()

        return [
            self.uv_exec_abs_path,
            "pip",
            "install",
            "--python",
            # TODO: TODO_87_26_62_66.clean_up_venv_driver_args.md:
            # TODO: Clean up `venv_python_file_abs_path` arg:
            # NOTE: Use simple relative path like `${venv_abs_path}/bin/python`.
            #       The `venv_python_file_abs_path` arg passed to this function might be
            #       a `python` exec path internal to `uv` which fails if used directly.
            self.venv_python_file_abs_path,
        ]
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _get_pin_versions_cmd(
        self,
        # TODO: TODO_87_26_62_66.clean_up_venv_driver_args.md:
        # TODO: Do we need this arg if we have `state_local_venv_dir_abs_path_inited`?
        venv_python_file_abs_path: str,
    ) -> list[str]:

        self._ensure_uv_is_available()

        return [
            self.uv_exec_abs_path,
            "pip",
            "freeze",
            "--exclude-editable",
            "--python",
            # TODO: TODO_87_26_62_66.clean_up_venv_driver_args.md:
            # TODO: Clean up `venv_python_file_abs_path` arg:
            # NOTE: Use simple relative path like `${venv_abs_path}/bin/python`.
            #       The `venv_python_file_abs_path` arg passed to this function might be
            #       a `python` exec path internal to `uv` which fails if used directly.
            self.venv_python_file_abs_path,
        ]
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

class VenvDriverType(enum.Enum):
    """
    See UC_09_61_98_94.installer_pip_vs_uv.md
    """

    venv_pip = _VenvDriverPip

    venv_uv = _VenvDriverUv


########################################################################################################################


class _ShellType(enum.Enum):

    shell_bash = "bash"

    shell_zsh = "zsh"

    shell_sh = "sh"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    shell_cmd = "cmd"


class _TargetPlatform(enum.Enum):
    """
    FT_03_31_63_70.environment_selection.md
    """

    # (name, is_posix):
    platform_linux = ("linux", True)

    platform_darwin = ("darwin", True)

    platform_freebsd = ("freebsd", True)

    platform_windows = ("windows", False)

    def __init__(self, platform_name: str, posix: bool):
        self.platform_name = platform_name
        self._posix = posix
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def is_posix(self) -> bool:
        return self._posix


def _get_target_platform() -> _TargetPlatform:
    # Values of `sys.platform`: "linux", "darwin", "freebsd14" (or similar), "win32" (not "windows"):
    if sys.platform.startswith("linux"):
        return _TargetPlatform.platform_linux
    elif sys.platform == "darwin":
        return _TargetPlatform.platform_darwin
    elif sys.platform.startswith("freebsd"):
        return _TargetPlatform.platform_freebsd
    elif sys.platform == "win32":
        return _TargetPlatform.platform_windows
    else:
        raise ValueError(f"unsupported `sys.platform` value [{sys.platform}]")


def _remove_protoprimer_env_vars(env_vars: typing.MutableMapping[str, str]) -> None:
    """
    FT_66_02_54_56.context_isolation.md
    """
    for env_var in EnvVar:
        env_vars.pop(env_var.value, None)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

class _ShellDriverBase:

    def __init__(
        self,
        shell_abs_path: str,
        shell_env_vars: dict[str, str],
        cache_dir_abs_path: str,
        activate_venv: bool = True,
    ):
        self.shell_abs_path: str = shell_abs_path
        self.shell_args: list[str] = [
            self.shell_abs_path,
        ]
        self.shell_env_vars: dict[str, str] = shell_env_vars
        self.cache_dir_abs_path: str = cache_dir_abs_path
        self.activate_venv: bool = activate_venv

    def get_type(self) -> _ShellType:
        raise NotImplementedError()
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def get_init_file_basename(self):
        raise NotImplementedError()

    def get_init_file_abs_path(self):
        return os.path.join(
            os.path.join(
                self.cache_dir_abs_path,
                self.get_type().value,
            ),
            self.get_init_file_basename(),
        )

    @staticmethod
    def get_venv_activate_script_abs_path(venv_abs_path: str) -> str:
        return os.path.join(
            venv_abs_path,
            _ConfConstGeneral.file_rel_path_venv_activate,
        )

    def get_source_builtin(self) -> str:
        # POSIX `sh` has no `source` builtin: it uses `.` to source a file.
        # Both `bash` and `zsh` support the POSIX `.` builtin as well,
        # but they also provide the (non-POSIX) `source` builtin.
        return "source"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def write_init_file(
        self,
        venv_abs_path: str,
    ):
        pathlib.Path(os.path.dirname(self.get_init_file_abs_path())).mkdir(
            parents=True,
            exist_ok=True,
        )
        _write_text_file(
            self.get_init_file_abs_path(),
            f"""
# Load user settings if available:
test -f ~/{self.get_init_file_basename()} && {self.get_source_builtin()} ~/{self.get_init_file_basename()} || true
# Activate `venv`:
if [ "{str(self.activate_venv).lower()}" = "true" ]
then
    {self.get_source_builtin()} {shlex.quote(self.get_venv_activate_script_abs_path(venv_abs_path))}
fi
""",
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def configure_interactive_shell(
        self,
        has_command: bool,
    ) -> None:
        """
        Implements: UC_36_72_11_12.pipe_to_execute_with_activated_venv.md
        """
        raise NotImplementedError()

    def run_shell(
        self,
        start_interactive_shell: bool,
        command_line: str | None,
        venv_abs_path: str,
    ) -> int:

        if command_line is None and not start_interactive_shell:
            return 0

        self.write_init_file(venv_abs_path)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        self.configure_interactive_shell(command_line is not None)

        self.compose_shell_args(command_line, venv_abs_path)

        return self.launch_shell()

    def compose_shell_args(
        self,
        command_line: str | None,
        venv_abs_path: str,
    ) -> None:
        self.shell_args.extend(
            [
                # Always start interactive `shell` (even if it exits immediately in case of `-c`)
                # because we need to override `*rc`-files which activate `venv`:
                "-i",
            ]
        )

        if command_line is not None:
            self.shell_args.extend(
                [
                    "-c",
                    command_line,
                ]
            )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def launch_shell(self) -> int:
        os.execve(
            self.shell_abs_path,
            self.shell_args,
            self.shell_env_vars,
        )

        # When `os.execve` is mocked:
        # noinspection PyUnreachableCode
        return 0


class _ShellDriverBash(_ShellDriverBase):

    def get_type(self) -> _ShellType:
        return _ShellType.shell_bash

    def get_init_file_basename(self):
        return ".bashrc"

    def configure_interactive_shell(
        self,
        has_command: bool,
    ) -> None:
        self.shell_args.extend(
            [
                # `bash` uses explicit override for `.bashrc`:
                "--init-file",
                self.get_init_file_abs_path(),
            ]
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

class _ShellDriverZsh(_ShellDriverBase):

    def get_type(self) -> _ShellType:
        return _ShellType.shell_zsh

    def get_init_file_basename(self):
        return ".zshrc"

    def configure_interactive_shell(
        self,
        has_command: bool,
    ) -> None:
        if not sys.stdin.closed and not sys.stdin.isatty() and not has_command:
            # Unlike `bash`, `zsh` reads `tty` instead of `stdin` (for UI control) unless `-s` is specified:
            self.shell_args.extend(
                [
                    "-s",
                ]
            )
        # `zsh` takes "dot dir" path to find overridden `.zshrc`:
        # TODO: TODO_68_40_26_10.define_env_vars_in_known_env_var_enum.md:
        # TODO: Define in KnownEnvVar enum:
        self.shell_env_vars["ZDOTDIR"] = os.path.dirname(self.get_init_file_abs_path())
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

class _ShellDriverSh(_ShellDriverBase):
    """
    Drives any POSIX `sh` implementation (`dash`, `ash`, `bash` in `sh` mode, etc.):
    no non-POSIX extensions are used in the generated init file.
    """

    def get_type(self) -> _ShellType:
        return _ShellType.shell_sh

    def get_init_file_basename(self):
        return ".shrc"

    def get_source_builtin(self) -> str:
        # POSIX `sh` (e.g. `dash`, `ash`) has no `source` builtin:
        return "."

    def configure_interactive_shell(
        self,
        has_command: bool,
    ) -> None:
        # POSIX `sh` has no `--init-file` option:
        # an interactive `sh` reads the file named by the `ENV` env var
        # (`run_shell` always starts an interactive shell).
        # TODO: TODO_68_40_26_10.define_env_vars_in_known_env_var_enum.md:
        # TODO: Define in KnownEnvVar enum:
        self.shell_env_vars["ENV"] = self.get_init_file_abs_path()
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

class _ShellDriverCmd(_ShellDriverBase):
    """
    Drives `cmd.exe` on Windows (there is no `exec()` there: `cmd.exe` runs as a child process).

    There is no init file: user settings are whatever `cmd.exe` loads by default (`AutoRun` registry value;
    `/D` is not passed), and `venv` is activated via `Scripts\\activate.bat` right after that.

    See FT_06_21_47_71.windows_support.md
    """

    def get_type(self) -> _ShellType:
        return _ShellType.shell_cmd

    def get_init_file_basename(self):
        raise NotImplementedError("`cmd.exe` has no init file")

    def write_init_file(
        self,
        venv_abs_path: str,
    ):
        pass
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def configure_interactive_shell(
        self,
        has_command: bool,
    ) -> None:
        pass

    def compose_shell_args(
        self,
        command_line: str | None,
        venv_abs_path: str,
    ) -> None:
        activate_call = f'call "{self.get_venv_activate_script_abs_path(venv_abs_path)}"'
        cmd_exe = f'"{self.shell_abs_path}"'
        if command_line is None:
            if self.activate_venv:
                # interactive shell:
                composed = f'{cmd_exe} /S /K "{activate_call}"'
            else:
                composed = cmd_exe
        else:
            # `/C` runs the command and exits (as `-c` does for POSIX drivers):
            if self.activate_venv:
                composed = f'{cmd_exe} /S /C "{activate_call} && {command_line}"'
            else:
                composed = f'{cmd_exe} /S /C "{command_line}"'
        self.shell_args = [composed]
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def launch_shell(self) -> int:
        # Both parent and child get `Ctrl+C`: the parent must survive until the child decides what to do with it.
        previous_handler = signal.signal(signal.SIGINT, signal.SIG_IGN)
        try:
            completed_process = subprocess.run(
                self.shell_args[0],
                env=self.shell_env_vars,
            )
        finally:
            signal.signal(signal.SIGINT, previous_handler)
        return completed_process.returncode


def _get_shell_driver(
    cache_dir_abs_path: str,
    activate_venv: bool = True,
) -> _ShellDriverBase:

    if not _get_target_platform().is_posix():
        # Always `cmd.exe` on Windows (ignore `SHELL` set by Git Bash etc.):
        shell_env_vars = os.environ.copy()
        _remove_protoprimer_env_vars(shell_env_vars)
        return _ShellDriverCmd(
            shell_abs_path=os.environ.get("COMSPEC", "cmd.exe"),
            shell_env_vars=shell_env_vars,
            cache_dir_abs_path=cache_dir_abs_path,
            activate_venv=activate_venv,
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # TODO: TODO_68_40_26_10.define_env_vars_in_known_env_var_enum.md:
    # TODO: Define in KnownEnvVar enum:
    var_shell = "SHELL"
    shell_abs_path: str | None = os.environ.get(var_shell, None)
    shell_driver_type: type[_ShellDriverBase]

    if shell_abs_path is None:
        shell_abs_path = "/bin/sh"
        _logger.warning(f"env var `{var_shell}` is not set - assuming [{shell_abs_path}] as default")
        shell_driver_type = _ShellDriverSh
    elif os.path.basename(shell_abs_path) == _ShellType.shell_bash.value:
        shell_driver_type = _ShellDriverBash
    elif os.path.basename(shell_abs_path) == _ShellType.shell_zsh.value:
        shell_driver_type = _ShellDriverZsh
    elif os.path.basename(shell_abs_path) == _ShellType.shell_sh.value:
        shell_driver_type = _ShellDriverSh
    else:
        raise ValueError(f"env var `{var_shell}` has unknown value [{shell_abs_path}]")

    shell_env_vars = os.environ.copy()
    _remove_protoprimer_env_vars(shell_env_vars)
    return shell_driver_type(
        shell_abs_path=shell_abs_path,
        shell_env_vars=shell_env_vars,
        cache_dir_abs_path=cache_dir_abs_path,
        activate_venv=activate_venv,
    )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

########################################################################################################################


class _ConfConstGeneral:

    # The project name = package name:
    name_protoprimer_package = "protoprimer"

    name_protoprimer_site_link = "https://protoprimer.readthedocs.io/"

    # Text files are UTF-8 with LF on every platform (the defaults depend on the platform):
    encoding_text = "utf-8"

    # Value of `python -X` which makes a child `python` use `encoding_text` for its text I/O (e.g. `sys.executable` path):
    python_x_option_utf8_mode = "utf8"

    text_eol = "\n"

    # Concept name of the FT_90_65_67_62.proto_code.md:
    name_proto_code = "proto_code"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # The main module of the `protoprimer` package (this file):
    name_primer_kernel_module = "primer_kernel"

    # The default name of for the client own copy of `name_primer_kernel_module` module.
    # It is a different name from `name_primer_kernel_module` to avoid name clash.
    default_proto_kernel_module = "proto_kernel"

    # File name of the FT_87_17_49_36.proto_kernel.md:
    default_proto_kernel_basename = f"{default_proto_kernel_module}.py"

    python_version_file_basename = ".python-version"

    venv_config_file_basename = "pyvenv.cfg"

    pytest_module = "pytest"

    name_pip_package = "pip"

    name_uv_package = "uv"

    curr_dir_rel_path = "."
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    module_func_separator = ":"

    # FT_21_75_54_18.instant_scenario.md:
    # If `--main_func` is this (empty), run `_proto_main`.
    default_proto_main = ""

    # TODO: TODO_16_35_39_74.simplify_input_based_default.md:
    # TODO: use lambdas to generate based on input (instead of None):
    # This is a value declared for completeness,
    # but unused (evaluated dynamically via the bootstrap process):
    input_based = None

    # FT_06_21_47_71.windows_support.md:
    # one seam decides the platform (tests patch it)
    is_os_windows = _get_target_platform() == _TargetPlatform.platform_windows

    name_windows_executable_ext = ".exe"
    name_windows_script_ext = ".bat"

    name_venv_bin_dir = "Scripts" if is_os_windows else "bin"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    name_python_executable = f"python{name_windows_executable_ext}" if is_os_windows else "python"
    name_activate_script = f"activate{name_windows_script_ext}" if is_os_windows else "activate"
    name_uv_executable = f"uv{name_windows_executable_ext}" if is_os_windows else "uv"

    file_rel_path_venv_bin = os.path.join(name_venv_bin_dir)

    file_rel_path_venv_python = os.path.join(
        file_rel_path_venv_bin,
        name_python_executable,
    )

    file_rel_path_venv_activate = os.path.join(
        file_rel_path_venv_bin,
        name_activate_script,
    )

    file_rel_path_venv_uv = os.path.join(
        file_rel_path_venv_bin,
        name_uv_executable,
    )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # FT_06_21_47_71.windows_support.md:
    # a plain (non-`venv`) Windows `python` has no `Scripts` dir for the interpreter
    file_rel_path_base_python_bin = "" if is_os_windows else file_rel_path_venv_bin

    log_section_delimiter = "=" * 5

    min_lines_between_generated_boilerplate = 20

    # FT_56_85_65_41.generated_boilerplate.md
    func_get_proto_kernel_generated_boilerplate_single_header = lambda module_obj: (
        f"""
################################################################################
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
################################################################################
# This is a (proto) copy of `{module_obj.__name__}` updated automatically.
# It is supposed to be versioned
# (to be available in the target client repo on clone),
# but it should not be linted
# (as its content/style is governed by the source repo).
################################################################################
"""
    )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # FT_56_85_65_41.generated_boilerplate.md
    func_get_proto_kernel_generated_boilerplate_multiple_body = lambda module_obj: (
        f"""
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
"""
    )

    # FT_56_85_65_41.generated_boilerplate.md
    # UC_71_59_90_97.generated_entry_script.md
    entry_script_boilerplate_begin_marker = "# <<< BEGIN: FT_56_85_65_41.generated_boilerplate"
    entry_script_boilerplate_end_marker = "# >>> END: FT_56_85_65_41.generated_boilerplate"

    relative_path_field_note: str = f"The path is relative to the `{_PathName.path_ref_root.value}` dir specified in the `{ConfField.field_ref_root_dir_rel_path.value}` field."
    common_field_global_note: str = f"This field can be specified in global config (see `{_ConfLeap.leap_client.name}`) but it is override-able by local environment-specific config (see `{_ConfLeap.leap_env.name}`)."
    common_field_local_note: str = f"This local environment-specific field overrides the global one (see description in `{_ConfLeap.leap_client.name}`)."
    func_note_derived_based_on_common = lambda field_name: f"This value is derived from `{field_name}` in `{_ConfLeap.leap_client.name}` (override-able in `{_ConfLeap.leap_env.name}`) - see description there."
    func_note_derived_based_on_conf_leap_field = lambda field_name, conf_leap: f"This value is derived from `{field_name}` - see description in `{conf_leap.name}`."


class _ConfConstInput:
    """
    Constants for FT_89_41_35_82.conf_leap.md / leap_input
    """
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    file_abs_path_script = _ConfConstGeneral.input_based
    dir_abs_path_current = _ConfConstGeneral.input_based

    default_proto_conf_dir_rel_path: str = f"{_ConfConstGeneral.name_proto_code}"

    conf_file_ext = "json"

    # Next FT_89_41_35_82.conf_leap.md: `_ConfLeap.leap_primer`:
    default_file_basename_conf_primer = f"{_ConfConstGeneral.name_protoprimer_package}.{conf_file_ext}"

    ext_env_var_VIRTUAL_ENV: str = "VIRTUAL_ENV"
    ext_env_var_PATH: str = "PATH"
    ext_env_var_PYTHONPATH: str = "PYTHONPATH"

    default_PROTOPRIMER_STDERR_LOG_LEVEL: str = "WARNING"

    default_PROTOPRIMER_PY_EXEC: str = _StateStride.stride_py_unknown.name


class _ConfConstPrimer:
    """
    Constants for FT_89_41_35_82.conf_leap.md / leap_primer
    """
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # TODO: TODO_32_41_01_30.review_default_client_conf_file_rel_path.md: the kernel no longer uses it as the default (it is `ref_root`).
    default_client_conf_dir_rel_path: str = f"{_ConfDst.dst_global.value}"

    # Next FT_89_41_35_82.conf_leap.md: `_ConfLeap.leap_client`:
    default_file_basename_leap_client: str = _ConfConstInput.default_file_basename_conf_primer

    # TODO: TODO_32_41_01_30.review_default_client_conf_file_rel_path.md:
    # TODO: Is this still needed if we propagate conf file base name primer -> client -> env?
    default_client_conf_file_rel_path: str = os.path.join(
        default_client_conf_dir_rel_path,
        default_file_basename_leap_client,
    )


class _ConfConstClient:
    """
    Constants for FT_89_41_35_82.conf_leap.md / leap_client
    """

    common_env_name = "common_env"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # FT_03_31_63_70.environment_selection.md
    default_dir_rel_path_leap_env_pointer_name: str = os.path.join(_ConfDst.dst_local.value)

    # FT_59_95_81_63.tree_shape.md / max leaps shape
    default_default_env_dir_rel_path: str = os.path.join(
        # TODO: TODO_79_50_81_23.use_constant_for_dst_dir_name.md:
        # TODO: Use constant:
        "dst",
        common_env_name,
    )

    # Next FT_89_41_35_82.conf_leap.md: `_ConfLeap.leap_env`:
    default_file_basename_leap_env: str = _ConfConstInput.default_file_basename_conf_primer

    default_env_conf_file_rel_path: str = os.path.join(
        default_default_env_dir_rel_path,
        default_file_basename_leap_env,
    )

    default_pyproject_toml_basename = "pyproject.toml"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

class _ConfConstEnv:
    """
    Constants for FT_89_41_35_82.conf_leap.md / leap_env
    """

    default_dir_rel_path_venv = str(_TopDir.dir_venv.value)

    default_dir_rel_path_log = str(_TopDir.dir_log.value)

    default_dir_rel_path_run = str(_TopDir.dir_run.value)

    default_dir_rel_path_tmp = str(_TopDir.dir_tmp.value)

    default_dir_rel_path_cache = str(_TopDir.dir_cache.value)

    # NOTE: FT_84_11_73_28.supported_python_versions.md:
    #       The default is `uv` only if it is supported by the selected `python` version:
    default_venv_driver = VenvDriverType.venv_uv.name

    default_version_constraints_file_basename = "constraints.txt"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    default_project_descriptors = [
        {
            ConfField.field_build_root_dir_rel_path.value: ".",
            ConfField.field_install_extras.value: [],
            ConfField.field_install_group.value: None,
        },
    ]

    default_install_specs = []

    # FT_84_11_73_28.supported_python_versions.md:
    latest_known_python_version = "3.15"


class _CustomArgumentParser(argparse.ArgumentParser):
    def __init__(
        self,
        *args,
        **kwargs,
    ):
        super().__init__(
            *args,
            **kwargs,
        )
        for action in self._actions:
            if isinstance(action, argparse._HelpAction):
                action.help = "Show this help message and exit."
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def error(
        self,
        message,
    ):
        raise ValueError(message)


def _parse_main_func(
    main_func: str,
    allow_default_proto_main: bool,
) -> tuple[str | None, str | None]:
    """
    Parses the `module_name:function_name` format.

    Returns `(None, None)` only when both:
    *   `main_func` is `_ConfConstGeneral.default_proto_main`
    *   `allow_default_proto_main` is `True`
    """
    if main_func == _ConfConstGeneral.default_proto_main:
        if allow_default_proto_main:
            # FT_21_75_54_18.instant_scenario.md
            # Run `_proto_main`:
            return None, None
        raise ValueError(f"`{_SyntaxArg.arg_main_func}` must specify `module_name:function_name`.")
    if _ConfConstGeneral.module_func_separator not in main_func:
        raise ValueError(f"`{_SyntaxArg.arg_main_func}` [{main_func}] does not match expected format `module_name:function_name`.")
    (
        module_name,
        func_name,
    ) = main_func.split(
        _ConfConstGeneral.module_func_separator,
        1,
    )
    return module_name, func_name
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _create_parent_argparser():
    parent_argparser = _CustomArgumentParser(add_help=False)
    parent_argparser.add_argument(
        # See: FT_38_73_38_52.log_verbosity.md
        _SyntaxArg.arg_q,
        _SyntaxArg.arg_quiet,
        action="count",
        dest=_SyntaxArg.dest_quiet,
        default=0,
        help="Decrease log verbosity level.",
    )
    parent_argparser.add_argument(
        # See: FT_38_73_38_52.log_verbosity.md
        _SyntaxArg.arg_v,
        _SyntaxArg.arg_verbose,
        action="count",
        dest=_SyntaxArg.dest_verbose,
        default=0,
        help="Increase log verbosity level.",
    )
    parent_argparser.add_argument(
        _SyntaxArg.arg_e,
        _SyntaxArg.arg_env,
        type=str,
        default=None,
        dest=_ParsedArg.name_selected_env_dir.value,
        metavar=_ParsedArg.name_selected_env_dir.value,
        help="Path to the env-specific config dir.",
    )
    return parent_argparser
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _create_child_argparser(parent_argparsers):
    def _create_boot_parser(exec_operation_parsers):
        exec_operation_desc = "Bootstrap whatever is missing in the environment."
        parser_boot = exec_operation_parsers.add_parser(
            _ExecOperation.op_boot.value,
            help=exec_operation_desc,
            description=exec_operation_desc,
        )
        parser_boot.set_defaults(exec_operation=_ExecOperation.op_boot.value)

    def _create_reset_parser(exec_operation_parsers):
        exec_operation_desc = "Bootstrap from scratch: re-create `venv`, re-install dependencies, re-pin versions, ..."
        parser_reset = exec_operation_parsers.add_parser(
            _ExecOperation.op_reset.value,
            help=exec_operation_desc,
            description=exec_operation_desc,
        )
        parser_reset.set_defaults(exec_operation=_ExecOperation.op_reset.value)

    def _create_eval_parser(exec_operation_parsers):
        exec_operation_desc = "Evaluate effective config (print it on `stdout`)."
        parser_eval = exec_operation_parsers.add_parser(
            _ExecOperation.op_eval.value,
            help=exec_operation_desc,
            description=exec_operation_desc,
        )
        parser_eval.set_defaults(exec_operation=_ExecOperation.op_eval.value)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _create_shell_parser(exec_operation_parsers):
        exec_operation_desc = "Start shell with activated `venv` (`venv` must already exist - see `boot`)."
        parser_shell = exec_operation_parsers.add_parser(
            _ExecOperation.op_shell.value,
            help=exec_operation_desc,
            description=exec_operation_desc,
        )
        parser_shell.set_defaults(exec_operation=_ExecOperation.op_shell.value)
        parser_shell.add_argument(
            _SyntaxArg.arg_c,
            _SyntaxArg.arg_command,
            type=str,
            dest=_ParsedArg.name_shell_command.value,
            metavar=_ParsedArg.name_shell_command.value,
            help="Shell command to execute (non-interactive).",
        )

    def _create_start_parser(exec_operation_parsers):
        exec_operation_desc = "Start `main_func` with activated `venv` (`venv` must already exist - see `boot`). " f"All args after a literal `{_SyntaxArg.arg_double_dash}` are passed verbatim to `main_func`'s own `sys.argv`."
        parser_start = exec_operation_parsers.add_parser(
            _ExecOperation.op_start.value,
            help=exec_operation_desc,
            description=exec_operation_desc,
        )
        parser_start.set_defaults(exec_operation=_ExecOperation.op_start.value)
        parser_start.add_argument(
            _ParsedArg.name_main_func.value,
            type=str,
            metavar=_ParsedArg.name_main_func.value,
            help="The `module_name:function_name` to invoke inside `venv`.",
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _create_check_parser(exec_operation_parsers):
        exec_operation_desc = "Check the environment configuration."
        parser_check = exec_operation_parsers.add_parser(
            _ExecOperation.op_check.value,
            help=exec_operation_desc,
            description=exec_operation_desc,
        )
        parser_check.set_defaults(exec_operation=_ExecOperation.op_check.value)

    def _create_wrap_parser(exec_operation_parsers):
        exec_operation_desc = "Generate an `entry_script` boilerplate."
        parser_wrap = exec_operation_parsers.add_parser(
            _ExecOperation.op_wrap.value,
            help=exec_operation_desc,
            description=exec_operation_desc,
        )
        parser_wrap.set_defaults(exec_operation=_ExecOperation.op_wrap.value)

        entry_func_parsers = parser_wrap.add_subparsers(
            dest=_ParsedArg.name_entry_func.value,
            title="Entry funcs",
            description="Select which function the generated `entry_script` calls:",
            metavar="entry_func",
        )
        entry_func_parsers.required = True
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        for selected_entry_func in [
            _EntryFunc.func_boot_env,
            _EntryFunc.func_start_app,
        ]:
            entry_func_desc = f"Generate an `entry_script` which calls `{selected_entry_func.value}`."
            parser_entry_func = entry_func_parsers.add_parser(
                selected_entry_func.value,
                help=entry_func_desc,
                description=entry_func_desc,
            )
            parser_entry_func.set_defaults(entry_func=selected_entry_func.value)
            parser_entry_func.add_argument(
                _SyntaxArg.arg_s,
                _SyntaxArg.arg_entry_script_path,
                type=str,
                required=True,
                dest=_ParsedArg.name_entry_script_path.value,
                metavar=_ParsedArg.name_entry_script_path.value,
                help="Path to the `entry_script` to generate.",
            )
            main_func_required: bool = selected_entry_func is not _EntryFunc.func_boot_env
            parser_entry_func.add_argument(
                _SyntaxArg.arg_m,
                _SyntaxArg.arg_main_func,
                type=str,
                required=main_func_required,
                default=_ConfConstGeneral.default_proto_main,
                dest=_ParsedArg.name_main_func.value,
                metavar=_ParsedArg.name_main_func.value,
                help=f"The `module_name:function_name` to invoke inside `venv` (for `{_EntryFunc.func_boot_env.value}`, empty runs the default bootstrap).",
            )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    child_argparser = _CustomArgumentParser(
        description=f"The early [proto] environment bootstrapper [primer].",
        parents=parent_argparsers,
        epilog=f"Version: {__version__} | {_ConfConstGeneral.name_protoprimer_site_link} | {pathlib.Path(__file__).resolve()}",
    )

    child_argparsers = child_argparser.add_subparsers(
        dest=_ParsedArg.name_exec_operation.value,
        title="Exec operations",
        description=f"Select one of the following exec operations (default: `{_ExecOperation.op_boot.value}`):",
        metavar="exec_operation",
    )
    child_argparsers.required = False

    _create_boot_parser(child_argparsers)
    _create_reset_parser(child_argparsers)
    _create_eval_parser(child_argparsers)
    _create_wrap_parser(child_argparsers)
    _create_shell_parser(child_argparsers)
    _create_start_parser(child_argparsers)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # TODO: TODO_73_71_31_84.exec_operation_check_or_info.md: implement
    # noinspection PyUnreachableCode
    if False:
        _create_check_parser(child_argparsers)

    return child_argparser


def _parse_args(remaining_argv=None) -> argparse.Namespace:
    """
    Parse CLI args by creating parent and child (exec operation) parsers.

    This function uses a two-phase parsing to allow common options
    which can be placed anywhere:
    * ... -q boot (option before exec operation `_ExecOperation.op_boot`)
    * ... boot -q (option after exec operation `_ExecOperation.op_boot`)

    See also: FT_62_88_55_10.CLI_compatibility.md
    """

    if remaining_argv is None:
        remaining_argv = sys.argv[1:]
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # FT_05_08_64_67.start_app.md:
    # Split off everything after a literal `--` before `argparse` ever sees it,
    # so it can never be (re)interpreted as a protoprimer option or sub-command -
    # it is handed verbatim to `_ExecOperation.op_start`'s target function.
    target_args: list = []
    if _SyntaxArg.arg_double_dash in remaining_argv:
        dash_index = remaining_argv.index(_SyntaxArg.arg_double_dash)
        target_args = remaining_argv[dash_index + 1 :]
        remaining_argv = remaining_argv[:dash_index]

    # Phase 1: parse common args:
    parent_argparser = _create_parent_argparser()
    (
        parsed_args,
        remaining_argv,
    ) = parent_argparser.parse_known_args(remaining_argv)

    # Phase 2: parse exec operation args:
    child_argparser = _create_child_argparser(
        parent_argparsers=[
            parent_argparser,
        ],
    )
    if (
        _SyntaxArg.arg_h not in remaining_argv
        and _SyntaxArg.arg_help not in remaining_argv
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    ):
        try:
            # Try to parse with `_ExecOperation.op_boot` as the default exec operation:
            parsed_args = child_argparser.parse_args(
                [_ExecOperation.op_boot.value] + remaining_argv,
                namespace=argparse.Namespace(**vars(parsed_args)),
            )
        except ValueError:
            # If that fails, it might be because another exec operation was specified.
            # In that case, parse without any default exec operation.
            try:
                parsed_args = child_argparser.parse_args(
                    remaining_argv,
                    namespace=parsed_args,
                )
            except ValueError as e:
                # It is the real error now:
                _logger.error(e)
                # Use code 2 for a syntax error (as `argparse` does):
                exit(2)
    else:
        parsed_args = child_argparser.parse_args(
            remaining_argv,
            namespace=parsed_args,
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    if target_args and (getattr(parsed_args, _ParsedArg.name_exec_operation.value) != _ExecOperation.op_start.value):
        raise ValueError(f"`{_SyntaxArg.arg_double_dash}` is only supported with `{_ExecOperation.op_start.value}`.")
    setattr(parsed_args, _ParsedArg.name_target_args.value, target_args)

    return parsed_args


def _str_to_bool(v: str) -> bool:
    if v.lower() in ("yes", "true", "t", "y", "1"):
        return True
    if v.lower() in ("no", "false", "f", "n", "0"):
        return False
    raise argparse.ArgumentTypeError(f"[{bool.__name__}]-like value expected.")


########################################################################################################################


class _RunStrategy:
    """
    See related:
    *   `_ExecOperation`
    *   FT_11_27_29_83.exec_operation.md
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    TODO: FT_77_15_06_50.dynamic_DAG.md:
          Currently, `_RunStrategy` is degenerated into single implementation `_ExitCodeReporter`.
          Is it even needed (unless make it useful beyond that)?
    """

    def execute_strategy(
        self,
        state_node: _StateNode,
    ) -> None:
        raise NotImplementedError()


class _ExitCodeReporter(_RunStrategy):
    """
    This strategy requires the state to return an `int` value (as exit code).
    """

    def __init__(
        self,
        env_ctx: _EnvContext,
    ):
        super().__init__()
        self.env_ctx: _EnvContext = env_ctx
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def execute_strategy(
        self,
        state_node: _StateNode,
    ) -> None:
        """
        This is a trivial implementation.

        No special DAG traversal because nodes traverse their own dependencies.
        But it may not reach all nodes because
        dependencies will be conditionally evaluated by the implementation of those nodes.
        """
        # NOTE: The `_EnvContext._forced_final_state` must return `int` with this strategy:
        exit_code: int = self.env_ctx.eval_state(state_node.state_name)
        if type(exit_code) is not int:
            raise AssertionError("`exit_code` must be an `int`")
        sys.exit(exit_code)


########################################################################################################################

########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
class _StateNode(typing.Generic[_ValueType]):
    """
    All nodes form a `_StateGraph`, which must be a DAG.
    """

    def __init__(
        self,
        env_ctx: _EnvContext,
        parent_states: list[str],
        state_name: str,
    ):
        self.env_ctx: _EnvContext = env_ctx
        self.state_name: str = state_name

        # Ensure no duplicates:
        assert len(parent_states) == len(set(parent_states))

        self.parent_states: list[str] = parent_states

        assert type(state_name) is str
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        for state_parent in parent_states:
            assert type(state_parent) is str

    def get_state_name(self) -> str:
        return self.state_name

    def get_parent_states(self) -> list[str]:
        return self.parent_states

    def eval_parent_state(
        self,
        parent_state: str,
    ) -> typing.Any:
        if parent_state not in self.parent_states:
            raise AssertionError(f"parent_state [{parent_state}] is not parent of [{self.state_name}]")
        return self.env_ctx.eval_state(parent_state)

    def eval_own_state(self) -> _ValueType:
        return self._eval_own_state()

    def _eval_own_state(self) -> _ValueType:
        raise NotImplementedError()
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

########################################################################################################################


# FT_84_11_73_28.supported_python_versions.md:
# With min `python` switched to 3.8, `_NodeFactory` can be turned into `typing.Protocol`:
class _NodeFactory(typing.Generic[_ValueType]):

    def __init__(
        self,
        env_ctx: _EnvContext,
    ):
        self.env_ctx: _EnvContext = env_ctx

    def create_state_node(self) -> _StateNode[_ValueType]:
        raise NotImplementedError()


_StateNodeSubclass = typing.TypeVar("_StateNodeSubclass", bound=_StateNode)

########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
def _conditional_factory(state_node_class: type[_StateNodeSubclass]) -> type[_StateNodeSubclass]:
    # A no-op decorator to indicate that the `_StateNode` does not have a `@_trivial_factory`.
    return state_node_class


def _trivial_factory(state_node_class: type[_StateNodeSubclass]) -> type[_NodeFactory]:
    """
    Class decorator that makes a `_StateNode` class act like a factory for itself.

    In other words, the creation of this DAG node does not depend on graph coordinates.
    """

    def create_state_node(self) -> _StateNode:
        return self

    state_node_class.create_state_node = create_state_node
    return state_node_class


########################################################################################################################
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

class _AbstractCachingStateNode(_StateNode[_ValueType]):
    _parent_states: typing.Callable[[], list[str]] = staticmethod(lambda: [])
    _state_name: typing.Callable[[], str]

    def __init__(
        self,
        env_ctx: _EnvContext,
    ):
        super().__init__(
            env_ctx=env_ctx,
            parent_states=self._parent_states(),
            state_name=self._state_name(),
        )
        self.is_cached: bool = False
        self.cached_value: _ValueType | None = None

    def _eval_own_state(self) -> _ValueType:
        if not self.is_cached:

            # Bootstrap all dependencies:
            for state_name in self.parent_states:
                self.eval_parent_state(state_name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
            # See FT_30_24_95_65.state_idempotency.md
            self.cached_value = self._eval_state_once()
            _logger.debug(f"state [{self.state_name}] evaluated value [{self.cached_value}]")
            self.is_cached = True

        return self.cached_value

    def _eval_state_once(self) -> _ValueType:
        raise NotImplementedError()


class _AbstractOverriddenFieldCachingStateNode(_AbstractCachingStateNode[_ValueType]):
    """
    Base class that overrides field values from `_ConfLeap.leap_client` and `_ConfLeap.leap_env`.

    See: FT_00_22_19_59.derived_config.md
    """

    def _get_overridden_value_or_default(
        self,
        field_name: str,
        default_field_value: _DataValueType,
    ) -> _DataValueType:
        """
        Implements config overrides: FT_23_37_64_44.global_vs_local.md
        """
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        state_client_conf_file_data_loaded: dict = self.eval_parent_state(_EnvState.state_client_conf_file_data_loaded.name)
        state_env_conf_file_data_loaded: dict = self.eval_parent_state(_EnvState.state_env_conf_file_data_loaded.name)
        field_value: _DataValueType
        if field_name in state_env_conf_file_data_loaded:
            field_value = state_env_conf_file_data_loaded[field_name]
        else:
            field_value = state_client_conf_file_data_loaded.get(field_name, default_field_value)
        return field_value


########################################################################################################################


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_input_py_exec_var_loaded(_AbstractCachingStateNode[_StateStride]):

    _state_name = staticmethod(lambda: _EnvState.state_input_py_exec_var_loaded.name)

    def _eval_state_once(self) -> _ValueType:
        py_exec = _StateStride[
            os.getenv(
                EnvVar.var_PROTOPRIMER_PY_EXEC.value,
                _ConfConstInput.default_PROTOPRIMER_PY_EXEC,
            )
        ]
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        return self.env_ctx.set_max_stride(py_exec)


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_is_app_defined(_AbstractCachingStateNode[bool]):

    _state_name = staticmethod(lambda: _EnvState.state_is_app_defined.name)

    def _eval_state_once(self) -> _ValueType:
        self.env_ctx._is_app = self.env_ctx._entry_func in [
            _EntryFunc.func_boot_env,
            _EntryFunc.func_run_main,
        ]
        return self.env_ctx._is_app


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_input_is_stderr_log_enabled(_AbstractCachingStateNode[bool]):
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _parent_states = staticmethod(lambda: [_EnvState.state_is_app_defined.name])
    _state_name = staticmethod(lambda: _EnvState.state_input_is_stderr_log_enabled.name)

    def _eval_state_once(self) -> _ValueType:

        if self.env_ctx._is_app:
            self.env_ctx._is_log_enabled = True
        else:
            self.env_ctx._is_log_enabled = EnvVar.var_PROTOPRIMER_STDERR_LOG_LEVEL.value in os.environ
        return self.env_ctx._is_log_enabled


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_input_stderr_log_level_var_loaded(_AbstractCachingStateNode[int]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_input_py_exec_var_loaded.name,
            _EnvState.state_input_is_stderr_log_enabled.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_input_stderr_log_level_var_loaded.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:

        loaded_stderr_level: str = os.getenv(
            EnvVar.var_PROTOPRIMER_STDERR_LOG_LEVEL.value,
            _ConfConstInput.default_PROTOPRIMER_STDERR_LOG_LEVEL,
        )
        default_stderr_log_level = getattr(
            logging,
            _ConfConstInput.default_PROTOPRIMER_STDERR_LOG_LEVEL,
        )

        state_input_stderr_log_level_var_loaded: int
        try:
            state_input_stderr_log_level_var_loaded = int(loaded_stderr_level)
            if state_input_stderr_log_level_var_loaded < 0:
                _logger.warning(f"Unsupported log level value [{loaded_stderr_level}] for `{EnvVar.var_PROTOPRIMER_STDERR_LOG_LEVEL.value}`")
                state_input_stderr_log_level_var_loaded = default_stderr_log_level
        except ValueError:
            loaded_stderr_level = loaded_stderr_level.upper()
            defined_value: int | None = getattr(
                logging,
                loaded_stderr_level,
                None,
            )
            if defined_value is None:
                _logger.warning(f"Unrecognized log level value [{loaded_stderr_level}] for `{EnvVar.var_PROTOPRIMER_STDERR_LOG_LEVEL.value}`")
                defined_value = default_stderr_log_level
            assert isinstance(defined_value, int)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
            state_input_stderr_log_level_var_loaded = defined_value

        return state_input_stderr_log_level_var_loaded


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_default_stderr_log_handler_configured(_AbstractCachingStateNode[logging.Handler]):
    # TODO: UC_81_50_97_17.do_not_reuse_logger.md: Shell we disable configuring loggers for `_EntryFunc.func_start_app`?

    _parent_states = staticmethod(lambda: [_EnvState.state_input_stderr_log_level_var_loaded.name])
    _state_name = staticmethod(lambda: _EnvState.state_default_stderr_log_handler_configured.name)

    def _eval_state_once(self) -> _ValueType:
        # Make all warnings be captured by the logging subsystem:
        logging.captureWarnings(True)

        state_input_stderr_log_level_var_loaded: int = self.eval_parent_state(_EnvState.state_input_stderr_log_level_var_loaded.name)
        assert state_input_stderr_log_level_var_loaded >= 0

        stderr_handler: logging.Handler = _configure_primer_stderr_log_handler(state_input_stderr_log_level_var_loaded)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        return stderr_handler


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_args_parsed_is_app(_AbstractCachingStateNode[argparse.Namespace]):

    _state_name = staticmethod(lambda: _EnvState.state_args_parsed.name)

    def _eval_state_once(self) -> _ValueType:
        return _parse_args()


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_args_parsed_not_is_app(_AbstractCachingStateNode[argparse.Namespace]):

    _state_name = staticmethod(lambda: _EnvState.state_args_parsed.name)

    def _eval_state_once(self) -> _ValueType:
        raise AssertionError(f"`{_EnvState.state_args_parsed.name}` must not be reachable in this context")
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
class _Factory_state_args_parsed(_NodeFactory[_StateStride]):

    def create_state_node(self) -> _StateNode[_ValueType]:
        if self.env_ctx._is_app:
            return _Node_state_args_parsed_is_app(self.env_ctx)
        else:
            return _Node_state_args_parsed_not_is_app(self.env_ctx)


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_input_stderr_log_level_eval_finalized_is_app(_AbstractCachingStateNode[int]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_input_stderr_log_level_var_loaded.name,
            _EnvState.state_args_parsed.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_input_stderr_log_level_eval_finalized.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:

        state_input_stderr_log_level_var_loaded: int = self.eval_parent_state(_EnvState.state_input_stderr_log_level_var_loaded.name)

        parsed_args = self.eval_parent_state(_EnvState.state_args_parsed.name)
        stderr_log_level_quiet_count: int = getattr(
            parsed_args,
            _SyntaxArg.dest_quiet,
        )
        stderr_log_level_verbose_count: int = getattr(
            parsed_args,
            _SyntaxArg.dest_verbose,
        )

        state_input_stderr_log_level_eval_finalized: int
        if stderr_log_level_quiet_count == 0 and stderr_log_level_verbose_count == 0:
            state_input_stderr_log_level_eval_finalized = state_input_stderr_log_level_var_loaded
        else:
            # FT_38_73_38_52.log_verbosity.md
            # The base is the numeric value of `_ConfConstInput.default_PROTOPRIMER_STDERR_LOG_LEVEL`.
            base_log_level: int = getattr(
                logging,
                _ConfConstInput.default_PROTOPRIMER_STDERR_LOG_LEVEL,
            )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
            relative_log_level = 10 * (stderr_log_level_quiet_count - stderr_log_level_verbose_count)

            state_input_stderr_log_level_eval_finalized = base_log_level + relative_log_level

            if state_input_stderr_log_level_eval_finalized < logging.NOTSET:
                state_input_stderr_log_level_eval_finalized = logging.NOTSET

        return state_input_stderr_log_level_eval_finalized


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_input_stderr_log_level_eval_finalized_not_is_app(_AbstractCachingStateNode[int]):

    _parent_states = staticmethod(lambda: [_EnvState.state_input_stderr_log_level_var_loaded.name])
    _state_name = staticmethod(lambda: _EnvState.state_input_stderr_log_level_eval_finalized.name)

    def _eval_state_once(self) -> _ValueType:
        return self.eval_parent_state(_EnvState.state_input_stderr_log_level_var_loaded.name)

########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
# noinspection PyPep8Naming
class _Factory_state_input_stderr_log_level_eval_finalized(_NodeFactory[int]):

    def create_state_node(self) -> _StateNode[_ValueType]:
        if self.env_ctx._is_app:
            return _Node_state_input_stderr_log_level_eval_finalized_is_app(self.env_ctx)
        else:
            return _Node_state_input_stderr_log_level_eval_finalized_not_is_app(self.env_ctx)


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_input_stderr_log_level_handler_configured(_AbstractCachingStateNode[logging.Handler]):
    """
    There is a narrow window between the default log level is set and this state is evaluated.
    To control the default log level, see `EnvVar.var_PROTOPRIMER_STDERR_LOG_LEVEL`.
    """

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_default_stderr_log_handler_configured.name,
            _EnvState.state_input_stderr_log_level_eval_finalized.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_input_stderr_log_level_handler_configured.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:

        state_default_stderr_logger_configured: logging.Handler = self.eval_parent_state(_EnvState.state_default_stderr_log_handler_configured.name)

        state_input_stderr_log_level_eval_finalized: int = self.eval_parent_state(_EnvState.state_input_stderr_log_level_eval_finalized.name)

        state_default_stderr_logger_configured.setLevel(state_input_stderr_log_level_eval_finalized)
        assert isinstance(
            state_default_stderr_logger_configured.formatter,
            _PrimerStderrLogFormatter,
        )
        state_default_stderr_logger_configured.formatter.set_verbosity_level(state_input_stderr_log_level_eval_finalized)

        # Remove stack trace for levels >= WARNING (it will only print the exception itself):
        if state_input_stderr_log_level_eval_finalized >= logging.WARNING:
            # Avoid changing that in tests - it changes the global state and causes many tests to fail unexpectedly:
            if not _is_test_run():
                sys.tracebacklimit = 0

        return state_default_stderr_logger_configured
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_input_exec_operation_loaded_is_app(_AbstractCachingStateNode[_ExecOperation]):

    _parent_states = staticmethod(lambda: [_EnvState.state_args_parsed.name])
    _state_name = staticmethod(lambda: _EnvState.state_input_exec_operation_loaded.name)

    def _eval_state_once(self) -> _ValueType:
        state_args_parsed: argparse.Namespace = self.eval_parent_state(_EnvState.state_args_parsed.name)
        state_input_exec_operation_loaded: _ExecOperation = _ExecOperation(
            getattr(
                state_args_parsed,
                _ParsedArg.name_exec_operation.value,
            )
        )
        self.env_ctx._exec_operation = state_input_exec_operation_loaded
        return state_input_exec_operation_loaded


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_input_exec_operation_loaded_func_start_app(_AbstractCachingStateNode[_ExecOperation]):
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _state_name = staticmethod(lambda: _EnvState.state_input_exec_operation_loaded.name)

    def _eval_state_once(self) -> _ValueType:
        self.env_ctx._exec_operation = _ExecOperation.op_start
        return self.env_ctx._exec_operation


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_input_exec_operation_loaded_func_call_lib(_AbstractCachingStateNode[_ExecOperation]):

    _state_name = staticmethod(lambda: _EnvState.state_input_exec_operation_loaded.name)

    def _eval_state_once(self) -> _ValueType:
        # TODO: TODO_47_08_90_90.propagate_exec_operation_for_func_call_lib.md:
        #       Set `_ExecOperation.op_get_config`.
        self.env_ctx._exec_operation = None
        return None


# noinspection PyPep8Naming
class _Factory_state_input_exec_operation_loaded(_NodeFactory[_ExecOperation]):
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def create_state_node(self) -> _StateNode[_ValueType]:
        if self.env_ctx._is_app:
            return _Node_state_input_exec_operation_loaded_is_app(self.env_ctx)
        elif self.env_ctx._entry_func == _EntryFunc.func_start_app:
            return _Node_state_input_exec_operation_loaded_func_start_app(self.env_ctx)
        elif self.env_ctx._entry_func == _EntryFunc.func_call_lib:
            return _Node_state_input_exec_operation_loaded_func_call_lib(self.env_ctx)
        else:
            raise AssertionError(self.env_ctx._entry_func)


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_print_conf_finalized_is_app(_AbstractCachingStateNode[bool]):

    _parent_states = staticmethod(lambda: [_EnvState.state_input_exec_operation_loaded.name])
    _state_name = staticmethod(lambda: _EnvState.state_print_conf_finalized.name)

    def _eval_state_once(self) -> _ValueType:
        exec_operation: _ExecOperation = self.eval_parent_state(_EnvState.state_input_exec_operation_loaded.name)
        return exec_operation == _ExecOperation.op_eval
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_print_conf_finalized_not_is_app(_AbstractCachingStateNode[bool]):

    _state_name = staticmethod(lambda: _EnvState.state_print_conf_finalized.name)

    def _eval_state_once(self) -> _ValueType:
        return False


# noinspection PyPep8Naming
class _Factory_state_print_conf_finalized(_NodeFactory[bool]):

    def create_state_node(self) -> _StateNode[_ValueType]:
        if self.env_ctx._is_app:
            return _Node_state_print_conf_finalized_is_app(self.env_ctx)
        else:
            return _Node_state_print_conf_finalized_not_is_app(self.env_ctx)

########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_prepare_venv_finalized_is_app(_AbstractCachingStateNode[bool]):

    _parent_states = staticmethod(lambda: [_EnvState.state_input_exec_operation_loaded.name])
    _state_name = staticmethod(lambda: _EnvState.state_prepare_venv_finalized.name)

    def _eval_state_once(self) -> _ValueType:
        sub_cmd: _ExecOperation = self.eval_parent_state(_EnvState.state_input_exec_operation_loaded.name)
        self.env_ctx._prepare_venv = sub_cmd not in (
            _ExecOperation.op_start,
            _ExecOperation.op_shell,
        )
        return self.env_ctx._prepare_venv


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_prepare_venv_finalized_not_is_app(_AbstractCachingStateNode[bool]):

    _state_name = staticmethod(lambda: _EnvState.state_prepare_venv_finalized.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:
        self.env_ctx._prepare_venv = False
        return self.env_ctx._prepare_venv


# noinspection PyPep8Naming
class _Factory_state_prepare_venv_finalized(_NodeFactory[bool]):

    def create_state_node(self) -> _StateNode[_ValueType]:
        if self.env_ctx._is_app:
            return _Node_state_prepare_venv_finalized_is_app(self.env_ctx)
        else:
            return _Node_state_prepare_venv_finalized_not_is_app(self.env_ctx)


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_input_final_state_eval_finalized_is_app(_AbstractCachingStateNode[str]):

    _state_name = staticmethod(lambda: _EnvState.state_input_final_state_eval_finalized.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:
        state_input_final_state_eval_finalized: str
        if self.env_ctx._forced_final_state is None:
            state_input_final_state_eval_finalized = _TargetState.target_proto_bootstrap_completed.value.name
        else:
            state_input_final_state_eval_finalized = self.env_ctx._forced_final_state
        return state_input_final_state_eval_finalized


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_input_final_state_eval_finalized_func_start_app(_AbstractCachingStateNode[str]):

    _state_name = staticmethod(lambda: _EnvState.state_input_final_state_eval_finalized.name)

    def _eval_state_once(self) -> _ValueType:
        state_input_final_state_eval_finalized: str
        if self.env_ctx._forced_final_state is None:
            state_input_final_state_eval_finalized = _TargetState.target_venv_activated.value.name
        else:
            state_input_final_state_eval_finalized = self.env_ctx._forced_final_state
        return state_input_final_state_eval_finalized
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_input_final_state_eval_finalized_func_call_lib(_AbstractCachingStateNode[str]):

    _state_name = staticmethod(lambda: _EnvState.state_input_final_state_eval_finalized.name)

    def _eval_state_once(self) -> _ValueType:
        state_input_final_state_eval_finalized: str
        if self.env_ctx._forced_final_state is None:
            state_input_final_state_eval_finalized = _TargetState.target_derived_config_loaded.value.name
        else:
            state_input_final_state_eval_finalized = self.env_ctx._forced_final_state
        return state_input_final_state_eval_finalized


# noinspection PyPep8Naming
class _Factory_state_input_final_state_eval_finalized(_NodeFactory[_StateStride]):

    def create_state_node(self) -> _StateNode[_ValueType]:
        if self.env_ctx._entry_func in [
            _EntryFunc.func_boot_env,
            _EntryFunc.func_run_main,
        ]:
            return _Node_state_input_final_state_eval_finalized_is_app(self.env_ctx)
        elif self.env_ctx._entry_func == _EntryFunc.func_start_app:
            return _Node_state_input_final_state_eval_finalized_func_start_app(self.env_ctx)
        elif self.env_ctx._entry_func == _EntryFunc.func_call_lib:
            return _Node_state_input_final_state_eval_finalized_func_call_lib(self.env_ctx)
        else:
            raise AssertionError(self.env_ctx._entry_func)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_func_boot_env_executed(_AbstractCachingStateNode[bool]):
    """
    This is a special node - it traverses ALL nodes for `_EntryFunc` cases with parsed args.

    BUT: It does not depend on ALL nodes - instead, re-executes the graph with a new target.
    """

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_input_stderr_log_level_handler_configured.name,
            _EnvState.state_input_exec_operation_loaded.name,
            _EnvState.state_input_final_state_eval_finalized.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_func_boot_env_executed.name)

    def _eval_state_once(self) -> _ValueType:
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        state_input_exec_operation_loaded: _ExecOperation = self.eval_parent_state(_EnvState.state_input_exec_operation_loaded.name)
        state_input_final_state_eval_finalized: str = self.eval_parent_state(_EnvState.state_input_final_state_eval_finalized.name)

        state_node: _StateNode = self.env_ctx._state_graph.get_state_node(state_input_final_state_eval_finalized)

        selected_strategy: _RunStrategy
        if state_input_exec_operation_loaded is None:
            raise ValueError(f"exec operation is not defined")
        elif state_input_exec_operation_loaded == _ExecOperation.op_eval:
            selected_strategy = _ExitCodeReporter(self.env_ctx)
            # TODO: FT_77_15_06_50.dynamic_DAG.md:
            #       How does it comply with `_EnvContext._forced_final_state`?
            state_node = self.env_ctx._state_graph.get_state_node(_EnvState.state_effective_conf_data_printed.name)
        elif state_input_exec_operation_loaded == _ExecOperation.op_wrap:
            selected_strategy = _ExitCodeReporter(self.env_ctx)
            state_node = self.env_ctx._state_graph.get_state_node(_EnvState.state_wrap_executed.name)
        elif state_input_exec_operation_loaded == _ExecOperation.op_shell:
            selected_strategy = _ExitCodeReporter(self.env_ctx)
            state_node = self.env_ctx._state_graph.get_state_node(_EnvState.state_shell_executed.name)
        elif state_input_exec_operation_loaded == _ExecOperation.op_start:
            selected_strategy = _ExitCodeReporter(self.env_ctx)
            state_node = self.env_ctx._state_graph.get_state_node(_EnvState.state_start_executed.name)
        elif state_input_exec_operation_loaded in [
            _ExecOperation.op_boot,
            _ExecOperation.op_reset,
        ]:
            selected_strategy = _ExitCodeReporter(self.env_ctx)
        else:
            raise ValueError(f"cannot handle exec operation [{state_input_exec_operation_loaded}]")
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        selected_strategy.execute_strategy(state_node)
        return True


# noinspection PyPep8Naming
@_conditional_factory
class _BaseNode_state_func_start_app_executed(_AbstractCachingStateNode[bool]):

    _state_name = staticmethod(lambda: _EnvState.state_func_start_app_executed.name)

    def _eval_state_once(self) -> _ValueType:
        state_input_final_state_eval_finalized: str = self.eval_parent_state(_EnvState.state_input_final_state_eval_finalized.name)
        state_node: _StateNode = self.env_ctx._state_graph.get_state_node(state_input_final_state_eval_finalized)
        self.env_ctx.eval_state(state_node.state_name)
        return True


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_func_start_app_executed_log_enabled(_BaseNode_state_func_start_app_executed):
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_input_stderr_log_level_handler_configured.name,
            _EnvState.state_input_final_state_eval_finalized.name,
        ]
    )


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_func_start_app_executed_log_disabled(_BaseNode_state_func_start_app_executed):

    _parent_states = staticmethod(lambda: [_EnvState.state_input_final_state_eval_finalized.name])


# noinspection PyPep8Naming
class _Factory_state_func_start_app_executed(_NodeFactory[bool]):

    def create_state_node(self) -> _StateNode[_ValueType]:
        if self.env_ctx._is_log_enabled:
            return _Node_state_func_start_app_executed_log_enabled(self.env_ctx)
        else:
            return _Node_state_func_start_app_executed_log_disabled(self.env_ctx)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
@_conditional_factory
class _BaseNode_state_func_call_lib_executed(_AbstractCachingStateNode[bool]):

    _state_name = staticmethod(lambda: _EnvState.state_func_call_lib_executed.name)

    def _eval_state_once(self) -> _ValueType:
        state_input_final_state_eval_finalized: str = self.eval_parent_state(_EnvState.state_input_final_state_eval_finalized.name)
        state_node: _StateNode = self.env_ctx._state_graph.get_state_node(state_input_final_state_eval_finalized)
        self.env_ctx.eval_state(state_node.state_name)
        return True


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_func_call_lib_executed_log_enabled(_BaseNode_state_func_call_lib_executed):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_input_stderr_log_level_handler_configured.name,
            _EnvState.state_input_final_state_eval_finalized.name,
        ]
    )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_func_call_lib_executed_log_disabled(_BaseNode_state_func_call_lib_executed):

    _parent_states = staticmethod(lambda: [_EnvState.state_input_final_state_eval_finalized.name])


# noinspection PyPep8Naming
class _Factory_state_func_call_lib_executed(_NodeFactory[bool]):

    def create_state_node(self) -> _StateNode[_ValueType]:
        if self.env_ctx._is_log_enabled:
            return _Node_state_func_call_lib_executed_log_enabled(self.env_ctx)
        else:
            return _Node_state_func_call_lib_executed_log_disabled(self.env_ctx)


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_everything_executed_is_app(_AbstractCachingStateNode[bool]):
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_is_app_defined.name,
            _EnvState.state_func_boot_env_executed.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_everything_executed.name)

    def _eval_state_once(self) -> _ValueType:
        state_func_boot_env_executed: bool = self.eval_parent_state(_EnvState.state_func_boot_env_executed.name)
        return state_func_boot_env_executed


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_everything_executed_func_start_app(_AbstractCachingStateNode[bool]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_is_app_defined.name,
            _EnvState.state_input_is_stderr_log_enabled.name,
            _EnvState.state_func_start_app_executed.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_everything_executed.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:
        state_func_start_app_executed: bool = self.eval_parent_state(_EnvState.state_func_start_app_executed.name)
        return state_func_start_app_executed


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_everything_executed_func_call_lib(_AbstractCachingStateNode[bool]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_is_app_defined.name,
            _EnvState.state_input_is_stderr_log_enabled.name,
            _EnvState.state_func_call_lib_executed.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_everything_executed.name)

    def _eval_state_once(self) -> _ValueType:
        state_func_call_lib_executed: bool = self.eval_parent_state(_EnvState.state_func_call_lib_executed.name)
        return state_func_call_lib_executed
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
class _Factory_state_everything_executed(_NodeFactory[_StateStride]):
    """
    This is a special node - it traverses ALL nodes.
    """

    def create_state_node(self) -> _StateNode[_ValueType]:
        if self.env_ctx._entry_func in [
            _EntryFunc.func_boot_env,
            _EntryFunc.func_run_main,
        ]:
            return _Node_state_everything_executed_is_app(self.env_ctx)
        elif self.env_ctx._entry_func == _EntryFunc.func_start_app:
            return _Node_state_everything_executed_func_start_app(self.env_ctx)
        elif self.env_ctx._entry_func == _EntryFunc.func_call_lib:
            return _Node_state_everything_executed_func_call_lib(self.env_ctx)
        else:
            raise AssertionError(self.env_ctx._entry_func)

########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_input_start_id_var_loaded(_AbstractCachingStateNode[str]):

    _state_name = staticmethod(lambda: _EnvState.state_input_start_id_var_loaded.name)

    def _eval_state_once(self) -> _ValueType:
        return os.getenv(
            EnvVar.var_PROTOPRIMER_START_ID.value,
            _get_default_start_id(),
        )


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_input_proto_kernel_file_abs_path_var_loaded(_AbstractCachingStateNode[str]):
    _state_name = staticmethod(lambda: _EnvState.state_input_proto_kernel_file_abs_path_var_loaded.name)

    def _eval_state_once(self) -> _ValueType:
        state_input_proto_kernel_file_abs_path_var_loaded: str | None = os.getenv(
            EnvVar.var_PROTOPRIMER_PROTO_KERNEL.value,
            None,
        )
        if state_input_proto_kernel_file_abs_path_var_loaded is not None:
            if not os.path.isabs(state_input_proto_kernel_file_abs_path_var_loaded):
                raise AssertionError(f"`{EnvVar.var_PROTOPRIMER_PROTO_KERNEL.value}` must specify absolute path")
            if not os.path.isfile(state_input_proto_kernel_file_abs_path_var_loaded):
                raise AssertionError(f"file {state_input_proto_kernel_file_abs_path_var_loaded} is not available")
        return state_input_proto_kernel_file_abs_path_var_loaded
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_stride_py_arbitrary_reached_is_app(_AbstractCachingStateNode[_StateStride]):
    """
    Implements UC_90_98_17_93.run_under_venv.md.
    """

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_input_exec_operation_loaded.name,
            _EnvState.state_input_start_id_var_loaded.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_stride_py_arbitrary_reached.name)

    def _eval_state_once(self) -> _ValueType:

        state_stride_py_arbitrary_reached: _StateStride = _StateStride.stride_py_arbitrary

        state_input_exec_operation_loaded: _ExecOperation = self.eval_parent_state(_EnvState.state_input_exec_operation_loaded.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        if self.env_ctx.has_stride_reached(next_stride=state_stride_py_arbitrary_reached):
            return self.env_ctx.set_max_stride(state_stride_py_arbitrary_reached)

        if (
            (os.environ.get(EnvVar.var_PROTOPRIMER_PROTO_KERNEL.value, None) is not None)
            # TODO: TODO_21_72_88_59.use_factory_to_avoid_running_boot_env_related_states.md:
            # TODO: FT_77_15_06_50.dynamic_DAG.md:
            #       Review and clarify `_ExecOperation.op_start`, `_EnvContext._is_app`, ...
            and state_input_exec_operation_loaded == _ExecOperation.op_start
            #
        ):
            # The only reason for `_EnvState.state_stride_py_arbitrary_reached`
            # is to obtain `proto_kernel` abs path in `_EnvState.state_proto_kernel_file_abs_path_inited`.
            # Skip `python` switching for `_ExecOperation.op_start` as the env var already set:
            return self.env_ctx.set_max_stride(state_stride_py_arbitrary_reached)

        state_input_start_id_var_loaded: str = self.eval_parent_state(_EnvState.state_input_start_id_var_loaded.name)

        _log_python_context(logging.DEBUG)

        # UC_90_98_17_93.run_under_venv.md
        # Switch out of the current `venv` -
        # it might be a wrong one,
        # and even if it is the right one,
        # child states require out of `venv` execution.
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        cleaned_env = os.environ.copy()

        orig_venv_abs_path = cleaned_env.pop(_ConfConstInput.ext_env_var_VIRTUAL_ENV, None)
        orig_PYTHONPATH_value = cleaned_env.pop(_ConfConstInput.ext_env_var_PYTHONPATH, None)
        orig_PATH_value: str = cleaned_env.get(_ConfConstInput.ext_env_var_PATH, "")

        # TODO: TODO_80_28_71_21.review_env_clean_up_after_isolated_mode.md:
        # TODO: Is this (above and below) manual clean-up necessary after we switched to isolated `-I` `python` mode?
        if orig_venv_abs_path is not None:
            # Remove `venv/bin` dir from the `PATH` env var:
            venv_bin_abs_path: str = os.path.join(
                orig_venv_abs_path,
                _ConfConstGeneral.file_rel_path_venv_bin,
            )
            PATH_parts: list[str] = orig_PATH_value.split(os.pathsep)
            cleaned_path_parts = [p for p in PATH_parts if not _is_same_path_text(p, venv_bin_abs_path)]
            cleaned_env[_ConfConstInput.ext_env_var_PATH] = os.pathsep.join(cleaned_path_parts)

        path_to_curr_python = _get_path_to_curr_python()
        path_to_next_python = _get_path_to_base_python()
        return _switch_python(
            curr_python_path=path_to_curr_python,
            next_py_exec=self.env_ctx.set_max_stride(state_stride_py_arbitrary_reached),
            next_python_path=path_to_next_python,
            start_id=state_input_start_id_var_loaded,
            proto_kernel_abs_file_path=None,
            required_environ=cleaned_env,
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_stride_py_arbitrary_reached_not_is_app(_AbstractCachingStateNode[_StateStride]):

    _state_name = staticmethod(lambda: _EnvState.state_stride_py_arbitrary_reached.name)

    def _eval_state_once(self) -> _ValueType:
        # For `func_start_app`: `EnvVar.var_PROTOPRIMER_PROTO_KERNEL` is set (contract),
        # so it does not need to switch to `_StateStride.stride_py_arbitrary` to set it:
        return self.env_ctx.set_max_stride(_StateStride.stride_py_arbitrary)


# noinspection PyPep8Naming
class _Factory_state_stride_py_arbitrary_reached(_NodeFactory[_StateStride]):

    def create_state_node(self) -> _StateNode[_StateStride]:
        if self.env_ctx._is_app:
            return _Node_state_stride_py_arbitrary_reached_is_app(self.env_ctx)
        else:
            return _Node_state_stride_py_arbitrary_reached_not_is_app(self.env_ctx)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_proto_kernel_file_abs_path_inited_func_call_lib(_AbstractCachingStateNode[str]):
    _state_name = staticmethod(lambda: _EnvState.state_proto_kernel_file_abs_path_inited.name)

    def _eval_state_once(self) -> _ValueType:
        proto_kernel_abs_path: str | None
        if self.env_ctx._forced_proto_kernel_abs_path is None:
            proto_kernel_abs_path = get_proto_kernel_abs_path()
        else:
            proto_kernel_abs_path = self.env_ctx._forced_proto_kernel_abs_path

        if proto_kernel_abs_path is None:
            raise AssertionError(f"`proto_kernel_abs_path` [{proto_kernel_abs_path}] is not set")
        if not os.path.isfile(proto_kernel_abs_path):
            raise AssertionError(f"`proto_kernel_abs_path` [{proto_kernel_abs_path}] is not a file")
        _assert_proto_kernel_is_stand_alone(proto_kernel_abs_path)
        return proto_kernel_abs_path

########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_proto_kernel_file_abs_path_inited_not_func_call_lib(_AbstractCachingStateNode[str]):
    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_input_proto_kernel_file_abs_path_var_loaded.name,
            _EnvState.state_stride_py_arbitrary_reached.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_proto_kernel_file_abs_path_inited.name)

    def _eval_state_once(self) -> _ValueType:

        state_input_proto_kernel_file_abs_path_var_loaded: str | None = self.eval_parent_state(_EnvState.state_input_proto_kernel_file_abs_path_var_loaded.name)

        assert self.env_ctx.get_stride().value >= _StateStride.stride_py_arbitrary.value

        state_proto_kernel_file_abs_path_inited: str
        if self.env_ctx.get_stride().value >= _StateStride.stride_py_venv.value:
            if state_input_proto_kernel_file_abs_path_var_loaded is None:
                raise AssertionError(f"`{EnvVar.var_PROTOPRIMER_PROTO_KERNEL.value}` is not specified at `{self.env_ctx.get_stride().name}` [{self.env_ctx.get_stride()}]")
            # rely on the path given in the `EnvVar.var_PROTOPRIMER_PROTO_KERNEL` env var:
            state_proto_kernel_file_abs_path_inited = state_input_proto_kernel_file_abs_path_var_loaded
        else:
            _log_python_context()
            if os.environ.get(EnvVar.var_PROTOPRIMER_MOCKED_RESTART.value, None) is None:
                if self.env_ctx._is_app:
                    if self.env_ctx.get_stride().value == _StateStride.stride_py_arbitrary.value:
                        state_proto_kernel_file_abs_path_inited = os.path.abspath(__file__)
                    else:
                        # Anything except `_StateStride.stride_py_arbitrary`
                        # relies on `EnvVar.var_PROTOPRIMER_PROTO_KERNEL`:
                        assert state_input_proto_kernel_file_abs_path_var_loaded is not None
                        state_proto_kernel_file_abs_path_inited = state_input_proto_kernel_file_abs_path_var_loaded
                        assert self.env_ctx.get_stride().value < _StateStride.stride_py_venv.value
                        if self.env_ctx.get_stride().value > _StateStride.stride_py_unknown.value:
                            # NOTE: Even `_StateStride.stride_py_required` may
                            #       have `py_exec` in `venv` (not the dedicated, just current):
                            if self.env_ctx.get_stride().value != _StateStride.stride_py_required.value:
                                assert not _is_venv()
                            else:
                                if _is_venv():
                                    _logger.warning(f"`sys.executable` [{sys.executable}] for [{_StateStride.stride_py_required.name}] evaluated from config should ideally be outside `venv`")
                else:
                    # Rely only on the `EnvVar.var_PROTOPRIMER_PROTO_KERNEL` env var:
                    assert state_input_proto_kernel_file_abs_path_var_loaded is not None
                    state_proto_kernel_file_abs_path_inited = state_input_proto_kernel_file_abs_path_var_loaded
            else:
                # `EnvVar.var_PROTOPRIMER_MOCKED_RESTART`: rely on the path
                # given in the `EnvVar.var_PROTOPRIMER_PROTO_KERNEL` env var:
                assert state_input_proto_kernel_file_abs_path_var_loaded is not None
                state_proto_kernel_file_abs_path_inited = state_input_proto_kernel_file_abs_path_var_loaded
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        assert os.path.isabs(state_proto_kernel_file_abs_path_inited)
        _assert_proto_kernel_is_stand_alone(state_proto_kernel_file_abs_path_inited)
        return state_proto_kernel_file_abs_path_inited


# noinspection PyPep8Naming
class _Factory_state_proto_kernel_file_abs_path_inited(_NodeFactory[_StateStride]):

    def create_state_node(self) -> _StateNode[_ValueType]:
        if self.env_ctx._entry_func == _EntryFunc.func_call_lib:
            return _Node_state_proto_kernel_file_abs_path_inited_func_call_lib(self.env_ctx)
        else:
            return _Node_state_proto_kernel_file_abs_path_inited_not_func_call_lib(self.env_ctx)


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_wrap_executed(_AbstractCachingStateNode[int]):
    """
    UC_71_59_90_97.generated_entry_script.md
    """
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_args_parsed.name,
            _EnvState.state_proto_kernel_file_abs_path_inited.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_wrap_executed.name)

    def _eval_state_once(self) -> _ValueType:

        state_args_parsed: argparse.Namespace = self.eval_parent_state(_EnvState.state_args_parsed.name)

        entry_func: str = getattr(state_args_parsed, _ParsedArg.name_entry_func.value)
        entry_script_path_arg: str = getattr(state_args_parsed, _ParsedArg.name_entry_script_path.value)
        main_func: str = getattr(state_args_parsed, _ParsedArg.name_main_func.value) or _ConfConstGeneral.default_proto_main

        (
            module_name,
            func_name,
        ) = _parse_main_func(
            main_func,
            allow_default_proto_main=(entry_func == _EntryFunc.func_boot_env.value),
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        proto_kernel_abs_path: str = self.eval_parent_state(_EnvState.state_proto_kernel_file_abs_path_inited.name)
        proto_kernel_dir_abs_path: str = os.path.dirname(proto_kernel_abs_path)

        entry_script_abs_path: str = os.path.normpath(
            os.path.join(
                proto_kernel_dir_abs_path,
                entry_script_path_arg,
            )
        )

        entry_script_content: str = _generate_entry_script_content(
            entry_func,
            proto_kernel_abs_path,
            entry_script_abs_path,
            module_name,
            func_name,
        )

        existing_entry_script_content: str | None = None
        if os.path.isfile(entry_script_abs_path):
            existing_entry_script_content = _read_text_file(entry_script_abs_path)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        entry_script_content = _merge_entry_script_content(
            existing_entry_script_content,
            entry_script_content,
        )

        _write_text_file(
            file_path=entry_script_abs_path,
            file_data=entry_script_content,
        )

        entry_script_stat = os.stat(entry_script_abs_path)
        os.chmod(
            entry_script_abs_path,
            entry_script_stat.st_mode | stat.S_IXUSR,
        )

        return 0


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_primer_conf_file_abs_path_inited(_AbstractCachingStateNode[str]):
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _parent_states = staticmethod(lambda: [_EnvState.state_proto_kernel_file_abs_path_inited.name])
    _state_name = staticmethod(lambda: _EnvState.state_primer_conf_file_abs_path_inited.name)

    def _eval_state_once(self) -> _ValueType:
        """
        Select the conf file name from a list of candidate basenames (whichever is found first).
        """
        state_proto_kernel_file_abs_path_inited = self.eval_parent_state(_EnvState.state_proto_kernel_file_abs_path_inited.name)

        proto_kernel_dir_abs_path: str = os.path.dirname(state_proto_kernel_file_abs_path_inited)

        candidate_basenames = []
        conf_basename_from_env = os.environ.get(EnvVar.var_PROTOPRIMER_CONF_BASENAME.value, None)
        if conf_basename_from_env is not None:
            if not os.path.exists(os.path.join(proto_kernel_dir_abs_path, conf_basename_from_env)):
                _logger.warning(f"`{EnvVar.var_PROTOPRIMER_CONF_BASENAME.value}` value [{conf_basename_from_env}] is not found in [{proto_kernel_dir_abs_path}]")
            candidate_basenames.append(conf_basename_from_env)

        candidate_basenames.extend(
            [
                f"{pathlib.Path(sys.argv[0]).stem}.{_ConfConstInput.conf_file_ext}",
                f"{pathlib.Path(state_proto_kernel_file_abs_path_inited).stem}.{_ConfConstInput.conf_file_ext}",
                _ConfConstInput.default_file_basename_conf_primer,
            ]
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        for candidate_basename in candidate_basenames:
            candidate_conf_file_abs_path = os.path.join(
                proto_kernel_dir_abs_path,
                candidate_basename,
            )
            _logger.debug(f"candidate conf file name: {candidate_conf_file_abs_path}")
            if os.path.exists(candidate_conf_file_abs_path):
                return candidate_conf_file_abs_path

        # Use `_ConfConstInput.default_file_basename_conf_primer` even if not found
        # because it names conf files for other `_ConfLeap.*`:
        return os.path.join(
            proto_kernel_dir_abs_path,
            _ConfConstInput.default_file_basename_conf_primer,
        )


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_primer_conf_file_data_loaded(_AbstractCachingStateNode[dict]):
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_print_conf_finalized.name,
            _EnvState.state_proto_kernel_file_abs_path_inited.name,
            _EnvState.state_primer_conf_file_abs_path_inited.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_primer_conf_file_data_loaded.name)

    def _eval_state_once(self) -> _ValueType:
        state_print_conf_finalized: bool = self.eval_parent_state(_EnvState.state_print_conf_finalized.name)
        state_proto_kernel_file_abs_path_inited: str = self.eval_parent_state(_EnvState.state_proto_kernel_file_abs_path_inited.name)
        state_primer_conf_file_abs_path_inited: str = self.eval_parent_state(_EnvState.state_primer_conf_file_abs_path_inited.name)

        file_data: dict
        if os.path.exists(state_primer_conf_file_abs_path_inited):
            file_data = _read_json_file(state_primer_conf_file_abs_path_inited)
        else:
            # TODO: TODO_99_29_89_80.warn_only_when_conf_is_required.md:
            # TODO: Be able to detect min scenario and avoid warning:
            _warn_once_at_state_stride(
                _missing_conf_file_message(state_primer_conf_file_abs_path_inited),
                self.env_ctx.get_stride(),
            )
            file_data = {}
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        if _can_print_effective_config(self, state_print_conf_finalized):

            # Print `_ConfLeap.leap_input` data together:
            # ===
            # `_ConfLeap.leap_input`:
            print(
                json.dumps(
                    {
                        _ConfLeap.leap_input.name: {
                            _EnvState.state_proto_kernel_file_abs_path_inited.name: state_proto_kernel_file_abs_path_inited,
                            _EnvState.state_primer_conf_file_abs_path_inited.name: state_primer_conf_file_abs_path_inited,
                        }
                    },
                    indent=4,
                )
            )

            # ===
            # `_ConfLeap.leap_primer`:
            print(
                json.dumps(
                    {
                        _ConfLeap.leap_primer.name: file_data,
                    },
                    indent=4,
                )
            )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        return file_data


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_ref_root_dir_abs_path_inited(_AbstractCachingStateNode[str]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_proto_kernel_file_abs_path_inited.name,
            _EnvState.state_primer_conf_file_data_loaded.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_ref_root_dir_abs_path_inited.name)

    def _eval_state_once(self) -> _ValueType:
        state_proto_kernel_file_abs_path_inited = self.eval_parent_state(_EnvState.state_proto_kernel_file_abs_path_inited.name)

        proto_kernel_dir_abs_path: str = os.path.dirname(state_proto_kernel_file_abs_path_inited)

        state_primer_conf_file_data_loaded: dict = self.eval_parent_state(_EnvState.state_primer_conf_file_data_loaded.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        field_client_dir_rel_path: str | None = state_primer_conf_file_data_loaded.get(ConfField.field_ref_root_dir_rel_path.value, None)

        state_ref_root_dir_abs_path_inited: str
        if field_client_dir_rel_path is None:
            _warn_once_at_state_stride(
                f"Field `{ConfField.field_ref_root_dir_rel_path.value}` is [{field_client_dir_rel_path}] - use [{_ExecOperation.op_eval.value}] exec operation for description.",
                self.env_ctx.get_stride(),
            )
            state_ref_root_dir_abs_path_inited = proto_kernel_dir_abs_path
        else:
            state_ref_root_dir_abs_path_inited = os.path.join(
                proto_kernel_dir_abs_path,
                field_client_dir_rel_path,
            )

        state_ref_root_dir_abs_path_inited = os.path.normpath(state_ref_root_dir_abs_path_inited)

        assert os.path.isabs(state_ref_root_dir_abs_path_inited)
        return state_ref_root_dir_abs_path_inited

########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_global_conf_dir_abs_path_inited(_AbstractCachingStateNode[str]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_primer_conf_file_data_loaded.name,
            _EnvState.state_ref_root_dir_abs_path_inited.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_global_conf_dir_abs_path_inited.name)

    def _eval_state_once(self) -> _ValueType:

        state_ref_root_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_ref_root_dir_abs_path_inited.name)

        state_primer_conf_file_data_loaded: dict = self.eval_parent_state(_EnvState.state_primer_conf_file_data_loaded.name)

        field_client_config_dir_rel_path: str | None = state_primer_conf_file_data_loaded.get(ConfField.field_global_conf_dir_rel_path.value, None)

        state_global_conf_dir_abs_path_inited: str | None
        if field_client_config_dir_rel_path is None:
            # FT_59_95_81_63.tree_shape.md:
            # Not configured => no separate global config dir (min leaps shape):
            state_global_conf_dir_abs_path_inited = state_ref_root_dir_abs_path_inited
        else:
            state_global_conf_dir_abs_path_inited = os.path.join(
                state_ref_root_dir_abs_path_inited,
                field_client_config_dir_rel_path,
            )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        return state_global_conf_dir_abs_path_inited


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_global_conf_file_abs_path_inited(_AbstractCachingStateNode[str]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_primer_conf_file_abs_path_inited.name,
            _EnvState.state_global_conf_dir_abs_path_inited.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_global_conf_file_abs_path_inited.name)

    def _eval_state_once(self) -> _ValueType:

        state_primer_conf_file_abs_path_inited: str = self.eval_parent_state(_EnvState.state_primer_conf_file_abs_path_inited.name)
        conf_file_base_name = os.path.basename(state_primer_conf_file_abs_path_inited)

        state_global_conf_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_global_conf_dir_abs_path_inited.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        state_global_conf_file_abs_path_inited: str = os.path.join(
            state_global_conf_dir_abs_path_inited,
            conf_file_base_name,
        )

        return state_global_conf_file_abs_path_inited


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_client_conf_file_data_loaded(_AbstractCachingStateNode[dict]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_print_conf_finalized.name,
            _EnvState.state_global_conf_file_abs_path_inited.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_client_conf_file_data_loaded.name)

    def _eval_state_once(self) -> _ValueType:
        state_print_conf_finalized: bool = self.eval_parent_state(_EnvState.state_print_conf_finalized.name)
        state_global_conf_file_abs_path_inited: str = self.eval_parent_state(_EnvState.state_global_conf_file_abs_path_inited.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        file_data: dict
        if os.path.exists(state_global_conf_file_abs_path_inited):
            file_data = _read_json_file(state_global_conf_file_abs_path_inited)
        else:
            # TODO: TODO_99_29_89_80.warn_only_when_conf_is_required.md:
            # TODO: Be able to detect min scenario and avoid warning:
            _warn_once_at_state_stride(
                _missing_conf_file_message(state_global_conf_file_abs_path_inited),
                self.env_ctx.get_stride(),
            )
            file_data = {}

        if _can_print_effective_config(self, state_print_conf_finalized):
            print(
                json.dumps(
                    {
                        _ConfLeap.leap_client.name: file_data,
                    },
                    indent=4,
                )
            )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        return file_data


def _compose_env_dir_abs_path(
    env_dir_any_path: str,
    ref_root_dir_abs_path: str,
) -> str:
    """
    Determine the env dir abs path by trying the path it is relative to.

    *   If the input path is already absolute, return as is.
    *   Use ref root as the base first.
    *   Use curr dir as the base last.
    """

    if os.path.isabs(env_dir_any_path):
        return env_dir_any_path
    else:
        for base_dir_abs_path in [
            ref_root_dir_abs_path,
            os.getcwd(),
        ]:
            abs_path = os.path.join(
                base_dir_abs_path,
                env_dir_any_path,
            )
            if os.path.isdir(abs_path):
                return abs_path
        raise AssertionError(f"`{_PathName.path_selected_env.value}` [{env_dir_any_path}] is relative to neither `{_PathName.path_ref_root.value}` [{ref_root_dir_abs_path}] nor curr dir [{os.getcwd()}].")
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _compose_env_dir_rel_path(
    env_dir_any_path: str,
    ref_root_dir_abs_path: str,
) -> str:
    """
    Convert any env dir path into the normalized path relative to `ref_root` (the dir must exist under `ref_root`).
    """

    env_dir_abs_path: str = _compose_env_dir_abs_path(env_dir_any_path, ref_root_dir_abs_path)

    if not os.path.isdir(env_dir_abs_path):
        raise AssertionError(f"`{_PathName.path_selected_env.value}` [{env_dir_abs_path}] must be a dir.")

    if not _is_sub_path(
        env_dir_abs_path,
        ref_root_dir_abs_path,
    ):
        raise AssertionError(f"`{_PathName.path_selected_env.value}` [{env_dir_abs_path}] is not under `{_EnvState.state_ref_root_dir_abs_path_inited.name}` [{ref_root_dir_abs_path}].")

    env_dir_rel_path: str = os.path.normpath(
        _rel_path(
            env_dir_abs_path,
            ref_root_dir_abs_path,
        )
    )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    assert ".." not in pathlib.Path(env_dir_rel_path).parts

    return env_dir_rel_path


# noinspection PyPep8Naming
@_conditional_factory
class _BaseNode_state_selected_env_dir_rel_path(_AbstractCachingStateNode[str]):
    """
    Implements: FT_03_31_63_70.environment_selection.md

    The default env is not a part of the selection (see `_BaseNode_state_local_conf_dir_abs_path_inited`).
    """

    def _eval_state_once(self) -> _ValueType:

        env_conf_dir_any_path: str | None = self._select_env_conf_dir_any_path()
        if env_conf_dir_any_path is None:
            return None

        state_ref_root_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_ref_root_dir_abs_path_inited.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        return _compose_env_dir_rel_path(
            env_conf_dir_any_path,
            state_ref_root_dir_abs_path_inited,
        )

    def _select_env_conf_dir_any_path(self) -> str | None:
        raise NotImplementedError()


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_selected_env_dir_rel_path_inited_is_app(_BaseNode_state_selected_env_dir_rel_path):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_args_parsed.name,
            _EnvState.state_ref_root_dir_abs_path_inited.name,
            _EnvState.state_client_conf_file_data_loaded.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_selected_env_dir_rel_path_inited.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _select_env_conf_dir_any_path(self) -> str | None:
        state_args_parsed: argparse.Namespace = self.eval_parent_state(_EnvState.state_args_parsed.name)
        env_conf_dir_any_path: str | None = getattr(
            state_args_parsed,
            _ParsedArg.name_selected_env_dir.value,
            None,
        )
        if env_conf_dir_any_path is not None:
            return env_conf_dir_any_path

        # No `--env` arg: delegate to the env selector (if configured):
        state_client_conf_file_data_loaded: dict = self.eval_parent_state(_EnvState.state_client_conf_file_data_loaded.name)
        env_selector_file_rel_path: str | None = state_client_conf_file_data_loaded.get(ConfField.field_env_selector_file_rel_path.value, None)
        if env_selector_file_rel_path is None:
            return None
        state_ref_root_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_ref_root_dir_abs_path_inited.name)
        return _select_env_dir_rel_path(
            os.path.join(
                state_ref_root_dir_abs_path_inited,
                env_selector_file_rel_path,
            )
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_selected_env_dir_rel_path_inited_not_is_app(_BaseNode_state_selected_env_dir_rel_path):

    _state_name = staticmethod(lambda: _EnvState.state_selected_env_dir_rel_path_inited.name)

    def _select_env_conf_dir_any_path(self) -> str | None:
        return None


# noinspection PyPep8Naming
class _Factory_state_selected_env_dir_rel_path_inited(_NodeFactory[_StateStride]):

    def create_state_node(self) -> _StateNode[_ValueType]:
        if self.env_ctx._is_app:
            return _Node_state_selected_env_dir_rel_path_inited_is_app(self.env_ctx)
        else:
            return _Node_state_selected_env_dir_rel_path_inited_not_is_app(self.env_ctx)

########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
def _compose_local_conf_pointer_abs_path(
    ref_root_dir_abs_path: str,
    client_conf_file_data: dict,
) -> str | None:
    """
    Compose the abs path of the `local_env_pointer` file itself (not the dir it points to).

    Returns `None` if the pointer is not configured (there is nothing to persist the env in).
    """
    client_env_conf_pointer_rel_path: str | None = client_conf_file_data.get(ConfField.field_local_conf_pointer_rel_path.value, None)
    if client_env_conf_pointer_rel_path is None:
        return None
    if os.path.isabs(client_env_conf_pointer_rel_path):
        raise AssertionError(f"Field `{ConfField.field_local_conf_pointer_rel_path.value}` cannot be absolute [{client_env_conf_pointer_rel_path}]")
    return os.path.join(
        ref_root_dir_abs_path,
        client_env_conf_pointer_rel_path,
    )


def _read_local_env_pointer_text(pointer_abs_path: str) -> str:
    """
    Read the content of the `local_env_pointer` file as is (stripped): it must be a regular file (a symlink is not supported).
    """
    if os.path.islink(pointer_abs_path) or not os.path.isfile(pointer_abs_path):
        raise AssertionError(f"The entry [{pointer_abs_path}] is not a file.")
    try:
        return _read_text_file(pointer_abs_path).strip()
    except (OSError, UnicodeDecodeError) as e:
        raise AssertionError(f"Cannot read the file [{pointer_abs_path}]: {e}") from e
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _read_local_env_dir_rel_path(
    ref_root_dir_abs_path: str,
    pointer_abs_path: str,
) -> str:
    """
    Read and validate the normalized env dir path relative to `ref_root` from the `local_env_pointer` file.
    """
    pointer_text: str = _read_local_env_pointer_text(pointer_abs_path)
    if not pointer_text or len(pointer_text.splitlines()) != 1:
        raise AssertionError(f"The file [{pointer_abs_path}] must contain a single line with a path to the env dir.")
    if os.path.isabs(pointer_text):
        raise AssertionError(f"The file [{pointer_abs_path}] must contain a path relative to `{_EnvState.state_ref_root_dir_abs_path_inited.name}`: [{pointer_text}]")
    env_dir_rel_path: str = os.path.normpath(pointer_text)
    env_dir_abs_path: str = os.path.join(ref_root_dir_abs_path, env_dir_rel_path)
    if not os.path.isdir(env_dir_abs_path):
        raise AssertionError(f"The file [{pointer_abs_path}] points to [{env_dir_rel_path}] which is not a dir [{env_dir_abs_path}].")
    return env_dir_rel_path


def _write_local_env_pointer(
    pointer_abs_path: str,
    env_dir_rel_path: str,
) -> None:
    _write_text_file(pointer_abs_path, f"{env_dir_rel_path}{_ConfConstGeneral.text_eol}")
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
@_conditional_factory
class _BaseNode_state_local_conf_dir_abs_path_inited(_AbstractCachingStateNode[str]):
    """
    The state value is the abs path of the env config dir.

    Subclasses differ by how they treat the persisted pointer file (selected via `_Factory_*` by `_ExecOperation`).

    FT_03_31_63_70.environment_selection.md
    """

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_ref_root_dir_abs_path_inited.name,
            _EnvState.state_global_conf_dir_abs_path_inited.name,
            _EnvState.state_client_conf_file_data_loaded.name,
            _EnvState.state_selected_env_dir_rel_path_inited.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_local_conf_dir_abs_path_inited.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:

        state_ref_root_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_ref_root_dir_abs_path_inited.name)
        state_client_conf_file_data_loaded: dict = self.eval_parent_state(_EnvState.state_client_conf_file_data_loaded.name)
        state_selected_env_dir_rel_path_inited: str | None = self.eval_parent_state(_EnvState.state_selected_env_dir_rel_path_inited.name)

        pointer_abs_path: str | None = _compose_local_conf_pointer_abs_path(
            state_ref_root_dir_abs_path_inited,
            state_client_conf_file_data_loaded,
        )

        if state_selected_env_dir_rel_path_inited is not None:
            return self._eval_env_dir_abs_path(
                state_ref_root_dir_abs_path_inited,
                state_selected_env_dir_rel_path_inited,
                pointer_abs_path,
            )

        # Nothing is selected - the persisted env is the only choice:
        if pointer_abs_path is not None and os.path.lexists(pointer_abs_path):
            return self._compose_selected_env_dir_abs_path(
                state_ref_root_dir_abs_path_inited,
                _read_local_env_dir_rel_path(state_ref_root_dir_abs_path_inited, pointer_abs_path),
            )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        # Nothing is persisted - fall back to the default:
        field_default_env_dir_rel_path: str | None = state_client_conf_file_data_loaded.get(ConfField.field_default_env_dir_rel_path.value, None)
        if field_default_env_dir_rel_path is None:
            return self.eval_parent_state(_EnvState.state_global_conf_dir_abs_path_inited.name)
        if os.path.isabs(field_default_env_dir_rel_path):
            # Disable wrong complain about `.value`:
            # noinspection PyUnresolvedReferences
            raise AssertionError(f"Field `{ConfField.field_default_env_dir_rel_path.value}` must be a relative path.")
        return self._eval_env_dir_abs_path(
            state_ref_root_dir_abs_path_inited,
            _compose_env_dir_rel_path(
                field_default_env_dir_rel_path,
                state_ref_root_dir_abs_path_inited,
            ),
            pointer_abs_path,
        )

    def _eval_env_dir_abs_path(
        self,
        ref_root_dir_abs_path: str,
        selected_env_dir_rel_path: str,
        pointer_abs_path: str | None,
    ) -> str:
        raise NotImplementedError()
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    @staticmethod
    def _compose_selected_env_dir_abs_path(
        ref_root_dir_abs_path: str,
        selected_env_dir_rel_path: str,
    ) -> str:
        return os.path.normpath(
            os.path.join(
                ref_root_dir_abs_path,
                selected_env_dir_rel_path,
            )
        )


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_local_conf_dir_abs_path_inited_read(_BaseNode_state_local_conf_dir_abs_path_inited):
    """
    Used by all `_ExecOperation`-s which only read the persisted env (never create the pointer):
    a mismatch between the persisted and the selected env is a failure.
    """
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _creates_pointer_if_missing: bool = False

    def _eval_env_dir_abs_path(
        self,
        ref_root_dir_abs_path: str,
        selected_env_dir_rel_path: str,
        pointer_abs_path: str | None,
    ) -> str:
        if pointer_abs_path is None:
            return self._compose_selected_env_dir_abs_path(ref_root_dir_abs_path, selected_env_dir_rel_path)

        if os.path.lexists(pointer_abs_path):
            persisted_env_dir_rel_path: str = _read_local_env_dir_rel_path(ref_root_dir_abs_path, pointer_abs_path)
            if self.env_ctx._is_app and persisted_env_dir_rel_path != selected_env_dir_rel_path:
                raise AssertionError(f"The file [{pointer_abs_path}] content [{persisted_env_dir_rel_path}] is not the same as the provided path [{selected_env_dir_rel_path}].")
            return self._compose_selected_env_dir_abs_path(ref_root_dir_abs_path, persisted_env_dir_rel_path)

        if self._creates_pointer_if_missing:
            _write_local_env_pointer(pointer_abs_path, selected_env_dir_rel_path)
        return self._compose_selected_env_dir_abs_path(ref_root_dir_abs_path, selected_env_dir_rel_path)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_local_conf_dir_abs_path_inited_boot(_Node_state_local_conf_dir_abs_path_inited_read):
    """
    Used by `_ExecOperation.op_boot`: same as reading, but selects (writes) the env if it is not persisted yet.
    """

    _creates_pointer_if_missing: bool = True


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_local_conf_dir_abs_path_inited_reset(_BaseNode_state_local_conf_dir_abs_path_inited):
    """
    Used by `_ExecOperation.op_reset`: selects the env any time (overwrites the persisted env on a mismatch).
    """

    def _eval_env_dir_abs_path(
        self,
        ref_root_dir_abs_path: str,
        selected_env_dir_rel_path: str,
        pointer_abs_path: str | None,
    ) -> str:
        if pointer_abs_path is not None:
            if os.path.lexists(pointer_abs_path):
                # Never overwrite anything but a file (the content is not validated: it is being replaced):
                persisted_text: str = _read_local_env_pointer_text(pointer_abs_path)
                if persisted_text != selected_env_dir_rel_path:
                    _logger.info(f"overwriting file [{pointer_abs_path}] content [{persisted_text}] with [{selected_env_dir_rel_path}]")
                    _write_local_env_pointer(pointer_abs_path, selected_env_dir_rel_path)
            else:
                _write_local_env_pointer(pointer_abs_path, selected_env_dir_rel_path)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        return self._compose_selected_env_dir_abs_path(ref_root_dir_abs_path, selected_env_dir_rel_path)


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_local_conf_dir_abs_path_inited_eval(_BaseNode_state_local_conf_dir_abs_path_inited):
    """
    Used by `_ExecOperation.op_eval`: a selected (or default) env overrides the persisted pointer (never read or written).
    """

    def _eval_env_dir_abs_path(
        self,
        ref_root_dir_abs_path: str,
        selected_env_dir_rel_path: str,
        pointer_abs_path: str | None,
    ) -> str:
        return self._compose_selected_env_dir_abs_path(ref_root_dir_abs_path, selected_env_dir_rel_path)


# noinspection PyPep8Naming
class _Factory_state_local_conf_dir_abs_path_inited(_NodeFactory[str]):
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def create_state_node(self) -> _StateNode[_ValueType]:
        # NOTE: `_exec_operation` is set when `_EnvState.state_input_exec_operation_loaded` is evaluated
        #       (`None` for `_EntryFunc.func_call_lib`):
        if self.env_ctx._exec_operation == _ExecOperation.op_eval:
            return _Node_state_local_conf_dir_abs_path_inited_eval(self.env_ctx)
        elif self.env_ctx._exec_operation == _ExecOperation.op_reset:
            return _Node_state_local_conf_dir_abs_path_inited_reset(self.env_ctx)
        elif self.env_ctx._exec_operation == _ExecOperation.op_boot:
            return _Node_state_local_conf_dir_abs_path_inited_boot(self.env_ctx)
        else:
            return _Node_state_local_conf_dir_abs_path_inited_read(self.env_ctx)


# noinspection PyPep8Naming
@_conditional_factory
class _BaseNode_state_local_conf_file_abs_path_inited(_AbstractCachingStateNode[str]):

    _state_name = staticmethod(lambda: _EnvState.state_local_conf_file_abs_path_inited.name)

    def _eval_state_once(self) -> _ValueType:
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        state_primer_conf_file_abs_path_inited: str = self.eval_parent_state(_EnvState.state_primer_conf_file_abs_path_inited.name)
        conf_file_base_name = os.path.basename(state_primer_conf_file_abs_path_inited)

        state_local_conf_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        state_local_conf_file_abs_path_inited = os.path.join(
            state_local_conf_dir_abs_path_inited,
            conf_file_base_name,
        )

        return state_local_conf_file_abs_path_inited


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_local_conf_file_abs_path_inited_is_app(_BaseNode_state_local_conf_file_abs_path_inited):

    _parent_states = staticmethod(
        lambda: [
            # Must precede the pointer state: the exec operation decides which `Node` that state gets:
            _EnvState.state_input_exec_operation_loaded.name,
            _EnvState.state_primer_conf_file_abs_path_inited.name,
            _EnvState.state_local_conf_dir_abs_path_inited.name,
        ]
    )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_local_conf_file_abs_path_inited_not_is_app(_BaseNode_state_local_conf_file_abs_path_inited):
    """
    `FT_77_15_06_50.dynamic_DAG.md`: CLI args (and the exec operation) are not processed outside of `_is_app`.
    """

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_primer_conf_file_abs_path_inited.name,
            _EnvState.state_local_conf_dir_abs_path_inited.name,
        ]
    )


# noinspection PyPep8Naming
class _Factory_state_local_conf_file_abs_path_inited(_NodeFactory[str]):

    def create_state_node(self) -> _StateNode[_ValueType]:
        if self.env_ctx._is_app:
            return _Node_state_local_conf_file_abs_path_inited_is_app(self.env_ctx)
        else:
            return _Node_state_local_conf_file_abs_path_inited_not_is_app(self.env_ctx)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_env_conf_file_data_loaded(_AbstractCachingStateNode[dict]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_print_conf_finalized.name,
            _EnvState.state_local_conf_file_abs_path_inited.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_env_conf_file_data_loaded.name)

    def _eval_state_once(self) -> _ValueType:
        state_print_conf_finalized: bool = self.eval_parent_state(_EnvState.state_print_conf_finalized.name)
        state_local_conf_file_abs_path_inited: str = self.eval_parent_state(_EnvState.state_local_conf_file_abs_path_inited.name)

        file_data: dict
        if os.path.exists(state_local_conf_file_abs_path_inited):
            file_data = _read_json_file(state_local_conf_file_abs_path_inited)
        else:
            # TODO: TODO_99_29_89_80.warn_only_when_conf_is_required.md:
            # TODO: Be able to detect min scenario and avoid warning:
            # TODO: Still warn when required for some fields:
            # noinspection PyUnreachableCode
            if False:
                _warn_once_at_state_stride(
                    _missing_conf_file_message(state_local_conf_file_abs_path_inited),
                    self.env_ctx.get_stride(),
                )
            file_data = {}
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        if _can_print_effective_config(self, state_print_conf_finalized):
            print(
                json.dumps(
                    {
                        _ConfLeap.leap_env.name: file_data,
                    },
                    indent=4,
                )
            )

        return file_data


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_required_python_version_inited(_AbstractOverriddenFieldCachingStateNode[str]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_ref_root_dir_abs_path_inited.name,
            _EnvState.state_client_conf_file_data_loaded.name,
            _EnvState.state_env_conf_file_data_loaded.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_required_python_version_inited.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:
        state_required_python_version_inited: str | None = self._get_overridden_value_or_default(
            ConfField.field_required_python_version.value,
            None,
        )

        state_ref_root_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_ref_root_dir_abs_path_inited.name)

        if state_required_python_version_inited is None:
            python_version_file_abs_path: str | None = _find_python_version_file(state_ref_root_dir_abs_path_inited)
            if python_version_file_abs_path is None:
                raise AssertionError(f"Both field [{ConfField.field_required_python_version.name}] value is [{state_required_python_version_inited}] and no file [{_ConfConstGeneral.python_version_file_basename}] found walking up from [{state_ref_root_dir_abs_path_inited}] dir.")
            _logger.info(f"Using file [{python_version_file_abs_path}] as field [{ConfField.field_required_python_version.name}] value is [{state_required_python_version_inited}].")
            state_required_python_version_inited = _read_text_file(python_version_file_abs_path).strip()

        assert state_required_python_version_inited is not None
        _logger.debug(f"raw `state_required_python_version_inited` [{state_required_python_version_inited}]")

        # validate:
        _parse_python_version(state_required_python_version_inited)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        return state_required_python_version_inited


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_python_selector_file_abs_path_inited(_AbstractOverriddenFieldCachingStateNode[str]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_ref_root_dir_abs_path_inited.name,
            _EnvState.state_client_conf_file_data_loaded.name,
            _EnvState.state_env_conf_file_data_loaded.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_python_selector_file_abs_path_inited.name)

    def _eval_state_once(self) -> _ValueType:

        python_selector_file_rel_path: str | None = self._get_overridden_value_or_default(
            ConfField.field_python_selector_file_rel_path.value,
            None,
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        state_python_selector_file_abs_path_inited: str | None
        if python_selector_file_rel_path is not None:
            state_ref_root_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_ref_root_dir_abs_path_inited.name)
            state_python_selector_file_abs_path_inited = os.path.join(
                state_ref_root_dir_abs_path_inited,
                python_selector_file_rel_path,
            )
        else:
            state_python_selector_file_abs_path_inited = None

        return state_python_selector_file_abs_path_inited


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_selected_python_file_abs_path_inited(_AbstractCachingStateNode[str]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_ref_root_dir_abs_path_inited.name,
            _EnvState.state_client_conf_file_data_loaded.name,
            _EnvState.state_required_python_version_inited.name,
            _EnvState.state_python_selector_file_abs_path_inited.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_selected_python_file_abs_path_inited.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:

        state_python_selector_file_abs_path_inited: str | None = self.eval_parent_state(_EnvState.state_python_selector_file_abs_path_inited.name)

        state_required_python_version_inited: str = self.eval_parent_state(_EnvState.state_required_python_version_inited.name)

        required_python_version: tuple[int, int, int] = _parse_python_version(state_required_python_version_inited)

        state_selected_python_file_abs_path_inited: str | None = _probe_python_file_abs_path(
            state_python_selector_file_abs_path_inited,
            required_python_version,
        )

        assert state_selected_python_file_abs_path_inited is not None, f"No `python` found for required version [{state_required_python_version_inited}]:" f" selector [{state_python_selector_file_abs_path_inited}] gave none," f" basenames {_get_python_basenames(required_python_version)} are not in `{_ConfConstInput.ext_env_var_PATH}` [{os.environ.get(_ConfConstInput.ext_env_var_PATH, None)}]." f" Install `python`, set `{ConfField.field_python_selector_file_rel_path.value}`, or add `python` to `{_ConfConstInput.ext_env_var_PATH}`."

        return state_selected_python_file_abs_path_inited


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_local_venv_dir_abs_path_inited(_AbstractOverriddenFieldCachingStateNode[str]):
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_ref_root_dir_abs_path_inited.name,
            _EnvState.state_client_conf_file_data_loaded.name,
            _EnvState.state_env_conf_file_data_loaded.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_local_venv_dir_abs_path_inited.name)

    def _eval_state_once(self) -> _ValueType:

        state_local_venv_dir_abs_path_inited: str = self._get_overridden_value_or_default(
            ConfField.field_local_venv_dir_rel_path.value,
            # TODO: TODO_20_07_74_69.configure_dirs_at_client_level.md:
            # TODO: Do not use default values directly - resolve it differently at the prev|next step based on the need:
            _ConfConstEnv.default_dir_rel_path_venv,
        )

        if not os.path.isabs(state_local_venv_dir_abs_path_inited):
            state_ref_root_dir_abs_path_inited = self.eval_parent_state(_EnvState.state_ref_root_dir_abs_path_inited.name)
            state_local_venv_dir_abs_path_inited = os.path.join(
                state_ref_root_dir_abs_path_inited,
                state_local_venv_dir_abs_path_inited,
            )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        assert os.path.isabs(state_local_venv_dir_abs_path_inited)
        return state_local_venv_dir_abs_path_inited


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_local_log_dir_abs_path_inited(_AbstractOverriddenFieldCachingStateNode[str]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_ref_root_dir_abs_path_inited.name,
            _EnvState.state_client_conf_file_data_loaded.name,
            _EnvState.state_env_conf_file_data_loaded.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_local_log_dir_abs_path_inited.name)

    def _eval_state_once(self) -> _ValueType:

        field_local_log_dir_rel_path: str = self._get_overridden_value_or_default(
            ConfField.field_local_log_dir_rel_path.value,
            _ConfConstEnv.default_dir_rel_path_log,
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        state_ref_root_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_ref_root_dir_abs_path_inited.name)

        state_local_log_dir_abs_path_inited = os.path.join(
            state_ref_root_dir_abs_path_inited,
            field_local_log_dir_rel_path,
        )
        state_local_log_dir_abs_path_inited = os.path.normpath(state_local_log_dir_abs_path_inited)

        assert os.path.isabs(state_local_log_dir_abs_path_inited)
        return state_local_log_dir_abs_path_inited


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_local_run_dir_abs_path_inited(_AbstractOverriddenFieldCachingStateNode[str]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_ref_root_dir_abs_path_inited.name,
            _EnvState.state_client_conf_file_data_loaded.name,
            _EnvState.state_env_conf_file_data_loaded.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_local_run_dir_abs_path_inited.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:

        field_local_run_dir_rel_path: str = self._get_overridden_value_or_default(
            ConfField.field_local_run_dir_rel_path.value,
            _ConfConstEnv.default_dir_rel_path_run,
        )

        state_ref_root_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_ref_root_dir_abs_path_inited.name)

        state_local_run_dir_abs_path_inited = os.path.join(
            state_ref_root_dir_abs_path_inited,
            field_local_run_dir_rel_path,
        )
        state_local_run_dir_abs_path_inited = os.path.normpath(state_local_run_dir_abs_path_inited)

        assert os.path.isabs(state_local_run_dir_abs_path_inited)
        return state_local_run_dir_abs_path_inited


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_local_tmp_dir_abs_path_inited(_AbstractOverriddenFieldCachingStateNode[str]):
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_ref_root_dir_abs_path_inited.name,
            _EnvState.state_client_conf_file_data_loaded.name,
            _EnvState.state_env_conf_file_data_loaded.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_local_tmp_dir_abs_path_inited.name)

    def _eval_state_once(self) -> _ValueType:

        field_local_tmp_dir_rel_path: str = self._get_overridden_value_or_default(
            ConfField.field_local_tmp_dir_rel_path.value,
            _ConfConstEnv.default_dir_rel_path_tmp,
        )

        state_ref_root_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_ref_root_dir_abs_path_inited.name)

        state_local_tmp_dir_abs_path_inited = os.path.join(
            state_ref_root_dir_abs_path_inited,
            field_local_tmp_dir_rel_path,
        )
        state_local_tmp_dir_abs_path_inited = os.path.normpath(state_local_tmp_dir_abs_path_inited)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        assert os.path.isabs(state_local_tmp_dir_abs_path_inited)
        return state_local_tmp_dir_abs_path_inited


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_local_cache_dir_abs_path_inited(_AbstractOverriddenFieldCachingStateNode[str]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_ref_root_dir_abs_path_inited.name,
            _EnvState.state_client_conf_file_data_loaded.name,
            _EnvState.state_env_conf_file_data_loaded.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_local_cache_dir_abs_path_inited.name)

    def _eval_state_once(self) -> _ValueType:

        field_local_cache_dir_rel_path: str = self._get_overridden_value_or_default(
            ConfField.field_local_cache_dir_rel_path.value,
            _ConfConstEnv.default_dir_rel_path_cache,
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        state_ref_root_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_ref_root_dir_abs_path_inited.name)

        state_local_cache_dir_abs_path_inited = os.path.join(
            state_ref_root_dir_abs_path_inited,
            field_local_cache_dir_rel_path,
        )
        state_local_cache_dir_abs_path_inited = os.path.normpath(state_local_cache_dir_abs_path_inited)

        assert os.path.isabs(state_local_cache_dir_abs_path_inited)
        return state_local_cache_dir_abs_path_inited


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_venv_driver_inited(_AbstractOverriddenFieldCachingStateNode[VenvDriverType]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_client_conf_file_data_loaded.name,
            _EnvState.state_env_conf_file_data_loaded.name,
            _EnvState.state_selected_python_file_abs_path_inited.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_venv_driver_inited.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:

        state_selected_python_file_abs_path_inited: str = self.eval_parent_state(_EnvState.state_selected_python_file_abs_path_inited.name)

        # FT_84_11_73_28.supported_python_versions.md:
        uv_min_version: tuple[int, int, int] = (3, 8, 0)
        selected_version: tuple[int, int, int] = _get_python_version(state_selected_python_file_abs_path_inited)

        default_venv_driver: str
        if selected_version < uv_min_version:
            default_venv_driver = VenvDriverType.venv_pip.name
        else:
            default_venv_driver = _ConfConstEnv.default_venv_driver

        state_venv_driver_inited: VenvDriverType
        venv_driver_name: str | None = os.environ.get(EnvVar.var_PROTOPRIMER_VENV_DRIVER.value, None)
        if venv_driver_name is None:
            state_venv_driver_inited = VenvDriverType[
                self._get_overridden_value_or_default(
                    ConfField.field_venv_driver.value,
                    default_venv_driver,
                )
            ]
        else:
            assert venv_driver_name in VenvDriverType.__members__, f"`{EnvVar.var_PROTOPRIMER_VENV_DRIVER.value}` value [{venv_driver_name}] is not supported, allowed values: {[x.name for x in VenvDriverType]}"
            state_venv_driver_inited = VenvDriverType[venv_driver_name]
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        if (
            selected_version < uv_min_version
            and state_venv_driver_inited == VenvDriverType.venv_uv
            #
        ):
            _logger.warning(f"Overriding package driver [{state_venv_driver_inited}] to [{VenvDriverType.venv_pip}] because selected `python` version [{selected_version}] is below minimum required [{uv_min_version}] for [{VenvDriverType.venv_uv}]")
            state_venv_driver_inited = VenvDriverType.venv_pip

        return state_venv_driver_inited


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_version_constraints_file_basename_inited(_AbstractOverriddenFieldCachingStateNode[str]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_client_conf_file_data_loaded.name,
            _EnvState.state_env_conf_file_data_loaded.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_version_constraints_file_basename_inited.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:
        return self._get_overridden_value_or_default(
            ConfField.field_version_constraints_file_basename.value,
            _ConfConstEnv.default_version_constraints_file_basename,
        )


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_project_descriptors_inited(_AbstractOverriddenFieldCachingStateNode[list]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_client_conf_file_data_loaded.name,
            _EnvState.state_env_conf_file_data_loaded.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_project_descriptors_inited.name)

    def _eval_state_once(self) -> _ValueType:
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        project_descriptors: list = self._get_overridden_value_or_default(
            ConfField.field_project_descriptors.value,
            _ConfConstEnv.default_project_descriptors,
        )

        return project_descriptors


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_install_specs_inited(_AbstractOverriddenFieldCachingStateNode[list]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_client_conf_file_data_loaded.name,
            _EnvState.state_env_conf_file_data_loaded.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_install_specs_inited.name)

    def _eval_state_once(self) -> _ValueType:
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        install_specs: list = self._get_overridden_value_or_default(
            ConfField.field_install_specs.value,
            _ConfConstEnv.default_install_specs,
        )

        return install_specs


# noinspection PyPep8Naming
@_conditional_factory
class _BaseNode_state_derived_conf_data_loaded(_AbstractCachingStateNode[dict]):
    """
    Implements: FT_00_22_19_59.derived_config.md
    """

    _state_name = staticmethod(lambda: _EnvState.state_derived_conf_data_loaded.name)

    _depends_on_exec_operation: bool

    def __init__(
        self,
        env_ctx: _EnvContext,
    ):
        self.derived_data_env_states: list[str] = [
            # ===
            # `_ConfLeap.leap_input`
            _EnvState.state_proto_kernel_file_abs_path_inited.name,
            _EnvState.state_primer_conf_file_abs_path_inited.name,
            # ===
            # `_ConfLeap.leap_primer`
            _EnvState.state_ref_root_dir_abs_path_inited.name,
            _EnvState.state_global_conf_dir_abs_path_inited.name,
            _EnvState.state_global_conf_file_abs_path_inited.name,
            # ===
            # `_ConfLeap.leap_client`
            _EnvState.state_selected_env_dir_rel_path_inited.name,
            _EnvState.state_local_conf_dir_abs_path_inited.name,
            _EnvState.state_local_conf_file_abs_path_inited.name,
            # ===
            # `_ConfLeap.leap_env`
            # nothing specific
            # ===
            # `_ConfLeap.leap_derived`
            _EnvState.state_required_python_version_inited.name,
            _EnvState.state_selected_python_file_abs_path_inited.name,
            _EnvState.state_local_venv_dir_abs_path_inited.name,
            _EnvState.state_local_log_dir_abs_path_inited.name,
            _EnvState.state_local_run_dir_abs_path_inited.name,
            _EnvState.state_local_tmp_dir_abs_path_inited.name,
            _EnvState.state_local_cache_dir_abs_path_inited.name,
            _EnvState.state_venv_driver_inited.name,
            _EnvState.state_version_constraints_file_basename_inited.name,
            _EnvState.state_project_descriptors_inited.name,
        ]
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        # TODO: TODO_05_17_21_85.review_parent_states_list.md:
        # TODO: Is this needed given the list of dependencies in `derived_data_env_states`?
        parent_states = [
            _EnvState.state_print_conf_finalized.name,
            _EnvState.state_primer_conf_file_data_loaded.name,
            _EnvState.state_client_conf_file_data_loaded.name,
            _EnvState.state_env_conf_file_data_loaded.name,
            *self.derived_data_env_states,
        ]

        if self._depends_on_exec_operation:
            # Must precede the pointer state: the exec operation decides which `Node` that state gets:
            parent_states.append(_EnvState.state_input_exec_operation_loaded.name)

        # The list parent states sorted by their definition order in `_EnvState`:
        parent_states.sort(key=lambda parent_state: [enum_item.name for enum_item in _EnvState].index(parent_state))

        self._parent_states = lambda: parent_states
        super().__init__(env_ctx=env_ctx)

    def _eval_state_once(self) -> _ValueType:
        state_print_conf_finalized: bool = self.eval_parent_state(_EnvState.state_print_conf_finalized.name)
        config_data_derived = {}
        for derived_data_env_state in self.derived_data_env_states:
            evaluated_value = self.eval_parent_state(derived_data_env_state)
            if isinstance(evaluated_value, enum.Enum):
                config_data_derived[derived_data_env_state] = evaluated_value.name
            else:
                config_data_derived[derived_data_env_state] = evaluated_value
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        if _can_print_effective_config(self, state_print_conf_finalized):
            print(
                json.dumps(
                    {
                        _ConfLeap.leap_derived.name: config_data_derived,
                    },
                    indent=4,
                )
            )

        return config_data_derived


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_derived_conf_data_loaded_is_app(_BaseNode_state_derived_conf_data_loaded):

    _depends_on_exec_operation: bool = True


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_derived_conf_data_loaded_not_is_app(_BaseNode_state_derived_conf_data_loaded):
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _depends_on_exec_operation: bool = False


# noinspection PyPep8Naming
class _Factory_state_derived_conf_data_loaded(_NodeFactory[dict]):

    def create_state_node(self) -> _StateNode[_ValueType]:
        if self.env_ctx._is_app:
            return _Node_state_derived_conf_data_loaded_is_app(self.env_ctx)
        else:
            return _Node_state_derived_conf_data_loaded_not_is_app(self.env_ctx)


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_effective_conf_data_printed(_AbstractCachingStateNode[int]):
    """
    Implements: FT_19_44_42_19.effective_config.md
    """

    _parent_states = staticmethod(lambda: [_EnvState.state_derived_conf_data_loaded.name])
    _state_name = staticmethod(lambda: _EnvState.state_effective_conf_data_printed.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:
        # Nothing to do:
        # If we reach this state,
        # then, transitively, effective configs for all `_ConfLeap.*` has been printed.
        return 0


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_default_file_log_handler_configured(_AbstractCachingStateNode[logging.Handler]):
    # TODO: UC_81_50_97_17.do_not_reuse_logger.md: Shell we disable configuring loggers for `_EntryFunc.func_start_app`?

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_input_stderr_log_level_handler_configured.name,
            _EnvState.state_input_start_id_var_loaded.name,
            _EnvState.state_local_log_dir_abs_path_inited.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_default_file_log_handler_configured.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:

        state_input_start_id_var_loaded: str = self.eval_parent_state(_EnvState.state_input_start_id_var_loaded.name)

        state_local_log_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_local_log_dir_abs_path_inited.name)

        state_input_stderr_log_level_handler_configured: logging.Handler = self.eval_parent_state(_EnvState.state_input_stderr_log_level_handler_configured.name)

        script_path = sys.argv[0]
        script_name = os.path.basename(script_path)

        file_handler = _configure_primer_file_log_handler(
            script_name,
            state_input_start_id_var_loaded,
            state_input_stderr_log_level_handler_configured,
            state_local_log_dir_abs_path_inited,
        )

        return file_handler

########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_stride_py_required_reached_prepare_venv(_AbstractCachingStateNode[_StateStride]):
    """
    Recursively runs this script inside the `python` interpreter required by the client.

    The `python` interpreter required by the client is saved into `field_selected_python_file_abs_path`.
    """

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_prepare_venv_finalized.name,
            _EnvState.state_input_start_id_var_loaded.name,
            _EnvState.state_proto_kernel_file_abs_path_inited.name,
            _EnvState.state_local_conf_file_abs_path_inited.name,
            _EnvState.state_selected_python_file_abs_path_inited.name,
            _EnvState.state_local_venv_dir_abs_path_inited.name,
            _EnvState.state_local_tmp_dir_abs_path_inited.name,
            _EnvState.state_default_file_log_handler_configured.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_stride_py_required_reached.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:

        state_stride_py_required_reached: _StateStride = _StateStride.stride_py_required

        if self.env_ctx.has_stride_reached(next_stride=state_stride_py_required_reached):
            return self.env_ctx.set_max_stride(state_stride_py_required_reached)

        state_input_start_id_var_loaded: str = self.eval_parent_state(_EnvState.state_input_start_id_var_loaded.name)

        state_proto_kernel_file_abs_path_inited: str = self.eval_parent_state(_EnvState.state_proto_kernel_file_abs_path_inited.name)

        state_selected_python_file_abs_path_inited: str = self.eval_parent_state(_EnvState.state_selected_python_file_abs_path_inited.name)
        state_local_venv_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_local_venv_dir_abs_path_inited.name)

        assert not _is_sub_path(
            state_selected_python_file_abs_path_inited,
            state_local_venv_dir_abs_path_inited,
        ), f"Configured `python` [{state_selected_python_file_abs_path_inited}] must be outside of configured `venv` [{state_local_venv_dir_abs_path_inited}]"

        path_to_curr_python = _get_path_to_curr_python()
        _logger.debug(f"path_to_curr_python: {path_to_curr_python}")
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        assert not _is_sub_path(
            path_to_curr_python,
            state_local_venv_dir_abs_path_inited,
        ), f"Current `python` [{path_to_curr_python}] must be outside of the `venv` [{state_local_venv_dir_abs_path_inited}]."

        if not _is_same_path_text(path_to_curr_python, state_selected_python_file_abs_path_inited):
            assert self.env_ctx.get_stride().value <= _StateStride.stride_py_arbitrary.value
            return _switch_python(
                curr_python_path=path_to_curr_python,
                next_py_exec=self.env_ctx.set_max_stride(state_stride_py_required_reached),
                next_python_path=state_selected_python_file_abs_path_inited,
                start_id=state_input_start_id_var_loaded,
                proto_kernel_abs_file_path=state_proto_kernel_file_abs_path_inited,
            )
        else:
            assert self.env_ctx.get_stride().value <= _StateStride.stride_py_required.value
            return _skip_python(
                "already required `python` path",
                curr_py_exec=self.env_ctx.get_stride(),
                next_py_exec=self.env_ctx.set_max_stride(state_stride_py_required_reached),
            )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_stride_py_required_reached_not_prepare_venv(_AbstractCachingStateNode[_StateStride]):
    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_prepare_venv_finalized.name,
            _EnvState.state_input_start_id_var_loaded.name,
            _EnvState.state_proto_kernel_file_abs_path_inited.name,
            _EnvState.state_local_conf_file_abs_path_inited.name,
            _EnvState.state_selected_python_file_abs_path_inited.name,
            _EnvState.state_local_venv_dir_abs_path_inited.name,
            _EnvState.state_local_tmp_dir_abs_path_inited.name,
            _EnvState.state_default_file_log_handler_configured.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_stride_py_required_reached.name)

    def _eval_state_once(self) -> _ValueType:

        state_stride_py_required_reached: _StateStride = _StateStride.stride_py_required
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        if self.env_ctx.has_stride_reached(next_stride=state_stride_py_required_reached):
            return self.env_ctx.set_max_stride(state_stride_py_required_reached)

        return self.env_ctx.set_max_stride(state_stride_py_required_reached)


# noinspection PyPep8Naming
class _Factory_state_stride_py_required_reached(_NodeFactory[_StateStride]):

    def create_state_node(self) -> _StateNode[_ValueType]:
        # The only reason for `_EnvState.state_stride_py_required_reached`
        # is to use the required `python` to create a `venv`.
        if self.env_ctx._prepare_venv:
            return _Node_state_stride_py_required_reached_prepare_venv(self.env_ctx)
        else:
            return _Node_state_stride_py_required_reached_not_prepare_venv(self.env_ctx)


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_reset_triggered_is_app(_AbstractCachingStateNode[bool]):
    """
    Removes current `venv` dir and `version_constraints.txt` file (to trigger their re-creation subsequently).
    """
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_input_exec_operation_loaded.name,
            _EnvState.state_prepare_venv_finalized.name,
            _EnvState.state_input_start_id_var_loaded.name,
            _EnvState.state_proto_kernel_file_abs_path_inited.name,
            _EnvState.state_local_conf_dir_abs_path_inited.name,
            _EnvState.state_local_venv_dir_abs_path_inited.name,
            _EnvState.state_local_tmp_dir_abs_path_inited.name,
            _EnvState.state_version_constraints_file_basename_inited.name,
            _EnvState.state_stride_py_required_reached.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_reset_triggered.name)

    def _eval_state_once(self) -> _ValueType:

        state_input_exec_operation_loaded: _ExecOperation = self.eval_parent_state(_EnvState.state_input_exec_operation_loaded.name)

        # TODO: TODO_21_72_88_59.use_factory_to_avoid_running_boot_env_related_states.md:
        # TODO: FT_77_15_06_50.dynamic_DAG.md:
        #       Review and clarify `_ExecOperation.op_start`, `_EnvContext._is_app`, ...
        if state_input_exec_operation_loaded in (
            _ExecOperation.op_start,
            _ExecOperation.op_shell,
        ):
            # The only reason for `_EnvState.state_reset_triggered`
            # is to destroy `venv` to recreate it later.
            # Skip it as `venv` is supposed to be ready in `_ExecOperation.op_start`/`_ExecOperation.op_shell`:
            return False
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        state_input_start_id_var_loaded: str = self.eval_parent_state(_EnvState.state_input_start_id_var_loaded.name)

        reset_env: bool = state_input_exec_operation_loaded == _ExecOperation.op_reset

        state_stride_py_required_reached: _StateStride = self.eval_parent_state(_EnvState.state_stride_py_required_reached.name)
        assert self.env_ctx.get_stride().value >= _StateStride.stride_py_required.value

        # Reset can only happen outside `venv` (to delete it):
        if not (reset_env and state_stride_py_required_reached == _StateStride.stride_py_required):
            return False

        state_local_venv_dir_abs_path_inited = self.eval_parent_state(_EnvState.state_local_venv_dir_abs_path_inited.name)
        if os.path.exists(state_local_venv_dir_abs_path_inited):

            # Move old `venv` to temporary directory:

            state_local_tmp_dir_abs_path_inited = self.eval_parent_state(_EnvState.state_local_tmp_dir_abs_path_inited.name)

            moved_venv_dir = os.path.join(
                state_local_tmp_dir_abs_path_inited,
                f"venv.before.{state_input_start_id_var_loaded}",
            )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
            _logger.info(f"moving `venv` dir from [{state_local_venv_dir_abs_path_inited}] to [{moved_venv_dir}]")

            shutil.move(
                state_local_venv_dir_abs_path_inited,
                moved_venv_dir,
            )

        state_local_conf_dir_abs_path_inited = self.eval_parent_state(_EnvState.state_local_conf_dir_abs_path_inited.name)
        state_version_constraints_file_basename_inited: str = self.eval_parent_state(_EnvState.state_version_constraints_file_basename_inited.name)
        constraints_txt_path = os.path.join(
            state_local_conf_dir_abs_path_inited,
            state_version_constraints_file_basename_inited,
        )
        if os.path.exists(constraints_txt_path):
            _logger.info(f"removing version constraints file [{constraints_txt_path}]")
            os.remove(constraints_txt_path)

        return True


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_reset_triggered_not_is_app(_AbstractCachingStateNode[bool]):
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _state_name = staticmethod(lambda: _EnvState.state_reset_triggered.name)

    def _eval_state_once(self) -> _ValueType:
        return False


# noinspection PyPep8Naming
class _Factory_state_reset_triggered(_NodeFactory[bool]):

    def create_state_node(self) -> _StateNode[bool]:
        if self.env_ctx._is_app:
            return _Node_state_reset_triggered_is_app(self.env_ctx)
        else:
            return _Node_state_reset_triggered_not_is_app(self.env_ctx)


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_venv_driver_prepared_is_app(_AbstractCachingStateNode[_VenvDriverBase]):
    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_input_exec_operation_loaded.name,
            _EnvState.state_required_python_version_inited.name,
            _EnvState.state_selected_python_file_abs_path_inited.name,
            _EnvState.state_local_venv_dir_abs_path_inited.name,
            _EnvState.state_local_cache_dir_abs_path_inited.name,
            _EnvState.state_venv_driver_inited.name,
            _EnvState.state_reset_triggered.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_venv_driver_prepared.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:

        state_input_exec_operation_loaded: _ExecOperation = self.eval_parent_state(_EnvState.state_input_exec_operation_loaded.name)

        state_required_python_version_inited: str = self.eval_parent_state(_EnvState.state_required_python_version_inited.name)

        state_selected_python_file_abs_path_inited: str = self.eval_parent_state(_EnvState.state_selected_python_file_abs_path_inited.name)

        state_local_venv_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_local_venv_dir_abs_path_inited.name)

        state_venv_driver_inited: VenvDriverType = self.eval_parent_state(_EnvState.state_venv_driver_inited.name)

        state_local_cache_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_local_cache_dir_abs_path_inited.name)

        venv_driver: _VenvDriverBase
        if VenvDriverType.venv_uv == state_venv_driver_inited:
            venv_driver = _VenvDriverUv(
                required_python_version=state_required_python_version_inited,
                selected_python_file_abs_path=state_selected_python_file_abs_path_inited,
                state_local_venv_dir_abs_path_inited=state_local_venv_dir_abs_path_inited,
                state_local_cache_dir_abs_path_inited=state_local_cache_dir_abs_path_inited,
            )
        elif VenvDriverType.venv_pip == state_venv_driver_inited:
            # Nothing to do:
            # `VenvDriverType.venv_pip` is available by default with the new `venv` without installation.
            venv_driver = _VenvDriverPip(
                required_python_version=state_required_python_version_inited,
                selected_python_file_abs_path=state_selected_python_file_abs_path_inited,
                state_local_venv_dir_abs_path_inited=state_local_venv_dir_abs_path_inited,
                enforce_version_match=True,
            )
        else:
            raise AssertionError(f"unsupported `{VenvDriverType.__name__}` [{state_venv_driver_inited.name}]")
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        return venv_driver


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_venv_driver_prepared_not_is_app(_AbstractCachingStateNode[_VenvDriverBase]):
    _state_name = staticmethod(lambda: _EnvState.state_venv_driver_prepared.name)

    def _eval_state_once(self) -> _ValueType:
        # The only reason for `_EnvState.state_venv_driver_prepared`
        # is to prepare `_VenvDriverBase` to create `venv`.
        # Skip it as `venv` is supposed to be ready in `_ExecOperation.op_start`:
        return _VenvDriverBase()


# noinspection PyPep8Naming
class _Factory_state_venv_driver_prepared(_NodeFactory[_VenvDriverBase]):

    def create_state_node(self) -> _StateNode[_VenvDriverBase]:
        if self.env_ctx._is_app:
            return _Node_state_venv_driver_prepared_is_app(self.env_ctx)
        else:
            return _Node_state_venv_driver_prepared_not_is_app(self.env_ctx)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_stride_py_venv_reached_is_app(_AbstractCachingStateNode[_StateStride]):
    """
    Creates `venv` and switches to `python` from there.
    """

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_input_exec_operation_loaded.name,
            _EnvState.state_input_start_id_var_loaded.name,
            _EnvState.state_proto_kernel_file_abs_path_inited.name,
            _EnvState.state_local_conf_dir_abs_path_inited.name,
            _EnvState.state_local_conf_file_abs_path_inited.name,
            _EnvState.state_selected_python_file_abs_path_inited.name,
            _EnvState.state_local_venv_dir_abs_path_inited.name,
            _EnvState.state_version_constraints_file_basename_inited.name,
            _EnvState.state_reset_triggered.name,
            _EnvState.state_venv_driver_prepared.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_stride_py_venv_reached.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:

        state_stride_py_venv_reached: _StateStride = _StateStride.stride_py_venv

        if self.env_ctx.has_stride_reached(next_stride=state_stride_py_venv_reached):
            return self.env_ctx.set_max_stride(state_stride_py_venv_reached)

        state_input_exec_operation_loaded: _ExecOperation = self.eval_parent_state(_EnvState.state_input_exec_operation_loaded.name)

        state_input_start_id_var_loaded: str = self.eval_parent_state(_EnvState.state_input_start_id_var_loaded.name)

        state_proto_kernel_file_abs_path_inited: str = self.eval_parent_state(_EnvState.state_proto_kernel_file_abs_path_inited.name)

        state_selected_python_file_abs_path_inited: str = self.eval_parent_state(_EnvState.state_selected_python_file_abs_path_inited.name)
        state_local_venv_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_local_venv_dir_abs_path_inited.name)

        state_venv_driver_prepared: _VenvDriverBase = self.eval_parent_state(_EnvState.state_venv_driver_prepared.name)

        state_local_conf_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_local_conf_dir_abs_path_inited.name)
        state_version_constraints_file_basename_inited: str = self.eval_parent_state(_EnvState.state_version_constraints_file_basename_inited.name)
        constraints_txt_path = os.path.join(
            state_local_conf_dir_abs_path_inited,
            state_version_constraints_file_basename_inited,
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        venv_path_to_python: str = os.path.join(
            state_local_venv_dir_abs_path_inited,
            _ConfConstGeneral.file_rel_path_venv_python,
        )
        path_to_curr_python: str = _get_path_to_curr_python()
        _logger.debug(f"path_to_curr_python: {path_to_curr_python}")

        # TODO: TODO_21_72_88_59.use_factory_to_avoid_running_boot_env_related_states.md:
        # TODO: FT_77_15_06_50.dynamic_DAG.md:
        #       Review and clarify `_ExecOperation.op_start`, `_EnvContext._is_app`, ...
        if state_input_exec_operation_loaded in (
            _ExecOperation.op_start,
            _ExecOperation.op_shell,
        ):
            # Skip `venv` validation before switch because `_ExecOperation.op_start`/`_ExecOperation.op_shell` does not switch outside of `venv`:
            pass
        else:
            if _is_sub_path(
                path_to_curr_python,
                state_local_venv_dir_abs_path_inited,
            ):
                raise AssertionError(f"Current `python` [{path_to_curr_python}] must be outside of the `venv` [{state_local_venv_dir_abs_path_inited}].")
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        if os.environ.get(EnvVar.var_PROTOPRIMER_MOCKED_RESTART.value, None) is None:
            if state_input_exec_operation_loaded in (
                _ExecOperation.op_start,
                _ExecOperation.op_shell,
            ):
                # Skip required `python` validation because we do not need it to create `venv`:
                pass
            else:
                if not _is_same_file(
                    path_to_curr_python,
                    state_selected_python_file_abs_path_inited,
                ):
                    raise AssertionError(f"Current `python` [{path_to_curr_python}] must point to the same file as the selected one [{state_selected_python_file_abs_path_inited}].")

        assert self.env_ctx.get_stride().value <= _StateStride.stride_py_required.value
        if not os.path.exists(state_local_venv_dir_abs_path_inited):
            if state_input_exec_operation_loaded in (
                _ExecOperation.op_start,
                _ExecOperation.op_shell,
            ):
                # The `venv` is supposed to be ready in `_ExecOperation.op_start`/`_ExecOperation.op_shell`:
                raise AssertionError(f"`venv` [{state_local_venv_dir_abs_path_inited}] is supposed to be ready in `_ExecOperation` [{state_input_exec_operation_loaded.name}] execute `_ExecOperation` [{_ExecOperation.op_boot.name}] to prepare it.")
            else:
                state_venv_driver_prepared.create_venv(state_local_venv_dir_abs_path_inited, constraints_txt_path)
        else:
            _logger.info(f"reusing existing `venv` [{state_local_venv_dir_abs_path_inited}]")
            if state_input_exec_operation_loaded in (
                _ExecOperation.op_start,
                _ExecOperation.op_shell,
            ):
                # Skip `venv` type validation:
                pass
            else:
                if not state_venv_driver_prepared.is_mine_venv(state_local_venv_dir_abs_path_inited):
                    raise AssertionError(f"`venv` [{state_local_venv_dir_abs_path_inited}] was not created by this driver [{state_venv_driver_prepared.get_type().name}] retry with [{_ExecOperation.op_reset.value}] exec operation.")
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        return _switch_python(
            curr_python_path=state_selected_python_file_abs_path_inited,
            next_py_exec=self.env_ctx.set_max_stride(state_stride_py_venv_reached),
            next_python_path=venv_path_to_python,
            start_id=state_input_start_id_var_loaded,
            proto_kernel_abs_file_path=state_proto_kernel_file_abs_path_inited,
        )


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_stride_py_venv_reached_not_is_app(_AbstractCachingStateNode[_StateStride]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_input_start_id_var_loaded.name,
            _EnvState.state_proto_kernel_file_abs_path_inited.name,
            _EnvState.state_local_venv_dir_abs_path_inited.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_stride_py_venv_reached.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:
        state_stride: _StateStride = _StateStride.stride_py_venv

        if self.env_ctx.has_stride_reached(next_stride=state_stride):
            return self.env_ctx.set_max_stride(state_stride)

        state_input_start_id_var_loaded: str = self.eval_parent_state(_EnvState.state_input_start_id_var_loaded.name)
        state_proto_kernel_file_abs_path_inited: str = self.eval_parent_state(_EnvState.state_proto_kernel_file_abs_path_inited.name)
        state_local_venv_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_local_venv_dir_abs_path_inited.name)

        # The `venv` is supposed to be ready when called as `func_start_app`:
        if not os.path.exists(state_local_venv_dir_abs_path_inited):
            raise AssertionError(f"`venv` [{state_local_venv_dir_abs_path_inited}] is not found, run `{_ExecOperation.op_boot.value}` first")

        venv_path_to_python: str = os.path.join(
            state_local_venv_dir_abs_path_inited,
            _ConfConstGeneral.file_rel_path_venv_python,
        )
        return _switch_python(
            curr_python_path=_get_path_to_curr_python(),
            next_py_exec=self.env_ctx.set_max_stride(state_stride),
            next_python_path=venv_path_to_python,
            start_id=state_input_start_id_var_loaded,
            proto_kernel_abs_file_path=state_proto_kernel_file_abs_path_inited,
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
class _Factory_state_stride_py_venv_reached(_NodeFactory[_StateStride]):

    def create_state_node(self) -> _StateNode[_StateStride]:
        if self.env_ctx._is_app:
            return _Node_state_stride_py_venv_reached_is_app(self.env_ctx)
        else:
            return _Node_state_stride_py_venv_reached_not_is_app(self.env_ctx)


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_protoprimer_package_installed_is_app(_AbstractCachingStateNode[bool]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_input_exec_operation_loaded.name,
            _EnvState.state_ref_root_dir_abs_path_inited.name,
            _EnvState.state_local_conf_dir_abs_path_inited.name,
            _EnvState.state_version_constraints_file_basename_inited.name,
            _EnvState.state_project_descriptors_inited.name,
            _EnvState.state_install_specs_inited.name,
            _EnvState.state_venv_driver_prepared.name,
            _EnvState.state_stride_py_venv_reached.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_protoprimer_package_installed.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:

        state_input_exec_operation_loaded: _ExecOperation = self.eval_parent_state(_EnvState.state_input_exec_operation_loaded.name)

        # TODO: TODO_21_72_88_59.use_factory_to_avoid_running_boot_env_related_states.md:
        # TODO: FT_77_15_06_50.dynamic_DAG.md:
        #       Review and clarify `_ExecOperation.op_start`, `_EnvContext._is_app`, ...
        if state_input_exec_operation_loaded in (
            _ExecOperation.op_start,
            _ExecOperation.op_shell,
        ):
            # The only reason for `_EnvState.state_protoprimer_package_installed`
            # is to install dependencies into `venv`.
            # Skip it as `venv` is supposed to be ready in `_ExecOperation.op_start`/`_ExecOperation.op_shell`:
            return False

        state_stride_py_venv_reached: _StateStride = self.eval_parent_state(_EnvState.state_stride_py_venv_reached.name)
        assert self.env_ctx.get_stride().value >= _StateStride.stride_py_venv.value

        state_ref_root_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_ref_root_dir_abs_path_inited.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        state_local_conf_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        state_project_descriptors_inited: list[dict] = self.eval_parent_state(_EnvState.state_project_descriptors_inited.name)

        state_install_specs_inited: list[dict] = self.eval_parent_state(_EnvState.state_install_specs_inited.name)

        state_venv_driver_prepared: _VenvDriverBase = self.eval_parent_state(_EnvState.state_venv_driver_prepared.name)

        state_version_constraints_file_basename_inited: str = self.eval_parent_state(_EnvState.state_version_constraints_file_basename_inited.name)

        install_packages: bool = state_stride_py_venv_reached.value == _StateStride.stride_py_venv.value

        if not install_packages:
            return False

        constraints_txt_path = os.path.join(
            state_local_conf_dir_abs_path_inited,
            state_version_constraints_file_basename_inited,
        )
        if not os.path.exists(constraints_txt_path):
            _logger.info(f"creating empty constraints file [{constraints_txt_path}]")
            _write_text_file(
                constraints_txt_path,
                "",
            )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        if len(state_project_descriptors_inited) == 0:
            _logger.warning(f"{_ValueName.value_project_descriptors.value} is empty - nothing to install")
            return True

        # Group `project_descriptor`-s into `install_group`-s:
        grouped_descriptors: dict[str | None, list[dict]] = {}
        for project_descriptor in state_project_descriptors_inited:
            install_group: str | None = project_descriptor.get(ConfField.field_install_group.value, None)
            if install_group not in grouped_descriptors:
                grouped_descriptors[install_group] = []
            grouped_descriptors[install_group].append(project_descriptor)

        # Determine `install_group` order and collect extra args:
        group_to_extra_args: dict[str | None, list[str]] = {}
        ordered_install_groups: list[str | None] = []
        for install_spec_item in state_install_specs_inited:

            # The `install_specs` is a list of singleton dict-s:
            # (where each key is one of the `install_group`-s)
            if not isinstance(install_spec_item, dict) or len(install_spec_item) != 1:
                raise AssertionError(
                    f"invalid item in `{ConfField.field_install_specs.value}` "
                    f"(must be a single-item `dict`): "
                    f"[{install_spec_item}]"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
                )

            install_group_name = list(install_spec_item.keys())[0]
            install_spec_obj = install_spec_item[install_group_name]

            if not isinstance(install_spec_obj, dict):
                raise AssertionError(
                    f"invalid value of `{install_group_name}` "
                    f"in `{ConfField.field_install_specs.value}` (must be a `dict`): "
                    f"[{install_spec_obj}]"
                    #
                )

            extra_command_args: list[str] = install_spec_obj.get(ConfField.field_extra_command_args.value, [])

            if install_group_name in grouped_descriptors:
                ordered_install_groups.append(install_group_name)
                group_to_extra_args[install_group_name] = extra_command_args
            else:
                _logger.warning(
                    f"`{install_group_name}` from `{ConfField.field_install_specs.value}` "
                    f"is not found in `{ConfField.field_project_descriptors.value}`"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
                )

        # Add `install_group`-s not listed in `install_specs`:
        for install_group in grouped_descriptors.keys():
            if install_group not in ordered_install_groups:
                ordered_install_groups.append(install_group)
                group_to_extra_args[install_group] = []

        # Install groups one by one:
        for install_group in ordered_install_groups:
            group_descriptors = grouped_descriptors[install_group]
            _logger.info(f"installing group: [{install_group}]")

            state_venv_driver_prepared.install_dependencies(
                state_ref_root_dir_abs_path_inited,
                _get_path_to_curr_python(),
                constraints_txt_path,
                group_descriptors,
                group_to_extra_args[install_group],
            )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        return True


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_protoprimer_package_installed_not_is_app(_AbstractCachingStateNode[bool]):

    _state_name = staticmethod(lambda: _EnvState.state_protoprimer_package_installed.name)

    def _eval_state_once(self) -> _ValueType:
        return False


# noinspection PyPep8Naming
class _Factory_state_protoprimer_package_installed(_NodeFactory[bool]):

    def create_state_node(self) -> _StateNode[bool]:
        if self.env_ctx._is_app:
            return _Node_state_protoprimer_package_installed_is_app(self.env_ctx)
        else:
            return _Node_state_protoprimer_package_installed_not_is_app(self.env_ctx)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_version_constraints_generated_is_app(_AbstractCachingStateNode[bool]):
    """
    Implements UC_44_82_07_30.requirements_lock.md.
    """

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_input_exec_operation_loaded.name,
            _EnvState.state_local_conf_dir_abs_path_inited.name,
            _EnvState.state_version_constraints_file_basename_inited.name,
            _EnvState.state_venv_driver_prepared.name,
            _EnvState.state_protoprimer_package_installed.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_version_constraints_generated.name)

    def _eval_state_once(self) -> _ValueType:
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        state_input_exec_operation_loaded: _ExecOperation = self.eval_parent_state(_EnvState.state_input_exec_operation_loaded.name)

        # TODO: TODO_21_72_88_59.use_factory_to_avoid_running_boot_env_related_states.md:
        # TODO: FT_77_15_06_50.dynamic_DAG.md:
        #       Review and clarify `_ExecOperation.op_start`, `_EnvContext._is_app`, ...
        if state_input_exec_operation_loaded in (
            _ExecOperation.op_start,
            _ExecOperation.op_shell,
        ):
            # The only reason for `_EnvState.state_version_constraints_generated`
            # is to re-generate the `version_constraints.txt` file based on `venv`.
            # Skip it as `venv` is supposed to be ready in `_ExecOperation.op_start`/`_ExecOperation.op_shell`:
            return False

        state_protoprimer_package_installed: bool = self.eval_parent_state(_EnvState.state_protoprimer_package_installed.name)

        if not state_protoprimer_package_installed:
            return False

        state_local_conf_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_local_conf_dir_abs_path_inited.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        state_venv_driver_prepared: _VenvDriverBase = self.eval_parent_state(_EnvState.state_venv_driver_prepared.name)

        state_version_constraints_file_basename_inited: str = self.eval_parent_state(_EnvState.state_version_constraints_file_basename_inited.name)

        state_venv_driver_prepared.pin_versions(
            _get_path_to_curr_python(),
            os.path.join(
                state_local_conf_dir_abs_path_inited,
                state_version_constraints_file_basename_inited,
            ),
        )

        return True


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_version_constraints_generated_not_is_app(_AbstractCachingStateNode[bool]):

    _state_name = staticmethod(lambda: _EnvState.state_version_constraints_generated.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:
        return False


# noinspection PyPep8Naming
class _Factory_state_version_constraints_generated(_NodeFactory[bool]):

    def create_state_node(self) -> _StateNode[bool]:
        if self.env_ctx._is_app:
            return _Node_state_version_constraints_generated_is_app(self.env_ctx)
        else:
            return _Node_state_version_constraints_generated_not_is_app(self.env_ctx)


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_stride_deps_updated_reached_is_app(_AbstractCachingStateNode[_StateStride]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_input_exec_operation_loaded.name,
            _EnvState.state_input_start_id_var_loaded.name,
            _EnvState.state_proto_kernel_file_abs_path_inited.name,
            _EnvState.state_local_venv_dir_abs_path_inited.name,
            _EnvState.state_version_constraints_generated.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_stride_deps_updated_reached.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:

        state_stride_deps_updated_reached: _StateStride = _StateStride.stride_deps_updated

        if self.env_ctx.has_stride_reached(next_stride=state_stride_deps_updated_reached):
            return self.env_ctx.set_max_stride(state_stride_deps_updated_reached)

        state_input_exec_operation_loaded: _ExecOperation = self.eval_parent_state(_EnvState.state_input_exec_operation_loaded.name)

        # TODO: TODO_21_72_88_59.use_factory_to_avoid_running_boot_env_related_states.md:
        # TODO: FT_77_15_06_50.dynamic_DAG.md:
        #       Review and clarify `_ExecOperation.op_start`, `_EnvContext._is_app`, ...
        if state_input_exec_operation_loaded in (
            _ExecOperation.op_start,
            _ExecOperation.op_shell,
        ):
            # The only reason for `_EnvState.state_stride_deps_updated_reached`
            # is to make `venv` dependencies effective.
            # Skip it as `venv` is supposed to be ready in `_ExecOperation.op_start`/`_ExecOperation.op_shell`:
            return self.env_ctx.set_max_stride(state_stride_deps_updated_reached)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        state_proto_kernel_file_abs_path_inited: str = self.eval_parent_state(_EnvState.state_proto_kernel_file_abs_path_inited.name)

        state_local_venv_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_local_venv_dir_abs_path_inited.name)

        venv_path_to_python: str = os.path.join(
            state_local_venv_dir_abs_path_inited,
            _ConfConstGeneral.file_rel_path_venv_python,
        )

        state_input_start_id_var_loaded: str = self.eval_parent_state(_EnvState.state_input_start_id_var_loaded.name)

        return _switch_python(
            curr_python_path=venv_path_to_python,
            next_py_exec=self.env_ctx.set_max_stride(state_stride_deps_updated_reached),
            next_python_path=venv_path_to_python,
            start_id=state_input_start_id_var_loaded,
            proto_kernel_abs_file_path=state_proto_kernel_file_abs_path_inited,
        )


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_stride_deps_updated_reached_not_is_app(_AbstractCachingStateNode[_StateStride]):
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _state_name = staticmethod(lambda: _EnvState.state_stride_deps_updated_reached.name)

    def _eval_state_once(self) -> _ValueType:
        return self.env_ctx.set_max_stride(_StateStride.stride_deps_updated)


# noinspection PyPep8Naming
class _Factory_state_stride_deps_updated_reached(_NodeFactory[_StateStride]):

    def create_state_node(self) -> _StateNode[_StateStride]:
        if self.env_ctx._is_app:
            return _Node_state_stride_deps_updated_reached_is_app(self.env_ctx)
        else:
            return _Node_state_stride_deps_updated_reached_not_is_app(self.env_ctx)


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_proto_kernel_updated_is_app(_AbstractCachingStateNode[bool]):
    """
    Return `True` if content of the `proto_kernel` has changed.
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    TODO: UC_52_87_82_92.conditional_auto_update.md
    """

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_input_exec_operation_loaded.name,
            _EnvState.state_proto_kernel_file_abs_path_inited.name,
            _EnvState.state_stride_deps_updated_reached.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_proto_kernel_updated.name)

    def _eval_state_once(self) -> _ValueType:

        assert self.env_ctx.get_stride().value >= _StateStride.stride_deps_updated.value

        if self.env_ctx.get_stride().value != _StateStride.stride_deps_updated.value:
            # Update only after package installation, otherwise, nothing to do:
            return False

        state_input_exec_operation_loaded: _ExecOperation = self.eval_parent_state(_EnvState.state_input_exec_operation_loaded.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        # TODO: TODO_21_72_88_59.use_factory_to_avoid_running_boot_env_related_states.md:
        # TODO: FT_77_15_06_50.dynamic_DAG.md:
        #       Review and clarify `_ExecOperation.op_start`, `_EnvContext._is_app`, ...
        if state_input_exec_operation_loaded in (
            _ExecOperation.op_start,
            _ExecOperation.op_shell,
        ):
            # The only reason for `_EnvState.state_proto_kernel_updated`
            # is to update sources, but that has to be done in `_ExecOperation.op_boot`.
            # Skip:
            return False

        state_proto_kernel_file_abs_path_inited = self.eval_parent_state(_EnvState.state_proto_kernel_file_abs_path_inited.name)
        assert os.path.isabs(state_proto_kernel_file_abs_path_inited)
        assert not os.path.islink(state_proto_kernel_file_abs_path_inited)
        assert os.path.isfile(state_proto_kernel_file_abs_path_inited)

        assert _is_venv()
        try:
            import protoprimer
        except ImportError:
            _logger.warning(
                f"Module `{_ConfConstGeneral.name_protoprimer_package}` is missing in `venv`. "
                f"{_get_import_error_hint(_ConfConstGeneral.name_protoprimer_package)} "
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
            )
            # FT_21_75_54_18.instant_scenario.md:
            # No module => no update:
            return False

        # Use generator from an immutable (source) `primer_kernel`
        # instead of the current local (target) `proto_kernel` module to avoid:
        # generated code inside generated code inside generated code ...
        generated_content_single_header: str = protoprimer.primer_kernel._ConfConstGeneral.func_get_proto_kernel_generated_boilerplate_single_header(protoprimer.primer_kernel)
        generated_content_multiple_body: str = protoprimer.primer_kernel._ConfConstGeneral.func_get_proto_kernel_generated_boilerplate_multiple_body(protoprimer.primer_kernel)

        # Use `primer_kernel` from installed package as the source for `proto_kernel` update:
        primer_kernel_abs_path = os.path.abspath(str(protoprimer.primer_kernel.__file__))
        primer_kernel_text: str = _read_text_file(primer_kernel_abs_path)
        proto_kernel_text_old: str = _read_text_file(state_proto_kernel_file_abs_path_inited)

        # Update body:
        proto_kernel_text_with_body = _replace_multiple_body_in_empty_lines(
            input_text=primer_kernel_text,
            boilerplate_text=generated_content_multiple_body,
            min_lines_between=_ConfConstGeneral.min_lines_between_generated_boilerplate,
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        # Update header:
        proto_kernel_text_new = _replace_single_header_in_empty_lines(
            input_text=proto_kernel_text_with_body,
            boilerplate_text=generated_content_single_header,
        )

        _logger.debug(f"writing `primer_kernel_abs_path` [{primer_kernel_abs_path}] over `state_proto_kernel_file_abs_path_inited` [{state_proto_kernel_file_abs_path_inited}]")
        _write_text_file(
            file_path=state_proto_kernel_file_abs_path_inited,
            file_data=proto_kernel_text_new,
        )

        is_updated: bool = proto_kernel_text_old != proto_kernel_text_new
        return is_updated


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_proto_kernel_updated_not_is_app(_AbstractCachingStateNode[bool]):

    _state_name = staticmethod(lambda: _EnvState.state_proto_kernel_updated.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:
        return False


# noinspection PyPep8Naming
class _Factory_state_proto_kernel_updated(_NodeFactory[bool]):

    def create_state_node(self) -> _StateNode[bool]:
        if self.env_ctx._is_app:
            return _Node_state_proto_kernel_updated_is_app(self.env_ctx)
        else:
            return _Node_state_proto_kernel_updated_not_is_app(self.env_ctx)


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_stride_src_updated_reached(_AbstractCachingStateNode[_StateStride]):

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_input_start_id_var_loaded.name,
            _EnvState.state_proto_kernel_file_abs_path_inited.name,
            _EnvState.state_local_venv_dir_abs_path_inited.name,
            _EnvState.state_proto_kernel_updated.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_stride_src_updated_reached.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:

        state_stride_src_updated_reached: _StateStride = _StateStride.stride_src_updated

        if self.env_ctx.has_stride_reached(next_stride=state_stride_src_updated_reached):
            return self.env_ctx.set_max_stride(state_stride_src_updated_reached)

        state_proto_kernel_file_abs_path_inited: str = self.eval_parent_state(_EnvState.state_proto_kernel_file_abs_path_inited.name)

        state_local_venv_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_local_venv_dir_abs_path_inited.name)

        venv_path_to_python: str = os.path.join(
            state_local_venv_dir_abs_path_inited,
            _ConfConstGeneral.file_rel_path_venv_python,
        )

        state_input_start_id_var_loaded: str = self.eval_parent_state(_EnvState.state_input_start_id_var_loaded.name)

        return _switch_python(
            curr_python_path=venv_path_to_python,
            next_py_exec=self.env_ctx.set_max_stride(state_stride_src_updated_reached),
            next_python_path=venv_path_to_python,
            start_id=state_input_start_id_var_loaded,
            proto_kernel_abs_file_path=state_proto_kernel_file_abs_path_inited,
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_input_command_line_is_app(_AbstractCachingStateNode[str]):

    _parent_states = staticmethod(lambda: [_EnvState.state_args_parsed.name])
    _state_name = staticmethod(lambda: _EnvState.state_input_command_line.name)

    def _eval_state_once(self) -> _ValueType:
        state_args_parsed: argparse.Namespace = self.eval_parent_state(_EnvState.state_args_parsed.name)
        return getattr(
            state_args_parsed,
            _ParsedArg.name_shell_command.value,
            None,
        )


# noinspection PyPep8Naming
@_conditional_factory
class _Node_state_input_command_line_not_is_app(_AbstractCachingStateNode[str]):
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _state_name = staticmethod(lambda: _EnvState.state_input_command_line.name)

    def _eval_state_once(self) -> _ValueType:
        return None


# noinspection PyPep8Naming
class _Factory_state_input_command_line(_NodeFactory[str]):

    def create_state_node(self) -> _StateNode[_ValueType]:
        if self.env_ctx._is_app:
            return _Node_state_input_command_line_is_app(self.env_ctx)
        else:
            return _Node_state_input_command_line_not_is_app(self.env_ctx)


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_command_executed(_AbstractCachingStateNode[int]):
    """
    If `_ParsedArg.name_shell_command`, this state replaces the current process with a shell executing the given command.
    """
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_local_venv_dir_abs_path_inited.name,
            _EnvState.state_local_cache_dir_abs_path_inited.name,
            _EnvState.state_stride_src_updated_reached.name,
            _EnvState.state_input_command_line.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_command_executed.name)

    def _eval_state_once(self) -> _ValueType:

        assert self.env_ctx.get_stride().value >= _StateStride.stride_src_updated.value

        command_line: str | None = self.eval_parent_state(_EnvState.state_input_command_line.name)

        state_local_venv_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_local_venv_dir_abs_path_inited.name)

        state_local_cache_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_local_cache_dir_abs_path_inited.name)

        shell_driver: _ShellDriverBase = _get_shell_driver(state_local_cache_dir_abs_path_inited)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        return shell_driver.run_shell(
            False,
            command_line,
            state_local_venv_dir_abs_path_inited,
        )


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_client_func_executed(_AbstractCachingStateNode[int]):
    """
    Supports simplified `boot_env` via `client_func`.

    FT_85_17_35_21.boot_env.md
    """

    _parent_states = staticmethod(
        lambda: [
            _TargetState.target_proto_bootstrap_completed.value.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_client_func_executed.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:
        assert self.env_ctx._client_func is not None
        exit_code = self.env_ctx._client_func()
        return exit_code if exit_code is not None else 0


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_shell_executed(_AbstractCachingStateNode[int]):
    """
    For `_ExecOperation.op_shell`: replaces the current process with an interactive shell
    (with activated `venv`), optionally running `_ParsedArg.name_shell_command` in it.
    """

    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_local_venv_dir_abs_path_inited.name,
            _EnvState.state_local_cache_dir_abs_path_inited.name,
            _EnvState.state_stride_src_updated_reached.name,
            _EnvState.state_input_command_line.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_shell_executed.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _eval_state_once(self) -> _ValueType:

        assert self.env_ctx.get_stride().value >= _StateStride.stride_src_updated.value

        command_line: str | None = self.eval_parent_state(_EnvState.state_input_command_line.name)

        state_local_venv_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_local_venv_dir_abs_path_inited.name)

        state_local_cache_dir_abs_path_inited: str = self.eval_parent_state(_EnvState.state_local_cache_dir_abs_path_inited.name)

        shell_driver: _ShellDriverBase = _get_shell_driver(state_local_cache_dir_abs_path_inited)

        return shell_driver.run_shell(
            True,
            command_line,
            state_local_venv_dir_abs_path_inited,
        )


# noinspection PyPep8Naming
@_trivial_factory
class _Node_state_start_executed(_AbstractCachingStateNode[int]):
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _parent_states = staticmethod(
        lambda: [
            _EnvState.state_args_parsed.name,
            _EnvState.state_proto_kernel_file_abs_path_inited.name,
            _EnvState.state_local_venv_dir_abs_path_inited.name,
            _EnvState.state_local_cache_dir_abs_path_inited.name,
            _EnvState.state_stride_src_updated_reached.name,
        ]
    )
    _state_name = staticmethod(lambda: _EnvState.state_start_executed.name)

    def _eval_state_once(self) -> _ValueType:

        assert self.env_ctx.get_stride().value >= _StateStride.stride_src_updated.value

        state_args_parsed: argparse.Namespace = self.eval_parent_state(_EnvState.state_args_parsed.name)
        main_func: str = getattr(state_args_parsed, _ParsedArg.name_main_func.value)

        (
            module_name,
            func_name,
        ) = _parse_main_func(
            main_func,
            allow_default_proto_main=False,
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        state_proto_kernel_file_abs_path_inited: str = self.eval_parent_state(_EnvState.state_proto_kernel_file_abs_path_inited.name)

        # Provide consistent environment for `selected_main`:
        os.environ[EnvVar.var_PROTOPRIMER_PROTO_KERNEL.value] = state_proto_kernel_file_abs_path_inited
        os.environ[EnvVar.var_PROTOPRIMER_MAIN_FUNC.value] = main_func

        selected_module = importlib.import_module(module_name)
        selected_main = getattr(selected_module, func_name)

        target_args: list = getattr(state_args_parsed, _ParsedArg.name_target_args.value)
        sys.argv = [sys.argv[0]] + target_args

        selected_main()

        return 0


########################################################################################################################


class _EnvState(enum.Enum):
    """
    Environment states to be reached during the bootstrap process.
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    NOTE: Only `str` names of the enum items are supposed to be used (any value is ignored).
    The value of `_AbstractCachingStateNode` assigned is the default implementation for the state,
    and the only reason it is assigned is purely for the quick navigation across the source code in the IDE.

    FT_68_54_41_96.state_dependency.md

    TODO: FT_77_15_06_50.dynamic_DAG.md:
          Currently, this enum class maps "state name" -> "impl class" directly.
          In the future, it may change to "state name" -> "impl factory" instead.
    """

    state_input_py_exec_var_loaded = _Node_state_input_py_exec_var_loaded

    state_is_app_defined = _Node_state_is_app_defined

    state_input_is_stderr_log_enabled = _Node_state_input_is_stderr_log_enabled

    state_input_stderr_log_level_var_loaded = _Node_state_input_stderr_log_level_var_loaded

    state_default_stderr_log_handler_configured = _Node_state_default_stderr_log_handler_configured
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    state_args_parsed = _Factory_state_args_parsed

    state_input_stderr_log_level_eval_finalized = _Factory_state_input_stderr_log_level_eval_finalized

    state_input_stderr_log_level_handler_configured = _Node_state_input_stderr_log_level_handler_configured

    state_input_exec_operation_loaded = _Factory_state_input_exec_operation_loaded

    state_print_conf_finalized = _Factory_state_print_conf_finalized

    state_prepare_venv_finalized = _Factory_state_prepare_venv_finalized

    state_input_final_state_eval_finalized = _Factory_state_input_final_state_eval_finalized

    state_func_boot_env_executed = _Node_state_func_boot_env_executed

    state_func_start_app_executed = _Factory_state_func_start_app_executed

    state_func_call_lib_executed = _Factory_state_func_call_lib_executed

    # Special case: triggers everything:
    state_everything_executed = _Factory_state_everything_executed
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    state_input_start_id_var_loaded = _Node_state_input_start_id_var_loaded

    state_input_proto_kernel_file_abs_path_var_loaded = _Node_state_input_proto_kernel_file_abs_path_var_loaded

    # restart: `_StateStride.stride_py_unknown` -> `_StateStride.stride_py_arbitrary`:
    state_stride_py_arbitrary_reached = _Factory_state_stride_py_arbitrary_reached

    state_proto_kernel_file_abs_path_inited = _Factory_state_proto_kernel_file_abs_path_inited

    # UC_71_59_90_97.generated_entry_script.md
    state_wrap_executed = _Node_state_wrap_executed

    state_primer_conf_file_abs_path_inited = _Node_state_primer_conf_file_abs_path_inited

    # `_ConfLeap.leap_primer`:
    state_primer_conf_file_data_loaded = _Node_state_primer_conf_file_data_loaded

    state_ref_root_dir_abs_path_inited = _Node_state_ref_root_dir_abs_path_inited

    state_global_conf_dir_abs_path_inited = _Node_state_global_conf_dir_abs_path_inited
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    state_global_conf_file_abs_path_inited = _Node_state_global_conf_file_abs_path_inited

    # `_ConfLeap.leap_client`:
    state_client_conf_file_data_loaded = _Node_state_client_conf_file_data_loaded

    state_selected_env_dir_rel_path_inited = _Factory_state_selected_env_dir_rel_path_inited

    state_local_conf_dir_abs_path_inited = _Factory_state_local_conf_dir_abs_path_inited

    state_local_conf_file_abs_path_inited = _Factory_state_local_conf_file_abs_path_inited

    # `_ConfLeap.leap_env`:
    state_env_conf_file_data_loaded = _Node_state_env_conf_file_data_loaded

    state_required_python_version_inited = _Node_state_required_python_version_inited

    # FT_72_45_12_06.python_executable.md
    state_python_selector_file_abs_path_inited = _Node_state_python_selector_file_abs_path_inited

    state_selected_python_file_abs_path_inited = _Node_state_selected_python_file_abs_path_inited
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # TODO: TODO_20_07_74_69.configure_dirs_at_client_level.md:
    # TODO: log, tmp, venv, ... dirs should better be configured at client level:
    state_local_venv_dir_abs_path_inited = _Node_state_local_venv_dir_abs_path_inited

    # TODO: TODO_20_07_74_69.configure_dirs_at_client_level.md:
    # TODO: log, tmp, venv, ... dirs should better be configured at client level:
    state_local_log_dir_abs_path_inited = _Node_state_local_log_dir_abs_path_inited

    # TODO: TODO_20_07_74_69.configure_dirs_at_client_level.md:
    # TODO: log, tmp, venv, ... dirs should better be configured at client level:
    state_local_run_dir_abs_path_inited = _Node_state_local_run_dir_abs_path_inited

    # TODO: TODO_20_07_74_69.configure_dirs_at_client_level.md:
    # TODO: log, tmp, venv, ... dirs should better be configured at client level:
    state_local_tmp_dir_abs_path_inited = _Node_state_local_tmp_dir_abs_path_inited

    # TODO: TODO_20_07_74_69.configure_dirs_at_client_level.md:
    # TODO: log, tmp, venv, ... dirs should better be configured at client level:
    state_local_cache_dir_abs_path_inited = _Node_state_local_cache_dir_abs_path_inited

    state_venv_driver_inited = _Node_state_venv_driver_inited
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    state_version_constraints_file_basename_inited = _Node_state_version_constraints_file_basename_inited

    state_project_descriptors_inited = _Node_state_project_descriptors_inited

    state_install_specs_inited = _Node_state_install_specs_inited

    # `_ConfLeap.leap_derived`:
    state_derived_conf_data_loaded = _Factory_state_derived_conf_data_loaded

    state_effective_conf_data_printed = _Node_state_effective_conf_data_printed

    state_default_file_log_handler_configured = _Node_state_default_file_log_handler_configured

    # TODO: TODO_73_71_31_84.exec_operation_check_or_info.md:
    # TODO: Add a (replaceable) env_check step to execute before switching to `_StateStride.stride_py_required`.

    # restart: `_StateStride.stride_py_arbitrary` -> `_StateStride.stride_py_required`:
    state_stride_py_required_reached = _Factory_state_stride_py_required_reached

    state_reset_triggered = _Factory_state_reset_triggered
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    state_venv_driver_prepared = _Factory_state_venv_driver_prepared

    # restart: `_StateStride.stride_py_required` -> `_StateStride.stride_py_venv`:
    state_stride_py_venv_reached = _Factory_state_stride_py_venv_reached

    state_protoprimer_package_installed = _Factory_state_protoprimer_package_installed

    state_version_constraints_generated = _Factory_state_version_constraints_generated

    # restart: `_StateStride.stride_py_venv` -> `_StateStride.stride_deps_updated`:
    # TODO: TODO_49_40_51_46.rename_state_names_to_final.md:
    # TODO: rename - "reached" sounds weird (and makes no sense):
    state_stride_deps_updated_reached = _Factory_state_stride_deps_updated_reached

    # TODO: TODO_49_40_51_46.rename_state_names_to_final.md:
    # TODO: rename according to the final name:
    state_proto_kernel_updated = _Factory_state_proto_kernel_updated

    # restart: `_StateStride.stride_deps_updated` -> `_StateStride.stride_src_updated`:
    state_stride_src_updated_reached = _Node_state_stride_src_updated_reached
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    state_input_command_line = _Factory_state_input_command_line

    state_command_executed = _Node_state_command_executed

    state_client_func_executed = _Node_state_client_func_executed

    state_shell_executed = _Node_state_shell_executed

    state_start_executed = _Node_state_start_executed


class _TargetState(enum.Enum):
    """
    Special `_EnvState`-s.
    """

    # A special state that triggers execution of everything else:
    target_everything_executed = _EnvState.state_everything_executed

    # FT_85_17_35_21.call_lib.md
    # FT_00_22_19_59.derived_config.md
    target_derived_config_loaded = _EnvState.state_derived_conf_data_loaded
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # # FT_05_08_64_67.start_app.md
    target_venv_activated = _EnvState.state_stride_py_venv_reached

    # FT_85_17_35_21.boot_env.md
    # The final state before switching to `_PrimerRuntime.runtime_meta`:
    target_proto_bootstrap_completed = _EnvState.state_command_executed


class _StateGraph:
    """
    It is a graph, which must be a DAG.
    """

    def __init__(self):
        self.state_nodes: dict[str, _StateNode] = {}
        self.state_factories: dict[str, _NodeFactory] = {}

    def register_factory(
        self,
        state_name: str,
        state_factory: _NodeFactory,
        # TODO: FT_77_15_06_50.dynamic_DAG.md:
        #       This use_case may become obsolete if we use "state name" -> "impl factory" naming
        #       where the factory cannot be replaced (currently, it is "state name" -> "impl class" directly).
        replace_existing: bool = False,
    ) -> _NodeFactory | None:
        if state_name in self.state_factories:
            if replace_existing:
                # See: UC_27_40_17_59.replace_by_new_and_use_old.md:
                existing_factory = self.state_factories[state_name]
                self.state_factories[state_name] = state_factory
                return existing_factory
            else:
                raise AssertionError(f"[{_NodeFactory.__name__}] for [{state_name}] is already registered.")
        else:
            self.state_factories[state_name] = state_factory
            return None
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def get_state_factory(
        self,
        state_name: str,
    ) -> _NodeFactory:
        return self.state_factories[state_name]

    def get_state_node(
        self,
        state_name: str,
    ) -> _StateNode:
        if state_name not in self.state_nodes:
            self.state_nodes[state_name] = self.state_factories[state_name].create_state_node()
            _logger.debug(f"instantiated `state_node` class [{self.state_nodes[state_name].__class__}] for `state_name` [{state_name}]")
        return self.state_nodes[state_name]

    def eval_state(
        self,
        state_name: str,
    ) -> typing.Any:
        try:
            state_node = self.get_state_node(state_name)
        except KeyError:
            _logger.error(f"`state_name` [{state_name}] is not registered.")
            raise
        return state_node.eval_own_state()
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

class _EnvContext:
    """
    Transient state used by `_NodeFactory`-ies during DAG evaluation.

    FT_77_15_06_50.dynamic_DAG.md
    """

    def __init__(self):
        """
        Most of the field values here are conceptually "graph coordinates"
        that affect what implementation is selected by `_NodeFactory`.
        """

        # Must be set on `_EnvContext` creation before any `_EnvState` evaluation:
        self._entry_func: _EntryFunc | None = None

        # Set by `_EnvState.state_input_py_exec_var_loaded`:
        self._state_stride: _StateStride | None = None

        # Set by `_EnvState.state_is_app_defined`:
        # FT_58_74_37_70.boot_vs_start.md
        # FT_62_88_55_10.CLI_compatibility.md
        # FT_93_57_03_75.app_vs_lib.md
        # TODO: TODO_25_82_21_54.rename_is_app_flag.md:
        # TODO: Rename: `_is_app` is confusing: Is it about user code or `protoprimer` code? It is about `protoprimer`.
        self._is_app: bool | None = None
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        # Set by `_EnvState.state_prepare_venv_finalized`:
        # Roughly:
        # FT_42_03_79_73.reset_env.md: True
        # FT_05_08_64_67.start_app.md: False
        self._prepare_venv: bool | None = None

        self._exec_operation: _ExecOperation | None = None

        # Set by `_EnvState.state_input_is_stderr_log_enabled`:
        self._is_log_enabled: bool | None = None

        # This is an override for default (different value depending on `_EntryFunc`).
        self._forced_final_state: str | None = None

        # Set by `_ContextBuilder.client_func()`:
        # FT_85_17_35_21.boot_env.md
        self._client_func: typing.Callable[[], int | None] | None = None

        # This is an override for global `_proto_kernel_abs_path`.
        # Same as `EnvVar.var_PROTOPRIMER_PROTO_KERNEL`, but for non-restart-able `_EntryFunc.func_call_lib`.
        self._forced_proto_kernel_abs_path: str | None = None
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        self._state_graph: _StateGraph = self._create_state_graph()

        self._register_graph_node_factories()

    def _create_state_graph(self) -> _StateGraph:
        return _StateGraph()

    def _register_graph_node_factories(self):
        """
        Registers factories for all defined `_EnvState`-s.
        """
        for env_state in _EnvState:
            self.register_factory(
                env_state.name,
                env_state.value,
            )

    def eval_state(
        self,
        state_name: str,
    ) -> typing.Any:
        return self._state_graph.eval_state(state_name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def register_factory(
        self,
        state_name: str,
        factory_class: type[_NodeFactory],
        replace_existing: bool = False,
    ) -> _NodeFactory | None:
        return self._state_graph.register_factory(state_name, factory_class(self), replace_existing)

    def get_stride(self) -> _StateStride:
        assert self._state_stride is not None
        return self._state_stride

    def set_max_stride(
        self,
        next_stride: _StateStride,
    ) -> _StateStride:
        if not self.has_stride_reached(next_stride):
            self._state_stride = next_stride
        assert self._state_stride is not None
        _log_stride.set(self._state_stride)
        return self._state_stride
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def has_stride_reached(
        self,
        next_stride: _StateStride,
    ) -> bool:
        """
        `_StateStride.value` is monotonically increasing.
        """
        if self._state_stride is None:
            return False
        return self._state_stride.value >= next_stride.value

    def print_exit_line(
        self,
        exit_code: int,
        test_failure: bool = False,
    ) -> None:
        """
        Print a color-coded status message to stderr.
        """
        if type(exit_code) is not int:
            raise AssertionError("`exit_code` must be an `int`")
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        state_default_stderr_log_handler_configured: logging.Handler = self._state_graph.eval_state(_EnvState.state_default_stderr_log_handler_configured.name)

        status_name: str
        is_reportable: bool
        if exit_code == 0:
            color_status = f"{_TermColor.back_dark_green.value}{_TermColor.fore_dark_black.value}"
            status_name = "SUCCESS"
            is_reportable = state_default_stderr_log_handler_configured.level <= logging.INFO
        else:
            if not test_failure and _is_test_run():
                # Avoid confusing output with "FAILURE" in tests:
                status_name = "TEST_EXIT"
                color_status = f"{_TermColor.back_dark_yellow.value}{_TermColor.fore_dark_black.value}"
            else:
                status_name = "FAILURE"
                color_status = f"{_TermColor.back_dark_red.value}{_TermColor.fore_bright_white.value}"

            is_reportable = state_default_stderr_log_handler_configured.level <= logging.CRITICAL

        if is_reportable:
            print(
                f"{color_status}{status_name}{_TermColor.reset_style.value} [{exit_code}]: {_get_path_to_curr_python()} {_get_script_command_line()}",
                file=sys.stderr,
                flush=True,
            )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

class _ContextBuilder:
    """
    Builder for `_EnvContext`.
    """

    def __init__(self):
        self._env_ctx = _EnvContext()

    def entry_func(self, value: _EntryFunc | None) -> _ContextBuilder:
        self._env_ctx._entry_func = value
        return self

    def state_stride(self, value: _StateStride | None) -> _ContextBuilder:
        self._env_ctx._state_stride = value
        return self

    def is_app(self, value: bool | None) -> _ContextBuilder:
        self._env_ctx._is_app = value
        return self
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def prepare_venv(self, value: bool | None) -> _ContextBuilder:
        self._env_ctx._prepare_venv = value
        return self

    def exec_operation(self, value: _ExecOperation | None) -> _ContextBuilder:
        self._env_ctx._exec_operation = value
        return self

    def is_log_enabled(self, value: bool | None) -> _ContextBuilder:
        self._env_ctx._is_log_enabled = value
        return self

    def forced_final_state(self, value: str | None) -> _ContextBuilder:
        self._env_ctx._forced_final_state = value
        return self

    def forced_proto_kernel_abs_path(self, value: str | None) -> _ContextBuilder:
        self._env_ctx._forced_proto_kernel_abs_path = value
        return self

    def build_context(self) -> _EnvContext:
        assert self._env_ctx._entry_func is not None
        return self._env_ctx
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

class _StateStrideFilter(logging.Filter):
    """
    This filter sets `_StateStride` values for each log entry without filtering any record.
    """

    def filter(
        self,
        record,
    ):
        record.py_exec_name = _StateStride[
            os.getenv(
                EnvVar.var_PROTOPRIMER_PY_EXEC.value,
                _ConfConstInput.default_PROTOPRIMER_PY_EXEC,
            )
        ]
        record.state_stride = _log_stride.get(_StateStride.stride_py_unknown)
        # Do not filter:
        return True

########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
class _UtcTimeFormatter(logging.Formatter):
    """
    Custom formatter with the proper timestamp.
    """

    def __init__(
        self,
        print_date: bool,
        print_time: bool,
        *args,
        **kwargs,
    ):
        super().__init__(
            *args,
            **kwargs,
        )
        self.print_date = print_date
        self.print_time = print_time

    def formatTime(
        self,
        record,
        datefmt=None,
    ):
        if not self.print_date and not self.print_time:
            return ""
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        log_timestamp = datetime.datetime.fromtimestamp(
            record.created,
            datetime.timezone.utc,
        )
        iso_str = log_timestamp.isoformat(timespec="milliseconds").replace(
            "+00:00",
            "Z",
        )

        if self.print_date and self.print_time:
            return iso_str

        date_part, time_part = iso_str.split("T")

        if self.print_date:
            return date_part
        else:
            return time_part


class _DefaultFileLogFormatter(_UtcTimeFormatter):
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def __init__(
        self,
        fmt: str = "%(asctime)s pid:%(process)d %(levelname)s %(filename)s:%(lineno)d %(message)s",
    ):
        super().__init__(
            print_date=True,
            print_time=True,
            fmt=fmt,
        )


class _PrimerFileLogFormatter(_DefaultFileLogFormatter):

    def __init__(self):
        # noinspection SpellCheckingInspection
        super().__init__(
            fmt="%(asctime)s pid:%(process)d %(levelname)s py:%(py_exec_name)s s:%(state_stride)s %(filename)s:%(lineno)d %(message)s",
        )


class _DefaultStderrLogFormatter(_UtcTimeFormatter):
    """
    Custom formatter with color and format based on log level for stderr.
    """
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    color_reset = _TermColor.reset_style.value
    color_set = {
        "CRITICAL": _TermColor.fore_bold_dark_red.value,
        "ERROR": _TermColor.fore_dark_red.value,
        # The default is "WARNING" - see: FT_38_73_38_52.log_verbosity.md
        "WARNING": _TermColor.fore_dark_yellow.value,
        "INFO": _TermColor.fore_dark_green.value,
        "DEBUG": _TermColor.fore_dark_cyan.value,
        # NOTE: `logging.DEBUG` practically the lowest:
        #       *   Level `logging.NOTSET` is 0 and is not printed (effectively, disabled).
        #       *   And numerical levels like 5 (even if printed) have no given names.
    }

    def __init__(
        self,
        verbosity_level: int,
    ):
        super().__init__(
            # Default: least verbose:
            print_date=False,
            print_time=False,
            fmt="%(levelname)s %(message)s",
        )
        info_formatter = _UtcTimeFormatter(
            print_date=False,
            print_time=True,
            fmt="%(asctime)s pid:%(process)d %(levelname)s %(message)s",
        )
        debug_formatter = _UtcTimeFormatter(
            print_date=True,
            print_time=True,
            fmt="%(asctime)s pid:%(process)d %(levelname)s %(filename)s:%(lineno)d %(message)s",
        )
        self.verbose_formatters = {
            # Anything above `logging.INFO` use default (least verbose):
            logging.INFO: info_formatter,
            # Most verbose:
            logging.DEBUG: debug_formatter,
            logging.NOTSET: debug_formatter,
        }
        self.verbosity_level = verbosity_level
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def set_verbosity_level(
        self,
        verbosity_level: int,
    ):
        self.verbosity_level = verbosity_level

    def format(
        self,
        record,
    ):
        # Format the output:
        log_formatter = self.verbose_formatters.get(self.verbosity_level, None)
        if log_formatter is None:
            log_msg = super().format(record)
        else:
            log_msg = log_formatter.format(record)

        # Color the output:
        log_color = self.color_set.get(record.levelname, self.color_reset)
        return f"{log_color}{log_msg}{self.color_reset}"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

class _PrimerStderrLogFormatter(_DefaultStderrLogFormatter):

    def __init__(
        self,
        verbosity_level: int,
    ):
        super().__init__(verbosity_level)
        info_formatter = _UtcTimeFormatter(
            print_date=False,
            print_time=True,
            fmt="%(asctime)s pid:%(process)d %(levelname)s py:%(py_exec_name)s s:%(state_stride)s %(message)s",
        )
        debug_formatter = _UtcTimeFormatter(
            print_date=True,
            print_time=True,
            fmt="%(asctime)s pid:%(process)d %(levelname)s py:%(py_exec_name)s s:%(state_stride)s %(filename)s:%(lineno)d %(message)s",
        )
        self.verbose_formatters = {
            logging.INFO: info_formatter,
            logging.DEBUG: debug_formatter,
            logging.NOTSET: debug_formatter,
        }
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _find_existing_log_handler(
    handler_class: type[logging.StreamHandler],
    formatter_class: type,
) -> logging.StreamHandler | None:
    """
    Prevent duplicate handler (when `os.execv*` calls restart `main` again in tests).
    """
    if os.environ.get(EnvVar.var_PROTOPRIMER_MOCKED_RESTART.value, None) is None:
        return None
    log_handler: logging.Handler
    for log_handler in _logger.handlers:
        if isinstance(log_handler, handler_class):
            if isinstance(log_handler.formatter, formatter_class):
                return log_handler
    return None


def _configure_primer_stderr_log_handler(state_input_stderr_log_level_var_loaded: int) -> logging.Handler:
    """
    Implements for `stderr` log: FT_38_73_38_52.log_verbosity.md
    """
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # Log everything (the filters are supposed to be set on output handlers instead):
    _logger.setLevel(logging.NOTSET)

    stderr_handler: logging.StreamHandler | None = _find_existing_log_handler(
        logging.StreamHandler,
        _PrimerStderrLogFormatter,
    )

    if stderr_handler is None:
        stderr_handler = logging.StreamHandler(sys.stderr)
        assert stderr_handler is not None
        stderr_handler.addFilter(_StateStrideFilter())
        stderr_handler.setFormatter(_PrimerStderrLogFormatter(state_input_stderr_log_level_var_loaded))
        _logger.addHandler(stderr_handler)

    stderr_handler.setLevel(state_input_stderr_log_level_var_loaded)
    return stderr_handler


def _configure_primer_file_log_handler(
    script_name: str,
    state_input_start_id_var_loaded: str,
    state_input_stderr_log_level_handler_configured: logging.Handler,
    state_local_log_dir_abs_path_inited: str,
) -> logging.Handler:
    """
    Implements for log file: FT_38_73_38_52.log_verbosity.md
    """
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    log_file_basename = f"{script_name}.{state_input_start_id_var_loaded}.log"
    log_file_abs_path = os.path.join(
        state_local_log_dir_abs_path_inited,
        log_file_basename,
    )

    # TODO: TODO_43_30_90_54.configure_max_file_log_level.md:
    # TODO: Configure MAX file log level in the config file (NOTE: the higher the level the fewer the log entries):
    file_log_level: int = logging.INFO
    # Increase the log level at most to what is used by stderr:
    if state_input_stderr_log_level_handler_configured.level < file_log_level:
        file_log_level = state_input_stderr_log_level_handler_configured.level

    file_handler: logging.StreamHandler | None = _find_existing_log_handler(
        logging.FileHandler,
        _PrimerFileLogFormatter,
    )

    if file_handler is None:
        os.makedirs(
            state_local_log_dir_abs_path_inited,
            exist_ok=True,
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        if not os.path.exists(log_file_abs_path):
            # Explain missing logs to avoid confusion:
            _write_text_file(
                log_file_abs_path,
                f"""
{_ConfConstGeneral.log_section_delimiter} file log starts at [{_StateStride.stride_py_arbitrary.name}] after its config is resolved {_ConfConstGeneral.log_section_delimiter}

""",
            )

        file_handler = logging.FileHandler(log_file_abs_path, encoding=_ConfConstGeneral.encoding_text)
        assert file_handler is not None
        file_handler.addFilter(_StateStrideFilter())
        file_handler.setFormatter(_PrimerFileLogFormatter())
        _logger.addHandler(file_handler)

    file_handler.setLevel(file_log_level)
    return file_handler


def _rename_to_moved_state_name(state_name: str) -> str:
    """
    See UC_27_40_17_59.replace_by_new_and_use_old.md
    """
    return f"_{state_name}"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _missing_conf_file_message(file_abs_path: str) -> str:
    return f"File [{file_abs_path}] does not exist - use [{_ExecOperation.op_eval.value}] exec operation for description."


def _warn_once_at_state_stride(
    log_message,
    state_stride: _StateStride,
) -> None:
    if state_stride == _StateStride.stride_py_arbitrary:
        _logger.warning(log_message)


def _can_print_effective_config(state_node: _StateNode, state_print_conf_finalized: bool) -> bool:
    """
    See: FT_19_44_42_19.effective_config.md
    """

    return (
        state_node.env_ctx.get_stride()
        # `_StateStride.stride_py_arbitrary` ensures that the path to `proto_kernel` is outside `venv`:
        == _StateStride.stride_py_arbitrary
        and state_print_conf_finalized
    )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _find_python_version_file(curr_dir_any_path=".") -> str | None:
    """
    Walks up the directory tree to find the path to a `.python-version` file.
    """

    # Use abs path to ensure we can reach the root:
    curr_dir_abs_path: str = os.path.abspath(curr_dir_any_path)

    while True:
        file_abs_path = os.path.join(
            curr_dir_abs_path,
            _ConfConstGeneral.python_version_file_basename,
        )

        if os.path.isfile(file_abs_path):
            return file_abs_path

        # Walk up one level:
        parent_dir_abs_path = os.path.dirname(curr_dir_abs_path)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        # If the walk did not work, we hit the root:
        if parent_dir_abs_path == curr_dir_abs_path:
            break

        curr_dir_abs_path = parent_dir_abs_path

    return None


def _switch_python(
    curr_python_path: str,
    next_py_exec: _StateStride,
    next_python_path: str,
    start_id: str,
    proto_kernel_abs_file_path: str | None,
    required_environ: dict | None = None,
) -> _StateStride:
    """
    It always "returns" `next_py_exec` (or fails).
    """
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    curr_py_exec: _StateStride = _StateStride[
        os.getenv(
            EnvVar.var_PROTOPRIMER_PY_EXEC.value,
            _ConfConstInput.default_PROTOPRIMER_PY_EXEC,
        )
    ]

    # TODO: TODO_69_28_79_76.skip_exec_argv_args_with_same_value.md:
    # TODO: Do not add args if they have been parsed and already have the same value:
    exec_argv: list[str] = [
        next_python_path,
        # FT_28_25_63_06.isolated_python.md:
        # This CLI arg is not added to `sys.argv` of the next `python` process
        # (instead, it simply sets `sys.flags.isolated`):
        "-I",
    ]
    # FT_41_45_81_49.trace_mode.md:
    trace_execution_value: str = os.environ.get(EnvVar.var_PROTOPRIMER_TRACE_EXECUTION.value, "")
    if trace_execution_value != "" and trace_execution_value.lower() not in ("true", "false"):
        _logger.warning(f"`{EnvVar.var_PROTOPRIMER_TRACE_EXECUTION.value}` value [{trace_execution_value}] is ignored: use `true` or `false`")
    if trace_execution_value.lower() == "true":
        exec_argv.extend(
            [
                "-m",
                "trace",
                "--trace",
            ]
        )
    exec_argv.extend(sys.argv)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    if required_environ is None:
        required_environ = os.environ.copy()
    assert isinstance(required_environ, dict)

    required_environ[EnvVar.var_PROTOPRIMER_PY_EXEC.value] = next_py_exec.name
    required_environ[EnvVar.var_PROTOPRIMER_START_ID.value] = start_id
    if proto_kernel_abs_file_path is not None:
        required_environ[EnvVar.var_PROTOPRIMER_PROTO_KERNEL.value] = proto_kernel_abs_file_path

    _logger.info(f"switching from current `python` executable [{curr_python_path}][{curr_py_exec.name}] to [{next_python_path}][{next_py_exec.name}] with `{EnvVar.var_PROTOPRIMER_PROTO_KERNEL.value}`[{proto_kernel_abs_file_path}] exec_argv: {exec_argv}" "\n" "\n" f"{_ConfConstGeneral.log_section_delimiter} before: [{curr_py_exec.name}] <<< restart >>> after: [{next_py_exec.name}] {_ConfConstGeneral.log_section_delimiter}" "\n")

    # FT_41_45_81_49.trace_mode.md
    # ensure `stdout` data is not lost on `os.execve`
    sys.stdout.flush()

    if _ConfConstGeneral.is_os_windows:
        # FT_06_21_47_71.windows_support.md:
        # no real `exec()` on Windows: run a child and exit with its code
        completed_process = subprocess.run(
            exec_argv,
            env=required_environ,
        )
        sys.exit(completed_process.returncode)
    else:
        os.execve(
            path=next_python_path,
            argv=exec_argv,
            env=required_environ,
        )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    # When `os.execve` is mocked:
    # noinspection PyUnreachableCode
    return next_py_exec


def _skip_python(
    log_message: str,
    curr_py_exec: _StateStride,
    next_py_exec: _StateStride,
) -> _StateStride:
    _logger.info(f"{log_message}: skip `python` executable switch from [{curr_py_exec.name}] to [{next_py_exec.name}]")
    return next_py_exec


def _get_file_name_timestamp():
    """
    Generate a timestamp acceptable to be embedded into a filename.
    """

    now_utc = datetime.datetime.now(datetime.timezone.utc)
    file_timestamp = now_utc.strftime("%Y%m%dT%H%M%S") + "Z"
    return file_timestamp
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _get_default_start_id():
    return f"{_get_file_name_timestamp()}.{os.getpid()}"


def _is_same_path_text(
    one_path: str,
    other_path: str,
) -> bool:
    # FT_06_21_47_71.windows_support.md:
    # text comparison of paths ignores case and slash kind on Windows
    return os.path.normcase(one_path) == os.path.normcase(other_path)


def _is_sub_path(
    abs_sub_path: str,
    abs_base_base: str,
) -> bool:
    try:
        _rel_path(
            abs_sub_path,
            abs_base_base,
        )
        return True
    except ValueError:
        return False
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _rel_path(
    target_any_path: str,
    source_any_path: str,
) -> str:
    """
    `PurePath` compares `str` paths (without looking at the filesystem or resolving symlinks).
    """
    return str(pathlib.PurePath(target_any_path).relative_to(pathlib.PurePath(source_any_path)))


def _is_same_file(
    l_abs_path: str,
    r_abs_path: str,
) -> bool:
    return pathlib.Path(l_abs_path).samefile(pathlib.Path(r_abs_path))


def _get_path_to_curr_python() -> str:
    return sys.executable
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _get_path_to_base_python() -> str:

    executable_basename: str = os.path.basename(sys.executable)

    # Try the current `executable_basename` first.
    # In some cases (e.g. on `macOS` with `homebrew`),
    # there are no simple basenames like `python`.
    # Instead, there are versioned ones like `python3.10`:
    path_to_next_python: str = os.path.join(
        sys.base_prefix,
        _ConfConstGeneral.file_rel_path_base_python_bin,
        executable_basename,
    )
    if os.path.exists(path_to_next_python):
        return path_to_next_python

    path_to_next_python = os.path.join(
        sys.base_prefix,
        _ConfConstGeneral.file_rel_path_base_python_bin,
        _ConfConstGeneral.name_python_executable,
    )
    return path_to_next_python
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _get_script_command_line():
    return _get_shell_command_line(sys.argv)


def _get_shell_command_line(arg_list: list[str]):
    command_line = " ".join(shlex.quote(arg_item) for arg_item in arg_list)
    return command_line


def _read_json_file(file_path: str) -> dict:
    with open(file_path, "r", encoding=_ConfConstGeneral.encoding_text) as file_obj:
        return json.load(file_obj)


def _write_json_file(
    file_path: str,
    file_data: dict,
) -> None:
    with open(file_path, "w", encoding=_ConfConstGeneral.encoding_text, newline=_ConfConstGeneral.text_eol) as file_obj:
        json.dump(
            file_data,
            file_obj,
            indent=4,
        )
        file_obj.write("\n")
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _read_text_file(file_path: str) -> str:
    with open(file_path, "r", encoding=_ConfConstGeneral.encoding_text) as file_obj:
        return file_obj.read()


def _write_text_file(
    file_path: str,
    file_data: str,
) -> None:
    with open(file_path, "w", encoding=_ConfConstGeneral.encoding_text, newline=_ConfConstGeneral.text_eol) as file_obj:
        file_obj.write(file_data)


def _is_blank_line(line: str) -> bool:
    stripped = line.strip()
    return stripped == "" or stripped == "#"


def _replace_single_header_in_empty_lines(
    input_text: str,
    boilerplate_text: str,
) -> str:
    """
    FT_56_85_65_41.generated_boilerplate.md
    """
    input_lines = input_text.splitlines()
    boilerplate_lines = boilerplate_text.strip("\n").splitlines()
    boilerplate_height = len(boilerplate_lines)
    output_lines = input_lines[:1] + boilerplate_lines + input_lines[1 + boilerplate_height :]
    return "\n".join(output_lines) + "\n"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _replace_multiple_body_in_empty_lines(
    input_text: str,
    boilerplate_text: str,
    min_lines_between: int,
) -> str:
    """
    FT_56_85_65_41.generated_boilerplate.md
    """
    input_lines = input_text.splitlines()
    boilerplate_line = boilerplate_text.strip("\n").splitlines()
    output_lines = []
    lines_since_last = 0
    line_i = 0
    while line_i < len(input_lines):
        input_line = input_lines[line_i]
        if lines_since_last >= min_lines_between and _is_blank_line(input_line):
            output_lines.extend(boilerplate_line)
            lines_since_last = 0
            line_i += 1
        else:
            output_lines.append(input_line)
            lines_since_last += 1
            line_i += 1
    return "\n".join(output_lines) + "\n"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _assert_proto_kernel_is_stand_alone(proto_kernel_abs_path: str) -> None:
    import site

    normalized_path = os.path.realpath(proto_kernel_abs_path)

    package_dirs = site.getsitepackages()
    package_dirs.append(site.getusersitepackages())

    for package_dir in package_dirs:
        if normalized_path.startswith(os.path.realpath(package_dir)):
            raise AssertionError(f"`proto_kernel_abs_path` [{proto_kernel_abs_path}] cannot be from site packages [{package_dir}]")


def _is_venv() -> bool:
    # NOTE: `VIRTUAL_ENV` is not asserted because it is only set for `shell` by `source`-ing `venv/bin/activate`.
    #       Most of the commands avoid using `shell` (that is the goal for `protoprimer`).
    # NOTE: Restriction on `field_selected_python_file_abs_path`: it should not lead to `venv/bin/python`.
    #       It should use `sys.base_prefix` - see `_get_path_to_base_python`.
    # TODO: TODO_15_25_41_72.convert_selected_python_to_base_python.md:
    # TODO: Maybe it is possible to convert `field_selected_python_file_abs_path` to its base version automatically?
    if sys.prefix != sys.base_prefix:
        return True
    else:
        return False
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _is_uv_venv(venv_cfg_file_abs_path: str) -> bool:
    with open(venv_cfg_file_abs_path, "r", encoding=_ConfConstGeneral.encoding_text) as cfg_file:
        for file_line in cfg_file:
            if file_line.strip().startswith(f"{_ConfConstGeneral.name_uv_package} ="):
                return True
    return False


def _is_pip_venv(venv_cfg_file_abs_path: str) -> bool:
    # Not sure how to check if it regular `venv` other than saying it is not by `uv`:
    return not _is_uv_venv(venv_cfg_file_abs_path)


def _is_test_run() -> bool:
    """
    See: FT_83_60_72_19.test_perimeter.md
    """
    return _ConfConstGeneral.pytest_module in sys.modules

########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
def _get_venv_type(local_venv_dir_abs_path: str) -> VenvDriverType:
    venv_cfg_file_abs_path = os.path.join(
        local_venv_dir_abs_path,
        _ConfConstGeneral.venv_config_file_basename,
    )
    if not os.path.exists(venv_cfg_file_abs_path):
        raise AssertionError(f"File [{venv_cfg_file_abs_path}] does not exist")

    if _is_uv_venv(venv_cfg_file_abs_path):
        return VenvDriverType.venv_uv
    elif _is_pip_venv(venv_cfg_file_abs_path):
        return VenvDriverType.venv_pip
    else:
        raise AssertionError(f"Cannot determine `venv` type by file [{venv_cfg_file_abs_path}]")


def _get_python_version(path_to_python: str) -> tuple[int, int, int]:
    """
    Executes a `python` binary and retrieves its version as a numeric tuple.
    """
    import ast
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    cmd_args: list[str] = [
        path_to_python,
        "-c",
        "import sys; print(tuple(sys.version_info[:3]))",
    ]
    cmd_output: str = subprocess.check_output(
        cmd_args,
        universal_newlines=True,
    )
    python_version: tuple[int, int, int] = ast.literal_eval(cmd_output.strip())
    assert (
        isinstance(python_version, tuple)
        and len(python_version) == 3
        and all(isinstance(i, int) for i in python_version)
        #
    ), f"invalid `python` version format: {python_version}"
    return python_version


# noinspection PyTypeChecker
def _parse_python_version(python_version: str) -> tuple[int, int, int]:
    """
    Converts a `str` version "X.Y.Z" into a `tuple` of integers (X, Y, Z) handling:
    *   "3.13.4-beta" -> (3, 13, 4,)
    *   "3" -> (3, 0, 0,)
    """
    import re
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    def _parse_version_int(version_part: str) -> int:
        number_match = re.search(r"\d+", version_part)
        return int(number_match.group()) if number_match else 0

    version_parts: tuple[str, str, str] = tuple((python_version.split(".") + ["0", "0", "0"])[:3])
    version_tuple: tuple[int, int, int] = tuple(_parse_version_int(part) for part in version_parts)
    return version_tuple


def _parse_python_version_prefix(python_version: str) -> tuple[int, ...]:
    """
    Unlike `_parse_python_version`, does NOT zero-pad missing components:
    *   "3" -> (3,)
    *   "3.11" -> (3, 11,)
    *   "3.11.4" -> (3, 11, 4,)
    """
    import re

    def _parse_version_int(version_part: str) -> int:
        number_match = re.search(r"\d+", version_part)
        return int(number_match.group()) if number_match else 0
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    return tuple(_parse_version_int(part) for part in python_version.split("."))[:3]


def _assert_python_version_matches(
    python_file_abs_path: str,
    required_python_version: str,
) -> None:
    """
    Verify `python_file_abs_path` satisfies `required_python_version`.
    """
    required_version_prefix: tuple[int, ...] = _parse_python_version_prefix(required_python_version)
    actual_version: tuple[int, int, int] = _get_python_version(python_file_abs_path)
    actual_version_prefix: tuple[int, ...] = actual_version[: len(required_version_prefix)]
    if actual_version_prefix != required_version_prefix:
        raise AssertionError(f"`python` [{python_file_abs_path}] version {actual_version} " f"does not satisfy required version [{required_python_version}].")


def _import_proto_module(
    proto_module_name: str,
    proto_module_abs_path: str,
):
    """
    Import a module from an absolute path.
    """
    import types
    import importlib.util
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    module_spec = importlib.util.spec_from_file_location(
        proto_module_name,
        proto_module_abs_path,
    )
    assert module_spec is not None
    loaded_proto_module: types.ModuleType = importlib.util.module_from_spec(module_spec)
    assert module_spec.loader is not None
    module_spec.loader.exec_module(loaded_proto_module)
    return loaded_proto_module


def _select_python_file_abs_path(
    required_version: tuple[int, int, int],
    state_python_selector_file_abs_path_inited: str,
) -> str | None:
    """
    Run the `python` selector script specified in `ConfField.field_python_selector_file_rel_path`.
    """

    # FT_72_45_12_06.python_executable.md
    # TODO: There is `ConfField.field_python_selector_file_rel_path` - why is there hardcoded `python_selector_module`?
    # TODO: Implement local repo example with `python_selector_module`:
    # TODO: use constants:
    proto_module_name: str = "python_selector_module"
    python_selector_module = _import_proto_module(
        proto_module_name,
        state_python_selector_file_abs_path_inited,
    )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    external_select_python_file_abs_path = getattr(
        python_selector_module,
        _SelectorFunc.select_python_file_abs_path.value,
    )

    _logger.debug(f"running `{_SelectorFunc.select_python_file_abs_path.value}` from `{proto_module_name}`")
    selected_python_abs_path: str | None = external_select_python_file_abs_path(required_version)
    _logger.debug(f"returned `selected_python_abs_path` value [{selected_python_abs_path}]")

    if selected_python_abs_path is not None:
        assert isinstance(selected_python_abs_path, str)
        try:
            _logger.debug(f"trying `python` version of `selected_python_abs_path` [{selected_python_abs_path}]")
            python_version: tuple[int, int, int] = _get_python_version(selected_python_abs_path)
            _logger.debug(f"`python` version of `selected_python_abs_path` [{selected_python_abs_path}] is [{python_version}]")
        except (subprocess.CalledProcessError, FileNotFoundError):
            _logger.warning(f"`python` in `selected_python_abs_path` [{selected_python_abs_path}] failed without returning its version")
            selected_python_abs_path = None

    return selected_python_abs_path
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _select_env_dir_rel_path(
    env_selector_file_abs_path: str,
) -> str | None:
    """
    Run the env selector script specified in `ConfField.field_env_selector_file_rel_path`.

    FT_03_31_63_70.environment_selection.md
    """

    if not os.path.isfile(env_selector_file_abs_path):
        raise AssertionError(f"Field `{ConfField.field_env_selector_file_rel_path.value}` points to the file [{env_selector_file_abs_path}] which does not exist.")

    # TODO: use constants:
    proto_module_name: str = "env_selector_module"
    env_selector_module = _import_proto_module(
        proto_module_name,
        env_selector_file_abs_path,
    )

    external_select_env_dir_rel_path = getattr(
        env_selector_module,
        _SelectorFunc.select_env_dir_rel_path.value,
        None,
    )
    if external_select_env_dir_rel_path is None:
        raise AssertionError(f"File [{env_selector_file_abs_path}] does not define `{_SelectorFunc.select_env_dir_rel_path.value}` function.")
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _logger.debug(f"running `{_SelectorFunc.select_env_dir_rel_path.value}` from `{proto_module_name}`")
    selected_env_dir_rel_path: str | None = external_select_env_dir_rel_path()
    _logger.debug(f"returned `selected_env_dir_rel_path` value [{selected_env_dir_rel_path}]")

    if selected_env_dir_rel_path is not None and not isinstance(selected_env_dir_rel_path, str):
        raise AssertionError(f"`{_SelectorFunc.select_env_dir_rel_path.value}` from [{env_selector_file_abs_path}] must return `str` or `None`, not [{selected_env_dir_rel_path!r}].")

    return selected_env_dir_rel_path


def _get_python_basenames(required_version: tuple[int, int, int]) -> list[str]:
    (
        ver_x,
        ver_y,
        ver_z,
    ) = required_version
    return [
        f"python{ver_x}.{ver_y}.{ver_z}",
        f"python{ver_x}.{ver_y}",
        f"python{ver_x}",
        f"python",
    ]
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _search_python_file_abs_path_by_basename(required_version: tuple[int, int, int]) -> str | None:
    """
    Use `required_version` tuple formatted as (X, Y, Z) to try each basename (in that order):
    *   `pythonX.Y.Z`
    *   `pythonX.Y`
    *   `pythonX`
    *   `python`
    Return the abs path of the first basename found in `PATH` (e.g. via `shutil.which(...)`).
    The which also succeeds when invoked with the `--version` option.
    """
    for python_basename in _get_python_basenames(required_version):
        _logger.debug(f"trying `python_basename` [{python_basename}]")

        # FT_06_21_47_71.windows_support.md:
        # no versioned basenames on Windows (falls back to `python`)
        # noinspection PyDeprecation
        python_abs_path = shutil.which(python_basename)

        if python_abs_path is not None:
            # Resolve symlinks so that `pyvenv.cfg` gets the real `home`.
            # Without this, `python` from `venv` cannot find its `stdlib`.
            # For example, `uv`-installed `python` is symlinked via `~/.local/bin`,
            # but its `stdlib` lives under the `uv` store path.
            python_abs_path = os.path.realpath(python_abs_path)
            try:
                _logger.debug(f"checking version of `python_abs_path` [{python_abs_path}]")
                python_version: tuple[int, int, int] = _get_python_version(python_abs_path)
                _logger.info(f"`python_abs_path` [{python_abs_path}] returned its version [{python_version}]")
                return python_abs_path
            except (subprocess.CalledProcessError, FileNotFoundError):
                _logger.warning(f"`python_abs_path` [{python_abs_path}] failed without returning its version")
                continue
    return None
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _probe_python_file_abs_path(
    state_python_selector_file_abs_path_inited: str | None,
    state_required_python_version_inited: tuple[int, int, int],
) -> str | None:
    """
    Tries to select python via the selector script, falls back to search by basename.
    """

    selected_python_file_abs_path: str | None
    if state_python_selector_file_abs_path_inited is not None:
        selected_python_file_abs_path = _select_python_file_abs_path(
            state_required_python_version_inited,
            state_python_selector_file_abs_path_inited,
        )
    else:
        selected_python_file_abs_path = None

    if selected_python_file_abs_path is None:
        selected_python_file_abs_path = _search_python_file_abs_path_by_basename(state_required_python_version_inited)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    if selected_python_file_abs_path is None:
        return None
    return _resolve_python_file_abs_path(selected_python_file_abs_path)


def _resolve_python_file_abs_path(python_abs_path: str) -> str:
    """
    Return the file of the interpreter which actually runs when `python_abs_path` is executed.

    FT_72_45_12_06.python_executable.md
    """
    cmd_output: str = subprocess.check_output(
        [
            python_abs_path,
            # The path may be outside the locale encoding:
            "-X",
            _ConfConstGeneral.python_x_option_utf8_mode,
            "-c",
            "import sys; print(sys.prefix != sys.base_prefix); print(sys.executable)",
        ],
        encoding=_ConfConstGeneral.encoding_text,
    )
    is_venv_text, _, reported_abs_path = cmd_output.strip().partition(_ConfConstGeneral.text_eol)
    reported_abs_path = reported_abs_path or python_abs_path
    if is_venv_text == str(True):
        # Following the symlink of a `venv` `python` would hide the `venv` from the validation of the selected one:
        return reported_abs_path
    return os.path.realpath(reported_abs_path)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _log_python_context(log_level: int = logging.INFO):
    """
    This function helps to ensure and verify:
    UC_88_09_19_74.no_installation_outside_venv.md
    """
    _logger.log(
        log_level,
        f"`{_ConfConstInput.ext_env_var_VIRTUAL_ENV}`: {os.environ.get(_ConfConstInput.ext_env_var_VIRTUAL_ENV, None)}",
    )
    _logger.log(
        log_level,
        f"`{_ConfConstInput.ext_env_var_PATH}`: {os.environ.get(_ConfConstInput.ext_env_var_PATH, None)}",
    )
    _logger.log(
        log_level,
        f"`{_ConfConstInput.ext_env_var_PYTHONPATH}`: {os.environ.get(_ConfConstInput.ext_env_var_PYTHONPATH, None)}",
    )
    _logger.log(
        log_level,
        f"`sys.path`: {sys.path}",
    )
    _logger.log(
        log_level,
        f"`sys.prefix`: {sys.prefix}",
    )
    _logger.log(
        log_level,
        f"`sys.base_prefix`: {sys.base_prefix}",
    )
    _logger.log(
        log_level,
        f"`sys.executable`: {sys.executable}",
    )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _get_import_error_hint(meta_main_module: str) -> str:
    # See: UC_78_58_06_54.no_stray_packages.md
    return f"Is `{meta_main_module}` a (transitive) dependency of any `{_ConfConstClient.default_pyproject_toml_basename}` being installed?"


def get_proto_kernel_abs_path() -> str | None:
    # FT_96_50_58_75.context_propagation.md:
    return _proto_kernel_abs_path


def get_config(conf_leap: _ConfLeap) -> dict:
    """
    UC_54_26_66_63.lib_access_to_config_data.md:
    Retrieve config data for the specified `conf_leap` as a function call (without the process restarts).

    # TODO: TODO_71_33_38_11.override_proto_kernel_abs_path_in_conf_getter.md:
    TODO: Maybe support proto_kernel_abs_path (default to None) to override _proto_kernel_abs_path?
    """

    # FT_96_50_58_75.context_propagation.md
    # Assume (no verification) that `_proto_kernel_abs_path` was set to a stand-alone to load config.
    # None of `EnvVar.*` can be used to ensure FT_66_02_54_56.context_isolation.md.
    if False:
        _assert_proto_kernel_is_stand_alone(_proto_kernel_abs_path)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    _conf_leap_to_state: dict[_ConfLeap, str] = {
        _ConfLeap.leap_primer: _EnvState.state_primer_conf_file_data_loaded.name,
        _ConfLeap.leap_client: _EnvState.state_client_conf_file_data_loaded.name,
        _ConfLeap.leap_env: _EnvState.state_env_conf_file_data_loaded.name,
        _ConfLeap.leap_derived: _EnvState.state_derived_conf_data_loaded.name,
    }

    if conf_leap not in _conf_leap_to_state:
        raise ValueError(f"Unsupported `_ConfLeap` value: {conf_leap}")

    env_ctx = (
        _ContextBuilder()
        .entry_func(_EntryFunc.func_call_lib)
        .state_stride(_StateStride.stride_py_arbitrary)
        .forced_final_state(_conf_leap_to_state[conf_leap])
        # TODO: TODO_47_08_90_90.propagate_exec_operation_for_func_call_lib.md:
        #       Set `_ExecOperation.op_get_config`.
        .build_context()
    )
    env_ctx.eval_state(_TargetState.target_everything_executed.value.name)
    return env_ctx.eval_state(_conf_leap_to_state[conf_leap])
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _generate_entry_script_content(
    entry_func: str,
    proto_kernel_abs_path: str,
    entry_script_abs_path: str,
    module_name: str | None,
    func_name: str | None,
    env_vars: dict[str, str] = None,
) -> str:
    """
    FT_75_87_82_46.entry_script.md
    """

    if entry_func not in [
        _EntryFunc.func_boot_env.value,
        _EntryFunc.func_start_app.value,
    ]:
        raise AssertionError(f"Unrecognized `entry_func` [{entry_func}]")

    env_vars_lines = ""
    if env_vars:
        env_vars_lines = "\n".join(
            [
                f'os.environ["{var_name}"] = "{var_value}"'
                for var_name, var_value in env_vars.items()
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
            ]
        )
        env_vars_lines = textwrap.indent(env_vars_lines, "    ")

    # The script is versioned and shared across platforms: `/` also works on Windows (and `\` would be an escape in a string literal):
    proto_kernel_rel_path = os.path.relpath(
        proto_kernel_abs_path,
        os.path.dirname(entry_script_abs_path),
    )
    proto_kernel_rel_path = pathlib.PurePath(proto_kernel_rel_path).as_posix()

    # FT_56_85_65_41.generated_boilerplate.md:
    # Built as a list of lines to survive stamped boilerplate lines.
    content_lines = [
        "#!/usr/bin/env python3",
        _ConfConstGeneral.entry_script_boilerplate_begin_marker,
        "",
        "",
        "def import_proto_kernel(proto_kernel_rel_path: str):",
        '    """',
        "    `protoprimer` entry script boilerplate function to import `proto_kernel`.",
        '    """',
        "",
        "    import os",
        "    import importlib.util",
        "",
        "    module_spec = importlib.util.spec_from_file_location(",
        '        "proto_kernel",',
        "        # FT_18_38_32_22.script_dir.md",
        "        os.path.join(",
        "            os.path.dirname(str(__file__)),",
        "            proto_kernel_rel_path,",
        "        ),",
        "    )",
        "    assert module_spec is not None",
        "    loaded_proto_module = importlib.util.module_from_spec(module_spec)",
        "    assert module_spec.loader is not None",
        "    module_spec.loader.exec_module(loaded_proto_module)",
        "    return loaded_proto_module",
        "",
        "",
        'if __name__ == "__main__":',
        "    import os",
        "",
    ]
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    if env_vars_lines:
        content_lines.append(env_vars_lines)
        content_lines.append("")

    if module_name is None:
        # FT_21_75_54_18.instant_scenario.md
        # Run `_proto_main`:
        main_func_arg = _ConfConstGeneral.default_proto_main
    else:
        main_func_arg = f"{module_name}{_ConfConstGeneral.module_func_separator}{func_name}"

    content_lines.extend(
        [
            f'    proto_kernel = import_proto_kernel("{proto_kernel_rel_path}")',
            f'    proto_kernel.{entry_func}("{main_func_arg}")',
            _ConfConstGeneral.entry_script_boilerplate_end_marker,
        ]
    )

    return "\n".join(content_lines) + "\n"
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def _merge_entry_script_content(
    existing_entry_script_content: str | None,
    generated_entry_script_content: str,
) -> str:
    """
    FT_56_85_65_41.generated_boilerplate.md

    If `existing_entry_script_content` already has the begin/end markers,
    preserve everything outside them (e.g. a hand-added header comment)
    and only replace the marked region with the freshly generated one.
    """

    if existing_entry_script_content is None:
        return generated_entry_script_content

    begin_marker = _ConfConstGeneral.entry_script_boilerplate_begin_marker
    end_marker = _ConfConstGeneral.entry_script_boilerplate_end_marker

    existing_lines = existing_entry_script_content.splitlines()
    if begin_marker not in existing_lines or end_marker not in existing_lines:
        return generated_entry_script_content
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    generated_lines = generated_entry_script_content.splitlines()
    assert begin_marker in generated_lines
    assert end_marker in generated_lines

    existing_begin_index = existing_lines.index(begin_marker)
    existing_end_index = existing_lines.index(end_marker)
    generated_begin_index = generated_lines.index(begin_marker)
    generated_end_index = generated_lines.index(end_marker)

    merged_lines = existing_lines[:existing_begin_index] + generated_lines[generated_begin_index : generated_end_index + 1] + existing_lines[existing_end_index + 1 :]
    return "\n".join(merged_lines) + "\n"


def boot_env(venv_main_func: str):
    """
    This is a helper function for an FT_75_87_82_46.entry_script.md
    which implements FT_85_17_35_21.boot_env.md.

    It bootstraps `venv` from nothing.
    The majority of the entry scripts are supposed to use the `start_app` function instead
    (which only starts the specified `venv_main_func` assuming `venv` has already been bootstrapped).
    """
    _start_main(
        _EntryFunc.func_boot_env,
        venv_main_func,
    )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########

def start_app(venv_main_func: str):
    """
    This is a helper function for an FT_75_87_82_46.entry_script.md
    which implements FT_05_08_64_67.start_app.md.

    The function fails if `venv` is not created.
    In that case, the user must trigger the bootstrap manually
    (via a script which calls `boot_env` function).
    """
    _start_main(
        _EntryFunc.func_start_app,
        venv_main_func,
    )


def run_boot_env_client_func(client_func: typing.Callable[[], int | None]) -> None:
    """
    Run `client_func` (without a custom `_StateNode`) to complete bootstrap in user code.

    FT_85_17_35_21.boot_env.md
    UC_10_80_27_57.extend_DAG.md
    """
    env_ctx = (
        _ContextBuilder()
        .entry_func(_EntryFunc.func_boot_env)
        .forced_final_state(_EnvState.state_client_func_executed.name)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        .build_context()
    )
    env_ctx._client_func = client_func
    _run_process(env_ctx)


def _start_main(
    entry_func: _EntryFunc,
    # Same format as in `EnvVar.var_PROTOPRIMER_MAIN_FUNC`:
    venv_main_func: str,
) -> None:

    # NOTE: Assume (no verification) the module is loaded from
    #       (outside venv, outside local packages, outside global packages):
    os.environ[EnvVar.var_PROTOPRIMER_PROTO_KERNEL.value] = os.path.abspath(__file__)

    os.environ[EnvVar.var_PROTOPRIMER_MAIN_FUNC.value] = venv_main_func

    (
        module_name,
        func_name,
    ) = _parse_main_func(
        venv_main_func,
        allow_default_proto_main=(entry_func is _EntryFunc.func_boot_env),
    )
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
    curr_py_exec = _StateStride[
        os.getenv(
            EnvVar.var_PROTOPRIMER_PY_EXEC.value,
            _ConfConstInput.default_PROTOPRIMER_PY_EXEC,
        )
    ]

    installed_kernel_name = f"{_ConfConstGeneral.name_protoprimer_package}.{_ConfConstGeneral.name_primer_kernel_module}"

    try:
        if curr_py_exec.value >= _StateStride.stride_src_updated.value:
            # FT_74_10_40_33.DAG_extension.md:
            # Complete `_EntryFunc.func_boot_env` with extension (if any).
            if module_name is None:
                # FT_21_75_54_18.instant_scenario.md
                # Run `_proto_main`:
                env_ctx = (
                    _ContextBuilder()
                    .entry_func(entry_func)
                    .state_stride(curr_py_exec)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
                    .build_context()
                )
                _run_process(env_ctx)
            else:
                assert func_name is not None
                venv_module = importlib.import_module(module_name)
                selected_main = getattr(venv_module, func_name)
                selected_main()
        elif curr_py_exec.value >= _StateStride.stride_deps_updated.value:
            try:
                # FT_14_52_73_23.primer_runtime.md:
                # Switch from running `proto_code` to installed `venv` code:
                imported_kernel = importlib.import_module(installed_kernel_name)
            except ImportError:
                # FT_21_75_54_18.instant_scenario.md:
                # `protoprimer` may not be a dependency:
                imported_kernel = None
            if imported_kernel is not None:
                # noinspection PyPep8Naming
                imported_EnvContext = getattr(imported_kernel, _EnvContext.__name__)
                # noinspection PyPep8Naming
                imported_EntryFunc = getattr(imported_kernel, _EntryFunc.__name__)
                imported_run_process = getattr(imported_kernel, _run_process.__name__)
                # noinspection PyPep8Naming
                imported_ContextBuilder = getattr(imported_kernel, _ContextBuilder.__name__)
                env_ctx = (
                    imported_ContextBuilder()
                    .entry_func(imported_EntryFunc[entry_func.name])
                    .state_stride(curr_py_exec)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
                    .build_context()
                )
                imported_run_process(env_ctx)
            else:
                env_ctx = (
                    _ContextBuilder()
                    .entry_func(entry_func)
                    .state_stride(curr_py_exec)
                    #
                    .build_context()
                )
                _run_process(env_ctx)
        elif curr_py_exec.value >= _StateStride.stride_py_venv.value and entry_func is _EntryFunc.func_start_app:
            assert module_name is not None
            assert func_name is not None
            venv_module = importlib.import_module(module_name)
            selected_main = getattr(venv_module, func_name)
            try:
                # FT_96_50_58_75.context_propagation.md:
                # Switch from running `proto_code` to installed `venv` code:
                imported_kernel = importlib.import_module(installed_kernel_name)
            except ImportError:
                # FT_21_75_54_18.instant_scenario.md:
                # `protoprimer` may not be a dependency:
                imported_kernel = None
            if imported_kernel is not None:
                setattr(imported_kernel, "_proto_kernel_abs_path", os.environ[EnvVar.var_PROTOPRIMER_PROTO_KERNEL.value])
            _remove_protoprimer_env_vars(os.environ)
            selected_main()
        else:
            # FT_14_52_73_23.primer_runtime.md:
            # Keep running `proto_code`:
            env_ctx = (
                _ContextBuilder()
                .entry_func(entry_func)
                .state_stride(curr_py_exec)
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
                .build_context()
            )
            _run_process(env_ctx)

    except ImportError as import_error:
        if import_error.name == installed_kernel_name:
            raise AssertionError(
                f"Failed to import `{installed_kernel_name}` at [{curr_py_exec.name}]. "
                f"{_get_import_error_hint(installed_kernel_name)} "
                #
            ) from import_error
        if curr_py_exec.value >= _StateStride.stride_py_venv.value and entry_func == _EntryFunc.func_start_app:
            raise AssertionError(
                f"Failed to import `{import_error.name}` at [{curr_py_exec.name}]. "
                f"Has `{_TopDir.dir_venv.value}` been initialized via `{_ExecOperation.op_boot.value}` exec operation? "
                #
            ) from import_error
        raise import_error


def _proto_main() -> None:
    env_ctx = (
        _ContextBuilder()
########### !!!!! GENERATED CONTENT - ANY CHANGES WILL BE LOST !!!!! ###########
        .entry_func(_EntryFunc.func_run_main)
        #
        .build_context()
    )
    _run_process(env_ctx)


if __name__ == "__main__":
    _proto_main()
