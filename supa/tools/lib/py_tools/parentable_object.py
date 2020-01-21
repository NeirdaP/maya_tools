import logging

SPACE = ' ' * 4


class ParentableObject(object):
    def __init__(self, parent=None):
        super(ParentableObject, self).__init__()

        logging.debug("Initializing ParentableObject {}".format(self))

        self._parent = None
        self._children = []
        self.data = None
        self._depth = 0

        if parent:
            self.set_parent(parent)

    def set_parent(self, parent):
        """Set object's new parent."""
        if not parent:
            self._parent = parent
            return True

        if self._parent:
            # If any parent was declared, start by removing self from the
            # previous parent's children list
            logging.info(
                "Removing child '{}' from self._parent '{}'...".format(
                    self, self._parent))
            self._parent.remove_child(self)
            logging.info(
                'self._parent._children: {}'.format(self._parent._children))

            logging.info("Setting self._parent to None")
            self._parent = None
            logging.info('self._parent: {}'.format(self._parent))

        # Make sure that self.parent is now empty
        if not self._parent:
            self._parent = parent
            self._parent.add_child(self)
        else:
            logging.error(
                "Object: '{}' already has a parent and cannot be illegally "
                "reparented".format(self))

    @property
    def parent(self):
        return self._parent

    @property
    def children(self):
        """Return object's direct children."""
        return self._children

    @property
    def depth(self):
        return self._parent._depth + 1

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

    def get_hierarchy_dict(self):
        """Return a hierarchy_dict containing all the object's children."""
        attributes_dict = {}

        # Children
        if self._children:
            children_list = []
            for child in self._children:
                children_list.append(child.get_hierarchy_dict())
            attributes_dict['children'] = children_list

        # Data
        if self.data:
            attributes_dict['data'] = self.data

        hierarchy_dict = {}
        hierarchy_dict[self] = attributes_dict
        return hierarchy_dict
