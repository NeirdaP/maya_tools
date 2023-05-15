#destName = 'Q38_S001_P001_Anim_Cooked:Q38_S001_P001_Anim_Export_CAMS:CAMERA_For_Anim_id0:camera_NEAR_FAR_info.v'
def deleteConnection(destName):
    import maya.cmds as cmds

    if cmds.connectionInfo(destName , isDestination=True):
        destination = cmds.connectionInfo(destName , getExactDestination = True)
        if len(destination)>0:
            cmds.delete(destination , icn=True) 