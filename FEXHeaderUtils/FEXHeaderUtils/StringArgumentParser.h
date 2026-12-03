// SPDX-License-Identifier: MPL-2.0
// Upstream portions are licensed under MIT. See LICENSE.
#pragma once
#include <FEXCore/fextl/vector.h>
#include <string_view>

namespace FHU {

static inline std::string_view TakeArgument(std::string_view& Remaining) {
  const auto Start = Remaining.find_first_not_of(' ');
  if (Start == std::string_view::npos) {
    Remaining = {};
    return {};
  }

  Remaining.remove_prefix(Start);
  const auto End = Remaining.find(' ');
  const auto Argument = Remaining.substr(0, End);
  Remaining.remove_prefix(Argument.size());
  return Argument;
}

/**
 * @brief Parses a string of arguments, returning a vector of string_views.
 *
 * @param ArgumentString The string of arguments to parse
 *
 * @return The array of parsed arguments
 */
static inline fextl::vector<std::string_view> ParseArgumentsFromString(const std::string_view ArgumentString) {
  fextl::vector<std::string_view> Arguments;

  auto Remaining = ArgumentString;
  for (auto Argument = TakeArgument(Remaining); !Argument.empty(); Argument = TakeArgument(Remaining)) {
    Arguments.emplace_back(Argument);
  }

  return Arguments;
}
} // namespace FHU
