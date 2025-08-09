from qtpy import QtGui, QtWidgets
import ast

from maya_tools.supa.lib.py_tools.spl import spl_windowUtilities
from maya_tools.supa.lib.py_tools.spl import spl_mayaUtilities

# from spl_window.spl_utilities_lib.spl_windowUtilities import \
# spl_windowUt as wut
# from spl_window.spl_utilities_lib.spl_mayaUtilities import \
# spl_mayaUt as mut


class SplAnimOptionsWidget(QtWidgets.QWidget):
    def __init__(self, main_widget):
        super(SplAnimOptionsWidget, self).__init__(parent=main_widget)
        self.main_widget = main_widget

        self.wut = spl_windowUtilities.SplWindowUt()
        self.mut = spl_mayaUtilities.SplMayaUt()
        self.size_wh = self.main_widget.main_dialog.size()
        self.layout_main = self.wut.create_QVBLayoutTop(
            self, self.size_wh.width(), 10)
        self.layout_main.setContentsMargins(10, 0, 10, 10)

        # ----
        sep = QtWidgets.QFrame()
        sep.setFrameShape(QtWidgets.QFrame.HLine)
        sep.setFrameShadow(QtWidgets.QFrame.Sunken)

        font = QtGui.QFont()
        font.setPointSize(14)

        self.isMergeAnim = 'Merge Anim'
        self.isReplaceAnim = 'Replace Anim'
        # -----

        self.chk_hierarchie = QtWidgets.QCheckBox('Hierarchie')
        self.chk_animOpt = QtWidgets.QCheckBox('Show Anim Options')

        # --------- Hideable layout
        self.wid_second = QtWidgets.QWidget()
        self.layout_second = self.wut.create_QVBLayoutTop(
            self.wid_second, self.size_wh.width() - 20, 10)
        self.max_height = 70
        self.wid_second.setMinimumHeight(self.max_height)

        layout_repl = QtWidgets.QVBoxLayout()
        self.line_search = QtWidgets.QLineEdit()
        self.line_search.setFixedHeight(28)
        self.line_search.setFont(font)
        # self.line_search.setText('Pas encore dispo sorry... <3')
        layout_repl.addWidget(QtWidgets.QLabel(
            'Search and Replace  ->  search1:replace1, search2:replace2 ...'))
        layout_repl.addWidget(self.line_search)

        layout_merge = QtWidgets.QHBoxLayout()
        self.btn_merge = self.wut.create_buttonColored(
            self.isReplaceAnim, [100, 190, 255], 'black')
        self.btn_merge.setFixedSize(150, 27)
        self.btn_merge.setFont(font)
        layout_merge.addWidget(self.btn_merge)

        layout_time = QtWidgets.QVBoxLayout()
        layout_timeOpt = QtWidgets.QHBoxLayout()
        self.rBtn_file = QtGui.QRadioButton('From File')
        self.rBtn_file.setChecked(True)
        self.rBtn_timeLine = QtGui.QRadioButton('Timeline')
        self.rBtn_custom = QtGui.QRadioButton('Start at')
        self.line_start = QtWidgets.QLineEdit()
        self.line_start.setFixedWidth(80)
        layout_timeOpt.addWidget(self.rBtn_file)
        layout_timeOpt.addWidget(self.rBtn_timeLine)
        layout_timeOpt.addWidget(self.rBtn_custom)
        layout_timeOpt.addWidget(self.line_start)
        layout_time.addLayout(layout_merge)
        layout_time.addWidget(QtWidgets.QLabel('Time options'))
        layout_time.addLayout(layout_timeOpt)

        self.layout_second.addLayout(layout_time)

        # widget to hide
        self.wid_toHide = QtWidgets.QWidget()
        layout_toHide = QtWidgets.QVBoxLayout()
        layout_toHide.setContentsMargins(0, 0, 0, 0)
        self.wid_toHide.setLayout(layout_toHide)
        layout_toHide.addWidget(sep)
        layout_toHide.addWidget(self.chk_animOpt)
        layout_toHide.addWidget(self.wid_second)
        # --------- Hideable layout DONE
        self.layout_main.addWidget(self.chk_hierarchie)
        self.layout_main.addLayout(layout_repl)
        self.layout_main.addWidget(self.wid_toHide)

        self.chk_animOpt.stateChanged.connect(self.show_animOptions)
        self.rBtn_file.toggled.connect(self.unable_timeCust)
        self.rBtn_timeLine.toggled.connect(self.unable_timeCust)
        self.rBtn_custom.toggled.connect(self.unable_timeCust)
        self.btn_merge.clicked.connect(self.set_btnMergeOption)

        self.show_animOptions()
        self.unable_timeCust()

    def set_mode(self, mode):
        print('mode in SplAnimOptionsWidget = %s' % mode)
        self.wid_toHide.setVisible(mode == 'Anim')

    def set_btnMergeOption(self):
        text = self.btn_merge.text()
        if text == self.isMergeAnim:
            self.btn_merge.setText(self.isReplaceAnim)
        else:
            self.btn_merge.setText(self.isMergeAnim)

    def show_animOptions(self):
        state = self.chk_animOpt.checkState()
        if state:
            self.wid_second.setVisible(True)
        else:
            self.wid_second.setVisible(False)

    def unable_timeCust(self):
        state = self.rBtn_custom.isChecked()
        if state:
            self.line_start.setEnabled(True)
        else:
            self.line_start.setDisabled(True)

    def load_asset(self):
        last_obj = self.mut.selection()[-1]
        last_ns = self.mut.get_objOrNS(last_obj, 0)
        ns = last_ns[:-1]
        self.line_ns.setText(ns)

    def get_hierarchieState(self):
        state_hier = self.chk_hierarchie.checkState()
        hierarchie = False
        if state_hier:
            hierarchie = True
        return hierarchie

    def get_timeOffset(self):
        if self.rBtn_file.isChecked():
            return 0.0
        elif self.rBtn_timeLine.isChecked():
            return self.mut.get_timelineStart()
        elif self.rBtn_custom.isChecked():
            return float(self.line_start.text())

    def get_mergeOption(self):
        text = self.btn_merge.text()
        if text == self.isMergeAnim:
            return False
        else:
            return True

    def get_dataSNR(self):
        text = self.line_search.text()
        text = text.replace(' ', '')
        snr_string = '{'
        data_SNR = {}
        parts = text.split(',')
        for i in range(len(parts)):
            p = parts[i].split(':')
            if not i == 0:
                snr_string = snr_string + ','
            try:
                snr_string = snr_string + '"' + p[0] + '":"' + p[1] + '"'
            except Exception as err:
                err_name = str(err)
                if 'IndexError: list index out of range' in err_name:
                    self.mut.printWarning(
                        'SEARCH:REPLACE  -> SEARCH or REPLACE is missing')
        snr_string = snr_string + '}'

        data_SNR = ast.literal_eval(snr_string)
        return data_SNR
