import logging
import maya.cmds as mc
from supa.tools.lib.py_tools.maya import attributes

reload(attributes)


SPACE = ' ' * 4


def report_attributes(deformer, dest_item):
    if not mc.objExists(deformer):
        logging.error('Given deformer {} does not exist.'.format(deformer))
        return False

    if not mc.objExists(dest_item):
        logging.error('Given dest_item {} does not exist.'.format(dest_item))
        return False

    logging.info('deformer: {}'.format(deformer))
    logging.info('dest_item: {}'.format(dest_item))

    try:
        mc.undoInfo(openChunk=True)
        # get attr list
        deformer_attributes = mc.listAttr(deformer, k=True, v=True)
        if not deformer_attributes:
            logging.error(
                'Unable to find any deformer attribute from deformer {}.'.format(
                    deformer))
            return False

        new_leader_attr = attributes.add_attr(
            dest_item,
            'separator',
            deformer.upper())
        logging.info('deformer_attributes:')
        for deformer_attribute in deformer_attributes:
            logging.info('{}- {}'.format(SPACE, deformer_attribute))
            if '.' not in deformer_attribute:
                logging.info(
                    "{}Creating new '{}' attribute on dest_item...".format(
                        SPACE * 2, deformer_attribute))
                full_src_attribute = '.'.join([deformer, deformer_attribute])
                new_leader_attr = attributes.add_attr(
                    dest_item,
                    'double',
                    '_'.join([deformer, deformer_attribute]),
                    nn=deformer_attribute,
                    dv=mc.getAttr(full_src_attribute))
                mc.connectAttr(
                    new_leader_attr, full_src_attribute)
            else:
                logging.info('{}Ignored.'.format(SPACE * 2))

    finally:
        mc.undoInfo(closeChunk=True)
    return True
