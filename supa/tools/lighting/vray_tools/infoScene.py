import maya.cmds as cmds
import os
import os.path
import maya.mel as mel

def infoScene(filter):
    #   if filter=0 ---->   ne filtre pas les "="
    #   if filter=1 ---->   filtre les nom si il y a des "=" et enleve la version
    sceneDirName = cmds.file(sceneName=True , q=True)
    dirName = os.path.dirname(sceneDirName)
    sceneNameExt = os.path.basename(sceneDirName)
    if filter==1:
        # check if there is an "=" in the name and delete the versionning
        if '=' in sceneNameExt:
            #   print "pouet"
            sceneNameExt_split = sceneNameExt.split('=')
            sceneNameExt  = sceneNameExt_split[1]
    sceneName = os.path.splitext(sceneNameExt)[0]
    if "-Setup" in sceneName:
        print("dept: \"Setup\"")
        sceneName = sceneName.replace("-Setup", "")
    if "-Shad-Anim" in sceneName:
        print("dept: \"Shad-Anim\"")
        sceneName = sceneName.replace("-Shad-Anim", "")
    if "-Shad-Render" in sceneName:
        print("dept: \"Shad-Render\"")
        sceneName = sceneName.replace("-Shad-Render", "")
    return (sceneDirName,dirName,sceneNameExt,sceneName)