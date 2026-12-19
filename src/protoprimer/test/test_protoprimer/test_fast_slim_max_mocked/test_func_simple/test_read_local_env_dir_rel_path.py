import os

import pytest

from local_test.name_assertion import assert_test_module_name_embeds_str
from protoprimer.primer_kernel import (
    _read_local_env_dir_rel_path,
    _write_local_env_pointer,
    _write_text_file,
)


def test_relationship():
    assert_test_module_name_embeds_str(
        _read_local_env_dir_rel_path.__name__,
    )


def test_returns_normalized_rel_path(tmp_path):
    (tmp_path / "dst" / "env").mkdir(parents=True)
    pointer_path = tmp_path / "lconf"
    _write_local_env_pointer(str(pointer_path), "dst/./env/")

    assert _read_local_env_dir_rel_path(str(tmp_path), str(pointer_path)) == os.path.join("dst", "env")


def test_roundtrip_with_write(tmp_path):
    (tmp_path / "env").mkdir()
    pointer_path = tmp_path / "lconf"
    _write_local_env_pointer(str(pointer_path), "env")

    assert _read_local_env_dir_rel_path(str(tmp_path), str(pointer_path)) == "env"


@pytest.mark.parametrize(
    "content, expected_message",
    [
        ("", "single line"),
        ("a\nb\n", "single line"),
        (os.path.abspath(os.sep + "env") + "\n", "relative to"),
        ("missing_dir\n", "not a dir"),
    ],
)
def test_failure_when_content_is_invalid(tmp_path, content, expected_message):
    pointer_path = tmp_path / "lconf"
    _write_text_file(str(pointer_path), content)

    with pytest.raises(AssertionError) as exc_info:
        _read_local_env_dir_rel_path(str(tmp_path), str(pointer_path))

    assert expected_message in str(exc_info.value)


def test_failure_when_pointer_is_missing(tmp_path):
    with pytest.raises(AssertionError) as exc_info:
        _read_local_env_dir_rel_path(str(tmp_path), str(tmp_path / "lconf"))

    assert "is not a file" in str(exc_info.value)
