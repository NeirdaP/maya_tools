import os.path
import shutil
import zipfile

import maya.cmds as cmds
from maya_tools.supa.tools import Tool, get_toolbox_for


# DEPRECATED
# TODO - Change path from r"I:\bin\EnvIt\EnvIt_1.4.0.zip" to
#  \\supafiles.isi01.supamonks.lan\IT\apps_ressources
ENV_IT_SERVER_PATH = r"\\supafiles.isi01.supamonks.lan\IT\apps_ressources\MAYA\EnvIt\EnvIt_1.4.0.zip"


class EnvItTool(Tool):
    """
    DEPRECATED
    """

    def title(self):
        return "EnvIt"

    def color(self):
        return 120, 255, 170

    def icon(self):
        return "envIt"

    def run(self, session, environment, context_oid):
        try:
            from EnvIt import EnvIt_UI
        except ImportError:
            script_dir = cmds.internalVar(userScriptDir=True)
            envIt_basename = os.path.basename(ENV_IT_SERVER_PATH)
            local_path = os.path.join(script_dir, envIt_basename)
            print(ENV_IT_SERVER_PATH, local_path)
            shutil.copyfile(ENV_IT_SERVER_PATH, local_path)
            with zipfile.ZipFile(local_path) as myzip:
                myzip.extractall(script_dir)
            from EnvIt import EnvIt_UI

        import importlib
        importlib.reload(EnvIt_UI)

        self.ui = EnvIt_UI.showUI()


EnvItTool(get_toolbox_for(__file__))
