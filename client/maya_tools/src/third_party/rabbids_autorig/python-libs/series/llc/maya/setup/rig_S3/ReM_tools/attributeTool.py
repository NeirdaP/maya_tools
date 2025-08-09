__author__ = 'Remy Dereux'
__refactor_date__ = 20180607
__refactor_author__ = "Juline"


from series.llc.maya.setup.rig_S3 import ReM_core, ReM_gui, ReM_lib
import os
import json
import maya.cmds as mc
from PySide2.QtWidgets import QMainWindow
from PySide2.QtCore import Qt, QTimer


root = os.path.dirname(__file__).replace('\\', '/')
icon_path = os.path.join(root + '/', 'icons/')
ui_file = os.path.join(root + '/', 'ui/attributeTool.ui')
ui_file_scriptEditor = os.path.join(root + '/',
                                    'ui/attributeTool_scriptEditor.ui')
ui_file_nodeOutliner = os.path.join(root + '/',
                                    'ui/attributeTool_nodeOutliner.ui')
form_class, base_class = ReM_gui.load_ui(ui_file)
form_class_scriptEditor, base_class_scriptEditor = ReM_gui.load_ui(ui_file_scriptEditor)
form_class_nodeOutliner, base_class_nodeOutliner = ReM_gui.load_ui(ui_file_nodeOutliner)


