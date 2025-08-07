import maya.cmds as cmds


class Facial_Tool:
    def __init__(self):
        self.ctrl_name='unknown'    #nom du ctrl
        self.locator=None         # Locator genere
        self.create_ctrl = 'Bs_ctrl'

    def one_rivet(self,state):
        self.creat_rivet()

    def creat_rivet(self):

        name_Bs=self.ctrl_name
        #DEF VARIABLE

        name_Posi=[]

        list=[]
        list_surf_para=[]
        list_crv_par_point=[]
        list_Surf_Iso=[]
        list_Poly_Edg=[]

        sels=cmds.ls(sl=1,fl=1)

        slFlag=0
        cFlag=0
        cPr = 0

        e = []
        name_Object=[]


        #Connection to normal

        for component in sels:
            liste=cmds.filterExpand(component,sm=32) #convert selection to edge
            if liste!=None:
                list.append(liste[0])


        # If two component are selected
        if (len(list) == 2):

            for i in list:
                name_Object=(i.split(".")[0])
                e.append(i.split("[")[1].split(']')[0])


            nameCFME1=cmds.createNode('curveFromMeshEdge',n='rivetCurveFromMeshEdge1')
            cmds.setAttr(".ihi",1)
            cmds.setAttr(".ei[0]",int(e[0]))
            nameCFME2=cmds.createNode('curveFromMeshEdge',n='rivetCurveFromMeshEdge2')
            cmds.setAttr(".ihi",1)
            cmds.setAttr(nameCFME2+".ei[0]",int(e[1]))

            name_Loft = cmds.createNode('loft',n='rivet_Loft1')
            cmds.setAttr('.ic',size=2)
            cmds.setAttr('.u',True)
            cmds.setAttr('.rsn',True)

            cmds.select(cl=1)
            name_Posi=cmds.createNode('pointOnSurfaceInfo',n='rivet_Point_On_Surface_Info_1')
            cmds.setAttr('.turnOnPercentage',1)
            cmds.setAttr('.parameterU',0.5)
            cmds.setAttr('.parameterV',0.5)

            cmds.connectAttr(name_Object + ".w",nameCFME1 + ".im")
            cmds.connectAttr(name_Object + ".w",nameCFME2 + ".im")
            cmds.connectAttr(nameCFME1 + ".oc",name_Loft + ".ic[0]")
            cmds.connectAttr(nameCFME2 + ".oc",name_Loft + ".ic[1]")


            cmds.connectAttr(name_Loft + ".os", name_Posi + ".is",f=1)


        # If less than two component are selected
        elif (len(list) < 2):


            for component in sels:
                list_surface_para=cmds.filterExpand(component,sm=41)    # If it's Surface Parameter Points

                if list_surface_para!=None:
                    list_surf_para.append(list_surface_para[0])


            if (len(list_surf_para) == 1):
                for i in list_surf_para:
                    name_Object=(i.split(".")[0])
                    e.append(i.split("[")[1].split(']')[0])
                    e.append(i.split("[")[-1].split(']')[0])

                u = float(e[0])
                v = float(e[1])

                name_Posi=cmds.createNode('pointOnSurfaceInfo',n='rivet_Point_On_Surface_Info_1')
                cmds.setAttr('.turnOnPercentage',0)
                cmds.setAttr('.parameterU',u)
                cmds.setAttr('.parameterV',v)
                cmds.connectAttr(name_Object + ".ws", name_Posi + ".is",f=1)
                slFlag = 1





            for component in sels:
                list_curve_para_points=cmds.filterExpand(component,sm=39)    # If it's Curve Parameter Points
                if list_curve_para_points!=None:
                    list_crv_par_point.append(list_curve_para_points[0])

            if (len(list_crv_par_point) == 1):
                for i in list_crv_par_point:
                    name_Object=(i.split(".")[0])
                    e.append(i.split("[")[1].split(']')[0])
                cPr = e[0]
                name_Posi = cmds.pointOnCurve (ch=1)
                slFlag = 1
                cFlag = 1




            for component in sels:
                list_Suf_IsoParm=cmds.filterExpand(component,sm=39)    # If it's Surface Isoparms
                if list_Suf_IsoParm!=None:
                    list_Surf_Iso.append(list_Suf_IsoParm[0])

            if (len(list_Surf_Iso) == 1):
                for i in list_Surf_Iso:
                    name_Object=(i.split(".")[0])
                    e.append(i.split("[")[1].split(']')[0])

                name_Object = e[0]

                name_Posi = cmds.pointOnCurve (ch=1)
                slFlag = 1
                cFlag = 2



            for component in sels:
                list_Polygone_Edge=cmds.filterExpand(component,sm=32)    # If it's Polygon Edges
                if list_Polygone_Edge!=None:
                    list_Poly_Edg.append(list_Polygone_Edge[0])

            if (len(list_Poly_Edg) == 1):
                for i in list_Poly_Edg:
                    name_Object=(i.split(".")[0])
                    e.append(i.split("[")[1].split(']')[0])

                name_Object = e[0]
                name_Posi = cmds.pointOnCurve (ch=1)
                slFlag = 1
                cFlag = 3


            if (slFlag == 0):
                cmds.error("No edges or point selected")
                return ""
    #######-------------------------#######
    ###--end_of_rivet_connect_fonction--###
    #######-------------------------#######





        name_Locator = cmds.createNode ('transform',n="rivet1")
        cmds.createNode('locator',n=name_Locator + "Shape",p=name_Locator)

        name_AC = cmds.createNode('aimConstraint' ,p=name_Locator ,n=name_Locator + "_rivetAimConstraint")
        cmds.setAttr ( ".tg[0].tw",1)
        cmds.setAttr ( ".a",0,1,0,type="double3")
        cmds.setAttr (".u",0,0,1,type="double3")
        cmds.setAttr (".v",k=0)
        cmds.setAttr (".tx",k=0)
        cmds.setAttr (".ty",k=0)
        cmds.setAttr (".tz",k=0)
        cmds.setAttr (".rx",k=0)
        cmds.setAttr (".ry",k=0)
        cmds.setAttr (".rz",k=0)
        cmds.setAttr (".sx",k=0)
        cmds.setAttr (".sy",k=0)
        cmds.setAttr (".sz",k=0)

        if (cFlag == 0): # 2 Edges, Surface Point
            cmds.addAttr (name_Locator,ln='Tangent',at="enum" ,en="V:U:")
            cmds.setAttr (name_Locator + ".Tangent",e=1,k=1 )

            cmds.addAttr (name_Locator,ln="parameterU" ,at='double' )
            cmds.setAttr (name_Locator + ".parameterU",e=1,k=1)

            cmds.addAttr (name_Locator,ln="parameterV",at='double' )
            cmds.setAttr (name_Locator + ".parameterV",e=1,k=1 )

            name_TDC = cmds.createNode('condition',n=(name_Locator + "_TCondition"))

            cmds.setAttr(name_TDC + ".secondTerm", 1)
            cmds.setAttr(name_TDC + ".operation", 0)

            cmds.connectAttr (name_Locator + ".Tangent",name_TDC + ".firstTerm",f=1)
            cmds.connectAttr (name_Posi + ".tangentU",name_TDC + ".colorIfTrue",f=1)
            cmds.connectAttr (name_Posi + ".tangentV",name_TDC + ".colorIfFalse",f=1)

            cPr = cmds.getAttr (name_Posi + ".parameterU")

            cmds.setAttr (name_Locator + ".parameterU",cPr)
            cmds.connectAttr (name_Locator + ".parameterU",name_Posi + ".parameterU",f=1)

            cPr = cmds.getAttr(name_Posi + ".parameterV")
            cmds.setAttr(name_Locator + ".parameterV",cPr)
            cmds.connectAttr (name_Locator + ".parameterV",name_Posi + ".parameterV",f=1)

            cmds.connectAttr (name_Posi + ".position",name_Locator + ".translate")
            cmds.connectAttr (name_Posi + ".n",name_AC + ".tg[0].tt")

            cmds.connectAttr (name_TDC + ".outColor",name_AC + ".worldUpVector",f=1)

            cmds.setAttr (name_Locator + ".Tangent",1)


        else: # 1 Edge, Isoparm, Curve Point
            cmds.connectAttr (name_Posi + ".position",name_Locator + ".translate",f=1)
            cmds.connectAttr (name_Posi + ".n",name_AC + ".tg[0].tt")
            cmds.connectAttr (name_Posi + ".tangent",name_AC + ".worldUpVector",f=1)
            cmds.addAttr ( name_Locator,ln="parameter" ,at='double')
            cmds.setAttr (name_Locator + ".parameter",e=1,k=1 )
            cmds.connectAttr (name_Locator + ".parameter",name_Posi + ".parameter",f=1)

            if (cFlag == 1):
                cmds.setAttr (name_Locator + ".parameter",cPr)
            if (cFlag == 2):
                cmds.setAttr (name_Locator + ".parameter",0)
            if (cFlag == 3):
                cmds.setAttr (name_Locator + ".parameter", 1.5)


        cmds.connectAttr (name_AC + ".crx",name_Locator + ".rx")
        cmds.connectAttr (name_AC + ".cry",name_Locator + ".ry")
        cmds.connectAttr (name_AC + ".crz",name_Locator + ".rz")

        cmds.select (cl=1)
        self.locator=name_Locator


