# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

import os, subprocess
from functools import partial

from uas import zeus

from uas.common.ui.ui_utils import UrlReader
from uas.common.ui.qt_abstraction import load_ui, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSlider, QSize, QPixmap, QIcon, QMessageBox, QCursor, QMenu, QListWidgetItem
from uas.common.ui.qt_abstraction import Qt, qt_signal
from uas.common.ui.asset_widgets import TypeThumbnail

from uas.pipeline.scene_builder import SceneBuilder

from uas.pipeline.scene_data import SceneBuilderResult

import smks_core.tests.pipe.kabaret.burrow.kabaret_burrow_test

_status_thumbnail_cache = dict()


class TaskItem_Widget(QWidget):

    task_updated = qt_signal(object)
    file_created = qt_signal(str, object)
    file_updated = qt_signal(object)

    def __init__(self, task, core=None, size=35, parent=None):
        QWidget.__init__(self, parent=parent)

        self.task = task
        self.core = core
        self.size = size
        self.asset = self.task.asset() if self.task else None
        self.step = self.task.step() if self.task else None
        self.summary = self.task.name() if self.task else None
        self.status = self.task.status() if self.task else None
        self.priority = self.task.priority() if self.task else None
        self.open_enabled = False if self.status in ['waiting', 'cancelled'] else True
        self.app_common_module = self.core.app_common_module if self.core else None
        self.logger = self.core.logger if self.core else None

        # Main UI
        self.ui = load_ui(os.path.join(os.path.dirname(__file__),
                                       'task_item_widget.ui'))
        self.main_layout = QVBoxLayout()
        self.main_layout.addWidget(self.ui)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(self.main_layout)
        self.ui.content_layout.setContentsMargins(0, 0, 0, 0)
        self.setStyleSheet('QWidget{background-color:transparent;}')

        # Widgets UI
        self.status_thumbnail = StatusThumbnail(None, self.size)
        self.ui.content_layout.insertWidget(0, self.status_thumbnail)
        # self.ui.warning_label.setPixmap(QPixmap(os.path.join(os.getenv('UAS_ICONS_PATH'), 'status/warning.png')).scaled(15, 15, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        # self.type_thumbnail = TypeThumbnail(self.asset, size=15)
        # self.ui.content_layout.insertWidget(1, self.type_thumbnail)
        self.ui.gattaca_link_button.setIcon(QIcon(os.getenv('UAS_ICONS_PATH') + '/softs/gattaca.png'))
        if self.status not in ['waiting', 'open', 'created']:
            self.ui.start_task_button.setText('Resume')
        if self.core is None:
            self.ui.start_task_button.hide()

        # Context menu
        self.ui.start_task_button.setContextMenuPolicy(Qt.CustomContextMenu)
        self.context_menu = self.build_context_menu()
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.ui.start_task_button.customContextMenuRequested.connect(self.show_context_menu)

        # Connect widgets
        self.ui.gattaca_link_button.clicked.connect(self.open_gattaca_link)
        self.ui.start_task_button.clicked.connect(self.start_task)

        if self.task:
            self.ui.asset_label.setText(self.asset.name())
            self.ui.step_label.setText(self.step.upper() if self.step else "")
            self.ui.task_label.setText(self.summary)
            self.update_data()

    def build_context_menu(self):
        contextMenu = QMenu(self.ui.start_task_button)
        action = contextMenu.addAction('Update')
        action.triggered.connect(self.do_update)
        action = contextMenu.addAction('Restart')
        action.triggered.connect(partial(self.start_task, True))
        return contextMenu

    def show_context_menu(self):
        self.context_menu.popup(QCursor.pos())

    def update_data(self):
        self.task.refresh()
        self.status = self.task.status()
        self.status_thumbnail.update_data(self.status)
        self.open_enabled = False if self.status in ['waiting', 'cancelled'] else True
        # self.ui.warning_label.show() if self.priority is not None and emon_task.is_highest_priority(self.priority) else self.ui.warning_label.hide()

    def get_extra_message(self, extra_args=None):
        return ''

    def get_restart_message(self, extra_args=None):
        return 'Are you sure you want to regenerate the scene from scratch?'

    def open_gattaca_link(self):
        subprocess.Popen(['explorer', self.task.prodtracker_url()])

    def start_task(self, restart=False, extra_args={}):
        # Check if task can be started
        if restart:
            result = QMessageBox.warning(None, 'Restart Task', self.get_restart_message(extra_args=extra_args) + self.get_extra_message(extra_args=extra_args), QMessageBox.Yes|QMessageBox.No)
            if result == QMessageBox.No:
                return
        # -- Check task status
        if not self.open_enabled:
            result = QMessageBox.warning(None, 'Warning', 'Task cannot be started because its status is {}.\nChange status to open?'.format(self.status), QMessageBox.Yes|QMessageBox.No)
            if result == QMessageBox.No:
                return
        if self.status == 'done':
            result = QMessageBox.warning(None, 'Start task?', 'Task status is done. Do you want to reopen this task?', QMessageBox.Yes|QMessageBox.No)
            if result == QMessageBox.No:
                return
        # -- Check task assignee
        assignee = self.task.assignee()
        if assignee and assignee.username() != zeus.User().username():
            result = QMessageBox.warning(None, 'Start task', 'Task assignee is {}.\n\nSteal his/her task?'.format(assignee.username()), QMessageBox.Yes|QMessageBox.No)
            if result == QMessageBox.No:
                return

        if self.logger: self.logger.info('Starting task')
        # Change task status
        self.task.start()
        # Get file, lock and open it
        wip_file, dcc = self.task.get_associated_file(self.core.project_name, state='WIP')
        if not wip_file:
            if self.logger: self.logger.info('No wip file found')
            return
        asset = self.task.asset()
        step = self.task.step()
        wip_file = zeus.File(wip_file)
        sb_result = SceneBuilderResult()
        # Call SceneBuilder if scene does not exist or if restart
        if not wip_file.exists_on_server() or restart:
            sb = SceneBuilder(self.core.project_name, self.core.app_name, self.core.logger)
            try:
                sb_result = smks_core.tests.pipe.kabaret.burrow.kabaret_burrow_test.run(asset, step, 'WIP', task=self.task, extra_args=extra_args)
            except Exception as e:
                self.on_process_failed()
                return

            if not sb_result:
                QMessageBox.critical(None, 'Error', 'Process failed\nSee script editor for more information.')
                return
            if not sb_result.success:
                self.on_process_failed(sb_result)
                return
            self.file_created.emit(step, wip_file)

        else:
            if wip_file.is_locked_by_someone_else():
                result = QMessageBox.warning(None, 'Unlock file', 'File is locked by {}.\nForce unlock?'.format(wip_file.lockOwner()), QMessageBox.Yes | QMessageBox.No)
                if result == QMessageBox.No:
                    return
            # Pull file if not local
            if not wip_file.exists_on_local():
                wip_file.pull()
        # Lock file
        wip_file.lock()
        # Open file
        if sb_result.open_wip:
            self.app_common_module.open_scene(wip_file.absolute_path())
        self.task_updated.emit(self.task)
        self.file_updated.emit(wip_file)
        self.update_data()

    def do_update(self):
        asset = self.task.asset()
        step = self.task.step().name()
        sb = SceneBuilder(self.core.project_name, self.core.app_name, self.logger)
        sb_result = smks_core.tests.pipe.kabaret.burrow.kabaret_burrow_test.run(asset, step, 'UPDATE', task=self.task)
        if not sb_result or not sb_result.success:
            self.on_process_failed(sb_result)
            return
        self.update_data()

    def on_process_failed(self, result=None):
        QMessageBox.critical(None, 'Error', 'Scene generation failed! See logs for details')
        import traceback
        if self.logger: self.logger.error(traceback.format_exc())
        if result and result.error:
            if self.logger: self.logger.error(result.error)
        if self.logger: self.logger.show()

    def mousePressEvent(self, event):
        self.update_data()
        self.task_updated.emit(self.task)
        super(TaskItem_Widget, self).mousePressEvent(event)


