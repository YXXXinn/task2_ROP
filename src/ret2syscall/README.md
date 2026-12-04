# ret2syscall

输入覆盖返回地址后，用 64 位 `syscall` 指令执行 `execve("/bin/sh", 0, 0)`（rax=59，参数 rdi/rsi/rdx）。`/bin/sh` 字符串由目标 ELF `.data` 提供。

预期保护：NX 开启，PIE 关闭。详细适配与地址见 `VERIFICATION.md`。