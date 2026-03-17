import os
import shutil


def copy_images_based_on_labels(image_dir, label_dir, target_image_dir):
    """
    根据标签文件复制图片到目标目录。

    :param image_dir: 原始图片文件夹路径
    :param label_dir: 标签文件夹路径
    :param target_image_dir: 目标文件夹路径，图片将被复制到这里
    """
    # 创建目标目录（如果不存在）
    if not os.path.exists(target_image_dir):
        os.makedirs(target_image_dir)

    # 遍历标签目录
    for label_file in os.listdir(label_dir):
        # 只处理 `.txt` 文件
        if label_file.endswith('.txt'):
            # 获取标签文件的基础名称（去除扩展名）
            base_name = os.path.splitext(label_file)[0]

            # 查找对应的图片文件（假设图片是 jpg 或 png 格式）
            # 这里可以根据实际图片格式来调整扩展名
            image_file = base_name + '.jpg'  # 你可以根据实际格式修改为 .png 或其他格式

            # 检查图像文件是否存在
            image_path = os.path.join(image_dir, image_file)
            if os.path.exists(image_path):
                # 复制图片到目标文件夹
                shutil.copy(image_path, os.path.join(target_image_dir, image_file))
                print(f"Copied: {image_file}")
            else:
                print(f"Warning: Image {image_file} does not exist.")

    print("复制完成！")


image_dir = 'G:/datasets/Garbage Classification 12classes/garbage_classification/cardboard'  # 原始图片目录
label_dir = 'G:/datasets/Garbage_Classification_12classes_Annotation/cardboard'  # 标签文件目录
target_image_dir = 'G:/code/yolov5/yolov5-master/mydatasets/Garbage_Classification_12classes_annotation/images/train'  # 目标图片目录

copy_images_based_on_labels(image_dir, label_dir, target_image_dir)
