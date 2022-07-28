from qtpy import QtWidgets
from supa.lib.py_tools.qt import extendable_model, holders, smart_widgets as sw
from smks_core.rigging import deformers


class ReportAttributesWidgetModel(extendable_model.ExtendableModel):
    def __init__(self):
        self.deformer = ''
        self.dest_item = ''


class ReportAttributesWidget(QtWidgets.QWidget):
    """Report Attributes Widget."""
    def __init__(self, model, *args, **kwargs):
        """Constructor."""
        super(ReportAttributesWidget, self).__init__(*args, **kwargs)

        self.model = model
        self.controller.extend_model(ReportAttributesWidgetModel())

        self.setLayout(QtWidgets.QVBoxLayout())

        sub_layout = QtWidgets.QHBoxLayout()
        self.deformer_holder = holders.SmartHolder(
            icon='export',
            item_type='non_linear_handles',
            multi=False,
            # callback=self._update_deformer
        )
        self.dest_item_holder = holders.SmartHolder(
            label=' -> ', icon='import',
            item_type='transforms',
            # callback=self._update_dest_item
        )
        sub_layout.addWidget(self.deformer_holder)
        sub_layout.addWidget(self.dest_item_holder)

        self.explicit_name_box = QtWidgets.QCheckBox('Use Explicit Long Name')
        self.explicit_name_box.setChecked(True)

        self.layout().addLayout(sub_layout)
        self.layout().addWidget(self.explicit_name_box)

        callbacks = (
            (self._report_deformer_attributes, 'deformer'),
            (self._report_blendshape_attributes, 'blendshape'))
        for callback, icon_name in callbacks:
            button = sw.SmartButton(callback, icon=sw.SmartIcon(icon_name))
            self.layout().addWidget(button)

        self._initialize()

#  ____                            _   _
# |  _ \ _ __ ___  _ __   ___ _ __| |_(_) ___  ___
# | |_) | '__/ _ \| '_ \ / _ \ '__| __| |/ _ \/ __|
# |  __/| | | (_) | |_) |  __/ |  | |_| |  __/\__ \
# |_|   |_|  \___/| .__/ \___|_|   \__|_|\___||___/
#                 |_|
    @property
    def use_explicit_long_names(self):
        return self.explicit_name_box.isChecked()

    @property
    def deformer(self):
        return self.deformer_holder.get()

    @property
    def dest_item(self):
        return self.dest_item_holder.get()

#  ____       _            _         __  __      _   _               _
# |  _ \ _ __(_)_   ____ _| |_ ___  |  \/  | ___| |_| |__   ___   __| |___
# | |_) | '__| \ \ / / _` | __/ _ \ | |\/| |/ _ \ __| '_ \ / _ \ / _` / __|
# |  __/| |  | |\ V / (_| | ||  __/ | |  | |  __/ |_| | | | (_) | (_| \__ \
# |_|   |_|  |_| \_/ \__,_|\__\___| |_|  |_|\___|\__|_| |_|\___/ \__,_|___/
    def _initialize(self):
        self.deformer_holder.set(self.controller.deformer)
        self.dest_item_holder.set(self.controller.dest_item)

    def _update_deformer(self):
        """Update Deformer."""
        self.controller.deformer = self.deformer

    def _update_dest_item(self):
        """Update Destination Item."""
        self.controller.dest_item = self.dest_item

#  ____        _   _                 ____      _ _ _                _
# | __ ) _   _| |_| |_ ___  _ __    / ___|__ _| | | |__   __ _  ___| | _____
# |  _ \| | | | __| __/ _ \| '_ \  | |   / _` | | | '_ \ / _` |/ __| |/ / __|
# | |_) | |_| | |_| || (_) | | | | | |__| (_| | | | |_) | (_| | (__|   <\__ \
# |____/ \__,_|\__|\__\___/|_| |_|  \____\__,_|_|_|_.__/ \__,_|\___|_|\_\___/
    def _report_deformer_attributes(self):
        """Report Deformer Attributes."""
        deformers.report_deformer_attributes(
            handle_transform=self.deformer,
            dest_transform=self.dest_item,
            explicit_long_name=self.use_explicit_long_names)

    def _report_blendshape_attributes(self):
        """Report Blendshape Attributes."""
        raise RuntimeError('Not implemented yet.')
