import maya.cmds as cmds

class minus_bruceDeNice:
    def __init__(self):
        self.prefix = 'smks'
        self.attr_moouthOpen = self.prefix + '_mouthIsOpen'

    def add_attribute(self, obj, name):
        cmds.addAttr(obj, ln=name, at='double', dv=0, min=0, max=1)
        cmds.setAttr('%s.%s' % (obj, name), e=True, k=True)

    def add_attributeMouthOpen(self):
        self.add_attribute(self.pos_loc, self.attr_moouthOpen)
        cmds.connectAttr('C_corp_geo_bsNode.C_corp_openMouth_corBs', '%s.%s' % (self.pos_loc, self.attr_moouthOpen))

    def set_asset(self, name):
        self.asset = name
        self.pos_loc = 'POS_%s_LOC' % self.asset.upper()


    def _run(self):
        self.add_attributeMouthOpen()