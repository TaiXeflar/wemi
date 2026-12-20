
# SPDX-License-Identifier: LicenseRef-MITNC-1.0
# Copyright (c) 2024-2026 TaiXeflar
# This software is released under the MITNC-1.0 License.


from .refs import BaseModuleTemplate


class ModuleTemplate(BaseModuleTemplate):
    def build(self):
        ver = self.module.ver

        self.add_module_whatis(f"ROCm/TheRock {ver}")

        self.add_llvm_conflict(
            "amd/hip",
            "intel/compiler",
            "nvidia/nvhpc",
            "cangjie",
            "llvm",
            "borland",
        )

        self.add_hetero_conflict("intel/ocloc", "nvidia/cuda")

        self.add_conflict(*self.module.conflict)

        self.add_deps(*self.module.deps)
        self.set_root(self.module.root)
        self.set_env(**self.module.ENV)
        self.prepend_path("PATH", *self.module.PATH)
        self.prepend_path("INCLUDE", *self.module.INCLUDE)
        self.prepend_path("LIB", *self.module.LIB)
