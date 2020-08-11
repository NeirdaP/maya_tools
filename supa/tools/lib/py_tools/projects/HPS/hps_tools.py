from smks_core.rigging import name
from smks_core.utils.maya import references
# import maya.cmds as mc
import logging

SPACE = ' ' * 4


def save_declination(declination_name, base_name='ace'):
    # name.rename_hik(base_name, declination_name)

    ref_nodes = references.get_references(2)
    logging.info('ref_nodes: {}'.format(ref_nodes))
    for ref_node in ref_nodes:
        logging.info("{}- {}".format(SPACE, ref_node))
        logging.info("{}Looking for '{}' in ref node's name...".format(
            SPACE * 2, base_name))
        if base_name in ref_node:
            references.rename_reference(
                ref_node, search='{}_'.format(declination_name), replace='')
