

# SPDX-License-Identifier: LicenseRef-MITNC-1.0
# Copyright (c) 2024-2026 TaiXeflar
# This software is released under the MITNC-1.0 License.


from .refs import BaseModuleTemplate


class ModuleTemplate(BaseModuleTemplate):
    def build(self):
        self.set_cmakefile_content(*self.module.cmakefile_content)
