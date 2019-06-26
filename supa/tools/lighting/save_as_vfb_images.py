import os

from supa.tools import Tool, get_toolbox_for


class SaveVFB(Tool):
    """
    <h3>Render Preset</h3>
    <h5>DESCRIPTION</h5>
    <p>
    Save current rendering as VFB
    </p>
    <h5>AUTHORS</h5>
    <p>
     Lam LE THANH - lam@supamonks.com
     Steeve VINCENT - steeve@supamonks.com
     Copyright (C) SUPAMONKS STUDIO

     The information in this file is provided for the exclusive use of the
     licensees of Trocadero Studio.  Such users have the right to use, modify,
     and incorporate this code into other products for purposes authorized
     by the Trocadero Studio license agreement, without fee.
    </p>
    """

    def __init__(self, toolbox):
        super(SaveVFB, self).__init__(toolbox)

    @classmethod
    def compute_export_path(cls):
        import os
        from datetime import date

        date = date.today().strftime("%y_%m_%d")
        path = os.path.join(Tool.compute_export_path(), "VFB", "Render", date)
        try:
            os.makedirs(path)
        except OSError:
            pass
        return path

    def title(self):
        return "Save VFB"

    def icon(self):
        return "save_vfb"

    def color(self):
        return 214, 200, 158

    def save(self):
        import maya.cmds as cmds

        cmds.vrend(cloneVFB=True)

        export_folder = self.compute_export_path()

        current_file_format = cmds.getAttr("defaultRenderGlobals.imageFormat")
        cmds.setAttr("defaultRenderGlobals.imageFormat", 32)

        file_name = self.compute_export_basename() + "_v%03d.png"
        i = 1
        while os.path.isfile(os.path.join(export_folder, file_name % i)):
            i = i + 1
        export_file = os.path.join(export_folder, file_name % i)
        cmds.vray("vfbControl", "-saveimage", export_file)
        cmds.setAttr("defaultRenderGlobals.imageFormat", current_file_format)
        # cmds.vray("vfbControl", "-historysave")
        if os.path.isfile(export_file):
            open_folder = 'Open Folder'

            result = cmds.confirmDialog(title='Done', message='The following image has been created:\n%r' % export_file,
                               button=['OK', open_folder], defaultButton='OK')
            if result == open_folder:
                os.startfile(export_folder)

        else:
            cmds.confirmDialog(title='Error',
                                        message='<font color="red">%r cannot be created</font>,'
                                               ' make sure the VFB has been rendered before saving' % export_file,
                                        button=['OK'], defaultButton='OK')

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds
        cmds.loadPlugin('vrayformaya.mll')
        self.save()


SaveVFB(get_toolbox_for(__file__))
