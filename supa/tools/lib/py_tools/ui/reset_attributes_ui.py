import os
import logging
from qtpy import QtGui, QtWidgets, QtCore
from supa.tools.lib.py_tools.qt.templates import dockable_ui
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.maya import attributes, scene

reload(dockable_ui)
reload(ressources_manager)
reload(attributes)
reload(scene)

SPACE = ' ' * 4

ICON_PATH = os.path.join(
    'L:',
    os.path.sep,
    'SCRIPTBANK',
    'Maya',
    'SetupLIB',
    '_icons',)

RESET_ICON_PATH = os.path.join(
    ICON_PATH,
    'reset_icon.png')

STORE_ICON_PATH = os.path.join(
    ICON_PATH,
    'store_icon.png')

QUERY_ICON_PATH = os.path.join(
    ICON_PATH,
    'query_icon.png')


class ResetAttributeModel(object):
    def __init__(self):
        super(ResetAttributeModel, self).__init__()


class ResetAttributesUi(dockable_ui.DockableUi):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Reset_Attributes_Ui'

    def __init__(self, parent=None):
        super(ResetAttributesUi, self).__init__(parent=parent)

        logger = logging.getLogger('__init__')
        logger.setLevel(logging.INFO)

        # Setup window's properties
        logger.debug('Setting Window Flags...')
        self.setWindowFlags(QtCore.Qt.Window)
        self.setWindowFlags(
            self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint)
        self.setObjectName(self.__class__.ui_name)
        self.setWindowTitle(self.__class__.ui_name)
        self.resize(10, 10)

        self.data = ResetAttributeModel()
        layout = QtWidgets.QVBoxLayout()

        self.translate_check_box = QtWidgets.QCheckBox('Translate')
        self.translate_check_box.stateChanged.connect(self.set_translate_state)

        self.rotate_check_box = QtWidgets.QCheckBox('Rotate')
        self.rotate_check_box.stateChanged.connect(self.set_rotate_state)

        self.scale_check_box = QtWidgets.QCheckBox('Scale')
        self.scale_check_box.stateChanged.connect(self.set_scale_state)

        settings = (
            (self.reset_attributes, ressources_manager.get_icon_path('reset_icon')),
            (self.query_reset_data, ressources_manager.get_icon_path('query_icon')),
            (self.store_reset_data, ressources_manager.get_icon_path('store_icon')))

        i = 0
        for callback, icon_path in settings:
            name_parts = callback.__name__.split('_')
            nice_name = ' '.join([n.capitalize() for n in name_parts])
            button = QtWidgets.QPushButton(
                QtGui.QIcon(icon_path), nice_name)
            button.setStyleSheet("QPushButton {text-align:left;}")
            button.clicked.connect(callback)
            layout.addWidget(button)
            if not i:
                layout.addWidget(self.translate_check_box)
                layout.addWidget(self.rotate_check_box)
                layout.addWidget(self.scale_check_box)
            i += 1

        self.setLayout(layout)

        self._init_ui()

    def _init_ui(self):
        self.data.translate_state = False
        self.data.rotate_state = False
        self.data.scale_state = False

    # QPushButton clicked callbacks
    def store_reset_data(self):
        logger = logging.getLogger('store_reset_data pushed')
        selected_items = scene.get_selection()
        for item in selected_items:
            logger.debug('item: {}'.format(item))
            attributes.store_reset_attr_data(item)

    def reset_attributes(self):
        logger = logging.getLogger('reset_attr pushed')
        selected_items = scene.get_selection()
        for item in selected_items:
            logger.debug('item: {}'.format(item))
            self.reset_attr(item)

    def query_reset_data(self):
        logger = logging.getLogger('query_reset_data pushed')
        selected_items = scene.get_selection()
        for item in selected_items:
            logger.debug('item: {}'.format(item))
            reset_attrs_data = self.get_reset_attr_data(item)
            if reset_attrs_data:
                for key, value in reset_attrs_data.iteritems():
                    print('{}{}: {}'.format(SPACE, key, value))

    # QCheckBox stateChanged callbacks
    def set_translate_state(self, state):
        logger = logging.getLogger('set_translate_state')
        logger.setLevel(logging.INFO)

        logger.debug(state)
        self.data.translate_state = state

    def set_rotate_state(self, state):
        logger = logging.getLogger('set_rotate_state')
        logger.setLevel(logging.INFO)

        logger.debug(state)
        self.data.rotate_state = state

    def set_scale_state(self, state):
        logger = logging.getLogger('set_scale_state')
        logger.setLevel(logging.INFO)

        logger.debug(state)
        self.data.scale_state = state

    def get_reset_attr_data(self, item):
        reset_attr_data = attributes.get_stored_reset_attr_data(item)
        print('{}: {}'.format(item, reset_attr_data))
        return reset_attr_data

    def reset_attr(self, item):
        logger = logging.getLogger('reset_attr')
        logger.setLevel(logging.INFO)

        reset_attr_data = self.get_reset_attr_data(item)
        if not reset_attr_data:
            logger.info("No reset_attr_data.")
            return
        attributes.apply_reset_attr_data(
            item,
            (
                self.data.translate_state,
                self.data.rotate_state,
                self.data.scale_state))
