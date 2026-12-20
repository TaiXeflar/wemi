

// SPDX-License-Identifier: LicenseRef-MITNC-1.0
// Copyright (c) 2024-2026 TaiXeflar
// This software is released under the MITNC-1.0 License.


#include <stdio.h>
#include "hello_lib.h"

int main(void)
{
    const int result = wemi_add(20, 22);

    if (result != 42) {
        fprintf(stderr, "Unexpected result: %d\n", result);
        return 1;
    }

    puts("WEMI MSVC library smoke test passed.");
    return 0;
}
