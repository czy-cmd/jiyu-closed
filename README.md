# 极域脱控器（jiyu-closed）

课堂管理软件（极域电子教室 V6）学生端脱控工具：冻结教师端画面、拦截远程控制、隐藏教师窗口，同时保持教师端显示在线。

- 下载页：https://czy-cmd.github.io/jiyu-closed/
- 作者：czy-cmd
- 版本：v0.2（安装程序 `download/jiyu-closed-Setup-0.2.exe`）

## 目录

| 路径 | 说明 |
| --- | --- |
| `index.html` | GitHub Pages 下载页 |
| `download/jiyu-closed-Setup-0.2.exe` | NSIS 安装程序（含主程序、钩子 DLL、注入助手） |
| `source/app/main.py` | 主程序（tkinter 界面、托盘、快捷键、守护线程、协议） |
| `source/src/hook.c` | 注入 `StudentMain.exe` 的 x86 钩子源码 |
| `source/src/jyctl.c` | 32 位注入 / 卸载助手源码 |
| `source/installer.nsi` | NSIS 安装脚本 |
| `source/README.md` | 构建与原理说明 |

## 免责声明

本项目仅为技术参考，程序不会损坏电脑，同时不会对使用后果担责。你应自行确认所在学校、单位或地区的规定是否允许使用此类工具，并自行承担由此产生的一切后果。
