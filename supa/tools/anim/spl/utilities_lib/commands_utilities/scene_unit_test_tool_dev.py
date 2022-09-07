import os
import types

from qtpy import QtWidgets, QtGui, QtCore
import datetime


class SceneUnitTest(object):
    class STATUSES:
        PENDING = ('.', '#888888')
        IN_PROGRESS = ('O', '#0088FF')
        PASSED = ('V', '#88FF88')
        FAILED = ('X', '#FF8888')
        CANCELLED = ('-', '#448844')

    def __init__(self, group_name, name):
        super(SceneUnitTest, self).__init__()
        self._test_manager = None
        self._child_tests = []
        self._parent_test = None
        self._group_name = group_name
        self._name = name
        self._status = self.STATUSES.PENDING
        self._checks_states = {}
        self._why_failed = '???'

    def has_child_tests(self):
        return self._child_tests and True or False

    def set_test_manager(self, tm, parent_test=None):
        self._test_manager = tm
        if parent_test is not None:
            self._parent_test = parent_test
            parent_test._child_tests.append(self)

    def configure(self, **attrs):
        for k, v in list(attrs.items()):
            setattr(self, k, v)

    def on_changed(self):
        if self._test_manager is not None:
            self._test_manager.on_test_changed(self)
        else:
            print('WARNING: Changed Test w/o a manager !!!')

    def test_group_name(self):
        return self._group_name

    def test_name(self):
        return self._name

    def test_doc(self):
        return self.__class__.__doc__ or '!!! NO TEST DOCUMENTATION !!!'

    def status(self):
        return self._status

    def set_pending(self):
        self._status = self.STATUSES.PENDING
        self.on_changed()

    def is_pending(self):
        return self._status == self.STATUSES.PENDING

    def set_in_progress(self):
        self._status = self.STATUSES.IN_PROGRESS
        self.on_changed()

    def is_in_progress(self):
        return self._status == self.STATUSES.IN_PROGRESS

    def set_passed(self):
        self._status = self.STATUSES.PASSED
        # for test in self._child_tests:
        #     if test.is_cancelled():
        #         test.set_pending()
        self.on_changed()

    def is_passed(self):
        return self._status == self.STATUSES.PASSED

    def set_failed_from_checks(self):
        fails = []
        for label, fail_text in self.get_checks():
            if not self._checks_states.get(label, False):
                fails.append(fail_text)
        if fails:
            self.set_failed(', '.join(fails))
        else:
            self.set_passed()

    def set_failed(self, why='failed...'):
        self._status = self.STATUSES.FAILED
        self._why_failed = why
        self.on_changed()

    def is_failed(self):
        return self._status == self.STATUSES.FAILED

    def set_cancelled(self):
        self._status = self.STATUSES.CANCELLED
        # for test in self._child_tests:
        #     if test.is_pending():
        #         test.set_cancelled()
        self.on_changed()

    def is_cancelled(self):
        return self._status == self.STATUSES.CANCELLED

    def is_finished(self):
        return self._status in (self.STATUSES.PASSED, self.STATUSES.FAILED, self.STATUSES.CANCELLED)

    def get_input(self, title, label, default=''):
        if self._test_manager is None:
            raise ValueError('Cannot get input w/o test manager')
        return self._test_manager.get_input(title, label, default)

    def get_checks(self):
        '''
        Must return a list of (label, fail reson)
        '''
        return []

    def set_check(self, label, checked):
        self._checks_states[label] = checked and True or False

    def get_check_states(self):
        return self._checks_states

    def get_buttons(self):
        '''
        Must return a list of (label, callable)
        '''
        return []

    def start(self):
        self.set_in_progress()
        self.run_test()

    def run_test(self):
        '''
        This is where you code programmatic tests.
        You must call self.set_passed() or self.set_failed(why)
        in order to finish the test.
        '''
        pass

    def create_next_tests(self):
        '''
        This is where your test generates next tests.
        You must return a list of test instances
        '''
        return []

    def get_report(self):
        if self.is_cancelled():
            return []

        if self.is_passed():
            return [
                '<b>%s:</b> '
                '<font color="%s">[Ok]</font>' % (self.test_name(), self._status[1])
            ]
        elif self._status == self.STATUSES.FAILED:
            return [
                '<b>%s:</b> '
                '<font color="%s">[FAILED]</font> (%s)' % (self.test_name(), self._status[1], self._why_failed)
            ]
        else:
            return [
                '<b>%s:</b> '
                '<font color="%s">Not tested (%s)</font>' % (self.test_name(), self._status[1], self._status[0])
            ]


