import data_manage
from datetime import datetime

def set_activity_deadline(activity_id, new_deadline):
    """
    设置活动报名截止时间
    :param activity_id: 活动ID
    :param new_deadline: 新截止时间（YYYY-MM-DD HH:MM格式）
    :return: (是否成功, 提示信息)
    """
    activity = data_manage.get_activity_by_id(activity_id)
    if not activity:
        return False, "活动不存在"
    if not data_manage.check_deadline_format(new_deadline):
        return False, "截止时间格式错误，请使用 YYYY-MM-DD HH:MM 格式"
    try:
        deadline_dt = datetime.strptime(new_deadline, "%Y-%m-%d %H:%M")
        now = datetime.now()
        if deadline_dt < now:
            return False, "截止时间不能早于当前时间"
        event_time = activity.get("event_time", "")
        if event_time:
            event_dt = datetime.strptime(event_time, "%Y-%m-%d %H:%M")
            if deadline_dt > event_dt:
                return False, "截止时间不能晚于活动举办时间"
    except Exception as e:
        return False, f"时间解析错误: {e}"
    success, msg = data_manage.edit_activity(activity_id, {"deadline": new_deadline})
    if success:
        return True, "截止时间设置成功"
    return False, msg

def get_activity_deadline(activity_id):
    """
    获取活动报名截止时间
    :param activity_id: 活动ID
    :return: (是否成功, 截止时间/提示信息)
    """
    activity = data_manage.get_activity_by_id(activity_id)
    if not activity:
        return False, "活动不存在"
    return True, activity.get("deadline", "未设置")

def filter_activities(filter_cond):
    """
    按条件筛选活动
    :param filter_cond: 筛选条件字典，如 {"status":"未截止/未满", "time_order":"asc"}
    :return: 符合条件的活动列表
    """
    activities = data_manage.get_all_activities()
    result = activities
    status_filter = filter_cond.get("status")
    if status_filter:
        if status_filter == "未截止":
            result = [a for a in result if "未截止" in a.get("status", "")]
        elif status_filter == "已截止":
            result = [a for a in result if "已截止" in a.get("status", "")]
        elif status_filter == "未满":
            result = [a for a in result if "未满" in a.get("status", "")]
        elif status_filter == "已满":
            result = [a for a in result if "已满" in a.get("status", "")]
        elif status_filter == "未截止/未满":
            result = [a for a in result if a.get("status") == "未截止/未满"]
        elif status_filter == "未截止/已满":
            result = [a for a in result if a.get("status") == "未截止/已满"]
    capacity_filter = filter_cond.get("capacity")
    if capacity_filter:
        if capacity_filter == "未满":
            result = [a for a in result if "未满" in a.get("status", "")]
        elif capacity_filter == "已满":
            result = [a for a in result if "已满" in a.get("status", "")]
    time_order = filter_cond.get("time_order")
    if time_order:
        def get_event_time(activity):
            event_time = activity.get("event_time", "")
            if event_time:
                try:
                    return datetime.strptime(event_time, "%Y-%m-%d %H:%M")
                except:
                    return datetime.max
            return datetime.max
        if time_order == "asc":
            result = sorted(result, key=get_event_time)
        elif time_order == "desc":
            result = sorted(result, key=get_event_time, reverse=True)
    return result

