# SPDX-License-Identifier: MPL-2.0
# Upstream portions are licensed under MIT. See LICENSE.
set(SRCS DummyHandlers.cpp)

if (NOT MINGW)
  list(APPEND SRCS Linux/Utils/ELFContainer.cpp)
endif()

add_library(CommonTools STATIC ${SRCS})
if (ENABLE_RUST_ELF_PROBE)
  fex_add_rust_object(CommonTools Linux/Utils/ELFProbe.rs fex_elf_probe)
  target_compile_definitions(CommonTools PRIVATE FEX_RUST_ELF_PROBE=1)
endif()
target_link_libraries(CommonTools FEXCore_Base FEXHeaderUtils)
target_include_directories(CommonTools PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})
