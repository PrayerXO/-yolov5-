from PIL import Image, ImageDraw
import os

def create_icons():
    if not os.path.exists('icons'):
        os.makedirs('icons')
    
    # 图标大小
    size = (24, 24)
    mint_green = (46, 125, 50)  # #2E7D32
    white = (255, 255, 255)
    
    # 基础功能图标
    icons = {
        'upload': {
            'draw': lambda d: [
                d.polygon([(12, 4), (20, 12), (16, 12), (16, 18), (8, 18), (8, 12), (4, 12)], fill=mint_green),
                d.rectangle([4, 20, 20, 21], fill=mint_green)
            ]
        },
        'play': {
            'draw': lambda d: [
                d.polygon([(8, 5), (8, 19), (19, 12)], fill=mint_green)
            ]
        },
        'stop': {
            'draw': lambda d: [
                d.rectangle([6, 6, 18, 18], fill=mint_green)
            ]
        },
        'save': {
            'draw': lambda d: [
                d.rectangle([3, 3, 21, 21], fill=mint_green),
                d.rectangle([7, 3, 15, 9], fill=white),
                d.rectangle([6, 14, 18, 20], fill=white)
            ]
        },
        'camera': {
            'draw': lambda d: [
                d.rectangle([3, 6, 17, 18], fill=mint_green),
                d.polygon([(17, 10), (17, 7), (21, 6), (21, 18), (17, 17), (17, 14)], fill=mint_green)
            ]
        },
        'preview': {
            'draw': lambda d: [
                d.ellipse([2, 5, 22, 19], outline=mint_green, width=2),
                d.ellipse([7, 8, 17, 16], outline=mint_green, width=2),
                d.ellipse([10, 11, 14, 13], fill=mint_green)
            ]
        },
        # 新增垃圾分类图标
        'recycle': {
            'draw': lambda d: [
                d.arc([4, 4, 20, 20], 0, 360, fill=mint_green),
                d.polygon([(12, 4), (16, 12), (8, 12)], fill=mint_green),
                d.polygon([(20, 12), (12, 20), (12, 12)], fill=mint_green),
                d.polygon([(4, 12), (12, 4), (12, 12)], fill=mint_green)
            ]
        },
        'food': {
            'draw': lambda d: [
                d.ellipse([6, 4, 18, 16], fill=mint_green),
                d.rectangle([8, 16, 16, 20], fill=mint_green)
            ]
        },
        'plastic': {
            'draw': lambda d: [
                d.polygon([(4, 20), (20, 20), (17, 8), (7, 8)], fill=mint_green),
                d.ellipse([8, 4, 16, 8], fill=mint_green)
            ]
        },
        'furniture': {
            'draw': lambda d: [
                d.rectangle([4, 12, 20, 20], fill=mint_green),
                d.rectangle([6, 6, 18, 12], fill=mint_green)
            ]
        },
        'hazardous': {
            'draw': lambda d: [
                d.polygon([(12, 4), (20, 20), (4, 20)], fill=mint_green),
                d.rectangle([11, 8, 13, 16], fill=white),
                d.ellipse([11, 16, 13, 18], fill=white)
            ]
        },
        'trash': {
            'draw': lambda d: [
                d.rectangle([6, 8, 18, 20], fill=mint_green),
                d.rectangle([8, 4, 16, 8], fill=mint_green),
                d.line([(8, 8), (16, 8)], fill=mint_green, width=2)
            ]
        }
    }
    
    # 创建所有图标
    for name, icon in icons.items():
        img = Image.new('RGBA', size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        icon['draw'](draw)
        img.save(f'icons/{name}.png')
    
    print("所有图标已创建完成！")

if __name__ == '__main__':
    create_icons() 