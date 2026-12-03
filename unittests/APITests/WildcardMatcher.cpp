// SPDX-License-Identifier: MPL-2.0
// Upstream portions are licensed under MIT. See LICENSE.
#include <FEXCore/fextl/string.h>
#include <FEXCore/Utils/Allocator.h>
#include <FEXCore/Utils/WildcardMatcher.h>
#include <catch2/catch_test_macros.hpp>

using namespace FEXCore::Utils::Wildcard;

TEST_CASE("Singular regex") {
  CHECK(Matches("a", "a"));
  CHECK(Matches("a*", "a*"));
  CHECK(Matches("a*", "aaaaaaa"));
}

TEST_CASE("Concat regex") {
  CHECK(Matches("aaa", "aaa"));
  CHECK(Matches("ab", "ab"));
  CHECK(!Matches("a", "ab"));
  CHECK(!Matches("ab", "a"));
}
TEST_CASE("Wildcard beginning end") {
  CHECK(Matches("a*", "a"));
  CHECK(Matches("*a", "a"));
  CHECK(Matches("*a*", "a"));
}
TEST_CASE("Wildcard middle") {
  CHECK(Matches("test*pattern", "test__pattern"));
}

TEST_CASE("Wildcard mult") {
  CHECK(Matches("test*pattern*more", "test__pattern__more"));
  CHECK(Matches("test**pattern", "test_pattern"));
}

TEST_CASE("Wildcard regex simple") {
  CHECK(Matches("*", ""));
  CHECK(Matches("*", "setup.json"));
  CHECK(Matches("test*pattern", "test__pattern"));
  CHECK(!Matches("setup.*", "setupjson"));
  CHECK(Matches("setup*", "setup.json"));
  CHECK(Matches("setup*", "setup/setup.json"));
  CHECK(Matches("*setup*", "setup/setup.json"));
}


TEST_CASE("FEX regex") {
  CHECK(Matches("*Config*", "/home/ubuntu/.fex-emu/Config.json"));
  CHECK(Matches("*Config.json", "/home/ubuntu/.fex-emu/Config.json"));
}

TEST_CASE("Wildcard matching keeps literal order without recursive backtracking") {
  CHECK(Matches("", ""));
  CHECK(!Matches("", "a"));
  CHECK(!Matches("abc*bc", "abc"));
  CHECK(Matches("a**b*a", "abba"));
  CHECK(!Matches("a**b*a", "aabaX"));
  CHECK(Matches(std::string_view("a*\0z", 4), std::string_view("ab\0z", 4)));

  fextl::string Pattern;
  for (int Index = 0; Index < 20; ++Index) {
    Pattern += "*a";
  }
  Pattern += "*b";
  CHECK(!Matches(Pattern, fextl::string(80, 'a') + "bba"));
  CHECK(Matches(Pattern, fextl::string(80, 'a') + "b"));
}
