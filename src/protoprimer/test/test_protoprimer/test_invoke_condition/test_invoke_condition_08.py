"""
Scenario: `InvokeCondition.py_without_venv_module`

FT_64_09_03_66.invoke_condition.md
"""

from local_test.invoke_condition_helper import (
    ContainerSession,
    InvokeCondition,
    image_debian,
)


def test_python_without_venv_module_fails_with_hint(tmp_path):
    assert InvokeCondition.py_without_venv_module.test_file_basename == "test_invoke_condition_08.py"

    with ContainerSession(image_debian, tmp_path) as container:
        # Debian ships `venv`/`ensurepip` in a separate package (`python3-venv`) - it is not installed:
        setup_result = container.run("apt-get update && apt-get install -y --no-install-recommends python3")
        assert setup_result.exit_code == 0, str(setup_result)

        result = container.run("./prime --env dst/test_python_max_linux")

    assert result.exit_code != 0, str(result)
    assert "cannot import `venv` and `ensurepip` modules" in result.stderr, str(result)
    assert "python3-venv" in result.stderr, str(result)
