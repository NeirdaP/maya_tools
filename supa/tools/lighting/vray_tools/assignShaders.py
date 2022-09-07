import maya.cmds as cmds
import maya.mel as mel


def detectRLfor_assign(launchProc):
    from .detect_currentRenderLayer import detect_currentRenderLayer

    # detect if the user is the "defaultRenderLayer"
    #   detect_currentRenderLayer(mode , runDef ):
    #   mode = 0 -----> the current render layer have to be the 'defaultRenderLayer'
    #   mode = 1 -----> the current render Layer have to an other Render Layer than the 'defaultRenderLayer'
    detect_currentRenderLayer( 1, launchProc)


def assign(mode , shader):
    print("----->   def assign(mode , shader):  <-----\n")
    print(("mode = "+str(mode)+"\n"))
    print(("shader = "+shader+"\n"))
    print("\n")
    
    #mode = 0 : list all SG
    #mode = 1 : list selected SG
    # mode=0
    #   shader = 'VRayMtl3'

    listSGs = listSG(mode)
    assignToSG(listSGs , shader)


def listSG(mode):
    print("----->   listSG(mode):  <-----\n")
    print(("mode = "+str(mode)+"\n"))
    print("\n")
    
    #mode = 0 : list all SG
    #mode = 1 : list selected SG
    global lsAllSG
    lsAllSG=[]
    
    if mode==0:
        lsAllSG = cmds.ls(type='shadingEngine')
        lsAllSG.remove('initialParticleSE')
        lsAllSG.remove('initialShadingGroup')

    if mode==1:
        
        cmds.select(hi=True)
        lsSel = cmds.ls(sl=True)
        
        for node in lsSel:
               lsSG = cmds.listConnections(node , type='shadingEngine')
               if lsSG is not None:
                   lsAllSG.append(lsSG[0])
    return lsAllSG


def assignToSG(SGs, shader):
    print("----->   def assignToSG(SGs, shader):  <-----\n")
    print("SGs = \n")
    print(SGs)
    print("\n")
    print(("shader = "+shader+"\n"))
    print("\n")
    
    for SG in SGs:
        mel.eval('editRenderLayerAdjustment '+SG+'.surfaceShader')
        sourceConn = cmds.connectionInfo(SG+'.surfaceShader' , sfd=True )
        #print(sourceConn)
        if sourceConn != "":
            #print(SG)
            cmds.disconnectAttr(sourceConn , SG+'.surfaceShader')
            cmds.connectAttr(shader+'.outColor' , SG+'.surfaceShader')    

