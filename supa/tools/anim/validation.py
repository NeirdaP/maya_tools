from supa.tools import Tool, get_toolbox_for


class AnimValidation(Tool):

    WINDOW_NAME = "Anim Validation"

    def __init__(self, toolbox):
        super(AnimValidation, self).__init__(toolbox)
        self.win = ""
        self.root_check_result = ""
        self.references_check_result = ""
        self.assets_check_result = ""
        self.groups = ['_DEFORMERS_', '_LAYOUT_', '_MESHES_', '_LIGHTS_']

    def title(self):
        return "Valid"

    def icon(self):
        return "checklist"

    def color(self):
        return self.get_color('green')
        # return 90, 255, 220

    def createGroupForCleaningAnimScene(self):
        import maya.cmds as cmds

        result = []
        for group in self.groups:
            if not cmds.objExists(group):
                result.append(cmds.group(em=True, name=group))
            else:
                result.append(group)
        self.groups = result
        return result

    def check_root(self):
        import maya.cmds as cmds

        groups = self.createGroupForCleaningAnimScene()

        cmds.select(ado=True)
        selected = set(cmds.ls(sl=True))
        for group in groups + ['_ASSETS_']:
            try:
                selected.remove(group)
            except KeyError:
                pass

        if selected:
            cmds.text(self.root_check_result, e=True, label="To much Objects in the outliner\'s Root, Clean IT !",
                      bgc=[1, 0, 0])
        else:
            cmds.text(self.root_check_result, e=True, label="Perfect, The outliner\'s Root is Clean", bgc=[0, 1, 0])

    def check_references(self):
        import maya.cmds as cmds

        all_ids = cmds.ls('id*')

        invalid = []

        for idGrp in all_ids:
            listAll = cmds.listRelatives(idGrp, ad=True, s=False, f=True)
            if listAll:
                for node in listAll:
                    if cmds.nodeType(node) == 'transform':
                        if not cmds.referenceQuery(node, isNodeReferenced=True):
                            invalid.append(node)

        if invalid:
            cmds.text(self.references_check_result, e=True,
                      label="These objects seems to be references but are not referenced: %r" % invalid,
                      bgc=[1, 0, 0])
        else:
            cmds.text(self.references_check_result, e=True,
                      label="References seems good", bgc=[0, 1, 0])

    def check_assets(self):
        import maya.cmds as cmds

        cmds.select(ado=True)
        selected = cmds.ls(sl=True)

        invalid = [node for node in selected if 'id' in node and ':' in node]

        if invalid:
            cmds.text(self.assets_check_result, e=True,
                      label="Some ASSETS founded at the Root of the Scene. Go Check The set and Clean It !!",
                      bgc=[1, 0, 0])
        else:
            cmds.text(self.assets_check_result, e=True, label="ASSETS seems good", bgc=[0, 1, 0])

    def valid_it(self):
        self.check_root()
        self.check_references()
        self.check_assets()

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds

        # kill the script windows if it exist
        if self.win:
            cmds.deleteUI(self.win, window=True)

        # Create Windows
        win = cmds.window(self.WINDOW_NAME, titleBarMenu=True, title=self.WINDOW_NAME, rtf=True)

        cmds.columnLayout(adj=True)

        cmds.text(label="Check Root:")
        self.root_check_result = cmds.text(label="", bgc=[0, 0, 0])

        cmds.separator(h=10)

        cmds.text(label="Check References")
        self.references_check_result = cmds.text(label="", bgc=[0, 0, 0])

        cmds.separator(h=10)

        cmds.text(label="Assets Places:")
        self.assets_check_result = cmds.text(label="", bgc=[0, 0, 0])

        cmds.separator(h=10)

        cmds.text(label="check NURBS:")
        cmds.text(label="", bgc=[0, 0, 0])

        cmds.separator(h=10)

        cmds.text(label="Animation Layers:")
        cmds.text(label="", bgc=[0, 0, 0])

        cmds.separator(h=10)

        cmds.text(label="Visibility status On Groups:")
        cmds.text(label="", bgc=[0, 0, 0])

        cmds.separator(h=20)
        cmds.button(label='re-execute', bgc=[0.5, 0.9, 0.6], c=self.valid_it)

        cmds.showWindow(win)

        self.valid_it()


AnimValidation(get_toolbox_for(__file__))
