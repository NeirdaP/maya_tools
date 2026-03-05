
def tab_workspace(workspace_control: str):
    print("\nTabbing workspace control...")
    from maya import cmds
    try:
        if cmds.workspaceControl(workspace_control, exists=True):
            # Find the Channel Box workspace control
            channel_box_layer_editor = "ChannelBoxLayerEditor"
            if cmds.workspaceControl(channel_box_layer_editor, exists=True):
                # Tab SupaTools into the Channel Box tabs
                cmds.workspaceControl(
                        workspace_control, e=True,
                        tabToControl=(channel_box_layer_editor, -1))
                print(f"✅ Successfully tabbed '{workspace_control}' into "
                      f"'{channel_box_layer_editor}'.")
            else:
                # Fallback: dock to main window if channel box doesn't exist
                default_dock_space = "left"
                cmds.workspaceControl(workspace_control, e=True,
                                      dockToMainWindow=(default_dock_space, 1))
                print(f"✅ Docked '{workspace_control}' to main window "
                      f"'{default_dock_space}'.")
    except Exception as e:
        print(f"⚠️ Deferred tabbing failed: {e}.")
