import functools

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
    def handle_dialog_result(cls, dialog, config_file):
        import maya.cmds as cmds

        cmds.setAttr("vraySettings.rgbColorSpace", 2)

        render_color_space = dialog.get_output_space()
        for texture in dialog.get_textures():
            input_color_space = dialog.get_input_space(texture)
            destinations = cmds.listConnections(texture + ".outColor", d=True, s=False)

            if destinations and 'OCIO' in cmds.nodeType(destinations[0]):
                ocio_convert = destinations[0]
                if not render_color_space:
                    for attribute in cmds.listAttr(ocio_convert, read=True, connectable=True, output=True):
                        if 'color' in attribute.lower() or 'texture' in attribute.lower():
                            destination = cmds.listConnections(ocio_convert + '.' + attribute, d=True, s=False, plugs=True)
                            if destination:
                                for destination in destination:
                                    try:
                                        cmds.disconnectAttr(ocio_convert + '.' + attribute, destination)
                                        cmds.connectAttr(texture + "." + attribute, destination)
                                    except Exception as e:
                                        print(e)
                    continue
            else:
                ocio_convert = cmds.shadingNode("VRayTexOCIO", name=texture+"ColorConverted", asTexture=True)
                cmds.connectAttr(texture + ".outColor", ocio_convert + ".baseTexture")
                cmds.setAttr(texture + ".colorSpace", "Utility - Raw", type="string")

            if render_color_space and input_color_space:
                for attribute in cmds.listAttr(texture, read=True, connectable=True, output=True):
                    if 'color' in attribute.lower() or 'texture' in attribute.lower():
                        destination = cmds.listConnections(texture + '.' + attribute, d=True, s=False, plugs=True)
                        if destination:
                            for destination in destination:
                                if destination.split('.', 1)[0] == ocio_convert:
                                    continue
                                try:
                                    cmds.disconnectAttr(texture + '.' + attribute, destination)
                                    cmds.connectAttr(ocio_convert + "." + attribute, destination)
                                except Exception as e:
                                    print(e)

                cmds.setAttr(ocio_convert + ".ocioConfigFile", config_file, type="string")
                cmds.setAttr(ocio_convert + ".inColorSpace", input_color_space, type="string")
                cmds.setAttr(ocio_convert + ".outColorSpace", render_color_space, type="string")

                try:
                    cmds.setAttr(texture + ".vrayFileGammaEnable", 0)
                except:
                    pass

    @classmethod
    def make_ocio_converter(cls, textures, config_file):
        from . import ocio_dialog

        dialog = ocio_dialog.OCIOConvertUi(textures)
        dialog.accepted.connect(functools.partial(cls.handle_dialog_result, dialog, config_file))
        dialog.show()

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds

        config_file = cmds.colorManagementPrefs(q=True, configFilePath=True)
        textures = []
        for fileNode in cmds.ls(type='file'):
            if 'OCIO' in cmds.nodeType(fileNode):
                continue
            for attribute in cmds.listAttr(fileNode, read=True, connectable=True, output=True):
                if 'color' in attribute.lower() or 'texture' in attribute.lower():
                    textures.append(fileNode)
                    break

        if not config_file:
            raise RuntimeError("Please set OCIO color space")
        if not textures:
            raise RuntimeError("There is no textures which need conversion")
        self.make_ocio_converter(textures, config_file)


OCIOConvert(get_toolbox_for(__file__))
