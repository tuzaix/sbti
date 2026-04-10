"""
SBTI 人格测试图片生成模块
用于生成结果分享图片
"""

from PIL import Image, ImageDraw, ImageFont
import io
import base64
from typing import Dict, Any, Optional
import os
from datetime import datetime

class ShareImageGenerator:
    """分享图片生成器"""
    
    def __init__(self):
        # 图片尺寸设置
        self.width = 800
        self.height = 1200
        self.bg_color = (255, 255, 255)  # 白色背景
        self.primary_color = (231, 76, 60)  # 红色主题
        self.text_color = (51, 51, 51)  # 深灰色文字
        self.secondary_text_color = (102, 102, 102)  # 浅灰色文字
        
        # 字体设置（使用系统默认字体）
        try:
            # Linux 系统字体
            self.title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
            self.subtitle_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 32)
            self.body_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
            self.small_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
        except:
            # 如果找不到字体，使用默认字体
            self.title_font = ImageFont.load_default()
            self.subtitle_font = ImageFont.load_default()
            self.body_font = ImageFont.load_default()
            self.small_font = ImageFont.load_default()
    
    def generate_share_image(self, result_data: Dict[str, Any]) -> str:
        """
        生成分享图片
        
        Args:
            result_data: 包含人格测试结果的数据
            
        Returns:
            base64编码的图片字符串
        """
        # 创建画布
        img = Image.new('RGB', (self.width, self.height), self.bg_color)
        draw = ImageDraw.Draw(img)
        
        # 绘制顶部标题区域
        self._draw_header(draw, result_data)
        
        # 绘制人格信息区域
        self._draw_personality_info(draw, result_data)
        
        # 绘制维度图表区域
        self._draw_dimensions_chart(draw, result_data)
        
        # 绘制底部信息
        self._draw_footer(draw)
        
        # 转换为base64字符串
        return self._image_to_base64(img)
    
    def _draw_header(self, draw: ImageDraw.Draw, result_data: Dict[str, Any]):
        """绘制头部标题"""
        # 绘制标题背景
        draw.rectangle([0, 0, self.width, 120], fill=self.primary_color)
        
        # 绘制标题
        title = "SBTI 人格测试"
        title_bbox = draw.textbbox((0, 0), title, font=self.title_font)
        title_width = title_bbox[2] - title_bbox[0]
        title_x = (self.width - title_width) // 2
        draw.text((title_x, 35), title, fill=(255, 255, 255), font=self.title_font)
        
        # 绘制副标题
        subtitle = "MBTI已经过时，SBTI来了"
        subtitle_bbox = draw.textbbox((0, 0), subtitle, font=self.subtitle_font)
        subtitle_width = subtitle_bbox[2] - subtitle_bbox[0]
        subtitle_x = (self.width - subtitle_width) // 2
        draw.text((subtitle_x, 80), subtitle, fill=(255, 255, 255), font=self.subtitle_font)
    
    def _draw_personality_info(self, draw: ImageDraw.Draw, result_data: Dict[str, Any]):
        """绘制人格信息"""
        y_start = 160
        
        # 人格代码和名称
        code = result_data.get("code", "")
        name = result_data.get("name", "")
        match_percentage = result_data.get("match_percentage", 0)
        description = result_data.get("description", "")
        
        # 绘制人格代码
        code_bbox = draw.textbbox((0, 0), code, font=self.title_font)
        code_width = code_bbox[2] - code_bbox[0]
        code_x = (self.width - code_width) // 2
        draw.text((code_x, y_start), code, fill=self.primary_color, font=self.title_font)
        
        # 绘制人格名称
        name_text = f"{code} {name}"
        name_bbox = draw.textbbox((0, 0), name_text, font=self.subtitle_font)
        name_width = name_bbox[2] - name_bbox[0]
        name_x = (self.width - name_width) // 2
        draw.text((name_x, y_start + 70), name_text, fill=self.text_color, font=self.subtitle_font)
        
        # 绘制匹配度
        match_text = f"匹配度: {match_percentage}%"
        match_bbox = draw.textbbox((0, 0), match_text, font=self.subtitle_font)
        match_width = match_bbox[2] - match_bbox[0]
        match_x = (self.width - match_width) // 2
        draw.text((match_x, y_start + 120), match_text, fill=self.primary_color, font=self.subtitle_font)
        
        # 绘制描述
        self._draw_multiline_text(draw, description, y_start + 180, self.body_font, max_width=self.width - 100)
    
    def _draw_dimensions_chart(self, draw: ImageDraw.Draw, result_data: Dict[str, Any]):
        """绘制维度图表"""
        dimensions = result_data.get("dimensions", {})
        y_start = 500
        
        # 标题
        chart_title = "人格维度分析"
        title_bbox = draw.textbbox((0, 0), chart_title, font=self.subtitle_font)
        title_width = title_bbox[2] - title_bbox[0]
        title_x = (self.width - title_width) // 2
        draw.text((title_x, y_start), chart_title, fill=self.text_color, font=self.subtitle_font)
        
        # 绘制每个维度
        y_offset = y_start + 60
        bar_height = 25
        bar_spacing = 35
        
        for dimension, score in list(dimensions.items())[:10]:  # 只显示前10个维度
            # 维度名称
            draw.text((50, y_offset), dimension, fill=self.text_color, font=self.body_font)
            
            # 进度条背景
            bar_width = 400
            bar_x = 300
            draw.rectangle([bar_x, y_offset, bar_x + bar_width, y_offset + bar_height], 
                          fill=(240, 240, 240), outline=(200, 200, 200))
            
            # 进度条填充
            fill_width = int(bar_width * (score / 100))
            if fill_width > 0:
                draw.rectangle([bar_x, y_offset, bar_x + fill_width, y_offset + bar_height], 
                              fill=self.primary_color)
            
            # 分数
            score_text = f"{score}"
            draw.text((bar_x + bar_width + 20, y_offset), score_text, 
                     fill=self.text_color, font=self.body_font)
            
            y_offset += bar_spacing
    
    def _draw_footer(self, draw: ImageDraw.Draw):
        """绘制底部信息"""
        footer_text = "非专业心理测试，纯属娱乐，请勿当真"
        footer_bbox = draw.textbbox((0, 0), footer_text, font=self.small_font)
        footer_width = footer_bbox[2] - footer_bbox[0]
        footer_x = (self.width - footer_width) // 2
        draw.text((footer_x, self.height - 50), footer_text, 
                 fill=self.secondary_text_color, font=self.small_font)
        
        # 时间戳
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        draw.text((50, self.height - 50), timestamp, 
                 fill=self.secondary_text_color, font=self.small_font)
    
    def _draw_multiline_text(self, draw: ImageDraw.Draw, text: str, y_start: int, font, max_width: int):
        """绘制多行文本"""
        lines = self._wrap_text(text, font, max_width)
        y_offset = y_start
        
        for line in lines:
            draw.text((50, y_offset), line, fill=self.secondary_text_color, font=font)
            y_offset += 30
    
    def _wrap_text(self, text: str, font, max_width: int) -> list:
        """文本换行处理"""
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            bbox = font.getbbox(test_line)
            line_width = bbox[2] - bbox[0]
            
            if line_width <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                    current_line = [word]
                else:
                    lines.append(word)
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines
    
    def _image_to_base64(self, img: Image.Image) -> str:
        """将图片转换为base64字符串"""
        buffer = io.BytesIO()
        img.save(buffer, format='PNG', quality=95, optimize=True)
        img_str = base64.b64encode(buffer.getvalue()).decode()
        return f"data:image/png;base64,{img_str}"

# 全局实例
generator = ShareImageGenerator()

def generate_share_image(result_data: Dict[str, Any]) -> str:
    """
    生成分享图片的便捷函数
    
    Args:
        result_data: 人格测试结果数据
        
    Returns:
        base64编码的图片字符串
    """
    return generator.generate_share_image(result_data)