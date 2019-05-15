from supa.tools import Tool, get_toolbox_for


class GoToFrame(Tool):
    """
    <h3>Follicle Constraint</h3>
    <h5>DESCRIPTION</h5>
    <p>
    </p>
    <h5>AUTHORS</h5>
    <p>
     Lam LE THANH - lam@supamonks.com

     Copyright (C) SUPAMONKS STUDIO

     The information in this file is provided for the exclusive use of the
     licensees of Trocadero Studio.  Such users have the right to use, modify,
     and incorporate this code into other products for purposes authorized
     by the Trocadero Studio license agreement, without fee.
    </p>

    <h5>VERSION</h5>
    <p>2 - Avril 29, 2014</p>
    """

    WINDOW_NAME = "Go To Frame"

    def __init__(self, toolbox):
        super(GoToFrame, self).__init__(toolbox)
        self.win = ""
        self.num_shot_field = ""
        self.start_field = ""
        self.end_field = ""
        self.shots_list = ""
        self.dock = ""
        self.go_to_node = ""

    def title(self):
        return "Go To Frame"

    def color(self):
        return 199, 99, 188

    def icon(self):
        return "goto"

    def add_items_to_script_node(self):
        import maya.cmds as cmds

        cmds.setAttr(self.go_to_node + '.notes', '', type="string")
        getSelItem = cmds.textScrollList(self.shots_list, q=True, ai=True)
        if getSelItem is not None:
            for item in getSelItem:
                getNotes = cmds.getAttr(self.go_to_node + '.notes')
                if not getNotes:
                    cmds.setAttr(self.go_to_node + '.notes', item, type="string")
                else:
                    cmds.setAttr(self.go_to_node + '.notes', getNotes + ',' + item, type="string")

    def go_to(self):
        import maya.cmds as cmds

        selected = cmds.textScrollList(self.shots_list, q=True, si=True)
        cmds.currentTime(selected[0].split('  ----->  ')[-1].split('-')[0].strip(' '))
        cmds.playbackOptions(min=selected[0].split('  ----->  ')[-1].split('-')[0].strip(' '),
                             max=selected[0].split('  ----->  ')[-1].split('-')[1].strip(' '))

    def create_go_to_script(self):
        import maya.cmds as cmds

        if cmds.objExists('goToFrame') == 0:
            self.go_to_node = cmds.createNode('script', name='goToFrame')
            cmds.setAttr(self.go_to_node + '.scriptType', 1)
            cmds.addAttr(self.go_to_node, ln="notes", sn="nts", dt="string")
            self.add_items_to_script_node()

        else:
            cmds.textScrollList(self.shots_list, e=True, ra=True)
            # load notes
            getNotes = cmds.getAttr(self.go_to_node + '.notes')
            getNotes = getNotes.split(',')
            for str in getNotes:
                if str != '':
                    cmds.textScrollList(self.shots_list, e=True, a=str)

    def fill_script_shots(self):
        attribute = self.go_to_node + '.notes'
        cmds.setAttr(attribute, '', type="string")
        getSelItem = cmds.textScrollList(self.shots_list, q=True, ai=True)
        if getSelItem is not None:
            for item in getSelItem:
                getNotes = cmds.getAttr(attribute)
                if getNotes is None:
                    cmds.setAttr(attribute, item, type="string")
                else:
                    cmds.setAttr(attribute, getNotes + ',' + item, type="string")

    def add_shot(self):
        import maya.cmds as cmds

        numShot = cmds.textField(self.num_shot_field, q=True, tx=True)
        startFrame = cmds.intField(self.start_field, q=True, v=True)
        endFrame = cmds.intField(self.end_field, q=True, v=True)

        if numShot != '':
            cmds.textScrollList(self.shots_list, e=True,
                                a=numShot + '  ----->  ' + str(startFrame) + '  -  ' + str(endFrame))
        else:
            cmds.confirmDialog(title='ERROR', message='You have to enter a Shot Name', button=['Yes master'])

        self.fill_script_shots()

    def edit_shot(self):
        import maya.cmds as cmds

        getSelItemIndex = cmds.textScrollList(self.shots_list, q=True, sii=True)

        numShot = cmds.textField(self.num_shot_field, q=True, tx=True)
        startFrame = cmds.intField(self.start_field, q=True, v=True)
        endFrame = cmds.intField(self.end_field, q=True, v=True)

        if numShot != '':
            cmds.textScrollList(self.shots_list, e=True, rii=getSelItemIndex[0])
            cmds.textScrollList(self.shots_list, e=True, ap=[getSelItemIndex[0], numShot + '  ----->  ' + str(
                startFrame) + '  -  ' + str(endFrame)])
        else:
            cmds.confirmDialog(title='ERROR', message='You have to enter a Shot Name', button=['Yes master'])

        self.fill_script_shots()

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds
        if self.win:
            cmds.deleteUI(self.win, window=True)

        self.win = cmds.window(self.WINDOW_NAME, titleBarMenu=True, menuBar=True, title=self.WINDOW_NAME, rtf=True)

        cmds.columnLayout(adj=True)

        cmds.rowColumnLayout(numberOfColumns=3, columnWidth=[(1, 100), (2, 60), (3, 60)])

        cmds.text('Num Shot')
        cmds.text('Start Frame')
        cmds.text('End Frame')

        self.num_shot_field = cmds.textField()
        self.start_field = cmds.intField()
        self.end_field = cmds.intField()

        cmds.setParent('..')  # rowColumnLayout # 02

        cmds.columnLayout(adj=True)  # 03

        cmds.button(label='Add Shot', w=50, c=self.add_shot)
        cmds.button(label='edit selected Shot', w=50, c=self.edit_shot)

        cmds.separator(h=20)

        cmds.rowLayout(numberOfColumns=2, adj=True)  # 04

        self.shots_list = cmds.textScrollList(numberOfRows=15, allowMultiSelection=False,
                                              dcc='GoTo()', sc='selectedItem()')

        cmds.columnLayout(adj=True)  # 03
        cmds.iconTextButton(style='iconOnly', image1='T:\TOOLZ\SCRIPT\Maya\MAYA_2015\Scripts\COMMON\goToFrame\up.jpg',
                            label='move item up', c='moveItem(0)')
        cmds.iconTextButton(style='iconOnly', image1='T:\TOOLZ\SCRIPT\Maya\MAYA_2015\Scripts\COMMON\goToFrame\down.jpg',
                            label='move itemdown', c='moveItem(1)')
        # cmds.button(label='move item up',c='moveItem(0)')
        # cmds.button(label='move item down',c='moveItem(1)')
        cmds.separator(h=50)
        cmds.iconTextButton(style='iconOnly', image1='T:\TOOLZ\SCRIPT\Maya\MAYA_2015\Scripts\COMMON\goToFrame\del.jpg',
                            label='remove Selected Item', c='deleteSelected()')
        # cmds.button(label='remove Selected Item',c='deleteSelected()')
        cmds.setParent('..')  # columnLayout  #  04

        cmds.setParent('..')  # columnLayout  # 01

        cmds.separator(h=20)
        cmds.button(label='clear All', c='clearAll()')
        cmds.button(label='refresh', c='createGoToFrame_scriptNode()')
        cmds.separator(h=50)
        cmds.button(label='import from', c='importExport(0)')
        cmds.button(label='export to user folder', c='importExport(1)')
        cmds.separator(h=20)
        cmds.button(label='open user folder', c='importExport(2)')

        cmds.showWindow()

        # Show Windows
        cmds.showWindow(self.win)
        # Resize Windows
        cmds.window(self.win, edit=True)
        numOfItems = cmds.textScrollList(self.shots_list, q=True, ni=True)
        if numOfItems > 0:
            cmds.textScrollList(self.shots_list, e=True, sii=1)

        if cmds.dockControl(self.dock, ex=True):
            cmds.deleteUI(self.dock)
            cmds.dockControl(self.dock, w=310, area='left', content=self.win, l=self.win)
        else:
            self.dock = cmds.dockControl(self.win + "_dock", w=310, area='left', content=self.win, l=self.win)

        self.create_go_to_script()


GoToFrame(get_toolbox_for(__file__))
