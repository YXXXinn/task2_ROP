# ret2libc2 验证记录

## 偏移与布局

- 返回地址偏移：`0x64`
- 第一阶段：`gets(writable)`，用 `pop ebx; ret` 平衡栈。
- 第二阶段：`system(writable)`。
- 输入数据为 `/bin/sh\x00`。

## 已验证

- Python 语法和 CLI 通过。
- 需要正式 32 位 ELF 才能确认 `pop ebx; ret` 和可写地址。
- 当前宿主机缺少 multilib，未生成正式目标。

## 正式复现

```bash
make -C src/ret2libc2 clean all
.venv/bin/python src/ret2libc2/exploit.py src/ret2libc2/target
```