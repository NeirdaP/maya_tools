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

        self._default_radius = 2

        # for every limb except root (that has no parent),
        # add the current limb as child of its parent limb
        if parent is not None:
            self._parent = parent
            self._root = self.parent.root
            # self._parent.add_child(self)
            logging.info('self.parent: {}'.format(self.parent))
            logging.info('self.parent.depth: {}'.format(self.parent.depth))
            # for i in range(0, (self.parent.depth + 1)):
            #     self._default_radius *= 0.85
        else:
            self._root = self

        self._global_index = 0
        self.builder = builder.Builder()

        self._increment = 0
        self._nice_name = ''
        self._subscribers = []
        self._callbacks = []
        self._position_changed_events = []

        self.root.finalize(self)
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
        pass

    # Config
    def _get_config(self):
        return self._limbs_config

    def _apply_config(self, config):
        indent = (self.depth + 1) * (' ' * 4)
        logging.debug(
            "Applying config on '{}': '{}'..."
            .format(self.get_type(), self.name))
        logging.debug('{}config : {}'.format(indent, config))

        self._limbs_config = config
        logging.debug('self._limbs_config : {}'.format(self._limbs_config))

    # Properties ##########################################################
    @property
    def root(self):
        return self._root

    @property
    def nice_name(self):
        return self._nice_name

    @nice_name.setter
    def nice_name(self, new_name):
        self._nice_name = new_name

    @property
    def limb_name(self):
        limb_type = self.get_type().lower()
        if self._nice_name:
            return self._nice_name
        elif 'side' in self._limbs_config and self._limbs_config['side'] != '':
            return '_'.join([self._side, limb_type])
        else:
            return limb_type

    @property
    def name(self):
        return self.__class__.__name__

    @property
    def path(self):
        return self._parent.path + '/' + self.name

    # Side
    @property
    def side(self):
        return self._limbs_config.get('side', self._default_side)

    @side.setter
    def side(self, side):
        self._limbs_config['side'] = side

    # Segments
    @property
    def segments(self):
        return self._limbs_config.get('segments', self._default_segments)

    @segments.setter
    def segments(self, segments):
        if not segments > 0:
            logging.warning('Given segments value: {}'.format(segments))
            raise ValueError('Segments should be strictly positive.')
        logging.debug('Setting segments to {}'.format(segments))
        self._limbs_config['segments'] = segments
        logging.debug('Segments are now set to: {}'.format(self.segments))

    @property
    def color(self):
        self._color = self._limbs_config.get('color', self._default_color)
        logging.debug('self._color: {}'.format(self._color))
        return self._color

    @color.setter
    def color(self, new_color):
        logging.debug('Setting new_color: {}'.format(new_color))
        self._template_config['color'] = new_color

    @property
    def parent(self):
        return self._parent

    # Default Orient
    @property
    def default_orient(self):
        return self._default_orient

    @default_orient.setter
    def default_orient(self, orient=[0, 0, 0]):
        self._default_orient = orient

    @property
    def default_offset(self):
        return self._default_offset

    @default_offset.setter
    def default_offset(self, offset=[0, 0, 0]):
        self._default_offset = offset

    # Offset
    @property
    def offset(self):
        return self._template_config.get('offset', self._default_offset)

    @offset.setter
    def set_offset(self, offset=[0, 0, 0]):
        self._template_config['offset'] = offset

    # Graph Size
    @property
    def graph_size(self):
        return self._template_config.get(
            'graph_size', self._default_graph_size)

    # Graph Offset
    @property
    def graph_offset(self):
        return self._template_config.get(
            'graph_offset', self._default_graph_offset)

    @graph_offset.setter
    def graph_offset(self, offset):
        self._template_config['graph_offset'] = offset

    # Guides
    @property
    def guides(self):
        return self._template_config.get('guides', [])

    @guides.setter
    def guides(self, guides=[]):
        self._template_config['guides'] = guides

    # Joints
    @property
    def joints(self):
        return self._template_config.get('joints', [])

    @joints.setter
    def joints(self, joints=[]):
        self._template_config['joints'] = joints

    # Controllers
    @property
    def controllers(self):
        return self._template_config.get(
            'controllers', self._default_controllers)

    @controllers.setter
    def controllers(self, controllers=[]):
        self._template_config['controllers'] = controllers

    # Radius
    @property
    def radius(self):
        return self._template_config.get('radius', self._default_radius)

    @radius.setter
    def set_radius(self, radius=1.0):                   # set radius
        self._template_config['radius'] = radius

    # Public Methods ##########################################################
    # set root transforms
    def set_guides_xform(self, guides_xforms=[]):
        guides = self.get_guides()
        for guide, xforms in zip(guides, guides_xforms):
            self.builder.apply_translates(
                guide, xforms.get('translates', [0, ] * 3))
            self.builder.apply_rotates(
                guide, xforms.get('rotates', [0, ] * 3))
            self.builder.apply_scales(
                guide, xforms.get('scales', [1, ] * 3))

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
        if parent_item_index == 0:
            logging.debug("Error: parent_item_index Can't be '0'")
        elif parent_item_index < -1:
            logging.debug("Error: parent_item_index Can't be inferior to '-1'")
        elif parent_item_index > self.segments:
            logging.debug(
                "Error: parent_item_index Can't be superior to '{}'"
                .format(self.segments))

        self._limbs_config['parent_item_index'] = parent_item_index

    def get_parent_item_index(self):                               # get orient
        return self._limbs_config.get(
            'parent_item_index', self._default_parent_item_index)

    def apply_dict(self, d):
        logging.debug(
            "Applying dict on '{}': '{}'..."
            .format(self.depth * '    ', self.get_type(), self.name))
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
