"""Skinning Panel View."""
from smks_core.logging import LOGGER, SPACE
from qtpy import QtWidgets
from supa.lib.py_tools.qt.dialogs import MayaDockableDialog
from supa.lib.py_tools.qt import smart_widgets as sw
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import utils
from supa.lib.py_tools.qt.widgets import skinning_widget
from supa.lib.py_tools.qt.widgets import skin_export_widget
from smks_core.utils.maya import skinning


class View(MayaDockableDialog):
    """Build Rigging Panel."""

    ui_name = 'Skinning_Panel'

    def __init__(self, controller, *args, **kwargs):
        """Constructor."""
        super(View, self).__init__(*args, **kwargs)

        self.controller = controller
        # ----------------------------------------------------------------------

        # Qt ##################################################################

        self.setWindowIcon(sw.SmartIcon('skin'))
        self.setLayout(QtWidgets.QVBoxLayout())

        create_layout = QtWidgets.QVBoxLayout()

        # Features ------------------------------------------------------------
        create_tab = QtWidgets.QTabWidget()
        feature_settings = (
            (skinning_widget.SkinTools, 'copy'),
            (skin_export_widget.SkinExportWidget, 'export'),
        )
        for i, (feature, icon_name) in enumerate(feature_settings):
            container = QtWidgets.QWidget()
            container_layout = QtWidgets.QHBoxLayout()
            container.setLayout(container_layout)

            widget = feature(controller=self.controller)
            # label = utils.get_tool_tip(feature)
            LOGGER.debug('{}icon_name: {}'.format(SPACE * 2, icon_name))
            icon = sw.SmartIcon(icon_name)
            LOGGER.debug('{}widget: {}'.format(SPACE * 3, widget))
            LOGGER.debug('{}icon: {}'.format(SPACE * 3, icon))
            LOGGER.debug('{}icon_name: {}'.format(SPACE * 3, icon_name))
            container_layout.addWidget(widget)
            # container_layout.addStretch()
            create_tab.addTab(container, icon, '')
            create_tab.setTabToolTip(i, utils.get_tool_tip(widget))
            if i:
                self.skin_export_widget = widget
            else:
                self.skin_tools_widget = widget
        # ----------------------------------------------------------------------

        create_layout.addWidget(create_tab)
        create_layout.addStretch(100)
        #######################################################################

        self.layout().addLayout(create_layout)
        self.layout().addStretch(100)

        #######################################################################

        # self._initialize()
        LOGGER.debug('Skinning Panel Succesfully Loaded.')

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
        #       __   __
        # |    /  \ /  `  /\  |
        # |___ \__/ \__, /~~\ |___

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

    @property
    def deformable_item(self):
        return self.skin_tools_widget.source_item_holder.get()

    @property
    def source_item(self):
        return self.skin_tools_widget.source_item_holder.get()

        #  __                  ___      __   __   __  ___
        # /__` |__/ | |\ |    |__  \_/ |__) /  \ |__)  |
        # .__/ |  \ | | \|    |___ / \ |    \__/ |  \  |
    @property
    def increment(self):
        return self.skin_export_widget.increment

    @property
    def file_path(self):
        return self.skin_export_widget.file_path

    #  __                  __        __        __
    # /  `  /\  |    |    |__)  /\  /  ` |__/ /__`
    # \__, /~~\ |___ |___ |__) /~~\ \__, |  \ .__/
    @decorators.notify_user
    def _reset_skin(self):
        skinning.reset_skin()

    def get_deformable_item(self):
        return self.skin_export_widget.get_deformable_item()

    def set_item(self, item):
        self.skin_export_widget.set_item(item)

    def initialize(self):
        self.skin_export_widget.initialize()
