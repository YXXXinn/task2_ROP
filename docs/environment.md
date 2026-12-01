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

## 32 位题目说明

当前宿主机未检测到 `/lib32` 或 `/usr/lib32`，且有 Docker。宿主机 GCC 4.8.5 缺少 32 位 crt 和 libc，无法本地编译 `-m32` 目标。本机现有 Ubuntu 镜像没有 GCC，且该镜像的 apt 源签名异常，暂不能作为编译环境。后续题目如果是 32 位 ELF，优先使用与题目 glibc 匹配且已安装 `gcc-multilib` 的 Ubuntu 容器运行和调试，不把宿主机的 64 位库或 glibc 强行混入题目环境。实际使用的镜像和命令需在对应题目的 README 中记录。

## 验收结果

- [x] Python 虚拟环境已创建。
- [x] pwntools 可导入。
- [x] pwntools CLI 可执行。
- [x] ROPgadget 可执行。
- [x] GDB 可执行。
- [x] 依赖版本已固定。
- [x] Docker 可用于后续 32 位兼容环境。