# 实验 2A ROP 利用实施方案

## 1. 实验目标与交付物

本方案用于完成《软件与系统安全》实验 2A：基于栈溢出的 ROP 利用。最终交付一个可复现、可审计、可演示的 GitHub 仓库，并在 2026-12-10 23:55 前提交 ZIP 到课程网站。

最终仓库至少包含：

- `src/`：题目源码、编译脚本、每题 Exploit 脚本和必要的运行说明。
- `reports/`：实验报告源文件与 PDF，正文不少于 4 页。
- `demo/`：演示视频或视频脚本与录制清单。
- `docs/`：环境记录、调试记录、题解对比和方法论总结。
- 根目录 `README.md`：仓库导航、复现命令、环境要求、Git 链接和完成状态。

代码必须开源并保留 GitHub 完整提交记录。最终提交 ZIP 中不加入 `.git`、临时文件、core dump、调试终端录屏中间文件和敏感信息。

## 2. 推荐目录结构

```text
task2_ROP/
├── README.md
├── src/
│   ├── common/
│   │   └── pwnlib_utils.py
│   ├── challenge_01_ret2text/
│   │   ├── source.c
│   │   ├── Makefile
│   │   ├── exploit.py
│   │   └── README.md
│   ├── challenge_02_ret2shellcode/
│   ├── challenge_03_retm2syscall/
│   ├── challenge_04_ret2libc1/
│   ├── challenge_05_ret2libc2/
│   ├── challenge_06_ret2libc3/
│   └── ctfwiki_selected/
├── reports/
│   ├── ex2A_report.md
│   ├── ex2A_report.pdf
│   └── references.md
├── demo/
│   ├── ex2A_play.mp4
│   └── recording_checklist.md
└── docs/
    ├── environment.md
    ├── debugging_notes.md
    └── methodology.md
```

目录名可根据实际课程题目文件调整，但每个题目必须独立，不得把多个 Exploit 混在一个脚本中。

## 3. 环境基线

### 3.1 基础工具

- Linux x86 用户态环境。
- `gcc` 或 `clang`，支持 `-m32`。
- `gdb`，建议配置 `pwndbg` 或 `gef`。
- `pwntools`、`ROPgadget`、`checksec`。
- `objdump`、`readelf`、`nm`、`strings`、`strace`、`file`。
- Python 3 与 `python3-venv`，避免直接污染系统 Python。

### 3.2 环境固定要求

记录并固定以下信息：

- OS 与内核版本。
- GCC/glibc 版本。
- Python 与 pwntools 版本。
- 32 位运行库是否安装。
- ASLR 状态；若题目需要关闭，必须在报告中说明仅用于本地复现。
- 每题二进制的安全保护和校验和。

推荐使用 32 位 Ubuntu 容器或 Ubuntu 16.04/20.04 兼容环境。若本机 glibc 与题目不匹配，不通过修改系统库解决，优先使用容器并记录镜像版本。

### 3.3 统一编译原则

课堂题优先使用课程提供的二进制；需要自行编译时保留 Makefile，并记录完整编译命令。不要在同一目录覆盖不同保护配置的版本，使用 `bin/` 或版本化文件名区分。

每题先运行：

```bash
file ./target
checksec --file=./target
readelf -h ./target
readelf -S ./target
```

## 4. 每题标准工作流程

所有题目统一执行以下 8 步，保证实验过程可复现：

1. **题目条件**：记录输入函数、可用代码、libc、保护机制、目标。
2. **静态分析**：用 `checksec`、IDA/objdump 确认漏洞和 gadget。
3. **动态定位**：用 GDB 确认缓冲区地址、栈帧边界和返回地址偏移。
4. **构造 payload**：明确 padding、寄存器参数、返回地址和栈平衡。
5. **本地验证**：先验证控制流，再验证 `system("/bin/sh")` 或等价目标。
6. **自动化**：用 pwntools 编写 `exploit.py`，支持本地参数和可复现日志。
7. **结果固化**：保存终端输出、关键截图和校验和。
8. **复盘**：说明失败尝试、偏移确定方法、替代利用方案和防御含义。

每个题目的 `README.md` 使用以下结构：

```markdown
# 题目名称

## 条件
## 漏洞与保护
## 偏移和地址
## Payload 布局
## Exploit 逻辑
## 运行结果
## 失败尝试与修正
## 结论
```

## 5. 课堂题目实施顺序

### 5.1 ret2text

目标：利用 `gets` 覆盖返回地址，跳转到已有的 `secure()` 或 `system("/bin/sh")` 代码。