class AttributeTool(form_class, base_class):

    def __init__(self, parent=None):
        #
        # run ui
        self.parent = parent or ReM_gui.getMayaWindow()
        super(AttributeTool, self).__init__(self.parent)
        self.setupUi(self)
        if isinstance(self.parent, QMainWindow):
            self.setWindowFlags(Qt.Window)
        #
        # init
        self.popup_menu = {}
        self._item = ''
        self.selected_nodes = []
        self.selected_attributes = ''
        self.nodeOutliner = None
        self.scriptEditor = None
        self.dynamic_selection = None
        self.width = 376
        self.height = 331
        self.json_file = os.environ['USERPROFILE'] + '/Documents/maya/scripts/attributeTool/attributeTool.json'
        self.directory = os.environ['USERPROFILE'] + '/Documents/maya/scripts/attributeTool/'
        self.data = self.read_json(self.json_file)
        self.createDefaultPresetsFiles(self.directory)
        self.populateByNode()
        self.btnGroup_mode = ReM_gui.setButtonGroup(self.btn_keyable, self. btn_displayable, self.btn_hidden)
        #
        # -------------------------------------------------------------------------------------------
        # TABS
        # -------------------------------------------------------------------------------------------
        #
        ReM_lib.saveOptionToPrefs('ReM_attributeTool_tab', 0, o=False)
        self.tabWidget.currentChanged.connect(self.modeChanged)
        self.tabWidget.setCurrentIndex(mc.optionVar(q='ReM_attributeTool_tab'))
        ReM_gui.setTabSizePolicy(self.tabWidget, mc.optionVar(q='ReM_attributeTool_tab'))
        if mc.optionVar(q='ReM_attributeTool_tab') == 1:
            self.dynamic_selection = mc.scriptJob(event=('SelectionChanged', self.populateByNode),
                                                  parent='ReM_attributeTool')
        #
        # -------------------------------------------------------------------------------------------
        # TAB ADD
        # -------------------------------------------------------------------------------------------
        #
        # add: attribute type
        ReM_lib.saveOptionToPrefs('ReM_attributeTool_type', 0, o=False)
        self.comb_type.currentIndexChanged.connect(self.typeChanged)
        self.comb_type.setCurrentIndex(mc.optionVar(q='ReM_attributeTool_type'))
        #
        # add: attribute preset
        self.btn_savePreset.clicked.connect(self.saveEditPreset)
        presetMenu = ReM_gui.ContextMenu(self.lv_presets, onItemOnly=True)
        presetMenu.addActions(('Remove preset', lambda: self.removePreset(self.lv_presets.selectedItems())),
                              ('Edit script', lambda: self.launchScriptEditor(self.comb_type.currentText(), self.lv_presets.currentItem().text())),
                              ('Remove script', lambda: self.removeScript(self.comb_type.currentText(), self.lv_presets.currentItem().text())))
        self.lv_presets.itemDoubleClicked.connect(self.itemDoubleClicked)
        self.lv_presets.itemChanged.connect(self.presetNameChanged)
        self.lv_presets.itemSelectionChanged.connect(
            lambda: self.populateByPreset(self.lv_presets.currentItem().text()))
        #
        # add: enums
        itemMenu = ReM_gui.ContextMenu(self.lv_items)
        itemMenu.addActions(('Delete selected', lambda: ReM_gui.listWidget_deleteItems(self.lv_items, m='selected')),
                            ('Delete all', lambda: ReM_gui.listWidget_deleteItems(self.lv_items, m='all')))
        self.btn_addItem.clicked.connect(
            lambda: ReM_gui.listWidget_addItems(self.lv_items, self.txt_items.text()))
        #
        # add: multi
        ReM_lib.saveOptionToPrefs('ReM_attributeTool_multi', 0, o=False)
        self.comb_multi.currentIndexChanged.connect(
            lambda: ReM_lib.saveOptionToPrefs('ReM_attributeTool_multi', self.comb_multi.currentIndex()))
        self.comb_multi.setCurrentIndex(mc.optionVar(q='ReM_attributeTool_multi'))
        self.comb_multi.currentIndexChanged.connect(self.displayMultiMode)
        self.btn_attributes.clicked.connect(
            lambda: ReM_gui.listWidget_addItems(self.lv_multi, ReM_lib.getSelectedAttributes()))
        self.btn_string.clicked.connect(
            lambda: ReM_gui.listWidget_addItems(self.lv_multi, self.txt_string.text()))
        multiMenu = ReM_gui.ContextMenu(self.lv_multi)
        multiMenu.addActions(('delete selected', lambda: ReM_gui.listWidget_deleteItems(self.lv_multi, m='selected')),
                             ('delete all', lambda: ReM_gui.listWidget_deleteItems(self.lv_multi, m='all')))
        self.btn_output.clicked.connect(self.launchNodeOutliner)
        #
        # add: scriptEditor
        self.btn_scriptEditor.clicked.connect(
            lambda: self.launchScriptEditor(self.comb_type.currentText(), self.comb_type.currentText()))
        #
        # add: presetScript
        ReM_lib.saveOptionToPrefs('ReM_attributeTool_presetScript', True, o=False)
        self.btn_presetScript.toggled.connect(
            lambda: ReM_lib.saveOptionToPrefs('ReM_attributeTool_presetScript', self.btn_presetScript.isChecked()))
        self.btn_presetScript.setChecked(mc.optionVar(q='ReM_attributeTool_presetScript'))
        #
        # add: masterScript
        ReM_lib.saveOptionToPrefs('ReM_attributeTool_masterScript', True, o=False)
        self.btn_masterScript.toggled.connect(
            lambda: ReM_lib.saveOptionToPrefs('ReM_attributeTool_masterScript', self.btn_masterScript.isChecked()))
        self.btn_masterScript.setChecked(mc.optionVar(q='ReM_attributeTool_masterScript'))
        #
        # add: attr state
        ReM_lib.saveOptionToPrefs('ReM_attributeTool_attributeState', 'keyable', o=False)
        if mc.optionVar(q='ReM_attributeTool_attributeState') == 'keyable':
            self.btn_keyable.setChecked(True)
        elif mc.optionVar(q='ReM_attributeTool_attributeState') == 'displayable':
            self.btn_displayable.setChecked(True)
        elif mc.optionVar(q='ReM_attributeTool_attributeState') == 'hidden':
            self.btn_hidden.setChecked(True)
        self.btn_keyable.toggled.connect(
            lambda: ReM_lib.saveOptionToPrefs('ReM_attributeTool_attributeState', 'keyable'))
        self.btn_displayable.toggled.connect(
            lambda: ReM_lib.saveOptionToPrefs('ReM_attributeTool_attributeState', 'displayable'))
        self.btn_hidden.toggled.connect(
            lambda: ReM_lib.saveOptionToPrefs('ReM_attributeTool_attributeState', 'hidden'))
        #
        # add: actions
        self.btn_addAttr.clicked.connect(lambda: self.addAttribute(mc.ls(sl=True)))
        #
        # add: ui
        self.populateByType(self.comb_type.currentText())
        self.displayByType()
        self.displayMultiMode()
        #
        # -------------------------------------------------------------------------------------------
        # TAB EDIT
        # -------------------------------------------------------------------------------------------
        #
        # edit: comboBox ---> comb_attributeFilter
        ReM_lib.saveOptionToPrefs('ReM_attributeTool_attributeFilter', 0, o=False)
        self.comb_attributeFilter.currentIndexChanged.connect(self.attributeFilterChanged)
        self.comb_attributeFilter.setCurrentIndex(mc.optionVar(q='ReM_attributeTool_attributeFilter'))
        # edit: listWidget ---> lv_attributes
        attributesMenu = ReM_gui.ContextMenu(self.lv_attributes)
        attributesMenu.addActions(('delete selected', lambda: self.deleteAttribute(mode='selected')),
                                  ('delete all', lambda:self.deleteAttribute(mode='all')))
        self.lv_attributes.itemSelectionChanged.connect(self.populateByAttribute)
        self.btn_addItem_edit.clicked.connect(
            lambda: ReM_gui.listWidget_addItems(self.lv_items_edit, self.txt_items_edit.text()))
        self.btn_addItem_edit.clicked.connect(lambda: ReM_gui.clear_textEdit(self.txt_items_edit))

        # edit: actions
        self.lv_attributes.itemDoubleClicked.connect(self.itemDoubleClicked)
        self.lv_attributes.itemChanged.connect(self.attributeNameChanged)
        self.btn_moveUp.clicked.connect(lambda: self.moveAttribute(mode='up'))
        self.btn_moveDown.clicked.connect(lambda: self.moveAttribute(mode='down'))
        self.btn_editAttr.clicked.connect(self.editAttribute)

        # resize
        QTimer.singleShot(10, self.resizeWindow)

    # -------------------------------------------------------------------------------------------
    # EVENT
    # -------------------------------------------------------------------------------------------

    def resizeWindow(self):
        self.resize(self.width, self.height)

    def closeEvent(self, event):
        if mc.scriptJob(ex=self.dynamic_selection):
            mc.scriptJob(kill=self.dynamic_selection, force=True)

    # -------------------------------------------------------------------------------------------
    # TABS
    # -------------------------------------------------------------------------------------------

    def modeChanged(self, index):
        """ actions when tab changed """
        ReM_gui.setTabSizePolicy(self.tabWidget, index)
        ReM_lib.saveOptionToPrefs('ReM_attributeTool_tab', index)
        # dynamicSelectionCallBack
        if index == 0:
            if self.dynamic_selection and mc.scriptJob(ex=self.dynamic_selection):
                mc.scriptJob(kill=self.dynamic_selection, force=True)
        elif index == 1:
            self.populateByNode()
            self.dynamic_selection = mc.scriptJob(event=('SelectionChanged', self.populateByNode),
                                                  parent='ReM_attributeTool')

    # -------------------------------------------------------------------------------------------
    # ADD: UI
    # -------------------------------------------------------------------------------------------

    def typeChanged(self, index):
        ReM_lib.saveOptionToPrefs('ReM_attributeTool_type', index)
        self.populateByType(self.comb_type.currentText())
        self.displayByType()

    def getValues(self):
        """ get all windows values """
        values = {
            'name': self.txt_name.text(),
            'type': self.comb_type.currentText(),
            'mode': self.btnGroup_mode.checkedButton().text(),
            'items': ReM_gui.listWidget_getItems(self.lv_items),
            'hasDefault': self.chk_default.isChecked(),
            'hasMin': self.chk_min.isChecked(),
            'hasMax': self.chk_max.isChecked(),
            'default': self.spin_default.value(),
            'bool': self.chk_bool.isChecked(),
            'min': self.spin_min.value(),
            'max': self.spin_max.value(),
            'mtype': self.comb_multi.currentText(),
            'mitems': ReM_gui.listWidget_getItems(self.lv_multi),
            'scriptPreset': self.btn_presetScript.isChecked(),
            'scriptMaster': self.btn_masterScript.isChecked()
        }
        if not values['hasMin']:
            values['min'] = None
        if not values['hasMax']:
            values['max'] = None
        return values

    def setDefaultValues(self):
        """ set window params to default """
        values = self.getValues()
        self.txt_name.setText('')
        self.chk_default.setChecked(True)
        self.spin_default.setValue(0)
        self.chk_min.setChecked(False)
        self.spin_min.setValue(0)
        self.chk_max.setChecked(False)
        self.spin_max.setValue(1)
        self.chk_bool.setChecked(True)
        self.lv_items.clear()
        if values['type'] == 'multi':
            self.btn_hidden.setChecked(True)
        else:
            self.btn_keyable.setChecked(True)
        self.comb_multi.setCurrentIndex(0)
        ReM_gui.clear_lineInfo(self.line_info)

    def displayByType(self):
        attr_type = self.comb_type.currentText()
        if attr_type == 'float' or attr_type == 'integer':
            self.frame_spinner.show()
            self.frame_bool.hide()
            self.frame_enum.hide()
            self.frame_multi.hide()
        elif attr_type == 'bool':
            self.frame_spinner.hide()
            self.frame_bool.show()
            self.frame_enum.hide()
            self.frame_multi.hide()
        elif attr_type == 'enum':
            self.frame_spinner.hide()
            self.frame_bool.hide()
            self.frame_enum.show()
            self.frame_multi.hide()
        elif attr_type == 'multi':
            self.frame_spinner.hide()
            self.frame_bool.hide()
            self.frame_enum.hide()
            self.frame_multi.show()
        else:
            self.frame_spinner.hide()
            self.frame_bool.hide()
            self.frame_enum.hide()
            self.frame_multi.hide()

    def displayMultiMode(self):
        attr_type = self.comb_multi.currentText()
        self.lv_multi.clear()
        if attr_type == 'string':
            self.frame_message.hide()
            self.frame_string.show()
        elif attr_type == 'message':
            self.frame_message.show()
            self.frame_string.hide()

    def populateByType(self, attr_type):
        """ populate lv_presets when type changed """
        self.setDefaultValues()
        self.lv_presets.clear()
        if attr_type in self.data:
            for key in sorted(self.data[attr_type]):
                ReM_gui.listWidget_addItems(self.lv_presets, key)

    def populateByPreset(self, preset):
        """ populate lv_items when preset selected """
        values = self.getValues()
        if preset in ReM_gui.listWidget_getSelectedItems(self.lv_presets):
            self.lv_items.clear()
            data = self.data[values['type']][preset]
            if values['type'] == 'float' or values['type'] == 'integer':
                self.chk_default.setChecked(data['hasDefault'])
                self.spin_default.setValue(data['default'])
                self.chk_min.setChecked(data['hasMin'])
                self.spin_min.setValue(data['min'])
                self.chk_max.setChecked(data['hasMax'])
                self.spin_max.setValue(data['max'])
            elif values['type'] == 'bool':
                self.chk_bool.setChecked(data['bool'])
            elif values['type'] == 'enum':
                for item in data['items']:
                    ReM_gui.listWidget_addItems(self.lv_items, item)
            elif values['type'] == 'multi':
                if data['mtype'] == 'string':
                    self.comb_multi.setCurrentIndex(0)
                elif data['mtype'] == 'message':
                    self.comb_multi.setCurrentIndex(1)
                else:
                    self.comb_multi.setCurrentIndex(0)
            self.txt_name.setText(preset)
            try:
                if data['mode'] == 'keyable':
                    self.btn_keyable.setChecked(True)
                elif data['mode'] == 'displayable':
                    self.btn_displayable.setChecked(True)
                elif data['mode'] == 'hidden':
                    self.btn_hidden.setChecked(True)
                else:
                    self.btn_keyable.setChecked(True)
            except:
                pass
        else:
            self.setDefaultValues()

    def itemDoubleClicked(self, item):
        self._item = item.text()

    # -------------------------------------------------------------------------------------------
    # ADD: PRESETS
    # -------------------------------------------------------------------------------------------

    def saveEditPreset(self):
        """ save a new preset or edit an existing preset """
        #
        # init
        values = self.getValues()
        selected_presets = self.lv_presets.selectedItems()
        current_row = self.lv_presets.currentRow()
        #
        # checks
        if len(selected_presets) > 1:
            ReM_gui.setLineInfo(self.line_info, 'Please, select only one preset ...', c='yellow')
            return
        if values['name'] == '' and current_row < 0:
            ReM_gui.setLineInfo(self.line_info, 'Please, choose a name for the preset ...', c='yellow')
            return
        #
        # sets
        preset = values['name']
        if selected_presets:
            preset = selected_presets[0].text()
        #
        # save preset
        if not values['type'] in self.data:
            self.data[values['type']] = {}
        if values['type'] == 'float' or values['type'] == 'integer':
            self.data[values['type']][preset] =\
                {'mode': values['mode'], 'hasDefault': values['hasDefault'],
                 'hasMin': values['hasMin'], 'hasMax': values['hasMax'],
                 'default': values['default'], 'min': values['min'], 'max': values['max']}
        elif values['type'] == 'bool':
            self.data[values['type']][preset] = {'mode': values['mode'], 'bool': values['bool']}
        elif values['type'] == 'enum':
            self.data[values['type']][preset] = {'mode': values['mode'], 'items': values['items']}
        elif values['type'] == 'multi':
            self.data[values['type']][preset] = {'mtype': values['mtype']}
        self.write_json(self.json_file, self.data)
        #
        # reset window
        self.populateByType(values['type'])
        if selected_presets:
            self.lv_presets.setCurrentRow(current_row)
        #
        # success info
        if selected_presets:
            ReM_gui.setLineInfo(self.line_info, 'Preset {} edited'.format(preset))
        else:
            ReM_gui.setLineInfo(self.line_info, 'Preset {} saved'.format(preset))

    def removePreset(self, presets):
        """ remove a preset """
        # delete file
        result = mc.confirmDialog(title='Remove Preset', message='Are you sure?', button=['Yes', 'No'],
                                  defaultButton='Yes', cancelButton='No', dismissString='No')
        if result == 'Yes':
            values = self.getValues()
            for preset in presets:
                del self.data[values['type']][preset.text()]
                self.removeScript(values['type'], preset.text(), confirm=False)
            self.populateByType(values['type'])
            # success info
            ReM_gui.setLineInfo(self.line_info, 'Preset removed')
            self.write_json(self.json_file, self.data)

    def presetNameChanged(self, item):
        """ actions when preset rename """
        values = self.getValues()
        # rename file if exist
        python_file = os.path.join(self.directory, '{0}/{1}.py'.format(values['type'], self._item))
        if os.path.isfile(python_file):
            os.rename(
                os.path.join(self.directory, '{0}/{1}.py'.format(values['type'], self._item)),
                os.path.join(self.directory, '{0}/{1}.py'.format(values['type'], item.text())))
        # update data
        self.data[values['type']][item.text()] = self.data[values['type']].pop(self._item)
        self.write_json(self.json_file, self.data)
        # update lv
        self.populateByType(values['type'])

    # -------------------------------------------------------------------------------------------
    # ADD: JSON
    # -------------------------------------------------------------------------------------------

    @staticmethod
    def read_json(json_file):
        if not os.path.isfile(json_file):
            data = {}
        else:
            with open(json_file, 'r') as f:
                data = json.load(f)
        return data

    @staticmethod
    def write_json(json_file, data):
        with open(json_file, 'w') as f:
            json.dump(data, f, indent=2, sort_keys=True)

    # -------------------------------------------------------------------------------------------
    # ADD: SCRIPT EDITOR
    # -------------------------------------------------------------------------------------------

    def launchScriptEditor(self, attr_type, attr_preset):
        """ edit script for preset """
        # check if single selection
        selected_presets = self.lv_presets.selectedItems()
        if len(selected_presets) > 1:
            ReM_gui.setLineInfo(self.line_info, 'Please, select only one preset ...', c='yellow')
            return
        if self.scriptEditor:
            self.scriptEditor.close()
        atType = self.comb_type.currentText()
        atPreset = ''
        if self.lv_presets.currentItem():
            atPreset = self.lv_presets.currentItem().text()
        self.scriptEditor = AttributeToolScriptEditor(t=atType, p=atPreset)
        self.scriptEditor.show()

    def createDefaultPresetsFiles(self, directory):
        """ check default script files and create if needed """
        types = [self.comb_type.itemText(i) for i in range(self.comb_type.count())]
        for t in types:
            if not os.path.isdir('{0}/{1}/'.format(directory, t)):
                os.makedirs('{0}/{1}/'.format(directory, t))
            if not os.path.isfile('{0}/{1}/{2}.py'.format(directory, t, t)):
                with open('{0}/{1}/{2}.py'.format(directory, t, t), 'w') as outfile:
                    outfile.write('\"\"\" default {0} script \"\"\"'.format(t))

    def removeScript(self, attr_type, attr_preset, confirm=True):
        """ remove script if exist """
        # check if single selection
        selected_presets = self.lv_presets.selectedItems()
        if len(selected_presets) > 1:
            ReM_gui.setLineInfo(self.line_info, 'Please, select only one preset ...', c='yellow')
            return
        # check if file exist
        python_file = (os.path.join(self.directory, '{0}/{1}.py'.format(attr_type, attr_preset)))
        if not os.path.isfile(python_file):
            ReM_gui.setLineInfo(self.line_info, 'No script file for this preset ...', c='yellow')
            return
        # delete file
        if confirm:
            result = mc.confirmDialog(title='Remove Script', message='Are you sure?', button=['Yes', 'No'],
                                      defaultButton='Yes', cancelButton='No', dismissString='No')
        else:
            result = 'Yes'
        if result == 'Yes':
            os.remove(python_file)
        # success
        ReM_gui.setLineInfo(self.line_info, 'Script removed')

    def executeScript(self, *nodes, **kwargs):
        """ execute script on add attribute """
        # init
        nodes = ReM_core.convertToList(nodes)
        preset = ReM_core.getKwargs(kwargs, 'preset', 'p', '')
        attribute = ReM_core.getKwargs(kwargs, 'attribute', 'at', '')
        attr_type = ReM_core.getKwargs(kwargs, 'type', 'typ', '')
        items = ReM_core.getKwargs(kwargs, 'items', 'it', [])
        # check if file exist
        python_file = (os.path.join(self.directory, '{0}/{1}.py'.format(attr_type, preset)))
        if os.path.isfile(python_file):
            for node in nodes:
                execfile(python_file)

    # -------------------------------------------------------------------------------------------
    # ADD: NODE OUTLINER
    # -------------------------------------------------------------------------------------------

    def launchNodeOutliner(self):
        """ open node editor """
        nodes = mc.ls(sl=True) or []
        if not nodes or len(nodes) > 1:
            ReM_gui.setLineInfo(self.line_info, 'Please, select one node ...', c='yellow')
            return
        if self.nodeOutliner:
            self.nodeOutliner.close()
        self.nodeOutliner = AttributeToolNodeOutliner(self, nodes[0])
        self.nodeOutliner.show()

    # -------------------------------------------------------------------------------------------
    # ADD: ADD ATTRIBUTE
    # -------------------------------------------------------------------------------------------

    @ReM_core.undoable
    def addAttribute(self, selection):
        """ add attribute on selected nodes """
        values = self.getValues()
        # check selection
        if len(selection) == 0:
            ReM_gui.setLineInfo(self.line_info, 'Please, select a node ...', c='yellow')
            return
        # check if name set
        if values['name'] == '':
            ReM_gui.setLineInfo(self.line_info, 'Please, choose a name for the attribute ...', c='yellow')
            return
        # check if attribute doesn't exist
        for node in selection:
            existing_attributes = mc.listAttr(node) or []
            if values['name'] in existing_attributes:
                if not mc.attributeQuery(values['name'], n=node, m=True):
                    ReM_gui.setLineInfo(self.line_info, 'The attribute already exists on ' + node, c='yellow')
                    return
        # check if single selection
        selected_presets = self.lv_presets.selectedItems()
        if len(selected_presets) > 1:
            ReM_gui.setLineInfo(self.line_info, 'Please, select only one preset ...', c='yellow')
            return
        # if all good add attribute
        if values['type'] == 'float':
            ReM_lib.addFloat(selection, name=values['name'], mode=values['mode'], default=values['default'], min=values['min'], max=values['max'])
            if len(selected_presets) > 0 and values['scriptPreset']:
                self.executeScript(selection, p=selected_presets[0].text(), at=values['name'], typ=values['type'])
            if len(selected_presets) == 0 and values['scriptMaster']:
                self.executeScript(selection, p='master', at=values['name'], typ=values['type'])
        elif values['type'] == 'integer':
            ReM_lib.addInteger(selection, name=values['name'], mode=values['mode'], hasDefault=values['hasDefault'],
                               default=values['default'], hasMin=values['hasMin'], min=values['min'],
                               hasMax=values['hasMax'], max=values['max'])
            if len(selected_presets) > 0 and values['scriptPreset']:
                self.executeScript(selection, p=selected_presets[0].text(), at=values['name'], typ=values['type'])
            if len(selected_presets) == 0 and values['scriptMaster']:
                self.executeScript(selection, p='master', at=values['name'], typ=values['type'])
        elif values['type'] == 'bool':
            ReM_lib.addBool(selection, n=values['name'], m=values['mode'], v=values['bool'])
            if len(selected_presets) > 0 and values['scriptPreset']:
                self.executeScript(selection, p=selected_presets[0].text(), at=values['name'], typ=values['type'])
            if len(selected_presets) == 0 and values['scriptMaster']:
                self.executeScript(selection, p='master', at=values['name'], typ=values['type'])
        elif values['type'] == 'enum':
            ReM_lib.addEnum(selection, n=values['name'], m=values['mode'], e=values['items'])
            if len(selected_presets) > 0 and values['scriptPreset']:
                self.executeScript(selection, p=selected_presets[0].text(), at=values['name'], typ=values['type'],
                                   it=values['items'])
            if len(selected_presets) == 0 and values['scriptMaster']:
                self.executeScript(selection, p='master', at=values['name'], typ=values['type'], it=values['items'])
        elif values['type'] == 'multi':
            ReM_lib.addMulti(selection, name=values['name'], type=values['mtype'], items=values['mitems'])
        # success info
        ReM_gui.setLineInfo(self.line_info, 'Attribute added ...')
        # reselected nodes
        mc.select(selection)

    # -------------------------------------------------------------------------------------------
    # EDIT: UI
    # -------------------------------------------------------------------------------------------

    def getEditValues(self):
        """ get all windows values """
        values = {
            'items': ReM_gui.listWidget_getItems(self.lv_items_edit),
            'hasDefault': self.chk_default_edit.isChecked(),
            'hasMin': self.chk_min_edit.isChecked(),
            'hasMax': self.chk_max_edit.isChecked(),
            'default': self.spin_default_edit.value(),
            'bool': self.chk_bool_edit.isChecked(),
            'min': self.spin_min_edit.value(),
            'max': self.spin_max_edit.value()
        }
        return values

    def populateByNode(self):
        """ populate lv_attributes with selected nodes user attributes """
        # init
        attributesToShow = []
        mode = self.comb_attributeFilter.currentText()
        # actions
        self.lv_attributes.clear()
        self.selected_nodes = mc.ls(sl=True, o=True) or []
        # get attributes
        for node in self.selected_nodes:
            user_attributes = mc.listAttr(node, ud=True) or []
            if mode == 'All':
                attributes = user_attributes
            elif mode == 'Displayable':
                attributes = (mc.listAttr(node, ud=True, v=True, k=True) or []) + \
                             (mc.listAttr(node, ud=True, v=True, cb=True) or [])
                attributes.sort(key=lambda x: user_attributes.index(x))
            elif mode == 'Keyable':
                attributes = mc.listAttr(node, ud=True, v=True, k=True) or []
            if attributesToShow:
                attributesToShow = list(set(attributes).intersection(attributesToShow))
            else:
                attributesToShow = attributes
        # update ui
        for attr in attributesToShow:
            ReM_gui.listWidget_addItems(self.lv_attributes, attr)
        self.frame_spinner_edit.hide()
        self.frame_bool_edit.hide()
        self.frame_enum_edit.hide()

    def populateByAttribute(self):
        """ populate edit options by selected attribute in lv_attributes """
        self.selected_attributes = ReM_gui.listWidget_getSelectedItems(self.lv_attributes)
        if self.selected_attributes and self.selected_nodes:
            attribute = self.selected_attributes[0]
            item_type = mc.getAttr('{0}.{1}'.format(self.selected_nodes[0], attribute), type=True)
            if item_type == 'double' or item_type == 'long':
                # show good frame
                self.frame_spinner_edit.show()
                self.frame_bool_edit.hide()
                self.frame_enum_edit.hide()
                # set default
                default_value = mc.attributeQuery(attribute, node=self.selected_nodes[0], listDefault=True)
                self.spin_default_edit.setValue(default_value[0])
                # set min
                if mc.attributeQuery(attribute, node=self.selected_nodes[0], minExists=True):
                    self.chk_min_edit.setChecked(True)
                    self.spin_min_edit.setValue(mc.attributeQuery(attribute, node=self.selected_nodes[0], min=True)[0])
                else:
                    self.chk_min_edit.setChecked(False)
                    self.spin_min_edit.setValue(0)
                # set max
                if mc.attributeQuery(attribute, node=self.selected_nodes[0], maxExists=True):
                    self.chk_max_edit.setChecked(True)
                    self.spin_max_edit.setValue(mc.attributeQuery(attribute, node=self.selected_nodes[0], max=True)[0])
                else:
                    self.chk_max_edit.setChecked(False)
                    self.spin_max_edit.setValue(1)
            elif item_type == 'bool':
                # show good frame
                self.frame_spinner_edit.hide()
                self.frame_bool_edit.show()
                self.frame_enum_edit.hide()
                # set value
                self.chk_bool_edit.setChecked(mc.getAttr('{0}.{1}'.format(self.selected_nodes[0], attribute)))
            elif item_type == 'enum':
                self.frame_spinner_edit.hide()
                self.frame_bool_edit.hide()
                self.frame_enum_edit.show()
                # set items
                enums = mc.attributeQuery(attribute, node=self.selected_nodes[0], listEnum=True)[0]
                # convert items to list
                items = enums.split(':')
                self.lv_items_edit.clear()
                for item in items:
                    ReM_gui.listWidget_addItems(self.lv_items_edit, item)
        else:
            self.frame_spinner_edit.hide()
            self.frame_bool_edit.hide()
            self.frame_enum_edit.hide()

    def attributeFilterChanged(self, index):
        ReM_lib.saveOptionToPrefs('ReM_attributeTool_attributeFilter', index)
        self.populateByNode()

    def deleteAttribute(self, **kwargs):
        # init
        mode = ReM_core.getKwargs(kwargs, 'mode', 'm', 'selected')
        # attributes to delete
        if mode == 'selected':
            toDelete = ReM_gui.listWidget_getSelectedItems(self.lv_attributes)
        else:
            toDelete = ReM_gui.listWidget_getItems(self.lv_attributes)
        # delete attributes
        for attr in toDelete:
            for node in self.selected_nodes:
                mc.setAttr(node + '.' + attr, l=False)
                mc.deleteAttr(node + '.' + attr)
            ReM_gui.listWidget_deleteItems(self.lv_attributes, attr)


    # -------------------------------------------------------------------------------------------
    # EDIT: ACTIONS
    # -------------------------------------------------------------------------------------------

    def moveAttribute(self, **kwargs):
        # init
        mode = ReM_core.getKwargs(kwargs, 'mode', 'm', 'up')
        if self.selected_nodes:
            if self.selected_attributes:
                attributes = self.selected_attributes
                for node in self.selected_nodes:
                    if mode == 'up':
                        ReM_lib.moveAttributes(node, attributes, up=True)
                    elif mode == 'down':
                        ReM_lib.moveAttributes(node, attributes, down=True)
                self.populateByNode()
                ReM_gui.listWidget_selectItems(self.lv_attributes, attributes)

    def editAttribute(self):
        """ default state change """
        if self.selected_nodes and self.selected_attributes:
            values = self.getEditValues()
            attr_type = mc.getAttr('{0}.{1}'.format(self.selected_nodes[0], self.selected_attributes[0]), type=True)
            if attr_type == 'double' or attr_type == 'long':
                for node in self.selected_nodes:
                    mc.addAttr('{0}.{1}'.format(node, self.selected_attributes[0]), e=True, dv=values['default'])
                    if values['hasMin']:
                        mc.addAttr('{0}.{1}'.format(node, self.selected_attributes[0]), e=True, hnv=True,
                                   min=values['min'])
                    else:
                        mc.addAttr('{0}.{1}'.format(node, self.selected_attributes[0]), e=True, hnv=False)
                    if values['hasMax']:
                        mc.addAttr('{0}.{1}'.format(node, self.selected_attributes[0]), e=True, hxv=True,
                                   max=values['max'])
                    else:
                        mc.addAttr('{0}.{1}'.format(node, self.selected_attributes[0]), e=True, hxv=False)
            elif attr_type == 'bool':
                for node in self.selected_nodes:
                    mc.setAttr('{0}.{1}'.format(node, self.selected_attributes[0]), values['bool'])
            elif attr_type == 'enum':
                # convert items to enums
                enums = ''
                for x, item in enumerate(values['items']):
                    if x == (len(values['items']) - 1):
                        enums += item
                    else:
                        enums += '{0}:'.format(item)
                for node in self.selected_nodes:
                    mc.addAttr('{0}.{1}'.format(node, self.selected_attributes[0]), e=True, en=enums)
            ReM_gui.setLineInfo(self.line_info_edit, 'Attribute edited ...')

    def attributeNameChanged(self, item):
        """ actions when preset rename """
        if self.selected_nodes:
            for s in self.selected_nodes:
                mc.renameAttr(s + '.' + self._item, item.text())
            mc.dgdirty(a=True)


