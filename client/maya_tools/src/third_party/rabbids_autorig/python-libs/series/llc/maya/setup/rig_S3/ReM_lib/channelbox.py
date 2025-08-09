__author__ = 'Remy Dereux'


import maya.cmds as mc
import maya.mel as mel


def getSelectedAttributes():
    """ get selected attributes in channel box """
    # init
    selected_attributes = []
    cb = mel.eval('global string $gChannelBoxName; $temp=$gChannelBoxName;')
    # main
    main_obj = mc.channelBox(cb, q=True, mol=True) or []
    main_attr = mc.channelBox(cb, q=True, sma=True) or []
    # shapes
    shape_obj = mc.channelBox(cb, q=True, sol=True) or []
    shape_attr = mc.channelBox(cb, q=True, ssa=True) or []
    # outputs
    output_obj = mc.channelBox(cb, q=True, ool=True) or []
    output_attr = mc.channelBox(cb, q=True, soa=True) or []
    # inputs
    input_obj = mc.channelBox(cb, q=True, hol=True) or []
    input_attr = mc.channelBox(cb, q=True, sha=True) or []
    # if multiple selection
    if len(main_obj) > 1:
        mc.warning('Return only the attributes of the first object selected')
    # list selected attributes
    for attr in main_attr:
        selected_attributes.append(main_obj[0] + '.' + attr)
    for attr in shape_attr:
        selected_attributes.append(shape_obj[0] + '.' + attr)
    for attr in output_attr:
        selected_attributes.append(output_obj[0] + '.' + attr)
    for attr in input_attr:
        selected_attributes.append(input_obj[0] + '.' + attr)
    return selected_attributes