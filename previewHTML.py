import os
import json
import base64


def generate_html_preview(base_dir: str, characters_file: str, output_file: str = 'preview.html') -> None:
    """
    读取指定目录下的图片文件和角色数据文件，并按文件夹结构生成一个美观的HTML预览文件。
    文件夹名将根据角色数据文件中的名称进行匹配和显示。

    Args:
        base_dir (str): 要读取的根目录，例如 'assert/pjsk_sticker'。
        characters_file (str): 包含角色数据的JSON文件名。
        output_file (str): 输出的HTML文件名，默认为 'preview.html'。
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

    # 自定义排序函数：按数字值排序
    def natural_sort_key(s):
        import re
        # 将字符串分割成数字和非数字部分
        parts = re.split(r'(\d+)', s)
        # 将数字部分转换为整数，非数字部分保持不变
        return [int(part) if part.isdigit() else part.lower() for part in parts]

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
            image_files = sorted([f for f in files if f.endswith(('.png', '.jpg', '.jpeg', '.gif'))], key=natural_sort_key)
            
            # 添加文件到结构中
            for image_file in image_files:
                file_structure[top_level_dir][second_level_dir].append(image_file)

    # 开始构建HTML内容
    html_content = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PJSK Sticker Preview</title>
    <!-- Tailwind CSS -->
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- Font Awesome -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style type="text/tailwindcss">
        @layer utilities {
            .content-auto {
                content-visibility: auto;
            }
            .sticker-card {
                @apply bg-white rounded-lg shadow-md overflow-hidden transition-all duration-300 hover:shadow-xl;
            }
            .sticker-img {
                @apply w-full h-40 object-cover object-center;
            }
            .nav-item {
                @apply px-4 py-2 rounded-md transition-all duration-200 hover:bg-gray-100 cursor-pointer;
            }
            .nav-item.active {
                @apply bg-blue-50 text-blue-600 font-medium;
            }
        }
    </style>
</head>
<body class="bg-gray-50 min-h-screen">
    <div class="container mx-auto px-4 py-8 max-w-7xl">
        <header class="mb-8 text-center">
            <h1 class="text-3xl md:text-4xl font-bold text-gray-800 mb-2">PJSK Sticker Preview</h1>
        </header>

        <div class="flex flex-col md:flex-row gap-6">
            <!-- 侧边导航 -->
            <aside class="md:w-64 lg:w-72 shrink-0">
                <div class="bg-white rounded-lg shadow-sm p-4 sticky top-4">
                    <h2 class="text-lg font-semibold mb-3 text-gray-700"><i class="fas fa-list mr-2"></i>团体列表</h2>
                    <nav class="space-y-1" id="unit-nav">
'''
# 生成团体导航
    for top_level_dir in ordered_unit_shortnames:
        display_name = unit_map.get(top_level_dir, top_level_dir)
        html_content += f'''                        <div class="nav-item unit-item" data-unit="{top_level_dir}"><i class="fas fa-users mr-2"></i>{display_name}</div>
'''
        # 添加角色子导航
        html_content += f'''                        <div class="pl-8 space-y-1 hidden unit-characters" id="characters-{top_level_dir}">
'''
        for second_level_dir in ordered_character_romas.get(top_level_dir, []):
            display_name_char = character_map.get(second_level_dir, second_level_dir)
            html_content += f'''                            <div class="nav-item character-item" data-unit="{top_level_dir}" data-character="{second_level_dir}"><i class="fas fa-user mr-2"></i>{display_name_char}</div>
'''
        html_content += '''                        </div>
'''

    html_content += '''                    </nav>
                </div>
            </aside>

            <!-- 主内容区 -->
            <main class="flex-1">
                <div class="bg-white rounded-lg shadow-sm p-6" id="content-area">
                    <h2 class="text-2xl font-bold mb-6 text-gray-800" id="current-title">所有贴纸</h2>
                    <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4" id="sticker-grid">
'''

    # 生成所有贴纸的初始视图
    for top_level_dir in ordered_unit_shortnames:
        if top_level_dir in file_structure:
            for second_level_dir in ordered_character_romas.get(top_level_dir, []):
                if second_level_dir in file_structure[top_level_dir]:
                    display_name = unit_map.get(top_level_dir, top_level_dir)
                    display_name_char = character_map.get(second_level_dir, second_level_dir)
                    # 确保使用自然排序来显示图片
                    for image_name in sorted(file_structure[top_level_dir][second_level_dir], key=natural_sort_key):
                        # 使用相对URL路径，而不是base64编码
                        # 假设生成的HTML文件位于与assets目录同级的位置
                        relative_image_path = os.path.join(base_dir, top_level_dir, second_level_dir, image_name).replace(os.sep, '/')
                        # 添加贴纸卡片
                        html_content += f'''                        <div class="sticker-card" data-unit="{top_level_dir}" data-character="{second_level_dir}">
                            <img src="{relative_image_path}" alt="{'.'.join(image_name.split('.')[:-1])}" class="sticker-img">
                            <div class="p-3">
                                <p class="text-sm font-medium text-gray-800 truncate">{'.'.join(image_name.split('.')[:-1])}</p>
                                <p class="text-xs text-gray-500 mt-1">{display_name} / {display_name_char}</p>
                            </div>
                        </div>
'''

    html_content += '''                    </div>
                </div>
            </main>
        </div>
    </div>

    <script>
        // 侧边栏导航交互
        document.addEventListener('DOMContentLoaded', function() {
            const unitItems = document.querySelectorAll('.unit-item');
            const characterItems = document.querySelectorAll('.character-item');
            const stickerCards = document.querySelectorAll('.sticker-card');
            const currentTitle = document.getElementById('current-title');

            // 切换团体展开/收起
            unitItems.forEach(item => {
                item.addEventListener('click', function() {
                    const unit = this.getAttribute('data-unit');
                    const charactersEl = document.getElementById(`characters-${unit}`);
                    charactersEl.classList.toggle('hidden');

                    // 切换图标
                    const icon = this.querySelector('i');
                    if (charactersEl.classList.contains('hidden')) {
                        icon.classList.remove('fa-chevron-down');
                        icon.classList.add('fa-users');
                    } else {
                        icon.classList.remove('fa-users');
                        icon.classList.add('fa-chevron-down');
                    }

                    // 重置所有选中状态
                    unitItems.forEach(i => i.classList.remove('active'));
                    characterItems.forEach(i => i.classList.remove('active'));

                    // 选中当前团体
                    this.classList.add('active');

                    // 筛选贴纸
                    filterStickers(unit, null);
                    const unitName = this.textContent.trim();
                    currentTitle.textContent = `${unitName} - 所有角色`;
                });
            });

            // 选择角色
            characterItems.forEach(item => {
                item.addEventListener('click', function() {
                    const unit = this.getAttribute('data-unit');
                    const character = this.getAttribute('data-character');

                    // 重置所有选中状态
                    unitItems.forEach(i => i.classList.remove('active'));
                    characterItems.forEach(i => i.classList.remove('active'));

                    // 选中当前角色和对应团体
                    this.classList.add('active');
                    const unitItem = document.querySelector(`.unit-item[data-unit="${unit}"]`);
                    unitItem.classList.add('active');

                    // 展开当前团体的角色列表
                    document.getElementById(`characters-${unit}`).classList.remove('hidden');
                    // 切换图标为展开状态
                    const icon = unitItem.querySelector('i');
                    icon.classList.remove('fa-users');
                    icon.classList.add('fa-chevron-down');

                    // 筛选贴纸
                    filterStickers(unit, character);
                    const unitName = unitItem.textContent.trim();
                    const charName = this.textContent.trim();
                    currentTitle.textContent = `${unitName} - ${charName}`;
                });
            });

            // 筛选贴纸函数
            function filterStickers(unit, character) {
                stickerCards.forEach(card => {
                    const cardUnit = card.getAttribute('data-unit');
                    const cardCharacter = card.getAttribute('data-character');

                    if (unit === null) {
                        // 显示所有
                        card.style.display = 'block';
                    } else if (character === null) {
                        // 只按团体筛选
                        card.style.display = cardUnit === unit ? 'block' : 'none';
                    } else {
                        // 按团体和角色筛选
                        card.style.display = (cardUnit === unit && cardCharacter === character) ? 'block' : 'none';
                    }
                });
            }

            // 初始显示所有贴纸
            currentTitle.textContent = '所有贴纸';
        });
    </script>
</body>
</html>'''

    # 将内容写入到文件中
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)

    print(f"HTML文件已成功生成：{output_file}")


if __name__ == "__main__":
    # 假设你的目录结构在 'assets/pjsk_sticker'
    # 请根据实际情况修改这个路径
    input_dir = 'assets/pjsk_sticker'
    characters_file = 'characters.json' # 角色数据文件
    generate_html_preview(input_dir, characters_file)
