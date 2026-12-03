# ret2libc1 验证记录

## 偏移与布局

- 返回地址偏移：`0x64`
- payload：`padding + system PLT + 占位返回地址 + /bin/sh 地址`
- 32 位下 system 参数位于 `[esp+4]`。

## 已验证

- Python 语法和 CLI 通过。
- 本机 64 位验证目标缺少 `system` PLT，不能用于动态验证。
- 正式 32 位目标需在匹配环境编译后运行。

## 正式复现

```bash
make -C src/ret2libc1 clean all
.venv/bin/python src/ret2libc1/exploit.py src/ret2libc1/target
```