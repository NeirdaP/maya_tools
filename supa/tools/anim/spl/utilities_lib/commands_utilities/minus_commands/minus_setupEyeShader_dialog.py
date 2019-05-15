import os, sys

def import_commands():
    this_path = os.path.dirname(__file__)
    path_UI   = this_path.replace('commands_utilities\\minus_commands', '')
    if not path_UI in sys.path:
        sys.path.append(path_UI)
import_commands()

import window_utilities.UI_premade.basic_forMayaDialog as basic_forMayaDialog
import window_utilities.UI_premade.error_popup_dialog  as error_popup_dialog
import window_utilities.UI_premade.confirm_dialog      as confirm_dialog
import window_utilities.button as button
import minus_setupEyeShader

reload (basic_forMayaDialog)
reload(button)
reload(minus_setupEyeShader)

from PySide import QtGui, QtCore


class minus_setupEyeShader_dialog(basic_forMayaDialog.basic_forMayaDialog):
    def declare_commands(self):
        self.setup = minus_setupEyeShader.minus_setupEyeShader()

    def build(self):
        self.declare_toolName('minus_setupEyeShader_dial')
        self._clean_before_openning()
        self.setObjectName(self.toolName)
        self.declare_commands()

        self.setWindowTitle('Minus  -  Setup Eye Shader')
        self.setMinimumSize(300, 150)
        self.layout_main.setContentsMargins(10, 15, 10, 10)
        self.layout_main.setSpacing(15)

        #### BUILDING ...
        # Labels
        self.labels = []
        self.lines = []
        # Info
        self.lbl_info1 = QtGui.QLabel()
        self.lbl_info2 = QtGui.QLabel()
        # Lines
        self.line_geo = QtGui.QLineEdit()
        self.line_head_anim = QtGui.QLineEdit()
        self.line_eye_anim = QtGui.QLineEdit()
        self.line_eye_aim_anim = QtGui.QLineEdit()
        self.btn_fill   = button.button().create_button('Fill from Selection')
        self.btn_create = button.button().create_button('Create SETUP')
        self.btn_createAll = button.button().create_button('Create ALL Eyes')

        self.layout_label('Geometry', self.line_geo)
        self.layout_label('Eye Controller', self.line_eye_anim)
        self.layout_label('Eye AIM Controller', self.line_eye_aim_anim)
        self.layout_label('Head Controller', self.line_head_anim)
        self.layout_main.addWidget(self.lbl_info1)
        self.layout_main.addWidget(self.btn_fill)
        self.layout_main.addWidget(self.btn_create)
        self.layout_main.addWidget(self.lbl_info2)
        self.layout_main.addWidget(self.btn_createAll)

        self.btn_fill.clicked.connect(self.fill_lines)
        self.btn_create.clicked.connect(self.create_setup)
        self.btn_createAll.clicked.connect(self.create_all_setup)
        self.fill_label_info1()
        self.fill_label_info2()

    def fill_label_info1(self):
        txt = 'Select all 4 objects in order to fill the names.'
        txt += '\nOr select only Geometry and Eye Controller, '
        txt += '\nit will find the other objects if they exist.'
        txt += '\nv'
        txt += '\nV'
        self.lbl_info1.setText(txt)
        self.lbl_info1.setAlignment(QtCore.Qt.AlignCenter)

    def fill_label_info2(self):
        txt = 'Create setup on all eyes:'
        txt += '\nWill search for L/R_eye_geo and for defined controllers.'
        txt += '\nIf nothing is found, script will do nothing'
        txt += '\nv'
        txt += '\nV'
        self.lbl_info2.setText(txt)
        self.lbl_info2.setAlignment(QtCore.Qt.AlignCenter)

    def layout_label(self, label, wid):
        self.labels.append(label)
        self.lines.append(wid)
        layout = QtGui.QHBoxLayout()
        lbl    = QtGui.QLabel(label)
        lbl.setFixedWidth(100)
        btn    = button.button().create_button('<<')
        btn.setFixedWidth(25)
        layout.addWidget(lbl)
        layout.addWidget(wid)
        layout.addWidget(btn)
        self.layout_main.addLayout(layout)

        btn.clicked.connect(lambda:self.fill_one_line(wid))

    def fill_one_line(self, wid):
        sel = self.setup.get_selection()
        if len(sel)>1:
            print 'More than one object selected. Entering first object only.'
        txt = ''
        if sel:
            txt = sel[0]
        wid.setText(txt)

    def fill_lines(self, replace=None):
        sel = self.setup.get_selection()
        if replace:
            sel = replace
        list_names = ['','','','']
        if not sel:
            self.setup.write_warning('Nothing is selected !')
            return
        elif len(sel) > len(self.lines):
            self.setup.write_warning('More than %i objects selected. You must select 1 to %i objects in that order : Geometry, Head_controller, Eye_controller and Eye_Aim_controller.' % (len(self.lines), len(self.lines)))
            return
        else:
            if len(sel) > 1:
                list_objects = self.setup.find_relatedObjects(sel[1])
                if list_objects:
                    sel= [sel[0]] + list_objects
            for i in range(len(sel)):
                list_names[i] = sel[i]

        for i in range(len(self.lines)):
            self.lines[i].setText(list_names[i])

    def create_setup(self):
        lbl_confirm = 'Create Setup_Eye_Shader with following objects ?'
        lbl_objects = ''
        for i in range(len(self.lines)):
            txt = self.lines[i].text()
            if not txt:
                print '>> Setup for Eye Shader...\n'
                print 'You must fill all the name fields'
                err_dial = error_popup_dialog.error_dialog(self, 'You must fill all the name fields')
                err_dial.show()
                print '\n>> Error processing data for Setup Eye Shader'
                return
            else:
                lbl_obj = '%s  :  %s' % (self.labels[i], txt)
                lbl_objects += '\n\n' + lbl_obj

        conf_dial = confirm_dialog.confirm_dialog(self, lbl_confirm+lbl_objects)
        res = conf_dial.exec_()
        if res == conf_dial.Accepted:
            print '>> Creating Setup for Eye Shader...\n'
            print 'Using following objects for setup:'
            print lbl_objects
            self.run_setup([self.line_geo.text(), self.line_eye_anim.text(), self.line_eye_aim_anim.text(), self.line_head_anim.text()])
            print '\n>>  Setup Eye Shader   --   DONE'
        conf_dial.deleteLater()

    def create_all_setup(self):
        l_geo = 'L_eye_geo'
        r_geo = 'R_eye_geo'

        list_objects = self.setup.find_relatedObjects('eye_lft_fk_ctrl')
        l_objects, r_objects = [], []
        if list_objects:
            l_objects = [l_geo] + list_objects
            list_objects = self.setup.find_relatedObjects('eye_rgt_fk_ctrl')
            r_objects = [r_geo] + list_objects
        else:
            list_objects = self.setup.find_relatedObjects('l_eye_offset_anim')
            if list_objects:
                l_objects = [l_geo] + list_objects
                list_objects = self.setup.find_relatedObjects('r_eye_offset_anim')
                r_objects = [r_geo] + list_objects

        if l_objects and r_objects:
            dial = confirm_dialog.confirm_dialog(self, 'Found needed controllers to setup eye shaders.\nDo you want to proceed ?')
            res = dial.exec_()
            if res == dial.Accepted:
                self.run_setup(l_objects)
                self.run_setup(r_objects)
        else:
            print 'Couldn\'t find needed controlers'


    def run_setup(self, list_objects):
        self.setup.declare_eyes_objects(geo_eye   = list_objects[0],
                                        anim_eye  = list_objects[1],
                                        anim_aim  = list_objects[2],
                                        anim_head = list_objects[3])
        self.setup.run()
        self.fill_lines(replace=['', '', '', ''])