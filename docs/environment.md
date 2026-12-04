# 实验 2A 环境记录

## 当前机器

- OS：CentOS Linux 7
- Kernel：Linux 5.10 x86_64
- 系统 Python：3.9.18
- 系统 GDB：GNU gdb 7.6.1
- Docker：可用
- 系统 glibc：2.17

## 隔离环境

仓库本地虚拟环境：

```text
/ssd3/yuxinxin/MODELS/task2/task2_ROP/.venv
```

环境不提交到 Git，`.venv/` 已写入 `.gitignore`。依赖版本由 `requirements.txt` 固定。

## 已安装并验证

- pwntools 4.12.0
- ROPgadget 7.4
- capstone 5.0.1
- psutil 5.9.8

可用命令：

```bash
.venv/bin/python -c "import pwn; print('pwntools import ok')"
.venv/bin/pwn version
.venv/bin/ROPgadget --version
gdb --version
```

注意：当前 pwntools 版本的 `context.local` 接口与部分旧教程不同，不需要依赖 `context.local.arch` 做环境验证。

## 复现安装

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## 题目架构决策：全部在 x86-64 下完成

原方案计划用 32 位（`-m32` + `int 0x80`/`system` 栈传参…）。执行时确认宿主机缺少 32 位 crt/libc（无 `/lib32`、`/usr/lib32`），现有容器也无法可靠提供 multilib 编译环境，因此最终决策：**全部 7 道题改为在宿主机原生 x86-64 下编译与复现**（GCC 4.8.5 `-O0 -fno-stack-protector -fno-pie`，非 PIE + NX + 无 canary）。每题的 64 位适配点（寄存器传参、`syscall` 号 59、16 字节栈对齐、`mov qword ptr [rdi], rsi` 等）记录在各题 VERIFICATION.md 与报告 §4。

## pwntools 注意事项（本环境实测）

- `ELF.plt` / `ELF.got` 查询 PLT 时 pwntools 4.12.0 依赖的 unicorn 报 `Invalid argument (UC_ERR_ARG)`，PLT 表无法填充（仅为警告日志，`elf.get_section_by_name` 等其余功能正常）。改用 `src/common/gadgets.py`：`plt_addr()` 直接解析 `objdump -d` 输出，`find_gadgets()` 调用 ROPgadget CLI，`ret_gadget()` 找裸 `ret`。
- `ROP.find_gadget()` 在本环境结果不稳定，统一用上述 `find_gadgets()`。
- 需要 gadget 的题目（ret2syscall、ret2libc1/2/3、write4）由对应目录 `gadgets.c` 的 `useful_gadgets()` 提供（`__asm__("pop %rdi; ret\n")` 等），编译进 `.text`，地址固定。

## 验收结果

- [x] Python 虚拟环境已创建。
- [x] pwntools 可导入。
- [x] pwntools CLI 可执行。
- [x] ROPgadget 可执行。
- [x] GDB 可执行。
- [x] 依赖版本已固定。
- [x] 全部 7 道题在宿主机 x86-64 下编译并验证取得 shell（2026-12-04）。