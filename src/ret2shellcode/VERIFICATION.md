# ret2shellcode 验证记录（x86-64）

## 目标程序

- ELF64，关闭 PIE，NX **开启**（`GNU_STACK` 为 RW），无 canary。
- 编译：gcc 4.8.5 `-O0 -fno-stack-protector -fno-pie`。
- `main`：`char s[0x60]`，`gets(s)` 后 `strncpy(mmap_buf, s, 0xff)`。
- 由于 NX 开启（与 32 位课堂版依赖可执行栈不同），`target.c` 用 `mmap(NULL, 0x1000, PROT_READ|PROT_WRITE|PROT_EXEC, MAP_PRIVATE|MAP_ANONYMOUS)` 申请一块 **RWX** 页 `buf2` 并打印其运行时地址：`buf2: 0x...`。

## 偏移与布局

- 栈缓冲区 `s[0x60]`，保存的 rbp 8 字节，返回地址偏移 `0x60 + 8 = 0x68`。
- payload：`shellcode（≤0x68 字节）+ NOP 填充至 0x68 + buf2 地址（8 字节）`。
- `gets` 写入后返回地址被覆盖为 `buf2`；`strncpy` 把栈上内容原样复制到 `buf2`，`main` 返回后跳转 `buf2` 执行 shellcode。

## 脚本

```bash
make -C src/ret2shellcode clean all
.venv/bin/python src/ret2shellcode/exploit.py src/ret2shellcode/target
```

- shellcode 由 pwntools 按目标架构生成：`asm(shellcraft.sh())`（amd64）。
- `buf2` 地址由程序启动时打印的 `buf2: 0x...` 解析得到（ASLR 下必须运行时获取）。

## 已验证（2026-12-04，本机）

- 偏移 `0x68`，每次运行自动解析 `buf2` 并跳转执行。
- 连跑多次均取得 shell，`id` 输出 `uid=636598(yuxin21)`。