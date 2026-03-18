"""
活动业务核心模块 - 处理所有活动相关的业务逻辑
包含活动增删改查、报名管理、截止时间设置、筛选功能
"""

from datetime import datetime, timedelta
from data_manage import (
    add_activity,
    edit_activity,
    delete_activity,
    find_activity,
    get_all_activities,
    update_activity_applicants,
    check_deadline_format,
    update_activity_status
)


def add_new_activity(name, description, event_time, location, max_count, deadline):
    """
    添加新活动，包含deadline校验和状态同步
    
    Args:
        name: 活动名称
        description: 活动描述
        event_time: 举办时间 (YYYY-MM-DD HH:MM)
        location: 活动地点
        max_count: 人数上限
        deadline: 报名截止时间 (YYYY-MM-DD HH:MM)
    
    Returns:
        tuple: (是否成功, 提示信息)
    """
    # 校验截止时间格式
    if not check_deadline_format(deadline):
        return False, "截止时间格式错误，请使用 YYYY-MM-DD HH:MM 格式"
    
    try:
        deadline_dt = datetime.strptime(deadline, "%Y-%m-%d %H:%M")
        event_dt = datetime.strptime(event_time, "%Y-%m-%d %H:%M")
        current_dt = datetime.now()
        
        # 校验截止时间不能早于当前时间
        if deadline_dt < current_dt:
            return False, "截止时间不能早于当前时间"
        
        # 校验截止时间不能晚于举办时间
        if deadline_dt > event_dt:
            return False, "截止时间不能晚于活动举办时间"
        
    except ValueError:
        return False, "时间格式解析错误"
    
    activity_info = {
        "name": name,
        "description": description,
        "event_time": event_time,
        "location": location,
        "max_count": max_count,
        "deadline": deadline
    }
    
    success, msg = add_activity(activity_info)
    if success:
        # 更新活动状态
        success2, activities = get_all_activities()
        if success2:
            update_activity_status(activities)
    
    return success, msg


def edit_exist_activity(activity_id, name, description, event_time, location, max_count, deadline):
    """
    编辑现有活动，包含deadline校验和状态同步
    
    Args:
        activity_id: 活动ID
        name: 活动名称
        description: 活动描述
        event_time: 举办时间
        location: 活动地点
        max_count: 人数上限
        deadline: 报名截止时间
    
    Returns:
        tuple: (是否成功, 提示信息)
    """
    # 校验活动是否存在
    success, activity = find_activity(activity_id)
    if not success:
        return False, "活动不存在"
    
    # 校验截止时间格式
    if not check_deadline_format(deadline):
        return False, "截止时间格式错误，请使用 YYYY-MM-DD HH:MM 格式"
    
    try:
        deadline_dt = datetime.strptime(deadline, "%Y-%m-%d %H:%M")
        event_dt = datetime.strptime(event_time, "%Y-%m-%d %H:%M")
        current_dt = datetime.now()
        
        # 校验截止时间不能早于当前时间
        if deadline_dt < current_dt:
            return False, "截止时间不能早于当前时间"
        
        # 校验截止时间不能晚于举办时间
        if deadline_dt > event_dt:
            return False, "截止时间不能晚于活动举办时间"
        
    except ValueError:
        return False, "时间格式解析错误"
    
    updated_info = {
        "name": name,
        "description": description,
        "event_time": event_time,
        "location": location,
        "max_count": max_count,
        "deadline": deadline
    }
    
    success, msg = edit_activity(activity_id, updated_info)
    if success:
        # 更新活动状态
        success2, activities = get_all_activities()
        if success2:
            update_activity_status(activities)
    
    return success, msg


def remove_activity(activity_id):
    """
    删除活动
    
    Args:
        activity_id: 活动ID
    
    Returns:
        tuple: (是否成功, 提示信息)
    """
    return delete_activity(activity_id)


