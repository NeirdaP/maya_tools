# Standard Libraries
from __future__ import print_function
import os
from pathlib import Path

# Maya
import maya.cmds as cmds

# Core - Logging
from smks_core.src.files.utils import prepare_directory
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pipe.api import retrieve_project_name_from_pipe
from smks_core.src.pipe.ayon.api import (get_ayon_project_directory,
                                         retrieve_ayon_project_name)
from smks_core.src.pipe.exceptions import (NoPipeAnimDataDirectoryError,
                                           NoPipeProjectNameError)

# Core - Pipe

# MayaTools
from maya_tools.src import tools
from maya_tools.src.services._exceptions import NoPipeProjectToolsDirectory
from maya_tools.src.tools import RunUserMELTool, RunUserPythonTool, _tools
from maya_tools.src.services.constants import existing_tools
from smks_core.src.pipe.kabaret.api import retrieve_kabaret_task
from smks_core.src.pipe.kabaret.burrow.tasks import identify_asset_from_task
from smks_core.src.pipe.kabaret.constants import (COMMON_RESOURCES,
                                                  LIBRARIES_DIRECTORY,
                                                  ANIMBANK_DIRECTORY)


def _retrieve_project_tools_directory_from_pipe() -> Path:
    try:
        return retrieve_ayon_project_supa_tools_directory()
    except Exception as e:
        LOGGER.warning(f'Unable to retrieve project path from Ayon: {e}')

    try:
        return retrieve_kabaret_project_tools_directory()
    except Exception as e:
        LOGGER.warning(f'Unable to retrieve project path from Kabaret: {e}')

    raise NoPipeProjectToolsDirectory('Unable to retrieve any project tools '
                                      'directory from the pipe.')


def get_project_tab_name(project_path):
    name = os.path.basename(os.path.realpath(
        os.path.join(project_path, '../../../../..', '..')))
    LOGGER.info(f'{name=}')

    try:
        return retrieve_project_name_from_pipe()
    except NoPipeProjectNameError as e:
        print(f'Warning: {e} Returning default value: "Project"')
        if not name.strip():
            return "Project"


def get_project_toolbox():
    project_path = cmds.workspace(q=True, rd=True)
    LOGGER.info(f'{project_path=}')

    name = get_project_tab_name(project_path)

    toolbox = tools.get_toolbox(name)
    toolbox.clear()

    try:
        project_path = _retrieve_project_tools_directory_from_pipe()
        prepare_directory(project_path)
    except NoPipeProjectToolsDirectory as e:
        print(str(e))
        return None

    exceptions = ('_', '.')
    if project_path.is_dir():
        for root, dirs, files in os.walk(project_path):
            root = Path(root)
            root_base = root.relative_to(project_path)

            if root_base.parts and root_base.parts[0].startswith(exceptions):
                continue

            for element in files:
                if element.startswith(exceptions):
                    continue

                file_path = root / element
                if element.endswith('.mel'):
                    RunUserMELTool(toolbox, str(file_path))
                elif element.endswith('.py'):
                    RunUserPythonTool(toolbox, str(file_path))

    message_tool = tools.MessageTool(toolbox)
    message_tool.message = (
        f"""<h3>Project Scripts</h3>
        <p>You can add scripts specific to the project into 
        <bold>{project_path}</bold> and use them here.</p>
        <p>You can define a custom icon for each script by adding an 
        image file with the same name than the script</p>""")
    message_tool.tool_title = "Help"
    message_tool.tool_icon = "help"
    return toolbox


def retrieve_ayon_project_supa_tools_directory() -> Path:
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


def retrieve_kabaret_project_tools_directory():
    project_path = os.getenv("SMKS_PROJECT_TOOLS_PATH")
    if project_path:
        return Path(project_path, '../../../../..', '_SCRIPT', '_MAYA')
    print(f'Unexpected project_path: {project_path}')
    raise NoPipeProjectToolsDirectory('Unable to retrieve any project tools '
                                      'directory from Kabaret')



def _retrieve_kabaret_project_studio_lib_directory():
    kabaret_task = retrieve_kabaret_task()
    asset = identify_asset_from_task(kabaret_task)
    return Path(asset.path(),
                COMMON_RESOURCES, LIBRARIES_DIRECTORY, ANIMBANK_DIRECTORY)


def index_of_toolbox(toolbox_name):
    try:
        return existing_tools.index(toolbox_name.lower())
    except (ValueError, AttributeError) as e:
        LOGGER.warning(str(e))
        return len(existing_tools)


def get_tools():
    """Return a sorted list composed of (name, tools.values) tuples."""
    toolbox_dict = {}
    for toolbox in list(_tools.values()):
        toolbox_dict[toolbox.name] = list(toolbox.tools.values())
    return [(key, value) for key, value in toolbox_dict.items()]
