import logging
from qtpy import QtCore, QtGui, QtWidgets

LOGGER = logging.getLogger(':')
LOGGER.setLevel(logging.INFO)


class ControllerLabel(QtWidgets.QGraphicsTextItem):
    def __init__(self, text, parent=None):
        super(ControllerLabel, self).__init__(text, parent=parent)

    def paint(self, painter, option, widget):
        char_format = QtGui.QTextCharFormat()
        char_format.setTextOutline(
            QtGui.QPen(
                QtCore.Qt.black, 3,
                QtCore.Qt.SolidLine,
                QtCore.Qt.RoundCap,
                QtCore.Qt.RoundJoin))
        # Color and width of outline
        cursor = QtGui.QTextCursor(self.document())
        cursor.select(QtGui.QTextCursor.Document)
        cursor.mergeCharFormat(char_format)
        super(ControllerLabel, self).paint(painter, option, widget)
        char_format.setTextOutline(QtGui.QPen(QtCore.Qt.transparent))
        cursor.mergeCharFormat(char_format)
        super(ControllerLabel, self).paint(painter, option, widget)


class ControllerNode(QtWidgets.QGraphicsRectItem):
    def __init__(
            self,
            coordinates,
            grid_step=1,
            label=None,
            color=None,
            parent=None):

        super(ControllerNode, self).__init__(
            QtCore.QRectF(
                grid_step * coordinates[0],
                grid_step * coordinates[1],
                grid_step,
                grid_step),
            parent=parent)

        logger = logging.getLogger('ControllerNode')
        logger.setLevel(logging.INFO)

        logger.debug('self.rect().x(): {}'.format(self.rect().x()))
        logger.debug('self.rect().y(): {}'.format(self.rect().y()))
        logger.debug('self.rect().width(): {}'.format(self.rect().width()))
        logger.debug('self.rect().height(): {}'.format(self.rect().height()))

        self.label = label
        logger.debug('label: {}'.format(label))
        self.color = color

        self.setFlags(
            QtWidgets.QGraphicsItem.ItemIsFocusable |
            QtWidgets.QGraphicsItem.ItemIsSelectable
        )
        if self.label:
            self.setToolTip(self.label)
        # self.custom_label = True
        # if self.custom_label:
        #     self.add_label()

    # def add_label(self):
    #     label_item = ControllerLabel(self.label)

    #     # Label Rect (minus margins) --------------------------------------
    #     margin = self.rect().width() * .1
    #     text_rect = QtCore.QRectF(
    #         self.rect().x() - self.rect().width() * .5 + margin,
    #         self.rect().y() + margin,
    #         self.rect().width() * 2 - margin * 2,
    #         self.rect().height() - margin * 2)
    #     label_item.setPos(text_rect.x(), text_rect.y())
    #     return label_item

    def paint(self, painter, option, widget):
        logger = logging.getLogger('paint')
        logger.setLevel(logging.INFO)
        logger.debug('painting...')

        # Draw Node Rect ######################################################
        # Node Shape ----------------------------------------------------------
        corner_radius_x = self.rect().width() * .25
        corner_radius_y = self.rect().height() * .25

        # Node Color ----------------------------------------------------------
        color = QtGui.QColor(self.color)
        logger.debug('using color: {}'.format(self.color))
        if option.state & QtWidgets.QStyle.State_Selected:
            color = QtGui.QColor(self.color).lighter(180)
        else:
            color = QtGui.QColor(self.color)
        painter.setPen(QtCore.Qt.NoPen)
        painter.setBrush(QtGui.QBrush(color))
        painter.drawRoundedRect(self.rect(), corner_radius_x, corner_radius_y)
        #######################################################################

        if self.label:
            # Draw Node Label #################################################
            # Options ---------------------------------------------------------
            option = QtGui.QTextOption()
            option.setAlignment(QtCore.Qt.AlignCenter)
            option.setWrapMode(QtGui.QTextOption.WrapAnywhere)

            # Label Rect (minus margins) --------------------------------------
            margin = self.rect().width() * .1
            text_rect = QtCore.QRectF(
                self.rect().x() + margin,
                self.rect().y() + margin,
                self.rect().width() - margin * 2,
                self.rect().height() - margin * 2)

            # Label Pen -------------------------------------------------------
            painter.setPen(QtGui.QPen(QtCore.Qt.black, 0))

            # Label Font ------------------------------------------------------
            change_font = True
            if change_font:
                font = painter.font()
                logger.debug('current pointSize: {}'.format(font.pointSize()))
                pixel_size = font.pixelSize()
                logger.debug('current pixel_size: {}'.format(pixel_size))
                # font.setPixelSize(pixel_size * 2)
                # logger.debug('new pixel_size: {}'.format(font.pixelSize()))
                font.setBold(True)
                painter.setFont(font)

            painter.drawText(text_rect, self.label, option)
            # painter.drawText(text_rect.topLeft(), self.label)
            ###################################################################
