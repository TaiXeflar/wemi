

# SPDX-License-Identifier: LicenseRef-MITNC-1.0
# Copyright (c) 2024-2026 TaiXeflar
# This software is released under the MITNC-1.0 License.


from .refs import BaseModuleTemplate

class ModuleTemplate(BaseModuleTemplate):
    def __init__(self, module_obj):
        self.module_obj = module_obj

    def build(self):
        None