关键内容：

- 在 `call_gets` 处断点，读取栈上缓冲区地址和 `ebp`。
- 计算 `offset = ebp - buffer_addr + 4`。
- 验证返回地址覆盖后 EIP 的精确位置。
- payload 为 `b"A" * offset + p32(target)`。
- 报告中给出栈布局图，不只贴脚本。

### 5.2 ret2shellcode

目标：把 shellcode 写入具备读、写、执行权限的区域，再让返回地址指向该区域。

关键内容：

- 确认可写且可执行的地址来自题目设计，不假设现实中常见。
- 用 `strncpy`、`gets` 或其他题目提供的能力写入 shellcode。
- 处理字符串截断、空字节和长度限制。
- 32 位 shellcode 必须匹配目标架构。
- 若 NX 开启且没有 rwx 区域，应明确说明该题不能按此方案完成，改用其他题目条件。

### 5.3 ret2syscall

目标：没有 `system` 时，通过 `int 0x80` 执行 `execve("/bin/sh", 0, 0)`。

寄存器约束：

- `eax = 0xb`
- `ebx = "/bin/sh"` 地址
- `ecx = 0`
- `edx = 0`

关键内容：

- 用 ROPgadget 搜索 `pop eax; ret`、`pop ebx; ret`、`pop ecx; ret`、`pop edx; ret` 和 `int 0x80`。
- 注意 gadget 中的垃圾地址、栈平衡和返回地址链。
- payload 布局必须逐字段标注地址和字节数。
- 若参数寄存器无法同时满足，记录并换用 ret2libc 路线。

### 5.4 ret2libc1

目标：二进制中已有 `system` 的 PLT 和 `"/bin/sh"` 字符串，构造 cdecl 栈帧。

payload 逻辑：

```text
padding + p32(system_plt) + p32(deadbeef) + p32(binsh_addr)
```

关键内容：

- 解释为什么 system 后需要一个占位返回地址。
- 确认参数位于 `[esp+4]`。
- 通过 GDB 验证 system 看到的第一个参数。
- 比较直接跳 `system` 与先构造完整栈帧的差异。

### 5.5 ret2libc2

目标：没有 `"/bin/sh"` 字符串，先调用 `gets` 写入字符串，再调用 `system`。

推荐路线：

```text
padding
+ p32(gets_plt)
+ p32(pop_ebx_ret)
+ p32(writable_addr)
+ p32(system_plt)
+ p32(deadbeef)
+ p32(writable_addr)
```

关键内容：

- `pop ebx; ret` 在这里承担 `add esp, 4` 的栈平衡作用。
- 可写地址不需要可执行。
- 证明 `gets` 返回后栈指针和参数位置正确。
- 若使用 `buf2`，说明其读写权限和地址来源。

### 5.6 ret2libc3

目标：二进制中既无 system 也无 `"/bin/sh"`，通过 PLT/GOT 泄露 libc 基地址，再二次 ROP。

第一阶段：

```text
padding + p32(puts_plt) + p32(start_addr) + p32(puts_got)
```

第二阶段：

```text
padding + p32(system_plt_or_libc_system) + p32(deadbeef) + p32(binsh_addr)
```

关键内容：

- 解释 PLT、GOT 和延迟绑定。
- 泄露 `puts` 或 `__libc_start_main` 的实际地址。
- 用 `libc_base = leaked_addr - symbol_offset` 计算基址。
- 说明如何获得与靶机匹配的 libc；不能把本机 libc 偏移当作通用答案。
- 记录 libc 版本、符号偏移和校验方法。
- 第二阶段返回 `_start` 或等价入口，重新获得控制流。

## 6. CTF-wiki 中高级选做题

从以下两类中任选一类，建议优先选择 **Medium ROP**，因为更容易在限定时间内完成完整分析：

- Medium：`/pwn/linux/user-mode/stackoverflow/x86/mediumrop/`
- Advanced：`/pwn/linux/user-mode/stackoverflow/x86/advancedrop/advanced-rop/`

选择标准：

- 题目条件清楚，能本地获取二进制和 libc。
- 至少包含一种课堂未完整覆盖的技术，例如栈迁移、SROP、ret2csu、格式化字符串辅助泄露或多阶段 ROP。
- 能在报告中比较至少两种解法。
- 不选择依赖不可获得远程服务或特殊硬件的题目。

选做题报告必须包含：题目来源、二进制信息、保护机制、漏洞根因、完整栈布局、地址/偏移计算、Exploit 分段解释、运行结果、替代方案、局限性和防御建议。

