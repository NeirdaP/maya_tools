import maya.cmds as cmds
import os
import os.path
import maya.mel as mel
import string
import subprocess
import getpass
import random
import sys

iconePath = 'T:/TOOLZ/SCRIPT/Maya/MAYA_2015/Scripts/TEXTURE_SHADING/texturesShadingTool/' 

def texturesShadingTool_V01():
    version='texturesShadingTool_V01'

    # kill the script windows if it exist
    if cmds.window(version , q=True , exists=True):
        cmds.deleteUI(version, window=True)

    # Create Windows
    #---------------
    #---------------
    
    win = cmds.window(version ,titleBarMenu=True , menuBar=True , title=version , rtf=True)
    
    cmds.rowColumnLayout(numberOfColumns=1)
    
    #cmds.iconTextButton( style='iconAndTextHorizontal', image1=iconePath+'levelRamp.jpg', label='Level Ramp\nOn File' , c='create_ramp()')
    #cmds.separator(h=5,vis=0)
    #cmds.iconTextButton( style='iconAndTextHorizontal', image1=iconePath+'blend.jpg', label='VrayBlend' , c='create_VrayBlend()')
    #cmds.iconTextButton( style='iconAndTextHorizontal', image1=iconePath+'bump.jpg', label='VrayBump' , c='create_VrayBump()')
    #cmds.iconTextButton( style='iconAndTextHorizontal', image1=iconePath+'vrayLight.jpg', label='VrayLight\non VrayBlend' , c='create_Vraylight()')
    
    cmds.text(label='as Texture :',bgc=[0.6,0.5,0.5])
    cmds.iconTextButton( style='iconAndTextHorizontal', image1=iconePath+'levelRamp.jpg', label='ramp\n( for level )' , c='create_node("ramp","asTexture","uvCoord.uCoord","outColor","on","")')
    cmds.iconTextButton( style='iconAndTextHorizontal', image1=iconePath+'triplanar.jpg', label='VRayTriplanar' , c='create_node("VRayTriplanar","asTexture","textureX","outColor","on","")')
    cmds.iconTextButton( style='iconAndTextHorizontal', image1=iconePath+'file.jpg', label='file' , c='create_node("file","asTexture","","","off","for_file")')
    cmds.iconTextButton( style='iconAndTextHorizontal', image1=iconePath+'velvet.jpg', label='velvet\n(ramp+sampler Info)' , c='create_velvet()')
    
    cmds.separator(h=10,vis=0)
    cmds.text(label='as Utility :',bgc=[0.5,0.6,0.5])
    cmds.iconTextButton( style='iconAndTextHorizontal', image1=iconePath+'layerTexture.jpg', label='layer Texture' , c='create_node("layeredTexture","asUtility","inputs[0].color","outColor","on","")')
    cmds.iconTextButton( style='iconAndTextHorizontal', image1=iconePath+'gamma.jpg', label='gamma' , c='create_node("gammaCorrect","asUtility","","","off","for_gamma")')
    cmds.iconTextButton( style='iconAndTextHorizontal', image1=iconePath+'clamp.jpg', label='clamp' , c='create_node("clamp","asUtility","input","output","on","for_clamp")')
    cmds.iconTextButton( style='iconAndTextHorizontal', image1=iconePath+'vray_color_correct.jpg', label='vray color correct' , c='create_vray_color_correct()')

    cmds.separator(h=10,vis=0)
    cmds.text(label='as Shader :',bgc=[0.5,0.5,0.6])
    cmds.iconTextButton( style='iconAndTextHorizontal', image1=iconePath+'VRayBlendMtl.jpg', label='VRayBlendMtl' , c='create_node("VRayBlendMtl","asShader","base_material","outColor","on","")')
    cmds.iconTextButton( style='iconAndTextHorizontal', image1=iconePath+'VRayBumpMtl.jpg', label='VRayBumpMtl' , c='create_node("VRayBumpMtl","asShader","base_material","outColor","on","")')
    cmds.iconTextButton( style='iconAndTextHorizontal', image1=iconePath+'Vraylight.jpg', label='Vraylight\n( for VrayBlend )' , c='create_Vraylight()')
    
    
    #cmds.iconTextButton( style='iconAndTextHorizontal', image1=iconePath+'', label='file' , c='create_file()')
    #

    cmds.showWindow()
    
    # Show Windows
    cmds.showWindow(win)
    # Resize Windows
    cmds.window(win , edit=True)
    
    if cmds.dockControl(version+'_dock' , ex=True):
        cmds.deleteUI(version+'_dock')
        cmds.dockControl(version+'_dock' , w=310 , area='left' , content=version, l=version )
    else:
        cmds.dockControl(version+'_dock' , w=310 , area='left' , content=version, l=version )
    

