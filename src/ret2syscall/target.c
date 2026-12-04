#include <stdio.h>
#include <string.h>

char binsh[] = "/bin/sh";

int main(void) {
    char s[0x60];
    gets(s);
    puts("done");
    return 0;
}