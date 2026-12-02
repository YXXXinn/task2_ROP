# ret2text 验证记录

## 偏移

- 缓冲区：`char s[0x6c]`
- 保存的 EBP：4 字节
- 返回地址偏移：`0x6c + 4 = 0x70`

## Exploit

`exploit.py` 从 ELF 符号表读取 `secure` 地址，生成：

```text
0x70 字节填充 + secure 地址
```

脚本支持本地进程和远程目标：

```bash
.venv/bin/python src/ret2text/exploit.py src/ret2text/target
.venv/bin/python src/ret2text/exploit.py --host HOST --port PORT
```

## 已验证

在当前宿主机用 GCC 4.8.5 编译了同结构 64 位验证目标 `target64`，运行脚本后成功跳转 `secure`，程序执行了 `id` 并进入 shell。该结果验证的是偏移和脚本控制流。

## 待补

当前宿主机缺少 32 位 crt/libc，现有容器也缺少可用的 multilib 编译环境，因此正式 32 位 `target` 尚未生成。后续在匹配的 32 位 Ubuntu 环境中执行：

```bash
make -C src/ret2text clean all
.venv/bin/python src/ret2text/exploit.py src/ret2text/target
```

最终报告中使用正式 32 位目标的运行结果。