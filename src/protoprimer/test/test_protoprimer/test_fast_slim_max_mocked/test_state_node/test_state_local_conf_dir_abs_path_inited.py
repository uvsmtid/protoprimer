import os
import sys
import typing
from unittest.mock import patch

from local_repo.cmd_prime_env import customize_env_context
from local_test.base_test_class import BasePyfakefsTestClass
from local_test.mock_verifier import (
    assert_parent_factories_mocked,
)
from local_test.name_assertion import assert_test_module_name_embeds_str
from protoprimer import primer_kernel
from protoprimer.primer_kernel import (
    _ConfConstGeneral,
    _read_text_file,
    _BaseNode_state_local_conf_dir_abs_path_inited,
    _Factory_state_local_conf_dir_abs_path_inited,
    _Node_state_client_conf_file_data_loaded,
    _NodeFactory,
    _Node_state_global_conf_dir_abs_path_inited,
    _Node_state_local_conf_dir_abs_path_inited_boot,
    _Node_state_local_conf_dir_abs_path_inited_eval,
    _Node_state_local_conf_dir_abs_path_inited_reset,
    _Node_state_local_conf_dir_abs_path_inited_read,
    _Node_state_ref_root_dir_abs_path_inited,
    _Factory_state_selected_env_dir_rel_path_inited,
    _ConfConstClient,
    _ConfConstInput,
    _ConfConstPrimer,
    ConfField,
    _EnvState,
    _ExecOperation,
    _write_json_file,
)


_mock_client_dir = os.path.abspath(os.sep + "mock_client_dir")
_mock_global_conf_dir = os.path.abspath(os.sep + "mock_global_conf_dir")
_mock_ref_root = os.path.abspath(os.sep + "mock_ref_root")
_ref_root = os.path.abspath(os.sep + "ref_root")


def _abs_path_content(basename: str) -> str:
    return os.path.abspath(os.sep + os.path.join("abs", basename))


