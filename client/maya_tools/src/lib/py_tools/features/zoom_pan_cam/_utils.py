from maya import cmds as cmds


def get_current_camera():

    model_panel = cmds.getPanel(wf=True)
    if cmds.getPanel(wf=True) not in cmds.getPanel(type='modelPanel'):
        raise RuntimeError("Please select a viewer !")
    camera = cmds.modelPanel(model_panel, q=True, camera=True)
    camera = (cmds.listRelatives(camera, allDescendents=True, fullPath=True) or []) + [camera]
    camera = [cmds.ls("%s" % c, cameras=True, long=True) for c in camera]
    camera = [c[0] for c in camera if c]
    if camera:
        camera = camera[0]
    else:
        camera = cmds.ls("*", cameras=True, long=True)[0]
    print(camera)
    return camera
