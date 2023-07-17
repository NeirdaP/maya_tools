from smks_core.logging import LOGGER, Indent

from supa.lib.py_tools.features.pymonk.view.asset_edit_view.graph_views.\
    graph_items.custom_paint_graph_node import CustomPaintGraphNode

from qtpy.QtCore import QPointF


class Node(CustomPaintGraphNode):
    """
    Class that represents a common QGraphicsItem node that should be uses in
    Pymonk QGraphicsScenes.
    Methods:
        - set_direction: to specify node's new graph direction (either x or y).
        - set_segments: specify the amount of segments the nod should display,
        affecting its width and height, based its direction.
    """
    def __init__(self, graph_widget, label=None, *args, **kwargs):
        super(Node, self).__init__(graph_widget, label=label, *args, **kwargs)

    def set_position(self, position, offset, parent_node=None):
        """
        Place the given node at given position and update it's edges
        :param position: x, y position
        :type position:  (int, int), [int, int]
        :param offset: x, y offset
        :type offset: (int, int), [int, int]
        :param parent_node: optional parent node, if any.
        :type parent_node: QGraphicsItem
        :return:
        :rtype:
        """
        if not position:
            raise ValueError(f'Expected a position, got {position}')
        ind = Indent(0)
        LOGGER.info(f'Setting position for Node: {self.label}...')
        LOGGER.info(f'{ind.nt(1)}position: {position}')
        LOGGER.info(f'{ind.nt(1)}offset: {offset}')
        LOGGER.info(f'{ind.nt(1)}parent_node: {parent_node}')
        if position == (0, 0):
            LOGGER.debug(f"{ind.nt(2)}offset: '{offset}'")

            # Get absolute position
            if parent_node:
                # parent_position = parent_node.pos()
                # abs_position = [p + o for p, o in zip(parent_position, offset)]
                x_offset, y_offset = offset
                abs_position = (parent_node.pos().x() + x_offset,
                                parent_node.pos().y() + y_offset)
            else:
                abs_position = offset
            LOGGER.debug(f"{ind.nt(2)}position: '{position}'")
        else:
            abs_position = position
        LOGGER.info(f'{ind.nt(1)}abs_position: {abs_position}')
        q_pos = QPointF(*abs_position)
        LOGGER.info(f'{ind.nt(1)}q_pos: {q_pos}')
        self.setPos(q_pos)
        LOGGER.info(f'{ind.nt(1)}self.pos(): {self.pos()}')
        self.update_edges()

    def set_direction(self, direction):
        assert len(direction) == 2, f'Expected a 2 components direction for x '\
                                    f'and y, got: {len(direction)}'
        int_direction = [int(_) for _ in direction]
        assert all([int_d == d for int_d, d in zip(int_direction, direction)])
        # assert all([isinstance(_, int) for _ in direction]), \
        #     f'expected integer for direction components, got: ' \
        #     f'{[type(_) for _ in direction]}.'
        abs_direction = [abs(_) for _ in direction]
        self.direction_x, self.direction_y = abs_direction
        self.dimensions = self._get_dimensions()

    def set_add_fk(self, state):
        assert isinstance(state, bool), f'Expected a state of type bool, got: '\
                                        f'{type(state)}'
        LOGGER.info(f'Setting self._add_fk to state: {state}')
        self._add_fk = state

    def set_add_ik(self, state):
        assert isinstance(state, bool), f'Expected a state of type bool, got: '\
                                        f'{type(state)}'
        LOGGER.info(f'Setting self._add_ik to state: {state}')
        self._add_ik = state

    def set_add_ribbon(self, state):
        assert isinstance(state, bool), f'Expected a state of type bool, got: '\
                                        f'{type(state)}'
        LOGGER.info(f'Setting self._add_ribbon to state: {state}')
        self._add_ribbon = state

    def set_add_ik_spline(self, state):
        assert isinstance(state, bool), f'Expected a state of type bool, got: '\
                                        f'{type(state)}'
        LOGGER.info(f'Setting self._add_ik_spline to state: {state}')
        self._add_ik_spline = state

    def set_segments(self, segments):
        integer_segments = int(segments)
        if not integer_segments == segments:
            raise ValueError(f'integer value {integer_segments} does not match '
                             f'segments: {segments}')
        self._segments = segments
        LOGGER.debug(f'segments are now: {self.segments}')

    def set_missing_attributes(self, missing_attribute_names):
        assert all([isinstance(_, str) for _ in missing_attribute_names])
        self._missing_attributes = missing_attribute_names
