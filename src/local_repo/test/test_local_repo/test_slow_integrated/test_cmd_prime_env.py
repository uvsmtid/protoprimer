import pathlib
import stat
import subprocess

import pytest

from local_repo import cmd_prime_env
from local_repo.cmd_prime_env import custom_main
from local_repo.sub_proc_util import get_command_code
from local_test.case_condition import git_is_not_available
from local_test.integrated_helper import (
    create_conf_client_file,
    create_conf_env_file,
    create_conf_primer_file,
    create_plain_proto_kernel,
    create_test_pyproject_toml,
    switch_to_ref_root_abs_path,
    test_pyproject_src_dir_rel_path,
)
from protoprimer.primer_kernel import (
    _ConfConstGeneral,
    _ConfConstClient,
    _ConfConstEnv,
    _ConfConstInput,
    _ConfConstPrimer,
    _EntryFunc,
    _generate_entry_script_content,
)
from local_test.case_condition import requires_posix

# FT_06_21_47_71.windows_support.md:
# The repo scripts are run directly (there is no shebang on Windows).
pytestmark = requires_posix


@pytest.mark.skipif(git_is_not_available(), reason="git command is not available")
def test_prime_env(tmp_path: pathlib.Path):
    """
    Runs local custom `./cmd/prime_env` and checks that it installs `pre-commit`.
    """

    # given:

    ref_root_abs_path = switch_to_ref_root_abs_path(tmp_path)

    # ===

    proto_kernel_dir_abs_path = ref_root_abs_path / _ConfConstInput.default_proto_conf_dir_rel_path
    proto_kernel_abs_path = create_plain_proto_kernel(proto_kernel_dir_abs_path)
    create_conf_primer_file(
        ref_root_abs_path,
        proto_kernel_dir_abs_path,
    )

    # ===

    project_dir_abs_path = ref_root_abs_path / test_pyproject_src_dir_rel_path
    create_test_pyproject_toml(project_dir_abs_path, ["pre-commit"])

    # ===

    conf_env_dir_abs_path = ref_root_abs_path / _ConfConstClient.default_default_env_dir_rel_path

    create_conf_env_file(
        ref_root_abs_path,
        conf_env_dir_abs_path,
        project_dir_abs_path,
    )

    # ===

    conf_client_dir_abs_path = ref_root_abs_path / _ConfConstPrimer.default_client_conf_dir_rel_path

    create_conf_client_file(
        ref_root_abs_path,
        conf_client_dir_abs_path,
        conf_env_dir_abs_path,
        project_dir_abs_path,
    )

    # ===

    prime_env_script_abs_path = ref_root_abs_path / "prime_env"
    prime_env_script_content = _generate_entry_script_content(
        _EntryFunc.func_boot_env.value,
        str(proto_kernel_abs_path),
        str(prime_env_script_abs_path),
        f"{cmd_prime_env.__name__}",
        f"{custom_main.__name__}",
    )
    with open(prime_env_script_abs_path, "w", encoding=_ConfConstGeneral.encoding_text, newline=_ConfConstGeneral.text_eol) as f:
        f.write(prime_env_script_content)
    prime_env_script_abs_path.chmod(prime_env_script_abs_path.stat().st_mode | stat.S_IEXEC)

    # ===

    conf_client_dir_abs_path = conf_client_dir_abs_path.parent

    pre_commit_config_content = """
    repos:
    -   repo: https://github.com/pre-commit/pre-commit-hooks
        rev: v4.5.0
        hooks:
        -   id: trailing-whitespace
    """
    with open(conf_client_dir_abs_path / "pre_commit.yaml", "w", encoding=_ConfConstGeneral.encoding_text, newline=_ConfConstGeneral.text_eol) as f:
        f.write(pre_commit_config_content)

    # ===

    subprocess.run(
        [
            "git",
            "init",
        ],
        check=True,
        cwd=ref_root_abs_path,
    )
    subprocess.run(
        [
            "git",
            "config",
            "user.name",
            f"{test_prime_env.__name__}",
        ],
        check=True,
        cwd=ref_root_abs_path,
    )
    subprocess.run(
        [
            "git",
            "config",
            "user.email",
            f"{test_prime_env.__name__}@example.com",
        ],
        check=True,
        cwd=ref_root_abs_path,
    )
    subprocess.run(
        [
            "git",
            "add",
            ".",
        ],
        check=True,
        cwd=ref_root_abs_path,
    )
    subprocess.run(
        [
            "git",
            "commit",
            "-m",
            "initial commit",
        ],
        check=True,
        cwd=ref_root_abs_path,
    )

    # when:
    get_command_code("./prime_env")

    # then:
    venv_dir = ref_root_abs_path / _ConfConstEnv.default_dir_rel_path_venv
    pre_commit_executable = venv_dir / "bin" / "pre-commit"
    assert pre_commit_executable.exists()
