## Reset Attr
## Select any controllers
import maya.cmds as cmds

def reset_attribut_run():
    sel = cmds.ls(sl=True)
    listZero = ['translateX', 'translateY', 'translateZ', 'rotateX', 'rotateY', 'rotateZ']
    listOne  = ['scaleX', 'scaleY', 'scaleZ', 'visibility']
    for anim in sel:        
        if cmds.objExists(anim + '.resetAttr'):
            toto= cmds.getAttr((anim + '.resetAttr'), asString=True)
            d_attr = eval(toto)
            
            for i,e in enumerate (d_attr.keys()):
                attr = [list(d_attr.keys())[i]]
                ctrl_attr = anim + '.' + ''.join(attr)
                value = d_attr[e]
                
                if cmds.objExists(ctrl_attr):
                    lockVal = cmds.getAttr(ctrl_attr, l=True)
                    if not lockVal:
                        cmds.setAttr(ctrl_attr, value)
        else:
            attrs = cmds.listAttr(anim , u=True, k=True)
            for at in attrs:
                if not 'jointOrient' in at and not 'rotateOrder' in at :
                    animAt  = anim + '.' + at
                    lockVal = cmds.getAttr(animAt, l=True)
                    listCo  = cmds.listConnections(animAt, d=0, s=1)
                    typeAt  = cmds.getAttr(animAt, type=True)

                    if typeAt == 'double3' or typeAt == 'string':
                        pass
                    else:
                        if not listCo and not lockVal:
                            if at in listZero:
                                cmds.setAttr(animAt, 0)
                            elif at in listOne:
                                cmds.setAttr(animAt, 1)
                            else:
                                dv = cmds.addAttr(animAt, q=True, dv=True)
                                cmds.setAttr(animAt, dv)