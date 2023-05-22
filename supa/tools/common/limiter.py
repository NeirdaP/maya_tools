from supa.tools import Tool, get_toolbox_for


class Limiter(Tool):

    WINDOW_NAME = "Limiter"

    def __init__(self, toolbox):
        super(Limiter, self).__init__(toolbox)
        self.limit = 2
        self.win = ""

    def title(self):
        return "Limiter"

    def color(self):
        return 200, 90, 220

    # def icon(self):
    #     return "limiter"

    def set_limits(self, *args):
        import maya.cmds
        sel = maya.cmds.ls(sl=True)
        self.limit = float(
            maya.cmds.floatFieldGrp('limit', q=True, value=True)[0])
        for ctrl in sel:
            maya.cmds.transformLimits(
                ctrl, tx=(-self.limit, self.limit), etx=(1, 1))
            maya.cmds.transformLimits(
                ctrl, ty=(-self.limit, self.limit), ety=(1, 1))
            maya.cmds.transformLimits(
                ctrl, tz=(-self.limit, self.limit), etz=(1, 1))

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds

        if self.win:
            cmds.deleteUI(self.win)

        self.win = cmds.window(
            self.WINDOW_NAME, titleBarMenu=True, menuBar=True,
            title=self.WINDOW_NAME, rtf=True)

        tabs = cmds.tabLayout(innerMarginWidth=5, innerMarginHeight=5)
        child1 = cmds.columnLayout(
            rowSpacing=10, columnAttach=('both', 5), adjustableColumn=True)
        cmds.text(' ')
        cmds.text('Setup')
        cmds.text(' ')
        cmds.text('Set Limits to selection')
        cmds.floatFieldGrp('limit', value1=2, label='Limit value', pre=3)
        cmds.button('Set', command=self.set_limits)
        cmds.text('...')

        cmds.setParent('..')

        cmds.tabLayout(tabs, edit=True, tabLabel=(child1, 'Limits'))

        cmds.showWindow()


Limiter(get_toolbox_for(__file__))
