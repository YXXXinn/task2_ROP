# ret2shellcode

NX 开启，栈不可执行。`main` 用 `mmap` 申请 RWX 页 `buf2` 并打印地址，`gets` 读入栈后经 `strncpy` 复制到 `buf2`，返回地址被覆盖为 `buf2` 后执行 shellcode。

预期保护：NX 开启，PIE 关闭。详细适配与地址见 `VERIFICATION.md`。