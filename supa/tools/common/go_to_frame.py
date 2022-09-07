from supa.tools import UITool, get_toolbox_for


class GoToFrame(UITool):
    """
    <h3>Go To Frame</h3>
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
        self.go_to_node = None

    def __del__(self):
        import maya.cmds as cmds

        if self.go_to_node and cmds.objExists(self.go_to_node):
            cmds.delete(self.go_to_node)

    def title(self):
        return "Go To Frame"

    def color(self):
        return 199, 99, 188

    def icon(self):
        return "goto"

    @classmethod
    def compute_export_path(cls):
        import os
        return os.path.join(
            UITool.compute_export_path(), "GoTo",
            cls.compute_export_basename())

    def add_items_to_script_node(self):
        import maya.cmds as cmds

        cmds.setAttr(self.go_to_node + '.notes', '', type="string")
        getSelItem = cmds.textScrollList(self.shots_list, q=True, ai=True)
        if getSelItem is not None:
            for item in getSelItem:
                getNotes = cmds.getAttr(self.go_to_node + '.notes')
                if not getNotes:
                    cmds.setAttr(
                        self.go_to_node + '.notes', item, type="string")
                else:
                    cmds.setAttr(
                        self.go_to_node + '.notes', getNotes + ',' + item,
                        type="string")

    def go_to(self, *args):
        import maya.cmds as cmds

        selected = cmds.textScrollList(self.shots_list, q=True, si=True)
        cmds.currentTime(
            selected[0].split('  ----->  ')[-1].split('-')[0].strip(' '))
        cmds.playbackOptions(
            min=selected[0].split('  ----->  ')[-1].split('-')[0].strip(' '),
            max=selected[0].split('  ----->  ')[-1].split('-')[1].strip(' '))

    def create_go_to_script(self, *args):
        import maya.cmds as cmds

        if cmds.objExists('goToFrame'):
            self.go_to_node = cmds.ls("goToFrame")[0]
            self.update_node_from(self.go_to_node)
        else:
            self.go_to_node = cmds.createNode('script', name='goToFrame')
            cmds.setAttr(self.go_to_node + '.scriptType', 1)
            cmds.addAttr(self.go_to_node, ln="notes", sn="nts", dt="string")
            self.fill_node_notes()
        return self.go_to_node

    def update_node_from(self, go_to_node):
        import maya.cmds as cmds

        cmds.textScrollList(self.shots_list, e=True, ra=True)
        # load notes
        notes = cmds.getAttr(go_to_node + '.notes')
        cmds.setAttr(self.go_to_node + '.notes', notes, type="string")

        notes = notes.split(',')
        for str in notes:
            if str:
                cmds.textScrollList(self.shots_list, e=True, a=str)

    def fill_node_notes(self):
        import maya.cmds as cmds

        attribute = self.go_to_node + '.notes'
        cmds.setAttr(attribute, '', type="string")
        items = cmds.textScrollList(self.shots_list, q=True, ai=True)
        if items:
            cmds.setAttr(attribute, ','.join(items), type="string")

    def add_shot(self, *args):
        import maya.cmds as cmds

        numShot = cmds.textField(self.num_shot_field, q=True, tx=True)
        startFrame = cmds.intField(self.start_field, q=True, v=True)
        endFrame = cmds.intField(self.end_field, q=True, v=True)

        if numShot != '':
            cmds.textScrollList(
                self.shots_list, e=True,
                a=numShot + '  ----->  ' + str(
                    startFrame) + '  -  ' + str(endFrame))
        else:
            cmds.confirmDialog(
                title='ERROR', message='You have to enter a Shot Name',
                button=['Yes master'])

        self.fill_node_notes()

    def edit_shot(self, *args):
        import maya.cmds as cmds

        getSelItemIndex = cmds.textScrollList(
            self.shots_list, q=True, sii=True)

        numShot = cmds.textField(self.num_shot_field, q=True, tx=True)
        startFrame = cmds.intField(self.start_field, q=True, v=True)
        endFrame = cmds.intField(self.end_field, q=True, v=True)

        if numShot != '':
            cmds.textScrollList(
                self.shots_list, e=True, rii=getSelItemIndex[0])
            cmds.textScrollList(
                self.shots_list, e=True,
                ap=[getSelItemIndex[0],
                    numShot + '  ----->  ' + str(
                    startFrame) + '  -  ' + str(endFrame)])
        else:
            cmds.confirmDialog(
                title='ERROR', message='You have to enter a Shot Name',
                button=['Yes master'])

        self.fill_node_notes()

    def move_item(self, mode):
        import maya.cmds as cmds

        numOfItems = cmds.textScrollList(self.shots_list, q=True, ni=True)
        getSelItem = cmds.textScrollList(self.shots_list, q=True, si=True)
        getSelItemIndex = cmds.textScrollList(
            self.shots_list, q=True, sii=True)

        if mode == 0:
            if getSelItemIndex[0] > 1:
                cmds.textScrollList(
                    self.shots_list, e=True, rii=getSelItemIndex)
                cmds.textScrollList(
                    self.shots_list, e=True,
                    ap=[int(getSelItemIndex[0]) - 1, getSelItem[0]])
                cmds.textScrollList(
                    self.shots_list, e=True, sii=int(getSelItemIndex[0]) - 1)

        if mode == 1:
            if getSelItemIndex[0] < numOfItems:
                cmds.textScrollList(
                    self.shots_list, e=True, rii=getSelItemIndex)
                cmds.textScrollList(
                    self.shots_list, e=True,
                    ap=[int(getSelItemIndex[0]) + 1, getSelItem[0]])
                cmds.textScrollList(
                    self.shots_list, e=True, sii=int(getSelItemIndex[0]) + 1)
        self.add_items_to_script_node()

    def clear_all(self, *args):
        import maya.cmds as cmds

        confirm = cmds.confirmDialog(
            title='Confirm', message='Are you sure?', button=['Yes', 'No'],
            defaultButton='Yes', cancelButton='No', dismissString='No')
        if confirm == 'Yes':
            cmds.textScrollList(self.shots_list, e=True, ra=True)
        self.add_items_to_script_node()

    def delete_selected(self, *args):
        import maya.cmds as cmds

        confirm = cmds.confirmDialog(
            title='Confirm', message='Are you sure?', button=['Yes', 'No'],
            defaultButton='Yes', cancelButton='No', dismissString='No')
        if confirm == 'Yes':
            cmds.textScrollList(
                self.shots_list, e=True, rii=cmds.textScrollList(
                    self.shots_list, q=True, sii=True))
        self.add_items_to_script_node()

    def import_export(self, mode):
        import maya.cmds as cmds
        import os

        export_path = self.compute_export_path()

        # create dir path if not exist
        try:
            os.makedirs(export_path)
        except Exception:
            pass
        print((mode, export_path))
        if mode == 0:
            confirmDial = cmds.confirmDialog(
                title='Confirm',
                message='\n'.join([
                    'Import a New shot file will remove the older one. '
                    'Are you sure you want that ?']),
                button=['Yes', 'No'], defaultButton='Yes', cancelButton='No',
                dismissString='No')
            if confirmDial == 'Yes':
                if cmds.objExists('goToFrame'):
                    cmds.delete('goToFrame')
                filename = cmds.fileDialog2(
                    fileMode=1, caption="Import file", fileFilter="*.ma",
                    dir=export_path)
                if filename:
                    nodes = cmds.file(
                        filename, force=True, i=True, returnNewNodes=True,
                        options="v=0;", typ="mayaAscii")
                    self.update_node_from(nodes[0])
        elif mode == 1:
            file_name = os.path.basename(
                cmds.file(q=True, sn=True)) or "untitled"
            increment = 1
            ext = '.ma'
            fileNameExp = file_name.split('.')[0] + '-saveShots'

            file_name = fileNameExp + "%03d" + ext

            while os.path.exists(
                    os.path.join(export_path, file_name % increment)) != 0:
                increment = increment + 1

            file_path = os.path.join(export_path, file_name % increment)

            print((cmds.ls("*goTo*")))
            if cmds.objExists('goToFrame'):
                cmds.select('goToFrame')
                print((
                    cmds.file(
                        file_path, force=True, options="v=0;", typ="mayaAscii",
                        pr=True, es=True)
                ))

        elif mode == 2:
            os.startfile(export_path)

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds
        import os

        super(GoToFrame, self).run(session, environment, context_oid)

        cmds.columnLayout(adj=True)

        cmds.rowColumnLayout(
            numberOfColumns=3, columnWidth=[(1, 100), (2, 60), (3, 60)])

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

        self.shots_list = cmds.textScrollList(
            numberOfRows=15, allowMultiSelection=False, dcc=self.go_to)

        cmds.columnLayout(adj=True)  # 03
        file_path = os.path.join(
            'T:', os.path.sep, 'TOOLZ', 'SCRIPT', 'Maya', 'MAYA_2015',
            'Scripts', 'COMMON', 'goToFrame')
        cmds.iconTextButton(
            style='iconOnly',
            image1=os.path.join(file_path, 'up.jpg'),
            label='move item up', c=lambda *args: self.move_item(0))
        cmds.iconTextButton(
            style='iconOnly',
            image1=os.path.join(file_path, 'down.jpg'),
            label='move itemdown', c=lambda *args: self.move_item(1))
        # cmds.button(label='move item up',c='moveItem(0)')
        # cmds.button(label='move item down',c='moveItem(1)')
        cmds.separator(h=50)
        cmds.iconTextButton(
            style='iconOnly', image1=os.path.join(file_path, 'del.jpg'),
            label='remove Selected Item', c=self.delete_selected)
        # cmds.button(label='remove Selected Item',c='deleteSelected()')
        cmds.setParent('..')  # columnLayout  #  04

        cmds.setParent('..')  # columnLayout  # 01

        cmds.separator(h=20)
        cmds.button(label='clear All', c=self.clear_all)
        cmds.button(label='refresh', c=self.create_go_to_script)
        cmds.separator(h=50)
        cmds.button(label='import from', c=lambda *args: self.import_export(0))
        cmds.button(
            label='export to user folder',
            c=lambda *args: self.import_export(1))
        cmds.separator(h=20)
        cmds.button(
            label='open user folder', c=lambda *args: self.import_export(2))
        self.create_go_to_script()

        # Show Windows
        cmds.showWindow(self.win)
        # Resize Windows
        cmds.window(self.win, edit=True, w=200, h=True)


GoToFrame(get_toolbox_for(__file__))
