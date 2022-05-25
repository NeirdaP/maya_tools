import maya.cmds as cmds
import pymel.core as pm
from pymel.internal.factories import virtualClasses
from smks_core.utils.maya import pymel_tools
from smks_core.logging import LOGGER, Indent
from smks_core.rigging.create import shape
from smks_core.rigging import rig_tools
from smks_core.rigging import create


class LimbLoc(pymel_tools.CustomPymelJoint):
    """
    Pymel Virtual Instance that hold every important information concerning
    the building functions of a limb. Also stores the Graph 2d direction and
    position of the Limb
    """

    # LimbLoc specific
    _jointClassID = 'limb_loc'

    # Duplicated from AbstractModelLoc
    _registered_models = ['_{}_model'.format(_) for _ in ('safe', 'type')]

    _elements = [
        'guides',
        'guide_system_nodes',
        'controllers',
        'skin_joints',
        'system_nodes'
    ]

    #  __             __   __            ___ ___       __   __   __
    # /  ` |     /\  /__` /__`     |\/| |__   |  |__| /  \ |  \ /__`
    # \__, |___ /~~\ .__/ .__/     |  | |___  |  |  | \__/ |__/ .__/
    @classmethod
    def _postCreateVirtual(cls, new_node, **kwargs):
        """
        Mimics ModelLoc's _postCreateVirtual and add more attributes
        :param new_node: New Virtual Instance node
        :type new_node: LimbLoc
        :param kwargs: keyword arguments to be passed on to the Pymel creation
        :type kwargs: dict
        """
        # CustomPymelJoint ID attribute creation
        new_node.addAttr(cls._jointClassID, at='bool', dv=True)
        new_node.setAttr(cls._jointClassID, lock=True)

        # Global index to identify and rename limb_locs if name clashes
        new_node.addAttr('global_index', attributeType='long')

        # Core Limb Loc Attributes
        new_node.addAttr('limb_type', dataType="string")
        new_node.addAttr('increment', attributeType='long')
        new_node.addAttr('segments', attributeType='long',
                         hasMinValue=True, minValue=1)

        # 2D Graph Attributes
        gp = 'graph_position'
        new_node.addAttr(gp, attributeType='double2')
        new_node.addAttr('{}_x'.format(gp), attributeType='double', parent=gp)
        new_node.addAttr('{}_y'.format(gp), attributeType='double', parent=gp)

        gd = 'graph_direction'
        new_node.addAttr(gd, attributeType='double2')
        new_node.addAttr('{}_x'.format(gd), attributeType='double', parent=gd)
        new_node.addAttr('{}_y'.format(gd), attributeType='double', parent=gd)

        new_node.addAttr('color', dataType="string")
        new_node.attr('color').set('green')

        # Create attribute to connect created items like Guides, Controllers
        # et Skin Joints later on
        for element in cls._elements:
            print 'element'
            print element
            new_node.addAttr(element, multi=True)

        # Model Loc-like data dict attributes to store any value that
        # would not belong in the previous attributes
        for attr_name in cls._registered_models:
            new_node.addAttr(attr_name, dataType="string")
            new_node.attr(attr_name).set('{}')

    def add_axes_locator_shape(self):
        """
        Create and parent a triple coloured locator shape to given transform
        :param transform: transform that will be parent of the new shapes
        :type transform: pymel.core.nt.Transform
        :return: new shapes
        :rtype: list
        """
        return shape.create_axes_locator_shape(self)

    def set_limb_type(self, new_type, character_name=None):
        self.limb_type.set(new_type)
        if new_type == 'root':
            self.add_axes_locator_shape()
            if not character_name:
                raise NameError('LimbLoc of type root requires a '
                                'character_name')
            self.set_character_name(character_name)

    def set_side(self, side_name):
        if side_name is None:
            side_name = 'None'
        side_index = self.side.getEnums().get(side_name)
        self.attr('side').set(side_index)

    def set_character_name(self, character_name,
                           char_name_attr='character_name', indent=0):
        ind = Indent(indent)
        LOGGER.info('{}Setting character_name on limb_loc {}...'.format(
            ind.nt(), self))
        if self.limb_type.get() != 'root':
            raise TypeError(
                'Expected a \'root\', got {}. Character name can only be set on'
                'LimbLocs of type \'root\''.format(self.limb_type.get()))
        self.addAttr(char_name_attr, dataType="string")
        self.attr(char_name_attr).set(character_name)
        LOGGER.info('{}character_name: {}'.format(
            ind.nt(1), self.character_name.get()))

    def initialize(self, type, side=None, character_name=None):
        """
        Set limb_type and optional side and character_name (in case of a root)
        :param type: type name
        :type type: str, unicode
        :param side: side name
        :type side: str, unicode
        :param character_name: name of the character, is type is 'root',
            optional
        :type character_name: str, unicode
        """
        self.set_limb_type(type, character_name=character_name)
        self.set_side(side)
        LOGGER.info('Initialized {}'.format(self))

    def get_side_name(self):
        """
        Return Enum label associated with current side enum index
        :return: Side Name (Left, Right, Center, None)
        :rtype: str, unicode or None
        """
        enum_dict = self.side.getEnums()
        current_index = self.side.get()
        side_name = enum_dict.get(current_index)
        return side_name if side_name != 'None' else None

    # def get_type_name(self):
    #     """
    #     Return Enum label associated with current type enum index
    #     :return: Type Name (Root, Hip, Knee, Foot, etc...)
    #     :rtype: str, unicode or None
    #     """
    #     type_name = self.type.getEnums().get(self.type.get())
    #     if type_name == 'Other':
    #         return self.otherType.get()
    #     else:
    #         return type_name if type_name != 'None' else None

    def get_children(self):
        return pm.listRelatives(self, type=LimbLoc)

    def get_guides(self):
        return pm.listConnections(self.guides, d=True, s=False)

    def get_guide_system_nodes(self):
        return pm.listConnections(self.guide_system_nodes, d=True, s=False)

    def get_controllers(self):
        return pm.listConnections(self.controllers, d=True, s=False)

    def get_skin_joints(self):
        return pm.listConnections(self.skin_joints, d=True, s=False)

    def get_system_nodes(self):
        return pm.listConnections(self.system_nodes, d=True, s=False)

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

    def get_graph_info(self):
        color = self.color.get()
        label = self.nodeName().capitalize()
        return color, label

    def add_and_link_limb_loc_attribute(self, maya_node_name, type):
        """
        Create an attribute 'limb_loc_boolean' to the maya node and link it to the right parameter of the limb loc
        depending on the type.
        :type maya_node_name: string
        :type type: string
        """
        if is_valid_type(type):
            index = len(cmds.getAttr(self.name() + '.' + type)[0])
            if cmds.attributeQuery('limb_loc_boolean', node=maya_node_name, ex=True) == False:
                cmds.addAttr(maya_node_name, longName='limb_loc_boolean', attributeType='bool')
            cmds.connectAttr(self.name() + '.' + type + '[' + str(index) + ']', maya_node_name + '.limb_loc_boolean')

    def get_limb_loc_connections(self, type):
        """
        Get all the nodes connected to the limb loc on a certain attribute defined by type
        :return: list of maya nodes
        """
        if is_valid_type(type):
            return cmds.listConnections(self.name() + '.' + type, d=True, s=False)

    def get_all_connections(self):
        """
        Get all the nodes connected to the limb loc
        :return: list of maya nodes
        """
        list_type = ['guides', 'controllers', 'skin_joints', 'system_nodes']
        connections_dict = {}
        for type in list_type:
            connections_dict[type] = self.get_limb_loc_connections(type)
        return connections_dict

    def reset_multiattr(self, type):
        """
        reset an attribute from a limb loc. Deletes all the connections and reset the list
        :param type: string
        """
        cmds.deleteAttr(self.name(), at=type)
        cmds.addAttr(self.name(), longName=type, multi=True)

    def guide_to_limb(self):
        """
        create a basic limb from one or multiple guides linked to the limb_loc. This uses parent constraints so it's more
        useful for body limbs.
        """

        # reset attributes or else they will keep they length even if they're not connected to nodes anymore
        self.reset_multiattr('skin_joints')
        self.reset_multiattr('controllers')
        self.reset_multiattr('system_nodes')

        # get the guide nodes
        guide_list = self.get_limb_loc_connections( 'guides')

        previous_jnt = None
        previous_ctrl = None

        # create and place the joints on the guides positions and parent them depending on the guide order
        for guide in guide_list:
            cmds.select(None)
            jnt_name = guide.replace('_guide', '_skin')
            cmds.joint(n=jnt_name)
            cmds.matchTransform(jnt_name, guide)
            self.add_and_link_limb_loc_attribute(jnt_name, 'skin_joints')
            if (previous_jnt != None):
                cmds.parent(jnt_name, previous_jnt)
            previous_jnt = jnt_name

        # reorient the joints
        cmds.joint(self.get_limb_loc_connections('skin_joints')[0],
                   edit=True, oj='xzy', sao='zup', ch=True, zso=True)
        length = len(cmds.getAttr(self.name() + '.skin_joints')[0]) - 1
        cmds.setAttr(str(self.get_limb_loc_connections('skin_joints')[length]) + '.jo', 0, 0, 0,
                     type="double3")

        joint_list = self.get_limb_loc_connections('skin_joints')

        # create the controllers on the joints positions, parent them the same way and constraint the joints to them
        for joint in joint_list:
            ctrl_name = joint.replace('_skin', '_anim')
            cmds.circle(n=ctrl_name)
            cmds.matchTransform(ctrl_name, joint)
            self.add_and_link_limb_loc_attribute(ctrl_name, 'controllers')
            if (previous_ctrl != None):
                cmds.parent(ctrl_name, previous_ctrl)
            previous_ctrl = ctrl_name
            cmds.parentConstraint(ctrl_name, joint)

    def guide_to_facial_limb(self):
        """
        Create a default facial limb (joint, skin ctrl, bs ctrl) depending on the first guide of the limb loc
        """

        if len(cmds.getAttr(self.name() + '.guides')[0]) > 1:
            LOGGER.warning('a facial limb should not have more than one guide yet')

        # reset attributes or else they will keep they length even if they're not connected to nodes anymore
        self.reset_multiattr('skin_joints')
        self.reset_multiattr('controllers')
        self.reset_multiattr('system_nodes')

        # get the guide nodes
        guide = self.get_limb_loc_connections('guides')[0]

        # create and place the jointson the guide position
        cmds.select(None)
        jnt_name = guide.replace('_guide', '_skin')
        cmds.joint(n=jnt_name)
        cmds.matchTransform(jnt_name, guide)

        # create the controller on the joint position
        ctrl_name = jnt_name.replace('_skin', '')
        create.controller(core_name=ctrl_name, shape_preset='Square')
        ctrl_name = str(ctrl_name) + '_anim'
        cmds.matchTransform(ctrl_name, guide)

        # create the blendshape controller on the joint position and apply all the parameters and constraints we want
        ctrl_bs_name = jnt_name.replace('_skin', 'bs')
        self.create_bs_ctrl(ctrl_bs_name)
        ctrl_bs_name = str(ctrl_bs_name) + '_anim'
        cmds.matchTransform(ctrl_bs_name, guide)
        ctrl_bs = pm.ls(ctrl_bs_name)[0]
        rig_tools.add_cancel_null(ctrl_bs)
        cmds.transformLimits(ctrl_bs_name, etx=(True, True), ety=(True, True), etz=(True, True))

        ctrl = pm.ls(ctrl_name)[0]
        jnt = pm.ls(jnt_name)[0]

        self.connect_new_limbs(jnt_name, ctrl_name, jnt, ctrl)
        self.add_and_link_limb_loc_attribute(ctrl_bs_name, 'controllers')

    def create_bs_ctrl(self, ctrl_name):
        """
        create a bs ctrl with the shape depending on the typy of limb
        :param ctrl_name: string
        """
        type = cmds.getAttr(self.name() + '.limb_type')

        if type == 'mouth':
            create.controller(core_name=ctrl_name, shape_preset='Arrow4')
        elif type == 'brow':
            create.controller(core_name=ctrl_name, shape_preset='Brow')
        elif type == 'cheek':
            create.controller(core_name=ctrl_name, shape_preset='Circle')
        else:
            create.controller(core_name=ctrl_name, shape_preset='SenzuBean')

    def mirror_limb(self):
        """
        Mirror a facial limb by getting the left limb, duplicate it, mirror it on the right side, apply
        the right constraints and link all the new nodes to the limb loc.
        """
        l_joint_name = self.get_limb_loc_connections('skin_joints')[0]
        if not l_joint_name.startswith('l_'):
            types = ['controllers', 'skin_joints', 'system_nodes']
            for type in types:
                for element in self.get_limb_loc_connections(type):
                    cmds.rename( element, 'l_' + element )

        l_joint_name = 'l_' + l_joint_name
        l_ctrl_name = self.get_limb_loc_connections('controllers')[0]
        l_ctrl_bs_name = self.get_limb_loc_connections('controllers')[1]

        r_joint_name = l_joint_name.replace('l_', 'r_')
        r_ctrl_name = l_ctrl_name.replace('l_', 'r_')
        r_ctrl_bs_name = l_ctrl_bs_name.replace('l_', 'r_')
        jnt_tmp_grp_name = r_joint_name.replace('_skin', '_skin_tmp_grp')
        ctrl_tmp_grp_name = r_ctrl_name.replace('_anim', '_anim_tmp_grp')
        ctrl_bs_tmp_grp_name = r_ctrl_bs_name.replace('_anim', '_anim_tmp_grp')

        mirror_element(l_joint_name, r_joint_name, jnt_tmp_grp_name)
        mirror_element(l_ctrl_name, r_ctrl_name, ctrl_tmp_grp_name)
        mirror_element(l_ctrl_bs_name, r_ctrl_bs_name, ctrl_bs_tmp_grp_name)

        ctrl = pm.ls(r_ctrl_name)[0]
        jnt = pm.ls(r_joint_name)[0]

        self.connect_new_limbs(r_joint_name, r_ctrl_name, jnt, ctrl)

        cmds.parent(cmds.listRelatives(jnt_tmp_grp_name)[0], w=True)
        cmds.delete(jnt_tmp_grp_name)
        cmds.parent(cmds.listRelatives(ctrl_tmp_grp_name)[0], w=True)
        cmds.delete(ctrl_tmp_grp_name)

        ctrlbs = pm.ls(r_ctrl_bs_name)[0]
        rig_tools.add_cancel_null(ctrlbs)

        base_bs_name = ctrlbs.replace('_anim', '')
        self.link_null_nodes(base_bs_name)

        cmds.parent(cmds.listRelatives(ctrl_bs_tmp_grp_name)[0], w=True)
        cmds.delete(ctrl_bs_tmp_grp_name)

        cmds.transformLimits(r_ctrl_bs_name, etx=(True, True), ety=(True, True), etz=(True, True))

    def connect_new_limbs(self, joint_name, ctrl_name, jnt, ctrl):
        """
        Is used when a new limb is created : apply cancel null and link the new nodes to the limb loc
        :param joint_name: string
        :param ctrl_name: string
        :param jnt: pymel instance
        :param ctrl: pymel instance
        """
        rig_tools.add_cancel_null(ctrl)
        rig_tools.connect_items(jnt, jnt.shortName(), ctrl)

        self.add_and_link_limb_loc_attribute(joint_name, 'skin_joints')
        self.add_and_link_limb_loc_attribute(ctrl_name, 'controllers')

        base_name = ctrl.replace('_anim', '')
        self.link_null_nodes(base_name)

    def link_null_nodes(self, base_name):
        """
        link all new null nodes to the limb loc
        :param base_name: string
        """
        for null_node in pm.ls(base_name + '*_null'):
            self.add_and_link_limb_loc_attribute(str(null_node), 'system_nodes')


