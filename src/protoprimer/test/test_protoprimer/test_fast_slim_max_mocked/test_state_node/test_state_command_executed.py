import os
from unittest.mock import patch

import pytest

from local_test.case_condition import requires_posix
from local_test.mock_verifier import (
    assert_parent_factories_mocked,
)
from local_test.name_assertion import assert_test_module_name_embeds_str
from protoprimer import primer_kernel
from protoprimer.primer_kernel import (
    _TargetPlatform,
    _Factory_state_input_command_line,
    _Node_state_local_cache_dir_abs_path_inited,
    _Node_state_local_venv_dir_abs_path_inited,
    _Node_state_stride_src_updated_reached,
    _EnvContext,
    _EnvState,
    _StateStride,
)


@pytest.fixture
def env_ctx():
    return _EnvContext()


def test_relationship():
    assert_test_module_name_embeds_str(_EnvState.state_command_executed.name)


@requires_posix
@patch(f"{primer_kernel.__name__}.{_EnvContext.__name__}.{_EnvContext.get_stride.__name__}")
@patch(f"{primer_kernel.__name__}.os.execve")
@patch(f"{primer_kernel.__name__}.{_Node_state_stride_src_updated_reached.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Node_state_local_venv_dir_abs_path_inited.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Node_state_local_cache_dir_abs_path_inited.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Factory_state_input_command_line.__name__}.create_state_node")
@patch.dict(
    os.environ,
    {
        "SHELL": "/bin/bash",
    },
    clear=True,
)
def test_command_executed_in_bash(
    mock_state_input_command_line,
    mock_state_local_cache_dir_abs_path_inited,
    mock_state_local_venv_dir_abs_path_inited,
    mock_state_stride_src_updated_reached,
    mock_os_execve,
    mock_get_stride,
    env_ctx,
    fs,
):
    # given:
    fs.create_dir("/fake")
    assert_parent_factories_mocked(
        env_ctx,
        _EnvState.state_command_executed.name,
    )
    mock_state_input_command_line.return_value.eval_own_state.return_value = "echo hello"
    mock_get_stride.return_value = _StateStride.stride_src_updated
    mock_state_stride_src_updated_reached.return_value.eval_own_state.return_value = _StateStride.stride_src_updated
    mock_state_local_venv_dir_abs_path_inited.return_value.eval_own_state.return_value = "/fake/venv"
    mock_state_local_cache_dir_abs_path_inited.return_value.eval_own_state.return_value = "/fake/cache"

    # when:
    env_ctx.eval_state(_EnvState.state_command_executed.name)

    # then:
    mock_os_execve.assert_called_once_with(
        "/bin/bash",
        [
            "/bin/bash",
            "--init-file",
            "/fake/cache/bash/.bashrc",
            "-i",
            "-c",
            "echo hello",
        ],
        {
            "SHELL": "/bin/bash",
        },
    )


@requires_posix
@patch(f"{primer_kernel.__name__}.{_EnvContext.__name__}.{_EnvContext.get_stride.__name__}")
@patch(f"{primer_kernel.__name__}.os.execve")
@patch(f"{primer_kernel.__name__}.{_Node_state_stride_src_updated_reached.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Node_state_local_venv_dir_abs_path_inited.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Node_state_local_cache_dir_abs_path_inited.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Factory_state_input_command_line.__name__}.create_state_node")
@patch.dict(
    os.environ,
    {
        "SHELL": "/bin/zsh",
    },
    clear=True,
)
def test_command_executed_in_zsh(
    mock_state_input_command_line,
    mock_state_local_cache_dir_abs_path_inited,
    mock_state_local_venv_dir_abs_path_inited,
    mock_state_stride_src_updated_reached,
    mock_os_execve,
    mock_get_stride,
    env_ctx,
    fs,
):
    # given:
    fs.create_dir("/fake")
    assert_parent_factories_mocked(
        env_ctx,
        _EnvState.state_command_executed.name,
    )
    mock_state_input_command_line.return_value.eval_own_state.return_value = "echo hello"
    mock_get_stride.return_value = _StateStride.stride_src_updated
    mock_state_stride_src_updated_reached.return_value.eval_own_state.return_value = _StateStride.stride_src_updated
    mock_state_local_venv_dir_abs_path_inited.return_value.eval_own_state.return_value = "/fake/venv"
    mock_state_local_cache_dir_abs_path_inited.return_value.eval_own_state.return_value = "/fake/cache"

    # when:
    env_ctx.eval_state(_EnvState.state_command_executed.name)

    # then:
    # In _ShellDriverZsh, there are no extra shell_args, just an env var `ZDOTDIR`.
    mock_os_execve.assert_called_once_with(
        "/bin/zsh",
        [
            "/bin/zsh",
            "-i",
            "-c",
            "echo hello",
        ],
        {
            "SHELL": "/bin/zsh",
            "ZDOTDIR": "/fake/cache/zsh",
        },
    )


