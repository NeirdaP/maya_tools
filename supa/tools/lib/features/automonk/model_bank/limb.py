import logging
from supa.tools.lib.py_tools import parentable_object
from . import lib

print '(module) {}'.format(__name__)


def create_limb(limb_type, parent):
    LimbType = lib.LIMB_TYPES.get(limb_type)
    return LimbType(parent)


class Limb(parentable_object.ParentableObject):
    """Class that defines the most basic limb."""

    def __init__(self, parent):
        super(Limb, self).__init__(parent=parent)

        self._default_radius = 2
        self._global_index = 0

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

#  __   __              ___  ___           ___ ___       __   __   __
# |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
# |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
#
    def _init_limb(self):
        pass

#  __   __   __   __   ___  __  ___    ___  __
# |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
# |    |  \ \__/ |    |___ |  \  |  | |___ .__/
#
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

    @property
    def offset(self):
        return self._template_config.get('offset', self._default_offset)

    @offset.setter
    def set_offset(self, offset=[0, 0, 0]):
        self._template_config['offset'] = offset

    @property
    def graph_size(self):
        return self._template_config.get(
            'graph_size', self._default_graph_size)

    @property
    def graph_offset(self):
        return self._template_config.get(
            'graph_offset', self._default_graph_offset)

    @graph_offset.setter
    def graph_offset(self, offset):
        self._template_config['graph_offset'] = offset

    @property
    def guides(self):
        return self._template_config.get('guides', [])

    @guides.setter
    def guides(self, guides=[]):
        self._template_config['guides'] = guides

    @property
    def joints(self):
        return self._template_config.get('joints', [])

    @joints.setter
    def joints(self, joints=[]):
        self._template_config['joints'] = joints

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

#  __        __          __            ___ ___       __   __   __
# |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
# |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
#
    def delete(self):
        for child in self.children:
            child.delete()
        logging.info('Deleting {} ({})...'.format(self, self.name))
        self.root.delete_descendant(self.global_index)
        self.parent.remove_child(self)
        del(self)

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
                    child_instance.set_config(child_config)
            elif param in param_exceptions or param not in self._config:
                logging.debug("{}ignoring parameter '{}'".format(
                    self.d_space(4), param))
            else:
                logging.debug("{}copying parameter '{}'".format(
                    self.d_space(4), param))
                self._config[param] = config[param]


class SidedLimb(Limb):
    def __init__(self, parent):
        super(SidedLimb, self).__init__(parent)
        self._default_side = 'l'
        self._default_color = 'blue'
