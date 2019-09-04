import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import rig_tools
from supa.tools.lib.py_tools.qt import smart_widgets as sw
from supa.tools.lib.ressources import ressources_manager

reload(selection)
reload(sw)
reload(ressources_manager)

SPACE = ' ' * 4


class CreateNullsUi(QtWidgets.QGroupBox):
    '''Create Nulls'''
    def __init__(self, model=None, parent=None):

        super(CreateNullsUi, self).__init__(
            title='Nulls Creation', parent=parent)

        # Qt ------------------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()

        settings = (
            (self.create_nulls, 'transform'),
            (self.create_cancel_nulls, 'cancel_transform'))
        for callback, icon_name in settings:
            button = sw.SmartButton(callback, sw.SmartIcon(icon_name))
            layout.addWidget(button)
        layout.addStretch()

        self.setLayout(layout)

    @staticmethod
    def create_nulls():
        """Create nulls above selected transforms."""
        logger = logging.getLogger('create_nulls')
        logger.setLevel(logging.DEBUG)

        selected_items = selection.get_selected_transforms()
        logger.debug('selected_items:')
        for item in selected_items:
            logger.debug('{}- {}'.format(SPACE, item))

        nulls, selected_items = rig_tools.add_nulls(selected_items)
        logger.debug('selected_items (after rename):')
        for item in selected_items:
            logger.debug('{}- {}'.format(SPACE, item))
        amount = len(nulls)
        plural = ''
        if amount > 1:
            plural = 's'
        logger.info("Created '{}' null{}".format(amount, plural))
        selection.select_items(selected_items)

    @staticmethod
    def create_cancel_nulls():
        """Create cancel nulls, that nullifies the item's transformation above selected transforms."""
        logger = logging.getLogger('create_cancel_nulls')
        logger.setLevel(logging.DEBUG)

        selected_items = selection.get_selected_transforms()
        root_nulls = rig_tools.add_cancel_nulls(selected_items)
        amount = len(root_nulls)
        plural = ''
        if amount > 1:
            plural = 's'
        logger.info("Created '{}' cancel_null{}".format(amount, plural))
        selection.select_items(selected_items)
