import json
import os
from datetime import datetime, timedelta

DATA_FILE = "data.json"

def init_data():
    if not os.path.exists(DATA_FILE):
        data = {
            "users": [],
            "activities": []
        }
        save_data(data)
    data = load_data()
    updated = False
    for activity in data.get("activities", []):
        if "deadline" not in activity:
            event_time = activity.get("event_time", "")
            if event_time:
                try:
                    dt = datetime.strptime(event_time, "%Y-%m-%d %H:%M")
                    activity["deadline"] = (dt + timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
                except:
                    activity["deadline"] = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d %H:%M")
            else:
                activity["deadline"] = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d %H:%M")
            updated = True
        if "status" not in activity:
            activity["status"] = "未截止/未满"
            updated = True
    if updated:
        save_data(data)
    return data

def load_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"加载数据失败: {e}")
        return {"users": [], "activities": []}

def save_data(data):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        return True, "保存成功"
    except Exception as e:
        return False, f"保存失败: {e}"

def check_deadline_format(deadline):
    """
    校验截止时间格式是否为 YYYY-MM-DD HH:MM
    :param deadline: 截止时间字符串
    :return: 布尔值，True表示格式正确
    """
    if not deadline or not isinstance(deadline, str):
        return False
    try:
        datetime.strptime(deadline, "%Y-%m-%d %H:%M")
        return True
    except ValueError:
        return False

def update_activity_status(activity_list):
    """
    遍历活动列表，根据截止时间和报名人数上限自动更新status
    :param activity_list: 活动列表
    :return: 更新后的活动列表
    """
    now = datetime.now()
    for activity in activity_list:
        deadline_str = activity.get("deadline", "")
        max_participants = activity.get("max_participants", 0)
        current_count = len(activity.get("participants", []))
        is_deadline_passed = False
        is_full = current_count >= max_participants if max_participants > 0 else False
        if deadline_str:
            try:
                deadline_dt = datetime.strptime(deadline_str, "%Y-%m-%d %H:%M")
                if now > deadline_dt:
                    is_deadline_passed = True
            except:
                pass
        if is_deadline_passed:
            activity["status"] = "已截止"
        elif is_full:
            activity["status"] = "未截止/已满"
        else:
            activity["status"] = "未截止/未满"
    return activity_list

def get_all_users():
    data = load_data()
    return data.get("users", [])

def get_user_by_username(username):
    users = get_all_users()
    for user in users:
        if user.get("username") == username:
            return user
    return None

def add_user(user_info):
    data = load_data()
    if get_user_by_username(user_info.get("username")):
        return False, "用户名已存在"
    data["users"].append(user_info)
    return save_data(data)

def get_all_activities():
    data = load_data()
    activities = data.get("activities", [])
    return update_activity_status(activities)

def get_activity_by_id(activity_id):
    activities = get_all_activities()
    for activity in activities:
        if activity.get("id") == activity_id:
            return activity
    return None

def add_activity(activity_info):
    """
    添加新活动，新增deadline字段入参
    :param activity_info: 活动信息字典，包含deadline字段
    :return: (是否成功, 提示信息)
    """
    data = load_data()
    if "deadline" not in activity_info:
        event_time = activity_info.get("event_time", "")
        if event_time:
            try:
                dt = datetime.strptime(event_time, "%Y-%m-%d %H:%M")
                activity_info["deadline"] = (dt + timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
            except:
                activity_info["deadline"] = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d %H:%M")
        else:
            activity_info["deadline"] = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d %H:%M")
    if "status" not in activity_info:
        activity_info["status"] = "未截止/未满"
    if "participants" not in activity_info:
        activity_info["participants"] = []
    data["activities"].append(activity_info)
    data["activities"] = update_activity_status(data["activities"])
    return save_data(data)

def edit_activity(activity_id, update_info):
    """
    编辑活动，支持deadline字段更新
    :param activity_id: 活动ID
    :param update_info: 更新信息字典
    :return: (是否成功, 提示信息)
    """
    data = load_data()
    found = False
    for i, activity in enumerate(data["activities"]):
        if activity.get("id") == activity_id:
            for key, value in update_info.items():
                data["activities"][i][key] = value
            found = True
            break
    if not found:
        return False, "活动不存在"
    data["activities"] = update_activity_status(data["activities"])
    return save_data(data)

def delete_activity(activity_id):
    data = load_data()
    original_len = len(data["activities"])
    data["activities"] = [a for a in data["activities"] if a.get("id") != activity_id]
    if len(data["activities"]) == original_len:
        return False, "活动不存在"
    return save_data(data)

def apply_activity(activity_id, username):
    data = load_data()
    for i, activity in enumerate(data["activities"]):
        if activity.get("id") == activity_id:
            if username not in activity.get("participants", []):
                data["activities"][i]["participants"].append(username)
                data["activities"] = update_activity_status(data["activities"])
                return save_data(data)
            else:
                return False, "已报名该活动"
    return False, "活动不存在"

def cancel_apply(activity_id, username):
    data = load_data()
    for i, activity in enumerate(data["activities"]):
        if activity.get("id") == activity_id:
            participants = activity.get("participants", [])
            if username in participants:
                participants.remove(username)
                data["activities"][i]["participants"] = participants
                data["activities"] = update_activity_status(data["activities"])
                return save_data(data)
            else:
                return False, "未报名该活动"
    return False, "活动不存在"

def get_activities_by_organizer(organizer):
    activities = get_all_activities()
    return [a for a in activities if a.get("organizer") == organizer]

def get_activities_for_student():
    return get_all_activities()
