

# SPDX-License-Identifier: LicenseRef-MITNC-1.0
# Copyright (c) 2024-2026 TaiXeflar
# This software is released under the MITNC-1.0 License.


from .refs import BaseModuleTemplate


class ModuleTemplate(BaseModuleTemplate):
    def build(self):

        v = self.module.ver

        self.add_module_whatis(f'Cangjie compiler v{v}')
        self.add_llvm_conflict(
            "amd/hip",
            "ROCm/TheRock",
            "nvidia/nvhpc",
            "intel/compiler",
            "llvm",
            "borland",
        )

        self.add_conflict(*self.module.conflict)
        self.add_deps(*self.module.deps)
        self.set_root(self.module.root)
        self.set_env(**self.module.ENV)
        self.prepend_path("PATH", *self.module.PATH)
