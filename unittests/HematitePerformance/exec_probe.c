// SPDX-License-Identifier: MPL-2.0

#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

extern char **environ;

int main(int argc, char **argv) {
  if (argc != 3) {
    return 2;
  }

  char *const invalid_args[] = {argv[1], NULL};
  execve(argv[1], invalid_args, environ);
  if (errno != ENOEXEC) {
    perror("blank shebang");
    return 1;
  }

  const int fd = open(argv[1], O_RDONLY);
  if (fd < 0 || lseek(fd, 1, SEEK_SET) != 1) {
    perror("seek script descriptor");
    return 1;
  }
  execveat(fd, "", invalid_args, environ, AT_EMPTY_PATH);
  if (errno != ENOEXEC || lseek(fd, 0, SEEK_CUR) != 1) {
    fputs("descriptor probe changed the offset or exec error\n", stderr);
    return 1;
  }
  close(fd);

  char *const valid_args[] = {argv[2], NULL};
  execve(argv[2], valid_args, environ);
  perror("valid shebang");
  return 1;
}
