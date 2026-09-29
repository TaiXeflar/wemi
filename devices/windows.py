# SPDX-License-Identifier: MIT
# Copyright (c) 2026-${year} WEMI Contributors
# This software is released under the MIT License.
# https://opensource.org/licenses/MIT

from pathlib import Path
import json, sys, os
from textwrap import dedent
from concurrent.futures import ThreadPoolExecutor

from SDKs.refs import FindSDK
from SDKs import *
from utils import message, tic_toc, config
from tasks import seh, ModulesObject, ProgressDisplay, modules_object_json_encoder
from .windows_checks import WindowsCheck

class WindowsNT:
    _SDK_REGISTRY: dict[str, type[FindSDK]] = { }

    if config.ADD_MODULES or not config.NO_MODULES:
        _SDK_REGISTRY.update({"Modules": AddModules})

    _SDK_REGISTRY.update({
        "TheRock": FindTheRock,
        "HIP": FindHIPSDK,
        "CUDA": FindCUDA,
        "CUDA-X": FindCUDAX,
        "oneAPI": FindOneAPI,
        "VS20XX": FindVS20XX,
        "UCRT": FindUCRT,
        # "MSMPI": FindMSMPI,
        # "MPISDK": FindMSMPISDK,
        "Cangjie": FindCangjie,
        "GMT": FindGMT,
        "MATLAB": FindMATLAB,
        "Strawberry": FindStrawberryPerl,
    })

    # Experimential
    if config.EXP_MIHOYO_SDK:
        _SDK_REGISTRY.update({"MiHoYo": FindMiHoYo})


    @tic_toc("Configuring Done")
    def __init__(self, modules_only:bool=None, /, *, n_jobs:int=1):
        WindowsCheck()

        self.info: dict[str, FindSDK] = {}

        self.progress: ProgressDisplay = ProgressDisplay()
        self._reports: list[str] = []
        raw_target_sdks = getattr(config, "ENABLE_SDKS", [])
    
        target_sdks: list[str] = []

        if modules_only: 
            target_sdks.append('modules')

        if not modules_only:
            if config.ADD_MODULES or not config.NO_MODULES:
                target_sdks.append("modules")

            if not raw_target_sdks:
                target_sdks.extend(
                    name
                    for name in self._SDK_REGISTRY
                    if name.lower() != "modules"
                )
                message(" -- WEMI Enabled All SDK scanning.")
            else:
                target_sdks.extend(raw_target_sdks)
                message(f" -- WEMI Selected SDKs: {target_sdks}")

        if not target_sdks:
            message('WARNING', dedent(f'''\
                No SDKs specified. Progress terminating.
                '''))
            sys.exit(0)

        _j = self.check_max_njobs(cpu=n_jobs)

        if _j == 1:
            self.sdk_scan_single_thread(*target_sdks, progress_display=self.progress)
        else:
            self.sdk_scan_multi_thread(*target_sdks, progress_display=self.progress, n_jobs=_j)

        for sdk in self.info.values():
            contents = sdk._reports
            self._reports.extend(contents)

        for msg in self._reports:
            message(msg)


        self.rules: list[ModulesObject] = []
        try:
            for sdk in self.info.values():
                if sdk.rules:
                    self.rules.extend(sdk.rules)

        except KeyboardInterrupt as e:
            seh.unwind(type(e), e, e.__traceback__)

    @tic_toc("Generating Done")
    def export(self):
        cache = Path("build/cache.json")
        cache.parent.mkdir(parents=True, exist_ok=True)

        try:
            with cache.open("w", encoding="utf-8") as f:
                f.write(
                    json.dumps(
                        self.rules, default=modules_object_json_encoder, indent=4
                    )
                )

        except PermissionError:
            raise PermissionError(
                dedent("""\
                WEMI cannot export build rules with Permission error occured.
                """)
            )
        except Exception as e:
            print(e)

    def sdk_scan_single_thread(self, *SDKs:str, progress_display:ProgressDisplay):

        registry_lower = {k.lower(): v for k, v in self._SDK_REGISTRY.items()}
        
        for sdk_name in SDKs:

            sdk_class = registry_lower.get(sdk_name.lower())
            if sdk_class is None:
                message(f"[Warning] Cannot Find SDK type'{sdk_name}'.")
                continue

            if sdk_name.lower() == 'modules':
                self.info[sdk_name] = sdk_class(config.MODULE_ZIP_VERSION, progress_display=progress_display)
                continue

            self.info[sdk_name] = sdk_class(progress_display=progress_display)

    def sdk_scan_multi_thread(self, *SDKs:str, progress_display:ProgressDisplay, n_jobs:int=4):

        registry_lower = {k.lower(): v for k, v in self._SDK_REGISTRY.items()}

        # Modules 先同步建立。
        if "modules" in [name.lower() for name in SDKs]:
            modules_class = registry_lower.get("modules")

            if modules_class is not None:
                self.info["modules"] = modules_class(
                    config.MODULE_ZIP_VERSION,
                    progress_display=progress_display,
                )


        # 其餘 SDK 才平行掃描。
        sdk_targets: list[tuple[str, type[FindSDK]]] = []

        for sdk_name in SDKs:
            if sdk_name.lower() == "modules":
                continue

            sdk_class = registry_lower.get(sdk_name.lower())

            if sdk_class is None:
                message(f"[Warning] Cannot Find SDK type'{sdk_name}'.")
                continue

            sdk_targets.append((sdk_name, sdk_class))


        # Keep deterministic order.
        # The SDK print out needs a convention to follow the SDK dict orders.
        with ThreadPoolExecutor(max_workers=n_jobs) as executor:
            futures = {
                sdk_name: executor.submit(
                    sdk_class,
                    progress_display=progress_display,
                )
                for sdk_name, sdk_class in sdk_targets
            }

            for sdk_name, future in futures.items():
                self.info[sdk_name] = future.result()

    def check_max_njobs(self, cpu:int): #noqa
        cpu_max = os.cpu_count()    
        if (
            not isinstance(cpu, int)
            or cpu < -1
            or cpu == 0
            or cpu > cpu_max
        ):
            raise ValueError(dedent(f'''\
            WEMI cannot recieve CPU max workers with:
             - less then -1
             - required cpu core = 0
             - required cpu core > current cpu max

             >>> traceback: You required CPU core is {cpu} core(s)
            '''))

        _j = cpu_max if cpu == -1 else cpu


        return _j

    