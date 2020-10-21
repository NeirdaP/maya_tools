# coding: utf-8
import os, math, sys

from uas.common.ui.qt_abstraction import QWidget, QPalette, QPainter, QBrush, QPen, QColor, Qt, QTimer


class Overlay(QWidget):
    """
    ------ TO ADD to widget -------
    def resizeEvent(self, event):#
        self.loadingWidget.resize(event.size())
        event.accept()
    """

    def __init__(self, parent=None):
        QWidget.__init__(self, parent)
        palette = QPalette(self.palette())
        palette.setColor(palette.Background, Qt.transparent)
        self.setPalette(palette)
        self.timer = None

    def paintEvent(self, event):
        painter = QPainter()
        painter.begin(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(event.rect(), QBrush(QColor(255, 255, 255, 10)))
        self.setWindowOpacity(0.5)
        painter.setPen(QPen(Qt.NoPen))

        for i in range(6):
            if (self.counter / 5) % 6 == i:
                painter.setBrush(QBrush(QColor(150, 150, 150)))
            else:
                painter.setBrush(QBrush(QColor(100, 100, 100)))
            painter.drawEllipse(
                self.width()/2 + 15 * math.cos(2 * math.pi * i / 6.0) - 10,
                self.height()/2 + 15 * math.sin(2 * math.pi * i / 6.0) - 10,
                10, 10)
            # -- Line
            # painter.drawEllipse(
            #     self.width()/2 + 50/3.0 * i - 50/2.0,
            #     self.height()/2,
            #     10, 10)

        painter.end()

    def showEvent(self, event):
        self.raise_()
        self.timer = self.startTimer(50)
        self.counter = 0

    def timerEvent(self, event):
        self.counter += 1
        self.update()

    def hideEvent(self, event):
        if self.timer:
            self.killTimer(self.timer)
