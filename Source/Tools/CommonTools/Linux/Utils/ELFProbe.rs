// SPDX-License-Identifier: MPL-2.0
#![no_std]

const NONE: u8 = 0;
const X86_64: u8 = 1;
const X86_32: u8 = 2;
const OTHER_ELF: u8 = 3;

/// # Safety
///
/// A span of at least 64 bytes must be readable for the duration of the call.
#[no_mangle]
pub unsafe extern "C" fn fex_probe_elf(data: *const u8, size: usize) -> u8 {
    if size < 64 {
        return NONE;
    }

    // Probing needs only the magic, class and two little-endian machine bytes.
    let header = unsafe { core::slice::from_raw_parts(data, 20) };
    match header {
        [0x7f, b'E', b'L', b'F', class, .., machine, 0] => match (class, machine) {
            (2, 62) => X86_64,
            (1, 3) => X86_32,
            _ => OTHER_ELF,
        },
        [0x7f, b'E', b'L', b'F', ..] => OTHER_ELF,
        _ => NONE,
    }
}
