#include <stdio.h>

char binsh[] = "/bin/sh";

void secure(void) {
    system("echo not-shell");
}

int main(void) {
    char s[0x60];
    gets(s);
    puts("done");
    return 0;
}