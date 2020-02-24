import copy
import logging
import maya.cmds as mc
import maya.mel as mel
from . import exceptions, lib
from supa.tools.lib.py_tools.maya import xforms


SPACE = ' ' * 4


def create_poly_ribbon_from_items(
        items, normal=(0, 0, 1), unite=False, base_name='new_reverse'):
    """Create ribbon from items."""
    sizes = []
    planes = []
    merge_squences = [(1, 0), (3, 2)]
    height = 0.02
    for i, item in enumerate(items):
        logging.info("{}- {}: {}".format(SPACE, i, item))
        item_short = item.split('|')[-1]
        logging.info("{}item_short: {}".format(SPACE * 2, item_short))
        last_index = int(i) - 1
        next_index = int(i) + 1
        if last_index < len(items):
            last_index = int(i)
        if next_index > len(items) - 1:
            next_index = int(i)
        logging.info('{}last_index: {}'.format(SPACE * 2, last_index))
        logging.info('{}next_index: {}'.format(SPACE * 2, next_index))

        last_item = items[last_index]
        next_item = items[next_index]
        logging.info('{}last_item: {}'.format(SPACE * 2, last_item))
        logging.info('{}next_item: {}'.format(SPACE * 2, next_item))

        plane_size = xforms.get_distance_between_items(
            items[last_index], items[next_index])
        logging.info('{}plane_size: {}'.format(SPACE * 3, plane_size))
        if sizes and not plane_size:
            plane_size = sizes[-1]

        matrix = mc.xform(item, q=True, ws=True, matrix=True)

        new_plane, plane_node = mc.polyPlane(
            w=plane_size,
            h=height,
            sx=1, sy=1, ax=normal,
            cuv=2, ch=1, n='_'.join([item_short, 'geo']))
        mc.xform(new_plane, ws=True, matrix=matrix)

        if i:
            last_plane = planes[-1]
            for last_vi, new_vi in merge_squences:
                last_vtx = '{}.vtx[{}]'.format(last_plane, last_vi)
                new_vtx = '{}.vtx[{}]'.format(new_plane, new_vi)

                mc.select(last_vtx, new_vtx, r=True)
                mel.eval('MergeToCenter')

        planes.append(new_plane)
        sizes.append(plane_size)

    if unite:
        ribbon_geo = mc.polyUnite(
            planes, n='_'.join([base_name, 'ribbon', 'geo']), ch=False)
        logging.info('ribbon_geo: {}'.format(ribbon_geo))
        mc.polyMergeVertex(d=0.0001, ch=False)
        mc.select(clear=True)
        return [ribbon_geo]
    else:
        return planes


def create_nurbs_ribbon_from_items(
        items, normal=(0, 0, 1), unite=False, base_name='new_reverse'):

    up_dict = copy.deepcopy(lib.UP_DICT)
    if normal not in up_dict:
        raise exceptions.NormalError(
            'Given normal has no definition in up_dict.')
    lines = []
    for i, item in enumerate(items):
        up_dir = up_dict.get(normal)
        new_line = mc.curve(
            d=1, p=[[_ * -1 for _ in up_dir], up_dir], k=(0, 1),
            n='_'.join([base_name, str(i), 'crv']))
        lines.append(new_line)
