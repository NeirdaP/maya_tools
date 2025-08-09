from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
import pprint
import copy


class HierarchyError(Exception):
    def __init__(self, message):
        super(HierarchyError, self).__init__(message)


class ParentableObject(object):
    @classmethod
    def _get_type(cls):
        return cls.__name__

    def __init__(self, parent=None):
        super(ParentableObject, self).__init__()

        LOGGER.debug("Initializing ParentableObject {}".format(self))
        LOGGER.debug("parent: {}".format(parent))

        self._ancestors = []
        self._parent = None
        self._root = None
        self._children = []
        self._depth = 0
        self._instance = self
        self._type = self._get_type()
        self._path = ''
        self._config = {}

        self.set_parent(parent)

#  __   __   __   __   ___  __  ___    ___  __
# |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
# |    |  \ \__/ |    |___ |  \  |  | |___ .__/
#
    @property
    def instance(self):
        return self

    @property
    def type(self):
        return self._type

    @property
    def root(self):
        return self._root

    # @root.setter
    # def root(self, root):
    #     self._root = root

    @property
    def parent(self):
        return self._parent

    @property
    def name(self):
        return self.type.lower()

    @property
    def path(self):
        self._path = '{} | {}'.format(self.parent.path, self.name)
        return self._path

    @property
    def ancestors(self):
        return self._get_ancestors([])

    def _get_ancestors(self, ancestors_list=[]):
        if self is self.root:
            LOGGER.debug(
                '{}Self {} is root: Returning ancestors_list'.format(
                    self.d_space(1), self.name))
            # pprint.pprint(ancestors_list)
            return ancestors_list
        else:
            ancestors_list.append(self.parent)
            LOGGER.debug('{}Adding {} to ancestors_list'.format(
                self.d_space(1), self.name))
            return self.parent._get_ancestors(
                ancestors_list=ancestors_list)

    def set_parent(self, parent):
        """Set object's new parent."""

        # Raise an error if current_limb is an ancestor of new parent.
        if parent:
            if self in parent.ancestors:
                raise HierarchyError(
                    "Ancestors cannot be parented to their descendants."
                    .format(self.name, parent.name))

        # Raise an error if current parent is the same as new parent
        if self.parent and parent is self.parent:
            raise HierarchyError(
                "{} is already {}'s parent.".format(
                    self.parent.name, self.name))

        # Then check if a previous parent existed
        # Very important in order to notify it that it looses a child!
        if self._parent:
            self.parent.remove_child(self)

        # Update new current parent name
        self._parent = parent

        if self.parent is None:
            # If new parent is 'None', then current limb becomes a root
            self._root = self
        else:
            # Otherwise:
            # - Update current root with new parent's root
            self._root = self.parent.root
            # - Add current limb as a new child of new parent
            self.parent.add_child(self)

    @property
    def children(self):
        """Return object's direct children."""
        return self._children

    @property
    def depth(self):
        if self.parent:
            return self.parent._depth + 1
        else:
            return 0

    @property
    def config(self):
        """Return a config dict containing all the object's children."""
        limb_dict = copy.deepcopy(self._config)
        limb_dict['instance'] = self
        children_config_list = []
        LOGGER.debug('{}children:'.format(self.d_space(0)))
        for child in self.children:
            LOGGER.debug('{}- {}'.format(self.d_space(1), child))
            child_instance = child.instance
            LOGGER.debug('{}child_instance: {}'.format(
                self.d_space(3), child_instance))
            children_config_list.append(child_instance.config)
        limb_dict['children'] = children_config_list
        limb_dict['type'] = self.type
        return limb_dict

#  __        __          __            ___ ___       __   __   __
# |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
# |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
#
    def add_child(self, child):
        """Add a new child to the object."""
        self._children.append(child)

        LOGGER.debug("{} children are now:")
        for child in self._children:
            LOGGER.debug("{}- {}".format(SPACE, child))

    def remove_child(self, child):
        """Remove a child from object's children list."""
        if child not in self._children:
            raise HierarchyError(
                "Specified child '{}' is not a declared child of '{}' and thus"
                " cannot be removed from it's children list".format(child))

        LOGGER.debug(
            "Removing child '{}' from {}._children...".format(
                child, self.name))
        self._children.remove(child)
        # child.set_parent(None)

    def delete(self):
        LOGGER.debug('Deleting {} ({})...'.format(self, self.name))
        self.parent.remove_child(self)
        del(self)

    def d_space(self, indent):
        return (SPACE * self.depth) + (SPACE * indent)

    def set_config(self, config):
        param_exceptions = ()
        LOGGER.debug('{}config: {}'.format(
            self.d_space(2), config))
        for param, value in config.items():
            LOGGER.debug('{}param: {}'.format(self.d_space(3), param))
            if param == 'children':
                LOGGER.debug('{}value: {}'.format(self.d_space(4), value))
                for child_config in value:
                    child_type = child_config.get('type')
                    child_instance = eval(child_type + '()')
                    LOGGER.debug('{}child_instance: {}'.format(
                        self.d_space(5), child_instance))
                    LOGGER.debug('{}self: {}'.format(
                        self.d_space(5), self))
                    child_instance.set_parent(self)
                    child_instance.set_config(child_config)
            elif param in param_exceptions or param not in self._config:
                LOGGER.debug("{}ignoring parameter '{}'".format(
                    self.d_space(4), param))
            else:
                LOGGER.debug("{}copying parameter '{}'".format(
                    self.d_space(4), param))
                self._config[param] = config[param]

    def print_config(self):
        balise = '-' * 80
        print(('{}\n{}: {}\n\nConfig:\n'.format(balise, self.type, self)))
        pprint.pprint(self.config)
        print(('{}\n'.format(balise)))


#             ___    ___  ___  __  ___  __
# |  | |\ | |  |      |  |__  /__`  |  /__`
# \__/ | \| |  |      |  |___ .__/  |  .__/
#
def set_config_test():
    # import pprint
    import traceback

    try:
        my_obj = ParentableObject(None)
        my_child = ParentableObject(my_obj)
        my_gran_child = ParentableObject(my_child)

        new_obj = ParentableObject(None)
        my_dict = my_obj.config
        new_obj.set_config(my_dict)

        my_obj.print_config()
        new_obj.print_config()
    except Exception:
        traceback.print_exc()
