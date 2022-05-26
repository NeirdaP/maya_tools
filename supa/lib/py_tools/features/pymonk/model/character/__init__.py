# from .limbs.limb import limb_loc
# from smks_core.logging import LOGGER
#
#
# class Character(object):
#     def __init__(self, name):
#         super(Character, self).__init__()
#         # Initialize Character
#         # self._builder = None
#         # self._char_loc = char_loc.create_new_char_loc(name)
#
#         self._name = name
#
#         # Initialize Root Limb
#         self._root_loc = limb_loc.get_root_loc(name)
#
#         LOGGER.info('self.root_loc: {}'.format(self.root_loc))
#
#         # self._root = Root(self)
#
#     @property
#     def name(self):
#         return self._name
#
#     @property
#     def root_loc(self):
#         return self._root_loc
#
#     @property
#     def root(self):
#         return self._root
#
#     # @property
#     # def char_loc(self):
#     #     return self._char_loc
#
#     def get_char_graph_dict(self):
#         return self.root.get_graph_dict()
