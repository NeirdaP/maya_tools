"""modrig duplicate module."""
import maya.cmds
from smks_core.src.logging.singletons import LOGGER


def for_rig_naming():
    """For Rig Naming."""
    names = ['mod','result','bcs','rig','tool','anim']
    mod_grp_name_pattern = '%s_grp'%(names[0],)
    mod_grp = maya.cmds.ls(mod_grp_name_pattern)
    if not mod_grp:
        LOGGER.error("No mod_grp found from pattern '{}'".format(
            mod_grp_name_pattern))
        return False

    if len(mod_grp) > 0:
        mod_grp = mod_grp[0]
    rel = maya.cmds.listRelatives(mod_grp, f=True)
    if not rel:
        LOGGER.error("No relatives found for mod_grp '{}'".format(mod_grp))
        return False

    for i in rel:
        print(i)
        if not '_mod_' in i:
            maya.cmds.rename(i, '_'.join(str(i).split('|')[-1].split('_')[:-1])+'_%s_'%(names[0],)+str(i).split('_')[-1])
    for d in names[1:]:
        dup = maya.cmds.duplicate(mod_grp)
        rel = maya.cmds.listRelatives(dup[0], f=True)
        for i in rel:
            fullname = i
            shortname = i.split('|')[-1]
            if not '_%s_'%(d,) in i:
                maya.cmds.rename(i, shortname.replace('_%s_'%(names[0],),'_%s_'%(d,)))
        maya.cmds.rename(dup[0], '%s_grp'%(d,))
    body = maya.cmds.duplicate('body_%s_msh'%(names[0],))
    sym = maya.cmds.rename(body[0], body[0].replace(names[0], 'sym')[:-1])
    maya.cmds.parent(sym, w=True)
# for_rig_naming()
