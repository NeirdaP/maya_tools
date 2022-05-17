import maya.cmds as cmds


def generate_curve_from_msh(wire_name, selected_edges):
    print(selected_edges)

    for edges in selected_edges:
        cmds.polyToCurve(form=3, degree=3, conformToSmoothMeshPreview=0, n=wire_name + "_wire")
        cmds.delete(wire_name + "_wire", ch=True)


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


def create_wire_bs(wire_name, msh_from_edges):
    print(msh_from_edges)
    cmds.duplicate(msh_from_edges, n='{}'.format(msh_from_edges) + '_{}'.format(wire_name) + "_wire_bs")


@property
def selected_edges():
    return self.selected_edges()


@property
def _msh_from_curve(self):
    msh = selected_edges[0].split('.')[0]
    return self.msh
