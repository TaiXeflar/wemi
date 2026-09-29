# SPDX-License-Identifier: MIT
# Copyright (c) 2026-${year} WEMI Contributors
# This software is released under the MIT License.
# https://opensource.org/licenses/MIT

import re
from pathlib import Path
from utils.compare_functions import VersionNum

# Individual NVIDIA Library installation via installer/cmake install

class NVIDIA_CUDAX_EXTENSION:
    
    @staticmethod
    def cudaX_cuda_deps(dll_path: Path, /) -> str | None:
        """
        Extract CUDA dependency version directly from NVIDIA CUDA-X DLL binaries
        without relying on dumpbin.
        """
        if not dll_path.is_file():
            return None

        try:
            with dll_path.open("rb") as f:
                binary_data = f.read()

            def find_numeric_version(
                prefix: bytes,
                suffix: bytes,
            ) -> bytes | None:
                search_from = 0

                while True:
                    pos = binary_data.find(prefix, search_from)

                    if pos < 0:
                        return None

                    version_start = pos + len(prefix)
                    version_end = version_start

                    # 只接受 ASCII 0-9。
                    while (
                        version_end < len(binary_data)
                        and 48 <= binary_data[version_end] <= 57
                    ):
                        version_end += 1

                    # prefix 後面必須至少有一個數字，
                    # 且數字結束後必須立刻接指定 suffix。
                    if (
                        version_end > version_start
                        and binary_data[
                            version_end : version_end + len(suffix)
                        ] == suffix
                    ):
                        return binary_data[version_start:version_end]

                    # 這個 prefix 是假命中，繼續找下一個。
                    search_from = pos + len(prefix)

            # NVRTC:
            # nvrtc64_130_0.dll -> 13.0
            nvrtc_raw = find_numeric_version(
                b"nvrtc64_",
                b"_0.dll",
            )

            if nvrtc_raw is not None:
                code = nvrtc_raw.decode("ascii")

                if len(code) >= 2:
                    version = VersionNum(
                        (
                            int(code[:-1]),
                            int(code[-1]),
                        )
                    )
                    return str(version)

            # CUDART:
            # cudart64_12.dll  -> 12
            # cudart64_110.dll -> 11
            # cudart64_102.dll -> 10.2
            cudart_raw = find_numeric_version(
                b"cudart64_",
                b".dll",
            )

            if cudart_raw is not None:
                code = cudart_raw.decode("ascii")

                if code.startswith("12"):
                    return str(VersionNum((12,)))

                if code == "110":
                    return str(VersionNum((11,)))

                if code == "102":
                    return str(VersionNum((10, 2)))

                return str(VersionNum(code))

            # cuBLAS / cuBLASLt:
            # cublas64_13.dll   -> 13
            # cublasLt64_12.dll -> 12
            for prefix in (
                b"cublas64_",
                b"cublasLt64_",
            ):
                cublas_raw = find_numeric_version(
                    prefix,
                    b".dll",
                )

                if cublas_raw is not None:
                    return str(
                        VersionNum(cublas_raw.decode("ascii"))
                    )

        except OSError:
            return None

        return None

    @staticmethod
    def cudnn_ver_extract(header_path: Path) -> str | None:
        """
        分析 cudnn_version.h 或 cudnn.h,
        提取 CUDNN_MAJOR, CUDNN_MINOR, CUDNN_PATCHLEVEL 並組合為標準版本號。
        """
        if not header_path.exists() or not header_path.is_file():
            return None

        try:
            content = header_path.read_text(encoding="utf-8", errors="ignore")

            # 分別匹配 Major, Minor, Patch
            major_match = re.search(r"#define\s+CUDNN_MAJOR\s+(\d+)", content)
            minor_match = re.search(r"#define\s+CUDNN_MINOR\s+(\d+)", content)
            patch_match = re.search(r"#define\s+CUDNN_PATCHLEVEL\s+(\d+)", content)

            # Major 與 Minor 是必須的，Patch 若無則預設為 0
            if major_match and minor_match:
                major = major_match.group(1)
                minor = minor_match.group(1)
                patch = patch_match.group(1) if patch_match else "0"
                return f"{major}.{minor}.{patch}"

        except Exception:
            pass

    @staticmethod
    def cudss_ver_extract(header_path: Path) -> str | None:
        """
        分析 cudnn_version.h 或 cudnn.h,
        提取 CUDNN_MAJOR, CUDNN_MINOR, CUDNN_PATCHLEVEL 並組合為標準版本號。
        """
        if not header_path.exists() or not header_path.is_file():
            return None

        try:
            content = header_path.read_text(encoding="utf-8", errors="ignore")

            # 分別匹配 Major, Minor, Patch
            major_match = re.search(r"#define\s+CUDSS_VERSION_MAJOR\s+(\d+)", content)
            minor_match = re.search(r"#define\s+CUDSS_VERSION_MINOR\s+(\d+)", content)
            patch_match = re.search(r"#define\s+CUDSS_VERSION_PATCH\s+(\d+)", content)

            # Major 與 Minor 是必須的，Patch 若無則預設為 0
            if major_match and minor_match:
                major = major_match.group(1)
                minor = minor_match.group(1)
                patch = patch_match.group(1) if patch_match else "0"
                return f"{major}.{minor}.{patch}"

        except Exception:
            pass

    @staticmethod
    def cutensor_ver_extract(header_path: Path) -> str | None:
        """
        分析 cudnn_version.h 或 cudnn.h,
        提取 CUDNN_MAJOR, CUDNN_MINOR, CUDNN_PATCHLEVEL 並組合為標準版本號。
        """
        if not header_path.exists() or not header_path.is_file():
            return None

        try:
            content = header_path.read_text(encoding="utf-8", errors="ignore")

            # 分別匹配 Major, Minor, Patch
            major_match = re.search(r"#define\s+CUTENSOR_MAJOR\s+(\d+)", content)
            minor_match = re.search(r"#define\s+CUTENSOR_MINOR\s+(\d+)", content)
            patch_match = re.search(r"#define\s+CUTENSOR_PATCH\s+(\d+)", content)

            # Major 與 Minor 是必須的，Patch 若無則預設為 0
            if major_match and minor_match:
                major = major_match.group(1)
                minor = minor_match.group(1)
                patch = patch_match.group(1) if patch_match else "0"
                return f"{major}.{minor}.{patch}"

        except Exception:
            pass

    @staticmethod
    def cusparselt_ver_extract(header_path: Path) -> str | None:
        """
        分析 cudnn_version.h 或 cudnn.h,
        提取 CUDNN_MAJOR, CUDNN_MINOR, CUDNN_PATCHLEVEL 並組合為標準版本號。
        """
        if not header_path.exists() or not header_path.is_file():
            return None

        try:
            content = header_path.read_text(encoding="utf-8", errors="ignore")

            # 分別匹配 Major, Minor, Patch
            major_match = re.search(r"#define\s+CUSPARSELT_VER_MAJOR\s+(\d+)", content)
            minor_match = re.search(r"#define\s+CUSPARSELT_VER_MINOR\s+(\d+)", content)
            patch_match = re.search(r"#define\s+CUSPARSELT_VER_PATCH\s+(\d+)", content)

            # Major 與 Minor 是必須的，Patch 若無則預設為 0
            if major_match and minor_match:
                major = major_match.group(1)
                minor = minor_match.group(1)
                patch = patch_match.group(1) if patch_match else "0"
                return f"{major}.{minor}.{patch}"

        except Exception:
            pass

    @staticmethod
    def nvinfer_ver_extract(header_path: Path) -> str | None:
        """
        分析 cudnn_version.h 或 cudnn.h,
        提取 CUDNN_MAJOR, CUDNN_MINOR, CUDNN_PATCHLEVEL 並組合為標準版本號。
        """
        if not header_path.exists() or not header_path.is_file():
            return

        try:
            content = header_path.read_text(encoding="utf-8", errors="ignore")

            # 分別匹配 Major, Minor, Patch
            major_match = re.search(r"#define\s+TRT_MAJOR_ENTERPRISE\s+(\d+)", content)
            minor_match = re.search(r"#define\s+TRT_MINOR_ENTERPRISE\s+(\d+)", content)
            patch_match = re.search(r"#define\s+TRT_PATCH_ENTERPRISE\s+(\d+)", content)

            # Major 與 Minor 是必須的，Patch 若無則預設為 0
            if major_match and minor_match:
                major = major_match.group(1)
                minor = minor_match.group(1)
                patch = patch_match.group(1) if patch_match else "0"
                return f"{major}.{minor}.{patch}"

        except Exception:
            pass

    @staticmethod
    def cutlass_ver_extract(header_path: Path, /):
        if not header_path.exists() or not header_path.is_file():
            return

        try:
            content = header_path.read_text(encoding="utf-8", errors="ignore")

            # 分別匹配 Major, Minor, Patch
            major_match = re.search(r"#define\s+CUTLASS_MAJOR\s+(\d+)", content)
            minor_match = re.search(r"#define\s+CUTLASS_MINOR\s+(\d+)", content)
            patch_match = re.search(r"#define\s+CUTLASS_PATCH\s+(\d+)", content)

            # Major 與 Minor 是必須的，Patch 若無則預設為 0
            if major_match and minor_match:
                major = major_match.group(1)
                minor = minor_match.group(1)
                patch = patch_match.group(1) if patch_match else "0"
                return f"{major}.{minor}.{patch}"

        except Exception:
            pass


    @staticmethod
    def libmathdx_ver_extract(header_path: Path, /):
        if not header_path.exists() or not header_path.is_file():
            return

        try:
            content = header_path.read_text(encoding="utf-8", errors="ignore")

            # 分別匹配 Major, Minor, Patch
            major_match = re.search(r"#define\s+LIBMATHDX_VER_MAJOR\s+(\d+)", content)
            minor_match = re.search(r"#define\s+LIBMATHDX_VER_MINOR\s+(\d+)", content)
            patch_match = re.search(r"#define\s+LIBMATHDX_VER_PATCH\s+(\d+)", content)

            # Major 與 Minor 是必須的，Patch 若無則預設為 0
            if major_match and minor_match:
                major = major_match.group(1)
                minor = minor_match.group(1)
                patch = patch_match.group(1) if patch_match else "0"
                return f"{major}.{minor}.{patch}"

        except Exception:
            pass


