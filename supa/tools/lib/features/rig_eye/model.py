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
