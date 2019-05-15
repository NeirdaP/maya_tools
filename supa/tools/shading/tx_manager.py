from supa.tools import UITool, get_toolbox_for


class TXManager(UITool):
    """
    <h3>TX Manager</h3>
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
    <p>
    2 - ? - Work for "shad-render" and "Setup" and "Mod"
    - work for All scene, if is not a type "mod" "shadRender" or "Setup" save on User Folder
    </p>
    """

    WINDOW_NAME = "TX Manager"
    TX_EXE = r'I:\bin\SolidAngle\Arnold\maketx.exe'

    def __init__(self, toolbox):
        super(TXManager, self).__init__(toolbox)
        self.overwrite_check = ""
        self.progress_bar = ""
        self.status_field = ""

    def title(self):
        return "TX"

    def color(self):
        return 255, 200, 220

    def icon(self):
        return "tx_manager"

    def process(self, files):
        import maya.cmds as cmds
        import os
        import subprocess

        overwrite = cmds.checkBox(self.overwrite_check, q=True, v=True)
        cmds.text(self.status_field, e=True, text="Start:\n")

        to_process = set()
        if not overwrite:
            for file in files:
                base, ext = os.path.splitext(file)
                if os.path.exists(base + '.tx'):
                    cmds.text(self.status_field, e=True,
                              insertText=os.path.basename(file) + ".tx file already exist, Skipped")
                else:
                    to_process.add(file)
            else:
                to_process.add(file)

        if not to_process:
            cmds.confirmDialog(title='Confirm', message='No files to convert', button=['OK'])
            return

        cmds.progressBar(self.progress_bar, e=True, maxValue=len(to_process))

        length = len(to_process)
        for i, file in enumerate(to_process):
            cmds.text(self.status_field, e=True,
                      insertText='\nProcessing file %d/%d: %s' % (i, length, os.path.basename(file)))
            output = os.path.splitext(file)[0] + '.tx'
            try:
                subprocess.check_call([self.TX_EXE, '-o', output, file])
            except subprocess.CalledProcessError as e:
                cmds.text(self.status_field, e=True,
                          insertText='\n%s processing failed: %r' % e.message)
            else:
                cmds.text(self.status_field, e=True,
                          insertText='\n%s processed successfully' % output)
            cmds.progressBar(self.progress_bar, edit=True, step=1)

        cmds.confirmDialog(title='Confirm', message='Process Finish', button=['OK'])

        cmds.progressBar(self.progress_bar, edit=True, pr=0)

    def make_tx_from_folder(self):
        import maya.cmds as cmds
        import os
        folders = cmds.fileDialog2(dialogStyle=2, fm=2, okc='Select')
        files = []

        for folder in folders:
            if not os.path.isdir(folder):
                continue

            for filename in os.listdir(folder):
                files.append(os.path.join(folder, filename))

        self.process(files)

    def make_tx_from_scene(self):
        import maya.cmds as cmds
        import os

        maya_files = cmds.ls(type='file')

        to_process = set()
        for file in maya_files:
            file_path = cmds.getAttr(file + '.fileTextureName')
            if os.path.exists(file_path):
                to_process.add(to_process)

        self.process(to_process)

    def switch_to_tx(self):
        import maya.cmds as cmds
        import os

        files = cmds.ls(type='file')

        # file = files[0]
        for file in files:
            ftn = cmds.getAttr(file + '.fileTextureName')
            if ftn:
                base, ext = os.path.splitext(ftn)
                if ext.lower() != '.tx':
                    cmds.setAttr(file + '.fileTextureName', base + '.tx', type='string')

    def switch_to_base(self):
        import maya.cmds as cmds
        import os

        files = cmds.ls(type='file')

        # file = files[0]
        for file in files:
            ftn = cmds.getAttr(file + '.fileTextureName')
            if ftn:
                directory, filename = os.path.split(ftn)
                base, ext = os.path.splitext(filename)
                if ext.lower() == '.tx':
                    for element in os.listdir(directory):
                        if element.startswith(base) and not element.endswith('tx'):
                            cmds.setAttr(file + '.fileTextureName', os.path.join(directory, element), type='string')
                            break

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds

        super(TXManager, self).run(session, environment, context_oid)

        cmds.columnLayout(adj=True)
        self.overwrite_check = cmds.checkBox('tx_overwrite_chk', l='Overwrite if exist')

        cmds.button(label='Make TX \n( from Scene )', c=self.make_tx_from_scene, en=True, bgc=[.4, .7, .4])

        cmds.separator(h=20)
        cmds.button(label='Make TX \n( from Folder )', c=self.make_tx_from_folder, en=True, bgc=[.3, .5, .7])
        cmds.separator(h=20)

        self.progress_bar = cmds.progressBar(maxValue=10)
        self.status_field = cmds.scrollField(editable=False, wordWrap=False, text='Ready.')

        cmds.separator(h=20)

        cmds.button(label='Switch All Files To TX', c=self.switch_to_tx)
        cmds.button(label='Switch All File To Base Extention', c=self.switch_to_base)

        cmds.showWindow()

        # Show Windows
        cmds.showWindow(self.win)
        # Resize Windows
        cmds.window(self.win, edit=True)


TXManager(get_toolbox_for(__file__))

