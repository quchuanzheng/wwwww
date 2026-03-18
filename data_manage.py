"""
数据管理模块 - 负责所有数据持久化和基础数据操作
包含用户数据、活动数据的增删改查，以及JSON文件读写
"""

import json
import os
import re
from datetime import datetime, timedelta


DATA_FILE = "club_data.json"


def init_data_file():
    """
    初始化数据文件，若不存在则创建默认结构
    
    Returns:
        bool: 初始化是否成功
    """
    default_data = {
        "users": [],
        "activities": []
    }
    
    if not os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(default_data, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            print(f"初始化数据文件失败: {e}")
            return False
    return True


def load_all_data():
    """
    加载所有数据
    
    Returns:
        tuple: (是否成功, 数据字典/错误信息)
    """
    if not os.path.exists(DATA_FILE):
        init_data_file()
        return True, {"users": [], "activities": []}
    
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return True, data
    except json.JSONDecodeError:
        return False, "数据文件格式错误"
    except Exception as e:
        return False, f"读取数据失败: {e}"


def save_all_data(data):
    """
    保存所有数据
    
    Args:
        data: 要保存的数据字典
    
    Returns:
        bool: 保存是否成功
    """
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        return True
    except Exception as e:
        print(f"保存数据失败: {e}")
        return False


def get_all_users():
    """
    获取所有用户数据
    
    Returns:
        tuple: (是否成功, 用户列表/错误信息)
    """
    success, data = load_all_data()
    if not success:
        return False, data
    return True, data.get("users", [])


def get_all_activities():
    """
    获取所有活动数据
    
    Returns:
        tuple: (是否成功, 活动列表/错误信息)
    """
    success, data = load_all_data()
    if not success:
        return False, data
    return True, data.get("activities", [])


def add_user(user_info):
    """
    添加新用户
    
    Args:
        user_info: 用户信息字典
    
    Returns:
        tuple: (是否成功, 提示信息)
    """
    success, data = load_all_data()
    if not success:
        return False, data
    
    # 检查用户名是否已存在
    for user in data["users"]:
        if user.get("username") == user_info.get("username"):
            return False, "用户名已存在"
    
    data["users"].append(user_info)
    
    if save_all_data(data):
        return True, "注册成功"
    return False, "保存用户数据失败"


def find_user(username):
    """
    根据用户名查找用户
    
    Args:
        username: 用户名
    
    Returns:
        tuple: (是否成功, 用户信息/错误信息)
    """
    success, users = get_all_users()
    if not success:
        return False, users
    
    for user in users:
        if user.get("username") == username:
            return True, user
    
    return False, "用户不存在"


def check_deadline_format(deadline):
    """
    校验截止时间格式是否为 YYYY-MM-DD HH:MM
    
    Args:
        deadline: 截止时间字符串
    
    Returns:
        bool: 格式是否正确
    """
    if not deadline or not isinstance(deadline, str):
        return False
    
    pattern = r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$"
    if not re.match(pattern, deadline):
        return False
    
    try:
        datetime.strptime(deadline, "%Y-%m-%d %H:%M")
        return True
    except ValueError:
        return False


def update_activity_status(activity_list):
    """
    遍历活动列表，根据截止时间和报名人数上限自动更新状态
    
    状态枚举：
    - 未截止/未满：截止时间未到且报名人数未满
    - 未截止/已满：截止时间未到但报名人数已满
    - 已截止：截止时间已到
    
    Args:
        activity_list: 活动列表
    
    Returns:
        list: 更新状态后的活动列表
    """
    current_time = datetime.now()
    
    for activity in activity_list:
        # 确保活动有deadline字段
        if "deadline" not in activity or not activity["deadline"]:
            # 默认设置为举办时间+1天
            event_time_str = activity.get("event_time", "")
            try:
                event_time = datetime.strptime(event_time_str, "%Y-%m-%d %H:%M")
                deadline = event_time + timedelta(days=1)
                activity["deadline"] = deadline.strftime("%Y-%m-%d %H:%M")
            except (ValueError, TypeError):
                # 如果举办时间格式错误，设置为当前时间+7天
                deadline = current_time + timedelta(days=7)
                activity["deadline"] = deadline.strftime("%Y-%m-%d %H:%M")
        
        # 解析截止时间
        try:
            deadline = datetime.strptime(activity["deadline"], "%Y-%m-%d %H:%M")
        except (ValueError, TypeError):
            # 格式错误，设置为已截止
            activity["status"] = "已截止"
            continue
        
        # 判断截止时间
        if current_time > deadline:
            activity["status"] = "已截止"
        else:
            # 截止时间未到，判断报名人数
            current_count = activity.get("current_count", 0)
            max_count = activity.get("max_count", 0)
            
            if max_count > 0 and current_count >= max_count:
                activity["status"] = "未截止/已满"
            else:
                activity["status"] = "未截止/未满"
    
    return activity_list


def add_activity(activity_info):
    """
    添加新活动，包含deadline字段处理
    
    Args:
        activity_info: 活动信息字典，需包含deadline字段
    
    Returns:
        tuple: (是否成功, 提示信息)
    """
    success, data = load_all_data()
    if not success:
        return False, data
    
    # 生成活动ID
    activities = data.get("activities", [])
    if activities:
        max_id = max([a.get("id", 0) for a in activities])
        activity_info["id"] = max_id + 1
    else:
        activity_info["id"] = 1
    
    # 确保有deadline字段
    if "deadline" not in activity_info or not activity_info["deadline"]:
        # 默认设置为举办时间+1天
        event_time_str = activity_info.get("event_time", "")
        try:
            event_time = datetime.strptime(event_time_str, "%Y-%m-%d %H:%M")
            deadline = event_time + timedelta(days=1)
            activity_info["deadline"] = deadline.strftime("%Y-%m-%d %H:%M")
        except (ValueError, TypeError):
            deadline = datetime.now() + timedelta(days=7)
            activity_info["deadline"] = deadline.strftime("%Y-%m-%d %H:%M")
    
    # 初始化状态
    activity_info["status"] = "未截止/未满"
    activity_info["current_count"] = 0
    activity_info["applicants"] = []
    
    data["activities"].append(activity_info)
    
    if save_all_data(data):
        return True, "活动添加成功"
    return False, "保存活动数据失败"


def edit_activity(activity_id, updated_info):
    """
    编辑活动信息，支持修改deadline字段
    
    Args:
        activity_id: 活动ID
        updated_info: 更新的信息字典
    
    Returns:
        tuple: (是否成功, 提示信息)
    """
    success, data = load_all_data()
    if not success:
        return False, data
    
    for i, activity in enumerate(data["activities"]):
        if activity.get("id") == activity_id:
            # 更新字段
            for key, value in updated_info.items():
                if key in ["name", "description", "event_time", "location", "max_count", "deadline"]:
                    data["activities"][i][key] = value
            
            if save_all_data(data):
                return True, "活动更新成功"
            return False, "保存活动数据失败"
    
    return False, "活动不存在"


def delete_activity(activity_id):
    """
    删除活动
    
    Args:
        activity_id: 活动ID
    
    Returns:
        tuple: (是否成功, 提示信息)
    """
    success, data = load_all_data()
    if not success:
        return False, data
    
    for i, activity in enumerate(data["activities"]):
        if activity.get("id") == activity_id:
            data["activities"].pop(i)
            
            if save_all_data(data):
                return True, "活动删除成功"
            return False, "保存活动数据失败"
    
    return False, "活动不存在"


def find_activity(activity_id):
    """
    根据ID查找活动
    
    Args:
        activity_id: 活动ID
    
    Returns:
        tuple: (是否成功, 活动信息/错误信息)
    """
    success, activities = get_all_activities()
    if not success:
        return False, activities
    
    for activity in activities:
        if activity.get("id") == activity_id:
            return True, activity
    
    return False, "活动不存在"


def update_activity_applicants(activity_id, applicants, current_count):
    """
    更新活动报名人员列表
    
    Args:
        activity_id: 活动ID
        applicants: 报名人员列表
        current_count: 当前报名人数
    
    Returns:
        tuple: (是否成功, 提示信息)
    """
    success, data = load_all_data()
    if not success:
        return False, data
    
    for i, activity in enumerate(data["activities"]):
        if activity.get("id") == activity_id:
            data["activities"][i]["applicants"] = applicants
            data["activities"][i]["current_count"] = current_count
            
            if save_all_data(data):
                return True, "更新成功"
            return False, "保存数据失败"
    
    return False, "活动不存在"


def migrate_old_data():
    """
    迁移旧数据，为没有deadline和status字段的活动添加默认值
    
    Returns:
        tuple: (是否成功, 提示信息)
    """
    success, data = load_all_data()
    if not success:
        return False, data
    
    activities = data.get("activities", [])
    updated_count = 0
    
    for activity in activities:
        need_update = False
        
        # 检查并添加deadline字段
        if "deadline" not in activity or not activity["deadline"]:
            event_time_str = activity.get("event_time", "")
            try:
                event_time = datetime.strptime(event_time_str, "%Y-%m-%d %H:%M")
                deadline = event_time + timedelta(days=1)
                activity["deadline"] = deadline.strftime("%Y-%m-%d %H:%M")
            except (ValueError, TypeError):
                deadline = datetime.now() + timedelta(days=7)
                activity["deadline"] = deadline.strftime("%Y-%m-%d %H:%M")
            need_update = True
        
        # 检查并添加status字段
        if "status" not in activity or not activity["status"]:
            need_update = True
        
        if need_update:
            updated_count += 1
    
    # 更新所有活动状态
    activities = update_activity_status(activities)
    data["activities"] = activities
    
    if save_all_data(data):
        if updated_count > 0:
            return True, f"成功迁移 {updated_count} 条旧数据"
        return True, "无需迁移数据"
    return False, "保存数据失败"
