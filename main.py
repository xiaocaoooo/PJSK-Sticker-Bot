import json
import random
import re
from time import time
from typing import Any, Dict, List, Tuple
from PIL import Image, ImageDraw, ImageFont
import os


def generate_meme(
    background_path,
    text,
    position,
    text_color,
    font_size,
    stroke_color,
    stroke_width,
    font_path,
    rotation_angle,
    output_path,
):
    """
    Generates a meme image with custom text and styling.
    生成带有自定义文本和样式的表情包图片。

    Args:
        background_path (str): The file path to the background image. 背景图片的路径。
        text (str): The text to be written on the image. 要写在图片上的文本。
        position (tuple): A tuple (x, y) for the bottom-left corner of the text. 文本左下角的坐标元组 (x, y)。
        text_color (tuple): An RGB tuple for the text color (e.g., (255, 255, 255) for white). 文本颜色的 RGB 元组（例如，白色为 (255, 255, 255)）。
        font_size (int): The size of the font. 字体大小。
        stroke_color (tuple): An RGB tuple for the text stroke color. 文本描边颜色的 RGB 元组。
        stroke_width (int): The width of the text stroke. 文本描边的宽度。
        font_path (str): The file path to the font (.ttf) file. 字体 (.ttf) 文件的路径。
        rotation_angle (int): The angle to rotate the text (in degrees). 文本旋转角度（以度为单位）。
        output_path (str): The file path to save the output image. 保存输出图片的路径。

    Returns:
        str: The absolute path to the saved output image. 保存的输出图片的绝对路径。
    """
    print("\n".join([f"{k}: {v}" for k, v in locals().items()]))

    # Ensure the file paths exist
    # 确保文件路径存在
    if not os.path.exists(background_path):
        raise FileNotFoundError(f"Background image not found at {background_path}")
    if not os.path.exists(font_path):
        raise FileNotFoundError(f"Font file not found at {font_path}")

    # 1. Open the background image and convert to RGBA for alpha compositing
    # 1. 打开背景图片并转换为 RGBA 模式以进行 Alpha 合成
    base_image = Image.open(background_path).convert("RGBA")

    # 2. Load the font
    # 2. 加载字体
    try:
        font = ImageFont.truetype(font_path, font_size)
    except IOError:
        raise ValueError(
            f"Failed to load font from {font_path}. Please check the path."
        )

    # 3. Create a transparent layer to draw the text on
    # 3. 创建一个透明图层用于绘制文本
    text_layer = Image.new("RGBA", base_image.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(text_layer)

    # 4. Draw the text with stroke
    # 4. 绘制带有描边的文本
    # Pillow's draw.text function can handle both fill and stroke
    # Pillow 的 draw.text 函数可以同时处理填充和描边
    lines = text.split("\n")
    line_y = position[1]

    for line in lines:
        draw.text(
            (position[0], line_y),
            line,
            font=font,
            fill=text_color,
            stroke_fill=stroke_color,
            stroke_width=stroke_width,
        )
        # Get the text height and adjust the Y coordinate for the next line
        # 获取文本高度并为下一行调整 Y 坐标
        bbox = draw.textbbox((position[0], line_y), line, font=font)
        text_height = bbox[3] - bbox[1]
        line_y += text_height

    # 5. Rotate the text layer
    # 5. 旋转文本图层
    if rotation_angle != 0:
        rotated_text_layer = text_layer.rotate(
            rotation_angle, expand=True, resample=Image.BICUBIC  # type: ignore
        )
    else:
        rotated_text_layer = text_layer

    # 6. Paste the rotated text layer onto the background image
    # 6. 将旋转后的文本图层粘贴到背景图片上
    # We need to calculate the paste position to maintain the original anchor point
    # 我们需要计算粘贴位置以保持原有的定位点
    rotated_width, rotated_height = rotated_text_layer.size
    paste_x = position[0] - (rotated_width - text_layer.width) // 2
    paste_y = position[1] - (rotated_height - text_layer.height) // 2

    # If no rotation, paste directly
    # 如果没有旋转，直接粘贴
    if rotation_angle == 0:
        final_image = Image.alpha_composite(base_image, rotated_text_layer)
    else:
        # Create a new, large enough layer to hold the rotated text
        # 创建一个足够大的新图层来容纳旋转后的文本
        temp_composite_layer = Image.new("RGBA", base_image.size, (255, 255, 255, 0))
        temp_composite_layer.paste(
            rotated_text_layer, (paste_x, paste_y), rotated_text_layer
        )
        final_image = Image.alpha_composite(base_image, temp_composite_layer)

    # 7. Save the final image
    # 7. 保存最终图片
    final_image.save(output_path, "PNG")
    return os.path.abspath(output_path)

def parse_command_line_args(cmd: str) -> Tuple[List[str], Dict[str, str]]:
    """
    Parses a command-line string into positional arguments and keyword arguments.
    It correctly handles arguments with spaces and special characters enclosed in quotes.
    将命令行字符串解析为位置参数和关键字参数。
    它能正确处理用引号括起来的带有空格和特殊字符的参数。

    Args:
        cmd (str): The command-line string to parse. 要解析的命令行字符串。

    Returns:
        A tuple containing: 一个包含以下内容的元组：
        - A list of positional arguments (strings). 位置参数列表（字符串）。
        - A dictionary of keyword arguments, where keys are argument names and
          values are their string representations. 关键字参数字典，其中键是参数名称，值是其字符串表示。
    """
    args: List[str] = []
    kwargs: Dict[str, str] = {}
    
    # This regex pattern correctly handles:
    # 1. Key-value pairs (key=value) with or without quotes.
    # 2. Arguments enclosed in double or single quotes.
    # 3. Regular arguments without quotes.
    # 此正则表达式模式能正确处理：
    # 1. 带或不带引号的键值对（key=value）。
    # 2. 用双引号或单引号括起来的参数。
    # 3. 不带引号的普通参数。
    pattern = re.compile(r'(\w+)=(?:"([^"]*)"|\'([^\']*)\'|([^\s]+))|(?:"([^"]*)"|\'([^\']*)\'|([^\s]+))')

    for match in re.finditer(pattern, cmd):
        # Check for a key-value pair
        # 检查是否为键值对
        if match.group(1):
            key = match.group(1)
            # The value could be in group 2 (double quotes), 3 (single quotes), or 4 (unquoted)
            # 值可能在第 2 组（双引号）、第 3 组（单引号）或第 4 组（不带引号）
            value = match.group(2) or match.group(3) or match.group(4)
            kwargs[key] = value
        else:
            # It's a positional argument
            # 这是位置参数
            value = match.group(5) or match.group(6) or match.group(7)
            if value:
                args.append(value)
    
    return args, kwargs

# Regular expressions for command line arguments
# 命令行参数的正则表达式
INT_WITHOUT_SIGN_REG = r"(\d+)"
TEXT_REG = r"([a-zA-Z]+)"
POS_REG = r"\((-?\d+),\s*(-?\d+)\)"
COLOR_REG = r"\((\d+),\s*(\d+),\s*(\d+)\)"
KANA_PATTERN = re.compile(r'[\u3040-\u309F\u30A0-\u30FF]')

def process_cmd(cmd: str):
    """
    Processes the user's command line input to generate a meme.
    处理用户的命令行输入以生成表情包。

    This function handles parsing the command, fetching character and sticker data,
    determining font and colors, and finally calling `generate_meme` to create the image.
    此函数负责解析命令、获取角色和贴纸数据、确定字体和颜色，最后调用 `generate_meme` 创建图片。

    Args:
        cmd (str): The command-line string provided by the user. 用户提供的命令行字符串。
    """
    args, kwargs = parse_command_line_args(cmd)
    print(args)
    print(kwargs)
    assert len(args) >= 1

    # Define the output path for the generated image
    # 定义生成图片的输出路径
    output_path = f"temp/pjsk_sticker/{time()}.png"
    character = None
    character_index = None
    character_team = None
    
    # Parse character and character index from positional arguments
    # 从位置参数中解析角色和角色索引
    if len(args) >= 2:
        character = args[0]
        int_match = re.search(INT_WITHOUT_SIGN_REG, character)
        if int_match:
            character_index = int(int_match.group(1))
        text_match = re.search(TEXT_REG, character)
        if text_match:
            character = text_match.group(1).lower()

    # Load character data and find the character
    # 加载角色数据并找到角色
    with open("characters.json", "r") as f:
        characters: Dict[str, Any] = json.load(f)
    for value in characters.values():
        if character in value["names"]:  # type: ignore
            character = random.choice(value["characters"])["roma"]  # type: ignore
            character_team = value["shortname"]  # type: ignore
            break
        for char in value["characters"]:  # type: ignore
            if character in char["names"]:
                character = char["roma"]
                character_team = value["shortname"]  # type: ignore
                break

    # Load character sticker data
    # 加载角色贴纸数据
    with open("character_stickers.json", "r") as f:
        character_stickers: Dict[str, int] = json.load(f)

    # If character is not specified, choose a random one
    # 如果未指定角色，则随机选择一个
    if character is None:
        team = random.choice(list(characters.values()))
        character_team = team["shortname"]  # type: ignore
        character = random.choice(team["characters"])["roma"]  # type: ignore

    # If character index is not specified, choose a random one
    # 如果未指定角色索引，则随机选择一个
    if character_index is None:
        character_index = random.randint(1, character_stickers[character])

    # Set default text position, then override if 'pos' argument is provided
    # 设置默认文本位置，如果提供了 'pos' 参数则覆盖
    pos = (20, 10)
    if "pos" in kwargs:
        pos_match = re.search(POS_REG, kwargs["pos"])
        if pos_match:
            pos = (int(pos_match.group(1)), int(pos_match.group(2)))

    # Set default text color, then override based on character or 'clr' argument
    # 设置默认文本颜色，然后根据角色或 'clr' 参数进行覆盖
    color = (0, 0, 0)
    with open("character_colors.json", "r") as f:
        character_color: Dict[str, List[int]] = json.load(f)
    if character in character_color:
        color = tuple(character_color[character])
    if "clr" in kwargs:
        color_match = re.search(COLOR_REG, kwargs["clr"])
        if color_match:
            color = (
                int(color_match.group(1)),
                int(color_match.group(2)),
                int(color_match.group(3)),
            )

    # Set default stroke color, then override if 'stkclr' argument is provided
    # 设置默认描边颜色，如果提供了 'stkclr' 参数则覆盖
    stroke_color = (255, 255, 255)
    if "stkclr" in kwargs:
        stroke_color_match = re.search(COLOR_REG, kwargs["stkclr"])
        if stroke_color_match:
            stroke_color = (
                int(stroke_color_match.group(1)),
                int(stroke_color_match.group(2)),
                int(stroke_color_match.group(3)),
            )

    # Determine font based on text content (Japanese kana) or 'font' argument
    # 根据文本内容（日文假名）或 'font' 参数确定字体
    fonts = ["assets/fonts/ShangShouFangTangTi.ttf", "assets/fonts/YurukaStd.ttf"]
    if re.search(KANA_PATTERN, args[-1]):
        font = fonts[1]
    else:
        font = fonts[0]
    if "font" in kwargs:
        font = fonts[int(kwargs["font"])]

    # Create the output directory if it doesn't exist
    # 如果输出目录不存在，则创建
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Call the meme generation function with all processed arguments
    # 调用 meme 生成函数，传入所有处理过的参数
    generate_meme(
        background_path=f"assets/pjsk_sticker/{character_team}/{character}/{character}{character_index}.png",
        text=args[-1],
        position=pos,
        text_color=color,
        font_size=int(kwargs.get("fs", 50)),
        stroke_color=stroke_color,
        stroke_width=int(kwargs.get("stkw", 4)),
        font_path=font,
        rotation_angle=int(kwargs.get("rot", 15)),
        output_path=output_path,
    )
    return os.path.abspath(output_path)


# --- Example usage ---
# --- 示例用法 ---
if __name__ == "__main__":
    # print(process_cmd("你好"))
    print(process_cmd(input(">>> ")))