#create_node("layeredTexture","asUtility","inputs[0].color","outColor")
#   name = "ramp"
#   type = "asTexture"
#   inputName = "uvCoord.uCoord"
#   outputName = "outColor"
#   defXtra=''
def create_node(name , type , inputName , outputName , connectMode , defXtra ):
    #
    inc=0
    nodes_sel=cmds.ls(sl=True)

    #for node in nodes_sel:
        #print "node ---- > "+node
        
    # create Node
    #   cmds.shadingNode( 'layeredTexture' , asTexture = True )
    cmd = 'cmds.shadingNode( \''+name+'\' , '+type+ ' = True )'
    nodeCreated = eval(cmd)
    print "nodeCreated ----> "+nodeCreated
    
    # nodeCreated='gammaCorrect1'
    # defXtra='for_gamma'
    if defXtra is not '':
        eval(defXtra+'(\''+nodeCreated+'\')')
    if nodes_sel is not None:
        for node in nodes_sel:
            #node = nodes_sel[0]
            #print "node ---- > "+node
            if connectMode=="on":
                # detect output name:
                # ----> if it's a gamma correct, it's "outValue", else, it's outColor
                output = 'outColor'
                if cmds.nodeType(node) == 'gammaCorrect':
                    output = 'outValue'
                if cmds.nodeType(node) == 'clamp':
                    output = 'output'
                if cmds.nodeType(node) == 'reverse':
                    output = 'output'
                print "output name is  ----> "+output
                    
                # list output connections to connect later
                lsConnections=cmds.listConnections(node+"."+output,d=True,p=True)
                print "lsConnections ----> "
                print lsConnections
                #             elif cmds.nodeType(nodeCreated)=='VRayMtl' or cmds.nodeType(nodeCreated)=='VRayBlendMtl' or cmds.nodeType(nodeCreated)=='VRayBumpMtl':
                
                if type == 'asShader':
                    if cmds.nodeType(node)=='VRayMtl' or cmds.nodeType(node)=='VRayBlendMtl' or cmds.nodeType(node)=='VRayBumpMtl':
                        connectValue=1
                    else:
                        connectValue=0
                else:
                        connectValue=1
                        
                if connectValue==1:
                    # connect the node in Inputs
                    if cmds.nodeType(nodeCreated)=='ramp':
                        cmds.connectAttr(node+"."+output+"."+output+"R" , nodeCreated+"."+inputName , f=True )
                        cmds.connectAttr(node+"."+output+"."+output+"R" , nodeCreated+"."+inputName.replace('uCoord','vCoord') , f=True )
                    else:
                        cmds.connectAttr(node+"."+output , nodeCreated+"."+inputName , f=True )
                    print "input is connected"
                    
                    # lsConnections = cmds.ls(sl=True)
                    if lsConnections is not None:
                        print "promptConnect___"+str(inc)
                        promptConnect = cmds.confirmDialog( title='Confirm', message='do you want to connect the new created node ?', button=['Yes','No'], defaultButton='Yes', cancelButton='No', dismissString='No' )
                        
                        if promptConnect=='Yes':
                            print "promptConnect = YES___"+str(inc)
                        
                            if len(lsConnections) > 1:
                                # display dialog box to choose with shader to connect
                                str_tps=''
                                for lsConn in lsConnections:
                                    str_tps = str_tps+'\''+lsConn+'\','
                                print "str_tps ----> " + str_tps
                                    
                                str_cmd = 'prompt_node(['+str_tps+'])'
                                print "str_cmd ----> " + str_cmd
                                
                                # prompt_node(['VRayMtl2.color','VRayMtl1.color'])
                                prompt = cmds.layoutDialog(ui=str_cmd)
                                
                                #print prompt
                                # prompt = 'hfghfhd.color dfghhdfg.color'
                                decomp_prompt = prompt.split(' ')
                                #print decomp_prompt
                                for node in decomp_prompt:
                                    if node is not '':
                                        cmds.connectAttr(nodeCreated+"."+outputName , node , f=True )

                            else :
                                cmds.connectAttr(nodeCreated+"."+outputName , lsConnections[0] , f=True )
            inc=inc+1

        
def prompt_node(lsOfConn):
    cmds.columnLayout()
    global selectItem_textScrollList
    selectItem_textScrollList=cmds.textScrollList( numberOfRows=8, allowMultiSelection=True,append=lsOfConn )
    b1 = cmds.button(l='Ok', c='selected_nodes()')
    b2 = cmds.button(l='Close', c='cmds.layoutDialog( dismiss="Close" )' )


