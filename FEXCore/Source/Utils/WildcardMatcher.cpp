// SPDX-License-Identifier: MPL-2.0
// Upstream portions are licensed under MIT. See LICENSE.

#include <FEXCore/Utils/WildcardMatcher.h>

#ifdef FEX_RUST_WILDCARD
extern "C" bool fex_wildcard_matches(const char* Pattern, size_t PatternSize, const char* Text, size_t TextSize);
#endif

namespace FEXCore::Utils::Wildcard {
bool Matches(std::string_view Pattern, std::string_view Text) {
#ifdef FEX_RUST_WILDCARD
  return fex_wildcard_matches(Pattern.data(), Pattern.size(), Text.data(), Text.size());
#else
  const auto FirstStar = Pattern.find('*');
  if (FirstStar == std::string_view::npos) {
    return Pattern == Text;
  }

  const auto LastStar = Pattern.rfind('*');
  const auto Prefix = Pattern.substr(0, FirstStar);
  const auto Suffix = Pattern.substr(LastStar + 1);
  if (Text.size() < Prefix.size() + Suffix.size() || !Text.starts_with(Prefix) || !Text.ends_with(Suffix)) {
    return false;
  }
  Text.remove_prefix(Prefix.size());
  Text.remove_suffix(Suffix.size());

  // Match each literal at its earliest occurrence, keeping room for later literals.
  for (auto Start = FirstStar + 1; Start < LastStar;) {
    const auto End = Pattern.find('*', Start);
    if (End != Start) {
      const auto Literal = Pattern.substr(Start, End - Start);
      const auto Position = Text.find(Literal);
      if (Position == std::string_view::npos) {
        return false;
      }
      Text.remove_prefix(Position + Literal.size());
    }
    Start = End + 1;
  }
  return true;
#endif
}

} // namespace FEXCore::Utils::Wildcard
