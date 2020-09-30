"""Model."""


class EyeModel(object):
    """Store Eye Rigging data elements."""

    def __init__(self):
        """Constructor."""
        super(EyeModel, self).__init__()
        # Default values
        self.radius = 1.0
        self.side = 'left'
        self.eyeball_ratio = 0.97
        self.iris_out_depth = 1.3
        self.up_axis = (0, 1, 0)
        self.definition = 32

        #   ___   _    _
        #  / _ \ | |  | |
        # / /_\ \| |_ | |_  _ __  ___
        # |  _  || __|| __|| '__|/ __|
        # | | | || |_ | |_ | |   \__ \
        # \_| |_/ \__| \__||_|   |___/

        self.attr_settings = (
            (
                'eye',
                (
                    ('radius', ([0.01, None], self.radius)),
                ),
            ),
            (
                'eyeball', (
                    ('ratio', ([0.01, 1.0], self.eyeball_ratio)),
                    ('radius', ([0.01, None], self.radius)))
            ),
            (
                'iris', (
                    ('radius_dyn', ([None, None], self.radius)),
                    ('radius', ([0, 10], 3.3)),
                    ('in_depth', ([-5, 5], -.25)),
                    ('fade_length', ([0, 10], 3.3)),
                    ('out_depth_offset', ([0, 10], self.iris_out_depth)),
                    ('out_size_offset', ([0, 10], 0)),
                    ('h_scale', ([-10, 0], 0)),
                    ('v_scale', ([-10, 0], 0)))
            ),
            (
                'pupil', (
                    ('radius', ([0, 10], 3.3)),
                    ('depth', ([-5, 5], -5)),
                    ('h_scale', ([-10, 0], 0)),
                    ('v_scale', ([-10, 0], 0)))
            ),
            (
                'specular', (
                    ('sphere_radius', ([0.01, None], self.radius)),
                    ('radius', ([0, 10], 1)),
                    ('h_offset', ([-10, 10], 1)),
                    ('v_offset', ([-10, 10], 1)))
            ),
            (
                'helpersDisplay', ()
            )
        )
        self.attrs = {}

        #  _   _             _
        # | \ | |           | |
        # |  \| |  ___    __| |  ___  ___
        # | . ` | / _ \  / _` | / _ \/ __|
        # | |\  || (_) || (_| ||  __/\__ \
        # \_| \_/ \___/  \__,_| \___||___/

        self.global_groups = ['setup_grp', 'anim_grp']

        self.nodes = {}

    def update_node_settings(self):
        """Update the connection dict once all the node have been created."""
        self.node_settings = {
            'setRange':
            {
                'radius':
                (
                    (self.attrs['pupil']['depth'], '.valueX'),
                    ('.oldMinX', -5),
                    ('.oldMaxX', 5),
                    ('.minX', 1),
                    ('.maxX', -1),
                    (self.attrs['pupil']['radius'], '.valueY'),
                    ('.oldMinY', 0),
                    ('.oldMaxY', 10),
                    ('.minY', 0),
                    ('.maxY', 1),
                    (self.attrs['iris']['in_depth'], '.valueZ'),
                    ('.oldMinZ', -5),
                    ('.oldMaxZ', 5),
                    ('.minZ', -1),
                    ('.maxZ', 1)
                ),
                'irisScale':
                (
                    (self.attrs['iris']['h_scale'], '.valueX'),
                    ('.oldMinX', -10),
                    ('.oldMaxX', 0),
                    ('.minX', 0),
                    ('.maxX', 1),
                    (self.attrs['iris']['v_scale'], '.valueY'),
                    ('.oldMinY', -10),
                    ('.oldMaxY', 0),
                    ('.minY', 0),
                    ('.maxY', 1)
                ),
            },
            'multDoubleLinear':
            {
                'eyeball_ratio':
                (
                    (self.attrs['eyeball']['radius'], '.input1'),
                    (self.attrs['eyeball']['ratio'], '.input2')
                ),
                'radius':
                (

                    (self.attrs['eyeball']['radius'], '.input1'),
                    (
                        '.'.join(
                            [self.nodes['setRange']['radius'], 'outValueZ']),
                        '.input2'
                    )
                ),
                'iris_fade_length':
                (
                    (self.attrs['iris']['fade_length'], '.input1'),
                    ('.input2', .1)
                ),
                'iris_out_depth_offset':
                (
                    (self.attrs['iris']['out_depth_offset'], '.input1'),
                    ('.input2', -.1)

                ),
                'iris_out_size_offset':
                (
                    (self.attrs['iris']['out_size_offset'], '.input1'),
                    ('.input2', .1)
                )
            },
            'addDoubleLinear':
            {
                'iris_depth':
                (
                    ('.input1', 10),
                    (
                        '.'.join([
                            self.nodes['multDoubleLinear']['iris_out_depth_offset'],
                            'output']),
                    '.input2'
                    )
                )
            }
        }

    def get_node_creation_order(self):
        """Return node settings."""
        return (
            (
                'setRange',
                (
                    'radius',
                    'irisScale',
                ),
            ),
            (
                'multDoubleLinear',
                (
                    'eyeball_ratio',
                    'radius',
                    'iris_fade_length',
                    'iris_out_depth_offset',
                    'iris_out_size_offset',
                ),
            ),
            (
                'addDoubleLinear',
                (
                    'iris_depth',
                ),
            ),
        )
