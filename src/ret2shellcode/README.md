# ret2shellcode

全局数组 `buf2` 位于可执行数据段。输入先经 `gets` 写入栈，再由 `strncpy` 复制到 `buf2`。

预期保护：NX 和 PIE 关闭，适合本地演示 shellcode 写入与跳转。