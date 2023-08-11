from qtpy.QtCore import Qt, QRectF
from qtpy.QtGui import QPen, QTextCursor, QTextCharFormat, QColor, QBrush, \
    QTextOption
from qtpy.QtWidgets import QGraphicsTextItem, QGraphicsRectItem, QGraphicsItem,\
    QStyle


class ControllerLabel(QGraphicsTextItem):
    def __init__(self, text, parent=None):
        super(ControllerLabel, self).__init__(text, parent=parent)

    def paint(self, painter, option, widget):
        char_format = QTextCharFormat()
        char_format.setTextOutline(QPen(Qt.black, 3,
                                        Qt.SolidLine,
                                        Qt.RoundCap,
                                        Qt.RoundJoin))
        # Color and width of outline
        cursor = QTextCursor(self.document())
        cursor.select(QTextCursor.Document)
        cursor.mergeCharFormat(char_format)
        char_format.setTextOutline(QPen(Qt.transparent))
        cursor.mergeCharFormat(char_format)


class ControllerNode(QGraphicsRectItem):
    def __init__(self, coordinates, grid_step=1, label=None, color=None,
                 parent=None):

        super().__init__(QRectF(grid_step * coordinates[0],
                                grid_step * coordinates[1],
                                grid_step,
                                grid_step),
                         parent=parent)

        self.label = label
        self.color = color

        self.setFlags(QGraphicsItem.ItemIsFocusable
                      | QGraphicsItem.ItemIsSelectable)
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
        # Draw Node Rect ######################################################
        # Node Shape ----------------------------------------------------------
        corner_radius_x = self.rect().width() * .25
        corner_radius_y = self.rect().height() * .25

        # Node Color ----------------------------------------------------------
        color = QColor(self.color)
        if option.state & QStyle.State_Selected:
            color = QColor(self.color).lighter(180)
        else:
            color = QColor(self.color)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(color))
        painter.drawRoundedRect(self.rect(), corner_radius_x, corner_radius_y)
        #######################################################################

        if self.label:
            # Draw Node Label #################################################
            # Options ---------------------------------------------------------
            option = QTextOption()
            option.setAlignment(Qt.AlignCenter)
            option.setWrapMode(QTextOption.WrapAnywhere)

            # Label Rect (minus margins) --------------------------------------
            margin = self.rect().width() * .1
            text_rect = QRectF(self.rect().x() + margin,
                               self.rect().y() + margin,
                               self.rect().width() - margin * 2,
                               self.rect().height() - margin * 2)

            # Label Pen -------------------------------------------------------
            painter.setPen(QPen(Qt.black, 0))

            # Label Font ------------------------------------------------------
            change_font = True
            if change_font:
                font = painter.font()
                pixel_size = font.pixelSize()
                # font.setPixelSize(pixel_size * 2)
                # font.setPixelSize(pixel_size * 2)
                # LOGGER.debug('new pixel_size: {}'.format(font.pixelSize()))
                font.setBold(True)
                painter.setFont(font)

            painter.drawText(text_rect, self.label, option)
            # painter.drawText(text_rect.topLeft(), self.label)
            ###################################################################
