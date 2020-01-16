from . import builder
from supa.tools.lib.py_tools import parentable_object
import logging


def create_limb(limb_type, parent):
    global _MEMBER_TYPES
    LimbType = _MEMBER_TYPES[limb_type]
    return LimbType(parent)


class Limb(parentable_object.ParentableObject):
    '''
    Class that defines the most basic limb
    '''
    @classmethod
    def get_type(cls):
        return cls.__name__

    def __str__(self):
        return str('<{}>'.format(self.__class__.__name__))

    def __init__(self, parent):
        super(Limb, self).__init__(parent=parent)
        self._global_index = 0
        self.builder = builder.Builder()
        self.debug = 0

        self._increment = 0
        self._nice_name = ''
        self._subscribers = []
        self._callbacks = []
        self._position_changed_events = []

        self._default_radius = 2

        # for every limb except root (that has no parent),
        # add the current limb as child of its parent limb
        if parent is not None:
            self._root = parent._root
            # self._parent.add_child(self)
            for i in range(0, (self._parent.depth() + 1)):
                self._default_radius *= 0.85
        else:
            self._root = self

        self._root.finalize(self)
        logging.debug(
            'global index {}: {}'.format(self.get_type(), self._global_index))

        self._default_side = ''
        self._default_segments = 1
        self._default_length = 1

        self._default_controllers = []
        self._default_offset = [0, 0, 0]
        self._default_graph_offset = [0, 0]
        self._default_graph_size = [60, 30]
        self._default_orient = [0, 0, 0]
        self._default_parent_item_index = -1
        self._default_color = 'yellow'

        # dict that contains evey info necessary to save/load a
        # limbs .json file (such as children name and config for every limb)
        self._limbs_config = {}

        # dict that contains evey info necessary to save/load a
        # template .json file
        self._template_config = {}

        # dict that contains every information necessary to generate
        # the setup (joints name, positions and orient)
        self._setup_config = {}

    # Private Methods #########################################################
    def _init_limb(self):
        # Init Attributes
        self.set_graph_offset(self._default_graph_offset)
        self.set_segments(self._default_segments)
        self.set_offset(self._default_offset)
        self.set_radius(self._default_radius)
        self.set_color(self._default_color)

    def _set_nice_name(self, nice_name):
        self._nice_name = nice_name

    # Config
    def _get_config(self):
        return self._limbs_config

    def _apply_config(self, config):
        indent = (self.depth() + 1) * (' ' * 4)
        logging.debug(
            "Applying config on '{}': '{}'..."
            .format(self.get_type(), self.name))
        logging.debug('{}config : {}'.format(indent, config))

        self._limbs_config = config
        logging.debug('self._limbs_config : {}'.format(self._limbs_config))

    # Public Methods ##########################################################
    def name(self):
        return self.__class__.__name__

    def get_limb_name(self):
        limb_type = self.get_type().lower()
        limb_name = limb_type
        if self._nice_name:
            limb_name = self._nice_name

        if 'side' in self._limbs_config and self._limbs_config['side'] != '':
            limb_name = '_'.join([self._side, limb_type])

        return limb_name

    def depth(self):
        return self._parent.depth() + 1

    def path(self):
        return self._parent.path() + '/' + self.name()

    # Side
    def set_side(self, side=''):
        self._limbs_config['side'] = side

    def get_side(self):
        return self._limbs_config.get('side', self._default_side)

    # Segments
    def set_segments(self, segments=1):
        logging.debug('Setting segments to {}'.format(segments))
        self._limbs_config['segments'] = segments
        logging.debug(
            'Segments are now set to: {}'.format(self.get_segments()))

    def get_segments(self):
        segments = self._limbs_config.get('segments', self._default_segments)
        logging.debug('segments: {}'.format(segments))
        return segments

    def set_color(self, color):
        logging.debug('Setting color: {}'.format(color))
        self._template_config['color'] = color

    def get_color(self):
        color = self._limbs_config.get('color', self._default_color)
        logging.debug('color: {}'.format(color))
        return color

    # Default Orient
    def set_default_orient(self, orient=[0, 0, 0]):
        self._default_orient = orient

    def set_default_offset(self, offset=[0, 0, 0]):
        self._default_offset = offset

    # Offset
    def set_offset(self, offset=[0, 0, 0]):             # set offset
        self._template_config['offset'] = offset

    def get_offset(self):                               # get guides
        return self._template_config.get('offset', self._default_offset)

    # Graph Offset
    def set_graph_offset(self, graph_offset=[0, 0]):    # set graph offset
        self._template_config['graph_offset'] = graph_offset

    def get_graph_offset(self):                         # get graph offset
        return self._template_config.get(
            'graph_offset', self._default_graph_offset)

    def get_size(self):                         # get graph offset
        return self._template_config.get(
            'graph_size', self._default_graph_size)

    # Guides
    def set_guides(self, guides=[]):                    # set guides
        self._template_config['guides'] = guides

    def get_guides(self):                               # get guides
        return self._template_config.get('guides', [])

    # Joints
    def set_joints(self, joints=[]):                    # set joints
        self._setup_config['joints'] = joints

    def get_joints(self):                               # get joints
        return self._setup_config.get('joints', [])

    # Controllers
    def set_controllers(self, controllers=[]):          # set controllers
        self._setup_config['controllers'] = controllers

    def get_controllers(self):                          # get controllers
        return self._setup_config.get('controllers', self._default_controllers)

    def set_radius(self, radius=1.0):                   # set radius
        self._template_config['radius'] = radius

    def get_radius(self):                               # get radius
        return self._template_config.get('radius', self._default_radius)

    # set root transforms
    def set_guides_xform(self, guides_xforms=[]):
        guides = self.get_guides()
        for guide, xforms in zip(guides, guides_xforms):
            self.builder.apply_translates(
                guide, xforms.get('translates', [0, 0, 0]))
            self.builder.apply_rotates(
                guide, xforms.get('rotates', [0, 0, 0]))
            self.builder.apply_scales(
                guide, xforms.get('scales', [1, 1, 1]))

    # get root transforms
    def get_guides_xform(self):
        guides = self.get_guides()
        guides_xforms = {}
        for guide in guides:
            guides_xforms['translates'] = self.builder.get_translates(guide)
            guides_xforms['rotates'] = self.builder.get_rotates(guide)
            guides_xforms['scales'] = self.builder.get_scales(guide)

        return self._limbs_config.get(
            'root_world_translates', self._default_world_translates)

    # set orient
    def set_parent_item_index(self, parent_item_index=-1):
        segments = self.get_segments()
        if parent_item_index == 0:
            logging.debug("Error: parent_item_index Can't be '0'")
        elif parent_item_index < -1:
            logging.debug("Error: parent_item_index Can't be inferior to '-1'")
        elif parent_item_index > segments:
            logging.debug(
                "Error: parent_item_index Can't be superior to '{}'"
                .format(segments))

        self._limbs_config['parent_item_index'] = parent_item_index

    def get_parent_item_index(self):                               # get orient
        return self._limbs_config.get(
            'parent_item_index', self._default_parent_item_index)

    def apply_dict(self, d):
        logging.debug(
            "Applying dict on '{}': '{}'..."
            .format(self.depth() * '    ', self.get_type(), self.name))
        logging.debug('d: {}'.format(d))
        config = d.get('config', {})
        logging.debug("config: '{}'".format(config))
        self._apply_config(config)
        children_d = d.get('children', {})
        for child_limb_type, child_d in children_d.items():
            child = create_limb(child_limb_type, self)
            child.apply_dict(child_d)

    def _create_items(self, item_type):
        """
        Create multiple sort of items like guides, joints, controllers, etc...
        """
        side = self.get_side()
        limb_name = self.get_limb_name()
        segments = self.get_segments()
        offset = self.get_offset()
        graph_offset = self.get_graph_offset()
        size = self.get_size()
        orient = self._default_orient
        length = self._default_length
        radius = self._default_radius
        parent_item_index = self.get_parent_item_index()

        logging.debug("side: '{}'".format(side))
        logging.debug("limb_name: '{}'".format(limb_name))
        logging.debug("segments: '{}'".format(segments))
        logging.debug("offset: '{}'".format(offset))
        logging.debug("graph_offset: '{}'".format(graph_offset))
        logging.debug("orient: '{}'".format(orient))
        logging.debug("length: '{}'".format(length))
        logging.debug("radius: '{}'".format(radius))
        logging.debug("parent_item_index: '{}'".format(parent_item_index))

        parent_item = None
        if self._parent:
            parent_items = self._parent._template_config[item_type]
            if parent_items:
                if parent_item_index == -1:
                    # default, using last
                    parent_item = parent_items[parent_item_index]
                elif parent_item_index > -1:
                    logging.debug(
                        "len(parent_items) '{}', parent_item_index-1 '{}'"
                        .format(len(parent_items), parent_item_index - 1))
                    # default, using last
                    parent_item = parent_items[parent_item_index - 1]

        items = []
        if item_type == 'guides':
            items = self.builder.create_guides(
                side, limb_name, segments, offset, orient, length, radius,
                parent_item)
        elif item_type == 'joints':
            items = self.builder.create_joints(
                side, limb_name, segments, offset, orient, length, radius,
                parent_item)
        elif item_type == 'groups':
            items = self.builder.create_groups(
                side, limb_name, segments, offset, orient, length, radius,
                parent_item)
        elif item_type == 'controllers':
            items = self.builder.create_controllers(
                side, limb_name, segments, offset, orient, length, radius,
                parent_item)
        elif item_type == 'graph':
            items = self.graph_tools.create_limb_graph(
                side, limb_name, segments, graph_offset, size, parent_item)

        if not items:
            raise RuntimeError(
                "No item were created for {}."
                .format(self.get_limb_name))

        self._template_config[item_type] = items
        logging.debug(
            "self._template_config[{}]: '{}'\n"
            .format(item_type, self._template_config[item_type]))

        for child in self._children:
            child._create_items(item_type)

    def create_guides(self):
        """Create a guides chain for the limb."""
        self._create_items('guides')

    # def create_graph(self):
    #     self._create_items('graph')

    def create_joints(self):
        """Create a joints chain for the limb."""
        self._create_items('joints')

    def create_groups(self):
        """Create groups for the limb."""
        self._create_items('groups')

    def create_controllers(self):
        """Create controllers."""
        self._create_items('controllers')

    def get_graph_position(self):
        return [0, 0]

    def autorig_guides(self):
        """Rig the guides."""
        logging.debug('autorig_guides...')
        pass


# Abstract limbs
class SidedLimb(Limb):
    def __init__(self, parent):
        self._default_side = 'l'
        self._default_color = 'blue'
        super(SidedLimb, self).__init__(parent)
