# ret2shellcode 验证记录

## 偏移与地址

- 栈缓冲区：`char s[0x60]`
- 返回地址偏移：`0x64`
- `buf2`：全局可写数组，ELF 符号地址由脚本读取
- payload：shellcode + NOP 填充 + `buf2` 地址

## 脚本

```bash
.venv/bin/python src/ret2shellcode/exploit.py src/ret2shellcode/target
```

脚本使用 pwntools 根据 ELF 架构生成 shellcode，适合正式 32 位目标。

## 已验证

- Python 语法和 CLI 通过。
- 本机 64 位同结构目标成功生成 payload，偏移 `0x64`，并跳转到 `buf2`。
- 64 位验证目标在跳转到 `buf2` 后因 `.bss` 页不可执行而 SIGSEGV，说明控制流已到达目标地址，但该验证目标的 `.bss` 不满足 shellcode 执行条件。

## 待补

当前宿主机缺少 32 位 crt/libc，无法生成正式 `target`。在匹配的 32 位环境中运行：

```bash
make -C src/ret2shellcode clean all
.venv/bin/python src/ret2shellcode/exploit.py src/ret2shellcode/target
```

最终报告采用正式 32 位目标的 shell 输出。