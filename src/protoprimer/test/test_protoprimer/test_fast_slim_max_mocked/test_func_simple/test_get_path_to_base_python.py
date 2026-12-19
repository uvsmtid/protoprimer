import os
from unittest.mock import patch

from local_test.name_assertion import assert_test_module_name_embeds_str
from protoprimer.primer_kernel import (
    _ConfConstGeneral,
    _get_path_to_base_python,
)


def test_relationship():
    assert_test_module_name_embeds_str(
        _get_path_to_base_python.__name__,
    )


@patch(f"sys.base_prefix", "/mock/base/prefix")
def test_get_path_to_base_python():

    # when:

    actual_path = _get_path_to_base_python()

    # then:

    expected_path = os.path.join(
        "/mock/base/prefix",
        _ConfConstGeneral.file_rel_path_base_python_bin,
        _ConfConstGeneral.name_python_executable,
    )
    assert actual_path == expected_path


def test_current_executable_basename_is_preferred_when_it_exists(tmp_path):
    # given: there is no plain `python` (e.g. `homebrew`), only a versioned one:
    base_python_dir = tmp_path / _ConfConstGeneral.file_rel_path_base_python_bin
    base_python_dir.mkdir(parents=True, exist_ok=True)
    versioned_python_path = base_python_dir / "python3.15"
    versioned_python_path.write_text("", encoding="utf-8")

    # when:
    with patch("sys.base_prefix", str(tmp_path)), patch("sys.executable", str(tmp_path / "venv" / "python3.15")):
        actual_path = _get_path_to_base_python()

    # then:
    assert actual_path == str(versioned_python_path)