#fonction_rivet=creat_rivet(name_Bs)



    def neutral(self,buton_state):
         self.neutral_node()

    def neutral_node(self):

        sel=cmds.ls(sl=1)

        if len(sel) == 0:
            sel = []
            sel.append(self.use_Ctrl)
            sel.append(self.locator)

        print(sel, len(sel))
        if len(sel) == 2:

            cmds.select(sel[0])
            grp = cmds.group(name='%s_grp' % sel[0], w=1)

            pct = cmds.parentConstraint(sel[1], grp, mo=0)

            cmds.delete(pct)

            cmds.select(grp,sel[0])
            cmds.makeIdentity(a=1)

            cmds.select(grp)
            grpGp=cmds.group(n=grp+'_null',w=1)
            if cmds.objExists('anim_grp'):
                cmds.parent(grpGp,'anim_grp')
            else:
                cmds.group(em=1,w=1,n='anim_grp')
                cmds.parent(grpGp,'anim_grp')

            cmds.pointConstraint(sel[1],grpGp,mo=1,n=grpGp+'_pointConstraint')

            multi=cmds.createNode('multiplyDivide',n=sel[0]+'_multiplyDivide')

            cmds.connectAttr(sel[0]+'.translate',multi+'.input1',f=1)

            cmds.setAttr(multi+'.input2',-1,-1,-1)

            cmds.connectAttr(multi+'.output',grp+'.translate')
            rivet=cmds.rename(sel[1],sel[0]+'_rivet')
            cmds.select(rivet)
            grpRivet=cmds.group(n=rivet+'_grp',w=1)
            if cmds.objExists('Rivet_grp'):
                cmds.parent(grpRivet,'Rivet_grp')
            else:
                cmds.group(em=1,w=1,n='Rivet_grp')
                cmds.parent(grpRivet,'Rivet_grp')
            cmds.setAttr(sel[0]+'.rotate',l=1)
            cmds.setAttr(sel[0]+'.scale',l=1)

            relSel=cmds.listRelatives(sel[0],c=1)
            if cmds.objectType(relSel)=='nurbsCurve':
                selCv=cmds.ls(sel[0]+'.cv[:]')
                #print(selCv)
                #Creation Bounding Box local
                bbox=cmds.xform(selCv[:],bb=1,ws=1,q=1)
                xMin=bbox[0]
                xMax=bbox[3]

                xmid=xMax-xMin
                cmds.select(selCv[0])
                #cmds.move(0.5*xmid,0,0.5*xmid,r=1)

        elif len(sel)==1:

            cmds.select(sel[0])
            grp=cmds.group(name='%s_grp' % sel[0],w=1)

            multi=cmds.createNode('multiplyDivide',n=sel[0]+'_multiplyDivide')

            cmds.connectAttr(sel[0]+'.translate',multi+'.input1',f=1)

            cmds.setAttr(multi+'.input2',-1,-1,-1)

            cmds.connectAttr(multi+'.output',grp+'.translate')

        else:
            print('error select 1 or 2 obj')

    def create_n_rename_ctrl(self,button_state):    # cree le ctrl
        if self.create_ctrl == 'Bs_ctrl':

            pBS=[[-4.874720884650326e-12, 6.12323398297777e-17, -0.7709601434794547], [-0.09653265731857895, 6.12323398297777e-17, -0.7649876307408975], [-0.1970337139885244, 5.951439411392868e-17, -0.7516684768536593], [-0.2947431344213319, 5.885444716886417e-17, -0.7292517347277655], [-0.3859796759140653, 5.639231915822991e-17, -0.6941600882208534], [-0.47640637443216055, 5.382604140740378e-17, -0.6500061111247596], [-0.5617621732166347, 5.070904935052927e-17, -0.599101768139381], [-0.6411903250268771, 4.706374756142382e-17, -0.5395694716676812], [-0.7138230200725794, 4.291408945906245e-17, -0.47180041216184043], [-0.7798783034129207, 3.837616226638242e-17, -0.39769045657443136], [-0.8382515324852327, 3.344984631464048e-17, -0.31723752408538297], [-0.8878713892193413, 2.818931649569454e-17, -0.23132667796342743], [-0.9284429090944765, 2.263525016305019e-17, -0.1406218245326178], [-0.9608297647917612, 1.6890162078833126e-17, -0.04679436632700251], [-0.9844852081871275, 1.097770851045709e-17, 0.049746418521169566], [-0.9978042740555293, 4.960189099920769e-18, 0.1480477290735919], [-1.0004982011679788, -1.1254634911030902e-18, 0.24741691159888135], [-0.993263058711532, -7.212525003219664e-18, 0.3463961611315004], [-0.9759685168689893, -1.3399116507743994e-17, 0.44458482652820874], [-0.9479194721009148, -1.9653589753081178e-17, 0.5389959912989649], [-0.9035368544160016, -2.6286995937879365e-17, 0.6293664181388031], [-0.8426235479541204, -3.312787731777186e-17, 0.707447285878407], [-0.7576050186629709, -4.0222463186615106e-17, 0.7627400008973303], [-0.6548783983618397, -4.647850600515248e-17, 0.7709601434794547], [-0.5605294074258924, -5.07207420139116e-17, 0.7407057148463407], [-0.4675754299925372, -5.4166159257978434e-17, 0.7056835614167304], [-0.3780274648722553, -5.662174437971448e-17, 0.6629156625779415], [-0.28768074846818487, -5.863729959991324e-17, 0.6222020677281603], [-0.19488387850453312, -6.008916498228293e-17, 0.5860330553355505], [-0.09923509676977264, -6.097715973407058e-17, 0.5602099830466887], [-4.875129400960873e-12, -6.12323398297777e-17, 0.5515768630607616], [0.0992350967573788, -6.097715973486999e-17, 0.5602099830476047], [0.19488387850029543, -6.008916498061676e-17, 0.5860330553336424], [0.2876807484558903, -5.863729960068248e-17, 0.6222020677290416], [0.37802746486223476, -5.662174437973075e-17, 0.662915662578051], [0.4675754299882664, -5.4166159257649004e-17, 0.7056835614145154], [0.5605294074057879, -5.072074201453418e-17, 0.740705714850529], [0.6548783983620018, -4.6478506004556527e-17, 0.7709601434754465], [0.7576050186436376, -4.022246318719135e-17, 0.7627400009012063], [0.8426235479578484, -3.312787731696158e-17, 0.7074472858729577], [0.9035368543832532, -2.6286995939262068e-17, 0.6293664181481025], [0.9479194721211128, -1.9653589751280797e-17, 0.5389959912868574], [0.9759685168403203, -1.3399116508881418e-17, 0.4445848265358582], [0.9932630587044435, -7.212525003059766e-18, 0.34639616113042576], [1.0004982011679788, -1.1254634945656312e-18, 0.24741691165352353], [0.9978042740028139, 4.960189115180741e-18, 0.14804772883277528], [0.984485208220161, 1.0977708495262005e-17, 0.04974641876096231], [0.9608297647725638, 1.6890162082189174e-17, -0.04679436637996426], [0.928442909084779, 2.2635250642944343e-17, -0.14062183237223969], [0.8878713892092706, 2.8189313515700326e-17, -0.23132662928180153], [0.8382515324758635, 3.344984983691807e-17, -0.31723758162583027], [0.7798783034030621, 3.837616125156083e-17, -0.3976904399961564], [0.7138230200638168, 4.2914014442532473e-17, -0.47179918704936463], [0.6411903250074391, 4.706448381520868e-17, -0.5395814956002356], [0.5617621732209079, 5.070798370144073e-17, -0.5990843647751741], [0.47640637441713624, 5.382644232431399e-17, -0.6500126585924766], [0.38654324860844474, 5.640783937153683e-17, -0.6921700717378295], [0.2935269381837804, 5.853427721701161e-17, -0.7268974371293757], [0.19742696456461295, 6.006940651711327e-17, -0.7519680012524185], [0.09919297678811564, 6.097577007576472e-17, -0.7667700413909664],[-4.874720884650326e-12, 6.12323398297777e-17, -0.7709601434794547]]
            ctrl_cree=cmds.curve(n='BS_ctrl',d=1,p=pBS[:])

        if self.create_ctrl == 'Jnt_ctrl':
            pJnt=[[0.00025254154850828936, -1.3058998327153404e-14, 0.9460614247097235], [0.31543045720122537, -1.7277845820729e-14, 0.9460615677593353], [0.9457862885067558, -3.0503377601576176e-14, 0.9460618538586484], [0.9463834223907116, 3.0503377601576176e-14, 0.00015866025912214532], [0.9458021966357271, -1.5501488981328748e-14, -0.9454266763853321], [0.00018890903235846412, 1.491862189340054e-14, -0.9460618538586485], [-0.9450425834740518, -7.840950111415168e-15, -0.945426676385374], [-0.9463834223907116, 5.412337245047638e-15, 0.00015866025922883775], [-0.9450584916030896, 1.1657341758564144e-15, 0.9460618538584538], [-0.31485113616868454, 4.468647674116255e-15, 0.9460615677592576], [0.00025254154851817034, 6.800116025829084e-15, 0.9460614247096548]]
            ctrl_cree=cmds.curve(n='Jnt_ctrl',d=3,p=pJnt[:])

        if self.create_ctrl == 'Carre_ctrl':
            print('caree')
            pCarre=[[-1.0, 0.0, 1.0], [1.0, 0.0, 1.0], [1.0, 0.0, -1.0], [-1.0, 0.0, -1.0], [-1.0, 0.0, 1.0]]
            ctrl_cree=cmds.curve(n='Carre_ctrl',d=1,p=pCarre[:])

        shape=cmds.listRelatives(ctrl_cree,c=1)
        cmds.rename(shape,ctrl_cree+'_shape')

        self.use_Ctrl=cmds.rename(ctrl_cree,self.ctrl_name+'_anim') # rename ctrl
        cmds.select(cl=1)


