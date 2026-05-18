# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python.properties import model_property

# Core - Maya - Rigging
from smks_core.src.maya.rigging.facial.create import base_rig, shape_network
from smks_core.src.maya.rigging.selection_sets import create_set

# Core - Pipe
from smks_core.src.pipe.constants import (RESULTS_SET_NAME,
                                          HEAD_CHILDREN_SET_NAME,
                                          HIDE_SET_NAME)

# Core - Tests
from smks_core.other_tests import test_facial_scene

# Core - Pymel
from smks_core.src.pymel.core.nodes.dag.blendshape_utils import (
    add_input_blendshape)

# Core - Qt
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.dialogs.info_dialog import InfoDialog
from smks_core.src.qt.observer_pattern import connect_signals_to_slots

# Third party
from maya_tools.src.third_party.max_scripts.modrig_duplicate import (
    for_rig_naming)
from maya_tools.src.third_party.max_scripts.rivet_tool import Facial_Tool

# Local Imports
from .facial_panel_model import FacialPanelModel
from .facial_maya_widget import FacialMayaWidget


class FacialPanelController:
    def __init__(self, model: FacialPanelModel, view: FacialMayaWidget):
        self._model = model
        self._view = view
        # self.view.set_controller(self)

        self.view.show()

        signal_to_slot_dict = {
            view.create_base_rig_clicked: self.create_base_rig,
            view.create_shape_network_clicked: self.create_shape_network,
            # view.modrig_duplicate_clicked: self.modrig_duplicate,
            # view.rivet_tool_clicked: self.rivet_tool,
            view.add_to_results_set_clicked: self.add_to_results_set,
            view.add_to_head_children_set_clicked:
                self.add_to_head_children_set,
            view.add_to_hide_set_clicked: self.add_to_hide_set,
            view.check_scene_clicked: self.check_scene,
            view.add_to_results_set_state_changed:
                self.add_to_results_set_check_box_changed,
            view.add_to_head_children_set_state_changed:
                self.add_to_head_children_set_check_box_changed,
            view.add_to_hide_set_state_changed:
                self.add_to_hide_set_check_box_changed,
        }
        connect_signals_to_slots(signal_to_slot_dict)

    target_geo = model_property('target_geo')
    base_geo = model_property('base_geo')
    front_of_chain = model_property('front_of_chain')
    prefix = model_property('prefix')
    topology_check = model_property('topology_check')
    naming_convention = model_property('naming_convention')

    @property
    def view(self):
        return self._view

    @property
    def model(self):
        return self._model

    replace_result_set = model_property('replace_result_set', None)
    replace_head_children_set = model_property('replace_head_children_set',
                                               None)
    replace_hide_set = model_property('replace_hide_set', None)

    def add_input_blendshape(self):
        """
        Add input blendshape.
        :return:
        :rtype:
        """
        print('Bob')
        add_input_blendshape(target_geo=self.target_geo,
                             base_geo=self.base_geo,
                             front_of_chain=self.front_of_chain,
                             prefix=self.prefix,
                             topology_check=self.topology_check,
                             naming_convention=self.naming_convention)

    @property
    def geometry(self):
        import pymel.core as pm
        return pm.ls(sl=True, type='transform')[0]

    @staticmethod
    def create_base_rig():
        base_rig()

    def create_shape_network(self):
        shape_network(self.geometry)

    @staticmethod
    def modrig_duplicate():
        for_rig_naming()

    @staticmethod
    def rivet_tool():
        facial_t = Facial_Tool()
        facial_t.Facial_tool_w()

    @show_error_dialog
    def check_scene(self):
        success_message = test_facial_scene.run()
        dialog = InfoDialog(success_message)
        dialog.exec_()

    def add_to_results_set(self):
        """
        Add To Result Set.

        Add selected items to the result set which should contain any
        final geometry that should affect the main models as blendshapes
        (head, eyebrows, eyelids, etc...)
        Their name should follow that pattern:
        - head_result_bs -> head_msh or body_msh
        - eyebrows_result_bs -> eyebrows_msh
        - lidHigh_result_bs -> lidHigh_msh
        """
        set_members = self.selected_items
        result_set = create_set(
            set_members, set_name=RESULTS_SET_NAME,
            fill_existing=True,
            delete_old=self.model.replace_result_set)
        LOGGER.debug(f'Updated result_set: {result_set}')

    def add_to_head_children_set(self):
        """
        Add To Head Children Set.

        This set must contain the root item to be parented to the
        head controller.
        """
        set_members = self.selected_items
        head_children_set = create_set(
            set_members, set_name=HEAD_CHILDREN_SET_NAME, fill_existing=True,
            delete_old=self.model.replace_head_children_set)
        LOGGER.debug(f'Updated head_children_set: {head_children_set}')

    def add_to_hide_set(self):
        """
        Add To Hide Set.

        This set must contain the root items whose the entire hierarchy should
        be hidden during animation process.
        """
        set_members = self.selected_items
        head_children_set = create_set(
            set_members, set_name=HIDE_SET_NAME,
            fill_existing=True,
            delete_old=self.model.replace_head_children_set)
        LOGGER.debug(f'Updated head_children_set: {head_children_set}')

    def add_to_results_set_check_box_changed(self, state):
        if state > 0:
            self.model.replace_result_set = True
        else:
            self.model.replace_result_set = False
        LOGGER.debug(f'self.model.replace_result_set: '
                     f'{self.model.replace_result_set}')

    def add_to_head_children_set_check_box_changed(self, state):
        if state > 0:
            self.model.replace_head_children_set = True
        else:
            self.model.replace_head_children_set = False
        LOGGER.debug(f'self.model.replace_head_children_set: '
                     f'{self.model.replace_head_children_set}')

    def add_to_hide_set_check_box_changed(self, state):
        if state > 0:
            self.model.replace_hide_set = True
        else:
            self.model.replace_hide_set = False
        LOGGER.debug(f'self.model.replace_hide_set: '
                     f'{self.model.replace_hide_set}')
