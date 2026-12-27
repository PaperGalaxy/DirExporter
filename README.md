# DirExporter - 目录结构导出器

![license](https://img.shields.io/badge/license-GPLv3-blue.svg)
![python](https://img.shields.io/badge/python-3.10%2B-green.svg)
![PySide6](https://img.shields.io/badge/PySide6-6.8%2B-blue.svg)
![platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS-lightgrey)
![status](https://img.shields.io/badge/status-stable-brightgreen.svg)

------

## 项目概述

DirExporter 是一款跨平台桌面应用程序，支持 macOS 和 Windows 系统，专为快速生成任意目录的树形结构图而设计。它能够递归遍历指定文件夹，生成清晰的树形文本，并提供丰富的统计信息和多种导出格式，满足项目文档化、代码库可视化、文件夹结构归档等多样化需求。

**核心设计目标**：

- **高效扫描**：采用迭代遍历算法，避免递归深度限制，支持超大目录
- **灵活过滤**：提供多种过滤策略，精确控制输出内容
- **多格式导出**：覆盖 Markdown、HTML、JSON、YAML、PDF 五种主流格式
- **流畅体验**：异步后台处理，预扫描进度预估，自适应性能降级
- **跨平台一致**：macOS 和 Windows 上保持统一的交互和视觉体验

**适用场景**：

- 项目文档中嵌入目录结构说明
- 代码库结构可视化展示
- 文件夹快照备份与归档
- 技术文档撰写时的目录引用
- 代码审查时的目录结构预览

------

## 功能特性

### 目录树生成

核心功能采用深度优先遍历算法，支持多种过滤和优化选项：

- **递归扫描**：深度优先遍历指定目录，生成完整的树形结构
- **类型过滤**：支持显示所有/仅目录/仅文件三种模式
- **扩展名白名单**：仅处理指定后缀的文件，忽略其他无关文件
- **二进制文件跳过**：自动跳过 .exe、.png、.bin 等非文本文件，大幅提升扫描速度
- **.gitignore 集成**：自动读取并应用目录下的 .gitignore 规则
- **自定义忽略模式**：用户可额外添加忽略规则，支持通配符（* 和 ?）
- **深度限制**：限制遍历层数，只扫描表层结构
- **文件数警告**：处理文件超过设定阈值时自动发出警告
- **取消支持**：用户可随时取消正在进行的生成任务

### 多格式导出

| 格式     | 扩展名 | 特点与用途                                         |
| :------- | :----- | :------------------------------------------------- |
| Markdown | .md    | 含统计信息和树形代码块，适合嵌入项目文档           |
| HTML     | .html  | 自包含样式，可直接在浏览器中查看和分享             |
| JSON     | .json  | 结构化数据，便于程序解析和二次处理                 |
| YAML     | .yml   | 人类可读的序列化格式，适合配置文件和版本控制       |
| PDF      | .pdf   | 专业报告风格，内置中文字体支持，适合打印和正式交付 |

### 统计信息

每次生成目录树时，系统自动收集并展示以下统计数据：

- 总目录数
- 总文件数
- 总代码行数（仅统计非空行）
- 总大小（字节）
- 各语言/扩展名的文件数和代码行数分布
- 最大文件（路径和大小）
- 最大目录深度

**行数统计策略**：

- 对于小于 10MB 的文本文件，完整读取并统计非空行
- 对于大于 10MB 的文件，读取前 1MB 样本进行采样估算
- 异常情况（编码错误、超时等）自动返回 0

### 路径导航器

独立的导航标签页，提供便捷的文件系统浏览体验：

- 树形列表展示文件/文件夹
- 可设置深度限制和最大文件大小过滤
- 向前/向后按钮在同级目录间步进导航
- 当前条目粗体高亮
- 路径输入框支持直接输入或浏览选择
- 自动识别并跳转到路径对应的目录

### 界面与主题

- **侧边栏导航**：设置对话框采用侧边栏布局，分类清晰，易于操作
- **7 种内置主题**：
  - 跟随系统（自动检测 macOS/Windows 深色/浅色模式）
  - 素白（浅色）
  - 玄黑（深色）
  - 翠微绿
  - 宣纸黄
  - 星空蓝
  - 暮山紫
- **自定义字体**：支持自由选择字体族和字号
- **状态栏资源监控**：实时显示 CPU、内存、磁盘使用率

### 快捷键系统

| 快捷键     | macOS      | Windows    | 功能              |
| :--------- | :--------- | :--------- | :---------------- |
| 打开设置   | Cmd + ,    | Ctrl + ,   | 打开设置对话框    |
| 退出程序   | Cmd + Q    | Ctrl + Q   | 完全退出          |
| 新建窗口   | Cmd + N    | Ctrl + N   | 创建新的主窗口    |
| 关闭窗口   | Cmd + W    | Ctrl + W   | 关闭当前窗口      |
| 老板键     | 用户自定义 | 用户自定义 | 一键隐藏/恢复窗口 |
| 生成目录树 | 用户自定义 | 用户自定义 | 快速触发重新生成  |

> 老板键、打开设置、生成目录树三个动作支持用户自定义快捷键

### 性能优化

| 优化策略   | 技术实现                                                     |
| :--------- | :----------------------------------------------------------- |
| 预扫描     | 生成前先遍历一次目录统计文件总数，提供精确进度百分比和剩余时间估算 |
| 采样估算   | 对大于 10MB 的文件只读取前 1MB 样本，按比例估算总行数        |
| 自适应降级 | 实时监控内存使用率，超过阈值时自动禁用行数统计               |
| 迭代遍历   | 使用栈式迭代代替递归，避免 Python 递归深度限制               |
| 流式生成   | 使用生成器模式边遍历边输出，内存占用恒定                     |
| 异步处理   | 使用 QThread 后台线程，保持 UI 流畅响应                      |

### 国际化支持

内置 8 种语言，自动跟随系统语言：

| 语言     | 代码  |
| :------- | :---- |
| 简体中文 | zh_CN |
| 繁体中文 | zh_TW |
| 英语     | en_US |
| 日语     | ja    |
| 俄语     | ru    |
| 德语     | de    |
| 法语     | fr    |
| 西班牙语 | es    |

### 命令行接口

无需启动 GUI，直接通过命令行导出目录树，适合脚本和自动化任务：

bash

```
python cli.py /path/to/directory -o output.md --format md
```



**CLI 参数**：

| 参数              | 说明                                                |
| :---------------- | :-------------------------------------------------- |
| `path`            | 目录路径（必填）                                    |
| `-o, --output`    | 输出文件路径（默认 tree.txt）                       |
| `--format`        | 输出格式：txt / md / html / json / yaml（默认 txt） |
| `--no-binary`     | 跳过二进制文件                                      |
| `--no-gitignore`  | 不使用 .gitignore 规则                              |
| `--filter-type`   | 过滤类型：all / dir / file（默认 all）              |
| `--ext-whitelist` | 扩展名白名单，逗号分隔                              |
| `--extra-ignore`  | 额外忽略规则，逗号分隔                              |
| `--max-depth`     | 最大遍历深度                                        |
| `--limit-files`   | 最大文件数限制                                      |

------

## 技术架构

### 整体架构

项目采用分层架构设计，核心逻辑、图形界面、工具功能严格分离：

text

```
┌─────────────────────────────────────────────────────────────┐
│                   用户界面层 (GUI)                          │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐   │
│  │  MainWindow  │ │ SettingsDialog│ │   TreeTab/NavTab │   │
│  └──────────────┘ └──────────────┘ └──────────────────┘   │
├─────────────────────────────────────────────────────────────┤
│                   核心逻辑层 (Core)                         │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐   │
│  │TreeGenerator │ │  Statistics  │ │ SettingsManager  │   │
│  └──────────────┘ └──────────────┘ └──────────────────┘   │
├─────────────────────────────────────────────────────────────┤
│                   工具层 (Utils)                           │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐   │
│  │  Translator  │ │  ThemeUtils  │ │ ResourceUtils    │   │
│  └──────────────┘ └──────────────┘ └──────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```



### 核心技术

| 组件         | 技术选型      | 选型理由                               |
| :----------- | :------------ | :------------------------------------- |
| 开发语言     | Python 3.10+  | 跨平台支持好，生态丰富，开发效率高     |
| GUI 框架     | PySide6 (Qt6) | 官方 Qt 绑定，跨平台成熟稳定，文档完善 |
| 打包工具     | PyInstaller   | 支持 macOS 和 Windows，配置简单        |
| PDF 生成     | reportlab     | 功能强大，支持中文字体嵌入             |
| 系统监控     | psutil        | 跨平台系统信息获取，性能稳定           |
| 忽略规则解析 | pathspec      | 完整实现 .gitignore 语法规范           |
| 数据序列化   | JSON / PyYAML | 标准库 + 成熟第三方库                  |
| 版本控制     | Git           | 标准版本控制工具                       |
| 文档格式     | Markdown      | 通用文档格式，易于阅读和版本管理       |

### 关键设计模式

| 模式           | 应用场景                                        |
| :------------- | :---------------------------------------------- |
| **单例模式**   | Translator 翻译器，确保全局只有一个语言管理实例 |
| **工厂模式**   | 导出器工厂，根据不同格式创建对应的导出器        |
| **观察者模式** | 信号槽机制，实现 UI 与后台线程的异步通信        |
| **策略模式**   | 过滤策略，类型过滤、扩展名过滤、二进制过滤等    |
| **生成器模式** | 目录树生成器，流式输出降低内存占用              |

### 核心实现技术

**1. 目录树生成算法**

采用栈式迭代深度优先遍历，避免递归深度限制：

python

```
stack = [(root, 0)]  # (路径, 深度)
while stack:
    path, depth = stack.pop()
    # 处理当前条目
    for entry in path.iterdir():
        # 过滤检查
        if is_dir:
            stack.append((entry, depth + 1))
        else:
            # 处理文件
```



**2. 异步任务处理**

使用 QThread 在后台执行耗时的目录扫描，通过信号机制更新 UI：

python

```
class TreeGenWorker(QThread):
    finished = Signal(object)       # 完成信号
    node_received = Signal(str, int, bool, str)  # 节点信号
    progress = Signal(int, int, str)  # 进度信号
    error = Signal(str)             # 错误信号
    warning = Signal(str)           # 警告信号
```



**3. 自适应降级机制**

实时监控内存使用率，动态调整行数统计策略：

python

```
def update(self, cnt):
    if cnt - self._last_check < self._interval:
        return False
    mem = SystemMonitor.mem()
    if mem > threshold and not self._disabled:
        self._disabled = True  # 禁用行统计
        return True
    if mem <= threshold and self._disabled:
        self._disabled = False  # 恢复行统计
        return True
    return False
```



**4. 采样行数估算**

对于超大文本文件，采样估算行数：

python

```
if size > 10 * 1024 * 1024:  # >10MB
    sample = f.read(1024 * 1024)  # 读取前1MB
    cnt = count_lines_in_sample(sample)
    return int(cnt * (size / (1024 * 1024)))  # 按比例估算
```



------

## 安装与运行

### 系统要求

| 平台    | 要求                                                |
| :------ | :-------------------------------------------------- |
| macOS   | 10.15 (Catalina) 或更高版本，Intel 或 Apple Silicon |
| Windows | Windows 10/11，64 位                                |
| Python  | 3.10 或更高版本                                     |

### 直接下载安装

推荐方式：从 **Release 页面** 下载对应平台的安装包。

| 平台 | 下载地址 |
| :--- | :--- |
| **GitHub** | https://github.com/PaperGalaxy/DirExporter/releases |
| **Gitee**（国内加速） | https://gitee.com/starry-sky-poet/DirExporter/releases |

**Windows**

| 文件 | 说明 |
| :--- | :--- |
| `DirExporter.exe` | 单文件版，双击即用（免安装） |
| `DirExporter_Setup.exe` | 安装包（Inno Setup 生成） |

**macOS**

| 文件 | 说明 |
| :--- | :--- |
| `DirExporter_Setup.dmg` | 磁盘映像安装包 |
| `DirExporter.zip` | `.app` 压缩包，解压后拖入 `Applications` |

### 从源码运行

**1. 克隆或下载项目**

bash

```
git clone https://github.com/PaperGalaxy/DirExporter.git   # GitHub 主源
# 国内加速（Gitee 镜像）：git clone https://gitee.com/starry-sky-poet/DirExporter.git
cd DirExporter
```



**2. 创建虚拟环境**

bash

```
python -m venv venv
source venv/bin/activate      # macOS
venv\Scripts\activate         # Windows
```



**3. 安装依赖**

bash

```
pip install -r requirements.txt
```



**4. 运行程序**

bash

```
python main.py
```



### 依赖说明

requirements.txt 内容：

text

```
PySide6>=6.8.0        # Qt GUI 框架
pyinstaller>=6.0.0     # 打包工具
pathspec>=0.12.1       # .gitignore 解析
PyYAML>=6.0            # YAML 导出
psutil>=5.9.0          # 系统监控
reportlab>=4.0.0       # PDF 导出
pyobjc>=10.0           # macOS 系统集成（仅 macOS）
```



------

## 使用指南

### 图形界面使用

**目录树导出标签页**

1. 在路径输入框中输入文件夹路径，或点击"浏览"按钮选择
2. 配置过滤选项：
   - 类型过滤：显示所有 / 仅文件夹 / 仅文件
   - 扩展名白名单：输入需要处理的扩展名，用逗号分隔
   - 跳过二进制文件：勾选后跳过非文本文件
   - 使用 .gitignore 规则：勾选后读取并应用 .gitignore
3. 点击"开始"按钮生成目录树
4. 生成完成后，使用导出按钮保存为所需格式
5. 点击"复制树形图"可将纯文本树复制到剪贴板

**路径导航器标签页**

1. 输入文件或文件夹路径
2. 设置扫描深度和最大文件大小
3. 点击"刷新"加载目录列表
4. 使用"向前/向后"按钮在同级目录间导航
5. 当前条目以粗体高亮显示

**设置对话框**

点击状态栏齿轮图标打开设置对话框，可配置：

- **通用**：语言、自动刷新、开机自启、关闭行为、默认过滤器、扩展名白名单、.gitignore 规则、自定义忽略模式
- **性能**：最大文件数限制、最大目录深度限制、代码行数统计、自适应模式、预扫描、内存/CPU 警告阈值
- **外观**：主题模式、字体族、字号
- **快捷键**：自定义老板键、打开设置、生成目录树等快捷键

### 主题切换

DirExporter 提供 7 种主题：

| 主题名称 | 说明                                   |
| :------- | :------------------------------------- |
| 跟随系统 | 自动检测 macOS/Windows 的深色/浅色模式 |
| 素白     | 浅色主题，清晰明亮                     |
| 玄黑     | 深色主题，护眼舒适                     |
| 翠微绿   | 绿色系主题                             |
| 宣纸黄   | 暖色系主题                             |
| 星空蓝   | 蓝色系主题                             |
| 暮山紫   | 紫色系主题                             |

### 导出格式说明

| 格式     | 适用场景           | 特点                                       |
| :------- | :----------------- | :----------------------------------------- |
| Markdown | 项目文档、技术博客 | 含统计信息和树形代码块，易于编辑和版本管理 |
| HTML     | 网页展示、邮件分享 | 自包含样式，可直接在浏览器中打开           |
| JSON     | 程序解析、数据处理 | 结构化数据，便于二次开发和集成             |
| YAML     | 配置文件、数据交换 | 人类可读，适合版本控制                     |
| PDF      | 正式报告、打印分享 | 专业排版，内置中文字体支持                 |

------

## 开发者打包指南

### macOS 打包

**打包成 .app**

bash

```
# 清理旧构建
rm -rf build dist *.spec

# 打包 .app
pyinstaller --windowed --name "DirExporter" \
    --icon resources/logo.icns \
    --add-data "resources:resources" \
    --add-data "data:data" \
    main.py
```



**生成 DMG 安装包**

bash

```
# 创建可读写镜像
hdiutil create -size 1g -fs HFS+ -volname "DirExporter" -type SPARSEBUNDLE DirExporter_temp.sparsebundle

# 挂载并复制 App
hdiutil attach DirExporter_temp.sparsebundle
cp -R dist/DirExporter.app /Volumes/DirExporter/
ln -s /Applications /Volumes/DirExporter/Applications
hdiutil detach /Volumes/DirExporter

# 转换为只读 DMG
hdiutil convert DirExporter_temp.sparsebundle -format UDZO -o DirExporter_Setup.dmg
rm -rf DirExporter_temp.sparsebundle
```



### Windows 打包

**打包成 .exe**

cmd

```
# 清理旧构建
rmdir /s /q build dist
del *.spec

# 打包单文件 .exe
pyinstaller --onefile --windowed --name "DirExporter" --icon=resources/logo.ico ^
    --add-data "resources;resources" ^
    --add-data "data;data" ^
    --collect-all reportlab ^
    main.py
```



**生成安装包 (Inno Setup)**

创建 setup.iss 脚本并使用 Inno Setup 编译：

iss

```
[Setup]
AppName=DirExporter
AppVersion=1.1
DefaultDirName={pf}\DirExporter
DefaultGroupName=DirExporter
UninstallDisplayIcon={app}\DirExporter.exe
OutputDir=.
OutputBaseFilename=DirExporter_Setup

[Files]
Source: "dist\DirExporter.exe"; DestDir: "{app}"

[Icons]
Name: "{group}\DirExporter"; Filename: "{app}\DirExporter.exe"
Name: "{commondesktop}\DirExporter"; Filename: "{app}\DirExporter.exe"

[Run]
Filename: "{app}\DirExporter.exe"; Description: "运行 DirExporter"; Flags: postinstall nowait skipifsilent
```



### 打包注意事项

1. **资源路径处理**：使用统一的资源工具函数处理开发环境和打包环境的路径差异
2. **跨平台限制**：PyInstaller 不支持交叉编译，必须在目标平台上分别打包
3. **data 目录必须打包**：`data\` 下 8 个 `<lang>.json` 是多语言支持的关键文件（translator 按 `{lang}.json` 逐个加载）
4. **reportlab 完整打包**：Windows 打包需加 `--collect-all reportlab` 避免 PDF 导出失败
5. **测试打包结果**：在干净的虚拟机或新系统上测试

------

## 项目结构

text

```
DirExporter/
├── .gitignore                  # 忽略 venv/、构建产物与安装包（不入库）
├── core/                      # 核心业务逻辑层
│   ├── __init__.py
│   ├── tree_generator.py      # 目录树生成器（流式生成）
│   ├── statistics.py          # 统计信息收集与行数计数
│   ├── system_monitor.py      # CPU/内存/磁盘监控
│   ├── performance_settings.py # 性能调优设置管理
│   ├── settings_manager.py    # 用户设置持久化
│   └── file_navigator.py      # 同级目录导航逻辑
├── gui/                       # 图形用户界面层
│   ├── __init__.py
│   ├── main_window.py         # 主窗口（标签页容器）
│   ├── settings_dialog.py     # 设置对话框（侧边栏导航）
│   ├── tree_tab.py            # 目录树导出标签页
│   ├── navigator_tab.py       # 路径导航器标签页
│   ├── html_exporter.py       # HTML 导出器
│   ├── pdf_exporter.py        # PDF 导出器（含中文字体支持）
│   ├── system_info_tab.py     # 系统信息标签页
│   └── tray_icon.py           # 系统托盘图标集成
├── utils/                     # 工具模块层
│   ├── __init__.py
│   ├── translator.py          # 国际化（8种语言）
│   ├── theme_utils.py         # 主题管理（7种主题）
│   └── resource_utils.py      # 资源路径解析（开发/打包环境）
├── data/                      # 数据文件
│   └─ <lang>.json              # 8 种语言翻译串（zh_CN/zh_TW/en_US/ja/ru/de/fr/es）
├── resources/                 # 资源文件
│   ├── logo.icns              # macOS 应用图标
│   ├── logo.ico               # Windows 应用图标
│   ├── logo.png               # Linux/备用图标
│   └── logo.svg               # 矢量源图
├── tests/                     # 单元测试
│   └── test_tree_generator.py # 目录树生成器测试
├── main.py                    # 应用程序入口点
├── cli.py                     # 命令行接口入口
├── dmgbuild_settings.py       # macOS DMG 构建配置（dmgbuild）
├── Installer/                 # 打包配置（PyInstaller spec；产物不入库）
│   ├── Windows/
│   │   └── DirExporter.spec   # Windows 单文件 exe spec
│   └── Mac/
│       └── DirExporter.spec   # macOS .app spec
├── requirements.txt           # Python 依赖列表
├── LICENSE.txt                # GPL-3.0 许可证
└── README.md                  # 项目说明文档
```



------

## 许可证

本项目采用 **GPL-3.0 许可证**（GNU GPL v3，见 `LICENSE.txt`）。

GPL-3.0 是 copyleft 许可证：允许自由使用、修改和分发，但**衍生作品必须以相同许可证发布**，且分发时须提供完整源码与许可文本。详见 [GNU GPL v3](https://www.gnu.org/licenses/gpl-3.0.html)。

------

## 致谢

- [PySide6](https://doc.qt.io/qtforpython/) —— Qt 官方 Python 绑定
- [ReportLab](https://www.reportlab.com/) —— PDF 生成库
- [psutil](https://github.com/giampaolo/psutil) —— 系统监控库
- [pathspec](https://github.com/cpburnz/python-path-specification) —— .gitignore 规则解析库
- [PyInstaller](https://pyinstaller.org/) —— 应用打包工具

------

# DirExporter - Directory Structure Exporter

![license](https://img.shields.io/badge/license-GPLv3-blue.svg)
![python](https://img.shields.io/badge/python-3.10%2B-green.svg)
![PySide6](https://img.shields.io/badge/PySide6-6.8%2B-blue.svg)
![platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS-lightgrey)
![status](https://img.shields.io/badge/status-stable-brightgreen.svg)

------

## Project Overview

DirExporter is a cross-platform desktop application that runs on macOS and Windows, designed to quickly generate directory tree structures from any folder. It recursively traverses specified directories, generates clear tree representations, and provides rich statistics with multiple export formats to meet diverse needs including project documentation, codebase visualisation, and folder structure archiving.

**Core Design Goals**:

- **Efficient Scanning**: Employs iterative traversal algorithms to avoid recursion depth limitations and handle massive directories
- **Flexible Filtering**: Offers multiple filtering strategies for precise output control
- **Multi-format Export**: Supports Markdown, HTML, JSON, YAML, and PDF formats
- **Smooth Experience**: Asynchronous background processing, pre-scan progress estimation, and adaptive performance degradation
- **Cross-platform Consistency**: Delivers consistent interaction and visual experience across macOS and Windows

**Use Cases**:

- Embedding directory structures in project documentation
- Visualising codebase organisation
- Snapshot backup and archiving of folder structures
- Reference for directory structures in technical writing
- Previewing directory structure during code review

------

## Features

### Directory Tree Generation

The core functionality uses a depth-first traversal algorithm with multiple filtering and optimisation options:

- **Recursive Scanning**: Depth-first traversal generating complete tree structures
- **Type Filtering**: Three modes: Show All / Directories Only / Files Only
- **Extension Whitelist**: Process only specified file suffixes
- **Binary File Skipping**: Automatically skip non-text files for faster scanning
- **.gitignore Integration**: Auto-read and apply .gitignore rules in the target directory
- **Custom Ignore Patterns**: Add extra ignore rules with wildcard support (* and ?)
- **Depth Limitation**: Limit traversal levels to scan only top-level structure
- **File Count Warning**: Auto-warning when file count exceeds threshold
- **Cancel Support**: Users can cancel running generation tasks at any time

### Multi-format Export

| Format   | Extension | Features and Use Cases                                       |
| :------- | :-------- | :----------------------------------------------------------- |
| Markdown | .md       | Statistics and tree code blocks, ideal for embedding in project docs |
| HTML     | .html     | Self-contained styling, viewable and shareable in any browser |
| JSON     | .json     | Structured data for programmatic parsing and processing      |
| YAML     | .yml      | Human-readable serialisation, suitable for config files and version control |
| PDF      | .pdf      | Professional report style with embedded Chinese font support, ideal for printing and formal delivery |

### Statistics

The system automatically collects and displays the following statistics after each tree generation:

- Total directory count
- Total file count
- Total code lines (non-empty lines only)
- Total size in bytes
- Language/extension distribution with file counts and code lines
- Largest file (path and size)
- Maximum directory depth

**Line Counting Strategy**:

- Files smaller than 10MB: Full read and non-empty line count
- Files larger than 10MB: Sample estimation using first 1MB
- Error handling (encoding errors, timeouts): Returns 0 automatically

### Path Navigator

An independent navigation tab providing convenient file system browsing:

- Tree-style list display
- Depth and file size filter settings
- Forward/Backward buttons for sibling directory navigation
- Current entry highlighted in bold
- Direct input or browse selection for path entry
- Auto-locate and jump to the selected directory

### UI and Themes

- **Sidebar Navigation**: Settings dialog with clear, structured sidebar layout
- **7 Built-in Themes**:
  - Follow System (auto-detects macOS/Windows dark/light mode)
  - Light
  - Dark
  - Mist Green
  - Rice Paper Yellow
  - Starry Blue
  - Mountain Purple
- **Custom Fonts**: Freely choose font family and size
- **Status Bar Resource Monitor**: Real-time CPU, memory, and disk usage display

### Keyboard Shortcuts

| Shortcut      | macOS   | Windows  | Function                    |
| :------------ | :------ | :------- | :-------------------------- |
| Open Settings | Cmd + , | Ctrl + , | Open settings dialog        |
| Quit          | Cmd + Q | Ctrl + Q | Exit application            |
| New Window    | Cmd + N | Ctrl + N | Create new main window      |
| Close Window  | Cmd + W | Ctrl + W | Close current window        |
| Boss Key      | Custom  | Custom   | One-key hide/restore window |
| Generate Tree | Custom  | Custom   | Quick re-generation trigger |

> Boss Key, Open Settings, and Generate Tree support user-defined shortcuts.

### Performance Optimisations

| Strategy                | Technical Implementation                                     |
| :---------------------- | :----------------------------------------------------------- |
| Pre-scan                | Traverse directory once before generation to count files, providing accurate progress percentage and ETA |
| Sampling Estimation     | For files over 10MB, read only first 1MB and estimate total lines by ratio |
| Adaptive Degradation    | Real-time memory monitoring; auto-disable line counting when threshold exceeded |
| Iterative Traversal     | Stack-based iteration replaces recursion to avoid Python recursion depth limit |
| Streaming Generation    | Generator pattern for constant memory usage                  |
| Asynchronous Processing | Background threads (QThread) for responsive UI               |

### Internationalisation

Built-in 8 languages, auto-following system language:

| Language            | Code  |
| :------------------ | :---- |
| Simplified Chinese  | zh_CN |
| Traditional Chinese | zh_TW |
| English             | en_US |
| Japanese            | ja    |
| Russian             | ru    |
| German              | de    |
| French              | fr    |
| Spanish             | es    |

### Command-Line Interface

Generate tree exports without launching the GUI – perfect for scripting and automation:

bash

```
python cli.py /path/to/directory -o output.md --format md
```



**CLI Arguments**:

| Argument          | Description                                                |
| :---------------- | :--------------------------------------------------------- |
| `path`            | Directory path (required)                                  |
| `-o, --output`    | Output file path (default tree.txt)                        |
| `--format`        | Output format: txt / md / html / json / yaml (default txt) |
| `--no-binary`     | Skip binary files                                          |
| `--no-gitignore`  | Ignore .gitignore rules                                    |
| `--filter-type`   | Filter type: all / dir / file (default all)                |
| `--ext-whitelist` | Extension whitelist, comma-separated                       |
| `--extra-ignore`  | Extra ignore rules, comma-separated                        |
| `--max-depth`     | Maximum traversal depth                                    |
| `--limit-files`   | Maximum file count limit                                   |

------

## Technical Architecture

### Overall Architecture

Layered architecture with strict separation of core logic, GUI, and utilities:

text

```
┌─────────────────────────────────────────────────────────────┐
│                  User Interface Layer (GUI)                │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐   │
│  │  MainWindow  │ │ SettingsDialog│ │   TreeTab/NavTab │   │
│  └──────────────┘ └──────────────┘ └──────────────────┘   │
├─────────────────────────────────────────────────────────────┤
│                    Core Logic Layer                        │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐   │
│  │TreeGenerator │ │  Statistics  │ │ SettingsManager  │   │
│  └──────────────┘ └──────────────┘ └──────────────────┘   │
├─────────────────────────────────────────────────────────────┤
│                     Utilities Layer                        │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐   │
│  │  Translator  │ │  ThemeUtils  │ │ ResourceUtils    │   │
│  └──────────────┘ └──────────────┘ └──────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```



### Core Technologies

| Component           | Technology    | Rationale                                                   |
| :------------------ | :------------ | :---------------------------------------------------------- |
| Language            | Python 3.10+  | Cross-platform, rich ecosystem, high development efficiency |
| GUI Framework       | PySide6 (Qt6) | Official Qt bindings, mature cross-platform support         |
| Packaging           | PyInstaller   | Supports macOS and Windows, simple configuration            |
| PDF Generation      | reportlab     | Feature-rich, supports Chinese font embedding               |
| System Monitoring   | psutil        | Cross-platform system info, stable performance              |
| Ignore Rule Parsing | pathspec      | Complete .gitignore syntax support                          |
| Data Serialisation  | JSON / PyYAML | Standard library + mature third-party                       |
| Version Control     | Git           | Standard version control tool                               |
| Documentation       | Markdown      | Universal format, easy to read and version                  |

### Key Design Patterns

| Pattern       | Application Scenario                                         |
| :------------ | :----------------------------------------------------------- |
| **Singleton** | Translator ensures single global language management instance |
| **Factory**   | Exporter factory creates appropriate exporters by format     |
| **Observer**  | Signal-slot mechanism for async communication between UI and background threads |
| **Strategy**  | Filter strategies: type, extension, binary filters           |
| **Generator** | Directory tree generator for streaming output with low memory footprint |

### Core Implementation Technology

**1. Tree Generation Algorithm**

Stack-based iterative depth-first traversal avoiding recursion depth limits:

python

```
stack = [(root, 0)]  # (path, depth)
while stack:
    path, depth = stack.pop()
    # Process current entry
    for entry in path.iterdir():
        # Filter checks
        if is_dir:
            stack.append((entry, depth + 1))
        else:
            # Process file
```



**2. Asynchronous Task Processing**

Background thread using QThread for time-consuming directory scanning with signal-based UI updates:

python

```
class TreeGenWorker(QThread):
    finished = Signal(object)       # Completion signal
    node_received = Signal(str, int, bool, str)  # Node signal
    progress = Signal(int, int, str)  # Progress signal
    error = Signal(str)             # Error signal
    warning = Signal(str)           # Warning signal
```



**3. Adaptive Degradation**

Real-time memory monitoring for dynamic line counting adjustment:

python

```
def update(self, cnt):
    if cnt - self._last_check < self._interval:
        return False
    mem = SystemMonitor.mem()
    if mem > threshold and not self._disabled:
        self._disabled = True  # Disable line counting
        return True
    if mem <= threshold and self._disabled:
        self._disabled = False  # Resume line counting
        return True
    return False
```



**4. Sampling Line Estimation**

Sample-based estimation for large text files:

python

```
if size > 10 * 1024 * 1024:  # >10MB
    sample = f.read(1024 * 1024)  # Read first 1MB
    cnt = count_lines_in_sample(sample)
    return int(cnt * (size / (1024 * 1024)))  # Estimate by ratio
```



------

## Installation and Running

### System Requirements

| Platform | Requirements                                       |
| :------- | :------------------------------------------------- |
| macOS    | 10.15 (Catalina) or higher, Intel or Apple Silicon |
| Windows  | Windows 10/11, 64-bit                              |
| Python   | 3.10 or higher                                     |

### Download & Install

Recommended: download the installer for your platform from the **release page**.

| Platform | Download |
| :--- | :--- |
| **GitHub** | https://github.com/PaperGalaxy/DirExporter/releases |
| **Gitee** (faster in China) | https://gitee.com/starry-sky-poet/DirExporter/releases |

**Windows**

| File | Notes |
| :--- | :--- |
| `DirExporter.exe` | One-file build, double-click to run (no install) |
| `DirExporter_Setup.exe` | Installer (built with Inno Setup) |

**macOS**

| File | Notes |
| :--- | :--- |
| `DirExporter_Setup.dmg` | Disk image installer |
| `DirExporter.zip` | `.app` archive — unzip and drag to `Applications` |

### Running from Source

**1. Clone or Download**

bash

```
git clone https://github.com/PaperGalaxy/DirExporter.git   # GitHub primary
# Faster in China (Gitee mirror): git clone https://gitee.com/starry-sky-poet/DirExporter.git
cd DirExporter
```



**2. Create Virtual Environment**

bash

```
python -m venv venv
source venv/bin/activate      # macOS
venv\Scripts\activate         # Windows
```



**3. Install Dependencies**

bash

```
pip install -r requirements.txt
```



**4. Run the Application**

bash

```
python main.py
```



### Dependencies

requirements.txt content:

text

```
PySide6>=6.8.0        # Qt GUI framework
pyinstaller>=6.0.0     # Packaging tool
pathspec>=0.12.1       # .gitignore parsing
PyYAML>=6.0            # YAML export
psutil>=5.9.0          # System monitoring
reportlab>=4.0.0       # PDF export
pyobjc>=10.0           # macOS system integration (macOS only)
```



------

## User Guide

### GUI Usage

**Directory Tree Export Tab**

1. Enter or browse to select a folder path
2. Configure filter options:
   - Type filter: Show All / Directories Only / Files Only
   - Extension whitelist: Enter extensions, comma-separated
   - Skip binary files: Toggle to skip non-text files
   - Use .gitignore: Toggle to read and apply .gitignore rules
3. Click "Start" to generate the tree
4. After generation, use export buttons to save in preferred format
5. Click "Copy Tree" to copy plain text tree to clipboard

**Path Navigator Tab**

1. Enter a file or folder path
2. Set scan depth and maximum file size
3. Click "Refresh" to load directory listing
4. Use Forward/Backward buttons for sibling directory navigation
5. Current entry highlighted in bold

**Settings Dialog**

Open via status bar gear icon or keyboard shortcut:

- **General**: Language, Auto Refresh, Auto-start, Close Behaviour, Default Filter, Extension Whitelist, .gitignore Rules, Custom Ignore Patterns
- **Performance**: Max File Count Limit, Max Directory Depth, Code Line Counting, Adaptive Mode, Pre-scan, Memory/CPU Warning Thresholds
- **Appearance**: Theme Mode, Font Family, Font Size
- **Shortcuts**: Customise Boss Key, Open Settings, Generate Tree shortcuts

### Theme Switching

DirExporter offers 7 themes:

| Theme Name        | Description                               |
| :---------------- | :---------------------------------------- |
| Follow System     | Auto-detect macOS/Windows dark/light mode |
| Light             | Bright, clean theme                       |
| Dark              | Dark, eye-friendly theme                  |
| Mist Green        | Green colour scheme                       |
| Rice Paper Yellow | Warm colour scheme                        |
| Starry Blue       | Blue colour scheme                        |
| Mountain Purple   | Purple colour scheme                      |

### Export Format Details

| Format   | Use Cases                             | Features                                                  |
| :------- | :------------------------------------ | :-------------------------------------------------------- |
| Markdown | Project docs, technical blogs         | Statistics and tree code blocks, easy to edit and version |
| HTML     | Web display, email sharing            | Self-contained styling, viewable in any browser           |
| JSON     | Programmatic parsing, data processing | Structured data for integration and secondary development |
| YAML     | Config files, data exchange           | Human-readable, version-control friendly                  |
| PDF      | Formal reports, print/sharing         | Professional layout with embedded Chinese font support    |

------

## Developer Packaging Guide

### macOS Packaging

**Build .app**

bash

```
# Clean previous builds
rm -rf build dist *.spec

# Build the .app bundle
pyinstaller --windowed --name "DirExporter" \
    --icon resources/logo.icns \
    --add-data "resources:resources" \
    --add-data "data:data" \
    main.py
```



**Generate DMG Installer**

bash

```
# Create writable image
hdiutil create -size 1g -fs HFS+ -volname "DirExporter" -type SPARSEBUNDLE DirExporter_temp.sparsebundle

# Mount and copy App
hdiutil attach DirExporter_temp.sparsebundle
cp -R dist/DirExporter.app /Volumes/DirExporter/
ln -s /Applications /Volumes/DirExporter/Applications
hdiutil detach /Volumes/DirExporter

# Convert to read-only DMG
hdiutil convert DirExporter_temp.sparsebundle -format UDZO -o DirExporter_Setup.dmg
rm -rf DirExporter_temp.sparsebundle
```



### Windows Packaging

**Build .exe**

cmd

```
# Clean previous builds
rmdir /s /q build dist
del *.spec

# Build single-file .exe
pyinstaller --onefile --windowed --name "DirExporter" --icon=resources/logo.ico ^
    --add-data "resources;resources" ^
    --add-data "data;data" ^
    --collect-all reportlab ^
    main.py
```



**Generate Installer (Inno Setup)**

Create setup.iss and compile with Inno Setup:

iss

```
[Setup]
AppName=DirExporter
AppVersion=1.1
DefaultDirName={pf}\DirExporter
DefaultGroupName=DirExporter
UninstallDisplayIcon={app}\DirExporter.exe
OutputDir=.
OutputBaseFilename=DirExporter_Setup

[Files]
Source: "dist\DirExporter.exe"; DestDir: "{app}"

[Icons]
Name: "{group}\DirExporter"; Filename: "{app}\DirExporter.exe"
Name: "{commondesktop}\DirExporter"; Filename: "{app}\DirExporter.exe"

[Run]
Filename: "{app}\DirExporter.exe"; Description: "Run DirExporter"; Flags: postinstall nowait skipifsilent
```



### Packaging Notes

1. **Resource Path Handling**: Use unified resource utility functions for path resolution
2. **Cross-platform Limitation**: PyInstaller doesn't support cross-compilation; package on target platform
3. **data Directory Required**: the 8 `<lang>.json` files under `data\` are essential for multi-language support (translator loads `{lang}.json` one by one)
4. **reportlab Full Packaging**: Windows requires `--collect-all reportlab` to avoid PDF export failure
5. **Test Packaging Results**: Test on clean virtual machine or new system

------

## Project Structure

text

```
DirExporter/
├── .gitignore                  # Ignore venv/, build outputs and installers (not in VCS)
├── core/                      # Core business logic
│   ├── __init__.py
│   ├── tree_generator.py      # Directory tree generator (streaming)
│   ├── statistics.py          # Statistics collection and line counting
│   ├── system_monitor.py      # CPU/memory/disk monitoring
│   ├── performance_settings.py # Performance tuning settings
│   ├── settings_manager.py    # User settings persistence
│   └── file_navigator.py      # Sibling navigation logic
├── gui/                       # Graphical user interface
│   ├── __init__.py
│   ├── main_window.py         # Main window (tab container)
│   ├── settings_dialog.py     # Settings dialog (sidebar navigation)
│   ├── tree_tab.py            # Tree export tab
│   ├── navigator_tab.py       # Path navigator tab
│   ├── html_exporter.py       # HTML exporter
│   ├── pdf_exporter.py        # PDF exporter (with Chinese font support)
│   ├── system_info_tab.py     # System info tab
│   └── tray_icon.py           # System tray icon integration
├── utils/                     # Utility modules
│   ├── __init__.py
│   ├── translator.py          # Internationalisation (8 languages)
│   ├── theme_utils.py         # Theme management (7 themes)
│   └── resource_utils.py      # Resource path resolution (dev/packaged)
├── data/                      # Data files
│   └─ <lang>.json              # 8 language files (zh_CN/zh_TW/en_US/ja/ru/de/fr/es)
├── resources/                 # Assets
│   ├── logo.icns              # macOS application icon
│   ├── logo.ico               # Windows application icon
│   ├── logo.png               # Linux/fallback icon
│   └── logo.svg               # Vector source
├── tests/                     # Unit tests
│   └── test_tree_generator.py # Tree generator tests
├── main.py                    # Application entry point
├── cli.py                     # Command-line interface entry
├── dmgbuild_settings.py       # macOS DMG build config (dmgbuild)
├── Installer/                 # Packaging config (PyInstaller spec; outputs not in VCS)
│   ├── Windows/
│   │   └── DirExporter.spec   # Windows one-file exe spec
│   └── Mac/
│       └── DirExporter.spec   # macOS .app spec
├── requirements.txt           # Python dependencies
├── LICENSE.txt                # GPL-3.0 License
└── README.md                  # Project documentation
```



------

## License

This project is released under the **GPL-3.0 License** (GNU GPL v3; see `LICENSE.txt`).

GPL-3.0 is a copyleft license: you may freely use, modify and redistribute it, but **derivative works must be released under the same license**, and the complete source code and license text must be provided upon distribution. See [GNU GPL v3](https://www.gnu.org/licenses/gpl-3.0.html).

------

## Acknowledgements

- [PySide6](https://doc.qt.io/qtforpython/) – Official Qt bindings for Python
- [ReportLab](https://www.reportlab.com/) – PDF generation library
- [psutil](https://github.com/giampaolo/psutil) – System monitoring library
- [pathspec](https://github.com/cpburnz/python-path-specification) – .gitignore rule parsing library
- [PyInstaller](https://pyinstaller.org/) – Application packaging tool