import os
path = r"G:\\datasets\\Garbage_Classification_Annotation\\trash\\"

# glass1.jpg
for num in range(1, 138):
    if os.path.isfile(path + f"trash{num}.txt"):
        pass
    else:
        print("该文件不存在", path + f"trash{num}.txt")