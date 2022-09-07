class minus_tangentKey:
    def __init__(self):
        import maya.cmds
        self.cmds = maya.cmds
        self.inTangentTypes  = self.is_default_tangentList()
        self.outTangentTypes = self.is_default_tangentList()
        self.outTangentTypes.insert(-2, 'step')

        self.var_inTan, self.var_outTan = 'in', 'out'

    def is_default_tangentList(self):
        return ['linear', 'spline', 'clamped', 'flat', 'plateau', 'auto']

    def set_default_tangent(self, tangentMode, tangentType):
        '''
        Sets the new tangent default mode for in tangent or out tangents on specified tangentType
        '''
        if tangentMode == self.var_inTan:
            if tangentType in self.inTangentTypes:
                self.cmds.keyTangent(g=True, itt=tangentType)
            else:
                print('Unrecognized tangentType "' + tangentType + '"')
                return None
        elif tangentMode == self.var_outTan:
            if tangentType in self.outTangentTypes:
                self.cmds.keyTangent(g=True, ott=tangentType)
            else:
                print(' UnrecognizedtangentType "' + tangentType + '"')
                return None
        else:
            print('Unrecognized tangent mode (must be in or out)')
            return None