#Rivet_Facial()

    def name_of_ctrl(self,button_state):  #Recupe le nom du ctrl
        name_f=cmds.textField(self.name_field,q=1,tx=1)
        self.ctrl_name=name_f


    def Button_ctrl(self,button_state):     #recupe la forme de ctrl a cree

        check_Bs=cmds.radioButton(self.check_Bs_ctrl,q=1,sl=1)
        check_Jnt=cmds.radioButton(self.check_Jnt_ctrl,q=1,sl=1)
        check_Carre=cmds.radioButton(self.check_Carre_ctrl,q=1,sl=1)


        if check_Bs:
            self.create_ctrl = 'Bs_ctrl'
        if check_Jnt:
            self.create_ctrl = 'Jnt_ctrl'
        if check_Carre:
            self.create_ctrl = 'Carre_ctrl'

    def Ultimate_button(self,button_state):
        self.creat_rivet()
        self.Button_ctrl(button_state)
        self.create_n_rename_ctrl(button_state)
        self.neutral_node()




    def Facial_tool_w (self):    # Ui
        Mys="Facial_Tool_WindowID"
        if cmds.window("Facial_Tool_WindowID",exists=True,):
            cmds.deleteUI("Facial_Tool_WindowID")


        #presentation
        cmds.window("Facial_Tool_WindowID",t="Facial Window",w=50,h=100,s=1)
        cmds.rowColumnLayout(numberOfColumns=1, columnOffset=[3,'right',3])
        cmds.text(label="Facial tool")
        cmds.separator(height=30,style='doubleDash')
        cmds.setParent('..')



        cmds.rowColumnLayout(numberOfColumns=1, columnOffset=[3,'right',3])
        cmds.button(h=50,w=200,l="Start",bgc=(0.25,0.5,0.4),en=0)
        cmds.separator(height=20,style='doubleDash')
        cmds.setParent('..')

        cmds.rowColumnLayout(numberOfColumns=2, columnOffset=[3,'right',3])
        cmds.text('Ctrl name : ',h=25,w=75)
        self.name_field=cmds.textField(h=25,w=125,cc=self.name_of_ctrl)
        cmds.separator(h=10,style='none')

        cmds.setParent('..')

        cmds.rowColumnLayout(numberOfColumns=3, columnOffset=[3,'right',3])
        radio_collection = cmds.radioCollection('choose_ctrl')
        self.check_Bs_ctrl=cmds.radioButton(l="Bs_ctrl      ",sl=1, cl=radio_collection, cc=self.Button_ctrl)#,bgc=(0.25,0.4,0.5),)
        self.check_Jnt_ctrl=cmds.radioButton(l="Jnt_ctrl      ", cl=radio_collection, cc=self.Button_ctrl)#,bgc=(0.25,0.4,0.5),)
        self.check_Carre_ctrl=cmds.radioButton(l="Carre", cl=radio_collection, cc=self.Button_ctrl)#,bgc=(0.25,0.4,0.5),)
        cmds.setParent('..')

        cmds.separator(height=30,style='doubleDash')

        cmds.rowColumnLayout(numberOfColumns=1, columnOffset=[3,'right',3])
        cmds.button(h=75,w=200,l='Ultimate_Button',bgc=(0.2,0.4,0.5),command=self.Ultimate_button)
        cmds.separator(height=30,style='doubleDash')



        cmds.button(l='Rivet',h=50,w=200,bgc=(0.4,0.3,0.5),command=self.one_rivet)
        cmds.button(l='connect_rivet_ctrl',h=50,w=200,bgc=(0.4,0.5,0.3),command=self.neutral)

        cmds.setParent('..')
        cmds.showWindow()

if __name__ == '__main__':    #-- lance l'Ui --#
    # the folwing is gonna be called whenever the script is directly run via the interpreter

    facial_t=Facial_Tool()
    facial_t.Facial_tool_w()
