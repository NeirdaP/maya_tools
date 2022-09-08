import maya.cmds as cmds
import os
import os.path
import maya.mel as mel
import string
import subprocess
import getpass
import random
import sys


def smart_UV_transfert_V01():
    version='smart_UV_transfert_V01'

    # kill the script windows if it exist
    if cmds.window(version , q=True , exists=True):
        cmds.deleteUI(version, window=True)

    # Create Windows
    #---------------
    #---------------

    win = cmds.window(version ,titleBarMenu=True , menuBar=True , title=version , rtf=True)

    cmds.columnLayout(adj=True)


    cmds.columnLayout(adj=True)
    cmds.text(l='Base Object :')

    global baseObj_textScrollList
    baseObj_textScrollList = cmds.textScrollList(numberOfRows = 2 , allowMultiSelection = False, en=False)
    cmds.button(l='Add base Object',c='addBaseObj()')

    cmds.separator(h=30)

    cmds.text(l='Destination Object : ')

    global destObj_textScrollList
    destObj_textScrollList = cmds.textScrollList(numberOfRows = 15 , allowMultiSelection = True,sc='selectedDestObj()')


    global mode_radioButtonGrp
    mode_radioButtonGrp = cmds.radioButtonGrp( label='search mode : ', labelArray3=['No preferences', 'by topology', 'by exact topology'], numberOfRadioButtons=3 ,select=1)
    global autoMode_radioButtonGrp
    autoMode_radioButtonGrp = cmds.radioButtonGrp( label='auto mode : ', labelArray2=['manual', 'automatique\n(can take much more time)'], numberOfRadioButtons=2 ,select=1)

    cmds.frameLayout(cll=1 , label='settings' , borderStyle='etchedIn',cl=1)

    global treshold_unmatch_vtx_intFieldGrp
    global pourcent_intFieldGrp
    global num_vtx_compare_pourcent_intFieldGrp
    global roundUp_intFieldGrp
    global treshold_error_floatFieldGrp

    treshold_unmatch_vtx_intFieldGrp= cmds.intFieldGrp(l='max num of unmatch vtx' , v1=5)
    pourcent_intFieldGrp= cmds.intFieldGrp(l='%' , v1=10)
    num_vtx_compare_pourcent_intFieldGrp= cmds.intFieldGrp(l='% of compared vtx' , v1=5)
    roundUp_intFieldGrp= cmds.intFieldGrp(l='roundUp' , v1=5)
    treshold_error_floatFieldGrp= cmds.floatFieldGrp(l='treshold error' , v1=0.1)

    '''
    treshold_unmatch_vtx=5
    num_vtx_compare_pourcent=5
    pourcent=10
    roundUp=5
    treshold_error = 0.1
    '''

    cmds.setParent('..')

    cmds.button(l='Add destination Objects',c='addDestObj()')



    cmds.separator(h=50)

    global transferType_radioButtonGrp
    transferType_radioButtonGrp = cmds.radioButtonGrp( label='transfert Type : ', labelArray2=['world', 'component'], numberOfRadioButtons=2 ,select=2)
    global his_radioButtonGrp
    his_radioButtonGrp = cmds.radioButtonGrp( label='history : ', labelArray2=['do nothing', 'delete history'], numberOfRadioButtons=2 ,select=2)
    cmds.button(l='transfert UV',c='transfertUV()')

    cmds.setParent('..')  # columnLayout

    cmds.showWindow()

    # Show Windows
    cmds.showWindow(win)
    # Resize Windows
    cmds.window(win , edit=True)


def selectedDestObj():
    cmds.select(cmds.textScrollList(destObj_textScrollList,q=True,si=True))


def addBaseObj():
    selObj = cmds.ls(sl=True,l=True)
    if len(selObj)>0:
        if len(selObj)==1:
            cmds.textScrollList(baseObj_textScrollList,e=True,ra=True)
            cmds.textScrollList(baseObj_textScrollList,e=True,a=selObj[0])
            #cmds.textScrollList(baseObj_textScrollList,e=True,sii=1)
    else:
        cmds.confirmDialog( title='Error', message='please, select a mesh object', button=['Ok'], cancelButton='Ok', dismissString='Ok' )

