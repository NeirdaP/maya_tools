"""Model."""
import logging

class EyeModel(object):
    """Store Eye Rigging data elements."""

    def __init__(self):
        """Constructor."""
        super(EyeModel, self).__init__()
         # Default values
        radius = 1.0
        eyeball_ratio = 0.97
        iris_out_depth = 1.3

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
                    ('radius', ([0.01, None], radius)),
                ),
            ),
            (
                'eyeball', (
                    ('eyeballRatio', ([0.01, 1.0], eyeball_ratio)),
                    ('eyeballRadius', ([0.01, None], radius)))
            ),
            (
                'iris', (
                    ('radius_dyn', ([None, None], radius)),
                    ('radius', ([0, 10], 3.3)),
                    ('in_depth', ([-5, 5], -.25)),
                    ('fade_length', ([0, 10], 3.3)),
                    ('out_depth_offset', ([0, 10], iris_out_depth)),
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
                    ('sphere_radius', ([0.01, None], radius)),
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

    def get_node_settings(self):
        """Return node settings."""
        return (
            (
                'setRange',
                (
                    'radius',
                    (
                        (
                            'X',
                            (
                                (self.attrs['pupil']['depth'], '.value'),
                                ('.oldMin', -5),
                                ('.oldMax', 5),
                                ('.min', 1),
                                ('.max', -1)
                            )
                        ),
                        (
                            'Y',
                            (
                                (self.attrs['pupil']['radius'], '.value'),
                                ('.oldMin', 0),
                                ('.oldMax', 10),
                                ('.min', 0),
                                ('.max', 1)
                            )
                        ),
                        (
                            'Z',
                            (
                                (self.attrs['iris']['in_depth'], '.value'),
                                ('.oldMin', -5),
                                ('.oldMax', 5),
                                ('.min', -1),
                                ('.max', 1)
                            )
                        )
                    ),
                    # 'irisScale',
                    # (
                    #     (self.attrs['pupil']['depth'], '.valueX'),
                    #     (self.attrs['pupil']['radius'], '.valueY'),
                    #     (self.attrs['iris']['in_depth'], '.valueZ'),
                    # )
                ),
                # 'multDoubleLinear',
                # (
                #     'eyeball_ratio',
                #     (

                #     )
                # ),
            ),
        )
