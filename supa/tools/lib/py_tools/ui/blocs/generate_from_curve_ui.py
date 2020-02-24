import logging
from qtpy import QtGui, QtWidgets, QtCore
from supa.tools.lib.py_tools.maya import selection
from supa.tools.lib.py_tools.rigging import curve_tools, rig_ik_chain
from supa.tools.lib.py_tools.qt import holders, smart_widgets as sw


LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class RigIkChainUiModel():
    """Rig Ik Chain Ui Model."""

    def __init__(self):
        """Constructor."""
        self.joints_amount = 100
        self.up_object = ''
        self.joints_radius = 1.0


class GenerateFromCurveUi(QtWidgets.QWidget):
    """Generate From Curve Ui Class."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'rig_ik_chain_ui'

    def __init__(self, model=None, parent=None):
        """Constructor."""
        self.model = model

        super(GenerateFromCurveUi, self).__init__(parent=parent)

        # Setup window's properties
        logging.debug('Setting Window Flags...')
        self.setWindowFlags(QtCore.Qt.Window)
        self.setWindowFlags(
            self.windowFlags() | QtCore.Qt.WindowStaysOnTopHint
        )
        self.setObjectName(self.__class__.ui_name)
        self.setWindowTitle(self.__class__.ui_name)
        # self.resize(400, 10)

        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        grid_layout = QtWidgets.QGridLayout()

        joints_amount_label = QtWidgets.QLabel('Joints Amount')
        joints_amount_line = QtWidgets.QLineEdit()
        joints_amount_line.setValidator(QtGui.QIntValidator())
        joints_amount_line.setText(str(self.model.joints_amount))
        joints_amount_line.textChanged.connect(self.joints_amount_changed)

        joints_radius_label = QtWidgets.QLabel('Joints Radius')
        joints_radius_line = QtWidgets.QLineEdit()
        joints_radius_line.setValidator(QtGui.QDoubleValidator())
        joints_radius_line.setText(str(self.model.joints_radius))
        joints_radius_line.textChanged.connect(self.joints_radius_changed)

        self.up_object_holder = holders.SmartHolder(
            label='(Optionnal)',
            item_type='Up Object',
            callback=self.update_up_object)

        # Button
        create_chain_button = sw.SmartButton(
            self._create_ik_chain_from_curve,
            icon=sw.SmartIcon('chain_from_curve'))
        create_curve_from_chain_button = sw.SmartButton(
            self._create_curve_from_chain,
            icon=sw.SmartIcon('curve_from_chain'))

        grid_layout.addWidget(joints_amount_label, 0, 0)
        grid_layout.addWidget(joints_amount_line, 1, 0)

        grid_layout.addWidget(joints_radius_label, 0, 1)
        grid_layout.addWidget(joints_radius_line, 1, 1)


        layout.addLayout(grid_layout)
        layout.addWidget(self.up_object_holder)
        layout.addWidget(create_chain_button)
        layout.addWidget(create_curve_from_chain_button)

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self.up_object_holder.set(self.model.up_object)

    def joints_amount_changed(self, text):
        """Update joints amount."""
        logging.debug(
            'joints_amount_changed for: {}. Updating model value...'
            .format(text))
        self.model.joints_amount = text
        logging.debug(
            'model.joints_amount is now {}.'
            .format(self.model.joints_amount))

    def joints_radius_changed(self, text):
        """Update joints radius."""
        self.model.joints_radius = text
        logging.info(
            'self.model.joints_radius: {}'.format(self.model.joints_radius))
        logging.debug(
            'model.joints_radius is now {}.'
            .format(self.model.joints_radius))

    # QPushButton clicked callbacks
    def update_up_object(self):
        """Update up object."""
        self.model.up_object = self.up_object_holder.get_short_name()
        logging.info('self.model.up_object: {}'.format(self.model.up_object))
        logging.debug('Using first selected item ({}) as up'.format(
            self.model.up_object))

    def _create_ik_chain_from_curve(self):
        """
        Create Ik Chain From Curve.

        Creates a complete ik spline rig from a single curve,
        using any given amount of joints.
        """
        if self.model.joints_amount < 1:
            LOGGER.error("Please provide a positive amount.")
            return False

        curves = selection.get_selected_curves()
        logging.debug('curves: {}'.format(curves))
        if not curves:
            LOGGER.error("Please selected a Nurbs curve.")
            return False

        logging.debug(
            'creating a {} joints chain'.format(self.model.joints_amount))
        rig_ik_chain.create_ik_chain_from_curve(
            int(self.model.joints_amount),
            curve=curves[0],
            up_object=self.model.up_object,
            radius=self.model.joints_radius)

    def _create_curve_from_chain(self):
        """Create Linear Curve From selected Joint Chain."""
        selected_transforms = selection.get_selected_transforms()
        logging.debug('selected_transforms: {}'.format(selected_transforms))
        if not selected_transforms:
            LOGGER.error("Please selected a Nurbs curve.")
            return False

        logging.debug(
            'creating a {} points curve'.format(len(selected_transforms)))
        curve_tools.CurveTools.create_curve_from_transforms(
            selected_transforms)
