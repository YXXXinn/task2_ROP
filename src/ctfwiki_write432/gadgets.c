void useful_gadgets(void) {
    __asm__("pop %rax; ret\n"
            "pop %rdi; ret\n"
            "pop %rsi; ret\n"
            "pop %rdx; ret\n"
            "mov %rsi, (%rdi); ret\n"
            "syscall\n");
}