from local_test.name_assertion import assert_test_module_name_embeds_str
from protoprimer.primer_kernel import (
    _ConfConstGeneral,
    _read_text_file,
    _write_local_env_pointer,
)


def test_relationship():
    assert_test_module_name_embeds_str(
        _write_local_env_pointer.__name__,
    )


def test_writes_single_line_with_trailing_eol(tmp_path):
    pointer_path = tmp_path / "lconf"

    _write_local_env_pointer(str(pointer_path), "dst/env")

    assert _read_text_file(str(pointer_path)) == f"dst/env{_ConfConstGeneral.text_eol}"


def test_overwrites_previous_content(tmp_path):
    pointer_path = tmp_path / "lconf"
    _write_local_env_pointer(str(pointer_path), "dst/old_env")

    _write_local_env_pointer(str(pointer_path), "dst/env")

    assert _read_text_file(str(pointer_path)) == f"dst/env{_ConfConstGeneral.text_eol}"
