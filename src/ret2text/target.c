#include <stdio.h>

void secure(void) {
    system("/bin/sh");
}

int main(void) {
    char s[0x6c];
    gets(s);
    puts("done");
    return 0;
}