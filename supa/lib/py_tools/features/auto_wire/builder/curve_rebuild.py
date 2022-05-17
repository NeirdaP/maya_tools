import maya.cmds as cmds


def curve_rebuild(wire_definition, wire_name):
    print('rebuild curve {}'.format(wire_name))
    if not isinstance(wire_name, (str, unicode)):
        raise TypeError(
            'Expected a wire name of type (str, unicode), got {} (type: {})'.format(
                wire_name, type(wire_name)))
    if not isinstance(wire_definition, int):
        raise TypeError(
            'Expected a wire definition of type int, got {} (type: {})'.format(
                wire_definition, type(wire_definition)))
    cmds.rebuildCurve(wire_name + "_wire", spans=wire_definition, rebuildType=0, degree=3, keepEndPoints=1)
    print('done rebuild curve {}'.format(wire_name))