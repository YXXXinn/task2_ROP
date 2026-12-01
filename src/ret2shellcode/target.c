#include <stdio.h>
#include <string.h>

char buf2[0x100];

int main(void) {
    char s[0x60];
    gets(s);
    strncpy(buf2, s, sizeof(buf2) - 1);
    puts("done");
    return 0;
}