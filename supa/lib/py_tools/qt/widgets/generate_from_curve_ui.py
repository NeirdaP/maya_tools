from smks_core.logging import LOGGER
from smks_core.utils.python.properties import ctrl_property
from qtpy import QtGui, QtWidgets, QtCore
from smks_core.utils.maya import selection
from smks_core.maya.rigging import curve_tools, rig_ik_chain
from supa.lib.py_tools.qt import holders, smart_widgets as sw


class GenerateFromCurveUi(QtWidgets.QWidget):
    """Generate From Curve Ui Class."""

    # Make this unique enough if using it to clear previous instance!
    ui_name = 'rig_ik_chain_ui'

    # Read Only properties
    selected_nurbs_curve = ctrl_property('selected_nurbs_curve')
    # Read Write properties
    default_joints_amount = ctrl_property('default_joints_amount')
    default_joints_radius = ctrl_property('default_joints_radius')
    default_up_object = ctrl_property('default_up_object', '')

    def __init__(self, controller, *args, **kwargs):
        """Constructor."""
        self.controller = controller

        super(GenerateFromCurveUi, self).__init__(*args, **kwargs)

        # Setup window's properties
        LOGGER.debug('Setting Window Flags...')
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
        self.joints_amount_line = QtWidgets.QLineEdit()
        self.joints_amount_line.setValidator(QtGui.QIntValidator())
        self.joints_amount_line.setText(str(self.joints_amount))
        # joints_amount_line.textChanged.connect(self.joints_amount_changed)

        joints_radius_label = QtWidgets.QLabel('Joints Radius')
        self.joints_radius_line = QtWidgets.QLineEdit()
        self.joints_radius_line.setValidator(QtGui.QDoubleValidator())
        self.joints_radius_line.setText(str(self.joints_radius))
        # joints_radius_line.textChanged.connect(self.joints_radius_changed)

        self.up_object_holder = holders.SmartHolder(
            label='(Optional)',
            item_type='Up Object',
            # callback=self.update_up_object
        )

        # Button
        create_chain_button = sw.SmartButton(
            self._create_ik_chain_from_curve,
            icon=sw.SmartIcon('chain_from_curve'))
        create_curve_from_chain_button = sw.SmartButton(
            self._create_curve_from_chain,
            icon=sw.SmartIcon('curve_from_chain'))

        grid_layout.addWidget(joints_amount_label, 0, 0)
        grid_layout.addWidget(self.joints_amount_line, 1, 0)

        grid_layout.addWidget(joints_radius_label, 0, 1)
        grid_layout.addWidget(self.joints_radius_line, 1, 1)

        layout.addLayout(grid_layout)
        layout.addWidget(self.up_object_holder)
        layout.addWidget(create_chain_button)
        layout.addWidget(create_curve_from_chain_button)

        self.setLayout(layout)

        self._initialize()

    def _initialize(self):
        self.joints_radius_line.setText(str(self.default_joints_radius))
        self.joints_amount_line.setText(str(self.default_joints_amount))
        self.up_object_holder.set(self.default_up_object)

    @property
    def joints_radius(self):
        return self.joints_radius_line.text()

    @property
    def joints_amount(self):
        return self.joints_amount_line.text()

    @property
    def up_object(self):
        return self.up_object_holder.get()

    # QPushButton clicked callbacks
    # def update_up_object(self):
    #     """Update up object."""
    #     # self.controller.up_object = self.up_object_holder.get_short_name()
    #     self.controller.up_object = self.up_object_holder.get()
    #     LOGGER.debug('self.controller.up_object: {}'.format(self.controller.up_object))
    #     LOGGER.debug('Using first selected item ({}) as up'.format(
    #         self.controller.up_object))

    def _create_ik_chain_from_curve(self):
        """
        Create Ik Chain From Curve.

        Creates a complete ik spline rig from a single curve,
        using any given amount of joints.
        """
        if self.controller.joints_amount < 1:
            raise RuntimeError("Please provide a positive amount.")

        curves = selection.get_selected_curves()
        LOGGER.debug('curves: {}'.format(curves))
        if not curves:
            raise RuntimeError("Please selected a Nurbs curve.")

        LOGGER.debug(
            'creating a {} joints chain'.format(self.controller.joints_amount))
        rig_ik_chain.create_ik_chain_from_curve(
            int(self.controller.joints_amount),
            curve=curves[0],
            up_object=self.up_object,
            radius=self.joints_radius)

    def _create_curve_from_chain(self):
        """Create Linear Curve From selected Joint Chain."""
        LOGGER.debug('creating a {} points curve'.format(
            len(self.selected_transforms)))
        curve_tools.create_curve_from_transforms(self.selected_transforms)
