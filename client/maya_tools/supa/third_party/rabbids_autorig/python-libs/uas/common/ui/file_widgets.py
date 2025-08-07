# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

import os, subprocess
from functools import partial

from uas import zeus

from uas.common.utils import import_module

from uas.common.time_utils import date_to_str, date_time_to_str
from uas.common.ui.qt_abstraction import load_ui, Qt, QWidget, QDialog, QVBoxLayout, QHBoxLayout, QPlainTextEdit, QPushButton, QLabel,\
                                         QMenu, QCursor, QPixmap, QIcon, qt_signal, QSize, QMessageBox



class StepWidget(QLabel):

    def __init__(self, step, parent=None):
        QLabel.__init__(self, parent)

        if step:
            self.step = zeus.Step(step) if isinstance(step, basestring) else step
        else:
            self.step = None

        self.setFixedWidth(15)
        self.setAlignment(Qt.AlignCenter)

        if self.step:
            self.update(self.step)

    def update(self, step):
        if step is None: return
        self.step = zeus.Step(step) if isinstance(step, basestring) else step
        self.setStyleSheet('background-color:{}; border:none; color: #d2d2d2;'.format(self.step.color() if self.step and self.step.color() else "#1a1a1a"))
        self.setToolTip(self.step.name())


class FileItem_Widget(QWidget):

    # request_open_in_new_app = qt_signal(str, object)
    # request_open_file = qt_signal(str, object)
    # request_import_file = qt_signal(str, object)
    # request_import_in_ref_file = qt_signal(str, object)
    file_opened = qt_signal(str)
    lock_updated = qt_signal(bool)

    _icon_base_size = 80

    def __init__(self, core, step, file, project_config=None, parent=None):
        QWidget.__init__(self, parent=parent)

        self.core = core
        self.app_name = self.core.app_name if self.core else ""
        self.step = step
        self.file = file
        self.project_config = project_config
        self.info_widgets = []
        self.thum_size = FileItem_Widget._icon_base_size
        self.app_common_module = self.core.app_common_module if core else None

        # Main UI
        self.main_layout = QHBoxLayout()
        self.setLayout(self.main_layout)
        self.ui = load_ui(os.path.join(os.path.dirname(__file__),
                                       'file_item_widget.ui'))
        self.main_layout.addWidget(self.ui)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.ui.contentLayout.setContentsMargins(4, 5, 4, 5)

        self.setStyleSheet('QWidget{background-color:transparent;}')

        # Widgets UI
        self.stepLabel = StepWidget(self.step, parent=self)
        self.ui.contentLayout.insertWidget(0, self.stepLabel)
        self.ui.fileName.setStyleSheet('font-size:13px;')
        self.ui.localRevisionInfo.setStyleSheet('color: #a2a2a2')
        self.ui.lastRevisionInfo.setStyleSheet('color: #a2a2a2')

        # self.thumbnail_widget = FileThumbnailWidget(self.file, size=60, parent=self)
        # self.ui.contentLayout.insertWidget(1, self.thumbnail_widget)
        # self.thumbnail_widget.hide() # temp until files have thumbnails

        # Context menu
        self.contextMenu = QMenu(self)
        self.buildContextMenu()

        # Connect events
        self.lock_updated.connect(self.update_lock_icon)

        # Init
        self.update_data()

    def buildContextMenu(self):
        open_action = self.contextMenu.addAction(QIcon(os.getenv('UAS_ICONS_PATH')+'/softs/{}.png'.format(self.app_name)), 'Open')
        # import_action = self.contextMenu.addAction(QIcon(os.getenv('UAS_ICONS_PATH')+'/softs/{}.png'.format(self.app_name)), 'Import')
        if self.core and self.core.app_name != 'standalone':
            import_in_ref_action = self.contextMenu.addAction(QIcon(os.getenv('UAS_ICONS_PATH')+'/softs/{}.png'.format(self.app_name)), 'Reference')
            import_in_ref_action.triggered.connect(self.import_file_in_ref)
        self.contextMenu.addSeparator()
        lock_action = self.contextMenu.addAction(QIcon(os.getenv('UAS_ICONS_PATH')+'/actions/lock.png'), 'Lock File')
        unlock_action = self.contextMenu.addAction(QIcon(os.getenv('UAS_ICONS_PATH')+'/actions/unlock.png'), 'Unlock File')
        self.contextMenu.addSeparator()
        open_in_new_app_action = self.contextMenu.addAction(QIcon(os.getenv('UAS_ICONS_PATH')+'/softs/{}.png'.format(self.app_name)), 'New {}'.format(self.app_name))
        open_in_new_app_action.triggered.connect(self.open_file_in_new_app)
        self.contextMenu.addSeparator()
        open_in_folder_action = self.contextMenu.addAction(QIcon(os.getenv('UAS_ICONS_PATH')+'/file_icon_provider/folder.png'), 'Open in folder')
        open_action.triggered.connect(self.open_file)
        # import_action.triggered.connect(self.import_file, self.file.absolutePath()))
        lock_action.triggered.connect(partial(self.update_lock, True))
        unlock_action.triggered.connect(partial(self.update_lock, False))
        open_in_folder_action.triggered.connect(self.open_in_folder)

    def update_data(self):
        if self.file:
            self.ui.fileName.setText(self.file.basename())
            # self.thumb = rev_remote._mediaRevision.thumbnail
            # if not self.thumb:
            #     self.thumb = os.path.join(os.getenv('UAS_ICONS_PATH'), 'UI/icons/no_image.png')
            # else:
            #     self.thumb = eapi.server().url() + '/mediarevisions/{}/stream'.format(self.thumb)
                # if not self.thumb.local.exists():
                #     eapi.file.pull(self.thumb)
            # self.ui.thumbnail.setPixmap(QPixmap(self.thumb).scaled(self.thum_size, self.thum_size, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            self.ui.localRevisionInfo.setText('Revision {}/{}'.format(self.file.local_revision_number() or '-', self.file.number() or '-'))
            self.ui.lastRevisionInfo.setText('Last updated by {} on {}'.format(self.file.author(), date_to_str(self.file.date())))
            self.info_widgets.extend([self.ui.localRevisionInfo, self.ui.lastRevisionInfo])
            self.update_lock_icon(self.file.is_locked())
            if self.file.is_late():
                self.ui.fileName.setStyleSheet('color:#a55938;')
                self.ui.localRevisionInfo.setStyleSheet('color:#a55938;')
            elif self.file.is_modified():
                self.ui.fileName.setStyleSheet('color:#7ac95b;')
                self.ui.localRevisionInfo.setStyleSheet('color:#7ac95b;')
                self.ui.localRevisionInfo.setText('Revision {}*/{}'.format(self.file.local_revision_number() or '-', self.file.number() or '-'))
            elif not self.file.exists_on_local():
                self.ui.fileName.setStyleSheet('color:#a2a2a2;')
                self.ui.localRevisionInfo.setStyleSheet('color:#a2a2a2;')
            else:
                self.ui.fileName.setStyleSheet('color:#e0e0e0;')
                self.ui.localRevisionInfo.setStyleSheet('color:#a2a2a2;')
        else:
            self.ui.fileName.setText('No file')
            self.ui.localRevisionInfo.setText('Revision -/-')
            self.ui.lastRevisionInfo.setText('-')

    def update_file(self, file):
        self.file = file
        self.update_data()

    def set_simple_view_mode(self):
        for w in self.info_widgets:
            w.hide()

    def set_detailed_view_mode(self):
        for w in self.info_widgets:
            w.show()

    def update_lock(self, lock):
        if lock:
            self.file.lock()
        else:
            if self.file.is_locked_by_someone_else():
                result = QMessageBox.warning(None, 'Unlock file', 'File is locked by {}.\nForce unlock?'.format(self.file.lock_owner()), QMessageBox.Yes|QMessageBox.No)
                if result == QMessageBox.No:
                    return
            self.file.unlock(force=True)
        self.lock_updated.emit(lock)

    def update_lock_icon(self, locked):
        if locked:
            if self.file.is_locked_by_someone_else():
                icon_path = os.getenv('UAS_ICONS_PATH')+'/file_status/locked_by_someone_else.png'
            else:
                icon_path = os.getenv('UAS_ICONS_PATH')+'/file_status/locked_by_user.png'
            self.ui.lockIcon.setPixmap(QPixmap(icon_path).scaled(15, 15, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            self.ui.lockIcon.setToolTip('Locked by {}'.format(self.file.lock_owner()))
            self.ui.lockIcon.show()
        else:
            self.ui.lockIcon.hide()

    def open_file(self):
        if not self.app_common_module: return
        if not self.file.exists_on_local():
            self.file.pull()
        file_path = self.file.absolute_path()
        self.app_common_module.open_scene(file_path)
        self.update_data()
        self.file_opened.emit(self.file.absolute_path())

    def import_file(self):
        if not self.file.exists_on_local():
            self.file.pull()
            self.update_data()
        # self.app_common_module.import_scene(path)

    def import_file_in_ref(self):
        if not self.app_common_module: return
        if not self.file.exists_on_local():
            self.file.pull()
            self.update_data()
        reference_file(self.file.absolute_path())

    def open_file_in_new_app(self):
        if not self.app_common_module: return
        if not self.file.exists_on_local():
            self.file.pull()
            self.update_data()
        self.app_common_module.open_maya(self.file.absolute_path())

    def open_in_folder(self):
        folder = os.path.dirname(self.file.absolute_path())
        subprocess.call('start {}'.format(folder), shell=True)

    def mousePressEvent(self, event):
        if event.button() == Qt.RightButton:
            self.contextMenu.popup(QCursor.pos())
        else:
            self.update_data()
            super(FileItem_Widget, self).mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.modifiers() == Qt.ControlModifier:
            self.import_file_in_ref()
        else:
            self.open_file()

    def resize(self, size):
        if isinstance(size, QSize):
            size = size.height()
        # thumb = QPixmap(self.thumb).scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        # self.thum_size = size
        # self.ui.thumbnail.setPixmap(thumb)
        super(FileItem_Widget, self).resize(size, size)


class CommentWidget(QDialog):

    def __init__(self, parent=None):
        super(CommentWidget, self).__init__(parent)
        self.setWindowTitle('Insert comment')

        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)

        self.comment_widget = QPlainTextEdit()
        self.main_layout.addWidget(self.comment_widget)

        # self.cancel_button = QPushButton('Cancel')
        # self.cancel_button.clicked.connect(self.on_cancel)

    def text(self):
        return self.comment_widget.toPlainText()

    def keyPressEvent(self, event):
        if event.modifiers() == Qt.ControlModifier and event.key() == Qt.Key_Return:
            self.close()
        event.accept()

    # def on_cancel(self):
    #     self.comment_widget.setPlainText('')
    #     self.close()


class RevisionChecker(QDialog):
    def __init__(self, file, parent=None):
        super(RevisionChecker, self).__init__(parent)

        self.file = file
        self.pull = False

        # Main UI
        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)
        self.ui = load_ui(os.path.join(os.path.dirname(__file__),
                                       'revision_checker.ui'))
        self.main_layout.addWidget(self.ui)
        self.setWindowTitle('Revision Checker')

        # Widgets UI
        self.ui.icon.setPixmap(QPixmap(os.getenv('UAS_ICONS_PATH') + '/logger/warning.png').scaled(25, 25, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        self.ui.icon.setFixedWidth(30)
        self.ui.local_revision_label.setText('(rev {}/{})'.format(self.file.local_revision_number(), self.file.latest_revision_number()))
        self.ui.last_revision_label.setText('Last version pushed by {latest_author} on {latest_date}'.format(
            latest_author=self.file.author(),
            latest_date=date_time_to_str(self.file.date())
            )
        )
        self.ui.comment_label.setText('"{}"'.format(self.file.comment()))

        # Connect events
        self.ui.yes_button.clicked.connect(partial(self.set_pull, True))
        self.ui.no_button.clicked.connect(partial(self.set_pull, False))

    def set_pull(self, pull):
        self.pull = pull
        self.close()