def selected_nodes():
    selectedItems = cmds.textScrollList(selectItem_textScrollList , q=True , si=True )
    str2=''
    for item in selectedItems:
        str2=item+' '+str2
        
    print 'str2:'
    print str2.rstrip()
    cmds.layoutDialog( dismiss=str2.rstrip())
    #return selectedItem

def create_Vraylight():
    #create Vraylight Test on vrblend node
    nodes=cmds.ls(sl=True)
    for node in nodes:
        print node
        if cmds.nodeType(node) == "VRayBlendMtl":
            createNode=cmds.shadingNode("VRayLightMtl" , asShader=True)
            #detect the first empty material slot
            i=0
            #slot=node+'.coat_material_'+str(i)
            while cmds.listConnections(node+'.coat_material_'+str(i)) is not None:
                i=i+1
                print i
            cmds.connectAttr(createNode+".outColor" , node+'.coat_material_'+str(i) , f=True )
        cmds.select(node)

def create_velvet():

    createSplInfo=cmds.shadingNode("samplerInfo" , asUtility=True)
    creatRmp=cmds.shadingNode("ramp" , asTexture=True)
    cmds.connectAttr(createSplInfo+".facingRatio" , creatRmp+'.uvCoord.uCoord' , f=True )
    cmds.connectAttr(createSplInfo+".facingRatio" , creatRmp+'.uvCoord.vCoord' , f=True )

def create_vray_color_correct():

    
    inc=0
    nodes_sel=cmds.ls(sl=True)

    #for node in nodes_sel:
        #print "node ---- > "+node
        
    # create Node
    #   cmds.shadingNode( 'layeredTexture' , asTexture = True )
    '''
    cmd = 'cmds.shadingNode( \''+name+'\' , '+type+ ' = True )'
    nodeCreated = eval(cmd)
    '''

    nodeCreated = mel.eval(' vrayCreateNodeFromDll("my_color_correct", "texture", "ColorCorrect", 0); ')
    print "nodeCreated ----> "+nodeCreated
    
    inputName = "texture_map"
    outputName = "outColor"
    connectMode = "on"
    
    # nodeCreated='my_color_correct'
    # defXtra='for_gamma'
    '''
    if defXtra is not '':
        eval(defXtra+'(\''+nodeCreated+'\')')
    '''
    
    if nodes_sel is not None:
        for node in nodes_sel:
            #node = nodes_sel[0]
            #print "node ---- > "+node
            
            if connectMode=="on":
                # detect output name:
                # ----> if it's a gamma correct, it's "outValue", else, it's outColor
                output = 'outColor'
                if cmds.nodeType(node) == 'gammaCorrect':
                    output = 'outValue'
                if cmds.nodeType(node) == 'clamp':
                    output = 'output'
                if cmds.nodeType(node) == 'reverse':
                    output = 'output'
                print "output name is  ----> "+output
                    
                # list output connections to connect later
                lsConnections=cmds.listConnections(node+"."+output,d=True,p=True)
                print "lsConnections ----> "
                print lsConnections
                #             elif cmds.nodeType(nodeCreated)=='VRayMtl' or cmds.nodeType(nodeCreated)=='VRayBlendMtl' or cmds.nodeType(nodeCreated)=='VRayBumpMtl':
                
                
                if type == 'asShader':
                    if cmds.nodeType(node)=='VRayMtl' or cmds.nodeType(node)=='VRayBlendMtl' or cmds.nodeType(node)=='VRayBumpMtl':
                        connectValue=1
                    else:
                        connectValue=0
                else:
                        connectValue=1
                
                
                if connectValue==1:
                    # connect the node in Inputs
                    if cmds.nodeType(nodeCreated)=='ramp':
                        cmds.connectAttr(node+"."+output+"."+output+"R" , nodeCreated+"."+inputName , f=True )
                        cmds.connectAttr(node+"."+output+"."+output+"R" , nodeCreated+"."+inputName.replace('uCoord','vCoord') , f=True )
                    else:
                        cmds.connectAttr(node+"."+output , nodeCreated+"."+inputName , f=True )
                    print "input is connected"
                    
                    # lsConnections = cmds.ls(sl=True)
                    if lsConnections is not None:
                        print "promptConnect___"+str(inc)
                        promptConnect = cmds.confirmDialog( title='Confirm', message='do you want to connect the new created node ?', button=['Yes','No'], defaultButton='Yes', cancelButton='No', dismissString='No' )
                        
                        if promptConnect=='Yes':
                            print "promptConnect = YES___"+str(inc)
                        
                            if len(lsConnections) > 1:
                                # display dialog box to choose with shader to connect
                                str_tps=''
                                for lsConn in lsConnections:
                                    str_tps = str_tps+'\''+lsConn+'\','
                                print "str_tps ----> " + str_tps
                                    
                                str_cmd = 'prompt_node(['+str_tps+'])'
                                print "str_cmd ----> " + str_cmd
                                
                                # prompt_node(['VRayMtl2.color','VRayMtl1.color'])
                                prompt = cmds.layoutDialog(ui=str_cmd)
                                
                                #print prompt
                                # prompt = 'hfghfhd.color dfghhdfg.color'
                                decomp_prompt = prompt.split(' ')
                                #print decomp_prompt
                                for node in decomp_prompt:
                                    if node is not '':
                                        cmds.connectAttr(nodeCreated+"."+outputName , node , f=True )

                            else :
                                cmds.connectAttr(nodeCreated+"."+outputName , lsConnections[0] , f=True )
            inc=inc+1