class RootSceneUnitTest(SceneUnitTest):
    SORT_INDEX = 100

    @classmethod
    def create_for_current_scene(cls):
        return []


class TestWidget(QtWidgets.QWidget):
    def __init__(self, test, parent):
        super(TestWidget, self).__init__(parent)
        self.test = test

        self.label = QtWidgets.QLabel(self)
        self.label.setFixedWidth(200)

        self._checks = []  # list of ((label, fail_text, QComboBox), ...)
        self.checks_layout = QtWidgets.QVBoxLayout()
        self.checks_layout.setSpacing(0)

        self.tools_layout = QtWidgets.QVBoxLayout()
        self.tools_layout.setSpacing(0)

        lo = QtWidgets.QHBoxLayout()
        lo.addWidget(self.label, QtCore.Qt.AlignTop)
        lo.addLayout(self.checks_layout, 100)
        lo.addLayout(self.tools_layout, 100)
        self.setLayout(lo)

        self.refresh()

    def refresh(self):
        status, color = self.test.status()
        self.label.setText(
            '<font color="%s">[%s] %s</font>' % (
                color,
                status,
                self.test.test_name()
            )
        )
        self.label.setToolTip('<pre>' + self.test.test_doc() + '</pre><br><br>' + '\n'.join(self.test.get_report()))

        self.update_checks()
        self.update_tools()

    def _clear_layout(self, layout):
        while layout.count():
            child = layout.takeAt(0)
            w = child.widget()
            if w:
                child.widget().deleteLater()

    def _on_check(self, state, label):
        b = state == QtCore.Qt.Checked
        self.test.set_check(label, b)

    def update_checks(self):
        self._clear_layout(self.checks_layout)
        checks = self.test.get_checks()
        if not checks:
            return
        checks_state = self.test.get_check_states()
        for label, fail_text in checks:
            cb = QtWidgets.QCheckBox(label, self)
            cb.setChecked(checks_state.get(label, False))
            cb.stateChanged.connect(lambda state, label=label: self._on_check(state, label))
            if self.test.is_pending():
                cb.setEnabled(False)
            self.checks_layout.addWidget(cb)

        self.checks_layout.addStretch(10)

    def update_tools(self):
        self._clear_layout(self.tools_layout)

        for name, callable in self.test.get_buttons():
            b = QtWidgets.QPushButton(name, self)
            b.clicked.connect(callable)
            if self.test.is_pending():
                b.setEnabled(False)
            self.tools_layout.addWidget(b)

        self.tools_layout.addStretch(10)


