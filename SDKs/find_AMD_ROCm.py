# SPDX-License-Identifier: MIT
# Copyright (c) 2026-${year} WEMI Contributors
# This software is released under the MIT License.
# https://opensource.org/licenses/MIT

from typing import Any
from pathlib import Path
import json
from typing import Dict

from .refs import FindSDK
from .refs._findROCm import RocXParserMixin, rocX_config_version_cmake_phonebook
from tasks import ModulesObject, ProgressDisplay

class FindTheRock(FindSDK, RocXParserMixin,):
    _name_desc = "ROCm/TheRock"
    is_llvm_infra = True
    is_hetero_tgt = True

    @property
    def SDK_NAME(self) -> str:
        return "ROCm/TheRock"

    def __init__(self, progress_display:ProgressDisplay):
        super().__init__(progress_display=progress_display)

    # --- 主流程 ---
    def __WINDOWS__(self):

        hip_dirs = [Path(hip) for hip in self.everything("hipcc.exe")]

        if not hip_dirs:
            return

        hip_dirs_therock = [
            hip for hip in hip_dirs if self._hip_is_from_therock(hip)
        ]

        total_rocx = len(hip_dirs_therock)*len(rocX_config_version_cmake_phonebook)
        task = self.progress.add(
            "ROCm/TheRock",
            total=total_rocx
        )

        for hip in hip_dirs_therock:
            dist = hip.parent.parent
            rocm_config: Dict[str, Any] = {
                "Path": dist.as_posix(),
                "Path of LLVM": (dist / "lib/llvm").as_posix(),
            }

            # Exclude if install have no version File
            ver_file = (dist / ".info/version")
            if not ver_file.exists():
                continue

            # Exclude hipcc binary from TheRock build directories; only finds cmake installed binary tree like dirs
            if any(w in str(ver_file) for w in ("build", 'dist')):
                continue

            rocm_ver = ver_file.read_text("utf-8").strip()

            self.report(f"    ROCm/TheRock {rocm_ver}    {dist.resolve().as_posix()}")

            dist_info_path = dist / "share/therock/dist_info.json"
            if dist_info_path.exists():
                with open(dist_info_path, "r", encoding="utf-8") as f:
                    gfx_str: str = json.load(f).get("dist_amdgpu_targets", "")
                    rocm_config["__GFX__"] = gfx_str.split(";") if gfx_str else []
            else:
                rocm_config["__GFX__"] = []

            for rocX, v_rule in rocX_config_version_cmake_phonebook.items():

                task.advance(stage=f'ROCM/TheRock {rocm_ver} ({rocX}')

                rocm_config[rocX] = self._get_rocx_version(rocX, v_rule, dist)

                self.report(f"\t{rocX:<22}{rocm_config[rocX]}")

            rocm_version = rocm_config.get("therock")
            if not rocm_version or rocm_version != rocm_ver:
                self.report(f'Warning: skipping ROCm/TheRock {rocm_ver} profile with version configure incorrect.')
                continue

            self.add_rule(ModulesObject(
                Module=f"ROCm/TheRock/{rocm_version}",
                output=f"ROCm/TheRock/{rocm_version}",
                mode="tcl",
                Include_file="template_amd_rocm_therock",
                Version=rocm_version,
                deps=["ucrt"],
                conflicts=["ROCm/TheRock"],
                llvm_conflicts=["llvm", "cangjie"],
                hetero_conflicts=[
                    "amd/hip",
                    "intel/ocloc",
                    "intel/mkl",
                    "nvidia/cuda",
                    "nvidia/cudnn",
                    "nvidia/cudss",
                    "nvidia/cusparselt",
                    "nvidia/cutensor",
                    "nvidia/nvhpc",
                    "nvidia/nvhpc-byo",
                ],
                root=dist.as_posix(),
                ENVs={
                    "ROCM_HOME": "$root",
                    "ROCM_PATH": "$root",
                    "LLVM_DIR": "$root/lib/llvm",
                },
                PATH=["$root/bin", "$root/lib/llvm/bin"],
                INCLUDE=["$root/include", "$root/lib/llvm/include"],
                LIB=["$root/lib", "$root/lib/llvm/lib"],
                LD_LIBRARY_PATH=["$root/bin", "$root/lib/llvm/bin"],
                CMAKE_PREFIX_PATH=["$root", "$root/lib/llvm"],
            ))

        task.update(completed=total_rocx)
        task.close()
