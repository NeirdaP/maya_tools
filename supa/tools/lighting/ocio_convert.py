from supa.tools import Tool, get_toolbox_for


class OCIOConvert(Tool):
    """
    <h3>OCIO Converter</h3>
    Create a VRay Color converter an switch all selected nodes with these new conversion nodes
    """

    def __init__(self, toolbox):
        super(OCIOConvert, self).__init__(toolbox)

    def title(self):
        return "OCIO Conversion"

    def icon(self):
        return "colorspace_convert"

    def color(self):
        return 200, 200, 200

    @classmethod
    def make_ocio_converter(cls, textures, config_file):
        import maya.cmds as cmds
        from . import ocio_dialog

        dialog = ocio_dialog.OCIOConvertUi(textures)
        result = dialog.exec_()

        if not result or result == dialog.Rejected:
            return

        cmds.setAttr("vraySettings.rgbColorSpace", 2)

        render_color_space = dialog.get_output_space()
        for texture in textures:
            input_color_space = dialog.get_input_space(texture)

            ocio_convert = cmds.shadingNode("VRayTexOCIO", name=texture+"ColorConverted", asTexture=True)
            cmds.setAttr(ocio_convert + ".ocioConfigFile", config_file, type="string")
            cmds.setAttr(ocio_convert + ".inColorSpace", input_color_space, type="string")
            cmds.setAttr(ocio_convert + ".outColorSpace", render_color_space, type="string")

            connexions = cmds.listConnections(texture, d=True, s=False, connections=True, plugs=True)
            for i in range(0, len(connexions), 2):
                attribute, destination = connexions[i:i + 2]
                if 'color' not in attribute.lower() and 'texture' not in attribute.lower():
                    continue

                try:
                    cmds.disconnectAttr(attribute, destination)
                    cmds.connectAttr(ocio_convert + "." + attribute.rsplit('.', 1)[-1], destination)
                except Exception as e:
                    print(e)

            cmds.connectAttr(texture + ".outColor", ocio_convert + ".baseTexture")
            cmds.setAttr(texture + ".colorSpace", "Utility - Raw", type="string")
            try:
                cmds.setAttr(texture + ".vrayFileGammaEnable", 0)
            except:
                pass

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds

        config_file = cmds.colorManagementPrefs(q=True, configFilePath=True)
        _textures = cmds.ls(selection=True)
        textures = []
        for texture in _textures:
            try:
                cmds.getAttr(texture + ".fileTextureName")
            except Exception:
                pass
            else:
                textures.append(texture)

        if not config_file:
            raise RuntimeError("Please set OCIO color space")
        if not textures:
            raise RuntimeError("Please select a texture")
        self.make_ocio_converter(textures, config_file)


OCIOConvert(get_toolbox_for(__file__))
