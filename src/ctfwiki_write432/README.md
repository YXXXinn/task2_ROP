# CTF-wiki 选做题：write432

## 题目来源

CTF-wiki x86 medium ROP 的 `write432` 思路：目标没有现成 `/bin/sh`，需要用 ROP gadget 将字符串写入可写数据段，再执行 `execve("/bin/sh", 0, 0)`。

## 本地目标

- `target.c`：`gets` 溢出入口和可写 `data` 数组。
- 返回地址偏移：`0x64`。
- 32 位正式目标预期关闭 PIE、开启 NX。

## Exploit 思路

1. 用 `pop ecx; pop edx; ret` 和 `mov [ecx], edx; ret` 写入 `/bin/sh` 前四字节。
2. 写入后四字节。
3. 设置 `eax=11`、`ebx=data`、`ecx=0`、`edx=0`。
4. 执行 `int 0x80`。

## 运行

```bash
make -C src/ctfwiki_write432 clean all
.venv/bin/python src/ctfwiki_write432/exploit.py src/ctfwiki_write432/target
```

## 当前验证

- Python 语法和 CLI 已通过。
- 当前宿主机缺少 32 位 multilib，正式动态验证需在匹配的 32 位 Ubuntu 环境完成。
- 最终报告需补充正式目标的 checksec、gadget 地址和 shell 输出。