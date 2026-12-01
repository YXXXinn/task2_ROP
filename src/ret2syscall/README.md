# ret2syscall

输入覆盖返回地址后，使用 `int 0x80` 执行 `execve("/bin/sh", 0, 0)`。`/bin/sh` 字符串由 Exploit 写入可写区域或由现有数据提供。

预期保护：NX 开启，PIE 关闭。