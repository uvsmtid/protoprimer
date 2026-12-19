"""
Scenario: `InvokeCondition.py_shims_and_wrappers`

FT_64_09_03_66.invoke_condition.md
"""

from local_test.invoke_condition_helper import (
    ContainerSession,
    InvokeCondition,
    boot_max_script,
    image_python_3_15,
)
from protoprimer.primer_kernel import _EnvState

# Like the shims of version managers: a script which starts the real `python`.
_install_shims_script = """
mkdir /shims
for name in python3 python3.15
do
    printf '#!/bin/sh\\nexec /usr/local/bin/python3.15 "$@"\\n' > /shims/$name
    chmod +x /shims/$name
done
"""


def test_python_found_as_wrapper_script_is_booted_with_the_interpreter_it_starts(tmp_path):
    assert InvokeCondition.py_shims_and_wrappers.test_file_basename == "test_invoke_condition_07.py"

    with ContainerSession(image_python_3_15, tmp_path) as container:
        install_result = container.run(_install_shims_script)
        result = container.run(f'PATH="/shims:$PATH" {boot_max_script} -vv')
    assert install_result.exit_code == 0, str(install_result)
    assert result.exit_code == 0, str(result)
    # The wrapper was found first:
    assert "/shims/python3.15" in result.stderr, str(result)
    # But the selected `python` is the interpreter it starts:
    assert f"state [{_EnvState.state_selected_python_file_abs_path_inited.name}] evaluated value [/usr/local/bin/python3.15]" in result.stderr, str(result)
