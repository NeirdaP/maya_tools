import maya.cmds
import pprint

class minus_coxProxyVis:
    def __init__(self):
        self.name_ns_chars   = 'CHARS'
        self.name_ns_forAnim = 'ForAnim'

        self.inc_arrow, self.inc_hyphen = '>>', '--'

    def find_characters(self):
        print('\n#####     Searching for cox     #####')
        all_namespace = []

        try :
            all_chars     = maya.cmds.namespaceInfo(self.name_ns_chars, ls=True)

            for char in all_chars:
                parts = char.split(':')  #-------------------- CHARS, > namechar <
                if parts[1].startswith('cox_'):  #---------- si le perso est une cox'
                    ids = maya.cmds.namespaceInfo(char, ls=True)
                    for id in ids:
                        full_ns = '%s:%s' % (id, self.name_ns_forAnim)
                        all_namespace.append(full_ns)
        except:
            pass

        return all_namespace

    def find_controller(self, ns):
        old_traj = 'walk_ctrl'
        new_traj = 'c_position_anim'
        traj     = ''
        if maya.cmds.objExists('%s:%s' % (ns, old_traj)):
            traj = '%s:%s' % (ns, old_traj)
        elif maya.cmds.objExists('%s:%s' % (ns, new_traj)):
            traj = '%s:%s' % (ns, new_traj)

        return traj

    def set_vis(self, state):
        self.state_vis = state

    def set_high(self):
        self.set_vis(0)
        self.run()
    def set_low(self):
        self.set_vis(1)
        self.run()

    def run(self):
        print('\n////////////////////////////////////')
        print('///    SWITCH COXES GEOMETRY     ///')
        print('///      High def/Low proxy      ///')
        print('////////////////////////////////////')

        state_name = {0: 'HIGH DEF', 1: 'LOW PROXY'}
        print(' Switching to  %s' % (state_name[self.state_vis],))

        all_chars = self.find_characters()
        if not all_chars:
            maya.cmds.warning( '\n%s Found no cox...\nENDING WORK' % (self.inc_arrow,) )
            return
        else:
            print('Cox found:')
            pprint.pprint(all_chars, indent=4)

        print('\n#####     Searching for switch geometry attribute     #####')

        for char in all_chars:
            print(char)
            ctrl = self.find_controller(char)
            if not ctrl:
                print('      No switch geometry for this character. Pass...')
            else:
                state = maya.cmds.getAttr('%s.globalGeoVis' % (ctrl,))
                print('      Actual state  :  %s' % (state_name[state],))
                if state == self.state_vis:
                    print('      Character is already in %s. Pass...' % (state_name[self.state_vis], ))
                else:
                    print('      Switching to %s' % (state_name[self.state_vis],))
                    maya.cmds.setAttr('%s.globalGeoVis' % (ctrl,), self.state_vis)

        print('\n%s SWITCH COXES GEOMETRY   -   DONE' % (self.inc_arrow*2,))