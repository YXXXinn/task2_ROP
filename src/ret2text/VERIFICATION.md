# ret2text 验证记录（x86-64）

## 目标程序

- ELF64，关闭 PIE，开启 NX（`GNU_STACK` 为 RW），无 canary。
- 编译：gcc 4.8.5 `-O0 -fno-stack-protector -fno-pie`。
- `main` 反汇编（`objdump -d`）：`sub $0x70,%rsp`、`lea -0x70(%rbp),%rax`，即栈上缓冲区为 0x70 字节，位于 `rbp-0x70`。
- `secure` @ `0x4005ad`，内部 `system("/bin/sh")`（`system@plt` @ `0x400480`）。

栈帧布局：

| 偏移 | 内容 |
| --- | --- |
| `rbp-0x70` .. `rbp-1` | 缓冲区 `s[0x6c]`（栈上实际留 0x70） |
| `rbp+0x00` | 保存的 rbp |
| `rbp+0x08` | 返回地址 |

## 偏移：0x70（适配说明）

32 位教科书的偏移为 `0x6c + 4 = 0x70`，正好覆盖返回地址。64 位下相同偏移 0x70 覆盖的是**保存的 rbp**，返回地址位于偏移 0x78。直接覆盖返回地址（0x78）在本实验环境不可行，原因和最终采用的路径如下。

### 为什么 0x78 直接覆盖失败

64 位 SysV 调用约定要求函数入口处 `rsp ≡ 8 (mod 16)`（`call` 压入 8 字节返回地址所致）。`main` 正常返回时 `retq` 弹出的返回地址在其栈帧 `rbp+8`，之后 `rsp = rbp+0x10 ≡ 0 (mod 16)`。因此经 `ret` 进入 `secure` 时 `rsp ≡ 0`，`secure` 内 `push rbp` 后调用 `system@plt`，`system` 入口 `rsp ≡ 0 (mod 16)`，不满足约定；glibc 2.17 的 `system` 内部使用 `movaps` 对齐指令，直接 SEGV。

GDB 实测（0x78 覆盖）：`system@plt` 以 `rsp = 0x7fffffffd890`（≡0 mod 16）进入，随后 movaps 崩溃，未产生 shell。

### 采用的路径：0x70 + gets 尾部 NUL 截断

payload 恰为 0x78 字节（0x70 填充 + 8 字节 `0x4005ad`），因此 `0x4005ad` 写入 `rbp+0`（保存的 rbp 槽），`gets` 在 payload 之后追加的 `\x00` 截断了 `rbp+8` 处原返回地址的最低字节。原返回地址为 `__libc_start_main` 调用 `main` 处的下一条指令 `libc+0x22365`，最低字节被改为 0 后成为 `libc+0x22300`。

`main` 末尾 `leaveq; retq` 后：
1. `retq` 跳到 `libc+0x22300`（此处为 `and $0x14,%al` 的指令中间位置），随后指令流经 `__libc_start_main` 尾部若干无副作用的指令（`mov %rdx,0x8(%rsp)` 写入的是已废弃的栈帧区域），收敛到 `libc+0x2234b`：`test %rbp,%rbp`。此时 `rbp` 为我们覆盖的 `0x4005ad`（非 0），不跳转。
2. 到达 `libc+0x22363`：`callq *%rbp` —— 以**真正的 call 语义**调用 `0x4005ad`（`secure`），`rsp ≡ 8 (mod 16)`，满足对齐约定。
3. `secure` 内 `system("/bin/sh")` 正常执行，取得 shell。

该路径具有确定性：ASLR 只随机化 libc 基址的高位页，`libc+0x22365` 的低 12 位固定，截断后恒落在 `libc+0x22300`。

GDB 实测：`secure` 以 `rsp = 0x7fffffffd898`（≡8 mod 16）进入，`[rsp] = 0x00007ffff7a30365`（`callq *%rbp` 压入的返回地址，即截断前的原返回地址），随后打印 `SECURE HIT` 并进入 shell。

## 运行

```bash
make -C src/ret2text clean all
.venv/bin/python src/ret2text/exploit.py src/ret2text/target
```

## 已验证（2026-12-04，本机）

- 偏移 `0x70`、`secure=0x4005ad`。
- 连跑多次均取得 shell，`id` 输出 `uid=636598(yuxin21)`；控制流路径与上述机制一致（GDB 复现）。