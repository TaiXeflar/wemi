

// SPDX-License-Identifier: LicenseRef-MITNC-1.0
// Copyright (c) 2024-2026 TaiXeflar
// This software is released under the MITNC-1.0 License.


#include <hip/hip_runtime.h>

#include <cstdio>

__global__ void hello_kernel()
{
}

int main()
{
    std::puts("Hello from the HIP host compiler.");
    return 0;
}
