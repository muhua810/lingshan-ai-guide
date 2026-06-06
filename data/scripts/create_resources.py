"""
创建项目资源文件
生成小程序图标、图片等资源
"""

import os

# SVG图标模板
SVG_ICONS = {
    'home': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#999999">
  <path d="M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z"/>
</svg>''',

    'home-active': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#1a73e8">
  <path d="M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z"/>
</svg>''',

    'chat': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#999999">
  <path d="M20 2H4c-1.1 0-1.99.9-1.99 2L2 22l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm-2 12H6v-2h12v2zm0-3H6V9h12v2zm0-3H6V6h12v2z"/>
</svg>''',

    'chat-active': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#1a73e8">
  <path d="M20 2H4c-1.1 0-1.99.9-1.99 2L2 22l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm-2 12H6v-2h12v2zm0-3H6V9h12v2zm0-3H6V6h12v2z"/>
</svg>''',

    'map': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#999999">
  <path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z"/>
</svg>''',

    'map-active': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#1a73e8">
  <path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z"/>
</svg>''',

    'profile': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#999999">
  <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/>
</svg>''',

    'profile-active': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#1a73e8">
  <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"/>
</svg>''',

    'marker': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#ea4335">
  <path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z"/>
</svg>''',

    'logo': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
  <circle cx="50" cy="50" r="45" fill="#1a73e8"/>
  <text x="50" y="65" font-size="40" text-anchor="middle" fill="white" font-family="Arial">灵</text>
</svg>''',

    'avatar': '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
  <circle cx="50" cy="50" r="45" fill="#e8f0fe"/>
  <circle cx="50" cy="40" r="15" fill="#1a73e8"/>
  <path d="M50 60 C30 60 20 75 20 90 L80 90 C80 75 70 60 50 60" fill="#1a73e8"/>
</svg>'''
}

# HTML模板用于生成占位图片
HTML_TEMPLATE = '''<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>资源预览</title>
  <style>
    body {{ font-family: Arial, sans-serif; padding: 20px; }}
    .icon-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; }}
    .icon-item {{ text-align: center; padding: 20px; border: 1px solid #eee; border-radius: 8px; }}
    .icon-item img {{ width: 48px; height: 48px; }}
    .icon-item p {{ margin: 10px 0 0; font-size: 12px; color: #666; }}
  </style>
</head>
<body>
  <h1>灵山胜境AI数字人导游 - 资源预览</h1>
  <div class="icon-grid">
    {icons}
  </div>
</body>
</html>'''

ICON_ITEM = '''<div class="icon-item">
  <img src="{filename}" alt="{name}">
  <p>{name}</p>
</div>'''


def create_svg_files():
    """创建SVG图标文件"""
    icons_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'miniprogram', 'assets', 'icons')
    os.makedirs(icons_dir, exist_ok=True)

    for name, svg_content in SVG_ICONS.items():
        filepath = os.path.join(icons_dir, f'{name}.svg')
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(svg_content)
        print(f'Created: {filepath}')


def create_preview_html():
    """创建资源预览HTML"""
    icons_html = ''
    for name in SVG_ICONS.keys():
        icons_html += ICON_ITEM.format(filename=f'{name}.svg', name=name)

    html_content = HTML_TEMPLATE.format(icons=icons_html)

    preview_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'preview')
    os.makedirs(preview_dir, exist_ok=True)

    filepath = os.path.join(preview_dir, 'resources.html')
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html_content)
    print(f'Created: {filepath}')


def create_sample_data():
    """创建示例数据文件"""
    data_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'sample')
    os.makedirs(data_dir, exist_ok=True)

    # 景点数据
    attractions = [
        {
            "id": 1,
            "name": "灵山大佛",
            "category": "佛教文化",
            "description": "世界最高露天青铜释迦牟尼立像",
            "latitude": 31.4256,
            "longitude": 120.0923,
            "ticket_price": 210,
            "visit_duration": 1.5
        },
        {
            "id": 2,
            "name": "灵山梵宫",
            "category": "艺术建筑",
            "description": "被誉为'佛教艺术的卢浮宫'",
            "latitude": 31.4248,
            "longitude": 120.0935,
            "ticket_price": 210,
            "visit_duration": 2.0
        },
        {
            "id": 3,
            "name": "九龙灌浴",
            "category": "动态景观",
            "description": "佛陀诞生的神圣再现",
            "latitude": 31.4252,
            "longitude": 120.0918,
            "ticket_price": 210,
            "visit_duration": 0.5
        }
    ]

    import json
    attractions_path = os.path.join(data_dir, 'attractions.json')
    with open(attractions_path, 'w', encoding='utf-8') as f:
        json.dump(attractions, f, ensure_ascii=False, indent=2)
    print(f'Created: {attractions_path}')

    # 故事数据
    stories = [
        {
            "id": 1,
            "title": "玄奘法师与小灵山的渊源",
            "category": "历史",
            "duration": 2,
            "content": "唐贞观年间，玄奘法师西行取经归来..."
        },
        {
            "id": 2,
            "title": "灵山大佛的建造故事",
            "category": "历史",
            "duration": 1.5,
            "content": "灵山大佛的建造源于赵朴初先生的'五方五佛'理念..."
        }
    ]

    stories_path = os.path.join(data_dir, 'stories.json')
    with open(stories_path, 'w', encoding='utf-8') as f:
        json.dump(stories, f, ensure_ascii=False, indent=2)
    print(f'Created: {stories_path}')

    # 问答对数据
    qa_pairs = [
        {
            "question": "灵山大佛有多高？",
            "answer": "灵山大佛高88米，是目前世界上最高大的露天青铜释迦牟尼立像。",
            "category": "attraction"
        },
        {
            "question": "门票多少钱？",
            "answer": "灵山胜境门票210元/人，包含景区内所有景点。",
            "category": "ticket"
        },
        {
            "question": "开放时间是什么时候？",
            "answer": "景区开放时间为07:00-17:30。",
            "category": "ticket"
        }
    ]

    qa_path = os.path.join(data_dir, 'qa_pairs.json')
    with open(qa_path, 'w', encoding='utf-8') as f:
        json.dump(qa_pairs, f, ensure_ascii=False, indent=2)
    print(f'Created: {qa_path}')


def main():
    """主函数"""
    print('=' * 50)
    print('创建项目资源文件')
    print('=' * 50)

    print('\n1. 创建SVG图标...')
    create_svg_files()

    print('\n2. 创建预览页面...')
    create_preview_html()

    print('\n3. 创建示例数据...')
    create_sample_data()

    print('\n' + '=' * 50)
    print('资源文件创建完成！')
    print('=' * 50)


if __name__ == '__main__':
    main()
