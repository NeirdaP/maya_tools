import maya.cmds as mc
import maya.api.OpenMaya as om


def as_list(obj):
    if type(obj) in (tuple, list):
        return list(obj)
    return [obj]


def load_plugin(plugin_list):
    if not plugin_list:
        return
    plugin_list = as_list(plugin_list)
    for plugin in plugin_list:
        if not mc.pluginInfo(plugin, q=True, l=True):
            try:
                mc.loadPlugin(plugin, quiet=True)
            except Exception:
                print 'warning : {} plugin could not be loaded.'.format(plugin)
                return


def matrix_constraint(
        master, slave, chn=(1, 1, 1, 1), mo=True, mxc_infix='MXC'):
    """Perfrom a MatrixConstraint between selected items.."""
    load_plugin('matrixNodes')

    master_wim = mc.getAttr(master + '.wim')

    rv = []
    for item in as_list(slave):
        basename = '_'.join(filter(None, [item, mxc_infix]))
        mm = mc.createNode('multMatrix', n='{}_mm'.format(basename, mxc_infix))

        if mo:
            slave_m = mc.getAttr(item + '.wm')
            rp = list(mc.getAttr(item + '.rp')[0])
            rpt = list(mc.getAttr(item + '.rpt')[0])
            rp_ofs = [-p - t for p, t in zip(rp, rpt)]

            rp_mat = [1.0, 0.0, 0.0, 0.0,
                      0.0, 1.0, 0.0, 0.0,
                      0.0, 0.0, 1.0, 0.0] + rp + [1.0]
            rp_imat = [1.0, 0.0, 0.0, 0.0,
                       0.0, 1.0, 0.0, 0.0,
                       0.0, 0.0, 1.0, 0.0] + rp_ofs + [1.0]

            mat = list(om.MMatrix(rp_mat) * om.MMatrix(slave_m) * om.MMatrix(
                master_wim))
            # Apply compound offset
            mc.setAttr(mm + '.i[0]', *mat, type='matrix')
            # Remove pivot offsets
            mc.setAttr(mm + '.i[3]', *rp_imat, type='matrix')

        # Connect master world
        mc.connectAttr(master + '.wm', mm + '.i[{}]'.format(int(mo)), f=1)
        # Connect slave parent inverse
        mc.connectAttr(item + '.pim', mm + '.i[{}]'.format(int(mo) + 1), f=1)

        dm = mc.createNode('decomposeMatrix', n='{}_dm'.format(
            basename, mxc_infix))

        mc.connectAttr(mm + '.o', dm + '.imat', f=1)
        if chn[0] == 1:
            mc.connectAttr(dm + '.ot', item + '.t', f=1)
        if chn[1] == 1:
            mc.connectAttr(dm + '.or', item + '.r', f=1)
        if chn[2] == 1:
            mc.connectAttr(dm + '.os', item + '.s', f=1)
        if chn[3] == 1:
            mc.connectAttr(dm + '.osh', item + '.sh', f=1)

        rv.append([mm, dm])

    return rv
