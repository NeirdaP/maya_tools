from .char_config import CharConfig

PRESETS_LIST = ('biped', 'quadruped', 'insect', 'arachnid')

DEFAULT_HIERARCHY_CONFIG = {
    'Char_Name':
    {
        'instance': None,
        'type': 'Root',
        'children': []
    }
}

_PRESETS = {
    'none': DEFAULT_HIERARCHY_CONFIG,
    'biped':
    {
        'Char_Name':
        {
            'instance': None,
            'type': 'Root',
            'children':
            [
                {
                    'instance': None,
                    'type': 'Spine',
                    'children':
                    [
                        {
                            'instance': None,
                            'type': 'Neck',
                            'children':
                            [
                                {
                                    'instance': None,
                                    'type': 'Head',
                                    'children': []
                                }
                            ]
                        },
                        {
                            'instance': None,
                            'type': 'Clavicle',
                            'children':
                            [
                                {
                                    'instance': None,
                                    'type': 'Arm',
                                    'children':
                                    [
                                        {
                                            'instance': None,
                                            'type': 'Hand',
                                            'children': []
                                        }
                                    ]
                                }
                            ]
                        }
                    ]
                },
                {
                    'instance': None,
                    'type': 'Leg',
                    'children':
                    [
                        {
                            'instance': None,
                            'type': 'Foot',
                            'children': []
                        }
                    ]
                }
            ]
        }
    },
    'quadruped':
    {
        'Char_Name':
        {
            'instance': None,
            'type': 'Root',
            'children':
            [
                {
                    'instance': None,
                    'type': 'Spine',
                    'children':
                    [
                        {
                            'instance': None,
                            'type': 'Neck',
                            'children':
                            [
                                {
                                    'instance': None,
                                    'type': 'Head',
                                    'children': []
                                }
                            ]
                        },
                        {
                            'instance': None,
                            'type': 'Clavicle',
                            'children':
                            [
                                {
                                    'instance': None,
                                    'type': 'Arm',
                                    'children':
                                    [
                                        {
                                            'instance': None,
                                            'type': 'Hand',
                                            'children': []
                                        }
                                    ]
                                }
                            ]
                        }
                    ]
                },
                {
                    'instance': None,
                    'type': 'Leg',
                    'children':
                    [
                        {
                            'instance': None,
                            'type': 'Foot',
                            'children': []
                        }
                    ]
                }
            ]
        }

    }
}
PRESETS = CharConfig(_PRESETS)
