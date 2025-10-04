from maya_tools.src.tools.abstract.tool import Tool


class BrSmoothWeights(Tool):
    def title(self):
        return "brSmoothWeights"

    def color(self):
        return self.ToolColor.YELLOW

    def icon(self):
        return "brave_rabbit"

    def run(self):
        from maya import cmds, mel
        from smks_core.src.qt.dialogs.info_dialog import InfoDialog

        cmds.loadPlugin('matrixNodes.mll')
        mel.eval("source brSmoothWeightsCreateMenuItems;"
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
