# PJSK Sticker Generator

一个用于生成《世界计划 缤纷舞台！feat. 初音未来》风格贴纸的开源工具。

贴纸可从 [preview.md](preview.md) 或通过 [网页](https://xiaocaoooo.github.io/pjsk-sticker-bot/preview.html) 预览。

## 项目介绍

这个工具允许用户生成个性化的《世界计划 缤纷舞台！feat. 初音未来》游戏风格贴纸，用户可以选择不同的角色、贴纸背景，并自定义添加文字内容、文字样式等。

## 功能特点

- 支持《世界计划》中多个角色及其贴纸背景
- 自定义文本内容，支持中文和日文
- 可调整文本的颜色、描边、大小、位置和旋转角度
- 自动根据文本内容选择合适的字体（中文/日文）
- 灵活的命令行参数系统

## 安装依赖

项目仅依赖一个Python库：

```bash
pip install pillow
```

## 项目结构

```
pjsk_sticker/
├── main.py                   # 主程序文件
├── characters.json           # 角色信息配置
├── character_stickers.json   # 各角色贴纸数量配置(可使用getImages.py生成)
├── character_colors.json     # 各角色默认颜色配置
├── requirements.txt          # 项目依赖
├── assets/                   # 资源目录
│   ├── fonts/                # 字体文件
│   └── pjsk_sticker/         # 贴纸资源文件
└── temp/                     # 临时输出目录（自动创建）
```

## 使用方法

### 基本用法

运行主程序后，可以通过命令行输入参数来生成贴纸：

```bash
python main.py
```

然后在提示符处输入命令，格式如下：

```
角色名[贴纸编号] 文本内容 [可选参数]
```

### 命令参数详解

#### 位置参数
- **角色指定**（可选）：可以是角色名称（如 `miku`、`len`）或角色名加贴纸编号（如 `miku1`、`len3`），不填则随机选择角色
- **文本内容**（必需）：要显示在贴纸上的文字，包含空格时请用引号括起来

#### 关键字参数
- `pos=(x,y)`：调整文本在贴纸上的位置
- `clr=(r,g,b)`：设置文本颜色（RGB值）
- `stkclr=(r,g,b)`：设置文本描边颜色（RGB值）
- `fs=size`：设置文本字体大小
- `stkw=width`：设置文本描边宽度
- `font=index`：选择字体（0为默认字体，1为日文字体）
- `rot=angle`：设置文本旋转角度（度）

### 示例

1. 在随机初音未来贴纸上添加"你好！"文字：
   ```
miku 你好！
```

2. 使用镜音连的第3张贴纸，并添加"镜音连"文字：
   ```
len3 镜音连
```

3. 自定义文本颜色和位置：
   ```
miku 恭喜你！ pos=(100,50) clr=(255,192,203)
```

4. 更改字体和旋转角度：
   ```
shizuku ありがとう！ font=1 rot=0
```

5. 组合多种参数：
   ```
rin1 晚安~ pos=(50,150) fs=60 stkclr=(0,0,255) stkw=6 rot=-10
```

## 配置文件说明

### characters.json
包含游戏中的角色信息，按团队组织，每个角色有多种名称表示方式。

### character_stickers.json
记录每个角色可用的贴纸数量。

### character_colors.json
定义每个角色的默认文本颜色（RGB值）。

## 核心函数说明

### generate_meme
```python
def generate_meme(background_path, text, position, text_color, font_size, stroke_color, stroke_width, font_path, rotation_angle, output_path):
    # 生成带有自定义文本和样式的贴纸图片
```

### parse_command_line_args
```python
def parse_command_line_args(cmd: str) -> Tuple[List[str], Dict[str, str]]:
    # 解析命令行参数字符串为位置参数和关键字参数
```

### process_cmd
```python
def process_cmd(cmd: str):
    # 处理用户输入的命令，生成贴纸并返回输出路径
```

## 注意事项
1. 贴纸资源文件需要放置在正确的目录下
2. 程序会自动在temp/pjsk_sticker/目录下生成输出文件
3. 如需添加新角色或贴纸，请更新相应的JSON配置文件

## 开源协议
[MIT License](LICENSE)

## 贡献指南
1. Fork 本仓库
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 提交 Pull Request

## 免责声明
本项目仅供学习和交流使用，所有角色和图片资源归原作者所有。
