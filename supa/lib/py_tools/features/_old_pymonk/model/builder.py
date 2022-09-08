import ast
import re
import json
from smks_core.logging import LOGGER
import maya.cmds as mc
# from maya_tools.supa.lib.py_tools.features.pymonk.model.limbs import lib
from smks_core.utils.maya import attributes


def undoable(func):
    """Decorator that allows user notification for any raise exception."""
    def inner(*args, **kwargs):
        LOGGER.debug(
            "Applying 'undoable' decorator to func: {}...".format(
                func.__name__))
        mc.undoInfo(openChunk=True)
        try:
            func(*args, **kwargs)
        finally:
            mc.undoInfo(closeChunk=True)
    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner


class Builder(object):
    """
    Class that holds every maya commands to build maya items or interact with
    maya (confirm dialogs etc..).
    """

    #  __  ___      ___    __            ___ ___       __   __   __
    # /__`  |   /\   |  | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # .__/  |  /~~\  |  | \__,     |  | |___  |  |  | \__/ |__/ .__/
    #
    @staticmethod
    def get_dict_from_str(config_str):
        LOGGER.debug('config_str ({}): {}'.format(
            type(config_str), config_str))
        print(('ast.literal_eval(json.loads({}))'.format(config_str)))
        safe_config_str = re.sub(r"<[^>]*>", r'None', config_str)
        config_dict = ast.literal_eval(json.loads(safe_config_str))
        LOGGER.debug('config_dict ({}): {}'.format(
            type(config_dict), config_dict))
        print(('{}'.format('-' * 80)))
        return config_dict

    #          ___
    # | |\ | |  |
    # | | \| |  |
    #
    def __init__(self):
        super(Builder, self).__init__()

        # self._buffer_item = None
        # self._graph_config_attr = None
        # self._hierarchy_config_attr = None

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #
    # @property
    # def buffer_item(self):
    #     """return buffer_item name after creating it if necessary."""
    #     self._buffer_item = lib.BUFFER_ITEM
    #     if not mc.objExists(self._buffer_item):
    #         LOGGER.debug('Buffer item does not exist yet. Creating it...')
    #         self._buffer_item = mc.createNode(
    #             'transform', name=lib.BUFFER_ITEM)
    #         LOGGER.debug('Created buffer_item: {}'.format(self._buffer_item))
    #     LOGGER.debug('self._buffer_item: {}'.format(self._buffer_item))
    #     return self._buffer_item

    # @property
    # def graph_config_attr(self):
    #     """return graph_config_attr name after creating it if necessary."""
    #     self._graph_config_attr = '.'.join(
    #         [self.buffer_item, lib.GRAPH_CONFIG_ATTR])
    #     if not mc.objExists(self._graph_config_attr):
    #         LOGGER.debug(
    #             'Graph Config Attribute does not exist yet. Creating it...')
    #         self._graph_config_attr = attributes.add_attr(
    #             self.buffer_item, 'string', lib.GRAPH_CONFIG_ATTR)
    #         LOGGER.debug('Added self._graph_config_attr: {}'.format(
    #             self._graph_config_attr))
    #     LOGGER.debug('self._graph_config_attr: {}'.format(
    #         self._graph_config_attr))
    #     return self._graph_config_attr

    # @property
    # def hierarchy_config_attr(self):
    #     """return graph_config_attr name after creating it if necessary."""
    #     self._hierarchy_config_attr = '.'.join(
    #         [self.buffer_item, lib.HIERARCHY_CONFIG_ATTR])
    #     if not mc.objExists(self._hierarchy_config_attr):
    #         LOGGER.debug(
    #             'Hierarchy Config Attribute does not exist yet. Creating it...'
    #         )
    #         self._hierarchy_config_attr = attributes.add_attr(
    #             self.buffer_item, 'string', lib.HIERARCHY_CONFIG_ATTR)
    #         LOGGER.debug('Added self._hierarchy_config_attr: {}'.format(
    #             self._hierarchy_config_attr))
    #     LOGGER.debug('self._hierarchy_config_attr: {}'.format(
    #         self._hierarchy_config_attr))
    #     return self._hierarchy_config_attr

    @property
    def graph_config(self):
        return self.get_dict_from_str(mc.getAttr(self.graph_config_attr))

    @graph_config.setter
    def graph_config(self, position_dict):
        # convert to string
        position_str = json.dumps(str(position_dict))
        LOGGER.debug('position_str: {}'.format(position_str))
        attributes.update_attr(
            self.graph_config_attr, position_str, replace=True)

    @property
    def hierarchy_config(self):
        return self.get_dict_from_str(mc.getAttr(self.hierarchy_config_attr))

    @hierarchy_config.setter
    def hierarchy_config(self, hierarchy_config):
        LOGGER.debug('hierarchy_config: {}'.format(hierarchy_config))
        hierarchy_config_str = json.dumps(str(hierarchy_config))
        LOGGER.debug('hierarchy_config_str: {}'.format(hierarchy_config_str))
        attributes.update_attr(
            self.hierarchy_config_attr, hierarchy_config_str, replace=True)

    # Public methods ##########################################################
    def add_new_namespace(self, namespace):
        LOGGER.debug("Adding new namespace: '{}'...".format(namespace))
        absolute_namespace = mc.namespaceInfo(namespace, an=True)
        LOGGER.debug("absolute_namespace: {}".format(absolute_namespace))

        LOGGER.debug(
            "Checking if namespace '{}' exists...".format(namespace))
        LOGGER.debug(mc.namespace(exists=namespace))

        if mc.namespaceInfo(cur=True) == namespace:
            raise NameError(
                "New namespace name is already used by current namespace.")
        elif mc.namespace(exists=namespace) == 1:
            LOGGER.debug("namespace '{}' already exist.".format(namespace))
            absolute_namespace = mc.namespaceInfo(namespace, an=True)
        else:
            mc.refresh()
            absolute_namespace = mc.namespace(add=namespace)
            # return absolute_namespace.split(':')[-1]

        return absolute_namespace

    def set_namespace(self, namespace):
        LOGGER.debug("namespace: {}".format(namespace))

        if namespace == '':
            raise NameError(
                "Empty namespace '{}' provided".format(namespace))

        LOGGER.debug(
            "Setting current namespace to: '{}'...".format(namespace))

        short_namespace = namespace
        if namespace != ':':
            namespace_parts = namespace.split(':')
            if len(namespace_parts) > 1:
                short_namespace = namespace_parts[-1]
            elif len(namespace_parts) == 0:
                short_namespace = namespace[0]
            else:
                namespace = None
        mc.namespace(set=short_namespace)

    def delete_namespace(self, namespace):
        LOGGER.debug("Deleting namespace '{}'...".format(namespace))
        mc.namespace(dnc=True, rm=namespace)

    def file_override_dialog(self, message):
        override = 'Override'
        cancel = 'Cancel'

        user_choice = mc.confirmDialog(
            title='Warning', icn='warning', message=message,
            button=[override, cancel], defaultButton=override,
            cancelButton=cancel, dismissString=cancel)
        save_file = 0
        if user_choice == override:
            save_file = 1
        elif user_choice == cancel:
            LOGGER.debug('Saving has been cancelled by user.')
        else:
            LOGGER.debug('Unrecognized input. Saving has been aborted.')

        return save_file

    def get_rotate_from_orient(self, orient=[0, 0, 0]):
        if orient == [0, 0, 0]:
            LOGGER.debug("Error: No orient specified.")
            return [0, 0, 0]
        elif orient == [1, 0, 0]:
            return [0, 0, 0]
        elif orient == [-1, 0, 0]:
            return [0, 0, 180]
        elif orient == [0, 1, 0]:
            return [0, 0, 90]
        elif orient == [0, -1, 0]:
            return [0, 0, -90]
        elif orient == [0, 0, 1]:
            return [0, -90, 0]
        elif orient == [0, 0, -1]:
            return [0, 90, 0]
        else:
            LOGGER.debug("Unrecognized orient")
            return None

    def _create_items(
            self, side='', name='', segments=0, offset=[0, 0, 0],
            orient=[0, 0, 0], length=0, radius=0, parent_item='',
            item_type=''):
        """Create items ('root', l_leg', 'c_spine', etc...)."""
        LOGGER.debug("Arguments:")
        LOGGER.debug("side: '{}'".format(side))
        LOGGER.debug("name: '{}'".format(name))
        LOGGER.debug("segments: '{}'".format(segments))
        LOGGER.debug("parent_item: '{}'\n".format(parent_item))
        LOGGER.debug("item_type: '{}'".format(item_type))
        LOGGER.debug('')

        # Get Suffix
        LOGGER.debug("Defining suffix from item_type...")
        suffix = item_type[:-1]
        LOGGER.debug("suffix: '{}'".format(suffix))

        # Get offset_rotation
        LOGGER.debug(
            "Calculating limb's orientation from start/end coordinates...")
        offset_rotation = self.get_rotate_from_orient(orient)
        LOGGER.debug("offset_rotation: '{}'".format(offset_rotation))

        # Items Creation
        LOGGER.debug("Creating items...")
        items = []
        for i in range(0, segments):
            LOGGER.debug("Defining item_name from name and suffix...")
            item_name = '_'.join([name, suffix])
            if segments > 1:
                item_name = '_'.join([name, str(i + 1), suffix])
            LOGGER.debug("item_name: '{}'".format(item_name))

            item = ''

            # Clear selection
            mc.select(cl=True)

            # Item Types (guides, joints, groups, controllers...)
            if item_type == 'guides':
                item = mc.joint(n=item_name, radius=radius)
                sphere_transform = mc.sphere(
                    n=item_name + '_sphere',
                    radius=radius / 2)[0]
                sphere_shape = mc.listRelatives(
                    sphere_transform, s=True, c=True)[0]
                mc.parent(sphere_shape, item, s=True, r=True)
                mc.delete(sphere_transform)
            elif item_type == 'joints':
                item = mc.joint(n=item_name, radius=radius)
            elif item_type == 'groups':
                item = mc.group(em=True, n=item_name)
            elif item_type == 'controllers':
                controller_nodes = mc.circle(
                    normal=[1, 0, 0], n=item_name)
                controller = ''
                if len(controller_nodes) > 0:
                    controller = controller_nodes[0]
                item = controller
            LOGGER.debug("Created item: '{}'".format(item))

            # Reduce Radius
            radius *= 0.8

            if mc.objExists(item) == 0:
                LOGGER.error(
                    "No item was created. (item: '{}' doesn't exist)"
                    .format(item))
                return

            if parent_item:
                if mc.objExists(parent_item) == 0:
                    LOGGER.error(
                        "parent_item '{}' doesn't exist"
                        .format(parent_item))
                else:
                    LOGGER.debug(
                        "Parenting item '{}' to parent_item '{}'..."
                        .format(item, parent_item))
                    item = mc.parent(item, parent_item)[0]
                    parent_item = item

            # Offsetting and orienting items
            if not items:
                # First item specific instructions
                LOGGER.debug(
                    "Applying offset '{}' to item '{}'..."
                    .format(offset, item))
                mc.setAttr('{}.t'.format(item), 0, 0, 0)
                mc.move(offset[0], offset[1], offset[2], item, r=True)
                mc.xform(item, ws=True, ro=offset_rotation)
            else:
                # Every other item generic instructions

                # Calculate segment placement
                LOGGER.debug(
                    "Calculating segment placement from length ('{}') and "
                    "segments -1 ('{}'-1)..."
                    .format(length, segments))
                segment_placement = [length / (float(segments) - 1), 0, 0]
                LOGGER.debug(
                    "segment_placement: '{}'".format(segment_placement))

                # Apply Segment placement
                LOGGER.debug(
                    "Applying segment_placement to item '{}'...".format(item))
                mc.setAttr(
                    '{}.t'.format(item),
                    segment_placement[0],
                    segment_placement[1],
                    segment_placement[2])
                mc.setAttr('{}.r'.format(item), 0, 0, 0)

                # Set joint orient
                joint_orient_attribute = '{}.jo'.format(item)
                if mc.objExists(joint_orient_attribute):
                    mc.setAttr(joint_orient_attribute, 0, 0, 0)

            items.append(item)

        LOGGER.debug("items: '{}'".format(items))

        return items

    def create_groups(
            self, side, name, segments, offset, orient, length, radius,
            parent_item):
        LOGGER.debug('Creating group...')
        return self._create_items(
            side, name, segments, offset, orient, length, radius, parent_item,
            'groups')

    def create_guides(
            self, side, name, segments, offset, orient, length, radius,
            parent_item):
        LOGGER.debug('Creating guide...')
        return self._create_items(
            side, name, segments, offset, orient, length,
            radius, parent_item, 'guides')

    def create_joints(
            self, side, name, segments, offset, orient, length, radius,
            parent_item):
        LOGGER.debug('Creating joint...')
        return self._create_items(
            side, name, segments, offset, orient, length, radius, parent_item,
            'joints')

    def create_controllers(
            self, side, name, segments, offset, orient, length, radius,
            parent_item):
        LOGGER.debug('Creating controller...')
        return self._create_items(
            side, name, segments, offset, orient, length, radius, parent_item,
            'controllers')

    def _offset_items(self, items, offset=[0, 0, 0]):
        for item in items:
            LOGGER.debug(
                "Applying offset '{}' to item '{}'...".format(offset, item))
            mc.xform(item, r=True, t=offset)

    def offset_guides(self, items, offset=[0, 0, 0]):
        self._offset_items(items, offset)

    def offset_joints(self, items, offset=[0, 0, 0]):
        self._offset_items(items, offset)

    def offset_groups(self, items, offset=[0, 0, 0]):
        self._offset_items(items, offset)

    def offset_controllers(self, items, offset=[0, 0, 0]):
        self._offset_items(items, offset)

    def get_translates(self, guide):
        LOGGER.debug(
            "Querying translates from guide '{}'...".format(guide))
        return mc.xform(guide, q=True, ws=True, t=True)

    def apply_translates(self, guide, translates=[0, 0, 0]):
        LOGGER.debug(
            "Applying translates '{}' to guide '{}'..."
            .format(translates, guide))
        return mc.xform(guide, translates, ws=True, t=True)

    def get_rotates(self, guide):
        LOGGER.debug("Querying rotates from guide '{}'...".format(guide))
        return mc.xform(guide, q=True, ws=True, t=True)

    def apply_rotates(self, guide, rotates=[0, 0, 0]):
        LOGGER.debug(
            "Applying rotates '{}' to guide '{}'...".format(rotates, guide))
        return mc.xform(guide, rotates, ws=True, t=True)

    def get_scales(self, guide):
        LOGGER.debug("Querying scales from guide '{}'...".format(guide))
        return mc.xform(guide, q=True, ws=True, t=True)

    def apply_scales(self, guide, scales=[1, 1, 1]):
        LOGGER.debug(
            "Applying scales '{}' to guide '{}'...".format(scales, guide))
        return mc.xform(guide, scales, ws=True, t=True)



def refresh (object) :

    #unbuild
    #sortir les children dans un groupe
    children = mc.listRelatives(object, children=True)
    children_grp = mc.grp (n = object + '_children_grp', em = 1 )
    mc.parent (children [0], children_grp)

    #remember infos
    old_guide = mc.duplicate (object, n= object + '_tmp')
    old_ctr = mc.duplicate (ctr, n = object + 'ctr_tmp')

    #delete le guide
    mc.delete (object + '_guide')

    # rebuild_limb
    guide = Builder(object)
    #new_ctr = ctr_guide(object)
    children = mc.listRelatives( object + '_children_grp', children=True)
    mc.parent (children_grp [0], object)
    #copyShape (old_ctr, new_ctr)
