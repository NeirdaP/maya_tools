# coding: utf-8
# Copyright (c) 2016 Ubisoft Motion Pictures

import os, subprocess

from uas.common.ui.qt_abstraction import QtNetwork, QUrl, QPixmap, qt_signal, QObject, QPainter, Qt


class UrlReader(QObject):

    pixmap_ready = qt_signal(object)

    def __init__(self, parent=None):
        QObject.__init__(self, parent)

        self.nam = None

    def finish_request(self, reply):
        img = QPixmap()
        img.loadFromData(reply.readAll())
        self.pixmap_ready.emit(img)

    def read_url(self, url):
        self.nam = QtNetwork.QNetworkAccessManager()
        self.nam.finished.connect(self.finish_request)
        request = QtNetwork.QNetworkRequest(QUrl(url))
        # request.setSslConfiguration(QtNetwork.QSslConfiguration.defaultConfiguration())
        self.nam.get(request)


def generate_video_thumbnail(video_path, width, height, format='png'):
    """
    Uses et to generate video thumbnail

    :param str video_path:
    :param int width:
    :param int height:
    :param str format: Thumbnail format. Defaults to 'png'
    :return: thumbnail path
    :rtype: str
    """
    startupinfo = subprocess.STARTUPINFO()
    startupinfo.dwFlags = startupinfo.dwFlags | subprocess.STARTF_USESHOWWINDOW
    et_path = '%s/et' % os.environ['VERTIGO_INSTALL_DIR'].replace('\\','/')
    thumb_path = os.path.splitext(video_path)[0] + '.{}'.format(format)
    p = subprocess.Popen([et_path, 'resize', video_path, thumb_path, '-r', str(width), str(height)], startupinfo=startupinfo)
    p.communicate()
    return thumb_path

def add_video_icon_layer(img_path):
    """
    Add video icon on given image
    
    :param img_path: source image
    :return: 
    :rtype: QPixmap
    """
    pix = QPixmap(img_path)
    img_width = pix.width()
    img_height = pix.height()
    painter = QPainter()
    painter.begin(pix)
    painter.setCompositionMode(QPainter.CompositionMode_SourceOver)
    video_pix = QPixmap(os.path.join(os.getenv('UAS_ICONS_PATH'), 'file_types/video.png'))
    video_pix_size = float(img_height / 4)
    video_pix = video_pix.scaled(video_pix_size, video_pix_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
    video_pix_x = float(img_width/2 - video_pix_size/2)
    video_pix_y = float(img_height/2 - video_pix_size/2)
    painter.drawPixmap(video_pix_x, video_pix_y, video_pix)
    painter.end()
    return pix

def add_icon_layer(img_path, icon_path, x, y):
    """
    Add an image layer on source image
    
    :param img_path: source image
    :param icon_path: image to add on source image
    :param x: position of icon in x axis
    :param y: position of icon in y axis
    :return:
    :rtype: QPixmap
    """
    pix = QPixmap(img_path)
    painter = QPainter()
    painter.begin(pix)
    painter.setCompositionMode(QPainter.CompositionMode_SourceOver)
    icon_pix = QPixmap(icon_path)
    painter.drawPixmap(x, y, icon_pix)
    painter.end()
    return pix

def add_notification_layer(img_path, icon_path, icon_size=None):
    """
    Add an image layer on source image. image will be positioned at the top right corner
    
    :param img_path: source image
    :param icon_path: image to add on source image
    :param icon_size: if not specified will be 1/4 of the source image height
    :return:
    :rtype: QPixmap
    """
    pix = QPixmap(img_path)
    img_width = pix.width()
    img_height = pix.height()
    painter = QPainter()
    painter.begin(pix)
    painter.setCompositionMode(QPainter.CompositionMode_SourceOver)
    icon_pix = QPixmap(icon_path)
    icon_pix_size = icon_size or float(img_height / 4)
    icon_pix = icon_pix.scaled(icon_pix_size, icon_pix_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
    x = float(img_width - icon_pix_size)
    y = float(10)
    painter.drawPixmap(x, y, icon_pix)
    painter.end()
    return pix

def get_random_color():
    """
    Returns random color
    
    :return: 
    :rtype: str
    """
    import random
    return "#%06x" % random.randint(0, 0xFFFFFF)

def color_variant(hex_color, brightness_offset=1):
    """
    Takes a color like #87c95f and returns a lighter or darker variant
    
    :param str hex_color: color in #87c95f format
    :param int brightness_offset: the higher the value is, the lighter the color will be
    :return: 
    :rtype: str
    """
    if len(hex_color) != 7:
        raise Exception("Passed %s into color_variant(), needs to be in #87c95f format." % hex_color)
    rgb_hex = [hex_color[x:x+2] for x in [1, 3, 5]]
    new_rgb_int = [int(hex_value, 16) + brightness_offset for hex_value in rgb_hex]
    new_rgb_int = [min([255, max([0, i])]) for i in new_rgb_int] # make sure new values are between 0 and 255
    # hex() produces "0x88", we want just "88"
    return "#" + "".join([hex(i)[2:] for i in new_rgb_int])
