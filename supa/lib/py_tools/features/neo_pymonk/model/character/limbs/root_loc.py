from .limb import limb_loc
from smks_core.utils.maya import pymel_tools


class RootLoc(limb_loc.LimbLoc):
    _transformClassID = 'root_loc'

    @property
    def char_name(self):
        return 'Pymonk'
        # return self.get_value()

    def get_graph_dict(self):
        """
        Get a hierarchy dict including data that the graph requires to draw
        any character limbs
        :return: a recursive dict including limb data and children data dict
        :rtype: dict
        """
        graph_dict = {}
        graph_dict['safe_model'] = str(self._safe_model.get())
        limb_loc_children = pm.listRelatives(self, type=limb_loc.LimbLoc)
        children_list = []
        if limb_loc_children:
            for child_loc in pm.listRelatives(self):
                children_list.append(child_loc.get_graph_dict())
            graph_dict['children'] = children_list
        return {self.name: graph_dict}


@pymel_tools.registrer_virtual_class(RootLoc)
def get_root_loc():
    transform = pymel_tools.get_virtual_instance_from_name('root', RootLoc)
    if not transform.getShapes():
        limb_loc.add_axes_locator_shape(transform)
    return transform


@pymel_tools.registrer_virtual_class(RootLoc)
def list_root_locs():
    """
    List all existing instances of CharLoc in the scene.
    This function needs to be decorated with registrer_virtual_class decorator.
    :return: All instances of CharLoc in the scene.
    :rtype: list
    """
    return pymel_tools.list_virtual_instances(RootLoc)


@pymel_tools.registrer_virtual_class(RootLoc)
def get_existing_root_loc(name):
    return pymel_tools.get_existing_virtual_instance(name, RootLoc)
