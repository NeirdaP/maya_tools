import maya.cmds as cmds


def generate_curve_from_msh():
    sel = cmds.ls(sl=True)

    for edges in sel:
        cmds.polyToCurve(form=3, degree=3, conformToSmoothMeshPreview=0)
