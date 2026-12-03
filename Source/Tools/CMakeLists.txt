# SPDX-License-Identifier: MPL-2.0
# Upstream portions are licensed under MIT. See LICENSE.
add_subdirectory(CommonTools)

if (NOT MINGW)
  if (BUILD_FEXCONFIG AND NOT BUILD_FEX_RUNTIME_ONLY)
    find_package(Qt6 COMPONENTS Qml Quick Widgets QUIET)
    if (NOT Qt6_FOUND)
      find_package(Qt5 COMPONENTS Qml Quick Widgets REQUIRED)
    endif()

    add_subdirectory(FEXConfig/)
  endif()

  if (ENABLE_GDB_SYMBOLS AND NOT BUILD_FEX_RUNTIME_ONLY)
    add_subdirectory(FEXGDBReader/)
  endif()

  if (NOT BUILD_STEAM_SUPPORT AND NOT BUILD_FEX_RUNTIME_ONLY)
    add_subdirectory(FEXRootFSFetcher/)
  endif()

  add_subdirectory(FEXGetConfig/)
  add_subdirectory(FEXServer/)
  if (NOT BUILD_FEX_RUNTIME_ONLY)
    add_subdirectory(FEXBash/)
    add_subdirectory(pidof/)
  endif()
  add_subdirectory(FEXOfflineCompiler/)
  if (NOT BUILD_FEX_RUNTIME_ONLY OR BUILD_TESTING)
    add_subdirectory(CodeSizeValidation/)
  endif()
  add_subdirectory(LinuxEmulation/)

  add_subdirectory(FEXInterpreter/)
  if (BUILD_TESTING)
    add_subdirectory(TestHarnessRunner/)
  endif()
endif()
