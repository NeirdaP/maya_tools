# -*- coding: utf-8 -*-
from pprint import pformat

from maya import cmds


# def idt(blocs):
#     indentation = ''
#     for time in range(blocs):
#         indentation+='    '
#     return indentation


class Member(object):

    def __init__(self, parent):
        super().__init__()
        self._children = None
        self._parent = parent
        if parent is not None:
            self._parent._add_child(self)

    def _add_child(self, child):
        self._children.append(self)

    def name(self):
        self.__class__.__name__

    def depth(self):
        return self._parent.size()+1

    def path(self):
        return self._parent.path()+'/'+self.name()

    def pprint(self):
        lines = []
        print('\n'.join(self.pformat(lines)))

    def pformat(self, lines):
        lines.append(self.depth()*'  '+self.name())
        for c in self._children:
            pformat(lines)


class Spine(Member): pass


class Arm(Member): pass


class Root(Member):

    def __init__(self, char):
        super().__init__(parent=None)
        self.char = char
        self._limbs = []

    def depth(self):
        return 0

    def path(self):
        return '/'

class Char(object):

    def __init__(self, name):
        self.name = name
        self.root = Root(self)

def test():

    bob = Char('Bob')
    spine = Spine(bob)
    arm = Arm(spine)
    arm.create_other_side()

    print(arm.path()) #-> Char/Spine/Arm

class Limbs(object):
    """
    Class defining a limb by:
    - name (the limb name: 'arm', 'leg', 'spine')
    - parent_name
    - parent_increment
    - children (children list ['clavicle', 'neck'])
    - increment
    """

    debug = 0
    names_history = []


    def __init__(self, name, parent):
        super(Limbs, self).__init__()
        self.name = name

        Limbs.names_history.append(name)

        self.increment = Limbs.names_history.count(self.name)
        self.parent = parent

        self.segments = 1
        self.parent_increment = 1
        self.parent_segment = 0

        self.children = []              # limb has no children by default

        self.guides = []
        self.joints = []
        self.controllers = []



    def add_children(self, children):
        """
        method that adds a children to current limb instance
        Args:
            children:

        Returns:

        """
        self.children.append(children)


    def get_limb_length(self, character_height):
        height = character_height
        limb_lengths = {
            'root': (0, 0, 0),
            'spine': (height/3, 0, 0),
            'arm': (height/3, 0, 0),
            'leg': (height/2, -height/32, 0),
            'clavicle': (height/32, 0, 0)
            }

        if self.name in limb_lengths:
            return limb_lengths[self.name]          # return offset
        else:
            return (height/10, 0, 0)                 # return default offset


    def create_items(self, item_type, character_height):
        """
        method that creates an item chain using current limb infos (name, etc...)
        Args:
            item_type:
            character_height:

        Returns:

        """
        ######################### Create Items #########################

        limb_length = self.get_limb_length(character_height)

        created_items = []
        for i in range(0, self.segments):

            segment_name = ''
            if self.segments > 1:
                segment_name = '_{}'.format(i+1)

            item_name = '{}{}{}'.format(self.name, self.increment, segment_name)

            if item_type == 'guide':
                ######################### Create Guides #########################
                cmds.select(cl=True)
                guide = cmds.joint(name='{}_guide'.format(item_name))

                if i > 0:
                    cmds.parent(guide, self.guides[-1], r=True)

                item = guide

                self.guides.append(guide)

                created_items = self.joints

            elif item_type == 'joint':
                ######################### Create Joints #########################
                cmds.select(cl=True)
                joint = cmds.joint(name='{}_skin'.format(item_name))

                if i > 0:
                    cmds.parent(joint, self.joints[-1], r=True)

                item = joint

                self.joints.append(joint)

                created_items = self.joints


            elif item_type == 'controller':
                ######################### Create Controllers #########################
                controller_nodes = cmds.circle(name='{}_anim'.format(item_name))
                if cmds.objectType(controller_nodes[0]) != "transform":
                    print("Error: controller appears to be of type '{}' "
                          "instead of 'transform'.".format(
                            controller_nodes[0]))
                    return
                controller = controller_nodes[0]


                if i > 0:
                    cmds.parent(controller, self.controllers[-1], r=True)

                item = controller

                self.controllers.append(controller)

                created_items = self.controllers

            else:
                ######################### Unrecognized item_type #########################
                print("Error: Unrecognized item_type '{}'".format(item_type))


            ################ Offset Item ################
            cmds.xform(item, translation=limb_length, relative=True)

    def create_guides(self, character_height):
        self.create_items('guide', character_height)

    def create_joints(self, character_height):
        self.create_items('joint', character_height)

    def create_controllers(self, character_height):
        '''
        method that creates a controller chain using current limb infos (name, etc...)
        '''
        self.create_items('controller', character_height)