# noinspection PyPep8Naming
class ThisTestClass(BasePyfakefsTestClass):

    def setUp(self):
        self.setUpPyfakefs()
        self.env_ctx = customize_env_context()
        patcher = patch(f"{primer_kernel.__name__}.{_Node_state_global_conf_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
        self.mock_state_global_conf_dir_abs_path_inited = patcher.start()
        self.addCleanup(patcher.stop)
        self.mock_state_global_conf_dir_abs_path_inited.return_value.eval_own_state.return_value = _mock_global_conf_dir

    # noinspection PyMethodMayBeStatic
    def test_relationship(self):
        assert_test_module_name_embeds_str(_EnvState.state_local_conf_dir_abs_path_inited.name)

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_success_when_pointer_is_nested(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given:
        pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_boot, "target_dir", "target_dir", pointer_rel_path=os.path.join("conf", "lconf"))

        # when:
        result = self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then: the content is relative to `ref_root` (not to the pointer dir)
        self.assertEqual(pointer_abs_path, os.path.join(_mock_client_dir, "conf", "lconf"))
        self.assertEqual(result, os.path.join(_mock_client_dir, "target_dir"))

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_boot_creates_nested_pointer_with_ref_root_relative_content(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given:
        pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_boot, "target_dir", None, pointer_rel_path=os.path.join("conf", "lconf"))

        # when:
        self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then:
        self.assertEqual(self._read_pointer_text(pointer_abs_path), "target_dir")

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_failure_when_pointer_is_symlink(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given:
        pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_start, "target_dir", None)
        self.fs.create_symlink(pointer_abs_path, "target_dir")

        # when:
        with self.assertRaises(AssertionError) as ctx:
            self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then:
        self.assertIn("is not a file", str(ctx.exception))

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_failure_when_pointer_is_dir(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given:
        pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_start, "target_dir", None)
        self.fs.create_dir(pointer_abs_path)

        # when:
        with self.assertRaises(AssertionError) as ctx:
            self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then:
        self.assertIn("is not a file", str(ctx.exception))

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_failure_when_pointer_content_is_invalid(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        for pointer_content, expected_message in [
            ("", "single line"),
            ("target_dir\nother_dir\n", "single line"),
            (_abs_path_content("target_dir") + _ConfConstGeneral.text_eol, "relative to"),
            (f"missing_dir{_ConfConstGeneral.text_eol}", "not a dir"),
        ]:
            with self.subTest(pointer_content=pointer_content):
                self.env_ctx = customize_env_context()
                # given: nothing is selected - the persisted pointer is the only choice
                pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_start, None, None)
                if os.path.lexists(pointer_abs_path):
                    os.remove(pointer_abs_path)
                self.fs.create_file(pointer_abs_path, contents=pointer_content)

                # when:
                with self.assertRaises(AssertionError) as ctx:
                    self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

                # then:
                self.assertIn(expected_message, str(ctx.exception))

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_reset_overwrites_pointer_with_invalid_content(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given:
        pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_reset, "selected_dir", None)
        self.fs.create_file(pointer_abs_path, contents="missing_dir\n\nother\n")

        # when:
        self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then:
        self.assertEqual(self._read_pointer_text(pointer_abs_path), "selected_dir")

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_reset_fails_when_pointer_is_symlink(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given:
        pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_reset, "selected_dir", None)
        self.fs.create_symlink(pointer_abs_path, "selected_dir")

        # when:
        with self.assertRaises(AssertionError) as ctx:
            self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then:
        self.assertIn("is not a file", str(ctx.exception))
        self.assertTrue(os.path.islink(pointer_abs_path))

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_success_when_local_env_conf_dir_is_none(
        self,
        mock_state_selected_env_dir_rel_path_inited,
        mock_state_ref_root_dir_abs_path_inited,
        mock_state_client_conf_file_data_loaded,
    ):
        # given:
        assert_parent_factories_mocked(
            self.env_ctx,
            _EnvState.state_local_conf_dir_abs_path_inited.name,
        )

        mock_ref_root = _mock_ref_root
        mock_state_ref_root_dir_abs_path_inited.return_value.eval_own_state.return_value = mock_ref_root
        mock_state_selected_env_dir_rel_path_inited.return_value.eval_own_state.return_value = None
        mock_state_client_conf_file_data_loaded.return_value.eval_own_state.return_value = {}  # no pointer, no default

        # when:
        result = self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then: nothing selected, nothing persisted, no default => global config dir
        self.assertEqual(result, _mock_global_conf_dir)

    # noinspection PyMethodMayBeStatic
    def _read_pointer_text(self, pointer_abs_path: str) -> str:
        return _read_text_file(pointer_abs_path).strip()

    def _given_env_with_persisted_pointer(
        self,
        mock_state_selected_env_dir_rel_path_inited,
        mock_state_ref_root_dir_abs_path_inited,
        mock_state_client_conf_file_data_loaded,
        exec_operation: typing.Optional[_ExecOperation],
        selected_env_dir_rel_path: typing.Optional[str],
        persisted_env_dir_rel_path: typing.Optional[str],
        default_env_dir_rel_path: typing.Optional[str] = None,
        pointer_rel_path: str = _ConfConstClient.default_dir_rel_path_leap_env_pointer_name,
    ) -> str:
        """
        Set up `ref_root` with `selected` and `persisted` env dirs (the latter is `None` if the pointer is missing).

        Returns the pointer abs path.
        """
        # NOTE: the node is instantiated (and cached) lazily, set the exec operation before:
        self.env_ctx._exec_operation = exec_operation
        assert_parent_factories_mocked(
            self.env_ctx,
            _EnvState.state_local_conf_dir_abs_path_inited.name,
        )

        mock_client_dir = _mock_client_dir
        # NOTE: idempotent setup (can be called repeatedly in one test):
        if not os.path.exists(mock_client_dir):
            self.fs.create_dir(mock_client_dir)
        os.chdir(mock_client_dir)

        pointer_abs_path = os.path.join(
            mock_client_dir,
            pointer_rel_path,
        )
        if not os.path.exists(os.path.dirname(pointer_abs_path)):
            self.fs.create_dir(os.path.dirname(pointer_abs_path))
        for env_dir_rel_path in [selected_env_dir_rel_path, persisted_env_dir_rel_path, default_env_dir_rel_path]:
            if env_dir_rel_path is not None and not os.path.exists(env_dir_rel_path):
                self.fs.create_dir(env_dir_rel_path)
        if persisted_env_dir_rel_path is not None and not os.path.lexists(pointer_abs_path):
            self.fs.create_file(
                pointer_abs_path,
                contents=f"{persisted_env_dir_rel_path}{_ConfConstGeneral.text_eol}",
            )

        mock_state_ref_root_dir_abs_path_inited.return_value.eval_own_state.return_value = mock_client_dir
        client_conf_data = {ConfField.field_local_conf_pointer_rel_path.value: pointer_rel_path}
        if default_env_dir_rel_path is not None:
            client_conf_data[ConfField.field_default_env_dir_rel_path.value] = default_env_dir_rel_path
        mock_state_client_conf_file_data_loaded.return_value.eval_own_state.return_value = client_conf_data
        mock_state_selected_env_dir_rel_path_inited.return_value.eval_own_state.return_value = selected_env_dir_rel_path
        return pointer_abs_path

    # noinspection PyMethodMayBeStatic
    def test_factory_selects_node_by_exec_operation(self):
        for exec_operation, expected_node_class in [
            (_ExecOperation.op_eval, _Node_state_local_conf_dir_abs_path_inited_eval),
            (_ExecOperation.op_reset, _Node_state_local_conf_dir_abs_path_inited_reset),
            (_ExecOperation.op_boot, _Node_state_local_conf_dir_abs_path_inited_boot),
            (_ExecOperation.op_start, _Node_state_local_conf_dir_abs_path_inited_read),
            (_ExecOperation.op_shell, _Node_state_local_conf_dir_abs_path_inited_read),
            (_ExecOperation.op_wrap, _Node_state_local_conf_dir_abs_path_inited_read),
            (None, _Node_state_local_conf_dir_abs_path_inited_read),
        ]:
            with self.subTest(exec_operation=exec_operation):
                self.env_ctx._exec_operation = exec_operation
                state_node = _Factory_state_local_conf_dir_abs_path_inited(self.env_ctx).create_state_node()
                self.assertIs(type(state_node), expected_node_class)

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_strict_returns_direct_env_dir_not_pointer_when_persisted_matches(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given:
        pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_boot, "target_dir", "target_dir")

        # when:
        result = self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then:
        self.assertEqual(result, os.path.join(_mock_client_dir, "target_dir"))
        self.assertNotEqual(result, pointer_abs_path)

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_strict_creates_pointer_and_returns_direct_env_dir_when_not_persisted(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given:
        pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_boot, "target_dir", None)

        # when:
        result = self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then:
        self.assertEqual(result, os.path.join(_mock_client_dir, "target_dir"))
        self.assertEqual(self._read_pointer_text(pointer_abs_path), "target_dir")

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_strict_fails_on_mismatch_for_ops_which_only_read_persisted_env(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        for exec_operation in [
            _ExecOperation.op_boot,
            _ExecOperation.op_start,
            _ExecOperation.op_shell,
        ]:
            with self.subTest(exec_operation=exec_operation):
                self.env_ctx = customize_env_context()
                self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, exec_operation, "selected_dir", "persisted_dir")

                with self.assertRaises(AssertionError) as ctx:
                    self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

                self.assertIn("not the same as the provided path", str(ctx.exception))

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_reset_overwrites_persisted_pointer_on_mismatch(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given:
        pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_reset, "selected_dir", "persisted_dir")

        # when:
        result = self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then:
        self.assertEqual(self._read_pointer_text(pointer_abs_path), "selected_dir")
        self.assertEqual(result, os.path.join(_mock_client_dir, "selected_dir"))

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_reset_keeps_persisted_pointer_on_match(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given:
        pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_reset, "target_dir", "target_dir")

        # when:
        result = self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then:
        self.assertEqual(self._read_pointer_text(pointer_abs_path), "target_dir")
        self.assertEqual(result, os.path.join(_mock_client_dir, "target_dir"))

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_reset_creates_pointer_when_not_persisted(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given:
        pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_reset, "selected_dir", None)

        # when:
        self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then:
        self.assertEqual(self._read_pointer_text(pointer_abs_path), "selected_dir")

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_reset_never_deletes_real_dir_in_place_of_pointer(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given:
        pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_reset, "selected_dir", None)
        self.fs.create_dir(pointer_abs_path)

        # when:
        with self.assertRaises(AssertionError) as ctx:
            self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then:
        self.assertIn("is not a file", str(ctx.exception))
        self.assertTrue(os.path.isdir(pointer_abs_path))

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_eval_ignores_persisted_pointer_on_mismatch(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given:
        pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_eval, "selected_dir", "persisted_dir")

        # when:
        result = self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then:
        self.assertEqual(result, os.path.join(_mock_client_dir, "selected_dir"))
        self.assertEqual(self._read_pointer_text(pointer_abs_path), "persisted_dir")

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_eval_does_not_create_pointer_when_not_persisted(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given:
        pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_eval, "selected_dir", None)

        # when:
        result = self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then:
        self.assertEqual(result, os.path.join(_mock_client_dir, "selected_dir"))
        self.assertFalse(os.path.lexists(pointer_abs_path))

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_eval_works_when_entry_is_not_a_pointer(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given:
        pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_eval, "selected_dir", None)
        self.fs.create_dir(pointer_abs_path)

        # when:
        result = self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then:
        self.assertEqual(result, os.path.join(_mock_client_dir, "selected_dir"))

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_nothing_selected_uses_persisted_pointer_value_for_all_ops(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        for exec_operation in [
            _ExecOperation.op_boot,
            _ExecOperation.op_reset,
            _ExecOperation.op_start,
            _ExecOperation.op_shell,
            _ExecOperation.op_wrap,
            _ExecOperation.op_eval,
            None,
        ]:
            with self.subTest(exec_operation=exec_operation):
                self.env_ctx = customize_env_context()
                pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, exec_operation, None, "persisted_dir", default_env_dir_rel_path="default_dir")

                result = self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

                # the default is only a fallback - the persisted value wins and the pointer is untouched:
                self.assertEqual(result, os.path.join(_mock_client_dir, "persisted_dir"))
                self.assertEqual(self._read_pointer_text(pointer_abs_path), "persisted_dir")

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_nothing_selected_nothing_persisted_uses_default_and_only_boot_and_reset_persist_it(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        for exec_operation, expect_link in [
            (_ExecOperation.op_boot, True),
            (_ExecOperation.op_reset, True),
            (_ExecOperation.op_start, False),
            (_ExecOperation.op_shell, False),
            (_ExecOperation.op_wrap, False),
            (_ExecOperation.op_eval, False),
            (None, False),
        ]:
            with self.subTest(exec_operation=exec_operation):
                self.env_ctx = customize_env_context()
                pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, exec_operation, None, None, default_env_dir_rel_path="default_dir")
                if os.path.lexists(pointer_abs_path):
                    os.remove(pointer_abs_path)

                result = self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

                self.assertEqual(result, os.path.join(_mock_client_dir, "default_dir"))
                self.assertEqual(os.path.isfile(pointer_abs_path), expect_link)
                if expect_link:
                    self.assertEqual(self._read_pointer_text(pointer_abs_path), "default_dir")

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_nothing_selected_nothing_persisted_no_default_uses_global_conf_dir_without_pointer(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        for exec_operation in [
            _ExecOperation.op_boot,
            _ExecOperation.op_reset,
            _ExecOperation.op_start,
            _ExecOperation.op_eval,
            None,
        ]:
            with self.subTest(exec_operation=exec_operation):
                self.env_ctx = customize_env_context()
                pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, exec_operation, None, None)
                if os.path.lexists(pointer_abs_path):
                    os.remove(pointer_abs_path)

                result = self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

                self.assertEqual(result, _mock_global_conf_dir)
                self.assertFalse(os.path.lexists(pointer_abs_path))

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_read_ops_do_not_create_pointer_for_selected_env(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        for exec_operation in [
            _ExecOperation.op_start,
            _ExecOperation.op_shell,
            _ExecOperation.op_wrap,
        ]:
            with self.subTest(exec_operation=exec_operation):
                self.env_ctx = customize_env_context()
                pointer_abs_path = self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, exec_operation, "selected_dir", None)
                if os.path.lexists(pointer_abs_path):
                    os.remove(pointer_abs_path)

                result = self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

                self.assertEqual(result, os.path.join(_mock_client_dir, "selected_dir"))
                self.assertFalse(os.path.lexists(pointer_abs_path))

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_selected_env_is_used_when_pointer_is_not_configured(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given:
        self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_boot, "selected_dir", None)
        mock_client_conf.return_value.eval_own_state.return_value = {}

        # when:
        result = self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then:
        self.assertEqual(result, os.path.join(_mock_client_dir, "selected_dir"))

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_failure_when_default_env_path_is_absolute(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given:
        self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_boot, None, None)
        mock_client_conf.return_value.eval_own_state.return_value = {
            ConfField.field_local_conf_pointer_rel_path.value: _ConfConstClient.default_dir_rel_path_leap_env_pointer_name,
            ConfField.field_default_env_dir_rel_path.value: _abs_path_content("default_env"),
        }

        # when:
        with self.assertRaises(AssertionError) as ctx:
            self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then:
        self.assertIn("must be a relative path", str(ctx.exception))

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_read_outside_of_app_uses_persisted_env_without_comparing_it(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given: `_is_app` is `False` (e.g. `_EntryFunc.func_start_app`), the selected env mismatches the persisted one
        self.env_ctx._is_app = False
        self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_start, "selected_dir", "persisted_dir")

        # when:
        result = self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then:
        self.assertEqual(result, os.path.join(_mock_client_dir, "persisted_dir"))

    @patch(f"{primer_kernel.__name__}.{_Node_state_client_conf_file_data_loaded.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Node_state_ref_root_dir_abs_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    @patch(f"{primer_kernel.__name__}.{_Factory_state_selected_env_dir_rel_path_inited.__name__}.{_NodeFactory.create_state_node.__name__}")
    def test_reset_uses_selected_env_when_pointer_is_not_configured(
        self,
        mock_selected,
        mock_ref_root,
        mock_client_conf,
    ):
        # given:
        self._given_env_with_persisted_pointer(mock_selected, mock_ref_root, mock_client_conf, _ExecOperation.op_reset, "selected_dir", None)
        mock_client_conf.return_value.eval_own_state.return_value = {}

        # when:
        result = self.env_ctx.eval_state(_EnvState.state_local_conf_dir_abs_path_inited.name)

        # then: nothing to persist the env in
        self.assertEqual(result, os.path.join(_mock_client_dir, "selected_dir"))

    # noinspection PyMethodMayBeStatic
    def test_base_node_hook_is_not_implemented(self):
        with self.assertRaises(NotImplementedError):
            _BaseNode_state_local_conf_dir_abs_path_inited._eval_env_dir_abs_path(None, _ref_root, "dst/env", os.path.join(_ref_root, "lconf"))

    # noinspection PyMethodMayBeStatic
    def test_compose_selected_env_dir_abs_path_is_normalized(self):
        self.assertEqual(
            _BaseNode_state_local_conf_dir_abs_path_inited._compose_selected_env_dir_abs_path(_ref_root, "dst/./env/"),
            os.path.join(_ref_root, "dst", "env"),
        )
        self.assertEqual(
            _BaseNode_state_local_conf_dir_abs_path_inited._compose_selected_env_dir_abs_path(_ref_root, "conf/../dst/env"),
            os.path.join(_ref_root, "dst", "env"),
        )
