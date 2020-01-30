import logging
from supa.tools.lib.py_tools import parentable_object
from . import lib

print '(module) {}'.format(__name__)


def create_limb(limb_type, parent):
    LimbType = lib.LIMB_TYPES.get(limb_type)
    return LimbType(parent)


class Limb(parentable_object.ParentableObject):
    """Class that defines the most basic limb."""

    # def __str__(self):
    #     return str('<{}>'.format(self.__class__.__name__))

    def __init__(self, parent):
        super(Limb, self).__init__(parent=parent)

        self._default_radius = 2

        # for every limb except root (that has no parent),
        # add the current limb as child of its parent limb
        # if parent is not None:
        #     self._parent = parent
        #     self._root = self.parent.root
        #     # self._parent.add_child(self)
        #     logging.debug('self.parent: {}'.format(self.parent))
        #     logging.debug('self.parent.depth: {}'.format(self.parent.depth))
        #     # for i in range(0, (self.parent.depth + 1)):
        #     #     self._default_radius *= 0.85
        # else:
        #     self._root = self

        self._global_index = 0
        # self.builder = builder.Builder()

        self._name = ''
        self._side = ''
        self._nice_name = ''
        self._subscribers = []
        self._callbacks = []
        self._position_changed_events = []

        self.root.finalize(self)
        logging.debug(
            'global index {}: {}'.format(self.type, self.global_index))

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

    # Properties ##########################################################
    @property
    def global_index(self):
        return self._global_index

    @property
    def increment(self):
        return self.root.get_increment(
            limb_type=self.type, global_index=self.global_index)

    @property
    def nice_name(self):
        return '{}{}'.format(self.name, self.increment)

    @nice_name.setter
    def nice_name(self, new_name):
        self._nice_name = new_name

    # Side
    @property
    def side(self):
        return self._limbs_config.get('side', self._default_side)

    @side.setter
    def side(self, side):
        self._limbs_config['side'] = side

    @property
    def name(self):
        self._name = self.type.lower()
        if self.increment > 0:
            self._name += str(self.increment)

        if self.side:
            self._name = '_'.join([self.side, self._name])
        return self._name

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

    def get_parent_item_of_type(self, item_type):
        parent_item = None
        if self._parent:
            parent_item_index = self.get_parent_item_index()
            logging.debug("parent_item_index: '{}'".format(parent_item_index))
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
        return parent_item

    # Public Methods ##########################################################
    # set root transforms
    # def set_guides_xform(self, guides_xforms=[]):
    #     guides = self.get_guides()
    #     for guide, xforms in zip(guides, guides_xforms):
    #         self.builder.apply_translates(
    #             guide, xforms.get('translates', [0, ] * 3))
    #         self.builder.apply_rotates(
    #             guide, xforms.get('rotates', [0, ] * 3))
    #         self.builder.apply_scales(
    #             guide, xforms.get('scales', [1, ] * 3))

    # # get root transforms
    # def get_guides_xform(self):
    #     guides = self.get_guides()
    #     guides_xforms = {}
    #     for guide in guides:
    #         guides_xforms['translates'] = self.builder.get_translates(guide)
    #         guides_xforms['rotates'] = self.builder.get_rotates(guide)
    #         guides_xforms['scales'] = self.builder.get_scales(guide)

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

    # def _create_items(self, item_type):
    #     """
    #     Create multiple sort of items like guides, joints, controllers, etc...
    #     """
    #     logging.debug("self.side: '{}'".format(self.side))
    #     logging.debug("self.name: '{}'".format(self.name))
    #     logging.debug("self.segments: '{}'".format(self.segments))
    #     logging.debug("self.offset: '{}'".format(self.offset))
    #     logging.debug("self.graph_offset: '{}'".format(self.graph_offset))
    #     logging.debug("self.orient: '{}'".format(self.orient))
    #     logging.debug("self.length: '{}'".format(self.length))
    #     logging.debug("self.radius: '{}'".format(self.radius))

    #     items = []
    #     args_list = (
    #         self.side,
    #         self.name,
    #         self.segments,
    #         self.offset,
    #         self.orient,
    #         self.length,
    #         self.radius,
    #         self.parent_item
    #     )
    #     if item_type == 'guides':
    #         items = self.builder.create_guides(args_list)
    #     elif item_type == 'joints':
    #         items = self.builder.create_joints(args_list)
    #     elif item_type == 'groups':
    #         items = self.builder.create_groups(args_list)
    #     elif item_type == 'controllers':
    #         items = self.builder.create_controllers(args_list)
    #     elif item_type == 'graph':
    #         items = self.graph_tools.create_limb_graph(args_list)

    #     if not items:
    #         raise RuntimeError(
    #             "No item were created for {}."
    #             .format(self.get_limb_name))

    #     self._template_config[item_type] = items
    #     logging.debug(
    #         "self._template_config[{}]: '{}'\n"
    #         .format(item_type, self._template_config[item_type]))

    #     for child in self._children:
    #         child._create_items(item_type)

    # def create_guides(self):
    #     """Create a guides chain for the limb."""
    #     self._create_items('guides')

    # # def create_graph(self):
    # #     self._create_items('graph')

    # def create_joints(self):
    #     """Create a joints chain for the limb."""
    #     self._create_items('joints')

    # def create_groups(self):
    #     """Create groups for the limb."""
    #     self._create_items('groups')

    # def create_controllers(self):
    #     """Create controllers."""
    #     self._create_items('controllers')

    # def get_graph_position(self):
    #     return [0, 0]

    # def autorig_guides(self):
    #     """Rig the guides."""
    #     logging.debug('autorig_guides...')
    #     pass

    def set_config(self, config):
        param_exceptions = ()
        logging.debug('{}config: {}'.format(
            self.d_space(2), config))
        for param, value in config.iteritems():
            logging.debug('{}param: {}'.format(self.d_space(3), param))
            if param == 'children':
                logging.debug('{}value: {}'.format(self.d_space(4), value))
                for child_config in value:
                    child_type = child_config.get('type')
                    child_instance = create_limb(child_type, self)
                    # child_instance = eval(child_type + '()')
                    # logging.debug('{}child_instance: {}'.format(
                    #     self.d_space(5), child_instance))
                    # logging.debug('{}self: {}'.format(
                    #     self.d_space(5), self))
                    # child_instance.set_parent(self)
                    child_instance.set_config(child_config)
            elif param in param_exceptions or param not in self._config:
                logging.debug("{}ignoring parameter '{}'".format(
                    self.d_space(4), param))
            else:
                logging.debug("{}copying parameter '{}'".format(
                    self.d_space(4), param))
                self._config[param] = config[param]


# Abstract limbs
class SidedLimb(Limb):
    def __init__(self, parent):
        super(SidedLimb, self).__init__(parent)
        self._default_side = 'l'
        self._default_color = 'blue'
