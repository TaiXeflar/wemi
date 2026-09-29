# SPDX-License-Identifier: MIT
# Copyright (c) 2026-${year} WEMI Contributors
# This software is released under the MIT License.
# https://opensource.org/licenses/MIT

import json
import re
import os
import subprocess
from pathlib import Path
from typing import Union

from .refs import FindSDK
from .refs._findCUDA import CUDA_X_TYPEHINT, cuda_components_phonebook

from utils.cmake_analyzer import cmake_variable_finder
from utils import message, config
from tasks import ModulesObject, ProgressDisplay

class FindCUDA(FindSDK):
    _name_desc = "NVIDIA CUDA Toolkit"
    is_hetero_tgt = True
    is_llvm_infra = False

    blacklist = ["MATLAB", "Miniconda", "Anaconda", "Ollama", "Libmamba", "Epic Games"]

    def __init__(self, progress_display:ProgressDisplay):
        super().__init__(progress_display=progress_display)
        # Exclude SDKs will contain redistributed nvcc

    def __WINDOWS__(self):
        seen_roots = set()

        # Using $env:CUDA_PATH* = <PATH> (O(1) 命中) ---
        _cuda_ver_regex = re.compile(r"^CUDA_PATH_V(\d+)(?:_(\d+))?$", re.IGNORECASE)
        for k, v in os.environ.items():
            if _cuda_ver_regex.match(k):
                self._verify_and_register(Path(v), seen_roots)

        # Using 'C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA'
        default_root = Path(r"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA")
        if default_root.exists() and default_root.is_dir():
            for sub_dir in default_root.iterdir():
                if sub_dir.is_dir():
                    self._verify_and_register(sub_dir, seen_roots)

        # Using Everything CLI (es.exe)
        try:
            nvccs = self.everything(regex=r"bin\\nvcc\.exe$")

            for nvcc in nvccs:
                # nvcc_path = Path(nvcc.strip())
                if nvcc.exists():
                    cuda_root = nvcc.parent.parent
                    self._verify_and_register(cuda_root, seen_roots)

        except FileNotFoundError:
            pass
        except subprocess.CalledProcessError as e:
            message(f"    [Warning] es.exe execution failed: {e}")

    def _is_blacklisted(self, path_str: str) -> bool:
        path_lower = path_str.lower()
        return any(bad_word.lower() in path_lower for bad_word in self.blacklist)

    def _verify_and_register(self, cuda_path: Path, seen_roots: set) -> bool:
        cuda_path = cuda_path.resolve()

        # Blacklists
        if cuda_path in seen_roots or self._is_blacklisted(cuda_path.as_posix()):
            return False

        # Fingerprint
        version_file = cuda_path / "version.json"
        nvcc_exe = cuda_path / "bin" / "nvcc.exe"
        if not version_file.exists() or not nvcc_exe.exists():
            return False

        try:
            with open(version_file, "r", encoding="utf-8") as f:
                cuda_version_json: dict[str, dict[str, str]] = json.loads(f.read())
        except (json.JSONDecodeError, UnicodeDecodeError):
            message(
                f"    [Error] Corrupted version.json found at {cuda_path}. Skipping."
            )
            return False

        cuda_root_info = cuda_version_json.get("cuda", {})
        full_version = cuda_root_info.get("version", "")

        ver_match = re.match(r"^(\d+)\.(\d+)", full_version)
        if not ver_match:
            return False

        major, minor = ver_match.groups()
        verstr = f"{major}.{minor}"
        cuda_path_verstr = f"CUDA_PATH_V{major}_{minor}"

        seen_roots.add(cuda_path)
        self.report(f"    NVIDIA CUDA {verstr}:    {cuda_path.as_posix()}")

        cudax_stat: dict[CUDA_X_TYPEHINT, Union[str, None]] = {
            "Path": cuda_path.as_posix()
        }

        for cudaX, vv in cuda_components_phonebook.items():
            cudaX_version = None
            if vv is not None:
                file = (cuda_path / vv).resolve()
                if vv.endswith(".cmake") and file.exists():
                    cudaX_version_query = cmake_variable_finder(
                        file=file, hint=["PACKAGE_VERSION"], output="all"
                    )
                    cudaX_version = cudaX_version_query.get("PACKAGE_VERSION")
                else:
                    cudaX_dict = cuda_version_json.get(vv)
                    if isinstance(cudaX_dict, dict):
                        cudaX_version = cudaX_dict.get("version")

            self.report(f"\t{cudaX:<22} {cudaX_version}")
            cudax_stat[cudaX] = cudaX_version


        _prereq = [] if config.CUDA_PREREQ_MSVC_HOST_COMPILER else ["msvc", "ucrt"]

        self.add_rule(
            ModulesObject(
                Module=f"nvidia/cuda/{verstr}",
                output=f"nvidia/cuda/{verstr}",
                mode="tcl",
                Include_file="template_nvidia_cuda_toolkit",
                Version=verstr,
                conflicts=["nvidia/cuda", "nvidia/nvhpc", "nvidia/nvhpc-byo"],
                hetero_conflicts=["amd/hip", "intel/ocloc"],
                prereq=_prereq,
                deps=[],
                ENVs={
                    "CUDA_HOME": "$root",
                    "CUDA_PATH": "$root",
                    cuda_path_verstr: "$root",
                    "CUDA_VERSION": verstr,
                    "CUDA_MAJOR_VERSION": major,
                    "CUDA_MINOR_VERSION": minor,
                },
                root=cuda_path.as_posix(),
                PATH=[
                    "$root/bin",
                    "$root/bin/$env(VSCMD_ARG_TGT_ARCH)",
                    "$root/nvvm/bin/$env(VSCMD_ARG_TGT_ARCH)",
                ],
                INCLUDE=["$root/include", "$root/include/cccl"],
                LIB=["$root/lib/", "$root/lib/$env(VSCMD_ARG_TGT_ARCH)"],
                LD_LIBRARY_PATH=["$root/bin", "$root/bin/$env(VSCMD_ARG_TGT_ARCH)"],
                MODULEPATH=[f".deps/nvidia/cuda/{major}", ".deps/nvidia/cuda/cudaX"],
            )
        )
        return True
