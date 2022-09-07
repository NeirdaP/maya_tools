import maya.cmds as cmds
import pprint


class reset_attribut_addApply:
    def add_resetAttribut(self, listObj=None):
        if not listObj:
            listObj = cmds.ls(sl=True)

        if not listObj:
            return

        for obj in listObj:
            # List all keyable attributs
            all_attr = cmds.listAttr(obj, k=True, u=True, se=True)

            # Remove attribut in use and vector attributs
            valid_attrs = []
            ignored_types = ['double3', 'string']
            for attribut in all_attr:
                input_connections = cmds.listConnections((obj + '.' + attribut), d=False, s=True)  # get attribut's input connections
                connections_amount = 0
                if input_connections:
                    connections_amount = len(input_connections)
                typeAt = cmds.getAttr((obj + '.' + attribut), type=True)  # get attribute's type

                if input_connections or typeAt in ignored_types:
                    pass
                else:
                    valid_attrs.append(attribut)

            # Create dictionnary
            d_attr = {}
            if valid_attrs:
                for attr in valid_attrs:
                    value_rst = round(cmds.getAttr(obj + '.' + attr), 4)
                    d_attr[attr] = value_rst

            rstAt_val = str(d_attr)
            # Create or update 'resetAttr'
            if cmds.objExists(obj + '.resetAttr'):
                cmds.setAttr((obj + '.resetAttr'), l=False)
                cmds.setAttr((obj + '.resetAttr'), rstAt_val, l=True, type='string')
                print(('Reset value updated on : ' + obj))
            else:
                cmds.addAttr(obj, ln='resetAttr', dt='string')
                cmds.setAttr((obj + '.resetAttr'), rstAt_val, l=True, type='string')
                print(('Reset attribut created on : ' + obj))

    def apply_resetAttribut(self, listObj=None, setKey=False):
        if not listObj:
            listObj = cmds.ls(sl=True)

        if not listObj:
            return

        listZero = ['translateX', 'translateY', 'translateZ', 'rotateX', 'rotateY', 'rotateZ']
        listOne  = ['scaleX', 'scaleY', 'scaleZ', 'visibility']

        for anim in listObj:
            if cmds.objExists(anim + '.resetAttr'):
                toto = cmds.getAttr((anim + '.resetAttr'), asString=True)
                d_attr = eval(toto)

                for i, e in enumerate(d_attr.keys()):
                    attr      = list(d_attr.keys())[i]
                    ctrl_attr = '.'.join([anim,attr])
                    value     = d_attr[e]

                    if cmds.objExists(ctrl_attr):
                        lockVal = cmds.getAttr(ctrl_attr, l=True)
                        if not lockVal:
                            if setKey:
                                this_frame = cmds.currentTime(q=True)
                                cmds.setKeyframe(anim, t=this_frame, at=attr, v=value)
                            else:
                                cmds.setAttr(ctrl_attr, value)

            else:
                attrs = cmds.listAttr(anim, u=True, k=True)
                for at in attrs:
                    if not 'jointOrient' in at and not 'rotateOrder' in at:
                        animAt = anim + '.' + at
                        lockVal = cmds.getAttr(animAt, l=True)
                        listCo = cmds.listConnections(animAt, d=0, s=1)
                        typeAt = cmds.getAttr(animAt, type=True)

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