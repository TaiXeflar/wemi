

# SPDX-License-Identifier: LicenseRef-MITNC-1.0
# Copyright (c) 2024-2026 TaiXeflar
# This software is released under the MITNC-1.0 License.


from .refs import BaseModuleTemplate


class ModuleTemplate(BaseModuleTemplate):
    def build(self):
        ver = self.module.ver

        self.add_module_whatis(f"MiHoYo/HoYoVerse Honkai Impact 3rd (BH3/HI3) {ver}")

        self.add_conflict(*self.module.conflict)
        self.add_deps(*self.module.deps)
        self.set_root(self.module.root)
        self.set_env(**self.module.ENV)
        self.prepend_path("PATH", *self.module.PATH)
