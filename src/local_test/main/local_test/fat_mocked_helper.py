import copy
import logging
import os
import pathlib
import subprocess
import sys
import types
from contextlib import (
    contextmanager,
    ExitStack,
)
from typing import (
    List,
    Optional,
)
from unittest.mock import patch

from pyfakefs.fake_filesystem import FakeFilesystem

import protoprimer
from local_test.mock_subprocess import (
    mock_get_python_version_by_current,
    mock_shutil_which_python,
)
from protoprimer import primer_kernel
from protoprimer.primer_kernel import (
    _proto_main,
    _ConfConstGeneral,
    EnvVar,
    _VenvDriverBase,
    _VenvDriverPip,
    _VenvDriverUv,
)


@contextmanager
def fat_mock_wrapper(
    fs: FakeFilesystem,
    # TODO: Consider using `pytest-subprocess` to register
    #       different output for different invocation args
    #       (mock more than one process invocation):
    #       https://github.com/aklajnert/pytest-subprocess
    proc_mock_run_stdout: Optional[str] = None,
):
    """
    This wrapper allows running some of the `test_slow_integrated` tests as `test_fast_fat_min_mocked` ones.

    The test preparation of the `test_slow_integrated` test is "sandwiched" as:
    *   call this `fat_mock_wrapper` from a new test cass
    *   call the old `integrated_test` test case (to reuse it)
    *   call `run_primer_main` (which selects the test mode) from the old `integrated_test` test case

    FT_39_94_24_00.fat_mock.md
    """

    mock_env = {
        EnvVar.var_PROTOPRIMER_MOCKED_RESTART.value: "",
    }

    # Allow copying the real file in `integrated_test`:
    fs.add_real_file(protoprimer.primer_kernel.__file__)

    def _mock_exit(*args, **kwargs):
        raise _ExitCalled(args, kwargs)

    def _mock_execv(*args, **kwargs):
        raise _ExecCalled(args, kwargs)

    def _mock_execve(*args, **kwargs):
        raise _ExecCalled(args, kwargs)

    def _mock_create_venv(
        venv_dir,
        **kwargs,
    ):
        # Create the `venv` directory and the `python` executable within it:
        fs.create_dir(
            os.path.join(venv_dir, _ConfConstGeneral.file_rel_path_venv_bin),
        )
        fs.create_file(
            os.path.join(venv_dir, _ConfConstGeneral.file_rel_path_venv_python),
            contents="# whatever",
        )

    def _mock_create_pip_venv(
        env_dir,
        constraints_file_abs_path,
        **kwargs,
    ):
        _mock_create_venv(env_dir, **kwargs)

    def _mock_create_uv_venv(
        env_dir,
        constraints_file_abs_path,
        **kwargs,
    ):
        _mock_create_venv(env_dir, **kwargs)
        # TODO: Make this `venv` pass "Is `uv`-managed `venv`?" check.

    def _mock_install_packages(
        selected_python_file_abs_path: str,
        given_packages: List[str],
    ):
        # Translate: "./venv/bin/python" -> "./venv/"
        venv_dir_abs_path = os.path.dirname(os.path.dirname(selected_python_file_abs_path))
        if "uv" in given_packages:
            fs.create_file(
                os.path.join(venv_dir_abs_path, _ConfConstGeneral.file_rel_path_venv_uv),
                contents="# whatever",
            )

    def _mock_import_proto_module(
        proto_module_name: str,
        proto_module_abs_path: str,
    ):
        # `pyfakefs` loads module code from the real file system: read the source from the fake one instead.
        proto_module = types.ModuleType(proto_module_name)
        with open(proto_module_abs_path, encoding=_ConfConstGeneral.encoding_text) as proto_module_file:
            proto_module_source = proto_module_file.read()
        exec(compile(proto_module_source, proto_module_abs_path, "exec"), proto_module.__dict__)
        return proto_module

    with ExitStack() as exit_stack:
        exit_stack.enter_context(patch("shutil.which", side_effect=mock_shutil_which_python))
        exit_stack.enter_context(patch(f"{primer_kernel.__name__}._import_proto_module", side_effect=_mock_import_proto_module))
        # FT_06_21_47_71.windows_support.md:
        # `exec` is simulated: pin the POSIX branch of `_switch_python`.
        exit_stack.enter_context(patch.object(_ConfConstGeneral, "is_os_windows", False))
        exit_stack.enter_context(patch("sys.exit", side_effect=_mock_exit))
        exit_stack.enter_context(patch("os.execv", side_effect=_mock_execv))
        exit_stack.enter_context(patch("os.execve", side_effect=_mock_execve))
        exit_stack.enter_context(patch("subprocess.check_call", return_value=0))
        if proc_mock_run_stdout is not None:
            exit_stack.enter_context(
                patch(
                    "subprocess.run",
                    return_value=subprocess.CompletedProcess(args=[], returncode=0, stdout=proc_mock_run_stdout, stderr=""),
                )
            )
        exit_stack.enter_context(
            patch(
                f"{primer_kernel.__name__}.{_VenvDriverBase.__name__}.install_packages",
                side_effect=_mock_install_packages,
            )
        )
        exit_stack.enter_context(
            patch(
                f"{protoprimer.primer_kernel.__name__}.{_VenvDriverPip.__name__}._create_venv_impl",
                side_effect=_mock_create_pip_venv,
            )
        )
        exit_stack.enter_context(
            patch(
                f"{protoprimer.primer_kernel.__name__}.{_VenvDriverUv.__name__}._create_venv_impl",
                side_effect=_mock_create_uv_venv,
            )
        )
        exit_stack.enter_context(
            patch(
                f"{protoprimer.primer_kernel.__name__}._get_python_version",
                side_effect=mock_get_python_version_by_current,
            )
        )
        exit_stack.enter_context(
            patch(
                f"{protoprimer.primer_kernel.__name__}._resolve_python_file_abs_path",
                # The fake `python` paths cannot be executed:
                side_effect=lambda python_abs_path: python_abs_path,
            )
        )
        exit_stack.enter_context(patch("shutil.move"))
        exit_stack.enter_context(patch.dict(os.environ, mock_env, clear=False))
        try:
            yield
        finally:
            clean_up_pyfakefs_file_log_handlers()