## 7. 报告方案

报告正文不少于 4 页，建议 8–12 页，结构如下：

1. 实验目的与环境。
2. 栈、函数调用和返回地址原理。
3. 二进制保护机制与 checksec 结果。
4. 6 道课堂题的分析和 Exploit。
5. CTF-wiki 选做题的深入分析。
6. 不同利用路线的对比表（以条目列表呈现，不依赖复杂排版）。
7. 调试记录与失败尝试。
8. Best Practice、方法论和防御启示。
9. 参考文献与 Git 提交链接。

写作要求：

- 所有地址标注“运行时地址”或“二进制固定地址”，避免混淆 PIE/ASLR。
- 所有偏移给出计算过程，不只给结论。
- 截图必须能辨认命令、地址和结果。
- 不把“能弹 shell”当作唯一证据，还要解释控制流为何被劫持。
- 用词严谨，避免“质量崩了”“完全没问题”等口语化表达。

## 8. 演示视频方案

视频建议 5–10 分钟，至少展示：

1. 仓库和题目文件。
2. `checksec`、反汇编和 GDB 定位偏移。
3. 一个课堂题从失败 payload 到成功 exploit 的过程。
4. ret2libc3 或 CTF-wiki 选做题的关键阶段。
5. 最终 `id`、命令执行或 flag 输出。
6. 复现命令和注意事项。

录制前固定终端字号、主题和窗口大小；视频中不要暴露 token、私钥、内部地址或个人信息。

## 9. Git 与版本管理流程

每个题目或每个里程碑单独提交，建议提交粒度：

- `chore: add experiment plan`
- `feat: add ret2text challenge and exploit`
- `fix: correct stack offset in ret2text`
- `docs: add analysis and screenshots`
- `test: verify all local exploits`

执行顺序：

1. 每完成一个可验证步骤就提交，不积累巨型提交。
2. 本地先运行 `python3 exploit.py` 和静态检查。
3. 确认没有临时文件、密钥、core dump 和视频中间文件。
4. `git status`、`git diff --check`。
5. 提交并推送 GitHub。
6. 最终创建课程要求的 ZIP，只包含源码、报告和演示视频。

## 10. 验收清单

- [ ] 6 道课堂题均有独立目录和可运行脚本。
- [ ] 每题记录 checksec、漏洞位置、偏移、payload 布局和运行结果。
- [ ] 至少完成 CTF-wiki 中级或高级 ROP 题一题。
- [ ] 报告正文超过 4 页，包含不同解法比较和方法论总结。
- [ ] 演示视频覆盖分析、调试和成功利用。
- [ ] GitHub 有完整提交记录，仓库公开。
- [ ] 最终 ZIP 使用课程要求的 `姓名_学号_EX2A` 命名。
- [ ] ZIP 内包含源码文件夹、播放视频和报告。
- [ ] ZIP 不加密、不使用 rar/7z，不包含 `.git` 和敏感信息。
- [ ] 在 2026-12-10 23:55 前完成课程网站提交。

## 11. 当前执行顺序

1. 搭建并固定 Python/pwntools/GDB 环境。
2. 获取或编写 6 道课堂题目标。
3. 完成 ret2text，并验证偏移和脚本。
4. 依次完成 ret2shellcode、ret2syscall、ret2libc1/2/3。
5. 完成 CTF-wiki 选做题。
6. 编写报告、录制视频。
7. 全量复现、检查仓库、推送 GitHub。
8. 生成最终 ZIP 并提交课程网站。
## 12. 执行结果更新（2026-12-04）

- **架构决策**：原计划依赖 32 位环境（`-m32`、`int 0x80`、栈传参）。实际执行时宿主机（CentOS 7）无 32 位 crt/libc，现有容器无法可靠提供 multilib 编译环境，经确认后改为**全部题目在宿主机原生 x86-64 下编译与复现**，保护配置保持 非 PIE + NX + 无 canary 不变。每题适配点见对应 VERIFICATION.md。
- **状态**：7 道题（6 课堂题 + CTF-wiki write4）全部完成并验证取得 shell（`uid=636598(yuxin21)`），GDB 逐题确认控制流。
- **工具链差异**：见 `docs/environment.md`「题目架构决策」与「pwntools 注意事项」小节（pwntools 4.12.0 `ELF.plt` 在 unicorn 上失效，改用 objdump/ROPgadget 解析；gadget 由每题 `gadgets.c` 内嵌提供）。
- **待办**：报告（≥4 页）、演示视频、最终 ZIP、课程网站提交（2026-12-10 23:55 前）。
