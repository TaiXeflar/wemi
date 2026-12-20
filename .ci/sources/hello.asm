

; SPDX-License-Identifier: LicenseRef-MITNC-1.0
; Copyright (c) 2024-2026 TaiXeflar
; This software is released under the MITNC-1.0 License.


option casemap:none

extern ExitProcess:proc

.code

main proc
    sub rsp, 40
    xor ecx, ecx
    call ExitProcess
main endp

end
