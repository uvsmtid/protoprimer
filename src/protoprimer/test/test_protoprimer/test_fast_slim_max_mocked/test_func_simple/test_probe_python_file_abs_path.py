from unittest.mock import patch

from local_test.name_assertion import assert_test_module_name_embeds_str
from protoprimer import primer_kernel
from protoprimer.primer_kernel import _probe_python_file_abs_path

required_version = (3, 15, 2)


def test_relationship():
    assert_test_module_name_embeds_str(
        _probe_python_file_abs_path.__name__,
    )


@patch(f"{primer_kernel.__name__}._resolve_python_file_abs_path", side_effect=lambda x: f"resolved:{x}")
@patch(f"{primer_kernel.__name__}._search_python_file_abs_path_by_basename")
@patch(f"{primer_kernel.__name__}._select_python_file_abs_path")
def test_selector_result_is_resolved(
    mock_select,
    mock_search,
    mock_resolve,
):
    mock_select.return_value = "/shim/python"

    assert _probe_python_file_abs_path("/selector.py", required_version) == "resolved:/shim/python"

    mock_select.assert_called_once_with(required_version, "/selector.py")
    mock_search.assert_not_called()


@patch(f"{primer_kernel.__name__}._resolve_python_file_abs_path", side_effect=lambda x: f"resolved:{x}")
@patch(f"{primer_kernel.__name__}._search_python_file_abs_path_by_basename")
@patch(f"{primer_kernel.__name__}._select_python_file_abs_path")
def test_search_result_is_resolved_when_selector_returns_none(
    mock_select,
    mock_search,
    mock_resolve,
):
    mock_select.return_value = None
    mock_search.return_value = "/found/python"

    assert _probe_python_file_abs_path("/selector.py", required_version) == "resolved:/found/python"

    mock_search.assert_called_once_with(required_version)


@patch(f"{primer_kernel.__name__}._resolve_python_file_abs_path", side_effect=lambda x: f"resolved:{x}")
@patch(f"{primer_kernel.__name__}._search_python_file_abs_path_by_basename")
@patch(f"{primer_kernel.__name__}._select_python_file_abs_path")
def test_selector_is_skipped_when_there_is_none(
    mock_select,
    mock_search,
    mock_resolve,
):
    mock_search.return_value = "/found/python"

    assert _probe_python_file_abs_path(None, required_version) == "resolved:/found/python"

    mock_select.assert_not_called()


@patch(f"{primer_kernel.__name__}._resolve_python_file_abs_path")
@patch(f"{primer_kernel.__name__}._search_python_file_abs_path_by_basename", return_value=None)
@patch(f"{primer_kernel.__name__}._select_python_file_abs_path", return_value=None)
def test_none_is_returned_without_resolving_when_no_python_is_found(
    mock_select,
    mock_search,
    mock_resolve,
):
    assert _probe_python_file_abs_path("/selector.py", required_version) is None

    mock_resolve.assert_not_called()