def get_activity_detail(activity_id):
    """
    获取活动详情
    
    Args:
        activity_id: 活动ID
    
    Returns:
        tuple: (是否成功, 活动信息/错误信息)
    """
    return find_activity(activity_id)


def get_all_activity_list():
    """
    获取所有活动列表（包含状态更新）
    
    Returns:
        tuple: (是否成功, 活动列表/错误信息)
    """
    success, activities = get_all_activities()
    if not success:
        return False, activities
    
    # 更新所有活动状态
    activities = update_activity_status(activities)
    return True, activities


def set_activity_deadline(activity_id, new_deadline):
    """
    设置活动报名截止时间
    
    Args:
        activity_id: 活动ID
        new_deadline: 新的截止时间 (YYYY-MM-DD HH:MM)
    
    Returns:
        tuple: (是否成功, 提示信息)
    """
    # 校验截止时间格式
    if not check_deadline_format(new_deadline):
        return False, "截止时间格式错误，请使用 YYYY-MM-DD HH:MM 格式"
    
    # 获取活动信息
    success, activity = find_activity(activity_id)
    if not success:
        return False, "活动不存在"
    
    try:
        deadline_dt = datetime.strptime(new_deadline, "%Y-%m-%d %H:%M")
        event_time_str = activity.get("event_time", "")
        event_dt = datetime.strptime(event_time_str, "%Y-%m-%d %H:%M")
        current_dt = datetime.now()
        
        # 校验截止时间不能早于当前时间
        if deadline_dt < current_dt:
            return False, "截止时间不能早于当前时间"
        
        # 校验截止时间不能晚于举办时间
        if deadline_dt > event_dt:
            return False, "截止时间不能晚于活动举办时间"
        
    except ValueError:
        return False, "时间格式解析错误"
    
    # 更新截止时间
    updated_info = {"deadline": new_deadline}
    success, msg = edit_activity(activity_id, updated_info)
    
    if success:
        # 同步更新状态
        success2, activities = get_all_activities()
        if success2:
            update_activity_status(activities)
        return True, "截止时间设置成功"
    
    return False, msg


def get_activity_deadline(activity_id):
    """
    获取活动截止时间
    
    Args:
        activity_id: 活动ID
    
    Returns:
        tuple: (是否成功, 截止时间/错误信息)
    """
    success, activity = find_activity(activity_id)
    if not success:
        return False, activity
    
    deadline = activity.get("deadline", "")
    if not deadline:
        return False, "该活动未设置截止时间"
    
    return True, deadline


def get_activity_status(activity_id):
    """
    获取活动当前状态
    
    Args:
        activity_id: 活动ID
    
    Returns:
        tuple: (是否成功, 状态/错误信息)
    """
    success, activity = find_activity(activity_id)
    if not success:
        return False, activity
    
    # 更新状态
    activities = [activity]
    activities = update_activity_status(activities)
    
    return True, activities[0].get("status", "未知")


