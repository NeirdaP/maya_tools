
import sys
import os
import shiboken2

from qtpy import QtWidgets, QtCore

import maya.cmds as cmds
from maya import OpenMayaUI as omui


def setup_environment():
    biomes_module_path = os.path.dirname(os.path.dirname(__file__)).replace("\\", "/")
    if biomes_module_path not in sys.path:
        sys.path.append(biomes_module_path)


def show_biomes_for_maya():

    from biomes.controller.maya import maya_utils
    from biomes.ui.ui_biomes_window import MainWindow
    from biomes.ui.biomes_widgets import MessageBox
    from biomes.controller.maya.maya_controller import MayaController

    maya_controller = MayaController()
    success = maya_controller.initialize_plugin()
    if not success:
        maya_window = maya_utils.get_main_window()
        message_box = MessageBox(title="Biomes Install",
                                 text="Bifrost already in use, please restart in order to install Biomes correctly",
                                 parent=maya_window)
        message_box.show()
        return

    biomes_window = MainWindow(maya_controller)
    maya_controller.set_view(biomes_window)
    dock(biomes_window)


def dock(widget, width=300, height=650, title=""):
    """
    Creates a workspaceControl based on the given object name, that will make the widget dockable
    The workspaceControl will save it's position and where it's docked automatically.
    :param QtWidgets.QWidget widget: widget to dock
    :param int width: initial width of dock window
    :param int height: initial height of dock window
    :param str title: dock window title
    """
    control_name = widget.windowTitle() + "WorkspaceControl"
    if not title:
        title = widget.windowTitle()
    if cmds.workspaceControl(control_name, q=True, exists=True):
        cmds.workspaceControl(control_name, e=True, close=True)
        cmds.deleteUI(control_name, control=True)

    dock_control = cmds.workspaceControl(
        control_name,
        initialWidth=width,
        initialHeight=height,
        label=title
    )

    control_pointer = omui.MQtUtil.findControl(dock_control)
    control_widget = shiboken2.wrapInstance(int(control_pointer), QtWidgets.QWidget)
    control_widget.setAttribute(QtCore.Qt.WA_DeleteOnClose)
    widget.setParent(control_widget)

    control_widget.layout().addWidget(widget)

    # Set dock window icon
    dock_window_pointer = omui.MQtUtil.findWindow(control_name)
    if not dock_window_pointer:
        return
    dock_window_widget = shiboken2.wrapInstance(int(dock_window_pointer), QtWidgets.QWidget)
    dock_window_widget.setWindowIcon(widget.windowIcon())


def reload_modules():
    from importlib import reload
    from biomes.utils import utils
    from biomes.controller.maya import maya_controller, maya_utils, bifrost_utils
    from biomes.model import biomes_model
    from biomes.ui import ui_biomes_window, ui_biomes, ui_layers, ui_layer_settings, biomes_widgets, biomes_css, \
        ui_assets_settings, ui_scattering_settings, ui_transforms_settings, ui_arnold_settings, ui_table, \
        ui_mask_settings, ui_surfaces_settings
    modules = [utils, maya_controller, maya_utils, biomes_model, ui_biomes, ui_biomes_window, ui_layers,
               ui_layer_settings, biomes_css, biomes_widgets, bifrost_utils, ui_assets_settings,
               ui_scattering_settings, ui_transforms_settings, ui_arnold_settings, ui_table, ui_mask_settings,
               ui_surfaces_settings]

    for module in modules:
        reload(module)


