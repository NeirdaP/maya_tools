from supa.tools.lib.py_tools.rigging import selection_sets


class SelectionSets(selection_sets.SelectionSets):
    """
    SubClassed variation of regular SelectionSets adapted to Supercell rigs.
    """

    def __init__(self, *args, **kwargs):
        super(SelectionSets, self).__init__(*args, **kwargs)
        self._sided = ('arm', 'leg', 'head', 'facial')
        self._sides = ('Md', 'Lf', 'Rt')
        self._suffixes = ('Ctrl', 'anim')
        self._patterns_dict = {
            'arm': (
                'clavicle',
                'arm',
                'wrist',
                'hand',
                'thumb',
                'index',
                'middle',
                'ring',
                'pinky',
            ),
            'leg': ('leg', 'ankle'),
            'spine': ('lowerBody', 'midBody', 'upperBody'),
            'head': ('lowerNeck', 'midNeck', 'upperNeck', 'head', 'ear'),
            'cloth': ('Belt', 'Cape', 'loin'),
            'facial': (
                'cheek', 'eye', 'lid', 'mouth', 'mustache', 'nostril', 'tear',
                'lowerLid', 'upperLid',
                'lowerLip', 'upperLip',
                'beard', 'brow'),
        }
