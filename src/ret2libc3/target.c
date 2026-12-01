#include <stdio.h>

int main(void) {
    char s[0x60];
    gets(s);
    puts("done");
    return 0;
}