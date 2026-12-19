import os
from unittest.mock import (
    MagicMock,
    patch,
)

import pytest

from local_test.name_assertion import assert_test_module_name_embeds_str
from protoprimer import primer_kernel
from protoprimer.primer_kernel import (
    _ConfConstGeneral,
    _ContextBuilder,
    _EntryFunc,
    _EnvState,
    _ExecOperation,
    _Node_state_stride_py_venv_reached_is_app,
    _Node_state_stride_py_venv_reached_not_is_app,
    _StateStride,
)

"""
`_ExecOperation.op_start`/`_ExecOperation.op_shell` and `func_call_lib` do not create `venv`: they only enter an existing one.
"""

venv_ready_operations = [
    _ExecOperation.op_start,
    _ExecOperation.op_shell,
]


def create_node(
    node_class,
    is_app: bool,
    parent_values: dict,
):
    env_ctx = _ContextBuilder().entry_func(_EntryFunc.func_boot_env).is_app(is_app).state_stride(_StateStride.stride_py_unknown).build_context()
    node = node_class(env_ctx)
    node.eval_parent_state = MagicMock(side_effect=lambda state_name: parent_values.get(state_name, MagicMock()))
    return node


def test_relationship():
    assert_test_module_name_embeds_str(_EnvState.state_stride_py_venv_reached.name)


@pytest.mark.parametrize("exec_operation", venv_ready_operations)
@patch.dict(f"{os.__name__}.environ", {}, clear=True)
@patch(f"{primer_kernel.__name__}._switch_python", return_value=_StateStride.stride_py_venv)
@patch(f"{primer_kernel.__name__}._is_same_file", return_value=False)
def test_existing_venv_is_entered_without_validating_python_and_venv_type(
    mock_is_same_file,
    mock_switch_python,
    exec_operation,
    tmp_path,
):
    # given: the current `python` is already inside the `venv` and differs from the selected one
    venv_dir_path = tmp_path / "venv"
    venv_dir_path.mkdir()
    curr_python_path = os.path.join(str(venv_dir_path), _ConfConstGeneral.file_rel_path_venv_python)
    venv_driver = MagicMock()
    node = create_node(
        _Node_state_stride_py_venv_reached_is_app,
        True,
        {
            _EnvState.state_input_exec_operation_loaded.name: exec_operation,
            _EnvState.state_local_venv_dir_abs_path_inited.name: str(venv_dir_path),
            _EnvState.state_selected_python_file_abs_path_inited.name: str(tmp_path / "other" / "python"),
            _EnvState.state_local_conf_dir_abs_path_inited.name: str(tmp_path),
            _EnvState.state_version_constraints_file_basename_inited.name: "version_constraints.txt",
            _EnvState.state_venv_driver_prepared.name: venv_driver,
        },
    )

    # when:
    with patch(f"{primer_kernel.__name__}._get_path_to_curr_python", return_value=curr_python_path):
        node._eval_state_once()

    # then: nothing is validated or created
    mock_is_same_file.assert_not_called()
    venv_driver.is_mine_venv.assert_not_called()
    venv_driver.create_venv.assert_not_called()
    mock_switch_python.assert_called_once()


@pytest.mark.parametrize("exec_operation", venv_ready_operations)
@patch.dict(f"{os.__name__}.environ", {}, clear=True)
def test_failure_when_venv_is_missing(
    exec_operation,
    tmp_path,
):
    node = create_node(
        _Node_state_stride_py_venv_reached_is_app,
        True,
        {
            _EnvState.state_input_exec_operation_loaded.name: exec_operation,
            _EnvState.state_local_venv_dir_abs_path_inited.name: str(tmp_path / "no_venv"),
            _EnvState.state_selected_python_file_abs_path_inited.name: str(tmp_path / "python"),
            _EnvState.state_local_conf_dir_abs_path_inited.name: str(tmp_path),
            _EnvState.state_version_constraints_file_basename_inited.name: "version_constraints.txt",
        },
    )

    with patch(f"{primer_kernel.__name__}._get_path_to_curr_python", return_value=str(tmp_path / "python")):
        with pytest.raises(AssertionError) as exc_info:
            node._eval_state_once()

    assert "is supposed to be ready" in str(exc_info.value)
    assert _ExecOperation.op_boot.value in str(exc_info.value)


@patch(f"{primer_kernel.__name__}._switch_python", return_value=_StateStride.stride_py_venv)
def test_not_is_app_switches_to_python_of_existing_venv(
    mock_switch_python,
    tmp_path,
):
    # given:
    venv_dir_path = tmp_path / "venv"
    venv_dir_path.mkdir()
    node = create_node(
        _Node_state_stride_py_venv_reached_not_is_app,
        False,
        {
            _EnvState.state_input_start_id_var_loaded.name: "mock_start_id",
            _EnvState.state_proto_kernel_file_abs_path_inited.name: "/mock/proto_kernel.py",
            _EnvState.state_local_venv_dir_abs_path_inited.name: str(venv_dir_path),
        },
    )

    # when:
    with patch(f"{primer_kernel.__name__}._get_path_to_curr_python", return_value="/mock/curr/python"):
        node._eval_state_once()

    # then:
    mock_switch_python.assert_called_once_with(
        curr_python_path="/mock/curr/python",
        next_py_exec=_StateStride.stride_py_venv,
        next_python_path=os.path.join(str(venv_dir_path), _ConfConstGeneral.file_rel_path_venv_python),
        start_id="mock_start_id",
        proto_kernel_abs_file_path="/mock/proto_kernel.py",
    )


def test_not_is_app_failure_when_venv_is_missing(tmp_path):
    node = create_node(
        _Node_state_stride_py_venv_reached_not_is_app,
        False,
        {
            _EnvState.state_local_venv_dir_abs_path_inited.name: str(tmp_path / "no_venv"),
        },
    )

    with pytest.raises(AssertionError) as exc_info:
        node._eval_state_once()

    assert f"run `{_ExecOperation.op_boot.value}` first" in str(exc_info.value)
