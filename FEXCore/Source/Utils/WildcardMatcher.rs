// SPDX-License-Identifier: MPL-2.0

#![no_std]

fn matches(pattern: &[u8], text: &[u8]) -> bool {
    let mut literals = pattern.split(|&byte| byte == b'*');
    let prefix = literals.next().unwrap_or_default();
    let Some(suffix) = literals.next_back() else {
        return prefix == text;
    };
    let Some(mut remaining) = text
        .strip_prefix(prefix)
        .and_then(|text| text.strip_suffix(suffix))
    else {
        return false;
    };

    // Taking the earliest match leaves the rest of the string available to later literals.
    for literal in literals.filter(|literal| !literal.is_empty()) {
        let Some(position) = remaining
            .windows(literal.len())
            .position(|window| window == literal)
        else {
            return false;
        };
        let Some(tail) = remaining.get(position + literal.len()..) else {
            return false;
        };
        remaining = tail;
    }
    true
}

/// # Safety
///
/// Each nonempty span must point to readable bytes for the duration of this call.
#[no_mangle]
pub unsafe extern "C" fn fex_wildcard_matches(
    pattern: *const u8,
    pattern_len: usize,
    text: *const u8,
    text_len: usize,
) -> bool {
    let pattern = if pattern_len == 0 {
        &[]
    } else {
        unsafe { core::slice::from_raw_parts(pattern, pattern_len) }
    };
    let text = if text_len == 0 {
        &[]
    } else {
        unsafe { core::slice::from_raw_parts(text, text_len) }
    };
    matches(pattern, text)
}
