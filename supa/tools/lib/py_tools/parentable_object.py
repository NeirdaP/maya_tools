import logging

SPACE = ' ' * 4


class ParentableObject(object):
    def __init__(self, parent):
        super(ParentableObject, self).__init__()

        logger = logging.getLogger('__init__')
        logger.debug("Initializing ParentableObject {}".format(self))

        self._parent = None
        self._children = []
        self.data = None

        if parent:
            self.set_parent(parent)

    def set_parent(self, parent):
        '''
        Method that handles parenting of this object to another similar object
        '''
        logger = logging.getLogger('set_parent')
        logger.setLevel(logging.DEBUG)
        if not parent:
            self._parent = parent
            return True

        if self._parent:
            # If any parent was declared, start by removing self from the
            # previous parent's children list
            logger.debug(
                "Removing child '{}' from self._parent '{}'...".format(
                    self, self._parent))
            self._parent.remove_child(self)
            logger.debug(
                'self._parent._children: {}'.format(self._parent._children))

            logger.debug("Setting self._parent to None")
            self._parent = None
            logger.debug('self._parent: {}'.format(self._parent))

        # Make sure that self.parent is now empty
        if not self._parent:
            self._parent = parent
            self._parent.add_child(self)
        else:
            logger.error(
                "Object: '{}' already has a parent and cannot be illegally "
                "reparented".format(self))

    def add_child(self, child):
        '''
        Method that handles adding another child object to this object
        '''
        self._children.append(child)

        logger = logging.getLogger('add_child')
        logger.debug("{} children are now:")
        for child in self._children:
            logger.debug("{}- {}".format(SPACE, child))

    def remove_child(self, child):
        '''
        Method that removes a child object from this object's children list
        '''
        logger = logging.getLogger('remove_child')
        logger.setLevel(logging.DEBUG)

        if child not in self._children:
            logger.error(
                "Specified child '{}' is not a declared child of '{}' and thus"
                " cannot be removed from it's children list".format(child))
            return False

        logger.debug(
            "Removing child '{}' from self._children...".format(child))
        self._children.remove(child)
        # child.set_parent(None)
        return True

    def get_hierarchy_dict(self):
        '''
        Method that returns a hierarchy_dict including all the children
        '''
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
