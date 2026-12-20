"""
Scenario: `InvokeCondition.py_not_in_path`

FT_64_09_03_66.invoke_condition.md
"""

from local_test.invoke_condition_helper import (
    ContainerSession,
    InvokeCondition,
    image_python_3_15,
)


def test_no_python_in_path_fails_with_message(tmp_path):
    assert InvokeCondition.py_not_in_path.test_file_basename == "test_invoke_condition_04.py"

    with ContainerSession(image_python_3_15, tmp_path) as container:
        # No `python*` in `PATH`: neither the selector nor the basename search can find any:
        result = container.run("PATH=/nonexistent /usr/local/bin/python3 ./prime --env dst/test_python_max_linux")

    assert result.exit_code != 0, str(result)
    assert "No `python` found for required version" in result.stderr, str(result)
    assert "TypeError" not in result.stderr, str(result)
