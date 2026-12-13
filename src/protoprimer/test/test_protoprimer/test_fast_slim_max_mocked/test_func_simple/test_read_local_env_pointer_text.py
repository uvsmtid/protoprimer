import os

import pytest

from local_test.case_condition import requires_posix
from local_test.name_assertion import assert_test_module_name_embeds_str
from protoprimer.primer_kernel import (
    _ConfConstGeneral,
    _read_local_env_pointer_text,
    _write_text_file,
)


def test_relationship():
    assert_test_module_name_embeds_str(
        _read_local_env_pointer_text.__name__,
    )


def test_returns_stripped_content(tmp_path):
    pointer_path = tmp_path / "lconf"
    _write_text_file(str(pointer_path), f"dst/env{_ConfConstGeneral.text_eol}")

    assert _read_local_env_pointer_text(str(pointer_path)) == "dst/env"


def test_failure_when_entry_is_dir(tmp_path):
    pointer_path = tmp_path / "lconf"
    pointer_path.mkdir()

    with pytest.raises(AssertionError) as exc_info:
        _read_local_env_pointer_text(str(pointer_path))

    assert "is not a file" in str(exc_info.value)


@requires_posix
def test_failure_when_entry_is_symlink(tmp_path):
    env_dir_path = tmp_path / "env"
    env_dir_path.mkdir()
    pointer_path = tmp_path / "lconf"
    os.symlink(env_dir_path, pointer_path)

    with pytest.raises(AssertionError) as exc_info:
        _read_local_env_pointer_text(str(pointer_path))

    assert "is not a file" in str(exc_info.value)


def test_failure_when_content_is_not_text(tmp_path):
    pointer_path = tmp_path / "lconf"
    pointer_path.write_bytes(b"\xff\xfe\xfa")

    with pytest.raises(AssertionError) as exc_info:
        _read_local_env_pointer_text(str(pointer_path))

    assert "Cannot read the file" in str(exc_info.value)
