import os
import cairosvg

def convert_svg_to_png():
    # 确保icons目录存在
    if not os.path.exists('icons'):
        os.makedirs('icons')
    
    # 获取所有SVG文件
    svg_files = [f for f in os.listdir('icons') if f.endswith('.svg')]
    
    # 转换每个SVG文件
    for svg_file in svg_files:
        png_file = svg_file.replace('.svg', '.png')
        svg_path = os.path.join('icons', svg_file)
        png_path = os.path.join('icons', png_file)
        
        # 转换SVG到PNG
        cairosvg.svg2png(url=svg_path, write_to=png_path, output_width=24, output_height=24)
        
        # 删除SVG文件
        os.remove(svg_path)
        print(f'Converted {svg_file} to {png_file}')

if __name__ == '__main__':
    convert_svg_to_png() 