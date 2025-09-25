# Standard Libraries
from __future__ import print_function
import os

# Maya
import maya.cmds as cmds

# Core - Pipe
from smks_core.src.pipe.api import retrieve_project_tools_directory_from_pipe

# MayaTools
from maya_tools.src import tools
from maya_tools.src.tools import RunUserMELTool, RunUserPythonTool


def get_project_toolbox():
    project_path = cmds.workspace(q=True, rd=True)

    name = os.path.basename(
        os.path.realpath(os.path.join(project_path, '../../../../..', '..')))
    if not name.strip():
        name = "Project"
    toolbox = tools.get_toolbox(name)
    toolbox.clear()

    project_path = retrieve_project_tools_directory_from_pipe()
    if not project_path:
        print(f'Unexpected project_path: {project_path}')
        print(f'Returning: None.')
        return None  # TODO - FIX
        project_path = os.path.realpath(os.path.join(
            project_path, '../../../../..', '_SCRIPT', '_MAYA'))
    if os.path.isdir(project_path):
        for root, dirs, files in os.walk(project_path):
            root_base = root[len(project_path) + 1:]
            if root_base.startswith('_') or root_base.startswith('.'):
                continue
            for element in files:
                if element.startswith('.') or element.startswith('_'):
                    continue
                if element.endswith('.mel'):
                    RunUserMELTool(
                        toolbox, os.path.join(root, element))
                elif element.endswith('.py'):
                    RunUserPythonTool(
                        toolbox, os.path.join(root, element))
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