class StatusThumbnail(QWidget):

    def __init__(self, status=None, size=35, show_text=False, parent=None):
        super(StatusThumbnail, self).__init__(parent)

        self.status = zeus.Status(status) if isinstance(status, basestring) else status
        self.size = size
        self.url_reader = UrlReader()
        self.url_reader.pixmap_ready.connect(self.update_thumbnail)

        # UI
        self.thumbnail = QLabel()
        self.text = QLabel()
        self.layout = QHBoxLayout()
        self.setLayout(self.layout)
        self.layout.setSpacing(0)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.addWidget(self.thumbnail)
        self.layout.addWidget(self.text)
        self.setFixedHeight(self.size)

        if show_text:
            self.thumbnail.setFixedSize(QSize(self.size, self.size))
            self.thumbnail.setContentsMargins(2, 2, 2, 20)
            self.text.setContentsMargins(2, 2, 2, 2)
            self.thumbnail.setAlignment(Qt.AlignVCenter)
            self.text.setAlignment(Qt.AlignVCenter)
        else:
            self.text.hide()

        if status:
            self.update_data(status)

    def update_data(self, status):
        global _status_thumbnail_cache
        self.status = zeus.Status(status) if isinstance(status, basestring) else status
        status_name = self.status.name()
        self.text.setText(status_name)
        self.thumbnail.setToolTip(status_name)
        self.setStyleSheet('background-color:{color};'.format(color=self.status.color()))
        if status_name not in _status_thumbnail_cache:
            # _status_thumbnail_cache[status_name] = self.status.icon_url()
            self.url_reader.read_url(self.status.icon_url())
        else:
            self.update_thumbnail(_status_thumbnail_cache[status_name])

    def update_thumbnail(self, pixmap):
        if pixmap.isNull():
            pixmap = QPixmap(None)
        else:
            pixmap = pixmap.scaled(self.size, self.size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.thumbnail.setPixmap(pixmap)
        if self.status.name() not in _status_thumbnail_cache:
            _status_thumbnail_cache[self.status.name()] = pixmap


class SubmissionWidget(QWidget):
    _image_size = 120

    def __init__(self, submission=None, image_size=None, parent=None):
        super(SubmissionWidget, self).__init__(parent)

        self.submission = submission
        self.image_size = image_size or self._image_size

        # Main UI
        self.ui = load_ui(os.path.join(os.path.dirname(__file__),
                                       'task_submission.ui'))
        self.main_layout = QVBoxLayout()
        self.main_layout.addWidget(self.ui)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(self.main_layout)

        # Widgets UI
        self.ui.preview.setFixedSize(self.image_size, self.image_size)

        # Url Reader
        self.url_reader = UrlReader()
        self.url_reader.pixmap_ready.connect(self.update_thumbnail)

        self.update_data()

    def update_data(self, submission=None):
        self.submission = submission or self.submission
        if self.submission:
            self.url_reader.read_url(self.submission.preview_url())
        else:
            self.update_thumbnail(QPixmap(os.getenv('UAS_ICONS_PATH')+'/no_image.png'))
        self.ui.take_number.setText('#{}'.format(self.submission.number()) if self.submission else '--')
        self.ui.sub_status.setText(self.submission.resolution() if self.submission else '--')
        self.ui.submitted_lbl.setText(self.submission.creationUser().fullName() if self.submission else '--')
        self.ui.comment.setText(self.submission.description() if self.submission else '--')

    def update_thumbnail(self, pixmap):
        if self.size and not pixmap.isNull():
            pixmap = pixmap.scaled(self.image_size, self.image_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.ui.preview.setPixmap(pixmap)


class StatusItem(QListWidgetItem):

    def __init__(self, title, status=None, parent=None):
        QListWidgetItem.__init__(self, parent)

        self.url_reader = UrlReader()
        self.url_reader.pixmap_ready.connect(self.set_status)

        self.setText(title)
        if status:
            self.update_status(status)

        self.setToolTip(status)

    def set_status(self, pix):
        self.setIcon(QIcon(pix))

    def update_status(self, status):
        self.url_reader.read_url(status.icon_url())
