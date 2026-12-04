#include <stdio.h>

char data[0x40];

int main(void) {
    char s[0x60];
    gets(s);
    puts("done");
    return 0;
}