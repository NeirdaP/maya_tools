# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

import os

from uas import zeus

from uas.common.ui.qt_abstraction import load_ui, QWidget, QLabel, Qt, QPixmap, QSize, QIcon
from uas.common.ui.ui_utils import UrlReader

_DEFAULT_IMAGE = os.path.join(os.getenv('UAS_ICONS_PATH'), 'no_image.png')

_type_thumbnail_cache = dict()


class TypeThumbnail(QLabel):

    def __init__(self, asset, size=30):
        super(TypeThumbnail, self).__init__()

        self.asset = asset
        self.size = size
        self.url_reader = UrlReader()
        self.url_reader.pixmap_ready.connect(self.update_thumbnail)

        if self.asset:
            self.update_data(self.asset)

    def update_data(self, asset):
        global _type_thumbnail_cache

        if isinstance(asset, (str, unicode)):
            self.asset = zeus.Entity(asset)
        elif isinstance(asset, zeus.Entity):
            self.asset = asset
        else:
            raise AssertionError("Asset must be either a string or a zeus.Entity object")
        asset_type = self.asset.type()
        if asset_type not in _type_thumbnail_cache:
            _type_thumbnail_cache[asset_type] = self.asset.type_thumbnail_url()
        self.url_reader.read_url(_type_thumbnail_cache[asset_type])

    def update_thumbnail(self, pixmap):
        if pixmap.isNull():
            pixmap = QPixmap(None)
        else:
            pixmap = pixmap.scaled(self.size, self.size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.setPixmap(pixmap)


class TypePixmap(QPixmap):

    def __init__(self, asset, size=30):
        super(TypePixmap, self).__init__()

        self.asset = asset
        self.size = size
        self.url_reader = UrlReader()
        self.url_reader.pixmap_ready.connect(self.update_thumbnail)

        if self.asset:
            self.update_data(self.asset)

    def update_data(self, asset):
        if isinstance(asset, (str, unicode)):
            self.asset = zeus.Entity(asset)
        elif isinstance(asset, zeus.Entity):
            self.asset = asset
        else:
            raise AssertionError("Asset must be either a string or a zeus.Entity object")
        self.url_reader.read_url(self.asset.type_thumbnail_url())

    def update_thumbnail(self, pixmap):
        if pixmap.isNull():
            pixmap = QPixmap(None)
        else:
            pixmap = pixmap.scaled(self.size, self.size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.swap(pixmap)

class TypeIcon(QIcon):

    def __init__(self, asset, size=30):
        super(TypeIcon, self).__init__()

        self.asset = asset
        self.size = size
        self.url_reader = UrlReader()
        self.url_reader.pixmap_ready.connect(self.update_thumbnail)

        if self.asset:
            self.update_data(self.asset)

    def update_data(self, asset):
        if isinstance(asset, (str, unicode)):
            self.asset = zeus.Entity(asset)
        elif isinstance(asset, zeus.Entity):
            self.asset = asset
        else:
            raise AssertionError("Asset must be either a string or a zeus.Entity object")
        self.url_reader.read_url(self.asset.type_thumbnail_url())

    def update_thumbnail(self, pixmap):
        if pixmap.isNull():
            pixmap = QPixmap(None)
        else:
            pixmap = pixmap.scaled(self.size, self.size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.swap(QIcon(pixmap))


class AssetThumbnail(QLabel):

    def __init__(self, asset, size=100, parent=None):
        super(AssetThumbnail, self).__init__(parent)

        self.asset = asset
        self.size = size

        self.url_reader = UrlReader()
        self.url_reader.pixmap_ready.connect(self.update_thumbnail)

        if self.asset:
            self.update(self.asset)

    def update_thumbnail(self, pixmap):
        if not pixmap.isNull():
            pixmap = pixmap.scaled(self.size, self.size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.setPixmap(pixmap)

    def update(self, asset, size=100):
        if isinstance(asset, (str, unicode)):
            self.asset = zeus.Entity(asset)
        elif isinstance(asset, zeus.Entity):
            self.asset = asset
        else:
            raise AssertionError("Asset must be either a string or a zeus.Entity object (got {})".format(type(asset)))
        preview = self.asset.thumbnail_url()
        if preview:
            self.url_reader.read_url(preview)
        else:
            self.update_thumbnail(QPixmap(_DEFAULT_IMAGE))

    def update_data(self, asset):
        self.update(asset)


class AssetCard(QWidget):

    def __init__(self, asset=None, parent=None):
        QWidget.__init__(self, parent)

        self.asset = asset

        self.ui = load_ui(os.path.join(os.path.dirname(__file__), "asset_card.ui"))
        self.setLayout(self.ui.main_layout)
        self.setContentsMargins(0, 0, 0, 0)

        self.asset_thumbnail = AssetThumbnail(None, size=150)
        self.asset_thumbnail.setAlignment(Qt.AlignTop|Qt.AlignLeft)
        self.ui.main_layout.insertWidget(0, self.asset_thumbnail)

        self.type_thumbnail = TypeThumbnail(asset, size=20)
        self.type_thumbnail.setFixedSize(QSize(20, 20))
        self.type_thumbnail.setAlignment(Qt.AlignTop)
        self.ui.assetNameLayout.insertWidget(0, self.type_thumbnail)

        if self.asset:
            self.update_asset(self.asset)

    def update_asset(self, asset):
        self.asset = asset
        if not self.asset:
            self.clear_asset_data()
            return
        self.asset_thumbnail.update_data(self.asset)
        self.type_thumbnail.update_data(self.asset)
        self.ui.assetLabel.setText(self.asset.name())
        self.ui.tagsLabel.setText(" - ".join(self.asset.tags()) or "No tags")

    def clear_asset_data(self):
        self.asset_thumbnail.update_data(None)
        self.type_thumbnail.update_data(None)
        self.ui.assetLabel.setText("ASSET")
        self.ui.tagsLabel.setText("No tags")
