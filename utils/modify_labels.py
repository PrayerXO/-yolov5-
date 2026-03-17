import os
import shutil


def update_and_copy_files(image_dir, label_dir, target_image_dir, target_label_dir, category_name, new_class_id, class_names):
    """
    根据类别名称匹配标签文件，替换类别编号并复制图片和标签到目标目录。

    :param image_dir: 原始图片文件夹路径
    :param label_dir: 标签文件夹路径
    :param target_image_dir: 目标图片文件夹路径
    :param target_label_dir: 目标标签文件夹路径
    :param category_name: 需要匹配的类别名称
    :param new_class_id: 新类别编号
    """
    if not os.path.exists(target_image_dir):
        os.makedirs(target_image_dir)
    if not os.path.exists(target_label_dir):
        os.makedirs(target_label_dir)


    try:

        category_id = class_names.index(category_name)  # 找到类别名称对应的 ID
    except ValueError:
        print(f"Error: 类别 '{category_name}' 不在类别列表中！")
        return
    # 遍历标签文件夹
    for label_file in os.listdir(label_dir):
        label_path = os.path.join(label_dir, label_file)

        # 只处理包含 category_name 的标签文件
        if category_name in label_file and label_file.endswith('.txt'):
            base_name = os.path.splitext(label_file)[0]

            with open(label_path, 'r') as file:
                lines = file.readlines()

            # 新标签内容列表
            new_lines = []
            metal_found = False  # 标记是否找到了 metal 类别
            for line in lines:
                parts = line.strip().split()  # 假设每行格式为: class_id x_center y_center width height
                if len(parts) >= 1:
                    class_id = int(parts[0])
                    # 检查类别是否为 new_class_id
                    if category_id == new_class_id:
                        metal_found = True
                        parts[0] = str(new_class_id)  # 更新类别编号为新编号
                    new_lines.append(' '.join(parts) + '\n')

            # 如果找到了 metal 类别，就处理这个标签文件
            if metal_found:
                # 保存更新后的标签文件到目标标签文件夹
                new_label_name = f"garbage_classification_6classes_{base_name}.txt"
                new_label_path = os.path.join(target_label_dir, new_label_name)
                with open(new_label_path, 'w') as file:
                    file.writelines(new_lines)

                # 复制图片文件
                image_ext = '.jpg'  # 假设图片格式是 .jpg，修改为其他格式时调整
                image_file = base_name + image_ext
                image_path = os.path.join(image_dir, image_file)
                if os.path.exists(image_path):
                    # 目标图片文件名
                    new_image_name = f"garbage_classification_6classes_{base_name}{image_ext}"
                    new_image_path = os.path.join(target_image_dir, new_image_name)
                    shutil.copy(image_path, new_image_path)
                    print(f"Copied: {new_image_name} and {new_label_name}")
                else:
                    print(f"Warning: Image {image_file} does not exist.")
            else:
                print(f"Warning: {label_file} does not contain '{category_name}' class.")

    print("更新和复制完成！")


# 使用示例
image_dir = 'G:/code/yolov5/yolov5-master/mydatasets/Garbage_classification_annotation/images/train'  # 原始图片文件夹路径
label_dir = 'G:/code/yolov5/yolov5-master/mydatasets/Garbage_classification_annotation/labels/train'  # 标签文件夹路径
target_image_dir = 'G:/code/yolov5/yolov5-master/mydatasets/Garbage_Classification_12classes_annotation/images/train'  # 目标图片文件夹路径
target_label_dir = 'G:/code/yolov5/yolov5-master/mydatasets/Garbage_Classification_12classes_annotation/labels/train'  # 目标标签文件夹路径

# 设置需要查找的类别名称和新的类别编号
category_name = "cardboard"  # 查找包含 "metal" 类别的标签文件
new_class_id = 3  # 将 "metal" 替换为编号 6
class_names = ["battery", "biological", "brown-glass", "cardboard", "clothes",
               "green-glass", "metal", "paper", "plastic", "shoes", "trash", "white-glass"]  # 类别名称列表


# 调用函数进行处理
update_and_copy_files(image_dir, label_dir, target_image_dir, target_label_dir, category_name, new_class_id, class_names)
