from .limb import limb_loc
from smks_core.utils.maya import pymel_tools


class RootLoc(limb_loc.LimbLoc):
    _transformClassID = 'root_loc'

    #  __             __   __            ___ ___       __   __   __
    # /  ` |     /\  /__` /__`     |\/| |__   |  |__| /  \ |  \ /__`
    # \__, |___ /~~\ .__/ .__/     |  | |___  |  |  | \__/ |__/ .__/
    @classmethod
    def _postCreateVirtual(cls, new_node, **kwargs):
        """
        Method the overrides ModelLoc's and add mode attributes thant the
        original method from AbstractModelLoc
        :param new_node: New Virtual Instance node
        :type new_node: LimbLoc
        :param kwargs: keyword arguments to be passed on to the Pymel creation
        :type kwargs: dict
        """
        # Model Loc ID attribute redefinition
        new_node.addAttr(cls._transformClassID, at='bool', dv=True)
        new_node.setAttr(cls._transformClassID, lock=True)

        # Core Limb Loc Attributes
        new_node.addAttr('limb_type', dataType="string")
        new_node.addAttr('character_name', dataType="string")

        # Model Loc data dict attributes
        for attr_name in cls._registered_models:
            new_node.addAttr(attr_name, dataType="string")
            new_node.attr(attr_name).set('{}')

        # Other Limb Loc Attributes
        gp = 'graph_position'
        new_node.addAttr(gp, attributeType='double2')
        new_node.addAttr('{}_x'.format(gp), attributeType='double', parent=gp)
        new_node.addAttr('{}_y'.format(gp), attributeType='double', parent=gp)

        gd = 'graph_direction'
        new_node.addAttr(gd, attributeType='double2')
        new_node.addAttr('{}_x'.format(gd), attributeType='double', parent=gd)
        new_node.addAttr('{}_y'.format(gd), attributeType='double', parent=gd)

        for element in cls._elements:
            new_node.addAttr(element, multi=True)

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
def get_root_loc(character_name=None):
    transform = pymel_tools.get_virtual_instance_from_name('root',
                                                           RootLoc)

    if not transform.getShapes():
        if not character_name:
            raise NameError('Expected a character_name, got {}'.format(
                character_name))
        transform.limb_type.set('root')
        transform.character_name.set(character_name)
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
