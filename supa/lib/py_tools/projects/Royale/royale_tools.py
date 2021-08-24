import maya.cmds as mc
import pymel.core as pm
from smks_core.utils.maya import display
from smks_core.pipe import tools as pipe_tools


def detect_color_change(
        attr_name='placer_Ctrl.color', item='DEFORM', searched_key='color'):
    """Function to be run when team color attribute changes"""
    color = 'red' if mc.getAttr(attr_name) else 'blue'
    display.message('Setting color to {}'.format(color))
    # mc.setAttr(
    #     vrayUserAttr,
    #     'ASSETNAME=King;TYPENAME=CHARS;King=sel;color={}'.format(color),
    #     type='string')
    pipe_tools.update_vray_attr_sub_value(
        item, searched_key=searched_key, new_value=color)


def set_script_job(attr_name='placer_Ctrl.color'):
    """Create a new script job to watch over team color attribute changes"""
    mc.scriptJob(attributeChange=[attr_name, detect_color_change])


def parent_cape_offsets(side='l'):
    l_items = pm.ls('{}_cape*skin'.format(side))
    c_items = pm.ls('c_cape*skin')
    for l_item, c_item in zip(l_items, c_items):
        pm.parent(l_item, c_item)
