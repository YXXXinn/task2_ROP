#include <stdio.h>

char writable[0x20];

void secure(void) {
    system("echo not-shell");
}

int main(void) {
    char s[0x60];
    gets(s);
    puts("done");
    return 0;
}