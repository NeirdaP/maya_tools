import logging
from qtpy import QtGui, QtWidgets
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import rig_tools
from supa.tools.lib.ressources import ressources_manager

reload(selection)
reload(ressources_manager)

SPACE = ' ' * 4


class CreateNullsUi(QtWidgets.QGroupBox):
    def __init__(self, parent=None):

        super(CreateNullsUi, self).__init__(
            title='Nulls Creation', parent=parent)

        # Qt ------------------------------------------------------------------
        layout = QtWidgets.QVBoxLayout()

        settings = (
            (
                self.create_nulls,
                ressources_manager.get_icon_path('transform')),
            (
                self.create_cancel_nulls,
                ressources_manager.get_icon_path('cancel_transform'))
        )
        for callback, icon_path in settings:
            name_parts = callback.__name__.split('_')
            nice_name = ' '.join([n.capitalize() for n in name_parts])
            button = QtWidgets.QPushButton(nice_name)
            button.clicked.connect(callback)
            pixmap = QtGui.QPixmap(icon_path)
            icon = QtGui.QIcon(pixmap)
            button.setIcon(icon)
            layout.addWidget(button)
        layout.addStretch()

        self.setLayout(layout)

    @staticmethod
    def create_nulls():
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
