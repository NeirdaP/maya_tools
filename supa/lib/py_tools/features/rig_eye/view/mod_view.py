from smks_core.logging import LOGGER
from qtpy import QtCore, QtWidgets
from smks_core.utils.maya import selection
from supa.lib.py_tools.qt.styles import Style
from supa.lib.py_tools.qt import combo_boxes
from supa.lib.py_tools.qt import decorators
from supa.lib.py_tools.qt import holders
from supa.lib.py_tools.qt import smart_widgets as sw
from smks_core.rigging.eye.exceptions import EditUvAlreadyActiveError
from supa.lib.py_tools.pattern_templates.abstract_mvc_package import \
    AbstractMVCDialog
from supa.lib.py_tools.pattern_templates.abstract_mvc_package import \
    AbstractMVCWidget
from smks_core.utils.python.properties import ctrl_property
from .buttons import EditUVsButton


class EyeModDialog(AbstractMVCDialog):
    ui_name = 'Eye Mod Dialog'
    icon_name = 'eye_dialog'

    def __init__(self, *args, **kwargs):
        super(EyeModDialog, self).__init__(*args, **kwargs)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.widget = EyeModWidget()
        self.layout().addWidget(self.widget)

    def set_current_eye_loc(self, *args, **kwargs):
        self.widget.set_current_eye_loc(*args, **kwargs)


class EyeModWidget(AbstractMVCWidget):
    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, *args, **kwargs):
        super(EyeModWidget, self).__init__(*args, **kwargs)
        self._controller = None
        self._active = True
        self.setLayout(QtWidgets.QVBoxLayout())

        self.grid_layout = QtWidgets.QGridLayout()

        self.main_layout = QtWidgets.QVBoxLayout()

        self.icon = sw.SmartIcon('eye')
        self.setWindowIcon(self.icon)

        self.create_limb_button = sw.SmartButton(icon=sw.SmartIcon('locator'))

        self.create_meshes_button = sw.SmartButton(icon=self.icon)

        h_layout = QtWidgets.QHBoxLayout()

        self.edit_uvs_button = EditUVsButton(self._toggle_edit_uvs)

        h_layout.addWidget(self.edit_uvs_button)

        self.main_layout.addWidget(self.create_limb_button)
        self.main_layout.addWidget(self.create_meshes_button)
        self.main_layout.addLayout(h_layout)

        # --------------------------------------------------------------------
        model_layout = QtWidgets.QVBoxLayout()

        self.options = OptionsGroupBox()

        self.eye_loc_group_box = QtWidgets.QGroupBox('Current Eye Locator')

        model_layout.addWidget(self.options)
        model_layout.addWidget(self.eye_loc_group_box)

        # eye_loc_layout ------------------------------------------------------
        eye_loc_layout = QtWidgets.QVBoxLayout()

        self.eye_loc_group_box.setLayout(eye_loc_layout)

        self.current_eye_loc_label = QtWidgets.QLabel('')

        self.current_eye_loc_label.setAlignment(QtCore.Qt.AlignCenter)

        self.model_list_widget = QtWidgets.QListWidget()

        eye_loc_layout.addWidget(self.current_eye_loc_label)
        eye_loc_layout.addWidget(self.model_list_widget)
        # --------------------------------------------------------------------

        self.grid_layout.addLayout(self.main_layout, 0, 0)
        self.grid_layout.addLayout(model_layout, 0, 1)

        self.layout().addLayout(self.grid_layout)

#  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    center = ctrl_property('center')
    tip = ctrl_property('tip')
    naming_convention = ctrl_property('naming_convention')
    side = ctrl_property('side')
    edit_uv_duplicates = ctrl_property('edit_uv_duplicates')

    # @property
    # def center(self):
    #     return self.options.center
    #
    # @property
    # def tip(self):
    #     return self.options.tip
    #
    # @property
    # def naming_convention(self):
    #     return self.options.naming_convention
    #
    # @property
    # def side(self):
    #     return self.options.side
    #
    # @property
    # def edit_uv_duplicates(self):
    #     return self.controller.edit_uv_duplicates

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/

    # @decorators.notify_user
    # def _create_eye_limb(self):
    #     """
    #     Create a new eye locator representing a new eye limb.
    #     """
    #     self.controller.create_eye_limb()

    # @decorators.notify_user
    # def _create_eye_meshes(self):
    #     """
    #     Create an eye msh system grp driven by a placement/scale locator.
    #     """
    #     self.controller.create_msh()

    def _uncheck_button(self):
        self._active = False
        self.edit_uvs_button.setChecked(False)
        self._active = True

    def _check_button(self):
        self._active = True
        self.edit_uvs_button.setChecked(True)
        self._active = False

    @decorators.notify_user
    def _edit_uvs(self):
        """
        Create duplicates of eye geometries to edit UVs amd then re-inject new
        UVs back into the main geometries.
        """
        try:
            LOGGER.info('Toggling button state...')
            self.controller.toggle_edit_uvs_button_state()
            LOGGER.info('toggle_edit_uvs_button_state done.')
        except EditUvAlreadyActiveError:
            LOGGER.error('EditUvAlreadyActiveError, checking button.')
            self._check_button()
            raise
        except:
            LOGGER.error('unchecking button')
            self._uncheck_button()
            raise

    @decorators.notify_user
    def _update_uvs(self):
        """
        Update eyes UVs from edit UVs duplicates.
        """
        self.controller.update_uvs()

    @decorators.notify_user
    def _toggle_edit_uvs(self, checked=False):
        """
        Create duplicates of eye geometries to edit UVs on first click and
re-inject new UVs back into the main geometries on second click.
        """
        LOGGER.info('Toggling button state...')
        if checked and self._active:
            self._edit_uvs()
        elif not checked and self._active:
            self._update_uvs()

    def set_current_eye_loc(self, eye_loc):
        """
        Update the current_eye_loc label along with its color if not empty
        """
        LOGGER.info('eye_mod_dialog.')
        text = str(eye_loc) if eye_loc is not None else ''
        self.current_eye_loc_label.setText(text)
        self.current_eye_loc_label.setStyleSheet(
            Style.get_style(text_color='green', font='bold'))

    def update_eye_loc_model(self):
        """
        Update the current_eye_loc model display
        """
        model_list = [
            '{}: {}'.format(a, b) for a, b
            in list(self.controller.eye_loc.safe_model.items())
        ]
        self.model_list_widget.addItems(model_list)

    def set_controller(self, controller):
        super(EyeModWidget, self).set_controller(controller)
        LOGGER.info('Setting controller {} to {}...'.format(controller, self))

        self.create_limb_button.subscribe(self.controller.create_eye_limb)
        self.create_meshes_button.subscribe(self.controller.create_eye_meshes)
        self.options.set_controller(controller)


