# Standard Libraries
import os
import sys
from pathlib import Path

from maya import cmds as cmds

from maya_tools.src.tools import ToolboxRegistry
from maya_tools.src.tools.abstract.message_tool import MessageTool
from maya_tools.src.tools.abstract.run_user_mel_tool import RunUserMELTool
from maya_tools.src.tools.abstract.run_user_python_tool import (
    RunUserPythonTool)
from maya_tools.src.tools.abstract.pipe_directories import (
    retrieve_project_tools_directory_from_pipe)
from smks_core.src.files.utils import prepare_directory

# Core - Linguistics
from smks_core.src.linguistics.english.tools import print_list

# Core - Logging
from smks_core.src.logging.singletons import LOGGER

# Core - Pipe
from smks_core.src.pipe.api import retrieve_project_name_from_pipe
from smks_core.src.pipe.exceptions import (NoPipeProjectNameError)

# MayaTools
from maya_tools.src.tools.exceptions import NoPipeProjectToolsDirectory
from maya_tools.src.tools.constants import ROOT_PACKAGES


# region Public Function
def remove_modules_from_packages(root_packages=ROOT_PACKAGES,
                                 module_exceptions=()):
    """
    Removes modules and classes from sys.modules based on the given root package
    names.
    """
    print('removing _modules_from_packages...')
    # Collect all module names to remove
    modules_to_remove = []
    for package_name in root_packages:
        # Iterate over all modules in sys.modules
        for module_name in list(sys.modules.keys()):
            # Check if the module starts with the root package name
            if module_name.startswith(package_name + '.') \
                    and module_name not in module_exceptions:
                modules_to_remove.append(module_name)

    print_list(modules_to_remove, 'modules_to_remove')
    # Remove modules from sys.modules
    for module_name in modules_to_remove:
        # print(f'Removing module {module_name}...')
        del sys.modules[module_name]

def get_project_toolbox(registry: ToolboxRegistry):
    project_path = cmds.workspace(q=True, rd=True)
    LOGGER.info(f'{project_path=}')

    name = get_project_tab_name()

    toolbox = registry.get_toolbox(name)
    toolbox.clear()

    try:
        project_path = retrieve_project_tools_directory_from_pipe()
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
                    RunUserMELTool(toolbox, file_path)
                elif element.endswith('.py'):
                    RunUserPythonTool(toolbox, file_path)

    message_tool = MessageTool(toolbox)
    message_tool.message = (
        f"""<h3>Project Scripts</h3>
        <p>You can add scripts specific to the project into 
        <bold>{project_path}</bold> and use them here.</p>
        <p>You can define a custom icon for each script by adding an 
        image file with the same name than the script</p>""")
    message_tool.tool_title = "Help"
    message_tool.tool_icon = "help"
    return toolbox


def add_third_party_to_sys_path(third_party_dir_name: str):
    import os
    import sys
    from maya_tools.src.constants import THIRD_PARTIES_DIR
    third_party_path = os.path.join(THIRD_PARTIES_DIR, third_party_dir_name)
    print(f'third_party_path: {third_party_path}')
    if third_party_path not in sys.path:
        sys.path.append(third_party_path)

def get_project_tab_name():
    try:
        return retrieve_project_name_from_pipe()
    except NoPipeProjectNameError as e:
        print(f'Warning: {e} Returning default value: "Project"')
        return "Project"
# endregion