virtualClasses.register(LimbLoc, nameRequired=False)


def get_limb_loc(name):
    return pymel_tools.get_virtual_instance_from_name(name, LimbLoc)


def get_limb_loc_from_name(name):
    """
    Return a root_loc instance if it holds the required name
    :param name: limb name awaited to be stored in root_loc attribute
    :type name: str, unicode
    :return: RootLoc instance associated with character_name
    :rtype: RootLoc
    """
    limb_locs = list_limb_locs()
    for limb_loc in limb_locs:
        if limb_loc.name() == name:
            return limb_loc


# # @pymel_tools.register_virtual_class(LimbLoc)
# def create_new_limb_loc(name):
#     """
#     OBSOLETE, please use get_limb_loc_from_name function from now on.
#     Create a new LimbLoc Pymel instance using
#     create_new_unique_virtual_instance() function.
#     This function needs to be decorated with register_virtual_class decorator.
#     :return: new LimbLoc instance
#     :rtype: LimbLoc
#     """
#     new_limb_loc = pymel_tools.create_new_unique_virtual_instance(name, LimbLoc)
#     new_limb_loc.set_value('position', [0,0,0])
#     new_limb_loc.set_value('direction', [0,0,0])
#     new_limb_loc.set_value('type', '')
#     new_limb_loc.set_value('color', '')
#     new_limb_loc.set_value('direction', [0, 0, 0])
#
#     cmds.addAttr(name, longName='guides', multi=True)
#     cmds.addAttr(name, longName='guides_additional_nodes', multi=True)
#     cmds.addAttr(name, longName='controllers', multi=True)
#     cmds.addAttr(name, longName='skin_joints', multi=True)
#     cmds.addAttr(name, longName='system_nodes', multi=True)
#
#     return new_limb_loc


