# Standard Libraries
import os
from pathlib import Path

# Core - Logging
from smks_core.src.smks_utils.logging import LOGGER

# core - Pipe
from smks_core.src.pipe.ayon.api import (get_ayon_project_directory,
                                         retrieve_ayon_project_name)
from smks_core.src.pipe.exceptions import NoPipeAnimDataDirectoryError
from smks_core.src.pipe.kabaret.api import retrieve_kabaret_task
from smks_core.src.pipe.kabaret.burrow.tasks import identify_asset_from_task
from smks_core.src.pipe.kabaret.constants import (COMMON_RESOURCES,
                                                  LIBRARIES_DIRECTORY,
                                                  ANIMBANK_DIRECTORY)

# Maya Tools - Exceptions
from maya_tools.src.tools.exceptions import NoPipeProjectToolsDirectory


# region Public Functions
def resolve_anim_data_directory_from_pipe():
    try:
        return _retrieve_ayon_project_studio_lib_directory()
    except Exception as e:
        LOGGER.warning(str(e))

    try:
        return _retrieve_kabaret_project_studio_lib_directory()
    except Exception as e:
        LOGGER.warning(str(e))

    raise NoPipeAnimDataDirectoryError('Unable to resolve any '
                                       'anim_data_directory from pipe.')

def retrieve_project_tools_directory_from_pipe() -> Path:
    try:
        return _retrieve_ayon_project_supa_tools_directory()
    except Exception as e:
        # LOGGER.warning(f'Unable to retrieve project path from Ayon: {e}')
        print(f'[!] Unable to retrieve project path from Ayon: {e}')

    try:
        return _retrieve_kabaret_project_tools_directory()
    except Exception as e:
        # LOGGER.warning(f'Unable to retrieve project path from Kabaret: {e}')
        print(f'[!] Unable to retrieve project path from Kabaret: {e}')

    raise NoPipeProjectToolsDirectory('Unable to retrieve any project '
                                      'concrete directory from the pipe.')
# endregion


# region Private Functions
def _retrieve_ayon_project_studio_lib_directory():
    # project_directory = get_ayon_project_directory()
    # return Path(project_directory, LIBRARIES_DIRECTORY, ANIMBANK_DIRECTORY)
    from ayon_core.settings import get_project_settings
    project_directory = get_ayon_project_directory()
    LOGGER.info(f'project_directory: {project_directory}')
    project_name = retrieve_ayon_project_name()
    project_settings = get_project_settings(project_name)
    project_supa_tools_directory = (
        project_settings["maya_tools"]["project_studio_lib_directory"])
    LOGGER.info(f'project_supa_tools_directory: '
                f'{project_supa_tools_directory}')

    # Strip leading slashes so it's relative
    return Path(project_directory, project_supa_tools_directory.lstrip("/\\"))


def _retrieve_ayon_project_supa_tools_directory() -> Path:
    from ayon_core.settings import get_project_settings
    project_directory = get_ayon_project_directory()
    LOGGER.info(f'project_directory: {project_directory}')
    project_name = retrieve_ayon_project_name()
    project_settings = get_project_settings(project_name)
    project_supa_tools_directory = (
        project_settings["maya_tools"]["project_supa_tools_directory"])
    LOGGER.info(f'project_supa_tools_directory: '
                f'{project_supa_tools_directory}')

    # Strip leading slashes so it's relative
    return Path(project_directory, project_supa_tools_directory.lstrip("/\\"))


def _retrieve_kabaret_project_studio_lib_directory():
    kabaret_task = retrieve_kabaret_task()
    asset = identify_asset_from_task(kabaret_task)
    return Path(asset.path(),
                COMMON_RESOURCES, LIBRARIES_DIRECTORY, ANIMBANK_DIRECTORY)

def _retrieve_kabaret_project_tools_directory():
    project_path = os.getenv("SMKS_PROJECT_TOOLS_PATH")
    if project_path:
        return Path(project_path, '../../../../../..', '_SCRIPT', '_MAYA')
    raise NoPipeProjectToolsDirectory(f"Expected project_path from "
                                      f"os.getenv('SMKS_PROJECT_TOOLS_PATH'), "
                                      f"got: {project_path=}.")
# endregion
