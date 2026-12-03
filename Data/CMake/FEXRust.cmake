# SPDX-License-Identifier: MPL-2.0
if (NOT CMAKE_SYSTEM_NAME STREQUAL "Linux" OR CMAKE_CROSSCOMPILING)
  message(FATAL_ERROR "The Rust fast paths require a native Linux build")
endif()
find_program(FEX_RUSTC NAMES rustc)
if (NOT FEX_RUSTC)
  message(FATAL_ERROR "The Rust fast paths require rustc")
endif()

function(fex_add_rust_object target source crate)
  set(input "${CMAKE_CURRENT_SOURCE_DIR}/${source}")
  set(output "${CMAKE_CURRENT_BINARY_DIR}/${crate}.o")
  add_custom_command(OUTPUT "${output}"
    COMMAND "${FEX_RUSTC}" --edition=2021 --crate-type=lib --emit=obj --crate-name=${crate}
      -C opt-level=3 -C panic=abort -C relocation-model=pic "${input}" -o "${output}"
    DEPENDS "${input}"
    VERBATIM)
  set_source_files_properties("${output}" PROPERTIES GENERATED TRUE EXTERNAL_OBJECT TRUE)
  target_sources(${target} PRIVATE "${output}")
endfunction()
