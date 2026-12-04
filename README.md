# task2_ROP

《软件与系统安全》实验 2A：ROP 利用，全部在宿主机原生 x86-64 下编译与复现。

## 内容

6 道课堂题 + 1 道 CTF-wiki 选做题（write432 的 64 位版 write4）：

| 目录 | 技术 | 偏移 | 关键地址 |
| --- | --- | --- | --- |
| `src/ret2text` | 覆盖返回地址/保存 rbp，跳 `system("/bin/sh")` | 0x70 | secure=0x4005ad |
| `src/ret2shellcode` | NX 下 mmap RWX，shellcode 落可执行页 | 0x68 | buf2 运行时泄漏 |
| `src/ret2syscall` | `syscall` 直调 execve(59) | 0x68 | binsh=0x601034 |
| `src/ret2libc1` | PLT 内已有 system + 现成 /bin/sh | 0x68 | system@plt=0x400480 |
| `src/ret2libc2` | gets 写入可写段再 system | 0x68 | writable=0x601060 |
| `src/ret2libc3` | puts@got 泄漏 libc 基址 | 0x68 | 运行时计算 |
| `src/ctfwiki_write432` | write4：`mov [rdi], rsi` 写 "/bin/sh" + execve | 0x68 | data=0x601060 |

## 结构

```text
src/
  common/gadgets.py      # ROPgadget/objdump 封装（pwntools ELF.plt 在本机失效）
  <题目>/                # Makefile、target.c、gadgets.c、exploit.py、VERIFICATION.md
docs/environment.md      # 环境与 64 位适配说明
EXPERIMENT_PLAN.md       # 实验方案与执行结果更新
```

每题统一 `make` 编译、`exploit.py` 运行，验证记录见各题 `VERIFICATION.md`（全部取得 shell，`uid=636598`）。

## 运行

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

make -C src/ret2text clean all
.venv/bin/python src/ret2text/exploit.py src/ret2text/target
```

其余题目同上，目录名替换即可。libc 题（ret2libc3）默认使用本机 `/lib64/libc.so.6`，可用 `--libc` 指定。

## 说明

- 目标统一编译参数：gcc `-O0 -fno-stack-protector -fno-pie`（GCC 4.8.5 无 `-no-pie`），关闭 PIE、开启 NX、无 canary。
- 64 位与课堂 32 位版本的区别（寄存器传参、syscall 号 59、16 字节栈对齐、ret2text 的 0x70 机制）见各题 `VERIFICATION.md` 与实验报告。