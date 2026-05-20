#!/usr/bin/env python3
"""
批次翻譯 scummtr 譯文中 [room:ON#xxx] / [room:OC#xxx] 開頭的英文物件名 / 互動回應。

用法:
    python3 translate-objects.py <input.txt> [output.txt]

預設 in-place 寫回；給 output.txt 則寫到新檔。

字典可以擴充：直接在下方 DICT 加項目即可。
"""
import re
import sys

DICT = {
    # 場景物件 — 廚房 / 客廳
    'door': '門', 'doorbell': '門鈴', 'doorway': '門口', 'cell door': '牢房門',
    'window': '窗戶', 'wall': '牆', 'floor': '地板', 'ceiling': '天花板',
    'table': '桌子', 'chair': '椅子', 'desk': '書桌', 'sofa': '沙發',
    'bed': '床', 'dresser': '衣櫃', 'closet': '衣櫥',
    'drawer': '抽屜', 'desk drawer': '抽屜', 'shelf': '架子',
    'lamp': '檯燈', 'light': '燈', 'flashlight': '手電筒', 'candle': '蠟燭',
    'mirror': '鏡子', 'painting': '畫', 'picture': '圖片', 'photo': '照片', 'photograph': '照片',
    'frame': '畫框', 'rug': '地毯', 'rug corner': '地毯角', 'carpet': '地毯', 'mat': '腳墊',
    'curtain': '窗簾',

    # 廚房用具
    'sink': '水槽', 'faucet': '水龍頭', 'stove': '爐子', 'oven': '烤箱',
    'fridge': '冰箱', 'refrigerator': '冰箱', 'cabinet': '櫃子', 'microwave': '微波爐',
    'cup': '杯子', 'glass': '玻璃杯', 'plate': '盤子', 'bowl': '碗', 'pot': '鍋', 'pan': '平底鍋',
    'kettle': '水壺', 'bottle': '瓶子', 'can': '罐子', 'jar': '罐子',
    'fork': '叉子', 'knife': '刀', 'spoon': '湯匙',

    # 食物
    'food': '食物', 'snack': '零食', 'candy': '糖果', 'sandwich': '三明治',
    'apple': '蘋果', 'banana': '香蕉', 'stale bread': '隔夜麵包',
    'egg': '蛋', 'water': '水', 'whiskey': '威士忌', 'peanuts': '花生',

    # 電器
    'TV': '電視', 'television': '電視', 'phone': '電話', 'telephone': '電話',
    'pay phone': '公共電話', 'receiver': '話筒', 'power cord': '電源線',
    'computer': '電腦', 'radio': '收音機', 'remote': '遙控器',

    # 機關 / 工具
    'lock': '鎖', 'switch': '開關', 'button': '按鈕', 'lever': '搖桿',
    'lid': '蓋子', 'cover': '蓋子', 'handle': '把手',
    'key': '鑰匙', 'keys': '鑰匙', 'small key': '小鑰匙', 'large key': '大鑰匙',
    'jail key': '牢房鑰匙', 'golden key': '金鑰匙', 'key hole': '鎖孔',
    'tool': '工具', 'tool kit': '工具箱', 'wrench': '扳手', 'hammer': '鎚子',
    'screwdriver': '螺絲起子', 'duct tape': '布膠帶', 'vinyl tape': '塑膠膠帶',

    # 收納
    'box': '箱子', 'crate': '木箱', 'barrel': '木桶', 'bag': '袋子',
    'package': '包裹', 'suitcase': '行李箱', 'briefcase': '公事包',

    # 文具
    'book': '書', 'books': '書本', 'magazine': '雜誌', 'newspaper': '報紙',
    'note': '紙條', 'letter': '信', 'envelope': '信封', 'stamp': '郵票',
    'pen': '筆', 'pencil': '鉛筆', 'paper': '紙', 'flyer': '傳單',
    'postcard': '明信片', 'certificate': '證書', 'application': '申請表',
    'scroll': '卷軸', 'map': '地圖',
    'newsstand': '報攤', 'blotter': '吸墨紙', 'drawing': '畫',

    # 通訊
    'CashCard': '提款卡', 'cashcard': '提款卡', 'card': '卡片',
    'phone bill': '電話帳單', 'bill': '帳單', 'coin': '硬幣',
    'money': '錢', 'cash': '現金', 'wallet': '錢包',
    'dollar': '美元', 'ticket': '彩券',

    # 動物 / 人
    'cat': '貓', 'dog': '狗', 'bird': '鳥', 'fish': '魚', 'Yak': '犛牛',
    'man': '男人', 'woman': '女人', 'kid': '小孩', 'boy': '男孩', 'girl': '女孩',
    'guard': '警衛', 'cop': '警察', 'officer': '警官',
    'bus driver': '巴士司機',

    # 服飾
    'hat': '帽子', 'cap': '帽子', 'shirt': '襯衫', 'coat': '外套',
    'shoe': '鞋子', 'shoes': '鞋子', 'sock': '襪子',
    'wig': '假髮', 'mask': '面具', 'glasses': '眼鏡', 'helmet': '頭盔',
    'wet suit': '潛水衣',

    # 樂器
    'guitar': '吉他', 'kazoo': '卡祖笛', 'flute': '長笛', 'horn': '號角',
    'whistle': '哨子', 'cat clock': '貓鐘',

    # 運動
    'golf club': '高爾夫球桿', 'golf clubs': '高爾夫球桿',

    # 武器 / 危險
    'weapon': '武器', 'sword': '劍', 'gun': '槍', 'bomb': '炸彈',

    # 室外 / 地點
    'outside': '外面', 'tree': '樹', 'tree branch': '樹枝', 'branch': '樹枝',
    'leaf': '葉子', 'root': '根', 'flower': '花', 'grass': '草',
    'rock': '石頭', 'stone': '石頭', 'sand': '沙', 'dust': '塵土',
    'pyramid': '金字塔', 'mountain': '山', 'cave': '洞穴', 'forest': '森林',
    'jungle': '叢林', 'path': '小徑', 'valley': '山谷',
    'desert': '沙漠', 'the desert': '沙漠', 'sand pile': '沙堆',
    'fire': '火', 'ice': '冰', 'snow': '雪', 'sun': '太陽', 'moon': '月亮',
    'sky': '天空', 'ground': '地面',
    'temple': '神廟', 'shrine': '神龕', 'altar': '祭壇', 'statue': '雕像',
    'huge statue': '巨大雕像', 'sphinx': '人面獅身',
    'sarcophagus': '石棺', 'pedestal': '基座', 'base': '基座', 'face': '臉',
    'hole': '洞', 'tunnel': '隧道', 'cave exit': '洞穴出口', 'fire pit': '火坑',
    'hut': '小屋', 'fence': '圍籬', 'gate': '大門', 'flagpole': '旗桿',
    'Mt. Rainier': '雷尼爾山', 'Cairo': '開羅', 'Stonehenge': '巨石陣',
    'mailbox': '信箱', 'sign': '招牌',

    # 交通工具
    'bus': '巴士', 'plane': '飛機', 'biplane': '雙翼機',
    'shuttle': '太空梭', 'rocket': '火箭', 'tram': '電車',
    'airport': '機場',

    # 機艙 / 太空
    'seat': '座位', 'cushion': '坐墊', 'toilet': '馬桶', 'call button': '呼叫鈕',
    'oxygen tank': '氧氣筒', 'bin': '置物箱', 'viewscreen': '螢幕',
    'monitor': '螢幕', 'screen': '螢幕', 'panel': '面板',
    'red button': '紅色按鈕', 'blue button': '藍色按鈕',
    'dispenser': '販賣機', 'machine': '機器',
    'sensor': '感應器', 'force field': '力場',

    # 神祕 / 道具
    'ankh': '安卡', 'ankh door': '安卡之門', 'crystal': '水晶', 'crystalabra': '水晶燭台',
    'token': '代幣', 'huge face': '巨臉', 'monolith': '巨石碑', 'slot': '插口',
    'Yeti skull': '雪人頭骨', 'lighter': '打火機', 'lit lighter': '點燃的打火機',
    'fuse': '保險絲', 'burnt fuse': '燒壞保險絲', 'metal plate': '金屬板',
    'broom alien': '掃帚外星人', 'ladder': '梯子',
    'Mars door': '火星之門', 'hostel door': '旅館門',
    'Shuttle Bug': '太空梭蟲', 'glass tube': '玻璃管', 'gauge': '儀表',

    # OC# 互動回應
    'Hello.': '你好。', 'Not yet.': '還不行。', "I'll pass.": '不用了。',
    'Down we go!': '下去囉！', 'Up we go!!!': '上去囉！！！',
    'Forget it!': '算了！', 'No way!': '不行！', 'No thanks.': '不用了，謝謝。',
    'Yes': '是', 'No': '否', 'OK': '好',
    'Ouch!': '哎喲！', 'YOWL!!!': '喵嗚！！！', 'YOW!!!': '哎喲！！！',
    'Got it!': '拿到了！', 'Not here!': '這裡沒有！',
    "I can't.": '我辦不到。',
    "It's too dark.": '太暗了。', "It's too heavy.": '太重了。',
    "It's locked.": '鎖住了。', "It's empty.": '是空的。',
    "It won't budge.": '動不了。',
    'Pick up': '拿起', 'Occupied': '有人', 'Vacant': '空位',
    'eye': '眼睛', 'mouth': '嘴巴', 'leg': '腿',
    'diploma': '畢業證書',
}

PAT = re.compile(r'^(\[\d+:O[NC]#\d+\])([^\n]*)$')

def translate(in_path, out_path):
    with open(in_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    n = 0
    for i, line in enumerate(lines):
        m = PAT.match(line.rstrip('\n'))
        if not m: continue
        prefix, content = m.group(1), m.group(2)
        body, _, padding = content.partition('@')
        padding = '@' + padding if padding else ''
        if body in DICT:
            lines[i] = prefix + DICT[body] + padding + '\n'
            n += 1

    with open(out_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print(f'已翻譯 {n} 個物件名/回應')

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('用法: translate-objects.py <input.txt> [output.txt]')
        sys.exit(1)
    in_path = sys.argv[1]
    out_path = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]
    translate(in_path, out_path)