def addDestObj():

    #   reset destObj_textScrollList
    cmds.textScrollList(destObj_textScrollList,e=True,ra=True)

    # base selection
    base_mshes=cmds.textScrollList(baseObj_textScrollList,q=True,ai=True)

    if base_mshes is not None:

        if cmds.radioButtonGrp(autoMode_radioButtonGrp,q=True,sl=True)==1:
            all_mshes = cmds.ls(sl=True,l=True)
            try:
                all_mshes.remove(base_mshes[0])
            except ValueError:
                print('pouet')

        if cmds.radioButtonGrp(autoMode_radioButtonGrp,q=True,sl=True)==2:
            #all_mshes=cmds.filterExpand(cmds.ls(tr=True,l=True) , sm = 12,fp=True)
            all_mshes=cmds.ls(tr=True,l=True)
            try:
                all_mshes.remove(base_mshes[0])
            except ValueError:
                print('pouet')

        treshold_unmatch_vtx_intFieldGrp= cmds.intFieldGrp(l='max num of unmatch vtx' , v1=5)
        pourcent_intFieldGrp= cmds.intFieldGrp(l='%' , v1=10)
        num_vtx_compare_pourcent_intFieldGrp= cmds.intFieldGrp(l='% of compared vtx' , v1=5)
        roundUp_intFieldGrp= cmds.intFieldGrp(l='roundUp' , v1=5)
        treshold_error_floatFieldGrp= cmds.floatFieldGrp(l='treshold error' , v1=0.1)

        num_vtx_compare_pourcent = cmds.intFieldGrp(num_vtx_compare_pourcent_intFieldGrp , q=True , v1=True)
        roundUp = cmds.intFieldGrp(roundUp_intFieldGrp , q=True , v1=True)
        treshold_error = cmds.floatFieldGrp(treshold_error_floatFieldGrp , q=True , v1=True)
        treshold_unmatch_vtx = cmds.intFieldGrp(treshold_unmatch_vtx_intFieldGrp , q=True , v1=True)
        pourcent = cmds.intFieldGrp(pourcent_intFieldGrp , q=True , v1=True)
        treshold_distance=0

        '''
        treshold_distance=0
        pourcent=10  #   pourcentage of vertex to select by meshes
        num_vtx_compare_pourcent=5 # pourcentage of vertex to compare

        roundUp=5   #   Round up the distance Result
        treshold_error = 0.1
        # create the Distance Node
        distNode = cmds.createNode('distanceBetween')

        #   treshold of the result
        treshold_unmatch_vtx=5
        '''

        cmds.select(d=True )


        #   base_msh = base_mshes[0]
        for base_msh in base_mshes:

            if cmds.radioButtonGrp(mode_radioButtonGrp,q=True,sl=True)==1:
                #   msh = all_mshes[0]
                for msh in all_mshes:
                    if cmds.nodeType(msh)=='transform':
                        if base_msh not in msh:
                            cmds.textScrollList(destObj_textScrollList,e=True,a=msh)

            if cmds.radioButtonGrp(mode_radioButtonGrp,q=True,sl=True)==2:
                for msh in all_mshes:
                    if base_msh not in msh:
                        if cmds.polyEvaluate(base_msh , v=True, f=True, e=True, t=True) == cmds.polyEvaluate(msh  , v=True, f=True, e=True, t=True):
                            cmds.textScrollList(destObj_textScrollList,e=True,a=msh)


            if cmds.radioButtonGrp(mode_radioButtonGrp,q=True,sl=True)==3:
                # create the Distance Node
                distNode = cmds.createNode('distanceBetween')

                num_vtx_base_msh = cmds.polyEvaluate(base_msh , v=True)
                num_iteration = int(num_vtx_base_msh*pourcent/100)
                num_vtx_compare=int(num_vtx_base_msh*num_vtx_compare_pourcent/100)

                for msh in all_mshes:
                    stock_num_compar=0
                    if cmds.polyEvaluate(base_msh , v=True, f=True, e=True, t=True) == cmds.polyEvaluate(msh  , v=True, f=True, e=True, t=True):
                        # object are the same
                        # to be sur, compare distance between VTX

                        stock_vtx=[]
                        #   take few random points
                        #print '\n'
                        #print 'mesh -----> '+ msh +':'
                        #print '______________________'

                        for i in range(0,num_iteration ):
                            #print 'i =='+str(i)
                            vtx_num = random.randint(0, num_vtx_base_msh)
                            if vtx_num not in stock_vtx:
                                stock_vtx.append(vtx_num)
                                #   execScript
                                stock_num_compar = compare_vtx(vtx_num,base_msh,msh,treshold_distance,num_vtx_base_msh,num_vtx_compare,distNode,stock_num_compar,roundUp,treshold_error)
                                #print vtx_num
                            else:
                                i=i-1
                        if stock_num_compar<treshold_unmatch_vtx:
                            cmds.textScrollList(destObj_textScrollList,e=True,a=msh)
                        else:
                            print('\"'+msh+'\" objects is different from \"'+base_msh+'\"')

                    else:
                        print('\"'+msh+'\" objects is different from \"'+base_msh+'\"')
                cmds.delete(distNode)


        cmds.textScrollList(destObj_textScrollList,e=True,si=cmds.textScrollList(destObj_textScrollList,q=True,ai=True))
        cmds.select(cmds.textScrollList(destObj_textScrollList,q=True,ai=True))
    else:
        cmds.confirmDialog( title='Error', message='please, select a base object first', button=['Ok'], cancelButton='Ok', dismissString='Ok' )
        cmds.error('please, select a base object first')


