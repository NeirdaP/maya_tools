# Standard Libraries
from typing import Callable, Optional

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Pymonk
from pymonk.src.controllers.view_controllers._view_rig_controller import (
    _PymonkViewRigController)

# Local Imports
from .JOBS.generic import patch_generic, patch_dog001
from .CCXI.patches.beau import patch_beau


PROJECT_PATCH_DICT = {
    'JOBS': {'generic02': patch_generic,
             'dog001': patch_dog001},
    'CCXI': {'beau': patch_beau,}}


def get_asset_patch_function(project: str, asset: str) -> Optional[Callable]:
    LOGGER.debug(f'Looking for asset patch functions ({project=} {asset=})...')
    asset_patch_dict = PROJECT_PATCH_DICT.get(project, {})
    if not asset_patch_dict:
        return None

    asset_patch = asset_patch_dict.get(asset)
    LOGGER.debug(f'\t{asset_patch=}')
    return asset_patch


def resolve_patch_from_view_controller(
        view_controller: _PymonkViewRigController) -> Optional[Callable]:
    asset = view_controller.asset
    project_name = view_controller.get_pipe_project_name_or_prompt_user()
    patch = get_asset_patch_function(project_name, asset.name)
    return patch


def run_asset_patch(project_name: str,
                    asset_name: str) -> Optional[Callable]:
    """
    Args:
        project_name: project name str.
        asset_name: asset name str.

    Returns:
        True if a patch has been run, False otherwise.
    """

    patch = get_asset_patch_function(project_name, asset_name)
    if not patch:
        print(f"No Patch could be found for {project_name=} and"
              f" {asset_name=}.")
        return None

    print(f"Running {patch=}")
    patch()
    print(f"{patch=} for {project_name=} and {asset_name=} has been "
          f"successfully executed.")
    return patch
