import shiboken2
from qtpy.QtWidgets import QMainWindow, QWidget
from maya import OpenMayaUI
import pymel.core as pm
from smks_core.logging import LOGGER


def get_maya_main_window():
    maya_main_window_ptr = OpenMayaUI.MQtUtil.mainWindow()
    if maya_main_window_ptr is None:
        return None
    return shiboken2.wrapInstance(int(maya_main_window_ptr),
                                  QMainWindow)

def get_node_editor_widgets():
    # Get Maya main window
    maya_main_window = get_maya_main_window()

    # List NodeEditor panels
    child_widgets = maya_main_window.findChildren(QWidget)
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
