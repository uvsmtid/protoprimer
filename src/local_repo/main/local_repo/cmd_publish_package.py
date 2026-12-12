# !/usr/bin/env python3
# Publish artifacts to an artifact repository (pypi.org by default).
# It is expected to be run under activated `venv`.
# It must be run from the repo root:
# ./cmd/publish_package -h
# A single "atomic" step to make a release:
# - ensure no local modifications
# - ensure the commit is published
# - create tag
# - publish package

from __future__ import annotations

import argparse
import enum
import logging
import os
import re
import shutil
import sys
import venv
from typing import (
    Optional,
)

from local_repo.sub_proc_util import (
    get_command_code,
    get_command_output,
)
from metaprimer.script_lib import (
    configure_script,
)
from protoprimer.primer_kernel import (
    _ConfConstGeneral,
    _EnvState,
    _read_json_file,
)

logger: logging.Logger = logging.getLogger()


def custom_main():

    derived_data = configure_script(script_basename=os.path.basename(sys.argv[0]))

    ref_root_abs_path: str = derived_data[_EnvState.state_ref_root_dir_abs_path_inited.name]

    env_conf_dir: str = derived_data[_EnvState.state_local_conf_dir_abs_path_inited.name]
    script_conf_path = os.path.join(env_conf_dir, "publish_package.json")
    script_conf = _read_json_file(script_conf_path) if os.path.exists(script_conf_path) else {}

    parsed_args = init_arg_parser(default_repository_url=script_conf.get("repository_url")).parse_args()

    _publish_package(
        ref_root_abs_path=ref_root_abs_path,
        package_name=parsed_args.package_name,
        repository_url=parsed_args.repository_url,
        no_tag=parsed_args.no_tag or parsed_args.dry_run,
        allow_dirty=parsed_args.allow_dirty,
        dry_run=parsed_args.dry_run,
    )


class DistribPackage(enum.Enum):

    package_metaprimer = "metaprimer"
    package_protoprimer = "protoprimer"
    package_dummy_private = "dummy_private"


package_name_to_dir: dict[str, str] = {
    DistribPackage.package_metaprimer.value: "metaprimer",
    DistribPackage.package_protoprimer.value: "protoprimer",
    DistribPackage.package_dummy_private.value: "dummy_private",
}

# Various version formats (including those with PEP 440 local identifier):
# 1.2.3.dev4
# 1.2.3.dev4+org
re_dev_version = r"^\d+\.\d+\.\d+\.dev\d+(\+\w+)?$"
# 1.2.3+org
re_local_version = r"^\d+\.\d+\.\d+\+\w+$"
# 1.2.3
re_release_version = r"^\d+\.\d+\.\d+$"


