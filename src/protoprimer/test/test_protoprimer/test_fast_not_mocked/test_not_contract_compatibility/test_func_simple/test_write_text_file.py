import json
import pathlib

from local_test.name_assertion import assert_test_module_name_embeds_str
from protoprimer.primer_kernel import (
    _ConfConstGeneral,
    _write_json_file,
    _write_text_file,
)


def test_relationship():
    assert_test_module_name_embeds_str(
        _write_text_file.__name__,
    )


def test_write_text_file_keeps_lf(tmp_path: pathlib.Path):

    # given:

    file_path = tmp_path / "text.txt"

    # when:

    _write_text_file(str(file_path), "a\nb\n")

    # then:

    assert file_path.read_bytes() == b"a\nb\n"


def test_write_json_file_keeps_lf(tmp_path: pathlib.Path):

    # given:

    file_path = tmp_path / "data.json"

    # when:

    _write_json_file(str(file_path), {"a": [1]})

    # then:

    assert b"\r" not in file_path.read_bytes()
    assert json.loads(file_path.read_text(encoding=_ConfConstGeneral.encoding_text)) == {"a": [1]}
