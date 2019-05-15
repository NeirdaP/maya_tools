import detect_mirror_anim
reload(detect_mirror_anim)

detect_mirror = detect_mirror_anim.detect_mirror_anim()

import maya.cmds

def mirrorReverse_selection(doMirror=False, doReverse=False):
    sel = maya.cmds.ls(sl=True)

    if sel:
        list_anim = detect_mirror.isolate_anim(sel)
        list_mirror = detect_mirror.find_mirror_anims(list_anim)

        if doMirror:
            maya.cmds.select(list_anim, list_mirror, r=True)
        elif doReverse:
            maya.cmds.select(list_mirror, r=True)
    else:
        print '[MIRROR/REVERSE SELECTION] Nothing is selected'