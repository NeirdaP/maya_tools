# coding: utf-8
# Copyright (c) 2017 Ubisoft Motion Pictures

from uas.common.ui.qt_abstraction import QMovie, QLabel, Qt, QSize


class GifPlayer(QLabel):

    SIZE = {
        'small': 200,
        'medium': 400,
        'large': 600
    }

    def __init__(self, filename='', parent=None):
        QLabel.__init__(self, parent)

        self.started = False
        self.paused = False

        self.filename = filename
        if not self.filename:
            self.filename = self.getRandomGif()

        self.movie = QMovie(self.filename)
        self.setAlignment(Qt.AlignCenter)

        # Add the QMovie object to the label
        self.movie.setCacheMode(QMovie.CacheAll)
        self.movie.setSpeed(100)
        self.movie.jumpToFrame(0)
        self.setMovie(self.movie)

    def set_size(self, width, height):
        self.resize(QSize(width, height))
        self.movie.setScaledSize(QSize(width, height))

    def set_defined_size(self, size):
        width, height = self.movie.currentPixmap().size().width(), self.movie.currentPixmap().size().height()
        if width == 0 or height == 0:
            return
        ratio = width / float(self.SIZE[size])
        new_width = width / float(ratio)
        new_height = height / float(ratio)
        self.movie.setScaledSize(QSize(new_width, new_height))

    def play(self):
        if self.started:
            self.pause()
        else:
            self.movie.start()
            self.started = True

    def stop(self):
        self.movie.stop()
        self.started = False
        self.movie.jumpToFrame(0)

    def pause(self):
        self.paused = not self.paused
        self.movie.setPaused(self.paused)
