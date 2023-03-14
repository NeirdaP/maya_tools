from smks_core.logging import LOGGER

from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION_NAME

from smks_core.utils.python.dict_tools import get_dict_key_from_value
from smks_core.utils.python.properties import model_property

from smks_core.rigging.pymonk.maya_limb.pymel_limb_controller import \
    PymelLimbController

from supa.lib.py_tools.pattern_templates.abstract_mvc_package.controllers\
    .maya_mvc_controller import MayaMVCController


class ModelController(MayaMVCController):
    """
    Hold every method to deal with the Pymonk view model:
     - stored graph nodes
     - pymel limb from hovered graph node
    """
    def __init__(self, model):
        super(ModelController, self).__init__(model=model)

    ui_side = model_property('ui_side', 'center')
    ui_naming_convention_name = model_property(
        'ui_naming_convention_name', DEFAULT_NAMING_CONVENTION_NAME)

    # # set methods
    # def set_target_pymel_limbs(self, pymel_limbs):
    #     self.model.set_target_pymel_limbs(pymel_limbs)
    #
    # def set_user_segments(self, segments):
    #     self.model.user_segments = segments
    #
    # def set_user_ik_fk(self, ik_fk):
    #     LOGGER.info('controller set_user_ik_fk')
    #     self.model.user_ik_fk = ik_fk
    #
    # def set_user_orient_switch(self, orient_switch):
    #     self.model.user_orient_switch = orient_switch

    # # add/remove methods
    # def add_hovered_graph_node(self, item):
    #     """
    #     Allow graph_nodes to declare themselves everytime they are hovered by
    #     the mouse.
    #     :param item:
    #     :type item:
    #     """
    #     self.model.limbs.add_hovered_graph_node(item)

    # def remove_hovered_graph_node(self, item):
    #     """
    #     Allow graph_nodes to declare that they are no longer hovered by the
    #     mouse.
    #     :param item:
    #     :type item:
    #     """
    #     self.model.limbs.remove_hovered_graph_node(item)
