from supa.tools import Tool, get_toolbox_for


class AlignGround(Tool):
    """
    <p>
    <h3>Align Ground</h3>
    <br>
    <b><i>

    </i></b>
    </p>
    """

    WINDOW_NAME = "Align Ground Tool"

    def __init__(self, toolbox):
        super(AlignGround, self).__init__(toolbox)
        self.limit = 2
        self.win = None
        self.morePrecision_checkBoxGrp = None
        self.align_with = []
        self.first_selection_lbl = None

    def title(self):
        return "Align"

    def color(self):
        return self.get_color('blue')
        # return 88, 150, 220

    def select_align_with(self, *args):
        import maya.cmds as cmds

        self.align_with = cmds.ls(long=True, selection=True, type='dagNode')
        short_selection = cmds.ls(selection=True, type='dagNode')
        if len(short_selection) > 6:
            short_selection = short_selection[:3] + short_selection[-3:]
        cmds.text(
            self.first_selection_lbl,
            label="Alignment with: %r" % short_selection, edit=True)

    def align(self, *args):
        import maya.cmds as cmds

        if not self.align_with:
            cmds.text(
                self.first_selection_lbl,
                label="Please define objects to align with", edit=True)
            return

        curSel = cmds.ls(long=True, selection=True, type='dagNode')
        duplicated = cmds.duplicate(curSel)

        if len(curSel) > 1:
            # combin all meshes and freeze
            combindPoly = cmds.polyUnite(duplicated)
            cmds.DeleteHistory()
        else:
            # juste freeze
            combindPoly = duplicated
            cmds.FreezeTransformations()

        # if cmds.checkBoxGrp(self.morePrecision_checkBoxGrp, q=True, v1=True):
        #     cmds.polySmooth()

        cmds.align(self.align_with[0], combindPoly[0], atl=True, y='Min')
        cmds.delete(combindPoly[0])

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds
        # kill the script windows if it exist
        if self.win:
            cmds.deleteUI(self.win, window=True)

        self.align_with = []

        self.win = cmds.window(
            self.WINDOW_NAME, titleBarMenu=True, menuBar=True,
            title=self.WINDOW_NAME, rtf=True)

        cmds.rowColumnLayout(numberOfColumns=1)

        cmds.text("Align two set of objects:")
        cmds.button(
            label='Use Selection As Objects To Align With',
            c=self.select_align_with)
        self.first_selection_lbl = cmds.text(
            "first_selection_lbl",
            label="Alignment with: %r" % self.align_with)
        # self.morePrecision_checkBoxGrp = cmds.checkBoxGrp(label='Precisely')

        cmds.button(label='Align With Selection', c=self.align)
        # Show Windows
        cmds.showWindow(self.win)


AlignGround(get_toolbox_for(__file__))
