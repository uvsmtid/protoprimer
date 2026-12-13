from local_test.case_condition import requires_posix
from local_test.name_assertion import assert_test_module_name_embeds_str
from protoprimer.primer_kernel import (
    _ShellDriverBash,
    _ShellType,
)

# FT_06_21_47_71.windows_support.md:
# The POSIX shell drivers are not used on Windows (`cmd` is).
pytestmark = requires_posix


def test_relationship():
    assert_test_module_name_embeds_str(
        _ShellDriverBash.__name__,
    )


def test_get_type():
    # given:
    driver = _ShellDriverBash(
        shell_abs_path="/bin/bash",
        shell_env_vars={},
        cache_dir_abs_path="/fake/cache",
    )
    # when:
    shell_type = driver.get_type()
    # then:
    assert shell_type == _ShellType.shell_bash


def test_get_init_file_basename():
    # given:
    driver = _ShellDriverBash(
        shell_abs_path="/bin/bash",
        shell_env_vars={},
        cache_dir_abs_path="/fake/cache",
    )
    # when:
    basename = driver.get_init_file_basename()
    # then:
    assert basename == ".bashrc"


def test_configure_interactive_shell(fs):
    # given:
    fs.create_dir("/fake/cache/bash")
    driver = _ShellDriverBash(
        shell_abs_path="/bin/bash",
        shell_env_vars={},
        cache_dir_abs_path="/fake/cache",
    )
    # when:
    driver.configure_interactive_shell(False)
    # then:
    assert driver.shell_args == [
        "/bin/bash",
        "--init-file",
        "/fake/cache/bash/.bashrc",
    ]