@requires_posix
@patch(f"{primer_kernel.__name__}.{_EnvContext.__name__}.{_EnvContext.get_stride.__name__}")
@patch(f"{primer_kernel.__name__}.os.execve")
@patch(f"{primer_kernel.__name__}.{_Node_state_stride_src_updated_reached.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Node_state_local_venv_dir_abs_path_inited.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Node_state_local_cache_dir_abs_path_inited.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Factory_state_input_command_line.__name__}.create_state_node")
@patch.dict(
    os.environ,
    {
        "SHELL": "/bin/bash",
    },
    clear=True,
)
def test_command_not_executed_when_no_command_line_provided(
    mock_state_input_command_line,
    mock_state_local_cache_dir_abs_path_inited,
    mock_state_local_venv_dir_abs_path_inited,
    mock_state_stride_src_updated_reached,
    mock_os_execve,
    mock_get_stride,
    env_ctx,
):
    # given:
    assert_parent_factories_mocked(
        env_ctx,
        _EnvState.state_command_executed.name,
    )
    mock_state_input_command_line.return_value.eval_own_state.return_value = None
    mock_get_stride.return_value = _StateStride.stride_src_updated
    mock_state_stride_src_updated_reached.return_value.eval_own_state.return_value = _StateStride.stride_src_updated

    # when:
    state_value = env_ctx.eval_state(_EnvState.state_command_executed.name)

    # then:
    assert state_value == 0
    mock_os_execve.assert_not_called()


@requires_posix
@patch(f"{primer_kernel.__name__}.{_EnvContext.__name__}.{_EnvContext.get_stride.__name__}")
@patch(f"{primer_kernel.__name__}.os.execve")
@patch(f"{primer_kernel.__name__}.{_Node_state_stride_src_updated_reached.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Node_state_local_venv_dir_abs_path_inited.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Node_state_local_cache_dir_abs_path_inited.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Factory_state_input_command_line.__name__}.create_state_node")
@patch.dict(
    os.environ,
    {
        "SHELL": "/bin/bash",
    },
    clear=True,
)
def test_command_executed_empty(
    mock_state_input_command_line,
    mock_state_local_cache_dir_abs_path_inited,
    mock_state_local_venv_dir_abs_path_inited,
    mock_state_stride_src_updated_reached,
    mock_os_execve,
    mock_get_stride,
    env_ctx,
    fs,
):
    # given:
    fs.create_dir("/fake")
    assert_parent_factories_mocked(
        env_ctx,
        _EnvState.state_command_executed.name,
    )
    mock_state_input_command_line.return_value.eval_own_state.return_value = ""
    mock_get_stride.return_value = _StateStride.stride_src_updated
    mock_state_stride_src_updated_reached.return_value.eval_own_state.return_value = _StateStride.stride_src_updated
    mock_state_local_venv_dir_abs_path_inited.return_value.eval_own_state.return_value = "/fake/venv"
    mock_state_local_cache_dir_abs_path_inited.return_value.eval_own_state.return_value = "/fake/cache"

    # when:
    env_ctx.eval_state(_EnvState.state_command_executed.name)

    # then:
    mock_os_execve.assert_called_once_with(
        "/bin/bash",
        [
            "/bin/bash",
            "--init-file",
            "/fake/cache/bash/.bashrc",
            "-i",
            "-c",
            "",
        ],
        {
            "SHELL": "/bin/bash",
        },
    )


