import maya.cmds
import logging


class Builder(object):
    '''
    Class that holds every maya commands to build maya items or interact with
    maya (confirm dialogs etc..)
    '''

    def __init__(self):
        super(Builder, self).__init__()

    def add_new_namespace(self, namespace):
        logging.debug("Adding new namespace: '{}'...".format(namespace))
        absolute_namespace = maya.cmds.namespaceInfo(namespace, an=True)
        logging.debug("absolute_namespace: {}".format(absolute_namespace))

        logging.debug(
            "Checking if namespace '{}' exists...".format(namespace))
        logging.debug(maya.cmds.namespace(exists=namespace))

        if maya.cmds.namespaceInfo(cur=True) == namespace:
            raise NameError(
                "New namespace name is already used by current namespace.")
        elif maya.cmds.namespace(exists=namespace) == 1:
            logging.debug("namespace '{}' already exist.".format(namespace))
            absolute_namespace = maya.cmds.namespaceInfo(namespace, an=True)
        else:
            maya.cmds.refresh()
            absolute_namespace = maya.cmds.namespace(add=namespace)
            # return absolute_namespace.split(':')[-1]

        return absolute_namespace

    def set_namespace(self, namespace):
        logging.debug("namespace: {}".format(namespace))

        if namespace == '':
            raise NameError(
                "Empty namespace '{}' provided".format(namespace))

        logging.debug(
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
        maya.cmds.namespace(set=short_namespace)

    def delete_namespace(self, namespace):
        logging.debug("Deleting namespace '{}'...".format(namespace))
        maya.cmds.namespace(dnc=True, rm=namespace)

    def file_override_dialog(self, message):
        override = 'Override'
        cancel = 'Cancel'

        user_choice = maya.cmds.confirmDialog(
            title='Warning', icn='warning', message=message,
            button=[override, cancel], defaultButton=override,
            cancelButton=cancel, dismissString=cancel)
        save_file = 0
        if user_choice == override:
            save_file = 1
        elif user_choice == cancel:
            logging.debug('Saving has been cancelled by user.')
        else:
            logging.debug('Unrecognized input. Saving has been aborted.')

        return save_file

    def get_rotate_from_orient(self, orient=[0, 0, 0]):
        if orient == [0, 0, 0]:
            logging.debug("Error: No orient specified.")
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
            logging.debug("Unrecognized orient")
            return None

    def _create_items(
            self, side='', name='', segments=0, offset=[0, 0, 0],
            orient=[0, 0, 0], length=0, radius=0, parent_item='',
            item_type=''):
        """Create items ('root', l_leg', 'c_spine', etc...)."""
        logging.debug("Arguments:")
        logging.debug("side: '{}'".format(side))
        logging.debug("name: '{}'".format(name))
        logging.debug("segments: '{}'".format(segments))
        logging.debug("parent_item: '{}'\n".format(parent_item))
        logging.debug("item_type: '{}'".format(item_type))
        logging.debug('')

        # Get Suffix
        logging.debug("Defining suffix from item_type...")
        suffix = item_type[:-1]
        logging.debug("suffix: '{}'".format(suffix))

        # Get offset_rotation
        logging.debug(
            "Calculating limb's orientation from start/end coordinates...")
        offset_rotation = self.get_rotate_from_orient(orient)
        logging.debug("offset_rotation: '{}'".format(offset_rotation))

        # Items Creation
        logging.debug("Creating items...")
        items = []
        for i in range(0, segments):
            logging.debug("Defining item_name from name and suffix...")
            item_name = '_'.join([name, suffix])
            if segments > 1:
                item_name = '_'.join([name, str(i + 1), suffix])
            logging.debug("item_name: '{}'".format(item_name))

            item = ''

            # Clear selection
            maya.cmds.select(cl=True)

            # Item Types (guides, joints, groups, controllers...)
            if item_type == 'guides':
                item = maya.cmds.joint(n=item_name, radius=radius)
                sphere_transform = maya.cmds.sphere(
                    n=item_name + '_sphere',
                    radius=radius / 2)[0]
                sphere_shape = maya.cmds.listRelatives(
                    sphere_transform, s=True, c=True)[0]
                maya.cmds.parent(sphere_shape, item, s=True, r=True)
                maya.cmds.delete(sphere_transform)
            elif item_type == 'joints':
                item = maya.cmds.joint(n=item_name, radius=radius)
            elif item_type == 'groups':
                item = maya.cmds.group(em=True, n=item_name)
            elif item_type == 'controllers':
                controller_nodes = maya.cmds.circle(
                    normal=[1, 0, 0], n=item_name)
                controller = ''
                if len(controller_nodes) > 0:
                    controller = controller_nodes[0]
                item = controller
            logging.debug("Created item: '{}'".format(item))

            # Reduce Radius
            radius *= 0.8

            if maya.cmds.objExists(item) == 0:
                logging.error(
                    "No item was created. (item: '{}' doesn't exist)"
                    .format(item))
                return

            if parent_item:
                if maya.cmds.objExists(parent_item) == 0:
                    logging.error(
                        "parent_item '{}' doesn't exist"
                        .format(parent_item))
                else:
                    logging.debug(
                        "Parenting item '{}' to parent_item '{}'..."
                        .format(item, parent_item))
                    item = maya.cmds.parent(item, parent_item)[0]
                    parent_item = item

            # Offsetting and orienting items
            if not items:
                # First item specific instructions
                logging.debug(
                    "Applying offset '{}' to item '{}'..."
                    .format(offset, item))
                maya.cmds.setAttr('{}.t'.format(item), 0, 0, 0)
                maya.cmds.move(offset[0], offset[1], offset[2], item, r=True)
                maya.cmds.xform(item, ws=True, ro=offset_rotation)
            else:
                # Every other item generic instructions

                # Calculate segment placement
                logging.debug(
                    "Calculating segment placement from length ('{}') and "
                    "segments -1 ('{}'-1)..."
                    .format(length, segments))
                segment_placement = [length / (float(segments) - 1), 0, 0]
                logging.debug(
                    "segment_placement: '{}'".format(segment_placement))

                # Apply Segment placement
                logging.debug(
                    "Applying segment_placement to item '{}'...".format(item))
                maya.cmds.setAttr(
                    '{}.t'.format(item),
                    segment_placement[0],
                    segment_placement[1],
                    segment_placement[2])
                maya.cmds.setAttr('{}.r'.format(item), 0, 0, 0)

                # Set joint orient
                joint_orient_attribute = '{}.jo'.format(item)
                if maya.cmds.objExists(joint_orient_attribute):
                    maya.cmds.setAttr(joint_orient_attribute, 0, 0, 0)

            items.append(item)

        logging.debug("items: '{}'".format(items))

        return items

    def create_groups(
            self, side, name, segments, offset, orient, length, radius,
            parent_item):
        logging.debug('Creating group...')
        return self._create_items(
            side, name, segments, offset, orient, length, radius, parent_item,
            'groups')

    def create_guides(
            self, side, name, segments, offset, orient, length, radius,
            parent_item):
        logging.debug('Creating guide...')
        return self._create_items(
            side, name, segments, offset, orient, length,
            radius, parent_item, 'guides')

    def create_joints(
            self, side, name, segments, offset, orient, length, radius,
            parent_item):
        logging.debug('Creating joint...')
        return self._create_items(
            side, name, segments, offset, orient, length, radius, parent_item,
            'joints')

    def create_controllers(
            self, side, name, segments, offset, orient, length, radius,
            parent_item):
        logging.debug('Creating controller...')
        return self._create_items(
            side, name, segments, offset, orient, length, radius, parent_item,
            'controllers')

    def _offset_items(self, items, offset=[0, 0, 0]):
        for item in items:
            logging.debug(
                "Applying offset '{}' to item '{}'...".format(offset, item))
            maya.cmds.xform(item, r=True, t=offset)

    def offset_guides(self, items, offset=[0, 0, 0]):
        self._offset_items(items, offset)

    def offset_joints(self, items, offset=[0, 0, 0]):
        self._offset_items(items, offset)

    def offset_groups(self, items, offset=[0, 0, 0]):
        self._offset_items(items, offset)

    def offset_controllers(self, items, offset=[0, 0, 0]):
        self._offset_items(items, offset)

    def get_translates(self, guide):
        logging.debug(
            "Querying translates from guide '{}'...".format(guide))
        return maya.cmds.xform(guide, q=True, ws=True, t=True)

    def apply_translates(self, guide, translates=[0, 0, 0]):
        logging.debug(
            "Applying translates '{}' to guide '{}'..."
            .format(translates, guide))
        return maya.cmds.xform(guide, translates, ws=True, t=True)

    def get_rotates(self, guide):
        logging.debug("Querying rotates from guide '{}'...".format(guide))
        return maya.cmds.xform(guide, q=True, ws=True, t=True)

    def apply_rotates(self, guide, rotates=[0, 0, 0]):
        logging.debug(
            "Applying rotates '{}' to guide '{}'...".format(rotates, guide))
        return maya.cmds.xform(guide, rotates, ws=True, t=True)

    def get_scales(self, guide):
        logging.debug("Querying scales from guide '{}'...".format(guide))
        return maya.cmds.xform(guide, q=True, ws=True, t=True)

    def apply_scales(self, guide, scales=[1, 1, 1]):
        logging.debug(
            "Applying scales '{}' to guide '{}'...".format(scales, guide))
        return maya.cmds.xform(guide, scales, ws=True, t=True)