class AttributeToolScriptEditor(form_class_scriptEditor, base_class_scriptEditor, object):

    def __init__(self, parent=None, **kwargs):
        #
        # run ui
        self.parent = parent or ReM_gui.getMayaWindow()
        super(AttributeToolScriptEditor, self).__init__(self.parent)
        self.setupUi(self)
        if isinstance(self.parent, QMainWindow):
            self.setWindowFlags(Qt.Window)
        #
        # init
        self.atType = ReM_core.getKwargs(kwargs, 'type', 't', 'float')
        self.atPreset = ReM_core.getKwargs(kwargs, 'preset', 'p', 'float')
        self.directory = os.environ['USERPROFILE'] + '/Documents/maya/scripts/attributeTool/'
        self.folder = os.path.join(self.directory, self.atType + '/')
        self.file = self.atPreset + '.py'
        self.path = os.path.join(self.folder, self.file)
        if not os.path.exists(self.folder):
            os.makedirs(self.folder)
        #
        # populate treeWidget
        self.populateTreeWidget(self.directory)
        ReM_gui.treeWidget_selectItem(self.tree_files, self.file)
        #
        # python editor
        self.executor = mc.cmdScrollFieldExecuter(st='python', sth=False)
        self.editor = ReM_gui.convertToQtObject(self.executor)
        self.scrollArea_scriptEditor.setWidget(self.editor)
        self.populateScriptEditor(self.file)
        #
        # connect
        self.btn_saveScript.clicked.connect(lambda: self.saveScript(self.path))
        self.tree_files.itemClicked.connect(self.changeFile)

    def populateTreeWidget(self, directory):
        """ populate treewidget with directory folder and files """
        folders = [f for f in os.listdir(directory) if os.path.isdir(os.path.join(directory, f))]
        folder_icon = icon_path + 'folder.png'
        file_icon = icon_path + 'python.png'
        for f in folders:
            item =  ReM_gui.treeWidget_addItems(self.tree_files, [(f, self.tree_files, folder_icon)])[0]
            pythons = os.listdir(os.path.join(directory, '{}/'.format(f)))
            for p in pythons:
                ReM_gui.treeWidget_addItems(self.tree_files, [(p, item, file_icon)])

    def populateScriptEditor(self, python):
        """ populate script editor if file exist """
        python_file = os.path.join(self.folder, python).replace('\\', '/')
        if os.path.isfile(python_file):
            f = open(python_file, 'r')
            data = f.read()
            f.close()
            self.editor.setPlainText(data)

    def changeFile(self, item):
        """ change file """
        if item.parent():
            self.folder = os.path.join(self.directory, item.parent().text(0) + '/')
            self.file = os.path.join(self.folder, item.text(0))
            self.btn_saveScript.setEnabled(True)
            self.populateScriptEditor(self.file)
        else:
            self.folder = os.path.join(self.directory, item.text(0) + '/')
            self.file = None
            self.btn_saveScript.setEnabled(False)
            self.editor.setPlainText('')

    def saveScript(self, script):
        """ save script """
        data = mc.cmdScrollFieldExecuter(self.executor, q=True, text=True)
        with open(script, 'w') as outfile:
            outfile.write(data)
        self.tree_files.clear()
        self.populateTreeWidget(self.directory)
        ReM_gui.treeWidget_selectItem(self.tree_files, script)
        ReM_gui.setLineInfo(self.line_info, script + ' saved')


class AttributeToolNodeOutliner(form_class_nodeOutliner, base_class_nodeOutliner, object):

    def __init__(self, win_parent, node, parent=None):
        #
        # run ui
        self.parent = parent or ReM_gui.getMayaWindow()
        super(AttributeToolNodeOutliner, self).__init__(self.parent)
        self.setupUi(self)
        if isinstance(self.parent, QMainWindow):
            self.setWindowFlags(Qt.Window)
        #
        # outliner
        self.outliner = mc.nodeOutliner(ms=True, so=True, sh=True, snk=True)
        self.qtObj = ReM_gui.convertToQtObject(self.outliner)
        self.scrollArea_nodeOutliner.setWidget(self.qtObj)
        #
        # init
        self.node = node
        self.win_parent = win_parent
        mc.nodeOutliner(self.outliner, e=True, a=self.node)
        #
        # actions
        self.btn_add.clicked.connect(self.add_outputs)

    def add_outputs(self):
        selected = mc.nodeOutliner(self.outliner, q=True, cs=True)
        for s in selected:
            ReM_gui.listWidget_addItems(self.win_parent.lv_multi, s)
        self.close()
