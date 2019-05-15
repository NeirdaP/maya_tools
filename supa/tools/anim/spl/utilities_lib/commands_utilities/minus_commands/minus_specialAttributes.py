import minus_wingsOpenAttribute
import minus_bruceDeNice

reload(minus_wingsOpenAttribute)
reload(minus_bruceDeNice)


class minus_specialAttributes:
    def get_asset(self):
        import maya.cmds as cmds
        filepath    = cmds.file(q=True, sn=True)
        file_parts  = filepath.split('/')
        scene       = file_parts[-1].split('.')[0]
        scene_parts = scene.split('=')
        asset_parts = scene_parts[-1].split('_')
        asset       = '_'.join(asset_parts[:-1])
        return asset

    def wingsOpen(self):
        setup = minus_wingsOpenAttribute.minus_wingsOpenAttribute()
        setup.set_asset(self.get_asset())
        setup.run()

    def bruceDeNice(self):
        setup = minus_bruceDeNice.minus_bruceDeNice()
        setup.set_asset(self.get_asset())
        setup._run()