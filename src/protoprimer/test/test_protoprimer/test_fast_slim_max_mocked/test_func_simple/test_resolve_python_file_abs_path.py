import os
import sys
from unittest.mock import patch

from local_test.case_condition import (
    requires_posix,
    requires_windows,
)
from local_test.name_assertion import assert_test_module_name_embeds_str
from protoprimer import primer_kernel
from protoprimer.primer_kernel import (
    _ConfConstGeneral,
    _resolve_python_file_abs_path,
    _write_text_file,
)


def test_relationship():
    assert_test_module_name_embeds_str(
        _resolve_python_file_abs_path.__name__,
    )


@patch(f"{primer_kernel.__name__}.os.path.realpath", side_effect=lambda x: x)
@patch(f"{primer_kernel.__name__}.subprocess.check_output")
def test_reported_executable_is_selected(
    mock_check_output,
    mock_realpath,
):
    # given: an alias which starts another file
    mock_check_output.return_value = "False\n/real/python\n"

    # then:
    assert _resolve_python_file_abs_path("/alias/python") == "/real/python"


@patch(f"{primer_kernel.__name__}.os.path.realpath", side_effect=lambda x: x)
@patch(f"{primer_kernel.__name__}.subprocess.check_output", return_value="False\n\n")
def test_path_is_kept_when_nothing_is_reported(
    mock_check_output,
    mock_realpath,
):
    assert _resolve_python_file_abs_path("/some/python") == "/some/python"


@patch(f"{primer_kernel.__name__}.os.path.realpath", side_effect=lambda x: "/base/python")
@patch(f"{primer_kernel.__name__}.subprocess.check_output", return_value="True\n/venv/bin/python\n")
def test_venv_python_is_not_resolved_to_its_base(
    mock_check_output,
    mock_realpath,
):
    # then: the `venv` stays visible to the validation of the selected `python`
    assert _resolve_python_file_abs_path("/venv/bin/python") == "/venv/bin/python"


@requires_posix
def test_shim_script_is_resolved_to_the_interpreter(tmp_path):
    # given:
    shim_path = tmp_path / "python"
    _write_text_file(str(shim_path), f'#!/bin/sh{_ConfConstGeneral.text_eol}exec "{sys.executable}" "$@"{_ConfConstGeneral.text_eol}')
    shim_path.chmod(0o755)

    # then:
    assert os.path.samefile(_resolve_python_file_abs_path(str(shim_path)), sys.executable)


@requires_windows
def test_batch_wrapper_is_resolved_to_the_interpreter(tmp_path):
    # given: like an alias, it is a file which starts the interpreter
    wrapper_path = tmp_path / "python.bat"
    _write_text_file(str(wrapper_path), f'@"{sys.executable}" %*{_ConfConstGeneral.text_eol}')

    # then:
    assert os.path.samefile(_resolve_python_file_abs_path(str(wrapper_path)), sys.executable)