class AutoMonk(object):
    """Class defining an autorig by:
    - a character_name
    - a limb list (by order of creation)
    """

    debug = 1

    def __init__(self, character_name):
        super(AutoMonk, self).__init__()
        self.character_name = character_name
        self.height = 100
        root = Limbs('root', None)
        self.limbs = [root]




    def add_limb(self, new_limb_name, new_limb_segments, parent_name, parent_increment, parent_segment):
        """ method that allows to add a new limb to the character"""

        parent_limb = None

        error_message = "No limb name matches queried parent_name '{}'".format(parent_name)
        for limb in self.limbs:
            if limb.name == parent_name:

                error_message = "No limb increment matches queried parent_increment '{}'".format(parent_increment)
                if limb.increment == parent_increment:

                    error_message = "No limb segments matches queried parent_segment '{}'".format(parent_segment)
                    if limb.segments >= parent_segment:
                        parent_limb = limb

        if not parent_limb:
            if parent_name != '' and parent_increment != '':
                print("Error: Queried parent_limb could not be found.")
                print(error_message)
                return

        new_limb = Limbs(new_limb_name, parent_limb)

        if parent_limb:
            parent_limb.children.append(new_limb)

        new_limb.parent_name = parent_name
        new_limb.parent_increment = parent_increment
        new_limb.parent_segment = parent_segment
        new_limb.segments = new_limb_segments
        self.limbs.append(new_limb)


    def get_limb_offset(self, limb_name):
        height = self.height
        limb_offsets = {
            'root': (0, height/2, 0),
            'spine': (0, height/16, 0),
            'arm': (height/16, 0, 0),
            'leg': (height/16, -height/32, 0),
            'clavicle': (height/32, 0, 0)
            }

        if limb_name in limb_offsets:
            return limb_offsets[limb_name]          # return offset
        else:
            return (height/10, 0, 0)                 # return default offset



    def create_all_items(self, item_type):

        for limb in self.limbs:
            ################ Create Item ################
            items = None
            if item_type == 'guide':
                limb.create_guides(self.height)
                items = limb.guides
            elif item_type == 'joint':
                limb.create_joints(self.height)
                items = limb.joints
            elif item_type == 'controller':
                limb.create_controllers(self.height)
                items = limb.controllers

            if not items:
                print("Error: No item were created")
                return

            root_item = items[0]


            ################ Create Parent Item ################
            if limb.parent:
                parent_items = None
                if item_type == 'guide':
                    parent_items = limb.parent.guides

                elif item_type == 'joint':
                    parent_items = limb.parent.joints

                elif item_type == 'controller':
                    parent_items = limb.parent.controllers

                ################ Parent Item to Parent Item ################
                if parent_items and parent_items != '':

                    parent_item = parent_items[limb.parent_increment-1]
                    if cmds.objExists(parent_item) == 0:
                        print("Error: parent_item '{}' doesn't "
                              "exist".format(parent_item))
                        return

                    cmds.parent(root_item, parent_item, r=True)


            ################ Offset Item ################
            limb_offset = self.get_limb_offset(limb.name)
            cmds.xform(root_item, translation=limb_offset, relative=True)
            # cmds.setAttr('{}.t'.format(root_item), limb_offset[0], limb_offset[1], limb_offset[2])


    def create_all_guides(self):
        AutoMonk.create_all_items(self, 'guide')

    def create_all_joints(self):
        AutoMonk.create_all_items(self, 'joint')

    def create_all_controllers(self):
        AutoMonk.create_all_items(self, 'controller')
        