def run_primer_main(
    cli_args: List[str],
) -> None:
    """
    Run `proto_kernel` in different test modes (depending on `EnvVar.var_PROTOPRIMER_MOCKED_RESTART`):
    1.  in a separate process (integrated)
    2.  in a mock for the current process test runner

    See: FT_39_94_24_00.fat_mock.md

    NOTE: When it runs in the 2nd (mock env):
    *   many things have already been mocked by `mocking_wrapper`
    *   all the env preparations have already been done by the test case
    """

    if EnvVar.var_PROTOPRIMER_MOCKED_RESTART.value in os.environ:
        proto_kernel_abs_path = cli_args[0]
        os.environ[EnvVar.var_PROTOPRIMER_PROTO_KERNEL.value] = proto_kernel_abs_path
        _run_primer_main_in_mock_env(cli_args)
    else:
        subprocess.run(
            # FT_06_21_47_71.windows_support.md:
            # There is no shebang on Windows: run the script via `python`.
            args=[sys.executable, *cli_args] if _ConfConstGeneral.is_os_windows else cli_args,
            check=True,
        )


class _ExecCalled(Exception):
    pass


class _ExitCalled(Exception):
    pass


def _run_primer_main_in_mock_env(
    cli_args: List[str],
):
    """
    This function simulates the execution of the `proto_kernel` main function.

    It handles intercepted calls to `os.exec*` and `sys.exit` functions
    and ensures the tests continue to in the test runner process.

    See: FT_39_94_24_00.fat_mock.md
    """
    mocked_env = copy.deepcopy(os.environ)
    loop_limit: int = 10

    for _ in range(loop_limit):
        try:
            with patch.dict(
                os.environ,
                mocked_env,
            ):
                with patch.object(
                    sys,
                    "argv",
                    cli_args,
                ):
                    _proto_main()
            break
        except _ExecCalled as e:
            exec_args, exec_kwargs = e.args

            if "argv" in exec_kwargs:
                cli_args = exec_kwargs["argv"]
            else:
                # `argv` is the next arg to `exec*` function after the path to the executable:
                cli_args = exec_args[1]

            if "env" in exec_kwargs:
                mocked_env = exec_kwargs["env"]

            # As long as `python` is invoked:
            # * remove 0-indexed arg (path to the `python` executable)
            # * remove 1-indexed arg (option `-I`) - see FT_28_25_63_06.isolated_python.md
            assert "python" in cli_args[0]
            assert "-I" == cli_args[1]
            cli_args = cli_args[2:]

        except _ExitCalled as e:
            exec_args, exec_kwargs = e.args
            assert exec_args[0] == 0
            break


def clean_up_pyfakefs_file_log_handlers():
    """
    Problem:
    The issue is a resource lifecycle mismatch within the test environment.
    Tests using `pyfakefs` simulate multiple application runs.
    Each run configures a `logging.FileHandler` that writes to an in-memory file.
    Because handlers from previous simulated runs are not being cleaned up,
    they persist after the `pyfakefs` in-memory filesystem is destroyed.
    These "stale" handlers later attempt to access the non-existent files, which causes an `AssertionError`.

    Solution:
    The solution is to clean up the logging.FileHandler instances created during a test
    preventing any attempts to access the defunct fake filesystem.
    """
    root_logger = logging.getLogger()
    for log_handler in root_logger.handlers[:]:
        if isinstance(log_handler, logging.FileHandler):
            root_logger.removeHandler(log_handler)
            log_handler.close()


def assert_editable_install(
    project_dir_abs_path: pathlib.Path,
    package_name: str,
):
    if os.environ.get(EnvVar.var_PROTOPRIMER_MOCKED_RESTART.value, None) is None:
        egg_info_dir = project_dir_abs_path / f"{package_name}.egg-info"
        assert os.path.isdir(egg_info_dir)
    else:
        # The "editable install" is not invoked - no "*.egg-info" dirs:
        pass
