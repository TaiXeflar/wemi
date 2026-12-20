

# SPDX-License-Identifier: LicenseRef-MITNC-1.0
# Copyright (c) 2024-2026 TaiXeflar
# This software is released under the MITNC-1.0 License.


from .refs import BaseModuleTemplate


class ModuleTemplate(BaseModuleTemplate):
    def build(self):
        self.add_modules_help(*self.module.modules_help)
        self.add_module_whatis(*self.module.module_whatis)
        self.add_deps(*self.module.deps)
        self.add_conflict(*self.module.conflict)
        self.set_root(self.module.root)
        self.set_var(**self.module.VAR)
        self.set_env(**self.module.ENV)
        self.prepend_path("PATH", *self.module.PATH)
        self.prepend_path("INCLUDE", *self.module.INCLUDE)
        self.prepend_path("LIB", *self.module.LIB)
