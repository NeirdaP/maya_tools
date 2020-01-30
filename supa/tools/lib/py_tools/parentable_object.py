import logging
import pprint
import copy

SPACE = ' ' * 4


class ParentableObject(object):
    @classmethod
    def _get_type(cls):
        return cls.__name__

    def __init__(self, parent=None):
        super(ParentableObject, self).__init__()

        logging.debug("Initializing ParentableObject {}".format(self))
        logging.debug("parent: {}".format(parent))

        self._parent = None
        self._root = None
        self._children = []
        self._depth = 0
        self._instance = self
        self._type = self._get_type()
        self._path = ''
        self._config = {}

        self.set_parent(parent)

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
    def path(self):
        self._path = '{} | {}'.format(self.parent.path, self.type)
        return self._path

    def set_parent(self, parent):
        """Set object's new parent."""

        # First check if a previous parent existed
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

    def add_child(self, child):
        """Add a new child to the object."""
        self._children.append(child)

        logging.debug("{} children are now:")
        for child in self._children:
            logging.debug("{}- {}".format(SPACE, child))

    def remove_child(self, child):
        """Remove a child from object's children list."""
        if child not in self._children:
            logging.error(
                "Specified child '{}' is not a declared child of '{}' and thus"
                " cannot be removed from it's children list".format(child))
            return False

        logging.debug(
            "Removing child '{}' from self._children...".format(child))
        self._children.remove(child)
        # child.set_parent(None)
        return True

    def d_space(self, indent):
        return (SPACE * self.depth) + (SPACE * indent)

    @property
    def config(self):
        """Return a config dict containing all the object's children."""
        limb_dict = copy.deepcopy(self._config)
        limb_dict['instance'] = self
        children_config_list = []
        logging.debug('{}children:'.format(self.d_space(0)))
        for child in self.children:
            logging.debug('{}- {}'.format(self.d_space(1), child))
            child_instance = child.instance
            logging.debug('{}child_instance: {}'.format(
                self.d_space(3), child_instance))
            children_config_list.append(child_instance.config)
        limb_dict['children'] = children_config_list
        limb_dict['type'] = self.type
        return limb_dict

    # @config.setter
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
                    child_instance = eval(child_type + '()')
                    logging.debug('{}child_instance: {}'.format(
                        self.d_space(5), child_instance))
                    logging.debug('{}self: {}'.format(
                        self.d_space(5), self))
                    child_instance.set_parent(self)
                    child_instance.set_config(child_config)
            elif param in param_exceptions or param not in self._config:
                logging.debug("{}ignoring parameter '{}'".format(
                    self.d_space(4), param))
            else:
                logging.debug("{}copying parameter '{}'".format(
                    self.d_space(4), param))
                self._config[param] = config[param]

    def print_config(self):
        balise = '-' * 80
        print('{}\n{}: {}\n\nConfig:\n'.format(balise, self.type, self))
        pprint.pprint(self.config)
        print('{}\n'.format(balise))


# Unit Tests ##################################################################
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
