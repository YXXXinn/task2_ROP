# ret2libc1

`secure` 中保留 system 调用但参数不是 shell。二进制需在后续分析阶段确认 system PLT 和可用的 `/bin/sh` 数据。

预期保护：NX 开启，PIE 关闭。