@requires_posix
@patch(f"{primer_kernel.__name__}.{_EnvContext.__name__}.{_EnvContext.get_stride.__name__}")
@patch(f"{primer_kernel.__name__}.os.execve")
@patch(f"{primer_kernel.__name__}.{_Node_state_stride_src_updated_reached.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Node_state_local_venv_dir_abs_path_inited.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Node_state_local_cache_dir_abs_path_inited.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Factory_state_input_command_line.__name__}.create_state_node")
@patch.dict(
    os.environ,
    {
        "SHELL": "/bin/bash",
    },
    clear=True,
)
def test_command_executed_with_whitespace(
    mock_state_input_command_line,
    mock_state_local_cache_dir_abs_path_inited,
    mock_state_local_venv_dir_abs_path_inited,
    mock_state_stride_src_updated_reached,
    mock_os_execve,
    mock_get_stride,
    env_ctx,
    fs,
):
    # given:
    fs.create_dir("/fake")
    assert_parent_factories_mocked(
        env_ctx,
        _EnvState.state_command_executed.name,
    )
    mock_state_input_command_line.return_value.eval_own_state.return_value = "  echo hello  "
    mock_get_stride.return_value = _StateStride.stride_src_updated
    mock_state_stride_src_updated_reached.return_value.eval_own_state.return_value = _StateStride.stride_src_updated
    mock_state_local_venv_dir_abs_path_inited.return_value.eval_own_state.return_value = "/fake/venv"
    mock_state_local_cache_dir_abs_path_inited.return_value.eval_own_state.return_value = "/fake/cache"

    # when:
    env_ctx.eval_state(_EnvState.state_command_executed.name)

    # then:
    mock_os_execve.assert_called_once_with(
        "/bin/bash",
        [
            "/bin/bash",
            "--init-file",
            "/fake/cache/bash/.bashrc",
            "-i",
            "-c",
            "  echo hello  ",
        ],
        {
            "SHELL": "/bin/bash",
        },
    )


@patch(f"{primer_kernel.__name__}._get_target_platform", return_value=_TargetPlatform.platform_windows)
@patch(f"{primer_kernel.__name__}.{_EnvContext.__name__}.{_EnvContext.get_stride.__name__}")
@patch(f"{primer_kernel.__name__}.subprocess.run")
@patch(f"{primer_kernel.__name__}.{_Node_state_stride_src_updated_reached.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Node_state_local_venv_dir_abs_path_inited.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Node_state_local_cache_dir_abs_path_inited.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Factory_state_input_command_line.__name__}.create_state_node")
@patch.dict(
    os.environ,
    {
        "COMSPEC": "C:\\Windows\\cmd.exe",
    },
    clear=True,
)
@pytest.mark.parametrize(
    "command_line, expect_run",
    [
        # Evaluated on every bootstrap: nothing to run without a command:
        (None, False),
        ("echo hello", True),
    ],
)
def test_command_executed_on_windows(
    mock_state_input_command_line,
    mock_state_local_cache_dir_abs_path_inited,
    mock_state_local_venv_dir_abs_path_inited,
    mock_state_stride_src_updated_reached,
    mock_subprocess_run,
    mock_get_stride,
    mock_get_target_platform,
    command_line,
    expect_run,
    env_ctx,
    fs,
):
    # given:
    fs.create_dir("/fake")
    assert_parent_factories_mocked(
        env_ctx,
        _EnvState.state_command_executed.name,
    )
    mock_state_input_command_line.return_value.eval_own_state.return_value = command_line
    mock_get_stride.return_value = _StateStride.stride_src_updated
    mock_state_stride_src_updated_reached.return_value.eval_own_state.return_value = _StateStride.stride_src_updated
    mock_state_local_venv_dir_abs_path_inited.return_value.eval_own_state.return_value = "/fake/venv"
    mock_state_local_cache_dir_abs_path_inited.return_value.eval_own_state.return_value = "/fake/cache"
    mock_subprocess_run.return_value.returncode = 5

    # when:
    state_value = env_ctx.eval_state(_EnvState.state_command_executed.name)

    # then: `cmd.exe` runs as a child process (no `exec()` on Windows):
    if expect_run:
        assert state_value == 5
        mock_subprocess_run.assert_called_once()
        # FT_84_11_73_28.supported_python_versions.md: `call_args.args` needs Python >= 3.8:
        assert mock_subprocess_run.call_args[0][0].startswith('"C:\\Windows\\cmd.exe" /S /C ')
    else:
        assert state_value == 0
        mock_subprocess_run.assert_not_called()
