"""
用户业务核心模块 - 处理所有用户相关的业务逻辑
包含用户注册、登录、身份验证、报名校验等功能
"""

from data_manage import add_user, find_user
from activity_core import get_activity_status


def register_user(username, password, role="student"):
    """
    用户注册
    
    Args:
        username: 用户名
        password: 密码
        role: 角色（admin/student）
    
    Returns:
        tuple: (是否成功, 提示信息)
    """
    # 校验用户名
    if not username or len(username) < 3:
        return False, "用户名至少需要3个字符"
    
    if not username.isalnum():
        return False, "用户名只能包含字母和数字"
    
    # 校验密码
    if not password or len(password) < 6:
        return False, "密码至少需要6个字符"
    
    # 校验角色
    if role not in ["admin", "student"]:
        return False, "角色类型错误"
    
    user_info = {
        "username": username,
        "password": password,
        "role": role
    }
    
    return add_user(user_info)


def login_user(username, password):
    """
    用户登录
    
    Args:
        username: 用户名
        password: 密码
    
    Returns:
        tuple: (是否成功, 用户信息/错误信息)
    """
    if not username or not password:
        return False, "用户名和密码不能为空"
    
    success, user = find_user(username)
    if not success:
        return False, "用户名或密码错误"
    
    if user.get("password") != password:
        return False, "用户名或密码错误"
    
    return True, user


def check_user_role(username):
    """
    检查用户角色
    
    Args:
        username: 用户名
    
    Returns:
        tuple: (是否成功, 角色/错误信息)
    """
    success, user = find_user(username)
    if not success:
        return False, user
    
    return True, user.get("role", "student")


def check_user_apply(username, activity_id):
    """
    检查用户是否可以报名活动
    包含重复报名校验和活动截止状态校验
    
    Args:
        username: 用户名
        activity_id: 活动ID
    
    Returns:
        tuple: (是否成功, 提示信息)
    """
    # 检查用户是否存在
    success, user = find_user(username)
    if not success:
        return False, "用户不存在"
    
    # 检查用户角色（只有学生可以报名）
    if user.get("role") != "student":
        return False, "只有学生可以报名活动"
    
    # 检查活动是否已截止 - 调用activity_core的状态查询方法
    success, status = get_activity_status(activity_id)
    if not success:
        return False, status  # 活动不存在或其他错误
    
    if status == "已截止":
        return False, "该活动已过报名截止时间，无法报名"
    
    return True, "可以报名"


def change_password(username, old_password, new_password):
    """
    修改密码
    
    Args:
        username: 用户名
        old_password: 旧密码
        new_password: 新密码
    
    Returns:
        tuple: (是否成功, 提示信息)
    """
    # 先登录验证旧密码
    success, user = login_user(username, old_password)
    if not success:
        return False, "原密码错误"
    
    # 校验新密码
    if not new_password or len(new_password) < 6:
        return False, "新密码至少需要6个字符"
    
    if old_password == new_password:
        return False, "新密码不能与旧密码相同"
    
    # 更新密码
    from data_manage import load_all_data, save_all_data
    
    success, data = load_all_data()
    if not success:
        return False, data
    
    for i, user in enumerate(data["users"]):
        if user.get("username") == username:
            data["users"][i]["password"] = new_password
            
            if save_all_data(data):
                return True, "密码修改成功"
            return False, "保存数据失败"
    
    return False, "用户不存在"


def get_user_info(username):
    """
    获取用户信息
    
    Args:
        username: 用户名
    
    Returns:
        tuple: (是否成功, 用户信息/错误信息)
    """
    success, user = find_user(username)
    if not success:
        return False, user
    
    # 返回用户信息（不包含密码）
    user_info = {
        "username": user.get("username"),
        "role": user.get("role")
    }
    
    return True, user_info
