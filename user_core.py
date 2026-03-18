import data_manage

def register_user(username, password, role="student"):
    """
    用户注册
    :param username: 用户名
    :param password: 密码
    :param role: 角色（student/admin）
    :return: (是否成功, 提示信息)
    """
    if not username or not password:
        return False, "用户名和密码不能为空"
    if len(username) < 3:
        return False, "用户名至少3个字符"
    if len(password) < 6:
        return False, "密码至少6个字符"
    user_info = {
        "username": username,
        "password": password,
        "role": role
    }
    return data_manage.add_user(user_info)

def login_user(username, password):
    """
    用户登录
    :param username: 用户名
    :param password: 密码
    :return: (是否成功, 提示信息/用户信息)
    """
    if not username or not password:
        return False, "用户名和密码不能为空"
    user = data_manage.get_user_by_username(username)
    if not user:
        return False, "用户不存在"
    if user.get("password") != password:
        return False, "密码错误"
    return True, user

def check_user_apply(username, activity_id):
    """
    检查用户是否可以报名活动（包含截止时间校验）
    :param username: 用户名
    :param activity_id: 活动ID
    :return: (是否可以报名, 提示信息)
    """
    activity = data_manage.get_activity_by_id(activity_id)
    if not activity:
        return False, "活动不存在"
    if username in activity.get("participants", []):
        return False, "已报名该活动，请勿重复报名"
    status = activity.get("status", "")
    if "已截止" in status:
        return False, "该活动已过报名截止时间，无法报名"
    if "已满" in status:
        return False, "该活动报名人数已满"
    return True, "可以报名"

def get_user_role(username):
    user = data_manage.get_user_by_username(username)
    if user:
        return user.get("role", "student")
    return None

def get_user_applied_activities(username):
    activities = data_manage.get_all_activities()
    return [a for a in activities if username in a.get("participants", [])]
