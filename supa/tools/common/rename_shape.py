from supa.tools import Tool, get_toolbox_for


class RenameShape(Tool):
    """
    <p>
    <h3>Rename Shape</h3>
    <br>
    <b><i>
    Rename shapes which names differ to its transform
    </i></br>
    </p>
    """

    def __init__(self, toolbox):
        super(RenameShape, self).__init__(toolbox)

    def title(self):
        return "RNM Shape"

    def icon(self):
        return "rename"

    def color(self):
        return self.get_color('blue')
        # return 200, 255, 230

    def run(self, session, environment, context_oid):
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
                            shape + '.intermediateObject')
                    except ValueError:
                        pass
                    else:
                        if not intermediate:
                            name = node + "Shape"
                    cmds.rename(shape, name)


RenameShape(get_toolbox_for(__file__))