def add_new_activity(name, event_time, location, max_participants, description, organizer, deadline=None):
    """
    添加新活动
    :param name: 活动名称
    :param event_time: 举办时间
    :param location: 地点
    :param max_participants: 最大人数
    :param description: 描述
    :param organizer: 组织者
    :param deadline: 报名截止时间
    :return: (是否成功, 提示信息)
    """
    if not name or not event_time or not location:
        return False, "活动名称、举办时间、地点不能为空"
    try:
        event_dt = datetime.strptime(event_time, "%Y-%m-%d %H:%M")
        if event_dt < datetime.now():
            return False, "举办时间不能早于当前时间"
    except:
        return False, "举办时间格式错误，请使用 YYYY-MM-DD HH:MM 格式"
    if deadline:
        if not data_manage.check_deadline_format(deadline):
            return False, "截止时间格式错误，请使用 YYYY-MM-DD HH:MM 格式"
        try:
            deadline_dt = datetime.strptime(deadline, "%Y-%m-%d %H:%M")
            now = datetime.now()
            if deadline_dt < now:
                return False, "截止时间不能早于当前时间"
            event_dt = datetime.strptime(event_time, "%Y-%m-%d %H:%M")
            if deadline_dt > event_dt:
                return False, "截止时间不能晚于活动举办时间"
        except Exception as e:
            return False, f"时间解析错误: {e}"
    activities = data_manage.get_all_activities()
    new_id = max([a.get("id", 0) for a in activities], default=0) + 1
    activity_info = {
        "id": new_id,
        "name": name,
        "event_time": event_time,
        "location": location,
        "max_participants": max_participants,
        "description": description,
        "organizer": organizer,
        "participants": [],
        "deadline": deadline,
        "status": "未截止/未满"
    }
    return data_manage.add_activity(activity_info)

def edit_exist_activity(activity_id, update_info):
    """
    编辑现有活动
    :param activity_id: 活动ID
    :param update_info: 更新信息字典
    :return: (是否成功, 提示信息)
    """
    activity = data_manage.get_activity_by_id(activity_id)
    if not activity:
        return False, "活动不存在"
    if "event_time" in update_info:
        try:
            event_dt = datetime.strptime(update_info["event_time"], "%Y-%m-%d %H:%M")
            if event_dt < datetime.now():
                return False, "举办时间不能早于当前时间"
            deadline_str = activity.get("deadline", "")
            if deadline_str:
                deadline_dt = datetime.strptime(deadline_str, "%Y-%m-%d %H:%M")
                if deadline_dt > event_dt:
                    from datetime import timedelta
                    new_deadline = (event_dt - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M")
                    update_info["deadline"] = new_deadline
        except:
            return False, "举办时间格式错误"
    if "deadline" in update_info:
        if not data_manage.check_deadline_format(update_info["deadline"]):
            return False, "截止时间格式错误"
        deadline_dt = datetime.strptime(update_info["deadline"], "%Y-%m-%d %H:%M")
        if deadline_dt < datetime.now():
            return False, "截止时间不能早于当前时间"
        event_time = update_info.get("event_time", activity.get("event_time", ""))
        if event_time:
            event_dt = datetime.strptime(event_time, "%Y-%m-%d %H:%M")
            if deadline_dt > event_dt:
                return False, "截止时间不能晚于活动举办时间"
    return data_manage.edit_activity(activity_id, update_info)

def apply_for_activity(activity_id, username):
    """
    学生报名活动
    :param activity_id: 活动ID
    :param username: 学生用户名
    :return: (是否成功, 提示信息)
    """
    activity = data_manage.get_activity_by_id(activity_id)
    if not activity:
        return False, "活动不存在"
    status = activity.get("status", "")
    if "已截止" in status:
        return False, "该活动已过报名截止时间，无法报名"
    if "已满" in status:
        return False, "该活动报名人数已满"
    if username in activity.get("participants", []):
        return False, "已报名该活动，请勿重复报名"
    return data_manage.apply_activity(activity_id, username)

def cancel_activity_apply(activity_id, username):
    """
    取消报名
    :param activity_id: 活动ID
    :param username: 学生用户名
    :return: (是否成功, 提示信息)
    """
    activity = data_manage.get_activity_by_id(activity_id)
    if not activity:
        return False, "活动不存在"
    if username not in activity.get("participants", []):
        return False, "您未报名该活动"
    return data_manage.cancel_apply(activity_id, username)

def delete_activity_by_id(activity_id):
    """
    删除活动
    :param activity_id: 活动ID
    :return: (是否成功, 提示信息)
    """
    activity = data_manage.get_activity_by_id(activity_id)
    if not activity:
        return False, "活动不存在"
    return data_manage.delete_activity(activity_id)

def get_activity_detail(activity_id):
    """
    获取活动详情
    :param activity_id: 活动ID
    :return: (是否成功, 活动详情/提示信息)
    """
    activity = data_manage.get_activity_by_id(activity_id)
    if not activity:
        return False, "活动不存在"
    return True, activity
