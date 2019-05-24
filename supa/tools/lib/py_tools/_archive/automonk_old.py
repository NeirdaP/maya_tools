# -*- coding: utf-8 -*-

import supa.tools.lib.py_tools.debug_lib as dg
import maya.cmds

# def idt(blocs):
#     indentation = ''
#     for time in range(blocs):
#         indentation+='    '
#     return indentation


class Member(object):

    def __init__(self, parent):
        super(Member, self).__init__()
        self._children
        self._parent = parent
        if parent is not None:
            self._parent._add_child(self)

    def _add_child(self, child):
        self._children.append(self)

    def name(self):
        self.__class__.__name__

    def depth(self):
        return self._parent.depth()+1

    def path(self):
        return self._parent.path()+'/'+self.name()

    def pprint(self):
        lines = []
        print '\n'.join(self.pformat(lines))

    def pformat(self, lines):
        lines.append(self.depth()*'  '+self.name())
        for c in self._children:
            pformat(lines)

    def build_tmpl(self):

class Spine(Member):

    def __init__(self, parent):
        super(Spine, self).__init__(name, parent)


class Root(Member):

    def __init__(self):
        super(Root, self).__init__(None)
        self.char= char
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

    print arm.path() #-> Char/Spine/Arm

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
        '''
        method that adds a children to current limb instance
        '''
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
        '''
        method that creates an item chain using current limb infos (name, etc...)
        '''
        ######################### Create Items #########################
        dg.dPrint(2, "create_items...")
        dg.dPrint(2, "self: '{}'".format(self))

        dg.dPrint(2, Limbs.debug, "Getting offset value for '{}' typed limbs...".format(self.name))
        limb_length = self.get_limb_length(character_height)
        dg.dPrint(2, Limbs.debug, "limb_length: '{}'".format(limb_length))

        created_items = []
        for i in range(0, self.segments):

            segment_name = ''
            dg.dPrint(3, Limbs.debug, "\n")
            dg.dPrint(3, Limbs.debug, "self.segments: '{}'...".format(self.segments))
            if self.segments > 1:
                segment_name = '_{}'.format(i+1)
                dg.dPrint(4, Limbs.debug, "segment_name: '{}'...".format(segment_name))

            item_name = '{}{}{}'.format(self.name, self.increment, segment_name)

            dg.dPrint(3, Limbs.debug, "Creating item of type '{}', named '{}'...".format(item_type, item_name))

            if item_type == 'guide':
                ######################### Create Guides #########################
                maya.cmds.select(cl=True)
                guide = maya.cmds.joint(name='{}_guide'.format(item_name))

                if i > 0:
                    dg.dPrint(5, Limbs.debug, "Parenting guide '{}' to self.joints[-1] '{}'...".format(guide, self.guides[-1]))
                    maya.cmds.parent(guide, self.guides[-1], r=True)

                item = guide

                dg.dPrint(4, Limbs.debug, "Appending guide '{}' to self.guides...".format(guide))

                self.guides.append(guide)
                dg.dPrint(4, Limbs.debug, "self.guides: '{}'".format(self.guides))

                created_items = self.joints

            elif item_type == 'joint':
                ######################### Create Joints #########################
                maya.cmds.select(cl=True)
                joint = maya.cmds.joint(name='{}_skin'.format(item_name))

                if i > 0:
                    dg.dPrint(5, Limbs.debug, "Parenting joint '{}' to self.joints[-1] '{}'...".format(joint, self.joints[-1]))
                    maya.cmds.parent(joint, self.joints[-1], r=True)

                item = joint

                dg.dPrint(4, Limbs.debug, "Appending joint '{}' to self.joints...".format(joint))

                self.joints.append(joint)
                dg.dPrint(4, Limbs.debug, "self.joints: '{}'".format(self.joints))

                created_items = self.joints


            elif item_type == 'controller':
                ######################### Create Controllers #########################
                controller_nodes = maya.cmds.circle(name='{}_anim'.format(item_name))
                if maya.cmds.objectType(controller_nodes[0]) != "transform":
                    print "Error: controller appears to be of type '{}' instead of 'transform'.".format(controller_nodes[0])
                    return
                controller = controller_nodes[0]


                if i > 0:
                    dg.dPrint(5, Limbs.debug, "Parenting joint '{}' to self.joints[-1] '{}'...".format(controller, self.controllers[-1]))
                    maya.cmds.parent(controller, self.controllers[-1], r=True)

                item = controller

                dg.dPrint(4, Limbs.debug, "Appending controller '{}' to self.controllers...".format(controller))

                self.controllers.append(controller)
                dg.dPrint(4, Limbs.debug, "self.controllers: '{}'".format(self.controllers))

                created_items = self.controllers

            else:
                ######################### Unrecognized item_type #########################
                print "Error: Unrecognized item_type '{}'".format(item_type)


            ################ Offset Item ################
            dg.dPrint(3, Limbs.debug, "Offsetting item '{}' from limb_length value '{}'...".format(item, limb_length))
            maya.cmds.xform(item, translation=limb_length, relative=True)



        dg.dPrint(2, Limbs.debug, "\n")
        dg.dPrint(2, Limbs.debug, "Created items: '{}'".format(created_items))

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
        dg.dPrint(1, AutoMonk.debug, "\n")
        dg.dPrint(1, AutoMonk.debug, "Adding limb...")
        dg.dPrint(2, AutoMonk.debug, "new_limb_name: '{}'".format(new_limb_name))
        dg.dPrint(2, AutoMonk.debug, "new_limb_segments: '{}'".format(new_limb_segments))
        dg.dPrint(2, AutoMonk.debug, "parent_name: '{}'".format(parent_name))
        dg.dPrint(2, AutoMonk.debug, "parent_increment: '{}'".format(parent_increment))
        dg.dPrint(2, AutoMonk.debug, "parent_segment: '{}'".format(parent_segment))

        dg.dPrint(2, AutoMonk.debug,  "\n")
        dg.dPrint(2, AutoMonk.debug, "Looking for parent_limb instance through existing limbs...")
        parent_limb = None

        error_message = "No limb name matches queried parent_name '{}'".format(parent_name)
        for limb in self.limbs:
            dg.dPrint(3, AutoMonk.debug, "limb: '{}'".format(limb))
            dg.dPrint(3, AutoMonk.debug, "limb.name: '{}'".format(limb.name))
            dg.dPrint(3, AutoMonk.debug, "limb.increment: '{}'".format(limb.increment))
            dg.dPrint(3, AutoMonk.debug, "limb.segments: '{}'".format(limb.segments))


            dg.dPrint(3, AutoMonk.debug, "\n")
            dg.dPrint(3, AutoMonk.debug, "Checking if this limb matches '{}' '{}' '{}'...".format(parent_name, parent_increment, parent_segment))
            if limb.name == parent_name:
                dg.dPrint(4, AutoMonk.debug, "limb.name matches parent_name '{}'".format(limb.name))

                error_message = "No limb increment matches queried parent_increment '{}'".format(parent_increment)
                if limb.increment == parent_increment:
                    dg.dPrint(5, AutoMonk.debug, "limb.increment matches parent_increment '{}'".format(limb.increment))

                    error_message = "No limb segments matches queried parent_segment '{}'".format(parent_segment)
                    if limb.segments >= parent_segment:
                        dg.dPrint(6, AutoMonk.debug, "parent_segment exists since limb.segments is ('{}')".format(limb.segments))
                        parent_limb = limb
                    else:
                        dg.dPrint(6, AutoMonk.debug, "parent_segment is out of limb.segments' range ('{}')".format(limb.segments))
                else:
                    dg.dPrint(5, AutoMonk.debug, "limb.increment '{}' doesn't match parent_increment '{}'".format(limb.increment, parent_increment))
            else:
                dg.dPrint(4, AutoMonk.debug, "limb.name '{}' doesn't match parent_name '{}'".format(limb.name, parent_name))


        dg.dPrint(2, AutoMonk.debug, "\n")
        dg.dPrint(2, AutoMonk.debug, "parent_limb: '{}'".format(parent_limb))

        if parent_limb:
            dg.dPrint(3, AutoMonk.debug, "Found parent_limb's instance: '{}'".format(parent_limb))
        else:
            dg.dPrint(3, AutoMonk.debug, "Unable to find any parent_limb instance.")
            if parent_name != '' and parent_increment != '':
                print "Error: Queried parent_limb could not be found."
                print error_message
                return


        dg.dPrint(2, AutoMonk.debug,  "\n")
        dg.dPrint(2, AutoMonk.debug, "Creating new_limb instance...")
        new_limb = Limbs(new_limb_name, parent_limb)
        if new_limb:
            dg.dPrint(3, AutoMonk.debug, "new_limb: '{}'".format(new_limb) )



        if parent_limb:
            dg.dPrint(2, AutoMonk.debug, "Updating parent_limb '{}'s children list with new_limb '{}' (name: {}, increment: {})...".format(parent_limb, new_limb, parent_limb.name, parent_limb.increment))
            parent_limb.children.append(new_limb)
            dg.dPrint(2, AutoMonk.debug, "parent_limb.children:")
            for parent_limb_child in parent_limb.children:
                dg.dPrint(3, AutoMonk.debug, parent_limb_child)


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

        dg.dPrint(2, AutoMonk.debug, "\n")
        dg.dPrint(2, AutoMonk.debug, "Creating all {}s...".format(item_type))


        for limb in self.limbs:
            ################ Print Argument Inputs ################
            dg.dPrint(3, AutoMonk.debug, "\n")
            dg.dPrint(3, AutoMonk.debug, "limb.name: '{}'".format(limb.name))
            dg.dPrint(3, AutoMonk.debug, "limb.increment: '{}'".format(limb.increment))
            dg.dPrint(3, AutoMonk.debug, "limb.parent: '{}'".format(limb.parent))
            dg.dPrint(3, AutoMonk.debug, "limb.joints: '{}'".format(limb.joints))
            dg.dPrint(3, AutoMonk.debug, "limb.controllers: '{}'".format(limb.joints))


            dg.dPrint(4, AutoMonk.debug, "Creating '{} {}' {}s...".format(limb.name, limb.increment, item_type))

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
                print "Error: No item were created"
                return
            dg.dPrint(3, AutoMonk.debug, "items: {}".format(items))

            root_item = items[0]
            dg.dPrint(3, AutoMonk.debug, "\n")
            dg.dPrint(3, AutoMonk.debug, "root_item: {}".format(root_item))


            ################ Create Parent Item ################
            if limb.parent:
                parent_items = None
                if item_type == 'guide':
                    dg.dPrint(5, AutoMonk.debug, "Looking for parent_items from '{}'...".format(limb.parent))
                    parent_items = limb.parent.guides

                elif item_type == 'joint':
                    dg.dPrint(5, AutoMonk.debug, "Looking for parent_items from '{}'...".format(limb.parent))
                    parent_items = limb.parent.joints

                elif item_type == 'controller':
                    dg.dPrint(5, AutoMonk.debug, "Looking for parent_controller from '{}'...".format(limb.parent))
                    parent_items = limb.parent.controllers
                dg.dPrint(3, AutoMonk.debug, "parent_items: {}".format(parent_items))

                ################ Parent Item to Parent Item ################
                if parent_items and parent_items != '':
                    dg.dPrint(4, AutoMonk.debug, "Found parent_items: '{}'".format(parent_items))
                    dg.dPrint(4, AutoMonk.debug, "Looking for parent_item number '{}'...".format(limb.parent_increment))

                    parent_item = parent_items[limb.parent_increment-1]
                    if maya.cmds.objExists(parent_item) == 0:
                        print "Error: parent_item '{}' doesn't exist".format(parent_item)
                        return

                    dg.dPrint(5, AutoMonk.debug, "Parenting item '{}' to limb.parent.controller '{}'...".format(root_item, parent_item))
                    maya.cmds.parent(root_item, parent_item, r=True)


            ################ Offset Item ################
            dg.dPrint(3, AutoMonk.debug, "Getting offset value for '{}' typed limbs...".format(limb.name))
            limb_offset = self.get_limb_offset(limb.name)
            dg.dPrint(3, AutoMonk.debug, "limb_offset: '{}'".format(limb_offset))

            dg.dPrint(3, AutoMonk.debug, "Offsetting root_item '{}' from limb_offset value '{}'...".format(root_item, limb_offset))
            maya.cmds.xform(root_item, translation=limb_offset, relative=True)
            # maya.cmds.setAttr('{}.t'.format(root_item), limb_offset[0], limb_offset[1], limb_offset[2])


    def create_all_guides(self):
        AutoMonk.create_all_items(self, 'guide')

    def create_all_joints(self):
        AutoMonk.create_all_items(self, 'joint')

    def create_all_controllers(self):
        AutoMonk.create_all_items(self, 'controller')