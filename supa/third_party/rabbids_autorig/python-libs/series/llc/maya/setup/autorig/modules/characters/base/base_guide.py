# coding: utf-8
__author__ = "David"
__refactor_date__ = 20180608
__refactor_author__ = "Juline"

import maya.cmds as mc

from series.llc.maya.setup.autorig.core import naming, namespace, custom, links, shape_scale, inspection, custom_shape_joint
from series.llc.maya.setup.autorig.core.elements import Elements
from series.llc.maya.setup.autorig.modules import modulesFonctions

############# class Base structure ###############

class BaseGuide(object):

#    nspaceBase = "%s" % naming.nsBase

    def __initBase__(self, core_data, *args):
        self.core_data = core_data

        if not BaseGuide.__name__ in self.core_data:
            self.core_data[BaseGuide.__name__] = {}


    def generate(self, core_data, *args):

        self.__initBase__(core_data)

        recupG = []
        ###### GROUPS ######
        ElType = "El_Group"
        ElType2 = "El_ArrowCircle"

        nspaceBase = "%s" % naming.nsBase


        ## Create grps_Base
        GrpnameBaseBuf = "%s_%s_%s" % (naming.prefixName[3], naming.prefixName[0], naming.wor)
        nameGlobalGuide = "%s_%s" % (naming.prefixName[0], naming.wor)
        GrpnameBase = "%s_%s" % (naming.prefixName[9], naming.wor)
        GrpnameBuf = "%s_%s" % (naming.prefixName[3], naming.wor)
        GrpnameSurf = "%s_%s_%s" % (naming.prefixName[3], naming.prefixName[7], naming.wor)
        if mc.namespace(ex=':'+naming.nsTpl+':'+nspaceBase):
            print 'WORLD already exist'


        else :
            nspace = namespace.crtNspace(nspaceBase, 0)
            Elements.ShapeType(ElType, GrpnameBaseBuf)
            Elements.ShapeType(ElType, GrpnameBase)
            Elements.ShapeType(ElType, GrpnameBuf)
            Elements.ShapeType(ElType, GrpnameSurf)
            ## Parent grp_Base/buf_Base
            child1 = nspace + ':' + GrpnameBase
            parent1 = nspace + ':' + GrpnameBuf
            ParentBuf = links.Connects(child1, parent1)
            Elements.ShapeType(ElType2, nameGlobalGuide)
            shape_scale.ShapeSize(nspace + ':' + nameGlobalGuide, 10, 10, 10)
            custom.freezeScale(nspace + ':' + nameGlobalGuide)
            valColor = "Yellow"
            custom.El_Color(nspace + ':' + nameGlobalGuide, valColor)
            ParentBuf = links.Connects(nspace + ':' + GrpnameBuf, nspace + ':' + nameGlobalGuide)
            ParentBuf = links.Connects(nspace + ':' + GrpnameSurf, nspace + ':' + GrpnameBaseBuf)
            ParentBuf = links.Connects(nspace + ':' + nameGlobalGuide, nspace + ':' + GrpnameBaseBuf)
            # Create Adj Fly
            createRootFly = mc.group(n="%s_FLY" % naming.prefixName[3], em=True, p=nspace + ':' + nameGlobalGuide)
            ctrFly = mc.joint(n="%s_FLY" % naming.prefixName[0], rad=1)
            custom_shape_joint.FusionJointShape(nspace + ':' + nameGlobalGuide, ctrFly, 1, "El_Fly", valColor,[0, 0, 0])
            mc.move(0, 7, 0, createRootFly)
            #modulesFonctions.crtModuleDataNode(naming.nsArm, sidePart=self.sidePart, ctrlFK=self.ctrlFK, type=self.type,numbSk=self.numbSk)

            namespace.setNspace(':')

        recupG.append(naming.nsTpl + ':' + nspaceBase + ':' + GrpnameBase)
        recupG.append(naming.nsTpl + ':' + nspaceBase + ':' + GrpnameBuf)
        recupG.append(naming.nsTpl + ':' + nspaceBase + ':' + nameGlobalGuide)
        recupG.append(naming.nsTpl + ':' + nspaceBase + ':' + GrpnameBaseBuf)
        recupG.append(naming.nsTpl + ':' + nspaceBase + ':' + GrpnameSurf)

        self.core_data[BaseGuide.__name__] = recupG
        return self.core_data