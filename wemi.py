
# SPDX-License-Identifier: LicenseRef-MITNC-1.0
# Copyright (c) 2024-2026 TaiXeflar
# This software is released under the MITNC-1.0 License.


import sys
sys.dont_write_bytecode = True

def main():

    from utils.argparse_handler import args_update
    from tasks.driver import Driver
    from utils import config
    from tasks import seh

    args_update()
    seh.setup_excepthook()

    try:
        Driver.run(config.DEFAULT_TASK)
    except Exception as e:
        seh.unwind(type(e), e, e.__traceback__)
        raise SystemExit(1)

if __name__ == "__main__":
    main()