# @pymel_tools.register_virtual_class(LimbLoc)
def list_limb_locs():
    """
    List all existing instances of CharLoc in the scene.
    This function needs to be decorated with registrer_virtual_class decorator.
    :return: All instances of CharLoc in the scene.
    :rtype: list
    """
    return pymel_tools.list_virtual_instances(LimbLoc)


def list_root_locs():
    root_locs = []
    for limb_loc in list_limb_locs():
        if limb_loc.limb_type.get() == 'root':
            root_locs.append(limb_loc)
    return root_locs


def is_valid_type(type):
    """
    Check if the type exist in the list of possible types
    :param type: string
    :return: boolean
    """
    if type not in LimbLoc._elements:
        LOGGER.info('type : {}, is not a valid type'.format(type))
        return False
    else:
        return True


def limb_loc_hierarchy_to_dict(limb_loc_name):
    """
    turn the maya hierarchy from the limb_loc into a dict that will include the values in the safe model (obsolete ?)
    and it's children
    :param limb_loc_name: string
    :return: dict
    """
    hierarchy_dict = {}
    hierarchy_dict['safe_model'] = str(cmds.getAttr(limb_loc_name + '._safe_model'))
    if pm.listRelatives(limb_loc_name, type=pm.nt.Transform) == []:
        hierarchy_dict['children'] = []
    else:
        children_dict = {}
        for child_loc in pm.listRelatives(limb_loc_name, type=pm.nt.Transform):
            #recursive function to get all the informations from the children
            children_dict[str(child_loc)] = limb_loc_hierarchy_to_dict(str(child_loc))
        hierarchy_dict['children'] = children_dict
    return hierarchy_dict


def mirror_element(l_name, r_name, tmp_grp_name):
    """
    Mirror an element by duplicating it and putting it in a group with scale X -1
    :param l_name: string
    :param r_name: string
    :param tmp_grp_name: string
    :return:
    """
    cmds.duplicate(l_name, n=r_name)
    cmds.transformLimits(r_name, etx=(False, False), ety=(False, False), etz=(False, False))
    cmds.group(n=tmp_grp_name, em=True)
    cmds.parent(r_name, tmp_grp_name)
    cmds.setAttr(tmp_grp_name + '.scaleX', -1)