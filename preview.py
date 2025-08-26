import base64
import os
import json

def generate_markdown_preview(base_dir, characters_file, output_file='preview.md'):
    """
    读取指定目录下的图片文件和角色数据文件，并按文件夹结构生成一个Markdown预览文件。
    文件夹名将根据角色数据文件中的名称进行匹配和显示。

    Args:
        base_dir (str): 要读取的根目录，例如 'assert/pjsk_sticker'。
        characters_file (str): 包含角色数据的JSON文件名。
        output_file (str): 输出的Markdown文件名，默认为 'preview.md'。
    """
    # 加载角色数据文件
    try:
        with open(characters_file, 'r', encoding='utf-8') as f:
            characters_data = json.load(f)
    except FileNotFoundError:
        print(f"错误: 找不到文件 {characters_file}")
        return
    except json.JSONDecodeError:
        print(f"错误: 文件 {characters_file} 不是有效的JSON格式")
        return

    # 创建一个映射，用于将文件夹短名映射到完整名称
    unit_map = {}
    character_map = {}
    
    # 获取JSON中定义的一级和二级目录的顺序
    ordered_unit_shortnames = []
    ordered_character_romas = {}

    for unit_name, unit_info in characters_data.items():
        # 建立一级目录（短名）到完整名称的映射
        shortname = unit_info.get("shortname")
        if shortname:
            unit_map[shortname] = unit_info.get("name", unit_name)
            ordered_unit_shortnames.append(shortname)
        
        # 建立二级目录（罗马音）到角色日文名的映射，并记录顺序
        char_romas = []
        for char in unit_info.get("characters", []):
            roma = char.get("roma")
            name = char.get("name")
            if roma and name:
                character_map[roma] = name
                char_romas.append(roma)
        ordered_character_romas[shortname] = char_romas

    # 存放文件结构的字典
    # 结构为: {一级目录: {二级目录: [图片文件名, ...]}}
    file_structure = {}

    # 遍历根目录下的所有文件和文件夹
    for root, dirs, files in os.walk(base_dir, topdown=True):
        # 排除根目录自身，只处理子文件夹
        if root == base_dir:
            continue

        # 获取目录的相对路径，并分割成部分
        relative_path = os.path.relpath(root, base_dir)
        path_parts = relative_path.split(os.sep)

        # 确保路径至少有两级（例如 'AAA/bbb'）
        if len(path_parts) >= 2:
            top_level_dir = path_parts[0]
            second_level_dir = path_parts[1]
            
            # 确保 top_level_dir 在字典中
            if top_level_dir not in file_structure:
                file_structure[top_level_dir] = {}
            
            # 确保 second_level_dir 在字典中
            if second_level_dir not in file_structure[top_level_dir]:
                file_structure[top_level_dir][second_level_dir] = []

            # 过滤出图片文件（这里只处理常见的图片格式）
            image_files = sorted([f for f in files if f.endswith(('.png', '.jpg', '.jpeg', '.gif'))])
            
            # 添加文件到结构中
            for image_file in image_files:
                file_structure[top_level_dir][second_level_dir].append(image_file)

    # 开始构建Markdown内容
    markdown_content = "# PJSK Sticker Preview\n\n"

    # 按照JSON中定义的一级目录顺序进行遍历
    for top_level_dir in ordered_unit_shortnames:
        if top_level_dir in file_structure:
            # 获取一级目录的显示名称，如果不存在则使用原名
            display_name = unit_map.get(top_level_dir, top_level_dir)
            markdown_content += f"## {display_name}\n\n"
            
            # 按照JSON中定义的二级目录顺序进行遍历
            for second_level_dir in ordered_character_romas.get(top_level_dir, []):
                if second_level_dir in file_structure[top_level_dir]:
                    # 获取二级目录的显示名称，如果不存在则使用原名
                    display_name_char = character_map.get(second_level_dir, second_level_dir)
                    markdown_content += f"### {display_name_char}\n\n"
                    
                    # 添加表格标题
                    markdown_content += "| image | name |\n"
                    markdown_content += "|:-----:|:----:|\n"
                    
                    # 添加图片行
                    for image_name in sorted(file_structure[top_level_dir][second_level_dir]):
                        # 构建图片的相对路径
                        image_path = os.path.join(base_dir, top_level_dir, second_level_dir, image_name).replace(os.sep, '/')
                        
                        # 构建Markdown图片语法
                        markdown_content += f"| <img src=\"{image_path}\" width=\"100\" /> | {'.'.join(image_name.split('.')[:-1])} |\n"
                        # markdown_content += f"<img src=\"{image_path}\" width=\"100\" />\n\n{'.'.join(image_name.split('.')[:-1])}\n\n---\n\n"
                        # 使用base64 Data URL
                        # with open(image_path, "rb") as img_file:
                        #     base64_str = base64.b64encode(img_file.read()).decode('utf-8')
                        #     markdown_content += f"<img src=\"data:image/png;base64,{base64_str}\" width=\"100\" />\n\n{'.'.join(image_name.split('.')[:-1])}\n\n---\n\n"

                    
                    # markdown_content += "\n" # 在每个表格后添加空行

    # 将内容写入到文件中
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(markdown_content)

    print(f"Markdown文件已成功生成：{output_file}")


if __name__ == "__main__":
    # 假设你的目录结构在 'assets/pjsk_sticker'
    # 请根据实际情况修改这个路径
    input_dir = 'assets/pjsk_sticker'
    characters_file = 'characters.json' # 角色数据文件
    generate_markdown_preview(input_dir, characters_file)

