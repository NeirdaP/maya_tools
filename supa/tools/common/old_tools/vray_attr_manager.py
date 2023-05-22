from supa.tools import UITool, get_toolbox_for


class VrayUserAttrManager(UITool):
    """
    <h3>VRay User Attributes Manager</h3>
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

    WINDOW_NAME = "VRay User Attr Manager"
    VRAY_ATTR_SET = "ObjectsWithVrayUserAttr"

    def __init__(self, toolbox):
        super(VrayUserAttrManager, self).__init__(toolbox)
        self.type_field = ""
        self.family_field = ""
        self.asset_field = ""
        self.color_field = ""

        self.string_field = ""

    def title(self):
        return "Attr Manager"

    def color(self):
        return 199, 99, 188

    def icon(self):
        return "vray"

    @classmethod
    def compute_export_path(cls):
        import os
        return os.path.join(
            UITool.compute_export_path(), "VrayAttr",
            cls.compute_export_basename())

    def open_output_folder(self, *args):
        import os

        export_path = self.compute_export_path()
        os.startfile(export_path)

    def attribute_value(self):
        import maya.cmds as cmds

        attr_value = ''

        attributes = dict()

        attributes['type'] = cmds.textFieldGrp(
            self.type_field, q=True, tx=True)
        attributes['family'] = cmds.textFieldGrp(
            self.family_field, q=True, tx=True)
        attributes['asset'] = cmds.textFieldGrp(
            self.asset_field, q=True, tx=True)
        attributes['color'] = cmds.textFieldGrp(
            self.color_field, q=True, tx=True)
        custom = cmds.textFieldGrp(self.string_field, q=True, tx=True)
        if not any(attributes.values()) and not custom:
            cmds.confirmDialog(
                title='No String Given', message='You have to enter a String',
                button=['Ok'], defaultButton='Ok', dismissString='Ok')
            return ''
        for key, value in list(attributes.items()):
            if value:
                attr_value = attr_value + '%s=%s' % (key.title(), value) + ';'
        if custom:
            attr_value = attr_value + custom
        return attr_value

    @classmethod
    def set_vray_attribute(cls, maya_id, vray_attribute):
        import maya.cmds

        if not maya.cmds.attributeQuery('vrayUserAttributes', node=maya_id, exists=True):
            try:
                maya.cmds.vray(
                    'addAttributesFromGroup', maya_id, "vray_user_attributes", 1)
            except AttributeError:
                maya.cmds.addAttr(maya_id, ln='vrayUserAttributes', dt="string")

            maya.cmds.setAttr(
                maya_id + '.vrayUserAttributes', vray_attribute, type='string')
        else:
            maya.cmds.setAttr(
                maya_id + '.vrayUserAttributes', vray_attribute, type='string')

    def set_vray_attr(self, *args):
        import maya.cmds as cmds
        attr_value = self.attribute_value()

        if not attr_value:
            return

        sels = cmds.ls(sl=True)
        for sel in sels:
            self.set_vray_attribute(sel, attr_value)

    def append_vray_attr(self, *args):
        import maya.cmds as cmds
        attr_value = self.attribute_value()

        if not attr_value:
            return

        sels = cmds.ls(sl=True)
        for sel in sels:
            existing = ''
            try:
                existing = cmds.getAttr(sel + ".vrayUserAttributes")
            except Exception:
                pass
            if not existing == '':
                if not existing.endswith(';'):
                    existing = existing + ';'
            self.set_vray_attribute(sel, existing + attr_value)

    def remove_vray_attr(self, *args):
        import maya.cmds as cmds

        sels = cmds.ls(sl=True)
        for sel in sels:
            try:
                cmds.getAttr(sel + ".vrayUserAttributes")
            except Exception:
                pass
            else:
                self.set_vray_attribute(sel, '')

    def clear_fields(self, *args):
        import maya.cmds as cmds

        cmds.textFieldGrp(self.asset_field, e=True, tx='')
        cmds.textFieldGrp(self.color_field, e=True, tx='')
        cmds.textFieldGrp(self.family_field, e=True, tx='')
        cmds.textFieldGrp(self.type_field, e=True, tx='')
        cmds.textFieldGrp(self.string_field, e=True, tx='')

    def set_type(self, value):
        import maya.cmds as cmds

        cmds.textFieldGrp(self.type_field, e=True, tx=value)

    def export(self, selected=False):
        import maya.cmds as cmds

        import os
        import json

        # mode 0 : Export All
        # mode 1 : Export from selected

        export_path = self.compute_export_path()
        if not os.path.exists(export_path):
            try:
                os.makedirs(export_path)
            except OSError:
                pass
        export_file = cmds.fileDialog2(
            fileFilter="*.json",
            caption="Export Vray Attributes",
            startingDirectory=export_path,
            fileMode=0,
            okCaption="Export"
        )
        if not export_file:
            return
        export_file = export_file[0]
        list_usr_attr = []
        for node in cmds.ls(transforms=True, sl=selected):
            try:
                usr_attr = cmds.getAttr(node + '.vrayUserAttributes')
                if not usr_attr:
                    continue
                list_usr_attr.append([node.rsplit(':', 1)[-1], usr_attr])
            except ValueError:
                pass

        with open(export_file, 'w') as fp:
            json.dump(list_usr_attr, fp)

    def import_attr(self, replace=False):
        import maya.cmds as cmds
        import json

        export_path = self.compute_export_path()
        import_file = cmds.fileDialog2(
            fileFilter="*.json",
            caption="Export Vray Attributes",
            startingDirectory=export_path,
            fileMode=1,
            okCaption="Export"
        )
        if not import_file:
            return
        import_file = import_file[0]

        with open(import_file, 'r') as fp:
            list_usr_attr = json.load(fp)

            for node, user_attr in list_usr_attr:
                matched = cmds.ls("*:*%s" % node, r=True)
                for match in matched:
                    existing = ''
                    if not replace:
                        try:
                            existing = cmds.getAttr(
                                match + ".vrayUserAttributes")
                        except Exception:
                            pass
                        else:
                            existing = existing + ';'
                    self.set_vray_attribute(match, existing + user_attr)

    @classmethod
    def create_vray_user_attr_set(cls, *args):
        import maya.cmds as cmds
        cls.delete_vray_user_attr_set()

        objects = cmds.ls('*.vrayUserAttributes', r=True)
        if objects:
            objects = [object.rsplit('.', 1)[0] for object in objects]
            cmds.select(objects)
            cmds.sets(objects, name=cls.VRAY_ATTR_SET)

    @classmethod
    def delete_vray_user_attr_set(cls, *args):
        import maya.cmds as cmds

        if cmds.objExists(cls.VRAY_ATTR_SET):
            cmds.delete(cls.VRAY_ATTR_SET)

    def run(self, session, environment, context_oid):
        import maya.cmds as cmds

        super(VrayUserAttrManager, self).run(session, environment, context_oid)
        w_width = 400
        w_height = 100
        cmds.window(self.win, e=True, w=w_width, h=w_height)

        cmds.columnLayout(adj=True)

        cmds.text(
            label='Create a set of all objects which have VRay User Attributes'
        )
        cmds.rowLayout(
            numberOfColumns=2, columnAlign2=('center', 'center'), adj=True)
        cmds.button(
            label='Create', c=self.create_vray_user_attr_set,
            width=w_width / 3, bgc=[0.2, .6, .8])
        cmds.button(
            label='Delete', c=self.delete_vray_user_attr_set,
            width=w_width / 3, bgc=[0.8, .4, .5])
        cmds.setParent('..')
        cmds.separator(h=50)

        self.type_field = cmds.textFieldGrp(label='Type', tx='')

        cmds.popupMenu(parent=self.type_field)
        cmds.menuItem(label='ACTORS', c=lambda *args: self.set_type('ACTORS'))
        cmds.menuItem(label='PROPS', c=lambda *args: self.set_type('PROPS'))
        cmds.menuItem(label='SETS', c=lambda *args: self.set_type('SETS'))

        self.family_field = cmds.textFieldGrp(label='Family', tx='')
        self.asset_field = cmds.textFieldGrp(label='Asset', tx='')
        self.color_field = cmds.textFieldGrp(label='Color', tx='')
        self.string_field = cmds.textFieldGrp(label='Custom', tx='')
        cmds.button(label='Clear', c=self.clear_fields, bgc=[0.8, .4, .5])

        cmds.separator(h=50)

        cmds.button(label='Set', c=self.set_vray_attr, bgc=[0.3, .8, .3])
        cmds.button(label='Append', c=self.append_vray_attr, bgc=[0, .6, .8])
        cmds.button(label='Remove', c=self.remove_vray_attr, bgc=[0.8, .3, .3])

        cmds.separator(h=50)

        cmds.text(label='Export / Import Vray User Attributs:')
        cmds.button(
            label='Export All',
            c=lambda *args: self.export(False), bgc=[0.3, .8, .3])
        cmds.button(
            label='Export From Selected',
            c=lambda *args: self.export(True), bgc=[0.2, .8, .6])
        cmds.button(
            label='Import and Replace',
            c=lambda *args: self.import_attr(True), bgc=[0, .6, .8])
        cmds.button(
            label='Import and Add',
            c=lambda *args: self.import_attr(False), bgc=[0, .7, 1])
        cmds.separator(h=20)
        cmds.button(label='Open Folder', c=self.open_output_folder)

        cmds.showWindow()

        # Show Windows
        cmds.showWindow(self.win)
        # Resize Windows
        cmds.window(self.win, edit=True)


VrayUserAttrManager(get_toolbox_for(__file__))
