from supa.tools import Tool, get_toolbox_for


class BrSmoothWeights(Tool):
    def __init__(self, toolbox):
        super(BrSmoothWeights, self).__init__(toolbox)

    def title(self):
        return "brSmoothWeights"

    def color(self):
        return self.get_color('yellow')

    def icon(self):
        return "brave_rabbit"

    def run(self, session, environment, context_oid):
        import maya
        # from smks_core.utils.maya import display
        from supa.lib.py_tools.qt.dialogs.info_dialog import InfoDialog

        maya.cmds.loadPlugin('matrixNodes.mll')
        maya.mel.eval(
            "source brSmoothWeightsCreateMenuItems;"
            "brSmoothWeightsAddMenuCommand;")
        dialog = InfoDialog(
            '"brSmoothWeights" plugin is now available!\n'
            'Functions can be found down the "Skin" menu:\n'
            '{0}Skin\n'
            '{0}{0}Smooth Skin Weights\n'
            '{0}{0}{0}Paint Smooth Weights Tool\n'
            '{0}{0}{0}Paint Transfert Weights Tool\n'.format(' ' * 4),
            center=False
        )
        dialog.exec_()


BrSmoothWeights(get_toolbox_for(__file__))
