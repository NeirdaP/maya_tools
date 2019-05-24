from supa.tools.lib.py_tools.automonk import builder
from supa.tools.lib.py_tools.generic_tools import parentable_object
import logging

reload(parentable_object)


def create_limb(limb_type, parent):
    global _MEMBER_TYPES
    LimbType = _MEMBER_TYPES[limb_type]
    return LimbType(parent)


class Limb(parentable_object.ParentableObject):
    '''
    Class that defines the most basic limb
    '''
    @classmethod
    def limb_type(cls):
        return cls.__name__

    def __init__(self, parent):
        super(Limb, self).__init__(parent=parent)
        self._global_index = 0
        self.builder = builder.Builder()
        self.debug = 0

        # List of children limbs (empty list if none)
        # self._children = []
        # name of parent limb
        # self._parent = parent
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

        # if self != self._root:
        self._root.finalize(self)

        logger = logging.getLogger('__init__')
        logger.debug(
            'global index {}: {}'.format(self.limb_type(), self._global_index))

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

        # self._init_limb()

    # Private Methods #########################################################
    def _init_logger(self, function_name):
        # Logger setup
        logger = logging.getLogger(
            '{}.{}'.format(self.__class__, function_name))

        logger.setLevel(logging.INFO)

        return logger

    def _init_limb(self):
        # Init Attributes
        self.set_graph_offset(self._default_graph_offset)
        self.set_segments(self._default_segments)
        self.set_offset(self._default_offset)
        self.set_radius(self._default_radius)
        self.set_color(self._default_color)

        # Send the information that a new limb has been created to
        # the observers
        # self._inherit_callbacks()
        # self.dispatch()

    # def get_parent(self):
    #     return self._parent

    # def reparent(self, parent):
    #     logger = logging.getLogger('reparent')
    #     logger.setLevel(logging.DEBUG)
    #     logger.debug('self._parent: {}'.format(self._parent))
    #     logger.debug('parent: {}'.format(parent))

    #     if parent is not None:
    #         self._parent = parent
    #         self._root = self._parent._root
    #         self._parent.add_child(self)
    #         # for i in range(0, (self._parent.depth() + 1)):
    #         #     self._default_radius *= 0.85
    #         # self.dispatch()
    #         return True
    #     else:
    #         return False

    # def _add_child(self, child):
    #     self._children.append(child)

    # def _inherit_callbacks(self):
    #     logger = logging.getLogger('_inherit_callbacks')
    #     # logger.setLevel(logging.DEBUG)

    #     logger.debug(
    #         "Inheriting callbacks from parent '{}'...".format(self._parent))
    #     if self._parent:
    #         self._callbacks = list(self._parent._callbacks)

    #     if self._callbacks:
    #         logger.debug("self._callbacks:")
    #         for callback in self._callbacks:
    #             logger.debug(
    #                 "  - {}...".format(callback))

    # def _add_children_limbs(self, limbs_by_type):
    #     logger = logging.getLogger('_add_children_limbs')

    #     for child in self._children:
    #         key = child.limb_type()
    #         if key in limbs_by_type:
    #             limbs_by_type[key].append(child)
    #         else:
    #             limbs_by_type[key] = [child]
    #         logger.debug('ls: {}'.format(limbs_by_type[child.limb_type()]))

    #         child._add_children_limbs(limbs_by_type=limbs_by_type)

    def _set_nice_name(self, nice_name):
        self._nice_name = nice_name

    # Config
    def _get_config(self):
        logger = logging.getLogger('_get_config')
        logger.debug(
            "Getting config from '{}': '{}'..."
            .format(self.limb_type(), self.name))

        config = self._limbs_config
        logger.debug('config : {}'.format(config))
        return config

    def _apply_config(self, config):
        logger = logging.getLogger('_apply_config')
        indent = (self.depth() + 1) * (' ' * 4)
        logger.debug(
            "Applying config on '{}': '{}'..."
            .format(self.limb_type(), self.name))
        logger.debug('{}config : {}'.format(indent, config))

        self._limbs_config = config
        logger.debug('self._limbs_config : {}'.format(self._limbs_config))

    # Public Methods ##########################################################
    def name(self):
        return self.__class__.__name__

    def get_limb_name(self):
        limb_type = self.limb_type().lower()
        limb_name = limb_type
        if self._nice_name:
            limb_name = self._nice_name

        if 'side' in self._limbs_config and self._limbs_config['side'] != '':
            limb_name = '_'.join([self._side, limb_type])

        return limb_name

    # def add_subscriber(self, subscriber, callback=None):
    #     logger = logging.getLogger('add_subscriber')
    #     # logger.setLevel(logging.DEBUG)
    #     if callback is None:
    #         callback = getattr(subscriber, 'update')

    #     logger.debug('Adding {}...'.format(subscriber))
    #     self._callbacks.append(callback)

    #     if self._children:
    #         logger.debug(
    #             "Now adding subscriber '{}' to children...".format(subscriber))
    #         for child in self._children:
    #             child.add_subscriber(subscriber)

    # def add_pos_change_event(self, observer):
    #     logger = logging.getLogger('remove_observer')
    #     self._position_changed_events.append(observer)
    #     logger.debug("Added pos_change_event {} to {}.".format(observer, self))

    #     logger.debug("Now adding to children...")
    #     for child in self._children:
    #         child.add_observer(self, observer)

    # def remove_pos_change_event(self, observer):
    #     logger = logging.getLogger('remove_observer')
    #     self._position_changed_events.remove(observer)
    #     logger.debug(
    #         "Removed pos_change_event {} from {}.".format(observer, self))

    #     logger.debug("Now removing from children...")
    #     for child in self._children:
    #         child.remove_observer(self, observer)

    def depth(self):
        return self._parent.depth() + 1

    def path(self):
        return self._parent.path() + '/' + self.name()

    # def pprint(self):
    #     lines = []
    #     print '\n'.join(self.pformat(lines))

    # def pformat(self, lines):
    #     lines.append(self.depth() * '  ' + self.name())
    #     for c in self._children:
    #         c.pformat(lines)

    # Side
    def set_side(self, side=''):
        self._limbs_config['side'] = side

    def get_side(self):
        return self._limbs_config.get('side', self._default_side)

    # Segments
    def set_segments(self, segments=1):
        logger = logging.getLogger('set_segments')
        logger.setLevel(logging.DEBUG)
        logger.debug('Setting segments to {}'.format(segments))
        self._limbs_config['segments'] = segments
        logger.debug('Segments are now set to: {}'.format(self.get_segments()))
        # self.dispatch()

    def get_segments(self):
        logger = logging.getLogger('get_segments')
        # logger.setLevel(logging.DEBUG)
        segments = self._limbs_config.get('segments', self._default_segments)
        logger.debug('segments: {}'.format(segments))
        return segments

    def set_color(self, color):
        logger = logging.getLogger('set_color')
        logger.debug('Setting color: {}'.format(color))
        self._template_config['color'] = color

    def get_color(self):
        logger = logging.getLogger('get_color')
        logger.setLevel(logging.INFO)
        color = self._limbs_config.get('color', self._default_color)
        logger.debug('color: {}'.format(color))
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
        logger = logging.getLogger('set_parent_item_index')
        segments = self.get_segments()
        if parent_item_index == 0:
            logger.debug("Error: parent_item_index Can't be '0'")
        elif parent_item_index < -1:
            logger.debug("Error: parent_item_index Can't be inferior to '-1'")
        elif parent_item_index > segments:
            logger.debug(
                "Error: parent_item_index Can't be superior to '{}'"
                .format(segments))

        self._limbs_config['parent_item_index'] = parent_item_index

    def get_parent_item_index(self):                               # get orient
        return self._limbs_config.get(
            'parent_item_index', self._default_parent_item_index)

    # def to_dict(self):
    #     limb_dict = {}
    #     config_dict = {}
    #     limb_dict[self.limb_type()] = config_dict
    #     config_dict['instance'] = self
    #     config_dict['config'] = self._get_config()
    #     children_dict = {}
    #     config_dict['children'] = children_dict
    #     for child in self._children:
    #         children_dict[child.limb_type()] = child.to_dict()
    #     return config_dict

    def apply_dict(self, d):
        logger = logging.getLogger('apply_dict')
        logger.debug(
            "Applying dict on '{}': '{}'..."
            .format(self.depth() * '    ', self.limb_type(), self.name))
        logger.debug('d: {}'.format(d))
        config = d.get('config', {})
        logger.debug("config: '{}'".format(config))
        self._apply_config(config)
        children_d = d.get('children', {})
        for child_limb_type, child_d in children_d.items():
            child = create_limb(child_limb_type, self)
            child.apply_dict(child_d)

    def _create_items(self, item_type):
        '''
        Create multiple sort of items like guides, joints, controllers, etc...
        '''
        logger = logging.getLogger('_create_items')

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

        logger.debug("side: '{}'".format(side))
        logger.debug("limb_name: '{}'".format(limb_name))
        logger.debug("segments: '{}'".format(segments))
        logger.debug("offset: '{}'".format(offset))
        logger.debug("graph_offset: '{}'".format(graph_offset))
        logger.debug("orient: '{}'".format(orient))
        logger.debug("length: '{}'".format(length))
        logger.debug("radius: '{}'".format(radius))
        logger.debug("parent_item_index: '{}'".format(parent_item_index))

        parent_item = None
        if self._parent:
            parent_items = self._parent._template_config[item_type]
            if parent_items:
                if parent_item_index == -1:
                    # default, using last
                    parent_item = parent_items[parent_item_index]
                elif parent_item_index > -1:
                    logger.debug(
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
        logger.debug(
            "self._template_config[{}]: '{}'\n"
            .format(item_type, self._template_config[item_type]))

        for child in self._children:
            child._create_items(item_type)

    def create_guides(self):
        '''
        Create a guides chain for the limb
        '''
        self._create_items('guides')

    def create_graph(self):
        self._create_items('graph')

    def create_joints(self):
        '''
        Create a joints chain for the limb
        '''
        self._create_items('joints')

    def create_groups(self):
        '''
        Create groups for the limb
        '''
        self._create_items('groups')

    def create_controllers(self):
        '''
        Create controllers
        '''
        self._create_items('controllers')

    def get_graph_position(self):
        return [0, 0]

    def autorig_guides(self):
        '''
        Rig the guides
        '''
        logger = logging.getLogger('autorig_guides')
        logger.debug('autorig_guides...')

    # def dispatch(self):
    #     logger = logging.getLogger('dispatch')
    #     logger.debug(
    #         '{} callback to run in self._callbacks'
    #         .format(len(self._callbacks)))
    #     for callback in self._callbacks:
    #         logger.debug('Callback: {}...'.format(callback))
    #         limb_name = self.get_limb_name()
    #         limb_instance = self
    #         segments = self.get_segments()
    #         color = self.get_color()

    #         callback(limb_name, limb_instance, segments, color)