def filter_activities(filter_cond):
    """
    根据条件筛选活动
    
    筛选条件支持：
    - status: 活动状态（"未截止/未满", "未截止/已满", "已截止"）
    - enrollment: 报名状态（"未满", "已满"）
    - time_order: 时间排序（"asc"正序, "desc"倒序）
    - keyword: 关键词搜索（活动名称）
    
    Args:
        filter_cond: 筛选条件字典，如 {"status": "未截止/未满", "time_order": "asc"}
    
    Returns:
        tuple: (是否成功, 筛选后的活动列表/错误信息)
    """
    success, activities = get_all_activities()
    if not success:
        return False, activities
    
    # 更新所有活动状态
    activities = update_activity_status(activities)
    
    if not filter_cond:
        return True, activities
    
    result = activities
    
    # 按状态筛选
    if "status" in filter_cond and filter_cond["status"]:
        target_status = filter_cond["status"]
        result = [a for a in result if a.get("status") == target_status]
    
    # 按报名状态筛选
    if "enrollment" in filter_cond and filter_cond["enrollment"]:
        enrollment = filter_cond["enrollment"]
        if enrollment == "未满":
            result = [a for a in result if a.get("status") in ["未截止/未满", "已截止"] or 
                      (a.get("current_count", 0) < a.get("max_count", 0))]
        elif enrollment == "已满":
            result = [a for a in result if a.get("status") == "未截止/已满" or 
                      (a.get("current_count", 0) >= a.get("max_count", 0))]
    
    # 按关键词筛选
    if "keyword" in filter_cond and filter_cond["keyword"]:
        keyword = filter_cond["keyword"].lower()
        result = [a for a in result if keyword in a.get("name", "").lower()]
    
    # 按时间排序
    if "time_order" in filter_cond and filter_cond["time_order"]:
        time_order = filter_cond["time_order"]
        try:
            if time_order == "asc":
                result = sorted(result, key=lambda x: datetime.strptime(x.get("event_time", "9999-12-31 23:59"), "%Y-%m-%d %H:%M"))
            elif time_order == "desc":
                result = sorted(result, key=lambda x: datetime.strptime(x.get("event_time", "9999-12-31 23:59"), "%Y-%m-%d %H:%M"), reverse=True)
        except ValueError:
            pass  # 时间格式错误时保持原顺序
    
    return True, result


def apply_for_activity(activity_id, username):
    """
    学生报名活动，新增截止时间校验
    
    Args:
        activity_id: 活动ID
        username: 报名学生用户名
    
    Returns:
        tuple: (是否成功, 提示信息)
    """
    # 获取活动信息
    success, activity = find_activity(activity_id)
    if not success:
        return False, "活动不存在"
    
    # 更新活动状态
    activities = [activity]
    activities = update_activity_status(activities)
    activity = activities[0]
    
    # 检查活动是否已截止
    if activity.get("status") == "已截止":
        return False, "该活动已过报名截止时间，无法报名"
    
    # 检查是否已满
    if activity.get("status") == "未截止/已满":
        return False, "该活动报名人数已满"
    
    # 检查是否已报名
    applicants = activity.get("applicants", [])
    if username in applicants:
        return False, "您已报名该活动"
    
    # 添加报名
    applicants.append(username)
    current_count = activity.get("current_count", 0) + 1
    
    success, msg = update_activity_applicants(activity_id, applicants, current_count)
    
    if success:
        # 更新活动状态
        success2, all_activities = get_all_activities()
        if success2:
            update_activity_status(all_activities)
        return True, "报名成功"
    
    return False, msg


def cancel_apply_for_activity(activity_id, username):
    """
    取消活动报名
    
    Args:
        activity_id: 活动ID
        username: 学生用户名
    
    Returns:
        tuple: (是否成功, 提示信息)
    """
    # 获取活动信息
    success, activity = find_activity(activity_id)
    if not success:
        return False, "活动不存在"
    
    # 检查是否已报名
    applicants = activity.get("applicants", [])
    if username not in applicants:
        return False, "您未报名该活动"
    
    # 取消报名
    applicants.remove(username)
    current_count = max(0, activity.get("current_count", 0) - 1)
    
    success, msg = update_activity_applicants(activity_id, applicants, current_count)
    
    if success:
        # 更新活动状态（取消报名不影响截止状态）
        success2, all_activities = get_all_activities()
        if success2:
            update_activity_status(all_activities)
        return True, "取消报名成功"
    
    return False, msg


def get_user_applied_activities(username):
    """
    获取用户已报名的所有活动
    
    Args:
        username: 用户名
    
    Returns:
        tuple: (是否成功, 活动列表/错误信息)
    """
    success, activities = get_all_activities()
    if not success:
        return False, activities
    
    # 更新所有活动状态
    activities = update_activity_status(activities)
    
    result = []
    for activity in activities:
        if username in activity.get("applicants", []):
            result.append(activity)
    
    return True, result
