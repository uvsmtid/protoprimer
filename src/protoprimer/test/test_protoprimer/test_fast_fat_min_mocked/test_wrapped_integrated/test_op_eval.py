import pathlib

from pyfakefs.fake_filesystem import FakeFilesystem

from local_test.fat_mocked_helper import fat_mock_wrapper
from local_test.name_assertion import (
    assert_test_module_name_embeds_another_module_name,
)
from test_protoprimer.test_slow_integrated.test_contract_compatibility import (
    test_op_eval,
)


def test_relationship():
    assert_test_module_name_embeds_another_module_name(test_op_eval.__name__)


def test_min_leaps_shape(fs: FakeFilesystem):
    mock_test_dir = fs.create_dir("/mock_test_dir")

    with fat_mock_wrapper(fs):
        test_op_eval.test_op_eval_with_min_leaps_shape(pathlib.Path(mock_test_dir.path))


def test_max_leaps_shape(fs: FakeFilesystem):
    mock_test_dir = fs.create_dir("/mock_test_dir")

    with fat_mock_wrapper(fs):
        test_op_eval.test_op_eval_with_max_leaps_shape(pathlib.Path(mock_test_dir.path))


def test_env_overrides_persisted_env_without_changing_it(fs: FakeFilesystem):
    mock_test_dir = fs.create_dir("/mock_test_dir")

    with fat_mock_wrapper(fs):
        test_op_eval.test_op_eval_env_overrides_persisted_env_without_changing_it(pathlib.Path(mock_test_dir.path))


def test_does_not_create_env_pointer(fs: FakeFilesystem):
    mock_test_dir = fs.create_dir("/mock_test_dir")

    with fat_mock_wrapper(fs):
        test_op_eval.test_op_eval_does_not_create_env_pointer(pathlib.Path(mock_test_dir.path))


def test_with_env_selector_overrides_persisted_env_without_changing_it(fs: FakeFilesystem):
    mock_test_dir = fs.create_dir("/mock_test_dir")

    with fat_mock_wrapper(fs):
        test_op_eval.test_op_eval_with_env_selector_overrides_persisted_env_without_changing_it(pathlib.Path(mock_test_dir.path))


def test_with_env_selector_does_not_create_env_pointer(fs: FakeFilesystem):
    mock_test_dir = fs.create_dir("/mock_test_dir")

    with fat_mock_wrapper(fs):
        test_op_eval.test_op_eval_with_env_selector_does_not_create_env_pointer(pathlib.Path(mock_test_dir.path))
