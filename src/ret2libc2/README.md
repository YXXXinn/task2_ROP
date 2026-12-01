# ret2libc2

目标不提供可直接使用的 `/bin/sh` 字符串。后续 Exploit 需要先用 gets 写入字符串，再调用 system，并注意栈平衡。

预期保护：NX 开启，PIE 关闭。