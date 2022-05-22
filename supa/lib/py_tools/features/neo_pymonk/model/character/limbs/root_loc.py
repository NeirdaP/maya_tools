from .limb import limb_loc
from smks_core.utils.maya import pymel_tools
from pymel.internal.factories import virtualClasses
import pymel.core as pm


class RootLoc(limb_loc.LimbLoc):
    _jointClassID = 'root_loc'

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
        new_node.addAttr(cls._jointClassID, at='bool', dv=True)
        new_node.setAttr(cls._jointClassID, lock=True)

        new_node.addAttr('global_index', attributeType='long')

        # Core Limb Loc Attributes
        new_node.addAttr('limb_type', dataType="string")
        new_node.addAttr('character_name', dataType="string")
        new_node.addAttr('increment', attributeType='long')
        new_node.addAttr('segments', attributeType='long',
                         hasMinValue=True, minValue=1, dv=1)

        # # Model Loc data dict attributes
        # for attr_name in cls._registered_models:
        #     new_node.addAttr(attr_name, dataType="string")
        #     new_node.attr(attr_name).set('{}')

        new_node.addAttr('color', dataType="string")
        new_node.attr('color').set('green')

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

        new_node.addAttr('initialized', at='bool', dv=True)
        new_node.setAttr('initialized', lock=True)

    @property
    def char_name(self):
        return 'Pymonk'
        # return self.get_value()

    def get_children(self):
        return pm.listRelatives(self, type=limb_loc.LimbLoc)

    def get_graph_dict(self):
        """
        Get a hierarchy dict including data that the graph requires to draw
        any character limbs
        :return: a recursive dict including limb data and children data dict
        :rtype: dict
        """
        graph_dict = {}

        # graph_dict['safe_model'] = str(self._safe_model.get())
        graph_dict['limb_loc'] = self
        graph_dict['label'] = self.name().capitalize()
        graph_dict['position'] = self.graph_position.get()
        graph_dict['direction'] = self.graph_direction.get()
        graph_dict['color'] = self.color.get()

        limb_loc_children = self.get_children()
        children_list = []
        if limb_loc_children:
            for child_loc in limb_loc_children:
                children_list.append(child_loc.get_graph_dict())
            graph_dict['children'] = children_list
        return {self.character_name: graph_dict}


virtualClasses.register(RootLoc, nameRequired=False)


def _init_new_root_loc(root_loc, character_name):
    if root_loc.getShapes():
        raise RuntimeError('Given transform {} already has shapes and '
                           'seems to be initialized.'.format(root_loc.name()))
    if not character_name:
        raise NameError('Expected a character_name, got {}'.format(
            character_name))
    root_loc.limb_type.set('root')
    root_loc.character_name.set(character_name)
    limb_loc.add_axes_locator_shape(root_loc)
    root_loc.setAttr('initialized', lock=False)
    root_loc.initialized.set(True)
    root_loc.setAttr('initialized', lock=True)


# @pymel_tools.register_virtual_class(RootLoc)
def get_root_loc(character_name=None):
    """
    Return an already existing or a new RootLoc instance
    :param character_name:
    :type character_name:
    :return: Pymel VirtualClass RootLoc instance
    :rtype: RootLoc
    """
    transform = pymel_tools.get_virtual_instance_from_name('root', RootLoc)

    if not transform.getShapes():
        # If returned transform has no shapes, then it means the RootLoc has
        # just been created, so we need to add some shapes to it and set some
        # attributes.
        _init_new_root_loc(transform, character_name)

    return transform


# @pymel_tools.register_virtual_class(RootLoc)
def get_root_loc_from_char_name(char_name):
    """
    Return a root_loc instance if it holds the required char_name
    :param char_name: character name awaited to be stored in root_loc attribute
    :type char_name: str, unicode
    :return: RootLoc instance associated with character_name
    :rtype: RootLoc
    """
    root_locs = list_root_locs()
    for root_loc in root_locs:
        if root_loc.character_name.get() == char_name:
            return root_loc


# @pymel_tools.register_virtual_class(RootLoc)
def list_root_locs():
    """
    List all existing instances of CharLoc in the scene.
    This function needs to be decorated with registrer_virtual_class decorator.
    :return: All instances of CharLoc in the scene.
    :rtype: list
    """
    return pymel_tools.list_virtual_instances(RootLoc)

