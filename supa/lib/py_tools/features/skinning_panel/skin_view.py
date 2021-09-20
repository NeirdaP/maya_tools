"""Rigging Panel View."""
import logging
from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs._abstract_dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import utils
from supa.lib.py_tools.qt.widgets import skinning_widget
from supa.lib.py_tools.qt.widgets import skin_export_widget
from supa.third_party.edgard_cross_scripts import reset_skin

SPACE = ' ' * 4


class View(MayaDockableDialog):
    """Build Rigging Panel."""

    ui_name = 'Skinning_Panel'

    def __init__(self, controller, model, parent=None):
        """Constructor."""
        super(View, self).__init__(parent=parent)

        self.controller = controller

        # Update Model --------------------------------------------------------
        self.model = model

        extra_models = (
            skinning_widget.SkinToolsModel,
        )
        for extra_model in extra_models:
            self.model.extend_model(extra_model())
        # ----------------------------------------------------------------------

        # Qt ##################################################################

        self.setWindowIcon(sw.SmartIcon('skin'))
        self.setLayout(QtWidgets.QVBoxLayout())

        create_layout = QtWidgets.QVBoxLayout()

        # Features ------------------------------------------------------------
        create_tab = QtWidgets.QTabWidget()
        feature_settings = (
            (skinning_widget.SkinTools, 'copy'),
            (skin_export_widget.SkinExport, 'export'),
        )
        for i, (feature, icon_name) in enumerate(feature_settings):
            container = QtWidgets.QWidget()
            container_layout = QtWidgets.QHBoxLayout()
            container.setLayout(container_layout)

            widget = feature(model=self.model)
            # label = utils.get_tool_tip(feature)
            logging.debug('{}icon_name: {}'.format(SPACE * 2, icon_name))
            icon = sw.SmartIcon(icon_name)
            logging.debug('{}widget: {}'.format(SPACE * 3, widget))
            logging.debug('{}icon: {}'.format(SPACE * 3, icon))
            logging.debug('{}icon_name: {}'.format(SPACE * 3, icon_name))
            container_layout.addWidget(widget)
            # container_layout.addStretch()
            create_tab.addTab(container, icon, '')
            create_tab.setTabToolTip(i, utils.get_tool_tip(widget))
        # ----------------------------------------------------------------------

        create_layout.addWidget(create_tab)
        create_layout.addStretch(100)
        #######################################################################

        self.layout().addLayout(create_layout)
        self.layout().addStretch(100)

        #######################################################################

        # self._initialize()
        logging.debug('Skinning Panel Succesfully Loaded.')

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def transform_type(self):
        return self.transform_type_combo_box.get()

    @property
    def shape_type(self):
        return self.shape_type_combo_box.get()

    @property
    def shape_preset(self):
        return self.shape_preset_combo_box.get()

    @property
    def shape_direction(self):
        return self.shape_direction_combo_box.get()

    @property
    def naming_convention(self):
        return self.naming_convention_combo_box.get()

    @property
    def rig_mode(self):
        return self.rig_mode_combo_box.get()

    #  __                  __        __        __
    # /  `  /\  |    |    |__)  /\  /  ` |__/ /__`
    # \__, /~~\ |___ |___ |__) /~~\ \__, |  \ .__/
    @decorators.notify_user
    def _reset_skin(self):
        reset_skin.reset_skin()
