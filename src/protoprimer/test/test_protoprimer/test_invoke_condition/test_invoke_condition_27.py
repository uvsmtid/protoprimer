"""
Scenario: `InvokeCondition.input_var_invalid_value`

FT_64_09_03_66.invoke_condition.md
"""

from protoprimer.primer_kernel import (
    EnvVar,
)
from local_test.invoke_condition_helper import (
    ContainerSession,
    InvokeCondition,
    image_python_3_15,
)


def test_invalid_venv_driver_value_fails_with_message(tmp_path):
    assert InvokeCondition.input_var_invalid_value.test_file_basename == "test_invoke_condition_27.py"

    with ContainerSession(image_python_3_15, tmp_path) as container:
        result = container.run("./prime --env dst/test_python_max_linux", env={EnvVar.var_PROTOPRIMER_VENV_DRIVER.value: "garbage"})

    assert result.exit_code != 0, str(result)
    assert f"`{EnvVar.var_PROTOPRIMER_VENV_DRIVER.value}` value [garbage] is not supported" in result.stderr, str(result)
    assert "venv_pip" in result.stderr, str(result)
    assert "KeyError" not in result.stderr, str(result)


def test_invalid_trace_execution_value_warns(tmp_path):
    with ContainerSession(image_python_3_15, tmp_path) as container:
        result = container.run("./prime --env dst/test_python_max_linux", env={EnvVar.var_PROTOPRIMER_TRACE_EXECUTION.value: "garbage"})

    assert result.exit_code == 0, str(result)
    assert f"`{EnvVar.var_PROTOPRIMER_TRACE_EXECUTION.value}` value [garbage] is ignored" in result.stderr, str(result)


def test_missing_conf_basename_warns(tmp_path):
    with ContainerSession(image_python_3_15, tmp_path) as container:
        result = container.run("./prime --env dst/test_python_max_linux", env={EnvVar.var_PROTOPRIMER_CONF_BASENAME.value: "missing.json"})

    assert result.exit_code == 0, str(result)
    assert f"`{EnvVar.var_PROTOPRIMER_CONF_BASENAME.value}` value [missing.json] is not found" in result.stderr, str(result)
