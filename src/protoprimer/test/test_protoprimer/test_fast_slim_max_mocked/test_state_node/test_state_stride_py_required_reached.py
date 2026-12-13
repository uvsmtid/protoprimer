import os
from unittest.mock import patch

from local_test.base_test_class import BasePyfakefsTestClass
from local_test.integrated_helper import test_python_abs_path
from local_test.mock_verifier import (
    assert_parent_factories_mocked,
)
from local_test.name_assertion import assert_test_module_name_embeds_str
from protoprimer import primer_kernel
from protoprimer.primer_kernel import (
    _Node_state_default_file_log_handler_configured,
    _Node_state_input_start_id_var_loaded,
    _Factory_state_local_conf_file_abs_path_inited,
    _Node_state_local_tmp_dir_abs_path_inited,
    _Node_state_local_venv_dir_abs_path_inited,
    _Factory_state_prepare_venv_finalized,
    _Factory_state_proto_kernel_file_abs_path_inited,
    _Node_state_selected_python_file_abs_path_inited,
    _Factory_state_input_exec_operation_loaded,
    _ConfConstEnv,
    _ConfConstGeneral,
    _ContextBuilder,
    _EntryFunc,
    _EnvContext,
    _EnvState,
    _StateStride,
    _ExecOperation,
)

mock_client_dir = "/mock_client_dir"
state_proto_kernel_file_abs_path_inited = os.path.join(
    mock_client_dir,
    _ConfConstGeneral.default_proto_kernel_basename,
)
target_dst_dir_path = "target_dst_dir"

non_default_file_abs_path_python = "/oct/bin/python3"
non_default_dir_abs_path_venv = "/another/venv"


