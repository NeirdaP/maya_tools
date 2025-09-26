# Standard Libraries
from __future__ import print_function
import logging
import sys
import importlib
from six import exec_

# Qt
from qtpy import QtCore

# Maya

try:
    from shiboken import wrapInstance
except ImportError:
    from shiboken2 import wrapInstance


# Maya Tools - Services
from maya_tools.src.services.constants import existing_tools
from maya_tools.src.services.view.tools_view import ToolsView


tool_view = None

SPACE = ' ' * 4
TOOL_WIDTH = 300


def get_html_from_value(value):
    if not value:
        return ''
    if isinstance(value, list):
        html = ['<ul>']
        for item in value:
            html.append('<li>%s</li>' % get_html_from_value(item))
        html.append('</ul>')
        return ' '.join(html)
    return str(value)


def DockableWidgetUIScript(session, environment_oid, kabaret_context_oid):
    global tool_view

    # from maya import OpenMayaUI as omui
    from maya import cmds

    if tool_view is None:
        # Create a custom mixin widget for the first time
        tool_view = ToolsView(session, environment_oid, kabaret_context_oid)

        shelf = ''
        shelfs = cmds.lsUI(type='shelfLayout')
        if not shelfs:
            cmds.ToggleShelf()
        for shelf_layout in cmds.lsUI(type='shelfLayout'):
            if 'supatools' in shelf_layout.lower():
                shelf = shelf_layout
                break

        if shelf:
            cmds.deleteUI(shelf)

        for tab in cmds.lsUI(type='tabLayout'):
            if 'shelf' in tab.lower():
                shelf = cmds.shelfLayout("SupaToolsShelf", parent=tab)

        cmds.shelfButton(
            label="OpenSupaTools",
            annotation='Open Supa Tools',
            image1='commandButton.png',
            command=(
                'from maya_tools.supa_tools_install import tool_view; tool_view.show();'
            ),
            sourceType="python",
            parent=shelf)
        if not shelfs:
            cmds.ToggleShelf()
    settings = QtCore.QSettings()
    showRepr = settings.value("supa_tools/showRepr", '')

    tool_view.show(
        dockable=True, area='left', floating=False, width=TOOL_WIDTH)
    if int(cmds.about(version=True)) > 2015:
        workspace_control = tool_view.objectName() + "WorkspaceControl"
        cmds.workspaceControl(
            workspace_control,
            e=True,
            wp="free",
            width=200,
            hp="free",
            height=200,
        )

        workspaces = cmds.lsUI(type='workspaceControl')
        sibling_workspace = ''
        for workspace in workspaces:
            if "ChannelBoxLayerEditor" in workspace:
                sibling_workspace = workspace
                break
        if sibling_workspace:
            cmds.workspaceControl(
                workspace_control, e=True,
                tabToControl=[sibling_workspace, -1])
    if showRepr and 'left' not in showRepr:
        exec_('tool_view.' + showRepr, globals(), locals())

    return tool_view


def install(session, environment_oid, kabaret_context_oid):
    logger = logging.getLogger("maya_tools")
    log_handler = logging.StreamHandler(sys.stdout)
    log_handler.setFormatter(
        logging.Formatter("%(levelname)s: %(funcName)s -- %(message)s"))
    logger.addHandler(log_handler)

    DockableWidgetUIScript(session, environment_oid, kabaret_context_oid)


def install_env(tools=[]):

    maya_tools.src.services.constants.supa_tools_module_names = existing_tools
    if tools:
        maya_tools.src.services.constants.supa_tools_module_names = [
            tool for tool in existing_tools if tool in tools]
    for module_name in maya_tools.src.services.constants.supa_tools_module_names:
        importlib.import_module("src.tools" + "." + module_name)
