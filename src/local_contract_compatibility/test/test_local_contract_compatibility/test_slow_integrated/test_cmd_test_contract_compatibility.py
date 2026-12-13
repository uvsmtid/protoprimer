from local_repo.sub_proc_util import (
    get_command_code,
)
from local_test.name_assertion import assert_test_module_name_embeds_str
from local_test.repo_tree import change_to_known_repo_path
from local_test.case_condition import requires_posix

# FT_06_21_47_71.windows_support.md:
# The repo scripts are run directly (there is no shebang on Windows).
pytestmark = requires_posix

file_name = "test_contract_compatibility"


# noinspection PyPep8Naming
def test_relationship():
    assert_test_module_name_embeds_str(file_name)


def test_cmd_run():

    with change_to_known_repo_path("."):
        get_command_code(f"./cmd/{file_name} -h")
