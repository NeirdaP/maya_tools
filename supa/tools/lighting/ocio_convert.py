from supa.tools import Tool, get_toolbox_for


class OCIOConvert(Tool):
    """
    <h3>Create a VRay Color converter an switch all selected nodes with these new conversion nodes</h3>
    """

    def __init__(self, toolbox):
        super(OCIOConvert, self).__init__(toolbox)

    def title(self):
        return "OCIO Conversion"

    def icon(self):
        return "colorspace"

    def color(self):
        return 200, 200, 200

    @classmethod
    def make_ocio_converter(cls, textures, config_file, render_color_space):
        import maya.cmds as cmds

        for texture in textures:
            input_color_space = "Utility - sRGB - Texture"
            if '.exr' in cmds.getAttr(texture + ".fileTextureName"):
                input_color_space = "Utility - Raw"
            ocio_convert = cmds.shadingNode("VRayTexOCIO", asTexture=True)
            cmds.setAttr(ocio_convert + ".ocioConfigFile", config_file, type="string")
            cmds.setAttr(ocio_convert + ".inColorSpace", input_color_space, type="string")
            cmds.setAttr(ocio_convert + ".outColorSpace", render_color_space, type="string")

            connexions = cmds.listConnections(texture, d=True, s=False, connections=True, plugs=True)
            for i in range(0, len(connexions), 2):
                attribute, destination = connexions[i:i + 2]
                print(attribute, destination)

                try:
                    cmds.disconnectAttr(attribute, destination)
                    cmds.connectAttr(ocio_convert + "." + attribute.rsplit('.', 1)[-1], destination)
                except Exception as e:
                    print(e)

            cmds.connectAttr(texture + ".outColor", ocio_convert + ".baseTexture")

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds

        config_file = cmds.colorManagementPrefs(q=True, configFilePath=True)
        render_color_space = cmds.colorManagementPrefs(q=True, renderingSpaceName=True)
        textures = cmds.ls(selection=True, textures=True)
        if not config_file:
            raise RuntimeError("Please set OCIO color space")
        if not textures:
            raise RuntimeError("Please select a texture")
        self.make_ocio_converter(textures, config_file, render_color_space)


OCIOConvert(get_toolbox_for(__file__))
