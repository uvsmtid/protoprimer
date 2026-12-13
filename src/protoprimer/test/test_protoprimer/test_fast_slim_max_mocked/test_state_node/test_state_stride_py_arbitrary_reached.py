import os
from unittest.mock import patch

import pytest

from local_test.mock_verifier import (
    assert_parent_factories_mocked,
)
from local_test.name_assertion import assert_test_module_name_embeds_str
from protoprimer import primer_kernel
from protoprimer.primer_kernel import (
    _Factory_state_input_exec_operation_loaded,
    _Node_state_input_start_id_var_loaded,
    _ConfConstGeneral,
    _ConfConstInput,
    _ContextBuilder,
    _EntryFunc,
    _EnvState,
    _StateStride,
)


# FT_06_21_47_71.windows_support.md:
# The `venv` bin dir and the `PATH` separator differ per platform.
path_with_venv_bin = os.pathsep.join(
    [
        os.path.join("/path/to/venv", _ConfConstGeneral.file_rel_path_venv_bin),
        "/usr/bin",
    ]
)


@pytest.fixture
def env_ctx():
    return (
        _ContextBuilder()
        #
        .entry_func(_EntryFunc.func_boot_env)
        #
        .is_app(True)
        #
        .build_context()
    )


def test_relationship():
    assert_test_module_name_embeds_str(_EnvState.state_stride_py_arbitrary_reached.name)


@patch.dict(
    f"{os.__name__}.environ",
    {
        _ConfConstInput.ext_env_var_VIRTUAL_ENV: "/path/to/venv",
        _ConfConstInput.ext_env_var_PATH: path_with_venv_bin,
    },
    clear=True,
)
@patch(
    f"{primer_kernel.__name__}._EnvContext.set_max_stride",
    return_value=_StateStride.stride_py_arbitrary,
)
@patch(f"{primer_kernel.__name__}._get_path_to_curr_python")
@patch(f"{primer_kernel.__name__}._get_path_to_base_python")
@patch(f"{primer_kernel.__name__}._switch_python")
@patch(f"{primer_kernel.__name__}.{_Node_state_input_start_id_var_loaded.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Factory_state_input_exec_operation_loaded.__name__}.create_state_node")
def test_py_exec_stride_py_unknown_in_venv(
    mock_state_input_exec_operation_loaded,
    mock_state_input_start_id_var_loaded,
    mock_switch_python,
    mock_get_path_to_base_python,
    mock_get_path_to_curr_python,
    mock_set_max_stride,
    env_ctx,
):
    # given:

    assert_parent_factories_mocked(
        env_ctx,
        _EnvState.state_stride_py_arbitrary_reached.name,
    )

    mock_state_input_start_id_var_loaded.return_value.eval_own_state.return_value = "mock_start_id"

    mock_get_path_to_curr_python.return_value = "/path/to/venv/bin/python"
    mock_get_path_to_base_python.return_value = "/usr/bin/python"

    mock_switch_python.return_value = _StateStride.stride_py_arbitrary

    # when:

    state_value = env_ctx.eval_state(_EnvState.state_stride_py_arbitrary_reached.name)

    # then:

    assert state_value == _StateStride.stride_py_arbitrary

    mock_switch_python.assert_called_once_with(
        curr_python_path=mock_get_path_to_curr_python.return_value,
        next_py_exec=_StateStride.stride_py_arbitrary,
        next_python_path=mock_get_path_to_base_python.return_value,
        start_id="mock_start_id",
        proto_kernel_abs_file_path=None,
        required_environ={
            _ConfConstInput.ext_env_var_PATH: "/usr/bin",
            # NOTE: No more `_ConfConstInput.ext_env_var_VIRTUAL_ENV`.
        },
    )


@patch.dict(
    f"{os.__name__}.environ",
    {
        # NOTE: Even if `venv` is part of the `PATH`, it is not detectable:
        _ConfConstInput.ext_env_var_PATH: path_with_venv_bin,
    },
    clear=True,
)
@patch(
    f"{primer_kernel.__name__}._EnvContext.set_max_stride",
    return_value=_StateStride.stride_py_arbitrary,
)
@patch(f"{primer_kernel.__name__}._get_path_to_curr_python")
@patch(f"{primer_kernel.__name__}._get_path_to_base_python")
@patch(f"{primer_kernel.__name__}._switch_python")
@patch(f"{primer_kernel.__name__}.{_Node_state_input_start_id_var_loaded.__name__}.create_state_node")
@patch(f"{primer_kernel.__name__}.{_Factory_state_input_exec_operation_loaded.__name__}.create_state_node")
def test_py_exec_stride_py_unknown_not_in_venv(
    mock_state_input_exec_operation_loaded,
    mock_state_input_start_id_var_loaded,
    mock_switch_python,
    mock_get_path_to_base_python,
    mock_get_path_to_curr_python,
    mock_set_max_stride,
    env_ctx,
):
    # given:

    assert_parent_factories_mocked(
        env_ctx,
        _EnvState.state_stride_py_arbitrary_reached.name,
    )

    mock_state_input_start_id_var_loaded.return_value.eval_own_state.return_value = "mock_start_id"

    mock_get_path_to_curr_python.return_value = "/usr/bin/python"
    mock_get_path_to_base_python.return_value = "/usr/bin/python"

    mock_switch_python.return_value = _StateStride.stride_py_arbitrary

    # when:

    state_value = env_ctx.eval_state(_EnvState.state_stride_py_arbitrary_reached.name)

    # then:

    assert state_value == _StateStride.stride_py_arbitrary

    mock_switch_python.assert_called_once_with(
        curr_python_path=mock_get_path_to_curr_python.return_value,
        next_py_exec=_StateStride.stride_py_arbitrary,
        next_python_path=mock_get_path_to_base_python.return_value,
        start_id="mock_start_id",
        proto_kernel_abs_file_path=None,
        required_environ={
            _ConfConstInput.ext_env_var_PATH: path_with_venv_bin,
        },
    )
