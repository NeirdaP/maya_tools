# Qt
from qtpy.QtCore import Qt
from qtpy.QtWidgets import (QVBoxLayout, QGridLayout, QHBoxLayout, QGroupBox,
                            QLabel, QListWidget)

# Core
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python.properties import ctrl_property

# Core - Qt
from smks_core.src.qt import decorators
from smks_core.src.qt.styles.utils import get_style
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon

# Core - Pymel
from smks_core.src.pymel.core.utils import create_eye_guide

# Pymonk
from pymonk.src.core.exceptions.builders import EditUvAlreadyActiveError

# Maya Tools
from maya_tools.src.lib.py_tools.base_mvc_pattern.view import BaseMVCWidget
from maya_tools.src.lib.py_tools.features.rig_eye.view.buttons import (
    EditUVsButton)

# Local Imports
from .options_group_box import OptionsGroupBox


class EyeModWidget(BaseMVCWidget):
    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._controller = None
        self._naming_convention_controller = None
        self._maya_controller = None

        self._active = True
        self.setLayout(QVBoxLayout())

        self.grid_layout = QGridLayout()

        self.main_layout = QVBoxLayout()

        self.icon = SmartIcon('eye')
        self.setWindowIcon(self.icon)

        self.create_limb_button = SmartButton(icon=SmartIcon('locator'))

        self.create_meshes_button = SmartButton(icon=self.icon)

        h_layout = QHBoxLayout()

        self.edit_uvs_button = EditUVsButton(self._toggle_edit_uvs)

        h_layout.addWidget(self.edit_uvs_button)

        self.main_layout.addWidget(self.create_limb_button)
        self.main_layout.addWidget(self.create_meshes_button)
        self.main_layout.addLayout(h_layout)

        # --------------------------------------------------------------------
        model_layout = QVBoxLayout()

        self.options = OptionsGroupBox()

        self.eye_loc_group_box = QGroupBox('Current Eye Locator')

        model_layout.addWidget(self.options)
        # model_layout.addWidget(self.eye_loc_group_box)

        # eye_loc_layout ------------------------------------------------------
        eye_loc_layout = QVBoxLayout()

        self.eye_loc_group_box.setLayout(eye_loc_layout)

        self.current_eye_loc_label = QLabel('')

        self.current_eye_loc_label.setAlignment(Qt.AlignCenter)

        self.model_list_widget = QListWidget()

        eye_loc_layout.addWidget(self.current_eye_loc_label)
        eye_loc_layout.addWidget(self.model_list_widget)
        # --------------------------------------------------------------------

        self.grid_layout.addLayout(self.main_layout, 0, 0)
        self.grid_layout.addLayout(model_layout, 0, 1)

        self.layout().addLayout(self.grid_layout)

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def maya_controller(self):
        return self.controller.maya_facade

    @property
    def naming_convention_controller(self):
        return self.controller.naming_convention_controller

    center = ctrl_property('center')
    tip = ctrl_property('tip')
    ui_naming_convention = ctrl_property('ui_naming_convention')
    ui_side = ctrl_property('ui_side')
    edit_uv_duplicates = ctrl_property('edit_uv_duplicates')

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

    @decorators.show_error_dialog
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

    @decorators.show_error_dialog
    def _update_uvs(self):
        """
        Update eyes UVs from edit UVs duplicates.
        """
        self.controller.update_uvs()

    @decorators.show_error_dialog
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
        self.current_eye_loc_label.setStyleSheet(get_style(text_color='green',
                                                           font='bold'))

    def update_eye_loc_model(self):
        """
        Update the current_eye_loc models display
        """
        model_list = [f'{a}: {b}' for a, b
                      in list(self.controller.pymel_limb.safe_model.items())]
        self.model_list_widget.addItems(model_list)

    def set_controller(self, controller):
        super(EyeModWidget, self).set_controller(controller)
        LOGGER.info(f'Setting controller {controller} to {self}...')

        LOGGER.info(f'subscribing to self.controller.create_eye...')
        self.create_limb_button.subscribe(self.controller.create_eye)
        # try:
        #     raise RuntimeError('TMP')
        # except:
        #     import traceback
        #     traceback.print_exc()
        self.create_meshes_button.subscribe(create_eye_guide)
        self.options.set_controller(controller)