def for_gamma(nodeCreated):
    #nodeCreated = createNode('gammaCorrect' , 'asUtility')
    cmds.setAttr(nodeCreated+'.gammaX',0.4545)
    cmds.setAttr(nodeCreated+'.gammaY',0.4545)
    cmds.setAttr(nodeCreated+'.gammaZ',0.4545)

def for_file(nodeCreated):

    createNodPlace2d=cmds.shadingNode("place2dTexture" , asUtility=True)
    
    cmds.connectAttr(createNodPlace2d+'.coverage' , nodeCreated+'.coverage' , f=True )
    cmds.connectAttr(createNodPlace2d+'.rotateFrame' , nodeCreated+'.rotateFrame' , f=True )
    cmds.connectAttr(createNodPlace2d+'.mirrorU' , nodeCreated+'.mirrorU' , f=True )
    cmds.connectAttr(createNodPlace2d+'.mirrorV' , nodeCreated+'.mirrorV' , f=True )
    cmds.connectAttr(createNodPlace2d+'.stagger' , nodeCreated+'.stagger' , f=True )
    cmds.connectAttr(createNodPlace2d+'.wrapU' , nodeCreated+'.wrapU' , f=True )
    cmds.connectAttr(createNodPlace2d+'.wrapV' , nodeCreated+'.wrapV' , f=True )
    cmds.connectAttr(createNodPlace2d+'.repeatUV' , nodeCreated+'.repeatUV' , f=True )
    cmds.connectAttr(createNodPlace2d+'.offset' , nodeCreated+'.offset' , f=True )
    cmds.connectAttr(createNodPlace2d+'.rotateUV' , nodeCreated+'.rotateUV' , f=True )
    cmds.connectAttr(createNodPlace2d+'.noiseUV' , nodeCreated+'.noiseUV' , f=True )
    cmds.connectAttr(createNodPlace2d+'.vertexUvOne' , nodeCreated+'.vertexUvOne' , f=True )
    cmds.connectAttr(createNodPlace2d+'.vertexUvTwo' , nodeCreated+'.vertexUvTwo' , f=True )
    cmds.connectAttr(createNodPlace2d+'.vertexUvThree' , nodeCreated+'.vertexUvThree' , f=True )
    cmds.connectAttr(createNodPlace2d+'.vertexCameraOne' , nodeCreated+'.vertexCameraOne' , f=True )
    cmds.connectAttr(createNodPlace2d+'.outUV' , nodeCreated+'.uv' , f=True )
    cmds.connectAttr(createNodPlace2d+'.outUvFilterSize' , nodeCreated+'.uvFilterSize' , f=True )
    cmds.setAttr(nodeCreated+'.filterType' , 0)
    cmds.setAttr(nodeCreated+'.alphaIsLuminance' , 1)
    mel.eval('vray addAttributesFromGroup ' + nodeCreated + ' vray_file_gamma 1') # add the proper vray stuff to the attribs
    cmds.setAttr (nodeCreated + '.vrayFileGammaEnable', 1) # make sure the gamma correction is enabled
    cmds.setAttr (nodeCreated + '.vrayFileColorSpace', 2) # set it to sRGB

def for_clamp(nodeCreated):

    cmds.setAttr(nodeCreated+'.maxR',1)
    cmds.setAttr(nodeCreated+'.maxG',1)
    cmds.setAttr(nodeCreated+'.maxB',1)
    
            
texturesShadingTool_V01()