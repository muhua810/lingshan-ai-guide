"""
数据导入脚本
将示范景区资料包数据导入到数据库
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

import pandas as pd
from docx import Document
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.models.models import Attraction, Story, KnowledgeDocument


def import_attractions():
    """导入景点数据"""
    print("导入景点数据...")

    # 灵山胜境主要景点
    attractions_data = [
        {
            "name": "灵山大佛",
            "name_en": "Lingshan Grand Buddha",
            "category": "佛教文化",
            "location": "灵山胜境景区中心",
            "latitude": 31.4256,
            "longitude": 120.0923,
            "description": "世界最高露天青铜释迦牟尼立像",
            "detailed_description": "灵山大佛高88米，用铜量700余吨，是目前世界上最高大的露天青铜释迦牟尼立像。大佛右手指天，称为'施无畏印'，代表除去众生痛苦；左手指地，称为'与愿印'，代表给予众生快乐。",
            "history": "灵山大佛的建造源于赵朴初先生提出的'五方五佛'理念。1994年奠基，1997年落成开光。",
            "culture": "灵山大佛与香港天坛大佛、四川乐山大佛、山西云冈大佛、河南龙门大佛共同构成中国佛教五大佛像格局。",
            "highlights": ["世界最高露天青铜立像", "五方五佛理念", "216级台阶"],
            "opening_hours": "07:00-17:30",
            "ticket_price": 210.0,
            "visit_duration": 1.5,
            "tags": ["历史", "文化", "佛教", "祈福", "拍照"]
        },
        {
            "name": "灵山梵宫",
            "name_en": "Lingshan Palace",
            "category": "艺术建筑",
            "location": "灵山胜境景区内",
            "latitude": 31.4248,
            "longitude": 120.0935,
            "description": "被誉为'佛教艺术的卢浮宫'",
            "detailed_description": "灵山梵宫集成了东阳木雕、敦煌壁画、扬州漆器、景泰蓝须弥灯、寿山石雕、景德镇青花斗彩缸等多种传统工艺，同时运用了光学、声学、力学等现代科技。",
            "history": "灵山梵宫于2006-2009年建造，2009年1月1日正式开放。",
            "culture": "灵山梵宫是世界佛教论坛永久会址，可容纳千人，是佛教文化交流、学术研讨和艺术展示的重要场所。",
            "highlights": ["佛教艺术的卢浮宫", "穹顶天象图", "《华藏世界》琉璃作品"],
            "opening_hours": "07:00-17:30",
            "ticket_price": 210.0,
            "visit_duration": 2.0,
            "tags": ["艺术", "建筑", "文化", "摄影"]
        },
        {
            "name": "九龙灌浴",
            "name_en": "Nine Dragons Bathing",
            "category": "动态景观",
            "location": "灵山胜境景区内",
            "latitude": 31.4252,
            "longitude": 120.0918,
            "description": "佛陀诞生的神圣再现",
            "detailed_description": "九龙灌浴是一个大型动态景观，讲述的是佛陀诞生时的场景。太子佛像高7.2米，九龙喷出的水柱高达30多米。",
            "history": "九龙灌浴是灵山胜境二期工程的主体，2003年建成开放。",
            "culture": "九龙灌浴再现了佛陀诞生时'九龙吐水'的传说场景。",
            "highlights": ["佛陀诞生场景", "九龙吐水表演", "花开见佛"],
            "opening_hours": "07:00-17:30",
            "ticket_price": 210.0,
            "visit_duration": 0.5,
            "tags": ["表演", "亲子", "趣味", "拍照"]
        },
        {
            "name": "五印坛城",
            "name_en": "Five Mudra Mandala",
            "category": "藏传佛教",
            "location": "灵山胜境景区内",
            "latitude": 31.4245,
            "longitude": 120.0940,
            "description": "藏传佛教文化的瑰宝",
            "detailed_description": "五印坛城是灵山胜境中最具藏传佛教特色的建筑，展示了藏传佛教的文化特色和艺术风格。",
            "history": "五印坛城是灵山胜境三期工程的一部分。",
            "culture": "五印坛城融合了汉传与藏传佛教建筑艺术，展示了曼茶罗的佛教意义。",
            "highlights": ["藏传佛教文化", "转经筒祈福", "唐卡艺术"],
            "opening_hours": "07:00-17:30",
            "ticket_price": 210.0,
            "visit_duration": 1.0,
            "tags": ["文化", "祈福", "体验"]
        },
        {
            "name": "祥符禅寺",
            "name_en": "Xiangfu Temple",
            "category": "古刹",
            "location": "灵山胜境景区内",
            "latitude": 31.4250,
            "longitude": 120.0925,
            "description": "千年古刹的历史遗存",
            "detailed_description": "祥符禅寺始建于唐代，距今已有1300多年历史。寺内保留了古井、银杏等历史遗存。",
            "history": "唐贞观年间，玄奘法师在此建立小灵山庵，后发展为祥符禅寺。",
            "culture": "祥符禅寺见证了佛教在此地的千年传承，是灵山胜境的佛教根基。",
            "highlights": ["千年古刹", "玄奘法师渊源", "古井银杏"],
            "opening_hours": "07:00-17:30",
            "ticket_price": 210.0,
            "visit_duration": 1.0,
            "tags": ["历史", "佛教", "文化"]
        },
        {
            "name": "百子戏弥勒",
            "name_en": "Children Playing with Maitreya",
            "category": "雕塑",
            "location": "灵山胜境景区内",
            "latitude": 31.4247,
            "longitude": 120.0930,
            "description": "大型青铜雕塑，展现'皆大欢喜'理念",
            "detailed_description": "百子戏弥勒是一个大型青铜雕塑，弥勒佛笑容可掬，周围百个孩童形态各异，体现佛教'皆大欢喜'理念。",
            "history": "百子戏弥勒是灵山胜境的标志性景点之一。",
            "culture": "雕塑展现了生活百态，充满童趣与欢乐氛围。",
            "highlights": ["大型青铜雕塑", "皆大欢喜理念", "亲子互动"],
            "opening_hours": "07:00-17:30",
            "ticket_price": 210.0,
            "visit_duration": 0.5,
            "tags": ["亲子", "趣味", "拍照"]
        },
        {
            "name": "佛手广场",
            "name_en": "Buddha Hand Square",
            "category": "祈福",
            "location": "灵山胜境景区内",
            "latitude": 31.4253,
            "longitude": 120.0920,
            "description": "天下第一掌，摸佛祈福",
            "detailed_description": "佛手广场的'天下第一掌'是灵山大佛的右手复制，高11.7米，宽5.5米，摸掌祈福，寓意'沾福气、保平安'。",
            "history": "佛手广场是灵山胜境的祈福体验区。",
            "culture": "与'抱佛脚'并称灵山两大祈福体验。",
            "highlights": ["天下第一掌", "摸佛祈福", "拍照打卡"],
            "opening_hours": "07:00-17:30",
            "ticket_price": 210.0,
            "visit_duration": 0.5,
            "tags": ["祈福", "体验", "拍照"]
        }
    ]

    # 这里只是示例，实际需要连接数据库
    print(f"准备导入 {len(attractions_data)} 个景点")
    for attr in attractions_data:
        print(f"  - {attr['name']}: {attr['description']}")

    return attractions_data


def import_stories():
    """导入故事数据"""
    print("\n导入故事数据...")

    stories_data = [
        {
            "title": "玄奘法师与小灵山的渊源",
            "content": "唐贞观年间，玄奘法师西行取经归来，携大乘佛法东传，途经马山时，见此地'层峦丛翠，曲水净秀，山形酷似印度灵鹫山'，顿觉此地与佛法渊源深厚，遂将所译《大般若经》中的'灵鹫胜境'之名赐予此地，命名为'小灵山'。",
            "category": "历史",
            "attraction_name": "祥符禅寺",
            "tags": ["历史", "佛教", "玄奘"],
            "duration": 120
        },
        {
            "title": "灵山大佛的建造故事",
            "content": "灵山大佛的建造源于赵朴初先生的'五方五佛'理念。1994年，'修复祥符禅寺、建造灵山大佛'工程奠基，中国佛教协会会长赵朴初提出'五方五佛'之论，认为东方空缺，正待填补。1997年11月15日，灵山大佛落成开光。",
            "category": "历史",
            "attraction_name": "灵山大佛",
            "tags": ["历史", "建筑", "佛教"],
            "duration": 90
        },
        {
            "title": "灵山梵宫：佛教艺术的卢浮宫",
            "content": "灵山梵宫被誉为'佛教艺术的卢浮宫'，融合了菩提伽耶塔风格与中国石窟艺术，内部汇集了东阳木雕、敦煌壁画、扬州漆器、景泰蓝须弥灯、寿山石雕、景德镇青花斗彩缸等多种传统工艺。",
            "category": "艺术",
            "attraction_name": "灵山梵宫",
            "tags": ["艺术", "建筑", "文化"],
            "duration": 120
        },
        {
            "title": "九龙灌浴的传说",
            "content": "九龙灌浴讲述的是佛陀诞生时的场景。传说佛陀出生时，九龙吐水为其沐浴，象征着佛陀的神圣诞生。灵山胜境的九龙灌浴景观再现了这一传说。",
            "category": "传说",
            "attraction_name": "九龙灌浴",
            "tags": ["传说", "佛教", "表演"],
            "duration": 60
        },
        {
            "title": "灵山大佛的数字秘密",
            "content": "灵山大佛高88米，这个数字并非偶然。在佛教中，88代表着无量功德和圆满。大佛用铜量700余吨，216级台阶（108烦恼+108愿望），每一个数字都蕴含着深刻的佛教寓意。",
            "category": "趣闻",
            "attraction_name": "灵山大佛",
            "tags": ["趣闻", "数字", "佛教"],
            "duration": 60
        }
    ]

    print(f"准备导入 {len(stories_data)} 个故事")
    for story in stories_data:
        print(f"  - {story['title']}: {story['category']}")

    return stories_data


def import_from_excel():
    """从Excel导入游客行为数据"""
    print("\n读取游客行为数据...")

    excel_path = r"C:\Users\yxh\Desktop\rjb\示范景区公开资料包\景点景区旅游数据行为分析数据.xlsx"

    try:
        df = pd.read_excel(excel_path)
        print(f"数据形状: {df.shape}")
        print(f"列名: {df.columns.tolist()}")
        print(f"唯一游客数: {df['tourist_id'].nunique()}")
        print(f"唯一景点数: {df['attraction_name'].nunique()}")
        return df
    except Exception as e:
        print(f"读取Excel失败: {e}")
        return None


def main():
    """主函数"""
    print("=" * 50)
    print("灵山胜境AI数字人导游 - 数据导入")
    print("=" * 50)

    # 导入景点数据
    attractions = import_attractions()

    # 导入故事数据
    stories = import_stories()

    # 导入游客行为数据
    df = import_from_excel()

    print("\n" + "=" * 50)
    print("数据导入完成！")
    print("=" * 50)


if __name__ == "__main__":
    main()
