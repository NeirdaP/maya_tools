import maya.cmds as cmds

class minus_referenceManager:
    def __init__(self):
        print('\n////////////////////////////////////')
        print('//    MINUS Reference Manager     //')
        print('////////////////////////////////////')

    def lock_proxy_abc(self):
        print('\n>>>>  LOCK  PROXY  REFERENCES')
        all_ref = cmds.ls(references=True)

        if not all_ref:
            print('No references found in this scene. \n\nEnding script.')
            return

        for ref in all_ref:
            fileName = cmds.referenceQuery(ref, filename=True)
            if fileName.endswith('_proxy.abc'):
                print('\nREFERENCE : %s' % ref)
                lockState = cmds.getAttr('%s.locked' % ref)
                print('Lock state   = %s' % lockState)

                # lock the reference if it's not the case yet
                if not lockState:
                    cmds.setAttr('%s.locked' % ref, 1)
                    print('Reference is now locked')
                else:
                    print('Reference is already locked. Pass...')

        print('\n>>>>  LOCK  PROXY  REFERENCES   -   DONE\n')