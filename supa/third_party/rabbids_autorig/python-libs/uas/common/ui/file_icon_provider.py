# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

import os, sys

from uas.common.ui.qt_abstraction import QFileIconProvider, QIcon


class UAS_FileIconProvider(QFileIconProvider):
    icon_folder = os.getenv('UAS_ICONS_PATH')
    file_icon = 'file_icon_provider/file'
    folder_icon = 'file_icon_provider/folder'
    maya_icon = 'softs/maya'
    usd_icon = 'softs/usd'

    def __init__(self):
        QFileIconProvider.__init__(self)

    def get_icon(self, type):
        return QIcon(UAS_FileIconProvider.icon_folder + '/{}.png'.format(type))

    def icon(self, type):
        if type == self.File:
            return self.get_icon(self.file_icon)
        if type == self.Folder:
            return self.get_icon(self.folder_icon)

        return self.otherFileIcon

    def icon(self, info):
        try:
            extension = info.suffix()
            if info.isFile():
                if extension in ['ma', 'mb']:
                    return self.get_icon(self.maya_icon)
                elif extension in ['usda', 'usd']:
                    return self.get_icon(self.usd_icon)
                else:
                    return self.getIcon(self.file_icon)

            if info.isDir():
                return self.get_icon(self.folder_icon)

            return self.get_icon(self.file_icon)
        except:
            return None

    def type(self, info):
        if info.isDir():
            return 'Directory'
        return 'File'
