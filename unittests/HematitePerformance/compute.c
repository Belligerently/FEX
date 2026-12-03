// SPDX-License-Identifier: MPL-2.0

#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>

int main(void) {
  static uint32_t Table[65536];
  uint32_t State = 1;
  uint64_t Sum = 0;

  for (unsigned Index = 0; Index < 20000000; ++Index) {
    State ^= State << 13;
    State ^= State >> 17;
    State ^= State << 5;
    const unsigned Slot = State >> 16;
    Table[Slot] += State;
    Sum += Table[Slot];
  }

  printf("%" PRIu64 "\n", Sum);
  return 0;
}
