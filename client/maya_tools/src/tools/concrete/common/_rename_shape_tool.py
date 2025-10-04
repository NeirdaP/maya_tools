from maya_tools.src.tools.abstract.tool import Tool


class RenameShapeTool(Tool):
    """
    <p>
    <h3>Rename Shape</h3>
    <br>
    <b><i>
    Rename shapes which names differ to its transform
    </i></br>
    </p>
    """
    def title(self):
        return "RNM Shape"

    @property
    def icon_name(self):
        return "rename"

    def color(self):
        return self.ToolColor.BLUE

    def run(self):
        import maya.cmds as cmds

        transformSel = cmds.ls(sl=True, transforms=True)

        # node=transformSel[0]
        for node in transformSel:
            lsShapes = cmds.listRelatives(node, s=True, f=True)
            if lsShapes:
                for i, shape in enumerate(lsShapes, 1):
                    name = node + "ShapeOrig"
                    try:
                        intermediate = cmds.getAttr(
                                f'{shape}.intermediateObject')
                    except ValueError:
                        pass
                    else:
                        if not intermediate:
                            name = node + "Shape"
                    cmds.rename(shape, name)
