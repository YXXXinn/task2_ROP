# ret2libc3

目标中没有直接的 system 调用和 `/bin/sh` 字符串。后续需要利用 puts 泄露 libc 地址，并返回入口重新执行第二阶段 ROP。

预期保护：NX 开启，PIE 关闭。