def compare_vtx(vtx_num,base_msh,msh,treshold_distance,num_vtx_base_msh,num_vtx_compare,distNode,stock_num_compar,roundUp,treshold_error):
    # compare the distance of random vtx
    stock_vtx2=[]

    for i2 in range(0,num_vtx_compare):
        #print 'i2 =='+str(i2)
        vtx_num_to_compare = random.randint(0, num_vtx_base_msh)
        if vtx_num_to_compare not in stock_vtx2:
            stock_vtx2.append(vtx_num_to_compare)

            #   execScript
            #print 'vtx_num_to_compare == ' + str(vtx_num_to_compare)

            coord = cmds.pointPosition(base_msh+'.vtx['+str(vtx_num)+']')
            cmds.setAttr(distNode+'.point1X',coord[0])
            cmds.setAttr(distNode+'.point1Y',coord[1])
            cmds.setAttr(distNode+'.point1Z',coord[2])

            coord = cmds.pointPosition(base_msh+'.vtx['+str(vtx_num_to_compare)+']')
            cmds.setAttr(distNode+'.point2X',coord[0])
            cmds.setAttr(distNode+'.point2Y',coord[1])
            cmds.setAttr(distNode+'.point2Z',coord[2])

            distance01=cmds.getAttr(distNode+'.distance')
            distance01=round(distance01,roundUp)

            coord = cmds.pointPosition(msh+'.vtx['+str(vtx_num)+']')
            cmds.setAttr(distNode+'.point1X',coord[0])
            cmds.setAttr(distNode+'.point1Y',coord[1])
            cmds.setAttr(distNode+'.point1Z',coord[2])

            coord = cmds.pointPosition(msh+'.vtx['+str(vtx_num_to_compare)+']')
            cmds.setAttr(distNode+'.point2X',coord[0])
            cmds.setAttr(distNode+'.point2Y',coord[1])
            cmds.setAttr(distNode+'.point2Z',coord[2])

            distance02=cmds.getAttr(distNode+'.distance')
            distance02=round(distance02,roundUp)

            calc = abs(distance01 - distance02)
            if calc>treshold_error:
                #print 'error = ' + str(calc )
                stock_num_compar=stock_num_compar+1

            '''
            if distance01 != distance02:
                print "distance01 == " + str(distance01)
                print "distance02 == " + str(distance02)
                stock_num_compar=stock_num_compar+1
            '''
        else:
            i2=i2-1
            #print 'DO nothing'

    return stock_num_compar


def transfertUV():

    if cmds.radioButtonGrp(transferType_radioButtonGrp,q=True,sl=True)==1:
        sampleUVSpace = 0
    if cmds.radioButtonGrp(transferType_radioButtonGrp,q=True,sl=True)==2:
        sampleUVSpace = 4

    #print 'pouet'
    base_mshes=cmds.textScrollList(baseObj_textScrollList,q=True,ai=True)
    dest_mshes=cmds.textScrollList(destObj_textScrollList,q=True,si=True)

    detectOrig=0
    for mesh in dest_mshes:
        #print mesh
        # detect if the mesh have shapeOrigin
        listHis = cmds.listHistory(mesh)

        for node in listHis:
            if 'Orig' in node:
                #print node
                if cmds.listConnections(node) is not None:
                    cmds.setAttr(node+'.intermediateObject', 0)
                    cmds.transferAttributes(base_mshes[0],node, transferPositions = 0 , transferNormals = 0 , transferUVs = 2 , transferColors =  2 , sampleSpace = sampleUVSpace  , sourceUvSpace = 'UVChannel_1' , targetUvSpace = 'UVChannel_1' , searchMethod= 3 , flipUVs = 0 , colorBorders = 1)
                    cmds.delete(node , ch=True)
                    cmds.setAttr(node+'.intermediateObject', 1)

                    detectOrig=1

        if detectOrig==0:
            print('non Orif Found')
            cmds.transferAttributes(base_mshes[0],mesh, transferPositions = 0 , transferNormals = 0 , transferUVs = 2 , transferColors =  2 , sampleSpace = sampleUVSpace  , sourceUvSpace = 'UVChannel_1' , targetUvSpace = 'UVChannel_1' , searchMethod= 3 , flipUVs = 0 , colorBorders = 1)
            if cmds.radioButtonGrp(his_radioButtonGrp,q=True,sl=True)==2:
                cmds.select(mesh)
                cmds.DeleteHistory()
            detectOrig=0

'''
cmds.listConnections('pSphereShape5Orig')
cmds.select('groupParts4')
smart_UV_transfert_V01()


cmds.select(d=True)
for i in stock_i:
    cmds.select(base_msh+'.vtx['+str(i)+']',tgl=True)
'''

smart_UV_transfert_V01()