def init_arg_parser(default_repository_url: Optional[str] = None):

    arg_parser = argparse.ArgumentParser(
        description="Publish given package to pypi.org",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    arg_parser.add_argument(
        "package_name",
        type=str,
        choices=[distrib_package.value for distrib_package in DistribPackage],
        help=f"Select package name.",
    )
    arg_parser.add_argument(
        "--repository_url",
        type=str,
        default=default_repository_url,
        help="Repository URL for twine upload.",
    )
    arg_parser.add_argument(
        "--no_tag",
        action="store_true",
        default=False,
        help="Do not create or push git tag.",
    )
    arg_parser.add_argument(
        "--allow_dirty",
        action="store_true",
        default=False,
        help="Allow publishing with uncommitted changes.",
    )
    arg_parser.add_argument(
        "--dry_run",
        action="store_true",
        default=False,
        help="Build package but skip upload and tagging (implies --no_tag).",
    )
    return arg_parser


# FT_60_28_38_74.compatibility_maintenance.md
git_main_branch = "main"
git_support_branch_prefix = "support-"


def parse_support_branch_names(
    git_main_remote: str,
    remote_branch_list_output: str,
) -> list[str]:
    """
    Extracts `support-*` branch names from the output of `git branch --remotes --list`.
    """

    remote_prefix = f"{git_main_remote}/"
    support_branch_names = []
    for output_line in remote_branch_list_output.splitlines():
        # Skip aliases like `origin/HEAD -> origin/main`:
        branch_ref = output_line.strip().split(" ")[0]
        if not branch_ref.startswith(remote_prefix):
            continue
        branch_name = branch_ref[len(remote_prefix) :]
        if branch_name.startswith(git_support_branch_prefix):
            support_branch_names.append(branch_name)
    return support_branch_names


def get_protected_branch_names(
    git_main_remote: str,
) -> list[str]:
    """
    Protected branches are trunk `main` and `support-*` branches.
    """

    remote_branch_list_output = get_command_output(f'git branch --remotes --list "{git_main_remote}/{git_support_branch_prefix}*"')
    return [git_main_branch] + parse_support_branch_names(git_main_remote, remote_branch_list_output)


def find_protected_branch_containing_head(
    git_main_remote: str,
) -> Optional[str]:
    """
    Returns the first protected branch which contains `HEAD` (or `None`).
    """

    for branch_name in get_protected_branch_names(git_main_remote):
        if (
            get_command_code(
                f"git merge-base --is-ancestor HEAD {git_main_remote}/{branch_name}",
                fail_on_error=False,
            )
            == 0
        ):
            return branch_name
    return None


def get_tag_name(
    package_name: str,
    distrib_version: str,
) -> str:
    return f"{package_name}-v{distrib_version}"


def create_and_push_tag(
    distrib_version: str,
    git_main_remote: str,
    git_tag: str,
    is_dev_version: bool,
    package_name: str,
):
    # Versions have to be prefixed with `v` in tags:
    if get_tag_name(package_name, distrib_version) != git_tag:
        git_tag = get_tag_name(package_name, distrib_version)
        if not is_dev_version:
            # Append `.final` for the non-dev (release) version to make a tag:
            git_tag = f"{git_tag}.final"

        logger.info(f"next git_tag: {git_tag}")

        # Note:
        # *   unsigned unannotated tags appear "Verified" in GitHub
        # *   unsigned annotated does not appear "Verified" in GitHub
        # Create unannotated tag:
        get_command_code(f"git tag {git_tag}")

    else:
        # Matching tag already exists - either already released, or something is wrong.
        # It can be fixed by removing the tag, but the user has to do it consciously.
        raise RuntimeError(f"tag already exists: {git_tag}")

    # Push to remote only if it is a non-dev version:
    if is_dev_version:
        logger.warning(f"tag is not pushed to remote: {git_tag}")
    else:
        logger.info(f"tag is about to be pushed to remote: {git_tag}")
        get_command_code(f'git push "{git_main_remote}" "{git_tag}"')


def _publish_package(
    ref_root_abs_path: str,
    package_name: str,
    repository_url: Optional[str],
    no_tag: bool,
    allow_dirty: bool,
    dry_run: bool,
):
    logger.info(f"ref_root_abs_path: {ref_root_abs_path}")

    # Switch to `@/` to avoid creating temporary dirs somewhere else:
    os.chdir(ref_root_abs_path)

    # Ensure all changes are committed:
    # https://stackoverflow.com/a/3879077/441652
    if not allow_dirty:
        get_command_code("git update-index --refresh")
        if get_command_code("git diff-index --quiet HEAD --", fail_on_error=False) != 0:
            raise RuntimeError("uncommitted changes")

    package_dir_basename = package_name_to_dir[package_name]

    # Get the version of distribution:
    distrib_version = None
    version_file_path = os.path.join(
        ref_root_abs_path,
        f"src/{package_dir_basename}/pyproject.toml",
    )
    with open(version_file_path, "r", encoding=_ConfConstGeneral.encoding_text) as f:
        match = re.search(r"^version\s*=\s*['\"]([^'\"]*)['\"]", f.read(), re.M)
        if match:
            distrib_version = str(match.group(1))

    if not distrib_version:
        raise RuntimeError(f"Could not find version in {version_file_path}")

    logger.info(f"`distrib_version` [{distrib_version}]")

    # Determine if it is a dev version (which relaxes many checks):
    is_dev_version: bool
    if re.match(re_dev_version, distrib_version):
        logger.info(f"dev version pattern: {distrib_version}")
        is_dev_version = True
    elif re.match(re_local_version, distrib_version):
        logger.info(f"local version pattern: {distrib_version}")
        # TODO: Do not relax validation local versions:
        # PEP 440 local version identifier (e.g. +org) is
        # treated as `is_dev_version` to relax the requirement since
        # local versions are typically published from feature branches:
        is_dev_version = True
    elif re.match(re_release_version, distrib_version):
        logger.info(f"release version pattern: {distrib_version}")
        is_dev_version = False
    else:
        raise RuntimeError(f"unrecognized version pattern: {distrib_version}")

    logger.info(f"is_dev_version: {is_dev_version}")

    if allow_dirty and not is_dev_version:
        raise RuntimeError("--allow_dirty is only permitted for dev versions")

    # Fetch from upstream:
    git_main_remote = "origin"
    get_command_code(f"git fetch {git_main_remote}")

    # Check if the current commit is in a protected branch (trunk `main` or one of `support-*`):
    # FT_60_28_38_74.compatibility_maintenance.md
    protected_branch_name = find_protected_branch_containing_head(git_main_remote)
    if protected_branch_name is None:
        if dry_run or package_name == DistribPackage.package_dummy_private.value or is_dev_version:
            logger.warning(f"current HEAD is not in any protected branch of {git_main_remote}")
        else:
            raise RuntimeError(f"current HEAD is not in any protected branch of {git_main_remote}: {get_protected_branch_names(git_main_remote)}")
    else:
        logger.info(f"current HEAD is in {git_main_remote}/{protected_branch_name}")

    if not no_tag:
        git_tag = get_command_output("git describe --tags")
        logger.info(f"curr git_tag: {git_tag}")
        assert isinstance(distrib_version, str)
        create_and_push_tag(
            distrib_version,
            git_main_remote,
            git_tag,
            is_dev_version,
            package_name,
        )

    # Switch to `build_dir`:
    build_dir = os.path.join(
        ref_root_abs_path,
        f"src/{package_dir_basename}",
    )
    os.chdir(build_dir)

    # Clean up previously built packages:
    dist_dir = os.path.join(
        build_dir,
        "dist",
    )
    if os.path.exists(dist_dir):
        shutil.rmtree(dist_dir)

    logger.info(f"Python version: {sys.version}")

    # Create temporary `venv` for the build tools (do not pollute `venv` used for the project):
    build_venv_path = os.path.join(
        build_dir,
        "venv.twine",
    )
    if os.path.exists(build_venv_path):
        shutil.rmtree(build_venv_path)
    venv_builder = venv.EnvBuilder(
        with_pip=True,
        symlinks=True,
    )
    venv_builder.create(build_venv_path)

    build_pip_path = os.path.join(
        build_venv_path,
        "bin",
        "pip",
    )
    get_command_code(f"{build_pip_path} install setuptools")
    get_command_code(f"{build_pip_path} install build")
    get_command_code(f"{build_pip_path} install twine")

    # See: FT_17_41_51_83.private_artifact_repo.md:
    get_command_code(f"{build_pip_path} install keyring")
    get_command_code(f"{build_pip_path} install keyrings.google-artifactregistry-auth")

    # The following are the steps found in the majority of the web resources.
    build_python_path = os.path.join(
        build_venv_path,
        "bin",
        "python",
    )
    get_command_code(f"{build_python_path} -m build --sdist --verbose {build_dir}")

    twine_command_path = os.path.join(
        build_venv_path,
        "bin",
        "twine",
    )
    dist_file = os.path.join(
        dist_dir,
        f"{package_name}-{distrib_version}.tar.gz",
    )
    if dry_run:
        logger.info(f"dry_run: skipping upload of {dist_file}")
    else:
        # This will prompt for login credentials:
        if repository_url:
            # See: FT_17_41_51_83.private_artifact_repo.md:
            get_command_code(f"{twine_command_path} upload --verbose --repository-url {repository_url} {dist_file}")
        else:
            get_command_code(f"{twine_command_path} upload --verbose {dist_file}")

    # Switch back to `ref_root_abs_path`:
    os.chdir(ref_root_abs_path)

    if not dry_run:
        # Change the version to non-release-able to force the user to change it later:
        # Equivalent of: sed --in-place
        with open(version_file_path, "r", encoding=_ConfConstGeneral.encoding_text) as f:
            content = f.read()
        new_content = content.replace(distrib_version, f"TODO_INCREASE_VERSION.{distrib_version}")
        with open(version_file_path, "w", encoding=_ConfConstGeneral.encoding_text, newline=_ConfConstGeneral.text_eol) as f:
            f.write(new_content)