# noinspection PyPep8Naming
class ThisTestClass(BasePyfakefsTestClass):

    def setUp(self):
        self.setUpPyfakefs()
        self.env_ctx = (
            _ContextBuilder()
            #
            .entry_func(_EntryFunc.func_boot_env)
            #
            .is_app(True)
            #
            .state_stride(_StateStride.stride_py_unknown)
            #
            .build_context()
        )

        self.fs.create_dir(mock_client_dir)
        os.chdir(mock_client_dir)

        self.fs.create_file(state_proto_kernel_file_abs_path_inited)

        self.fs.create_dir(target_dst_dir_path)

    # noinspection PyMethodMayBeStatic
    def test_relationship(self):
        assert_test_module_name_embeds_str(_EnvState.state_stride_py_required_reached.name)

    def test_assumptions_used_in_other_tests(self):
        self.assertNotEqual(
            non_default_file_abs_path_python,
            test_python_abs_path,
        )

    ####################################################################################################################
    @patch.dict(
        os.environ,
        {primer_kernel.EnvVar.var_PROTOPRIMER_PY_EXEC.value: _StateStride.stride_py_arbitrary.name},
        clear=True,
    )
    @patch(f"{primer_kernel.__name__}.{_Node_state_input_start_id_var_loaded.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Node_state_local_tmp_dir_abs_path_inited.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Node_state_default_file_log_handler_configured.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_proto_kernel_file_abs_path_inited.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_local_conf_file_abs_path_inited.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Node_state_local_venv_dir_abs_path_inited.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Node_state_selected_python_file_abs_path_inited.__name__}.create_state_node")
    @patch(
        f"{primer_kernel.__name__}._get_path_to_curr_python",
        return_value=test_python_abs_path,
    )
    @patch(f"{primer_kernel.__name__}.os.execve")
    @patch(f"{primer_kernel.__name__}.subprocess.check_call")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_prepare_venv_finalized.__name__}.create_state_node")
    # FT_06_21_47_71.windows_support.md:
    # `os.execve` is mocked: pin the POSIX branch of `_switch_python`.
    @patch.object(_ConfConstGeneral, "is_os_windows", False)
    def test_success_on_arbitrary_py_exec_outside_venv(
        self,
        mock_state_prepare_venv_finalized,
        mock_check_call,
        mock_execve,
        mock_get_path_to_curr_python,
        mock_state_selected_python_file_abs_path_inited,
        mock_state_local_venv_dir_abs_path_inited,
        mock_state_local_conf_file_abs_path_inited,
        mock_state_proto_kernel_file_abs_path_inited,
        mock_state_default_file_log_handler_configured,
        mock_state_local_tmp_dir_abs_path_inited,
        mock_state_input_start_id_var_loaded,
    ):

        # given:
        self.env_ctx._exec_operation = _ExecOperation.op_boot
        self.env_ctx._prepare_venv = True

        assert_parent_factories_mocked(
            self.env_ctx,
            _EnvState.state_stride_py_required_reached.name,
        )
        mock_state_prepare_venv_finalized.return_value.eval_own_state.return_value = True

        mock_state_input_start_id_var_loaded.return_value.eval_own_state.return_value = "mock_start_id"
        mock_state_proto_kernel_file_abs_path_inited.return_value.eval_own_state.return_value = "any/path"

        # Make sure `path_to_curr_python` != `configured python`:
        mock_state_selected_python_file_abs_path_inited.return_value.eval_own_state.return_value = "/a/different/python"

        # Make sure `_is_sub_path` is false:
        mock_state_local_venv_dir_abs_path_inited.return_value.eval_own_state.return_value = "/not/the/parent/of/current/python"

        mock_state_local_conf_file_abs_path_inited.return_value.eval_own_state.return_value = "any/path"

        # when:

        self.env_ctx.eval_state(_EnvState.state_stride_py_required_reached.name)

        # then:

        # With `stride_py_arbitrary`, we expect `execve` to be called to switch `python`.
        mock_execve.assert_called_once()
        mock_check_call.assert_not_called()
        mock_get_path_to_curr_python.assert_called_once()

    @patch.dict(
        os.environ,
        {primer_kernel.EnvVar.var_PROTOPRIMER_PY_EXEC.value: _StateStride.stride_py_required.name},
        clear=True,
    )
    @patch(f"{primer_kernel.__name__}.{_Node_state_input_start_id_var_loaded.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Node_state_local_tmp_dir_abs_path_inited.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Node_state_default_file_log_handler_configured.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_proto_kernel_file_abs_path_inited.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_local_conf_file_abs_path_inited.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Node_state_local_venv_dir_abs_path_inited.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Node_state_selected_python_file_abs_path_inited.__name__}.create_state_node")
    @patch(
        f"{primer_kernel.__name__}._get_path_to_curr_python",
        return_value=test_python_abs_path,
    )
    @patch(f"{primer_kernel.__name__}.os.execve")
    @patch(f"{primer_kernel.__name__}.subprocess.check_call")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_prepare_venv_finalized.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_input_exec_operation_loaded.__name__}.create_state_node")
    def test_skip_if_py_exec_is_already_required(
        self,
        mock_input_exec_operation_loaded,
        mock_state_prepare_venv_finalized,
        mock_check_call,
        mock_execve,
        mock_get_path_to_curr_python,
        mock_state_selected_python_file_abs_path_inited,
        mock_state_local_venv_dir_abs_path_inited,
        mock_state_local_conf_file_abs_path_inited,
        mock_state_proto_kernel_file_abs_path_inited,
        mock_state_default_file_log_handler_configured,
        mock_state_local_tmp_dir_abs_path_inited,
        mock_state_input_start_id_var_loaded,
    ):
        # given:
        self.env_ctx._exec_operation = _ExecOperation.op_boot
        self.env_ctx._prepare_venv = True
        self.env_ctx._state_stride = _StateStride.stride_py_required
        mock_state_prepare_venv_finalized.return_value.eval_own_state.return_value = True

        # when:
        actual_result = self.env_ctx.eval_state(_EnvState.state_stride_py_required_reached.name)

        # then:
        self.assertEqual(
            _StateStride.stride_py_required,
            actual_result,
        )
        mock_execve.assert_not_called()
        mock_check_call.assert_not_called()
        mock_get_path_to_curr_python.assert_not_called()

    @patch.dict(
        os.environ,
        {primer_kernel.EnvVar.var_PROTOPRIMER_PY_EXEC.value: _StateStride.stride_py_arbitrary.name},
        clear=True,
    )
    @patch(f"{primer_kernel.__name__}.{_Node_state_input_start_id_var_loaded.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Node_state_local_tmp_dir_abs_path_inited.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Node_state_default_file_log_handler_configured.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_proto_kernel_file_abs_path_inited.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_local_conf_file_abs_path_inited.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Node_state_local_venv_dir_abs_path_inited.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Node_state_selected_python_file_abs_path_inited.__name__}.create_state_node")
    @patch(
        f"{primer_kernel.__name__}._get_path_to_curr_python",
        return_value=non_default_file_abs_path_python,
    )
    @patch(f"{primer_kernel.__name__}.os.execve")
    @patch(f"{primer_kernel.__name__}.subprocess.check_call")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_prepare_venv_finalized.__name__}.create_state_node")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_input_exec_operation_loaded.__name__}.create_state_node")
    def test_success_if_correct_python_is_already_used(
        self,
        mock_input_exec_operation_loaded,
        mock_state_prepare_venv_finalized,
        mock_check_call,
        mock_execve,
        mock_get_path_to_curr_python,
        mock_state_selected_python_file_abs_path_inited,
        mock_state_local_venv_dir_abs_path_inited,
        mock_state_local_conf_file_abs_path_inited,
        mock_state_proto_kernel_file_abs_path_inited,
        mock_state_default_file_log_handler_configured,
        mock_state_local_tmp_dir_abs_path_inited,
        mock_state_input_start_id_var_loaded,
    ):
        # given:
        self.env_ctx._exec_operation = _ExecOperation.op_boot
        self.env_ctx._prepare_venv = True
        mock_state_prepare_venv_finalized.return_value.eval_own_state.return_value = True
        mock_state_selected_python_file_abs_path_inited.return_value.eval_own_state.return_value = non_default_file_abs_path_python
        mock_state_local_venv_dir_abs_path_inited.return_value.eval_own_state.return_value = non_default_dir_abs_path_venv

        # when:
        actual_result = self.env_ctx.eval_state(_EnvState.state_stride_py_required_reached.name)

        # then:
        self.assertEqual(
            _StateStride.stride_py_required,
            actual_result,
        )
        mock_execve.assert_not_called()
        mock_check_call.assert_not_called()
        mock_get_path_to_curr_python.assert_called_once()
