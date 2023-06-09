import shiboken2
from maya import OpenMayaUI
from PySide2 import QtWidgets
import pymel.core as pm
from smks_core.logging import LOGGER

MAYA_MAIN_WINDOW_PTR = OpenMayaUI.MQtUtil.mainWindow()
MAYA_MAIN_WINDOW = shiboken2.wrapInstance(int(MAYA_MAIN_WINDOW_PTR),
                                              QtWidgets.QMainWindow)


def get_node_editor_widgets():
    # Get Maya main window

    # List NodeEditor panels
    child_widgets = MAYA_MAIN_WINDOW.findChildren(QtWidgets.QWidget)
    node_editor_widgets = []
    for widget in child_widgets:
        if widget.windowTitle() == 'Node Editor':
            print(f'Found: {widget.windowTitle()} ({widget})')
            node_editor_widgets.append(widget)
    return node_editor_widgets


def close_node_editors_windows():
    """
    List MainWindow's children NodeEditor widget and close them.
    Does not close docked NodeEditor Tabs.
    :return:
    :rtype:
    """
    node_editor_widgets = get_node_editor_widgets()
    if not node_editor_widgets:
        print('No Node Editor could be found.')
        return

    # Print the names of the NodeEditor panels
    for widget in node_editor_widgets:
        print(f'Closing: {widget.objectName()}...')
        widget.close()


def close_node_editors():
    """
    Close Every instance of NodeEditor, even docked ones.
    :return: amount of closed NodeEditor panels.
    :rtype: int
    """
    scripted_panels = pm.getPanel(type="scriptedPanel")
    LOGGER.debug(f'scripted_panels: {scripted_panels}')

    closed = 0
    for panel in scripted_panels:
        if 'nodeeditorpanel' in str(panel).lower():
            LOGGER.info(f'panel: {panel} (parent: {panel.getParent()})')
            #pm.deleteUI(panel)
            #closed += 1
    if not closed:
        print('No Node Editor could be found.')
    return closed
