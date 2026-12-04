#include <stdio.h>
#include <string.h>
#include <sys/mman.h>

void *mmap_buf;

int main(void) {
    mmap_buf = mmap(NULL, 0x1000, PROT_READ | PROT_WRITE | PROT_EXEC,
                    MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    printf("buf2: %p\n", mmap_buf);
    char s[0x60];
    gets(s);
    strncpy(mmap_buf, s, 0xff);
    puts("done");
    return 0;
}