

// SPDX-License-Identifier: LicenseRef-MITNC-1.0
// Copyright (c) 2024-2026 TaiXeflar
// This software is released under the MITNC-1.0 License.


#include <cuda_runtime.h>

__global__ void set_value(int* output)
{
    output[0] = 42;
}

int main()
{
    int* device_value = nullptr;

    cudaError_t result =
        cudaMalloc(reinterpret_cast<void**>(&device_value), sizeof(int));

    if (result != cudaSuccess) {
        return 1;
    }

    set_value<<<1, 1>>>(device_value);

    result = cudaDeviceSynchronize();

    cudaFree(device_value);

    return result == cudaSuccess ? 0 : 1;
}
