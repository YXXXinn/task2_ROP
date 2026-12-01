# ret2text

本地教学目标。`main` 使用 `gets` 读取输入，`secure` 中直接调用 `system("/bin/sh")`。

预期保护：NX 开启，其他保护关闭。编译后先运行 `checksec`，第二阶段再定位返回地址偏移。