class OptionsGroupBox(QtWidgets.QGroupBox):
    def __init__(self, *args, **kwargs):
        super(OptionsGroupBox, self).__init__('Create options', *args, **kwargs)
        self._controller = None

        self.setLayout(QtWidgets.QVBoxLayout())

        # Grid Layout ---------------------------------------------------------
        grid_layout = QtWidgets.QGridLayout()

        settings = (
            ['Side', combo_boxes.SidesComboBox],
            ['Naming Convention', combo_boxes.NamingConventionComboBox],
        )
        cbs = []
        for col, (name, cb) in enumerate(settings):
            label = QtWidgets.QLabel(name)
            label.setAlignment(QtCore.Qt.AlignCenter)
            grid_layout.addWidget(label, col, 0)
            cb = cb()
            grid_layout.addWidget(cb, col, 1)
            cbs.append(cb)
        self.side_cb, self.naming_cb = cbs
        # ---------------------------------------------------------------------

        # Center Tip Layout ---------------------------------------------------
        self.center_tip_group = QtWidgets.QGroupBox(
            'Specify Eye center and tip (optionnal)')
        self.center_tip_group.setCheckable(True)
        self.center_tip_group.setChecked(False)
        self.center_tip_group.setLayout(QtWidgets.QVBoxLayout())

        h_layout = QtWidgets.QHBoxLayout()
        self.center_field = holders.SmartHolder(
            icon='eye_center', label=None,
            item_type='Eye Center transform')
        self.tip_field = holders.SmartHolder(
            icon='eye_tip', label=None, item_type='Eye Tip transform')
        h_layout.addWidget(self.center_field)
        h_layout.addWidget(self.tip_field)
        self.center_tip_group.layout().addLayout(h_layout)

        self.layout().addLayout(grid_layout)
        self.layout().addWidget(self.center_tip_group)
        # ---------------------------------------------------------------------

    @property
    def controller(self):
        return self._controller

    @property
    def center(self):
        LOGGER.debug('Returning self.tip_field.get(): {}'.format(
            self.center_field.get()))
        return self.center_field.get()

    @property
    def tip(self):
        LOGGER.debug('Returning self.tip_field.get(): {}'.format(
            self.tip_field.get()))
        return self.tip_field.get()

    # @property
    # def naming_convention(self):
    #     LOGGER.debug('returning self.naming_cb.get(): {}'.format(
    #         self.naming_cb.get()))
    #     return self.naming_cb.get()
    naming_convention = ctrl_property('naming_convention')
    naming_convention_name = ctrl_property('naming_convention_name')

    # @property
    # def side(self):
    #     return self.side_cb.get()
    side = ctrl_property('side')

    selected_transforms = ctrl_property('selected_transforms')

    # @property
    # def selected_transforms(self):
    #     return selection.get_selected_transforms()

    def _update_naming_convention(self, naming_convention_name):
        """
        Update controller's naming_convention name
        :param naming_convention_name: naming convention name
        :type naming_convention_name: str
        :return:
        :rtype:
        """
        self.controller.set_naming_convention_name(naming_convention_name)
        LOGGER.info('self.naming_convention_name : {}'.format(
            self.naming_convention_name))
        LOGGER.info('self.naming_convention : {}'.format(
            self.naming_convention))

    def _update_side(self, side):
        """
        Updated controller's side
        :param side:
        :type side:
        :return:
        :rtype:
        """
        LOGGER.info('side : {}'.format(side))
        self.side = side
        LOGGER.info('self.side : {}'.format(self.side))

    def set_controller(self, controller):
        self._controller = controller
        self.side_cb.setCurrentText(self.side)
        LOGGER.info('self.naming_convention_name: {}'.format(
            self.naming_convention_name))
        LOGGER.info('self.naming_convention: {}'.format(self.naming_convention))
        self.naming_cb.setCurrentText(self.naming_convention_name)
        self.center_tip_group.toggled.connect(self.controller.set_items)
        self.naming_cb.currentIndexChanged[str].connect(
            self._update_naming_convention)
        self.side_cb.currentIndexChanged[str].connect(self._update_side)

    def set_items(self):
        self.center_field.set(self.center_item)
        self.tip_field.set(self.tip_item)
