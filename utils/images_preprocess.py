import os
from PIL import Image

# 设置源文件夹和目标文件夹
source_folder = r'./mydatasets/animedataset'
target_folder = r'./mydatasets/animedataset_preprocessed'

# 创建目标文件夹（如果不存在）
os.makedirs(target_folder, exist_ok=True)

# 计数器
count = 0

# 遍历源文件夹中的所有图片文件
for filename in os.listdir(source_folder):
    if filename.endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
        # 打开图片
        img_path = os.path.join(source_folder, filename)
        with Image.open(img_path) as img:
            # 更改图片大小
            img = img.resize((640, 640))
            # 新文件名
            new_filename = f"{count}.png"
            new_img_path = os.path.join(target_folder, new_filename)
            # 保存新的图片
            img.save(new_img_path)
            count += 1

print(f"处理完成，已保存 {count} 张图片到 {target_folder}")
