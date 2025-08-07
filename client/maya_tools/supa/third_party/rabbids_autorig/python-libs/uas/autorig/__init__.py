# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

import maya.cmds as mc
import os, json, pprint

from uas.common.ui import UAS_Widget
from uas.common.ui.qt_abstraction import load_ui, QListWidgetItem, QIcon, QComboBox, QLineEdit, QSpinBox, QCheckBox
from uas.common.ui.qt_abstraction import Qt, QSize
# from uas.common.utils import json_to_dict
from series.llc.maya.setup.autorig.core import build, naming, namespace
from series.llc.maya.setup.autorig.modules import modulesFonctions


metadata = {
    'name': 'USMAB',
    'icon': os.path.join(os.path.dirname(__file__),
                         'resources/icons/usmab.png')
}


class USMAB_UI(UAS_Widget):

    _python_module_role = Qt.UserRole
    _data_role = Qt.UserRole + 1

    def __init__(self, project, app='maya', parent=None):
        UAS_Widget.__init__(self, 'USMAB', parent)

        self.project = project
        self.app = app
        self.dir_path = os.path.dirname(__file__)
        self.current_options_widgets_map = {}

        self.guide_data = {}

        # Main UI
        self.ui = load_ui(os.path.join(self.dir_path, 'resources/autorig.ui'))
        self.main_layout.addWidget(self.ui)
        self.setWindowTitle('Ubisoft Setup Multy Asset Builder')
        self.setWindowIcon(QIcon(self.dir_path + '/resources/icons/usmab.png'))
        self.main_layout.setContentsMargins(0, 0, 0, 0)

        # Widgets UI
        self.ui.modules_list.setMaximumWidth(200)
        self.ui.modules_list.setIconSize(QSize(40, 40))
        self.ui.modules_list.setSpacing(1)

        self.modules_path = self.build_module_path()
        self.current_template = None
        self.template_modules_path = None

        # Connect events
        self.ui.template_CB.currentIndexChanged.connect(self.on_template_changed)
        self.ui.modules_list.currentItemChanged.connect(self.on_module_clicked)
        self.ui.generate_button.clicked.connect(self.generate_guide)

        self.ui.update_button.clicked.connect(self.update_guide)
        self.ui.symmetrise_button.clicked.connect(self.symmetrise_guide)
        self.ui.reparent_button.clicked.connect(self.reparent_guide)
        self.ui.remove_button.clicked.connect(self.remove_guide)

        self.ui.generateRIG_button.clicked.connect(self.generate_rig)

        self.display_templates()
        self.ui.template_CB.setCurrentIndex(0)
        # self.ui.modules_list.setCurrentRow(0)

    def build_module_path(self):
        return os.path.join(os.getenv('UAS_SCRIPTS_ROOT'), 'series/{}/maya/setup/autorig/modules'.format(self.project))



    def display_templates(self):
        print self.modules_path
        for template in os.listdir(self.modules_path):
            if os.path.isdir(os.path.join(self.modules_path, template)):
                self.ui.template_CB.addItem(template)

    def display_modules(self):
        for root, dirs, files in sorted(os.walk(self.template_modules_path)):
            for f in files:
                if not f.endswith('.json'): continue
                full_path = os.path.join(root, f)
                with open(full_path) as json_file:
                    data = json.load(json_file)
                item = QListWidgetItem()
                item.setText(data['name'])
                item.setIcon(QIcon(os.path.join(self.template_modules_path, data['name'].lower(), data['icon'])))
                item.setData(self._data_role, data)
                item.setData(self._python_module_role, data['name'].lower())
                self.ui.modules_list.addItem(item)

    def reload_all(self):
        self.ui.modules_list.clear()
        self.clear_options()
        self.display_modules()

    def on_template_changed(self, index):
        self.current_template = self.ui.template_CB.currentText()
        self.template_modules_path = os.path.join(self.modules_path, self.current_template)
        self.reload_all()

    def on_module_clicked(self, item):
        if not item:
            self.ui.current_module_label.setText('')
            self.clear_options()
        else:
            self.display_options(item.data(self._data_role))
            self.ui.current_module_label.setText(item.text())

    def build_widget(self, option):
        widget_type = option['type']
        widget_values = option['values'] if 'values' in option else None
        default_value = option['default_value'] if 'default_value' in option else None
        if widget_type == 'enum':
            widget = QComboBox()
            if widget_values:
                widget.addItems(widget_values)
                if default_value:
                    index = widget.findText(default_value, Qt.MatchExactly)
                    if index:
                        widget.setCurrentIndex(index)
        elif widget_type == 'int':
            widget = QSpinBox()
            if default_value:
                widget.setValue(default_value)
        elif widget_type == 'str':
            widget = QLineEdit()
            if default_value:
                widget.setText(default_value)
        elif widget_type == 'bool':
            widget = QCheckBox()
            if default_value:
                widget.setChecked(default_value)

        else:
            widget = None
        return widget

    def get_widget_value(self, widget):
        if isinstance(widget, QLineEdit):
            value = widget.text()
        elif isinstance(widget, QSpinBox):
            value = widget.value()
        elif isinstance(widget, QComboBox):
            value = widget.currentText()
        elif isinstance(widget, QCheckBox):
            value = widget.isChecked()
        else:
            print 'Widget type not supported. Cannot find value'
            value = None
        return value

    def clear_options(self):
        self.ui.current_module_label.setText('')
        while self.ui.options_layout.count():
            child = self.ui.options_layout.takeAt(0)
            child.widget().deleteLater()

    def display_options(self, data):
        self.clear_options()
        self.current_options_widgets_map = {}
        for option in data['options']:
            label = option['label']
            name = option['name']
            widget = self.build_widget(option)
            if not widget:
                print 'Widget not supported'
                continue
            self.ui.options_layout.addRow(label, widget)
            self.current_options_widgets_map[name] = widget

    def generate_guide(self):
        if not self.ui.modules_list.selectedItems(): return
        options = {}
        for option_name, option_widget in self.current_options_widgets_map.iteritems():
            option_value = self.get_widget_value(option_widget)
            options[option_name] = option_value
        module_name = self.ui.modules_list.currentItem().data(self._python_module_role)
        module = __import__('series.{project}.maya.setup.autorig.modules.{template}.{module}.{module}_guide'.format(project=self.project, template=self.current_template, module=module_name), globals(), locals(), [''])
        reload(module)
        #c = module.Guide(**options)
        #c.run()
        guide_class_attr = getattr(module, '{}Guide'.format(module_name.capitalize()))

        guide_class = guide_class_attr()

        self.guide_data = guide_class.generate(self.guide_data, options, **options)
        mc.select(clear=True)
        #guide_class.generate(**options)
        print '------------------ DATA -------------------'
        pprint.pprint(self.guide_data)
        print '-------------------------------------------'
        print

    def update_guide(self):
        print 'update module'

    def symmetrise_guide(self):
        lNodes = mc.ls(sl=True)
        modulesFonctions.symetrize(lNodes)
        #modulesFonctions.mirorLinkModule(lNodes)
        #WIP
        #nspaceSym = modulesFonctions.symModule(mc.ls(sl=True))
        #print nspaceSym, 'smab'
        #module_name = namespace.getModuleFromeNspace(nspaceSym)
        #print module_name, 'bams'


        #dic = json_to_dict('{root}/{project}/autorig/modules/{template}/{module}/{module}.json'.format(root=os.getenv('UAS_SCRIPTS_ROOT'), project=self.project, template=self.current_template, module=module_name))
        #print dic
        """
        options = {}
        for option_name, option_widget in self.current_options_widgets_map.iteritems():
            option_value = self.get_widget_value(option_widget)
            options[option_name] = option_value
        module = __import__('series.{project}.autorig.modules.{template}.{module}.{module}_guide'.format(project=self.project, template=self.current_template, module=module_name), globals(), locals(), [''])
        reload(module)
        #c = module.Guide(**options)
        #c.run()
        guide_class_attr = getattr(module, '{}Guide'.format(module_name.capitalize()))

        guide_class = guide_class_attr()
        self.guide_data = guide_class.generate(self.guide_data, **options)
        mc.select(clear=True)
        #guide_class.generate(**options)
        print '------------------ DATA -------------------'
        pprint.pprint(self.guide_data)
        print '-------------------------------------------'
        print
        """

    def reparent_guide(self):
        modulesFonctions.reparentModule(mc.ls(sl=True))

    def remove_guide(self):
        lNodes = mc.ls(sl=True)
        for node in lNodes :
            if mc.objExists(node):
                modulesFonctions.removeModule(node)

    def generate_rig(self):
        build.buildRIG(self.project)
        namespace.setNspace(':')
        print 'SUCCES'







if __name__ == '__main__':
    import sys
    from uas.common.ui.qt_abstraction import QApplication
    os.environ['UAS_SCRIPTS_ROOT'] = r'D:\DEV\UMP_Production_Dev\python-libs'
    app = QApplication(sys.argv)
    w = USMAB_UI('llc', 'maya')
    w.show()
    sys.exit(app.exec_())
