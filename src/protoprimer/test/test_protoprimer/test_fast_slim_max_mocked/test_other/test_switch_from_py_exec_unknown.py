import os
import sys
from unittest.mock import patch

from local_test.base_test_class import BasePyfakefsTestClass
from local_test.fat_mocked_helper import clean_up_pyfakefs_file_log_handlers
from local_test.integrated_helper import test_python_version
from local_test.mock_subprocess import (
    mock_get_python_version_by_current,
)
from local_test.name_assertion import assert_test_func_name_embeds_str
from local_test.path_helper import abs_path
from protoprimer import primer_kernel
from protoprimer.primer_kernel import (
    _proto_main,
    _Node_state_proto_kernel_file_abs_path_inited_not_func_call_lib,
    _ConfConstClient,
    _ConfConstEnv,
    _ConfConstGeneral,
    _ConfConstInput,
    _ConfConstPrimer,
    ConfField,
    EnvVar,
    _StateStride,
    _write_json_file,
)


class ThisTestClass(BasePyfakefsTestClass):

    def setUp(self):
        self.setUpPyfakefs()

    def tearDown(self):
        clean_up_pyfakefs_file_log_handlers()
        super().tearDown()

    @patch.dict(f"{os.__name__}.environ", {}, clear=True)
    @patch(
        f"{primer_kernel.__name__}._get_python_version",
        new=mock_get_python_version_by_current,
    )
    @patch(f"{primer_kernel.__name__}._probe_python_file_abs_path")
    @patch(f"{primer_kernel.__name__}._get_default_start_id", return_value="mock_start_id")
    @patch(f"{primer_kernel.__name__}.{_Node_state_proto_kernel_file_abs_path_inited_not_func_call_lib.__name__}.eval_own_state")
    @patch(f"{primer_kernel.__name__}.os.execve")
    @patch.object(_ConfConstGeneral, "is_os_windows", False)
    def test_boot_switches_from_py_exec_stride_py_unknown(
        self,
        mock_execve,
        mock_state_proto_kernel_file_abs_path_inited,
        mock_get_default_start_id,
        mock_probe_python_file_abs_path,
    ):
        expected_python_path = "/mock/python"
        mock_probe_python_file_abs_path.return_value = expected_python_path
        assert_test_func_name_embeds_str(_StateStride.stride_py_unknown.name)

        # given:

        mock_client_dir = abs_path("/mock_client_dir")
        self.fs.create_dir(mock_client_dir)
        os.chdir(mock_client_dir)

        default_env_dir_rel_path = os.path.join(
            "dst_env_conf",
            "default_env",
        )
        self.fs.create_dir(default_env_dir_rel_path)
        self.fs.create_dir(os.path.dirname(_ConfConstPrimer.default_client_conf_file_rel_path))

        primer_conf_data = {
            ConfField.field_ref_root_dir_rel_path.value: ".",
            ConfField.field_global_conf_dir_rel_path.value: _ConfConstPrimer.default_client_conf_dir_rel_path,
        }
        _write_json_file(
            os.path.join(
                mock_client_dir,
                _ConfConstInput.default_file_basename_conf_primer,
            ),
            primer_conf_data,
        )

        client_conf_data = {
            ConfField.field_local_conf_pointer_rel_path.value: _ConfConstClient.default_dir_rel_path_leap_env_pointer_name,
            ConfField.field_default_env_dir_rel_path.value: default_env_dir_rel_path,
        }
        _write_json_file(
            os.path.join(
                mock_client_dir,
                _ConfConstPrimer.default_client_conf_file_rel_path,
            ),
            client_conf_data,
        )

        env_conf_data = {
            ConfField.field_required_python_version.value: test_python_version,
            ConfField.field_python_selector_file_rel_path.value: "path/to/test_python_selector.py",
            ConfField.field_local_venv_dir_rel_path.value: _ConfConstEnv.default_dir_rel_path_venv,
            ConfField.field_project_descriptors.value: _ConfConstEnv.default_project_descriptors,
        }
        _write_json_file(
            os.path.join(
                mock_client_dir,
                default_env_dir_rel_path,
                _ConfConstClient.default_file_basename_leap_env,
            ),
            env_conf_data,
        )

        state_proto_kernel_file_abs_path_inited = os.path.join(
            mock_client_dir,
            _ConfConstGeneral.default_proto_kernel_basename,
        )
        self.fs.create_file(state_proto_kernel_file_abs_path_inited)
        mock_state_proto_kernel_file_abs_path_inited.return_value = state_proto_kernel_file_abs_path_inited

        script_basename = os.path.basename(os.path.abspath(__file__))

        test_args = [
            script_basename,
        ]

        execv_args = [
            expected_python_path,
            "-I",
            *test_args,
        ]

        def execve_side_effect_with_exception(
            path,
            argv,
            env,
        ):
            raise AssertionError(argv)

        mock_execve.side_effect = execve_side_effect_with_exception

        # when:

        with patch.object(sys, "argv", test_args):
            # this assertion comes from `mock_execve`:
            with self.assertRaises(AssertionError) as cm:
                _proto_main()
            self.assertEqual(execv_args, cm.exception.args[0])

        # then:

        mock_execve.assert_called_once_with(
            path=expected_python_path,
            argv=execv_args,
            env={
                EnvVar.var_PROTOPRIMER_PY_EXEC.value: _StateStride.stride_py_required.name,
                EnvVar.var_PROTOPRIMER_START_ID.value: "mock_start_id",
                EnvVar.var_PROTOPRIMER_PROTO_KERNEL.value: state_proto_kernel_file_abs_path_inited,
            },
        )
