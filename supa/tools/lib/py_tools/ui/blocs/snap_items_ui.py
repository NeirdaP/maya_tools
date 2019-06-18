import logging
from qtpy import QtWidgets
from supa.tools.lib.ressources import ressources_manager
from supa.tools.lib.py_tools.qt.tools import utils
from supa.tools.lib.py_tools.qt.templates import smart_widgets as sw
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import snap_items

reload(ressources_manager)
reload(utils)
reload(sw)
reload(selection)
reload(snap_items)

SPACE = ' ' * 4


class SnapItemsUiModel(object):
    def __init__(self):
        self.snap_targets = []


class SnapItemsUi(QtWidgets.QWidget):
    '''
        Snap Items
    '''
    def __init__(self, model=None, parent=None):
        super(SnapItemsUi, self).__init__(parent=parent)

        self.model = model

        # Qt ------------------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()

        h_layout = QtWidgets.QHBoxLayout()

        self.target_line = QtWidgets.QLineEdit()
        self.target_line.setEnabled(False)
        callback = self._load_snap_targets
        name_parts = callback.__name__.split('_')
        nice_name = ' '.join([n.capitalize() for n in name_parts])
        target_button = QtWidgets.QPushButton('{} >>'.format(nice_name))
        target_button.clicked.connect(callback)
        target_button.setToolTip(utils.get_tool_tip(callback))
        target_button.setStyleSheet('QPushButton {color: cyan;}')

        h_layout.addWidget(target_button)
        h_layout.addWidget(self.target_line)

        # layout.addLayout(target_layout)
        # Dispaly Functions ---------------------------------------------------
        # callback = self._snap_items
        # name_parts = callback.__name__.split('_')
        # nice_name = ' '.join([n.capitalize() for n in name_parts])
        # self.snap_items_button = QtWidgets.QPushButton(nice_name)
        # # button.setStyleSheet('QPushButton {color: %s;}' % (btn_color))
        # self.snap_items_button.clicked.connect(callback)

        self.snap_items_button = sw.SmartButton(
            self._snap_items, sw.SmartIcon('snap_items'))
        h_layout.addWidget(self.snap_items_button)
        # ---------------------------------------------------------------------

        layout.addLayout(h_layout)
        layout.addStretch()

        self.setLayout(layout)

        self._update_target_line()

    def _update_target_line(self):
        amount = len(self.model.snap_targets)
        self.target_line.setText('{} selected items'.format(amount))
        self.target_line.setToolTip(
            '\n'.join([_ for _ in self.model.snap_targets]))
        style = ''
        if not amount:
            self.snap_items_button.setEnabled(False)
        else:
            self.snap_items_button.setEnabled(True)
            style = 'background-color: lime; color: black'
        self.snap_items_button.setStyleSheet('QPushButton {%s}' % style)

    def _load_snap_targets(self):
        '''
        Load the snapping target(s). If more than one target is provider, items
        will be snapped at the center of all the provided targets.
        '''
        logger = logging.getLogger('_load_snap_targets')
        logger.setLevel(logging.DEBUG)

        self.model.snap_targets = selection.get_selected_items()
        logger.debug('self.model.snap_targets:')
        for item in self.model.snap_targets:
            logger.debug('{}- {}'.format(SPACE, item))
        self._update_target_line()

    def _snap_items(self):
        logger = logging.getLogger('_snap_items')
        logger.setLevel(logging.DEBUG)
        selected_items = selection.get_selected_items()
        logger.debug('selected_items: {}'.format(selected_items))

        if not selected_items:
            logger.error('no selected_items: {}'.format(selected_items))
            return False

        if not self.model.snap_targets:
            logger.error(
                'no self.model.snap_targets: {}'.format(
                    self.model.snap_targets))
            return False

        snap_items.snap_items(
            items_to_snap=selected_items, target_items=self.model.snap_targets)
