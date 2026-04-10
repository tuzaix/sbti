"""
SBTI 人格测试算法模块
包含维度计算和人格匹配算法
"""

from typing import List, Dict, Any
from pydantic import BaseModel

class Answer(BaseModel):
    question_id: int
    choice: str  # 'A' 或 'B'

def calculate_dimensions(answers: List[Answer], questions_data: List[Dict[str, Any]]) -> Dict[str, int]:
    """
    根据用户答案计算15个维度的分数
    
    算法步骤：
    1. 初始化所有维度分数为0
    2. 根据用户选择的答案累加对应维度的分数
    3. 计算每个维度的理论最高分
    4. 将实际分数归一化到0-100分
    5. 确保所有分数在有效范围内
    """
    # 初始化15个维度的分数
    dimensions = {
        "自我认同": 0, "精神稳定度": 0, "真实表达度": 0, "内耗程度": 0, "恋爱倾向": 0,
        "讨好倾向": 0, "愤世程度": 0, "摆烂意愿": 0, "焦虑水平": 0, "拖延指数": 0,
        "执行力": 0, "内卷意愿": 0, "社交恐惧": 0, "脸皮厚度": 0, "社交存在感": 0
    }
    
    # 计算实际得分
    for answer in answers:
        question = next((q for q in questions_data if q["id"] == answer.question_id), None)
        if question:
            if answer.choice == 'A':
                for dim, score in question["scoreA"].items():
                    dimensions[dim] += score
            elif answer.choice == 'B':
                for dim, score in question["scoreB"].items():
                    dimensions[dim] += score
    
    # 计算理论最高分
    max_scores = {dim: 0 for dim in dimensions.keys()}
    for question in questions_data:
        # 累加选项A的最高分
        for dim, score in question["scoreA"].items():
            max_scores[dim] += score
        # 累加选项B的最高分
        for dim, score in question["scoreB"].items():
            max_scores[dim] += score
    
    # 归一化到0-100分
    for dim in dimensions:
        if max_scores[dim] > 0:
            dimensions[dim] = round((dimensions[dim] / max_scores[dim]) * 100)
        # 确保分数在有效范围内
        dimensions[dim] = max(0, min(100, dimensions[dim]))
    
    return dimensions

def match_personality(dimensions: Dict[str, int], answers: List[Answer], personalities_data: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """
    根据维度分数匹配人格类型
    
    算法步骤：
    1. 检查是否触发隐藏人格DRUNK
    2. 计算用户与每个人格模板的曼哈顿距离
    3. 选择距离最小的人格作为最佳匹配
    4. 计算匹配度百分比
    
    隐藏人格触发条件：
    - 第27题选择A（喜欢喝酒）
    - 精神稳定度 ≤ 50分
    - 摆烂意愿 ≥ 60分
    """
    # 检查是否触发隐藏人格DRUNK
    answer_27 = next((a for a in answers if a.question_id == 27), None)
    if answer_27 and answer_27.choice == 'A':
        if dimensions.get("精神稳定度", 0) <= 50 and dimensions.get("摆烂意愿", 0) >= 60:
            return {
                "code": "DRUNK",
                "name": "酒鬼",
                "description": "彩蛋人格，酒精是你的灵魂伴侣，一喝解千愁，不管开心还是难过，都想喝两杯，主打一个'无酒不欢'。",
                "match_percentage": 88
            }
    
    # 计算与每个人格的曼哈顿距离
    min_distance = float('inf')
    best_match = None
    
    for code, personality in personalities_data.items():
        if code == "DRUNK":  # 跳过隐藏人格
            continue
            
        # 计算曼哈顿距离
        distance = 0
        for dim in dimensions:
            distance += abs(dimensions[dim] - personality["dimensions"][dim])
        
        # 选择距离最小的人格
        if distance < min_distance:
            min_distance = distance
            best_match = personality
    
    # 计算匹配度（确保在70%-99%之间）
    match_percentage = round((1 - min_distance / 30) * 100)
    match_percentage = max(70, min(99, match_percentage))
    
    return {
        "code": best_match["code"],
        "name": best_match["name"],
        "description": best_match["description"],
        "match_percentage": match_percentage
    }

def validate_answers(answers: List[Answer], total_questions: int = 31) -> None:
    """验证答案格式和完整性"""
    if len(answers) != total_questions:
        raise ValueError(f"必须回答所有{total_questions}道题目")
    
    for answer in answers:
        if answer.choice not in ['A', 'B']:
            raise ValueError("答案必须是A或B")
        
        if not isinstance(answer.question_id, int) or answer.question_id < 1 or answer.question_id > total_questions:
            raise ValueError(f"题目ID必须在1-{total_questions}之间")