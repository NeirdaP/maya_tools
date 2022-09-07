from supa.tools import Tool, get_toolbox_for


class BankSnapshot(Tool):
    """
    <h3>Bank Snapshot</h3>
    Make a thumbnail for the Kabaret asset
    """

    def __init__(self, toolbox):
        super(BankSnapshot, self).__init__(toolbox)
        self.limit = 2

    def title(self):
        return "K Thumb"

    def icon(self):
        return "k_snapshot"

    def color(self):
        return 200, 90, 220

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds
        import tempfile
        import os
        import shutil

        tempdir = tempfile.mkdtemp()
        tempfile = os.path.join(tempdir, "snapshot")

        # snapShot
        cmds.playblast(
            format='image', filename=tempfile, frame=1, clearCache=0, viewer=0,
            showOrnaments=0, fp=4, percent=100, compression='png', quality=100)
        # copy scene
        thumbnail = os.listdir(tempdir)
        if thumbnail:
            context_parent = session.cmds.Flow.get_parent_oid(context_oid)
            asset_oid = session.cmds.Flow.resolve_path(
                context_parent + "/asset")
            thumb_dest = session.cmds.Flow.get_value(asset_oid + "/thumbnail")
            try:
                os.makedirs(os.path.dirname(thumb_dest))
            except OSError:
                pass
            print(("Copy snapshot to %r" % thumbnail))
            shutil.copyfile(os.path.join(tempdir, thumbnail[0]), thumb_dest)
        shutil.rmtree(tempdir)


BankSnapshot(get_toolbox_for(__file__))
