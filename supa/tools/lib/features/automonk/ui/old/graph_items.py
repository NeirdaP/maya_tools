import logging
from qtpy import QtCore, QtGui


class AutomonkRect(QtWidgets.QGraphicsRectItem):
    def __init__(
            self, x, y, width, height, parent):
        self.line = None
        super(AutomonkRect, self).__init__(x, y, width, height, parent)
        self.my_parent = parent
        if self.my_parent:
            parent._add_child(self)
        self._children = []
        self.line = None

    # Private Methods
    def _init_logger(self, function_name):
        self.logging_basic_config = logging.basicConfig
        logger = logging.getLogger(
            '{}.{}'.format(self.__class__, function_name))
        logger.setLevel(logging.INFO)
        return logger

    def _add_child(self, child):
        logger = self._init_logger('_add_child')
        if child:
            logger.debug(
                "Adding child '{}' to  self '{}'...".format(child, self))
            self._children.append(child)
        else:
            logger.warning(
                "Child to add cannot be '{}'. Please specify a child object "
                "to add.".format(child))

    def _set_limb_flags(self):
        logger = self._init_logger('_set_limb_flags')
        logger.debug('Setting special flags...')
        self.setFlags(
            QtWidgets.QGraphicsItem.ItemIsMovable |
            QtWidgets.QGraphicsItem.ItemIsFocusable |
            QtWidgets.QGraphicsItem.ItemIsSelectable |
            QtWidgets.QGraphicsItem.ItemSendsScenePositionChanges
        )

    def _set_controller_flags(self):
        logger = self._init_logger('_set_controller_flags')
        logger.debug('Setting controller flags...')
        self.setFlags(
            QtWidgets.QGraphicsItem.ItemIsFocusable |
            QtWidgets.QGraphicsItem.ItemIsSelectable
        )

    def _draw_connection(self):
        logger = self._init_logger('_draw_connection')
        logger.debug('self.my_parent: {}'.format(self.my_parent))
        if not self.my_parent:
            logger.debug('No parent to draw connection from.')
            return False
        logger.debug('Drawing connection from parent...')
        # Create a QGraphicsLineItem
        self.line = QtGui.QGraphicsLineItem(0, 0, 10, 10, self.my_parent)
        pen = QtGui.QPen(QtGui.QColor('darkgrey'))
        pen.setWidth(4)
        self.line.setPen(pen)
        self.scene().addItem(self.line)
        self._update_connections()

        return True

    def _update_connections(self):
        '''
        Input connections come from parent -> children
        Output connections come from children -> parents
        '''
        logger = self._init_logger('_update_connections')
        # self line
        if self.line:
            # Get P1 of the line from the parent
            if self.my_parent:
                # p1 = QtCore.QPoint(30, 15)
                p1 = self.my_parent.get_center(local=True)
                logger.debug('parent center: {}'.format(p1))
            # Get P2 of the line from self
            p2 = self.get_center()
            logger.debug('self center: {}'.format(p2))
            self.line.setLine(p1.x(), p1.y(), p2.x(), p2.y())
        # children lines
        logger.debug('self._children: {}'.format(self._children))

    # Public Methods
    def get_center(self, local=False):
        logger = self._init_logger('get_center')
        logger.debug('Calculating center position...')
        position = self.pos()
        logger.debug('position: {}'.format(position))
        rect = self.rect()
        # Converts the elipse position (top-left) to its center position
        xOffset = rect.x() + rect.width() / 2
        yOffset = rect.y() + rect.height() / 2
        center = QtCore.QPointF(position.x() + xOffset, position.y() + yOffset)
        if local:
            center = QtCore.QPointF(
                rect.x() + rect.width() / 2,
                rect.y() + rect.height() / 2)
        logger.debug('center: {}'.format(center))
        return center

    def get_line(self):
        return self.line

    def set_limb_node(self):
        logger = self._init_logger('set_limb_node')
        logger.debug('Node {} is now a limb node.'.format(self))
        self._set_limb_flags()
        if self._draw_connection():
                logger.debug('Line created!')

    def set_controller_node(self):
        logger = self._init_logger('set_controller_node')
        logger.debug('Node {} is now a controller node.'.format(self))
        self._set_controller_flags()

    # subclassed methods ######################################################
    def itemChange(self, change, value):
        logger = self._init_logger('itemChange')
        logger.debug('self.line: {}'.format(self.line))
        logger.debug('self.scene(): {}'.format(self.scene()))
        logger.debug('self.flags(): {}'.format(self.flags()))
        logger.debug('change: {}'.format(change))
        logger.debug(
            'QtWidgets.QGraphicsItem.ItemPositionChange: {}'
            .format(QtWidgets.QGraphicsItem.ItemPositionChange))
        if change is QtWidgets.QGraphicsItem.ItemPositionChange and self.scene():
            logger.debug('value: {}'.format(value))
            position = QtCore.QPointF(value)
            logger.debug('position: {}'.format(position))
            center = self.get_center()
            logger.debug('center: {}'.format(center))

            logger.debug('self.line: {}'.format(self.line))
            self._update_connections()
        return QtWidgets.QGraphicsItem.itemChange(self, change, value)

    def boundingRect(self):
        # print type(self)
        rect = super(AutomonkRect, self).boundingRect()
        children_rect = self.childrenBoundingRect()
        new_rect = rect.united(children_rect)
        new_rect.setX(new_rect.x() - 0.5)
        new_rect.setY(new_rect.y() - 0.5)
        new_rect.setWidth(new_rect.width() + 0.5)
        new_rect.setHeight(new_rect.height() + 0.5)
        return new_rect
