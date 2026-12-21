import random

# 可选食材
sauces = ['花生酱', '草莓酱', '巧克力酱', '奶油', '蜂蜜']
fillings = ['煎蛋', '火腿', '奶酪', '番茄', '生菜', '培根']
tips = ['今天是元气满满的一天！', '吃完继续加油哦！', '来块吐司补充能量吧！', '幸福就是一口好吐司！']

def make_toast():
    sauce = random.choice(sauces)
    filling1 = random.choice(fillings)
    filling2 = random.choice([f for f in fillings if f != filling1])
    tip = random.choice(tips)

    print("🍞 吐司制作完成！")
    print(f"✨ 酱料：{sauce}")
    print(f"🥓 夹心：{filling1} + {filling2}")
    print(f"📢 小贴士：{tip}")

make_toast()