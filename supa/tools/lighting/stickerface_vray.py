from supa.tools import Tool, get_toolbox_for


class StickerFaceVray(Tool):

    def __init__(self, toolbox):
        import supa.third_party as lib
        import maya.cmds as cmds
        import os

        super(StickerFaceVray, self).__init__(toolbox)

        sticker_face_path = os.path.join(os.path.dirname(lib.__file__), "stickerface")

        maya_version = cmds.about(version=True).split(' ', 1)[0]
        sticker_face_vray_plugin_path = os.path.join(sticker_face_path, "vray", "stickerface", "bin")
        VRAY_FOR_MAYA = os.environ.get('VRAY_FOR_MAYA%s_PLUGINS_x64' % maya_version, "")
        VRAY_FOR_MAYA = VRAY_FOR_MAYA.split(';')

        if sticker_face_vray_plugin_path not in VRAY_FOR_MAYA:
            print(("ADD sticker vray path %s" % sticker_face_path))
            VRAY_FOR_MAYA.append(sticker_face_vray_plugin_path)
            os.environ['VRAY_FOR_MAYA%s_PLUGINS_x64' % maya_version] = ';'.join(VRAY_FOR_MAYA)
            os.environ['VRAY_FOR_MAYA%s_PLUGINS' % maya_version] = ';'.join(VRAY_FOR_MAYA)

    def title(self):
        return "SF Vray"

    def color(self):
        return self.get_color('yellow')
        # return 200, 90, 220

    def icon(self):
        return "stickerface_v"

    def run(self, session, environment, context_oid):
        import supa.third_party as lib
        import sys
        import os

        sticker_face_path = os.path.join(os.path.dirname(lib.__file__), "stickerface")
        sticker_python_path = os.path.join(sticker_face_path, "maya")
        if sticker_python_path not in sys.path:
            sys.path.append(sticker_python_path)

        sticker_face_plugin_path = os.path.join(sticker_python_path, "stickerface", "plugin")
        MAYA_PLUG_IN_PATH = os.environ.get("MAYA_PLUG_IN_PATH", "")
        MAYA_PLUG_IN_PATH = MAYA_PLUG_IN_PATH.split(';')

        if sticker_face_plugin_path not in MAYA_PLUG_IN_PATH:
            MAYA_PLUG_IN_PATH.append(sticker_face_plugin_path)
            os.environ["MAYA_PLUG_IN_PATH"] = ';'.join(MAYA_PLUG_IN_PATH)

        import maya.cmds as cmds

        maya_version = cmds.about(version=True).split(' ', 1)[0]
        sticker_face_vray_plugin_path = os.path.join(sticker_face_path, "vray", "stickerface", "bin")
        VRAY_FOR_MAYA = os.environ.get('VRAY_FOR_MAYA%s_PLUGINS_x64' % maya_version, "")
        VRAY_FOR_MAYA = VRAY_FOR_MAYA.split(';')

        if sticker_face_vray_plugin_path not in VRAY_FOR_MAYA:
            VRAY_FOR_MAYA.append(sticker_face_vray_plugin_path)
            os.environ['VRAY_FOR_MAYA%s_PLUGINS_x64' % maya_version] = ';'.join(VRAY_FOR_MAYA)

        from stickerface import main_vray

        # reload(main_vray)
        main_vray.main()


StickerFaceVray(get_toolbox_for(__file__))
