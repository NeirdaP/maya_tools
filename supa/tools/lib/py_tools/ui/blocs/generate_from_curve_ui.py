import logging
from qtpy import QtGui, QtWidgets, QtCore
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import rig_ik_chain

reload(rig_ik_chain)
reload(selection)


LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class RigIkChainUiModel():
    def __init__(self):
        self.joints_amount = 100
        self.up_object = ''
        self.curve = ''


class GenerateFromCurveUi(QtWidgets.QWidget):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'rig_ik_chain_ui'

    def __init__(self, model=None, parent=None):
        logger = logging.getLogger('__init__')
        logger.setLevel(logging.INFO)

        self.model = model

        super(GenerateFromCurveUi, self).__init__(parent=parent)

        # Setup window's properties
        logger.debug('Setting Window Flags...')
        self.setWindowFlags(QtCore.Qt.Window)
        self.setWindowFlags(
            self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint
        )
        self.setObjectName(self.__class__.ui_name)
        self.setWindowTitle(self.__class__.ui_name)
        self.resize(400, 10)

        layout = QtWidgets.QVBoxLayout()

        grid_layout = QtWidgets.QGridLayout()

        joints_amount_label = QtWidgets.QLabel('Joints Amount')
        joints_amount_line = QtWidgets.QLineEdit()
        joints_amount_line.setValidator(QtGui.QIntValidator())
        joints_amount_line.setText(str(self.model.joints_amount))
        joints_amount_line.textChanged.connect(self.joints_amount_changed)

        up_object_label = QtWidgets.QLabel('Up Object')
        self.up_object_line = QtWidgets.QLineEdit(self.model.up_object)

        load_up_object_button = QtWidgets.QPushButton(
            'Load Selected Up Object')
        load_up_object_button.clicked.connect(
            self.load_up_object_button_pushed)

        curve_label = QtWidgets.QLabel('Curve')
        self.curve_line = QtWidgets.QLineEdit(self.model.curve)

        load_curve_button = QtWidgets.QPushButton(
            'Load Selected Curve')
        load_curve_button.clicked.connect(self.load_curve_button_pushed)

        # Button
        create_chain_button = QtWidgets.QPushButton(
            'Generate Items Alon NURBs Curve !')
        create_chain_button.clicked.connect(self.create_chain_button_pushed)

        grid_layout.addWidget(joints_amount_label, 0, 0)
        grid_layout.addWidget(joints_amount_line, 0, 1)

        grid_layout.addWidget(up_object_label, 1, 0)
        grid_layout.addWidget(self.up_object_line, 1, 1)
        grid_layout.addWidget(load_up_object_button, 1, 2)

        grid_layout.addWidget(curve_label, 2, 0)
        grid_layout.addWidget(self.curve_line, 2, 1)
        grid_layout.addWidget(load_curve_button, 2, 2)

        layout.addLayout(grid_layout)
        layout.addWidget(create_chain_button)

        self.setLayout(layout)

    def joints_amount_changed(self, text):
        logger = logging.getLogger('joints_amount_changed')
        logger.setLevel(logging.DEBUG)
        logger.debug(
            'joints_amount_changed for: {}. Updating model value...'
            .format(text))
        self.model.joints_amount = text
        logger.debug(
            'model.joints_amount is now {}.'
            .format(self.model.joints_amount))

    # QPushButton clicked callbacks
    def load_up_object_button_pushed(self):
        logger = logging.getLogger('load_up_object_button_pushed')
        logger.setLevel(logging.DEBUG)
        selected_items = selection.get_selected_items()
        self.model.up_object = selected_items[0]
        logger.debug(
            'Using first selected item ({}) as up'
            .format(self.model.up_object))
        self.up_object_line.setText(self.model.up_object)

    def load_curve_button_pushed(self):
        logger = logging.getLogger('load_curve_button_pushed')
        logger.setLevel(logging.DEBUG)
        selected_items = selection.get_selected_items()
        self.model.curve = selected_items[0]
        logger.debug(
            'Using first selected item ({}) as curve'
            .format(self.model.curve))
        self.curve_line.setText(self.model.curve)

    def create_chain_button_pushed(self):
        logger = logging.getLogger('create_chain_button_pushed')
        logger.setLevel(logging.DEBUG)
        if self.model.joints_amount < 1:
            LOGGER.error("Please provide a positive amount.")
        else:
            if not self.model.curve:
                if not selection.get_selected_items():
                    LOGGER.error(
                        "Please select or load a 'Nurbs curve' into the "
                        "'Curve' field.")
                else:
                    curves = selection.get_selected_curves()
                    logger.debug('curves: {}'.format(curves))
                    if not curves:
                        LOGGER.error("Please provide a Nurbs curve.")
                    else:
                        self.model.curve = curves[0]

            if self.model.curve and self.model.joints_amount > 0:
                logger.debug(
                    'creating a {} joints chain'
                    .format(self.model.joints_amount))
                rig_ik_chain.create_ik_chain_from_curve(
                    int(self.model.joints_amount),
                    curve=self.model.curve,
                    up_object=self.model.up_object)
