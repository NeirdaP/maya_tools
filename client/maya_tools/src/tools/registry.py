# Standard Libraries
import logging
import os
from pathlib import Path
from typing import Type

# Maya
from maya import cmds

# Maya Tools
from maya_tools.src.tools.abstract.message_tool import MessageTool
from maya_tools.src.tools.abstract.pipe_directories import (
    retrieve_project_tools_directory_from_pipe)
from maya_tools.src.tools.abstract.run_user_mel_tool import RunUserMELTool
from maya_tools.src.tools.abstract.run_user_python_tool import (
    RunUserPythonTool)
from maya_tools.src.tools.abstract.tool import Tool
from maya_tools.src.tools.abstract.toolbox import Toolbox
from maya_tools.src.tools.exceptions import NoPipeProjectToolsDirectory
from maya_tools.src.tools.utils import get_project_tab_name
from smks_core.src.smks_utils.files import prepare_directory


class ToolboxRegistry:
    def __init__(self, tool_settings: list[tuple[str, list[Type[Tool]]]]):
        self._tools = {}
        self._logger = logging.getLogger('maya_tools')

        self.add_toolboxes(tool_settings)
        self.add_project_toolbox()

    @property
    def tools(self) -> dict[str, list[Tool]]:
        return self._tools

    @property
    def logger(self) -> logging.Logger:
        return self._logger

    # region Public Method
    def add_toolboxes(self, settings: list[tuple[str, list[Type[Tool]]]]):
        for tab_title, tool_classes in settings:
            self._add_toolbox_from_tool_classes(tab_title, tool_classes)

    def add_project_toolbox(self):
        project_path = cmds.workspace(q=True, rd=True)
        print(f'{project_path=}')

        name = get_project_tab_name()

        # toolbox = registry.get_toolbox(name)

        try:
            project_path = retrieve_project_tools_directory_from_pipe()
            prepare_directory(project_path)
        except NoPipeProjectToolsDirectory as e:
            print(str(e))
            return None

        exceptions = ('_', '.')
        project_tools = []
        if project_path.is_dir():
            for root, dirs, files in os.walk(project_path):
                root = Path(root)
                root_base = root.relative_to(project_path)

                if root_base.parts and root_base.parts[0].startswith(
                        exceptions):
                    continue

                for element in files:
                    if element.startswith(exceptions):
                        continue

                    file_path = root / element
                    if element.endswith('.mel'):
                        project_tools.append(RunUserMELTool(file_path))
                    elif element.endswith('.py'):
                        project_tools.append(RunUserPythonTool(file_path))

        message_tool = MessageTool()
        message_tool.message = (f"""<h3>Project Scripts</h3>
            <p>You can add scripts specific to the project into 
            <bold>{project_path}</bold> and use them here.</p>
            <p>You can define a custom icon for each script by adding an 
            image file with the same name than the script</p>""")
        message_tool.tool_title = "Help"
        message_tool.tool_icon = "help"

        project_tools.append(message_tool)
        self.tools[name] = project_tools

    def get_toolbox(self, name: str):
        return self.tools.get(name) or self._create_toolbox(name)

    def clear(self):  # useful for testing
        self.tools.clear()
    # endregion

    # region Private Methods
    def _create_toolbox(self, name: str):
        toolbox = Toolbox(name)
        self.tools[name] = toolbox
        return toolbox

    def _add_toolbox_from_tool_classes(self, name,
                                       tool_classes: list[Type[Tool]]):
        self.tools[name] = [tool() for tool in tool_classes]  # instantiate
    # endregion