class SceneUnitTestTool(QtWidgets):
    def build(self):
        self.toolbar.addAction('Load Tests', self._on_load_tests_action)
        self.setLayout(QtWidgets.QVBoxLayout())
        self.clear()

    def clear(self):
        layout = self.layout()
        while layout.count():
            child = layout.takeAt(0)
            w = child.widget()
            if w:
                child.widget().deleteLater()
        self._tests = []  # list of (test, test_widget)

    def _on_load_tests_action(self):
        self.clear()
        path = os.path.join(os.path.dirname(__file__), 'scene_unit_tests')
        print('Listing Scene Unit Tests files in:', path)
        files = os.listdir(path)
        test_classes = []
        for file in files:
            print('--- Loading Scene Unit Test file:', file)
            namespace = {}
            exec(compile(open(os.path.join(path, file)).read(), os.path.join(path, file), 'exec'), namespace, namespace)
            for n, o in list(namespace.items()):
                if o is not RootSceneUnitTest and isinstance(o, type) and issubclass(o,
                                                                                                        RootSceneUnitTest):
                    test_classes.append(o)

        test_classes = [i[1] for i in sorted([(T.SORT_INDEX, T) for T in test_classes])]
        tests = []
        for test_class in test_classes:
            print('--- Creating %s tests' % (test_class,))
            those_tests = test_class.create_for_current_scene() or []
            [t.set_test_manager(self) for t in those_tests]
            tests.extend(those_tests)

        self._add_tests(tests)

        if self._tests:
            self._tests[0][0].start()

    def _add_tests(self, tests):
        last_group = None
        for test in tests:
            group = test.test_group_name()
            if group != last_group:
                print('>>> Adding Tests in group %r' % (group,))
                self.layout().addWidget(QtWidgets.QLabel('<h2>%s</h2>' % (group,), self))
                last_group = group
            tw = TestWidget(test, self)
            self._tests.append((test, tw))
            self.layout().addWidget(tw)

        self.layout().addStretch(10)

    def _create_next_tests(self):
        new_tests = []
        for test, tw in self._tests:
            if test.has_child_tests():
                continue
            tests = test.create_next_tests()
            for t in tests:
                t.set_test_manager(self, parent_test=test)
            new_tests.extend(tests)

        self._add_tests(new_tests)
        return new_tests

    def on_test_changed(self, changed_test):
        start_test = False
        for test, tw in self._tests:
            if start_test:
                if test.is_finished():
                    continue
                self.ensure_visible(tw)
                try:
                    test.start()
                except Exception as err:
                    import traceback
                    print('----------- ERROR in test.start() -------')
                    traceback.print_exc()
                    print('----------- Setting failed---------------')
                    test.set_failed('GOT TEST ERROR: %s' % (err,))
                return
            if test is changed_test:
                tw.refresh()
                if test.is_finished():
                    start_test = True
                else:
                    return

        if start_test:
            # was about to start next test, but did not find one: we are finished with all existing test.
            # now is time to generate more test:
            tests = self._create_next_tests()
            if not tests:
                self.show_report()
            else:
                tests[0].start()

    def get_input(self, title, label, default=''):
        text, ok = QtGui.QInputDialog.getText(
            self, title, label, text=default
        )
        return text, ok

    def _get_scene_name(self):
        import maya.cmds
        return str(os.path.basename(maya.cmds.file(q=True, sn=True)))

    def show_report(self):
        scene_name   = self._get_scene_name()
        scene_report = scene_name.split('=')[-1]
        report = ['<H1>Test Report for %r</H1>' % (scene_report)]
        last_group = None
        for test, tw in self._tests:
            group = test.test_group_name()
            if group != last_group:
                report.append('<hr><h2>%s</h2>' % (group,))
                last_group = group
            report.extend(test.get_report() + ['<br>'])

        d = show_reportDial(report, scene_report)
        d.exec_()


class show_reportDial(QtWidgets.QDialog):
    def __init__(self, report, scene_report):
        self.report = report
        parts_scene = scene_report.split('_')
        self.asset  = '_'.join(parts_scene[:-1])

        super(show_reportDial, self).__init__(parent=None)
        self.setWindowTitle('Rig Test')
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)

        self.layout_main = QtWidgets.QVBoxLayout()
        self.setLayout(self.layout_main)

        self.txt = QtWidgets.QTextEdit()
        self.txt.setHtml('\n'.join(self.report))
        self.btn = QtWidgets.QPushButton('SAVE REPORT')

        self.layout().addWidget(self.txt)
        self.layout().addWidget(self.btn)

        self.btn.clicked.connect(self.save_report)

    def get_time(self):
        now = datetime.datetime.now()
        return now

    def get_fileAssetPath(self, date, time):
        file_actual = os.path.dirname(__file__)
        folder = file_actual.replace('td_tools', 'SETUP\\PREF_files\\_rig_tests')

        asset_folder = folder + '\\' + self.asset
        if not os.path.exists(asset_folder):
            os.makedirs(asset_folder)

        fileName = '_'.join([self.asset, 'test', date, time])
        filepath = asset_folder + '\\' + fileName + '.html'
        return filepath

    def save_file(self, data, filepath):
        html_file = open(filepath, "w")
        html_file.write(data)
        html_file.close()

    def save_report(self):
        time = self.get_time()
        new_report = self.report
        new_report.append('\n<H1>Report finished<H1>')
        new_report.append('<h4> Date  %i/%02i/%02i <h4>' % (time.year, time.month, time.day))
        new_report.append('<h4> Time  %02i:%02i <h4>' % (time.hour, time.minute))

        self.txt.setHtml('\n'.join(new_report))
        data = self.txt.toHtml()
        path = self.get_fileAssetPath('%i-%02i-%02i'% (time.year, time.month, time.day), '%02ih%02i' % (time.hour, time.minute))
        self.save_file(data, path)

        print('\nREPORT\n\n')
        print(data)
        print('\nSaving to ', path)
        print('\n\n>> Report - DONE')
        self.close()