
def tab_workspace(workspace_control: str):
    from maya import cmds
    try:
        if cmds.workspaceControl(workspace_control, exists=True):
            # Find the Channel Box workspace control
            if cmds.workspaceControl("ChannelBoxLayerEditor", exists=True):
                # Tab SupaTools into the Channel Box tabs
                cmds.workspaceControl(workspace_control, e=True,
                        tabToControl=["ChannelBoxLayerEditor", -1])
                print(f"Tabbed {workspace_control} into ChannelBoxLayerEditor")
            else:
                # Fallback: dock to main window if channel box doesn't exist
                cmds.workspaceControl(workspace_control, e=True,
                        dockToMainWindow=("left", 1))
                print(f"Docked {workspace_control} to main window left")
    except Exception as e:
        print(f'Deferred tabbing failed: {e}')
