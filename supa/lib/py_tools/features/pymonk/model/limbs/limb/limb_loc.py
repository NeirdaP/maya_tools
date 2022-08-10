import maya.cmds as cmds
import pymel.core as pm
from pymel.internal.factories import virtualClasses
from smks_core.utils.maya import pymel_tools
from smks_core.logging import LOGGER, Indent
from smks_core.rigging.create import shape
from smks_core.rigging import rig_tools
from smks_core.rigging import create
from smks_core.utils.maya import display
from smks_core.utils.maya import xforms
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from .maya_tools import get_joint_type_index

ROOT_GRP = 'bodyTemplate_root_grp'
SUFFIX_GRP = '_grp'
SUFFIX_GUIDE = '_guide'
SUFFIX_LOC = '_loc'
LOC_GRP = 'loc_grp'
GUIDES_GRP = 'guides_grp'
SYSTEM_GRP = 'system_grp'
RADIUS = 0.8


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
    _graph_offsets = {
        'root': [0, 0],
        'cog': [0, -80],
        'spine': [0, -80],
        'clavicle': [40, -40],
        'arm': [40, 0],
        'leg': [40, 40],
    }

    BODY_LIMB_TYPES = (
        'root',
        'cog',
        'spine',
        'neck',
        'head',
        'clavicle',
        'arm',
        'hand',
        'leg',
        'foot',
        'other_body',
    )

    FACIAL_LIMB_TYPES = (
        'facial_root',
        'mouth',
        'corner',
        'nose',
        'nostril',
        'brow',
        'jaw',
        'jaw_retain',
        'cheek',
        'lid_high',
        'lid_low',
        'other_facial',
    )

    naming_convention = DEFAULT_NAMING_CONVENTION

    LIMB_TYPES = BODY_LIMB_TYPES + FACIAL_LIMB_TYPES

    @staticmethod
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

    @staticmethod
    def mirror_element(l_name, r_name, tmp_grp_name):
        """
        Mirror an element by duplicating it and putting it in a group with
        scale X
        -1
        :param l_name: string
        :param r_name: string
        :param tmp_grp_name: string
        :return:
        """
        cmds.duplicate(l_name, n=r_name)
        if cmds.listRelatives(r_name, f=True, typ='transform') is not None:
            for i in range(0, len(cmds.listRelatives(r_name))):
                if r_name not in cmds.listRelatives(r_name)[i]:
                    cmds.delete(cmds.listRelatives(r_name, f=True)[i])
        cmds.transformLimits(
            r_name, etx=(False, False), ety=(False, False), etz=(False, False))
        cmds.group(n=tmp_grp_name, em=True)
        cmds.parent(r_name, tmp_grp_name)
        cmds.setAttr(tmp_grp_name + '.scaleX', -1)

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
        go = 'graph_offset'
        new_node.addAttr(go, attributeType='double2')
        new_node.addAttr('{}_x'.format(go), attributeType='double', parent=go)
        new_node.addAttr('{}_y'.format(go), attributeType='double', parent=go)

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
            new_node.addAttr(element, multi=True)

        # Model Loc-like data dict attributes to store any value that
        # would not belong in the previous attributes
        for attr_name in cls._registered_models:
            new_node.addAttr(attr_name, dataType="string")
            new_node.attr(attr_name).set('{}')

        # Set joint shape to None to clear display
        # new_node.drawStyle.set(2)

    # @property
    # def naming_convention(self):
    #     return self._naming_convention
    #
    # @naming_convention.setter
    # def naming_convention(self, new_naming_convention):
    #     self._naming_convention = new_naming_convention

    def add_axes_locator_shape(self):
        """
        Create and parent a triple coloured locator shape to given transform
        :return: new shapes
        :rtype: list
        """
        return shape.create_axes_locator_shape(self)

    def add_and_link_limb_loc_attribute(self, maya_node_name, node_type):
        """
        Create an attribute 'limb_loc_boolean' to the maya node and link it to
        the right parameter of the limb loc
        depending on the type.
        :type maya_node_name: string
        :type type: string
        """
        maya_node_name = str(maya_node_name)
        LOGGER.info(
            'maya_node_name: {} (type: {})'.format(maya_node_name,
                                                   type(maya_node_name)))
        if self.is_valid_type(node_type):
            index = len(cmds.getAttr(self.name() + '.' + node_type)[0])
            if not cmds.objExists('{}.limb_loc_boolean'.format(maya_node_name)):
                cmds.addAttr(maya_node_name, longName='limb_loc_boolean',
                             attributeType='bool')
            if cmds.listConnections(
                    maya_node_name + '.limb_loc_boolean',
                    d=False, s=True) is None:
                cmds.connectAttr(
                    self.name() + '.' + node_type + '[' + str(index) + ']',
                    maya_node_name + '.limb_loc_boolean')

    def link_null_nodes(self, base_name):
        """
        link all new null nodes to the limb loc
        :param base_name: string
        """
        for null_node in pm.ls(base_name + '*_null'):
            self.add_and_link_limb_loc_attribute(str(null_node), 'system_nodes')

    def set_maya_joint_type_label(self, new_type):
        """
        Synchronize maya joint type label built in attribute's value with
        given new limb_type and update otherType attribute if given new_type
        does not exist in the built in enum list and get_joint_type_index
        function returns index 18
        :param new_type: Pymonk limb type (in lower snake case)
        :type new_type: str
        """
        index = get_joint_type_index(new_type)
        LOGGER.info('Setting index {} for new_type {}'.format(index, new_type))
        self.setAttr('type', index)
        if index == 18:
            self.otherType.set(new_type)
        self.drawLabel.set(True)

    def set_limb_type(self, new_type, character_name=None):
        self.limb_type.set(new_type)
        self.set_maya_joint_type_label(new_type)

        if new_type == 'root':
            if not character_name:
                raise NameError('LimbLoc of type root requires a '
                                'character_name')
            self.set_character_name(character_name)

    def set_side(self, side_name):
        if side_name is None:
            side_name = 'None'
        side_index = self.side.getEnums().get(side_name)
        self.attr('side').set(side_index)

    def set_graph_offset(self):
        graph_offset = self._graph_offsets.get(
            self.limb_type.get(), [40, -40])
        LOGGER.info('graph_offset: {}'.format(graph_offset))
        self.graph_offset.set(graph_offset)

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

    def initialize(self, limb_type, side='Center', character_name=None):
        """
        Set limb_type and optional side and character_name (in case of a root)
        :param limb_type: type name
        :type limb_type: str, unicode
        :param side: side name
        :type side: str, unicode
        :param character_name: name of the character, is type is 'root',
            optional
        :type character_name: str, unicode
        """
        self.add_axes_locator_shape()
        self.set_limb_type(limb_type, character_name=character_name)
        self.set_side(side)
        self.set_graph_offset()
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
        graph_dict['label'] = self.nodeName().capitalize()
        graph_dict['offset'] = self.graph_offset.get()
        graph_dict['position'] = self.graph_position.get()
        graph_dict['direction'] = self.graph_direction.get()
        graph_dict['color'] = self.color.get()

        limb_loc_children = self.get_children()
        children_list = []
        if limb_loc_children:
            for child_loc in limb_loc_children:
                children_list.append(child_loc.get_graph_dict())
            graph_dict['children'] = children_list
        LOGGER.info('self.limb_type.get(): {}'.format(self.limb_type.get()))
        return {self.limb_type.get(): graph_dict}

    def get_graph_info(self):
        color = self.color.get()
        label = self.nodeName().capitalize()
        return color, label

    def get_limb_loc_connections(self, node_type):
        """
        Get all the nodes connected to the limb loc on a certain attribute
        defined by type
        :return: list of maya nodes
        """
        if self.is_valid_type(node_type):
            return cmds.listConnections(
                self.name() + '.' + node_type, d=True, s=False)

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

    def get_r_name(self, name):
        """
        function that return the corresponding name for the right side
        :param name: string
        :return: string
        """
        # checks if the name starts with l_ (usually the case) and if it is,
        # just changes the first character into r
        if name.startswith('l_'):
            r_name = name[1:]
            return 'r' + r_name
        else:
            return 'r_' + name

    def create_bs_ctrl(self, ctrl_name):
        """
        create a bs ctrl with the shape depending on the typy of limb
        :param ctrl_name: string
        """
        type = cmds.getAttr(self.name() + '.limb_type')

        if type == 'mouth':
            create.controller(core_name=ctrl_name, shape_preset='Arrow4',
                              shape_direction=(0, 0, 1))
        elif type == 'brow':
            create.controller(core_name=ctrl_name, shape_preset='Brow',
                              shape_direction=(0, 1, 0))
        elif type == 'cheek':
            create.controller(core_name=ctrl_name, shape_preset='Circle')
        else:
            create.controller(core_name=ctrl_name, shape_preset='SenzuBean')

    def connect_new_limbs(self, jnt, ctrl):
        """
        Is used when a new limb is created : apply cancel null and link the new
        nodes to the limb loc
        :param jnt: pymel instance
        :param ctrl: pymel instance
        """
        rig_tools.add_cancel_null(ctrl)
        rig_tools.connect_items(jnt, ctrl)

        self.add_and_link_limb_loc_attribute(jnt.name(), 'skin_joints')
        self.add_and_link_limb_loc_attribute(ctrl.name(), 'controllers')

        base_name = ctrl.replace('_anim', '')
        self.link_null_nodes(base_name)

    def reset_multiattr(self, node_type):
        """
        reset an attribute from a limb loc. Deletes all the connections and
        reset the list
        :param node_type: string
        """
        cmds.deleteAttr(self.name(), at=node_type)
        cmds.addAttr(self.name(), longName=node_type, multi=True)

    def delete_nodes(self, node_type):
        """
        delete all the nodes of a certain category linked to this limb_loc
        :param node_type: string
        """
        for node in self.get_limb_loc_connections(node_type):
            if cmds.objExists(node):
                cmds.delete(node)

    def body_build(self):
        """
        create a basic limb from one or multiple guides linked to the limb_loc.
        This uses parent constraints so it's more useful for body limbs.
        """

        # reset attributes or else they will keep they length even if they're
        # not connected to nodes anymore
        self.reset_multiattr('skin_joints')
        self.reset_multiattr('controllers')
        self.reset_multiattr('system_nodes')

        # get the guide nodes
        guide_list = self.get_limb_loc_connections('guides')

        previous_jnt = None
        previous_ctrl = None

        # create and place the joints on the guides positions and parent them
        # depending on the guide order
        for guide in guide_list:
            cmds.select(None)
            jnt_name = guide.replace('_loc', '_skin')
            cmds.joint(n=jnt_name)
            cmds.matchTransform(jnt_name, guide)
            self.add_and_link_limb_loc_attribute(jnt_name, 'skin_joints')
            if (previous_jnt is not None):
                cmds.parent(jnt_name, previous_jnt)
            previous_jnt = jnt_name

        # reorient the joints
        cmds.joint(self.get_limb_loc_connections('skin_joints')[0],
                   edit=True, oj='xzy', sao='zup', ch=True, zso=True)
        length = len(cmds.getAttr(self.name() + '.skin_joints')[0]) - 1
        cmds.setAttr(str(self.get_limb_loc_connections('skin_joints')[length])
                     + '.jo', 0, 0, 0,
                     type="double3")

        joint_list = self.get_limb_loc_connections('skin_joints')

        # create the controllers on the joints positions, parent them the
        # same way and constraint the joints to them
        for joint in joint_list:
            ctrl_name = joint.replace('_skin', '_anim')
            cmds.circle(n=ctrl_name)
            cmds.matchTransform(ctrl_name, joint)
            self.add_and_link_limb_loc_attribute(ctrl_name, 'controllers')
            if (previous_ctrl is not None):
                cmds.parent(ctrl_name, previous_ctrl)
            previous_ctrl = ctrl_name
            cmds.parentConstraint(ctrl_name, joint)

    def other_facial_build(self):
        """
        create a facial limb with multiple segments and no blendshape ctrl
        it uses direct connections
        """

        # get the guide nodes
        guide_list = self.get_limb_loc_connections('guides')

        previous_jnt = None
        previous_ctrl = None

        # create and place the joints on the guides positions and parent them
        # depending on the guide order
        for guide in guide_list:
            cmds.select(None)
            jnt_name = guide.replace('_loc', '_skin')
            cmds.joint(n=jnt_name)
            cmds.matchTransform(jnt_name, guide)
            self.add_and_link_limb_loc_attribute(jnt_name, 'skin_joints')
            if (previous_jnt is not None):
                cmds.parent(jnt_name, previous_jnt)
            previous_jnt = jnt_name

        # reorient the joints
        cmds.joint(self.get_limb_loc_connections('skin_joints')[0],
                   edit=True, oj='xzy', sao='zup', ch=True, zso=True)
        length = len(cmds.getAttr(self.name() + '.skin_joints')[0]) - 1
        cmds.setAttr(str(self.get_limb_loc_connections('skin_joints')[length])
                     + '.jo', 0, 0, 0,
                     type="double3")

        joint_list = self.get_limb_loc_connections('skin_joints')

        # create the controllers on the joints positions, parent them the
        # same way and connect the joints to them
        for joint in joint_list:
            ctrl_name = joint.replace('_skin', '')
            ctrl = create.controller(core_name=ctrl_name, shape_preset='Square')
            display.set_color(ctrl, 'yellow')
            ctrl_name = str(ctrl_name) + '_anim'
            cmds.matchTransform(ctrl_name, joint)
            self.add_and_link_limb_loc_attribute(ctrl_name, 'controllers')
            if (previous_ctrl is not None):
                cmds.parent(ctrl_name, previous_ctrl)
            previous_ctrl = ctrl_name
            jnt = pm.ls(joint)[0]
            self.connect_new_limbs(jnt, ctrl)

    def facial_build(self):
        """
        Create a default facial limb (joint, skin ctrl, bs ctrl) depending
        on the first guide of the limb loc
        """
        limb_type = cmds.getAttr(self.name() + '.limb_type')

        if len(cmds.getAttr(self.name() + '.guides')[0]) > 1:
            LOGGER.warning('a facial limb should not have more than one guide '
                           'yet')

        # get the guide nodes
        guide = self.get_limb_loc_connections('guides')[0]

        # create and place the joints on the guide position
        cmds.select(None)
        jnt_name = guide.replace('_loc', '_skin')
        cmds.joint(n=jnt_name)
        cmds.matchTransform(jnt_name, guide)

        # create the controller on the joint position
        ctrl_name = jnt_name.replace('_skin', '')
        if limb_type == 'cheek' or limb_type == 'nostril':
            ctrl = create.controller(core_name=ctrl_name, shape_preset='Square')
        else:
            ctrl = create.controller(core_name=ctrl_name, shape_preset='Square',
                                     shape_direction=(0, 0, 1))
        display.set_color(ctrl, 'yellow')
        ctrl_name = str(ctrl_name) + '_anim'
        cmds.matchTransform(ctrl_name, guide)

        # create the blendshape controller on the joint position and apply
        # all the parameters and constraints we want
        ctrl_bs_name = jnt_name.replace('_skin', 'bs')
        self.create_bs_ctrl(ctrl_bs_name)
        ctrl_bs_name = str(ctrl_bs_name) + '_anim'
        cmds.matchTransform(ctrl_bs_name, guide)
        ctrl_bs = pm.ls(ctrl_bs_name)[0]
        display.set_color(ctrl_bs, 'yellow')
        rig_tools.add_cancel_null(ctrl_bs)
        cmds.transformLimits(
            ctrl_bs_name, etx=(True, True), ety=(True, True), etz=(True, True))

        ctrl = pm.ls(ctrl_name)[0]
        jnt = pm.ls(jnt_name)[0]

        self.connect_new_limbs(jnt, ctrl)
        self.add_and_link_limb_loc_attribute(ctrl_bs_name, 'controllers')

    def build(self):
        """
        calls the right build function depending on the limb_type
        """
        if self.limb_type.get() in self.BODY_LIMB_TYPES:
            self.body_build()
        elif self.limb_type.get() == 'other_facial':
            self.other_facial_build()
        elif self.limb_type.get() in self.FACIAL_LIMB_TYPES:
            self.facial_build()
        else:
            raise TypeError('Unrecognized limb_type {}'.format(
                self.limb_type.get()))

    def unbuild(self):
        """
        unbuild the limb
        """
        to_reset = ['controllers', 'skin_joints', 'system_nodes']
        for element in to_reset:
            self.delete_nodes(element)
            self.reset_multiattr(element)

    def rebuild(self):
        """
        rebuild the limb
        """
        self.unbuild()
        self.build()

    def mirror_facial_limb(self):
        """
        Mirror a facial limb by getting the left limb, duplicating it, mirroring
        it on the right side, applying the right constraints and linking all the
        new nodes to the limb loc.
        """
        # get all the element we need to mirror the limb
        l_joint_name = self.get_limb_loc_connections('skin_joints')[0]
        l_ctrl_name = self.get_limb_loc_connections('controllers')[0]
        l_ctrl_bs_name = self.get_limb_loc_connections('controllers')[1]

        r_joint_name = self.get_r_name(l_joint_name)
        r_ctrl_name = self.get_r_name(l_ctrl_name)
        r_ctrl_bs_name = self.get_r_name(l_ctrl_bs_name)
        jnt_tmp_grp_name = r_joint_name.replace('_skin', '_skin_tmp_grp')
        ctrl_tmp_grp_name = r_ctrl_name.replace('_anim', '_anim_tmp_grp')
        ctrl_bs_tmp_grp_name = r_ctrl_bs_name.replace('_anim', '_anim_tmp_grp')

        l_ctrl = pm.ls(l_ctrl_name)[0]
        l_ctrl_bs = pm.ls(l_ctrl_bs_name)[0]
        ctrl = pm.ls(r_ctrl_name)[0]
        jnt = pm.ls(r_joint_name)[0]
        ctrl_bs = pm.ls(r_ctrl_bs_name)[0]

        # mirror the elements without their group and constraints
        self.mirror_element(l_joint_name, r_joint_name, jnt_tmp_grp_name)
        self.mirror_element(l_ctrl.name(), r_ctrl_name, ctrl_tmp_grp_name)
        self.mirror_element(l_ctrl_bs.name(), r_ctrl_bs_name,
                            ctrl_bs_tmp_grp_name)

        # apply  the constraint between the joint and its controller
        self.connect_new_limbs(jnt, ctrl)

        # get rid of the groups that helped to mirror the elements
        cmds.parent(cmds.listRelatives(jnt_tmp_grp_name)[0], w=True)
        cmds.delete(jnt_tmp_grp_name)
        cmds.parent(cmds.listRelatives(ctrl_tmp_grp_name)[0], w=True)
        cmds.delete(ctrl_tmp_grp_name)

        rig_tools.add_cancel_null(ctrl_bs)

        # change the ctrl's color depending on its side
        display.set_color(l_ctrl, 'blue')
        display.set_color(l_ctrl_bs, 'blue')
        display.set_color(ctrl, 'red')
        display.set_color(ctrl_bs, 'red')

        base_bs_name = ctrl_bs.replace('_anim', '')
        self.link_null_nodes(base_bs_name)

        cmds.parent(cmds.listRelatives(ctrl_bs_tmp_grp_name)[0], w=True)
        cmds.delete(ctrl_bs_tmp_grp_name)

        cmds.transformLimits(
            r_ctrl_bs_name,
            etx=(True, True), ety=(True, True), etz=(True, True))

    def mirror_other_facial_limb(self):
        """
        Mirror a facial limb with multiple segments by getting the left limb,
        duplicating it, mirroring it on the right side, applying the right
        constraints and linking all the new nodes to the limb loc.
        """
        nb_segments = self.segments.get()

        previous_jnt = None
        previous_ctrl = None

        # get all the left joints and ctrls
        for i in range(0, nb_segments):
            l_jnt_name = self.get_limb_loc_connections('skin_joints')[i]
            r_jnt_name = self.get_r_name(l_jnt_name)
            jnt_tmp_grp_name = r_jnt_name.replace('_skin', '_skin_tmp_grp')
            l_ctrl_name = self.get_limb_loc_connections('controllers')[i]
            r_ctrl_name = self.get_r_name(l_ctrl_name)
            ctrl_tmp_grp_name = r_ctrl_name.replace('_anim', '_anim_tmp_grp')

            self.mirror_element(l_jnt_name, r_jnt_name, jnt_tmp_grp_name)
            self.mirror_element(l_ctrl_name, r_ctrl_name, ctrl_tmp_grp_name)

            l_ctrl = pm.ls(l_ctrl_name)[0]
            r_ctrl = pm.ls(r_ctrl_name)[0]
            r_jnt = pm.ls(r_jnt_name)[0]

            # change the ctrl's color depending on its side
            display.set_color(l_ctrl, 'blue')
            display.set_color(r_ctrl, 'red')

            # parent the right elements the same way as the left ones
            if (previous_jnt is not None) and (previous_ctrl is not None):
                cmds.parent(r_jnt_name, previous_jnt)
                cmds.parent(r_ctrl_name, previous_ctrl)
            else:
                cmds.parent(r_jnt_name, w=True)
                cmds.parent(r_ctrl_name, w=True)
                trans_node = cmds.listRelatives(r_jnt_name, p=True)[0]
                self.add_and_link_limb_loc_attribute(trans_node, 'system_nodes')

            self.connect_new_limbs(r_jnt, r_ctrl)

            # get rid of the groups that helped to mirror the elements
            cmds.delete(jnt_tmp_grp_name)
            cmds.delete(ctrl_tmp_grp_name)

            basename = r_jnt_name.replace('_skin', '')
            self.link_null_nodes(basename)

            previous_jnt = r_jnt_name
            previous_ctrl = r_ctrl_name

    def mirror_limb(self):
        """
        calls the right mirror method depending on the limb type
        """
        l_joint_name = self.get_limb_loc_connections('skin_joints')[0]
        if not l_joint_name.startswith('l_'):
            types = ['controllers', 'skin_joints', 'system_nodes']
            for type in types:
                for element in self.get_limb_loc_connections(type):
                    cmds.rename(element, 'l_' + element)
        if self.limb_type.get() in self.BODY_LIMB_TYPES:
            raise TypeError('Not implemented yet, only facial')
        elif self.limb_type.get() == 'other_facial':
            self.mirror_other_facial_limb()
        elif self.limb_type.get() in self.FACIAL_LIMB_TYPES:
            self.mirror_facial_limb()
        else:
            raise TypeError('Unrecognized limb_type {}'.format(
                self.limb_type.get()))

    def build_guides(self):
        limb = self

        if cmds.objExists('root_guide'):
            LOGGER.info('root exists')
            if cmds.objExists(limb + '*_tmp'):
                LOGGER.info('tmp group exists, rebuilding')

        elif limb == 'root':
            if cmds.objExists(ROOT_GRP):
                LOGGER.info('Root group exists')
            else:
                cmds.group(n=ROOT_GRP, em=True)
                cmds.group(n=LOC_GRP, em=True)
                cmds.group(n=GUIDES_GRP, em=True)
                cmds.group(n=SYSTEM_GRP, em=True)

                size_frame = self.create_item('frame', core_name='size')
                display.set_color(size_frame, 'green')

                pm.parent(LOC_GRP, GUIDES_GRP, SYSTEM_GRP, size_frame, ROOT_GRP)

        else:
            raise RuntimeError(
                'Root guide doesnt exist, please build root first')

        segments_names = []
        segments = int(cmds.getAttr(self.name() + '.segments'))

        if not segments_names:
            segments_names = []

        if segments == 1:
            segment = limb
            segments_names.append(segment)

        else:
            for i in range(0, segments):
                segment = limb + '_0{}'.format(str(i))
                segments_names.append(segment)

        if len(segments_names) != segments:
            raise ValueError('Segments names and number of segments do not '
                             'match')

        first_segment = segments_names[0]
        last_segment = segments_names[-1]

        mid_guides = []

        # set colors for the guides
        for i, segment in enumerate(segments_names):
            if segment is first_segment:
                color = 'green'
            elif segment is last_segment:
                color = 'yellow'
            else:
                color = 'light blue'

            guide = self.create_guide(segment, color)

            if i == 0:
                xforms.matrix_constraint(guide, limb)

            if i > 0:
                cmds.parent(segment + SUFFIX_GUIDE, segments_names[0] +
                            SUFFIX_GUIDE)
                if segment != last_segment:
                    guide = segment + SUFFIX_GUIDE
                    cmds.group(n=guide + SUFFIX_GRP)
                    mid_guides.append(guide)
                else:
                    if limb == 'arm':
                        pm.xform(last_segment + SUFFIX_GUIDE, t=(20, 0, -80))
                    elif limb == 'spine':
                        pm.xform(last_segment + SUFFIX_GUIDE, t=(0, 80, 0))
                    elif limb == 'leg':
                        pm.xform(last_segment + SUFFIX_GUIDE, t=(0, -80, 0))
                    else:
                        pm.xform(last_segment + SUFFIX_GUIDE, t=(1, 0, 0))

        # put a constraint aim so that every guide points to its child
        for i, segment in enumerate(segments_names):
            if segment != segments_names[-1]:
                cmds.aimConstraint(segments_names[i + 1] + '_loc', segment +
                                   SUFFIX_LOC)

        # set the different point constraint values for the segments
        number_of_mid = float(len(mid_guides) + 1)
        percentage = (1 / number_of_mid)

        for i, segment in enumerate(segments_names):
            if segment != last_segment and segment != first_segment:
                value1 = i * percentage
                value2 = 1 - value1

                constrain = pm.pointConstraint(first_segment + SUFFIX_GUIDE,
                                               last_segment + SUFFIX_GUIDE,
                                               segment + '_guide_grp')
                self.add_and_link_limb_loc_attribute(constrain,
                                                     'guide_system_nodes')

                # set the slide attribute
                cmds.addAttr(segment + '_guide', ln='slide', k=True, h=False)
                cmds.addAttr(segment + '_loc', ln='slide', k=True, h=False)
                cmds.connectAttr(segment + '_guide.slide',
                                 segment + '_loc.slide')
                multiply = cmds.shadingNode('multiplyDivide', asUtility=True,
                                            name=segment + '_multiply')
                cmds.connectAttr(segment + '_loc.slide',
                                 segment + '_multiply.input1X')
                cmds.setAttr(segment + '_multiply.input2X', 0.01)
                add = cmds.shadingNode('plusMinusAverage', asUtility=True,
                                       name=segment + '_add')
                substract = cmds.shadingNode('plusMinusAverage', asUtility=True,
                                             name=segment + '_substract')
                cmds.setAttr(segment + '_substract.operation', 2)
                cmds.connectAttr(segment + '_multiply.output.outputX',
                                 segment + '_add.input3D[1].input3Dx')
                cmds.setAttr(segment + '_add.input3D[0].input3Dx', value1)
                cmds.connectAttr(segment + '_add.output3D.output3Dx', segment +
                                 '_guide_grp_pointConstraint1.{}_guideW1'
                                 .format(last_segment))
                cmds.connectAttr(segment + '_add.output3D.output3Dx',
                                 segment + '_substract.input3D[1].input3Dx')
                cmds.setAttr(segment + '_substract.input3D[0].input3Dx', 1)
                cmds.connectAttr(segment + '_substract.output3D.output3Dx',
                                 segment + '_guide_grp_pointConstraint1.{}_guideW0'
                                 .format(first_segment))

                self.add_and_link_limb_loc_attribute(add, 'guide_system_nodes')
                self.add_and_link_limb_loc_attribute(substract,
                                                     'guide_system_nodes')
                self.add_and_link_limb_loc_attribute(multiply,
                                                     'guide_system_nodes')

                if limb in self.BODY_LIMB_TYPES:
                    # set the offset attribute
                    pm.addAttr(segment + '_guide', ln='offset', k=True,
                               h=False, dv=0)
                    pm.addAttr(segment + '_loc', ln='offset', k=True, h=False)
                    cmds.connectAttr(segment + '_guide.offset', segment +
                                     '_loc.offset')
                    cmds.connectAttr(segment + '_loc.offset', segment +
                                     '_guide.translateX')

                    # lock and hide transforms
                    if limb in self.BODY_LIMB_TYPES:
                        for axe in 'xyz':
                            cmds.setAttr(
                                segment + '_guide.t{}'.format(axe), keyable=0,
                                channelBox=0,
                                lock=1)
                        for axe in 'xy':
                            cmds.setAttr(
                                segment + '_guide.r{}'.format(axe), keyable=0,
                                channelBox=0,
                                lock=0)

        if segments > 2:
            loc_up = self.create_item('loc_up', core_name=limb, color=18)
            #self.add_and_link_limb_loc_attribute(loc_up, 'guides')
            loc_up = limb + '_up_loc'
            if limb == 'arm':
                pm.xform(loc_up, t=(0, 0, -20))
            else:
                pm.xform(loc_up, t=(0, 0, 20))

            mid_guide = mid_guides[int(len(mid_guides) / 2)]

            for i, guide in enumerate(mid_guides):
                constrain = pm.aimConstraint(loc_up, guide + SUFFIX_GRP)
                self.add_and_link_limb_loc_attribute(constrain,
                                                     'guide_system_nodes')

            # make distance tool between first and last
            first_loc = first_segment + SUFFIX_LOC
            last_loc = last_segment + SUFFIX_LOC
            first_pos = pm.xform(first_loc, ws=True, t=True, query=True)
            last_pos = pm.xform(last_loc, ws=True, t=True, query=True)
            distance = pm.distanceDimension(sp=(first_pos), ep=(last_pos))
            pm.parent(distance, SYSTEM_GRP)
            self.add_and_link_limb_loc_attribute(distance,
                                                 'guide_system_nodes')

            # make list of as many vertexes as there is guides
            vertexes = []
            for i in range(segments):
                vertex = (0, 0, 0)
                vertexes.append(vertex)

            # make lines in between guides
            curve = cmds.curve(n=limb + '_crv', d=1, p=vertexes)
            curve_bs = cmds.curve(n=limb + '_crv_bs', d=1, p=vertexes)
            cmds.blendShape(curve_bs, curve, n=limb + '_crv_bsNode', at=True, )
            cmds.setAttr('{}_crv_bsNode.{}_crv_bs'.format(limb, limb), 1)
            self.add_and_link_limb_loc_attribute(curve, 'guide_system_nodes')
            self.add_and_link_limb_loc_attribute(curve_bs, 'guide_system_nodes')

            color = 1
            shapes = cmds.listRelatives(curve, allDescendents=True)
            curve_shape = shapes[0]
            self.override_color(curve_shape, color)
            cmds.setAttr('{}.overrideDisplayType'.format(curve_shape), 2)
            cmds.rename(curve_shape, [limb + '_crvShape'])

            bs_shapes = cmds.listRelatives(curve_bs, allDescendents=True)
            bs_curve_shape = bs_shapes[0]
            self.override_color(bs_curve_shape, color)
            cmds.setAttr('{}.overrideDisplayType'.format(bs_curve_shape), 2)
            cmds.rename(bs_curve_shape, [limb + '_crv_bsShape'])

            cmds.parent(curve, curve_bs, SYSTEM_GRP)
            cmds.parent(loc_up, first_segment + SUFFIX_GUIDE)

            # connect lines to locs
            control_guides = segments_names

            for axe in 'XYZ':
                for n, guide in enumerate(control_guides):
                    cmds.connectAttr(
                        '{}_loc_xShape.worldPosition[0].worldPosition{}'.format(
                            guide, axe),
                        '{}_crv_bsShape.controlPoints[{}].{}Value'.format(
                            limb, n, axe.lower()))

            # make lines in between middle guide and loc_up
            curve = cmds.curve(
                n=mid_guide + '_poleVector', d=1, p=[(0, 0, 0), (0, 1, 0)])
            # limb_loc.add_and_link_limb_loc_attribute(
            #     curve, 'guide_system_nodes')
            shapes = cmds.listRelatives(curve, allDescendents=True)
            cmds.setAttr('{}.overrideDisplayType'.format(shapes[0]), 2)
            cmds.rename(shapes[0], [mid_guide + '_poleVectorShape'])
            self.override_color(shape=mid_guide + '_poleVectorShape', color=1)
            self.add_and_link_limb_loc_attribute(curve, 'guide_system_nodes')
            cmds.parent(curve, SYSTEM_GRP)

            # list of locators which should act on the elbow/knee curve
            control_locs = (
                mid_guide.replace('_guide', '_loc_x'),
                limb + '_up_loc'
            )
            for axe in 'XYZ':
                for n, loc in enumerate(control_locs):
                    cmds.connectAttr(
                        '{}Shape.worldPosition[0].worldPosition{}'.format(
                            loc, axe),
                        '{}_poleVectorShape.controlPoints[{}].{}Value'.format(
                            mid_guide, n, axe.lower()))

        # rebuild
        if cmds.objExists(limb + '*_tmp'):
            old_locs = cmds.ls(limb + '*_loc_tmp')
            LOGGER.info('old locs are{}'.format(old_locs))
            new_guides = cmds.ls(limb + '*_guide')
            LOGGER.info('guides are{}'.format(new_guides))

            for i, old_loc in enumerate(old_locs):
                new_guide = new_guides[i]
                if old_loc != old_locs[0] and old_loc != old_locs[-1] :
                    slide = pm.getAttr(old_loc + '.slide')
                    pm.setAttr(new_guide + '.slide', slide)
                    offset = pm.getAttr(old_loc + '.offset')
                    pm.setAttr(new_guide + '.offset', offset)
                else:
                    old_loc_pos = pm.xform(old_loc, t=True, ws= True, query=True)
                    LOGGER.info('old loc is{}'.format(old_loc))
                    LOGGER.info('old pos is{}'.format(old_loc_pos))
                    pm.xform(new_guide, t=old_loc_pos)

            #old_locup = cmds.ls(limb + '*up_loc_tmp')
            #new_locup = cmds.ls(limb + '*up_loc')
            #old_locup_pos = cmds.xform(old_locup, t=True, query=True)
            #cmds.xform(new_locup, t=old_locup_pos)

            # delete tmp objects
            cmds.delete(limb + '*_tmp')

    def create_guide(self, core_name, color):
        type = cmds.getAttr(self.name() + '.limb_type')

        # limbs_facial = (
        #     'facial_root', 'jaw_root', 'jaw', 'jaw_retain',
        #                 'mouth', 'nose', 'nostril', 'cheek', 'corner',
        #     'lid_high', 'lid_low', 'brow', 'eye')
        if type in self.FACIAL_LIMB_TYPES:
            radius = 0.5

        elif type in self.BODY_LIMB_TYPES:
            radius = 2

        else:
            radius = 1.25

        guide = self.create_item('guide', core_name=core_name, radius=radius)
        self.add_and_link_limb_loc_attribute(guide, 'guide_system_nodes')
        loc = self.create_item(
            'locator', core_name=core_name, radius=2 * radius)
        display.set_color(guide, color)
        self.add_and_link_limb_loc_attribute(loc, 'guides')

        pm.parent(loc, guide)
        pm.parent(guide, GUIDES_GRP)

        return guide

    def create_item(self, item_type, core_name, radius=1.6, color=23):
        """
        Create an item that is sub part of a guide
        :param item_type: type of item to be created
        :type item_type: str, unicode
        :param core_name: limb specific name
        :type core_name: str, unicode
        :param radius:
        :type radius:
        :param color:
        :type color:
        :return:
        :rtype:
        """
        new_item_name = self.naming_convention.get_name(
            core_name=core_name, item_type=item_type, side=self.get_side_name())
        new_item = None
        if item_type == 'guide':
            new_item, nurbs_sphere_node = pm.sphere(
                n=new_item_name, radius=radius)

        elif item_type == 'locator':
            new_item = create.axes_locator(core_name=core_name)
            cmds.scale(radius, radius, radius)
            # loc = core_name + SUFFIX_LOC
            for axe in 'xyz':
                cmds.setAttr(
                    new_item + '.t{}'.format(axe), keyable=0, channelBox=0,
                    lock=1)

        elif item_type == 'loc_up':
            new_item = create.locator(core_name=core_name + '_up',
                                      side=self.get_side_name())
            new_item.s.set(2, 2, 2)
            LOGGER.info('new_item.getShape(): {} (type: {})'.format(
                new_item.getShape(), type(new_item.getShape())))
            self.override_color(shape=new_item.getShape(), color=color)

        elif item_type == 'frame':
            new_item = create.frame(core_name=core_name)
            new_item.s.set(180, 180, 180)
            new_item.t.set(-90, 90, 0)
            cmds.move(0, 0, 0, new_item + '.scalePivot',
                      new_item + '.rotatePivot')

            pm.makeIdentity(new_item, apply=True, translate=True, scale=True)
        return new_item

    @staticmethod
    def override_color(shape, color):
        pm.setAttr(shape + '.overrideEnabled', 1)
        pm.setAttr(shape + '.overrideColor', color)

    def unbuild_guides(self):
        limb = self
        system_nodes = pm.listConnections('{}.guide_system_nodes'.format(limb))
        LOGGER.info('system nodes are : {}'.format(system_nodes))
        guides = cmds.listConnections('{}.guides'.format(limb))
        LOGGER.info('guides are : {}'.format(guides))

        limb_grp = pm.group(n=limb + '_grp_tmp')
        pm.parent(limb_grp, GUIDES_GRP)

        for i, guide in enumerate(guides):
            pm.rename(guide, guide + '_tmp')
            grp = pm.group(guide + '_tmp', n=guide + '_grp_tmp', em=False)
            pm.parent(grp, limb_grp)

        pm.delete(system_nodes)
        self.reset_multiattr('guides')
        self.reset_multiattr('guide_system_nodes')

        self.build_guides()

    def delete_limb_guide(self):
        limb = self
        system_nodes = pm.listConnections('{}.guide_system_nodes'.format(limb))
        guides = pm.listConnections('{}.guides'.format(limb))
        tmp = cmds.ls(limb + '*_tmp')
        pm.delete(system_nodes, guides, tmp)
        self.reset_multiattr('guides')
        self.reset_multiattr('guide_system_nodes')


virtualClasses.register(LimbLoc, nameRequired=False)
