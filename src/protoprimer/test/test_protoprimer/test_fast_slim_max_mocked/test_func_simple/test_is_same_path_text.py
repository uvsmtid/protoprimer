from unittest.mock import patch

from local_test.name_assertion import assert_test_module_name_embeds_str
from protoprimer import primer_kernel
from protoprimer.primer_kernel import _is_same_path_text


def test_relationship():
    assert_test_module_name_embeds_str(
        _is_same_path_text.__name__,
    )


def test_same_text_is_same_path():
    assert _is_same_path_text("dir/python", "dir/python")


def test_different_text_is_different_path():
    assert not _is_same_path_text("dir/python", "dir/other")


def test_platform_path_normalization_is_applied():
    # given: a case-insensitive platform
    with patch(f"{primer_kernel.__name__}.os.path.normcase", side_effect=str.lower):

        # then:
        assert _is_same_path_text("Dir/Python.exe", "dir/python.exe")
