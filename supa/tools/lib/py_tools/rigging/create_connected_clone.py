import traceback
import logging
import maya.cmds as mc


def create_connected_clone(original_root_object, search, replace):
    logger = logging.getLogger('|')
    logger.setLevel(logging.DEBUG)

    if not original_root_object:
        message = ("Please select an object to clone first.")
        raise RuntimeError(message)

    if not mc.objExists(original_root_object):
        raise RuntimeError(
            "Given original_root_object '{}' does not exist.\n"
            .format(original_root_object))

    if type(search) is 'str':
        message = (
            "Given 'search' argument is of type '{}' instead of 'str'\n"
            .format(type(search)))
        raise RuntimeError(message)

    if type(replace) is 'str':
        message = (
            "Given 'replace' argument is of type '{}' instead of 'str'\n"
            .format(type(replace)))
        raise RuntimeError(message)

    allowed_types = ('transform', 'joint')
    original_objects = [original_root_object]

    original_relatives = mc.listRelatives(
        original_root_object, type='transform', ad=True)

    original_objects += original_relatives

    logger.debug('original_objects: {}'.format(original_objects))

    # duplicate object and it's shape
    print '\nduplicating original_objects...'
    duplicated_objects = mc.duplicate(original_root_object, rc=True)
    if len(duplicated_objects) != 1:
        print "Warning: More than 1 object was duplicated"

    clone_root_object = duplicated_objects[0]
    logger.debug(
        'Sucessfully duplicated original_root_object "{}" as "{}" '
        'and all of its children\n'
        .format(original_root_object, clone_root_object))

    cloned_objects = [clone_root_object]

    cloned_relatives = mc.listRelatives(
        clone_root_object, type='transform', ad=True)
    cloned_objects += cloned_relatives

    logger.debug('cloned_objects: {}'.format(cloned_objects))

    # unparent
    print "\nunparenting clone_root_object '{}'...".format(clone_root_object)
    try:
        mc.parent(clone_root_object, world=True)
    except Exception:
        traceback.print_exc()

    print "(original_object) | (cloned_object)"
    for original_object, cloned_object in zip(
            original_objects, cloned_objects):
        print "\n'{}' | '{}'".format(original_object, cloned_object)

        object_type = mc.objectType(cloned_object)
        if object_type not in allowed_types:
            print(
                "\nWarning: {} is of type '{}' which is not an allowed type. "
                "Skipped\n".format(cloned_object, object_type))
        else:
            logger.debug('Connecting attributes...')
            transform_attributes = [
                'tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz']
            attributes = transform_attributes

            custom_attributes = mc.listAttr(
                original_object, userDefined=True, settable=True,
                unlocked=True, keyable=True, connectable=True, visible=True)
            if custom_attributes:
                attributes = transform_attributes + custom_attributes

            for attribute in attributes:
                original_attr = '{}.{}'.format(original_object, attribute)
                clone_attr = '{}.{}'.format(cloned_object, attribute)

                original_value = mc.getAttr(original_attr)
                clone_value = mc.getAttr(clone_attr)

                original_value_type = type(original_value)
                clone_value_type = type(clone_value)

                logger.debug(
                    "original_value type: {}".format(original_value_type))

                logger.debug(
                    "clone_value type: {}".format(clone_value_type))

                valid_types = (float, int)
                valid = 0
                for valid_type in valid_types:
                    if isinstance(original_value, valid_type):
                        valid = 1

                if valid:
                    delta = original_value - clone_value
                    tolerance = 0.0001

                    if delta > tolerance or delta < (-1 * tolerance):
                        logger.debug(
                            "Error: clone_attr's value '{}' is different "
                            "from original_attr's value '{}'"
                            .format(clone_value, original_value))
                        print(
                            "Skipping connection from clone_attr '{}' to "
                            "original_attr '{}'"
                            .format(clone_attr, original_attr))

                logger.debug(
                    ' --> {} ...'.format(clone_attr, original_attr))
                try:
                    mc.connectAttr(clone_attr, original_attr)
                except Exception:
                    traceback.print_exc()

            # Rename original_object
            print '\nrenaming {}...'.format(original_object)
            original_object_rename = original_object.replace(search, replace)
            print(
                'new name will be: {}'
                .format(original_object_rename))
            original_object = mc.rename(
                original_object, original_object_rename)
            print 'renamed into: {}'.format(original_object)

            # Rename cloned_object
            print '\nrenaming {}...'.format(cloned_object)
            if cloned_object.endswith('1'):
                cloned_object_rename = cloned_object[:-1]
            else:
                cloned_object_rename = cloned_object

            print 'new name will be: {}'.format(cloned_object_rename)
            cloned_object = mc.rename(cloned_object, cloned_object_rename)
            print 'renamed into: {}'.format(cloned_object)
