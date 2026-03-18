"""
控制台交互模块 - 负责所有用户界面和交互逻辑
包含菜单展示、输入处理、格式化输出等功能
"""

from datetime import datetime
from activity_core import (
    add_new_activity,
    edit_exist_activity,
    remove_activity,
    get_activity_detail,
    get_all_activity_list,
    set_activity_deadline,
    get_activity_deadline,
    filter_activities,
    apply_for_activity,
    cancel_apply_for_activity,
    get_user_applied_activities
)
from user_core import (
    register_user,
    login_user,
    check_user_role,
    check_user_apply,
    change_password,
    get_user_info
)
from data_manage import check_deadline_format


def print_header(title):
    """打印标题头"""
    print("\n" + "=" * 50)
    print(f"  {title}")
    print("=" * 50)


def print_separator():
    """打印分隔线"""
    print("-" * 50)


def get_input(prompt, allow_empty=False):
    """
    获取用户输入
    
    Args:
        prompt: 提示文本
        allow_empty: 是否允许空输入
    
    Returns:
        str: 用户输入内容
    """
    while True:
        value = input(prompt).strip()
        if value or allow_empty:
            return value
        print("输入不能为空，请重新输入。")


def get_int_input(prompt, min_val=None, max_val=None):
    """
    获取整数输入
    
    Args:
        prompt: 提示文本
        min_val: 最小值
        max_val: 最大值
    
    Returns:
        int: 用户输入的整数
    """
    while True:
        try:
            value = int(input(prompt).strip())
            if min_val is not None and value < min_val:
                print(f"输入必须大于等于 {min_val}，请重新输入。")
                continue
            if max_val is not None and value > max_val:
                print(f"输入必须小于等于 {max_val}，请重新输入。")
                continue
            return value
        except ValueError:
            print("输入无效，请输入整数。")


def get_deadline_input(prompt="请输入报名截止时间 (YYYY-MM-DD HH:MM): "):
    """
    获取截止时间输入，带格式校验
    
    Args:
        prompt: 提示文本
    
    Returns:
        str: 格式正确的截止时间
    """
    while True:
        deadline = input(prompt).strip()
        if check_deadline_format(deadline):
            return deadline
        print("格式错误！请使用 YYYY-MM-DD HH:MM 格式，例如: 2025-03-20 18:00")


def confirm_action(prompt="确认操作? (y/n): "):
    """
    确认操作
    
    Returns:
        bool: 是否确认
    """
    response = input(prompt).strip().lower()
    return response in ["y", "yes", "是", "确认"]


def format_activity_list(activities, show_all=True):
    """
    格式化输出活动列表，包含deadline和status字段
    
    Args:
        activities: 活动列表
        show_all: 是否显示所有字段
    """
    if not activities:
        print("暂无活动数据。")
        return
    
    print_separator()
    # 表头
    if show_all:
        print(f"{'ID':<5}{'名称':<15}{'时间':<18}{'地点':<12}{'人数':<10}{'截止':<18}{'状态':<12}")
    else:
        print(f"{'ID':<5}{'名称':<20}{'时间':<18}{'状态':<12}")
    print_separator()
    
    # 数据行
    for act in activities:
        act_id = act.get("id", "N/A")
        name = act.get("name", "未知")[:13]
        event_time = act.get("event_time", "未知")[:16]
        location = act.get("location", "未知")[:10]
        max_count = act.get("max_count", 0)
        current_count = act.get("current_count", 0)
        deadline = act.get("deadline", "未设置")[:16]
        status = act.get("status", "未知")
        
        if show_all:
            enrollment = f"{current_count}/{max_count}"
            print(f"{act_id:<5}{name:<15}{event_time:<18}{location:<12}{enrollment:<10}{deadline:<18}{status:<12}")
        else:
            print(f"{act_id:<5}{name:<20}{event_time:<18}{status:<12}")
    
    print_separator()
    print(f"共 {len(activities)} 条记录")


def format_activity_detail(activity):
    """
    格式化输出活动详情
    
    Args:
        activity: 活动信息字典
    """
    print_separator()
    print(f"活动ID: {activity.get('id', 'N/A')}")
    print(f"活动名称: {activity.get('name', '未知')}")
    print(f"活动描述: {activity.get('description', '暂无描述')}")
    print(f"举办时间: {activity.get('event_time', '未知')}")
    print(f"举办地点: {activity.get('location', '未知')}")
    print(f"人数上限: {activity.get('max_count', 0)}")
    print(f"已报名人数: {activity.get('current_count', 0)}")
    print(f"报名截止时间: {activity.get('deadline', '未设置')}")
    print(f"活动状态: {activity.get('status', '未知')}")
    
    applicants = activity.get("applicants", [])
    if applicants:
        print(f"报名人员: {', '.join(applicants)}")
    else:
        print("报名人员: 暂无")
    print_separator()


def show_main_menu():
    """显示主菜单"""
    print_header("校园社团活动管理系统")
    print("1. 登录")
    print("2. 注册")
    print("0. 退出系统")
    print_separator()


def show_admin_menu():
    """显示管理员菜单"""
    print_header("管理员菜单")
    print("1. 添加活动")
    print("2. 编辑活动")
    print("3. 删除活动")
    print("4. 查看所有活动")
    print("5. 按条件筛选活动")
    print("6. 修改报名截止时间")
    print("7. 查看活动详情")
    print("8. 修改密码")
    print("0. 退出登录")
    print_separator()


def show_student_menu():
    """显示学生菜单"""
    print_header("学生菜单")
    print("1. 按条件筛选活动")
    print("2. 查看活动详情")
    print("3. 报名活动")
    print("4. 取消报名")
    print("5. 查看我的报名")
    print("6. 修改密码")
    print("0. 退出登录")
    print_separator()


def show_filter_menu():
    """显示筛选条件菜单"""
    print_header("筛选条件")
    print("1. 按活动状态筛选")
    print("2. 按报名状态筛选")
    print("3. 按举办时间排序")
    print("4. 组合筛选")
    print("5. 关键词搜索")
    print("0. 返回")
    print_separator()


def handle_filter_activities():
    """
    处理活动筛选交互
    
    Returns:
        list: 筛选后的活动列表
    """
    filter_cond = {}
    
    while True:
        show_filter_menu()
        choice = get_int_input("请选择筛选方式: ", 0, 5)
        
        if choice == 0:
            return None
        
        elif choice == 1:
            print("\n活动状态选项:")
            print("1. 未截止/未满")
            print("2. 未截止/已满")
            print("3. 已截止")
            status_choice = get_int_input("请选择状态: ", 1, 3)
            status_map = {1: "未截止/未满", 2: "未截止/已满", 3: "已截止"}
            filter_cond["status"] = status_map[status_choice]
            break
        
        elif choice == 2:
            print("\n报名状态选项:")
            print("1. 未满")
            print("2. 已满")
            enrollment_choice = get_int_input("请选择: ", 1, 2)
            filter_cond["enrollment"] = "未满" if enrollment_choice == 1 else "已满"
            break
        
        elif choice == 3:
            print("\n排序选项:")
            print("1. 正序（从早到晚）")
            print("2. 倒序（从晚到早）")
            order_choice = get_int_input("请选择: ", 1, 2)
            filter_cond["time_order"] = "asc" if order_choice == 1 else "desc"
            break
        
        elif choice == 4:
            print("\n组合筛选（可设置多个条件）:")
            print("活动状态选项:")
            print("1. 未截止/未满")
            print("2. 未截止/已满")
            print("3. 已截止")
            print("0. 不筛选状态")
            status_choice = get_int_input("请选择状态: ", 0, 3)
            if status_choice > 0:
                status_map = {1: "未截止/未满", 2: "未截止/已满", 3: "已截止"}
                filter_cond["status"] = status_map[status_choice]
            
            print("\n排序选项:")
            print("1. 正序（从早到晚）")
            print("2. 倒序（从晚到早）")
            print("0. 不排序")
            order_choice = get_int_input("请选择: ", 0, 2)
            if order_choice > 0:
                filter_cond["time_order"] = "asc" if order_choice == 1 else "desc"
            break
        
        elif choice == 5:
            keyword = get_input("请输入关键词: ")
            filter_cond["keyword"] = keyword
            break
    
    success, activities = filter_activities(filter_cond)
    if success:
        if activities:
            print_header("筛选结果")
            format_activity_list(activities)
        else:
            print("没有找到符合条件的活动。")
        return activities
    else:
        print(f"筛选失败: {activities}")
        return []


def handle_add_activity():
    """处理添加活动"""
    print_header("添加新活动")
    
    name = get_input("请输入活动名称: ")
    description = get_input("请输入活动描述: ")
    
    # 获取举办时间
    while True:
        event_time = get_input("请输入举办时间 (YYYY-MM-DD HH:MM): ")
        try:
            event_dt = datetime.strptime(event_time, "%Y-%m-%d %H:%M")
            if event_dt < datetime.now():
                print("举办时间不能早于当前时间，请重新输入。")
                continue
            break
        except ValueError:
            print("格式错误！请使用 YYYY-MM-DD HH:MM 格式。")
    
    location = get_input("请输入活动地点: ")
    max_count = get_int_input("请输入人数上限: ", min_val=1)
    
    # 获取截止时间
    while True:
        deadline = get_deadline_input()
        try:
            deadline_dt = datetime.strptime(deadline, "%Y-%m-%d %H:%M")
            event_dt = datetime.strptime(event_time, "%Y-%m-%d %H:%M")
            current_dt = datetime.now()
            
            if deadline_dt < current_dt:
                print("截止时间不能早于当前时间，请重新输入。")
                continue
            if deadline_dt > event_dt:
                print("截止时间不能晚于活动举办时间，请重新输入。")
                continue
            break
        except ValueError:
            print("时间格式解析错误，请重新输入。")
    
    success, msg = add_new_activity(name, description, event_time, location, max_count, deadline)
    print(msg)
    return success


def handle_edit_activity():
    """处理编辑活动"""
    print_header("编辑活动")
    
    # 先显示所有活动
    success, activities = get_all_activity_list()
    if success and activities:
        format_activity_list(activities)
    else:
        print("暂无活动可编辑。")
        return False
    
    activity_id = get_int_input("请输入要编辑的活动ID: ", min_val=1)
    
    # 获取活动详情
    success, activity = get_activity_detail(activity_id)
    if not success:
        print(activity)
        return False
    
    print("\n当前活动信息:")
    format_activity_detail(activity)
    
    print("\n请输入新值（直接回车保持原值）:")
    
    name = get_input(f"活动名称 [{activity.get('name')}]: ", allow_empty=True)
    name = name if name else activity.get("name")
    
    description = get_input(f"活动描述 [{activity.get('description')}]: ", allow_empty=True)
    description = description if description else activity.get("description")
    
    # 举办时间
    while True:
        event_time = get_input(f"举办时间 [{activity.get('event_time')}]: ", allow_empty=True)
        if not event_time:
            event_time = activity.get("event_time")
            break
        try:
            event_dt = datetime.strptime(event_time, "%Y-%m-%d %H:%M")
            if event_dt < datetime.now():
                print("举办时间不能早于当前时间，请重新输入。")
                continue
            break
        except ValueError:
            print("格式错误！请使用 YYYY-MM-DD HH:MM 格式。")
    
    location = get_input(f"活动地点 [{activity.get('location')}]: ", allow_empty=True)
    location = location if location else activity.get("location")
    
    max_count_input = get_input(f"人数上限 [{activity.get('max_count')}]: ", allow_empty=True)
    max_count = int(max_count_input) if max_count_input else activity.get("max_count")
    
    # 截止时间
    while True:
        deadline = get_input(f"报名截止时间 [{activity.get('deadline')}]: ", allow_empty=True)
        if not deadline:
            deadline = activity.get("deadline")
            break
        if not check_deadline_format(deadline):
            print("格式错误！请使用 YYYY-MM-DD HH:MM 格式。")
            continue
        try:
            deadline_dt = datetime.strptime(deadline, "%Y-%m-%d %H:%M")
            event_dt = datetime.strptime(event_time, "%Y-%m-%d %H:%M")
            current_dt = datetime.now()
            
            if deadline_dt < current_dt:
                print("截止时间不能早于当前时间，请重新输入。")
                continue
            if deadline_dt > event_dt:
                print("截止时间不能晚于活动举办时间，请重新输入。")
                continue
            break
        except ValueError:
            print("时间格式解析错误，请重新输入。")
    
    if confirm_action("确认修改? (y/n): "):
        success, msg = edit_exist_activity(activity_id, name, description, event_time, location, max_count, deadline)
        print(msg)
        return success
    else:
        print("已取消修改。")
        return False


def handle_delete_activity():
    """处理删除活动"""
    print_header("删除活动")
    
    # 先显示所有活动
    success, activities = get_all_activity_list()
    if success and activities:
        format_activity_list(activities)
    else:
        print("暂无活动可删除。")
        return False
    
    activity_id = get_int_input("请输入要删除的活动ID: ", min_val=1)
    
    # 获取活动详情
    success, activity = get_activity_detail(activity_id)
    if not success:
        print(activity)
        return False
    
    print("\n要删除的活动:")
    format_activity_detail(activity)
    
    if confirm_action("确认删除? (y/n): "):
        success, msg = remove_activity(activity_id)
        print(msg)
        return success
    else:
        print("已取消删除。")
        return False


def handle_set_deadline():
    """处理修改报名截止时间"""
    print_header("修改报名截止时间")
    
    # 先显示所有活动
    success, activities = get_all_activity_list()
    if success and activities:
        format_activity_list(activities)
    else:
        print("暂无活动。")
        return False
    
    activity_id = get_int_input("请输入要修改截止时间的活动ID: ", min_val=1)
    
    # 获取活动详情
    success, activity = get_activity_detail(activity_id)
    if not success:
        print(activity)
        return False
    
    current_deadline = activity.get("deadline", "未设置")
    event_time = activity.get("event_time", "")
    print(f"\n当前截止时间: {current_deadline}")
    print(f"活动举办时间: {event_time}")
    
    # 获取新的截止时间
    while True:
        new_deadline = get_deadline_input("请输入新的截止时间 (YYYY-MM-DD HH:MM): ")
        try:
            deadline_dt = datetime.strptime(new_deadline, "%Y-%m-%d %H:%M")
            event_dt = datetime.strptime(event_time, "%Y-%m-%d %H:%M")
            current_dt = datetime.now()
            
            if deadline_dt < current_dt:
                print("截止时间不能早于当前时间，请重新输入。")
                continue
            if deadline_dt > event_dt:
                print("截止时间不能晚于活动举办时间，请重新输入。")
                continue
            break
        except ValueError:
            print("时间格式解析错误，请重新输入。")
    
    if confirm_action("确认修改? (y/n): "):
        success, msg = set_activity_deadline(activity_id, new_deadline)
        print(msg)
        return success
    else:
        print("已取消修改。")
        return False


def handle_view_activity_detail():
    """处理查看活动详情"""
    print_header("查看活动详情")
    
    activity_id = get_int_input("请输入活动ID: ", min_val=1)
    
    success, activity = get_activity_detail(activity_id)
    if success:
        format_activity_detail(activity)
    else:
        print(activity)
    return success


def handle_apply_activity(username):
    """处理报名活动"""
    print_header("报名活动")
    
    # 显示可报名的活动（未截止且未满）
    success, activities = filter_activities({"status": "未截止/未满"})
    if success and activities:
        print("可报名的活动（未截止/未满）:")
        format_activity_list(activities)
    else:
        print("暂无可报名的活动。")
        return False
    
    activity_id = get_int_input("请输入要报名的活动ID: ", min_val=1)
    
    # 检查是否可以报名
    success, msg = check_user_apply(username, activity_id)
    if not success:
        print(msg)
        return False
    
    if confirm_action("确认报名? (y/n): "):
        success, msg = apply_for_activity(activity_id, username)
        print(msg)
        return success
    else:
        print("已取消报名。")
        return False


def handle_cancel_apply(username):
    """处理取消报名"""
    print_header("取消报名")
    
    # 获取用户已报名的活动
    success, activities = get_user_applied_activities(username)
    if not success:
        print(activities)
        return False
    
    if not activities:
        print("您没有报名任何活动。")
        return False
    
    print("您已报名的活动:")
    format_activity_list(activities)
    
    activity_id = get_int_input("请输入要取消报名的活动ID: ", min_val=1)
    
    if confirm_action("确认取消报名? (y/n): "):
        success, msg = cancel_apply_for_activity(activity_id, username)
        print(msg)
        return success
    else:
        print("已取消操作。")
        return False


def handle_view_my_applications(username):
    """处理查看我的报名"""
    print_header("我的报名")
    
    success, activities = get_user_applied_activities(username)
    if not success:
        print(activities)
        return False
    
    if activities:
        format_activity_list(activities)
    else:
        print("您没有报名任何活动。")
    return True


def handle_change_password(username):
    """处理修改密码"""
    print_header("修改密码")
    
    old_password = get_input("请输入原密码: ")
    new_password = get_input("请输入新密码（至少6位）: ")
    confirm_password = get_input("请再次输入新密码: ")
    
    if new_password != confirm_password:
        print("两次输入的新密码不一致。")
        return False
    
    success, msg = change_password(username, old_password, new_password)
    print(msg)
    return success


def handle_register():
    """处理用户注册"""
    print_header("用户注册")
    
    print("选择角色:")
    print("1. 学生")
    print("2. 管理员")
    role_choice = get_int_input("请选择: ", 1, 2)
    role = "student" if role_choice == 1 else "admin"
    
    username = get_input("请输入用户名（至少3位，字母数字）: ")
    password = get_input("请输入密码（至少6位）: ")
    confirm_password = get_input("请再次输入密码: ")
    
    if password != confirm_password:
        print("两次输入的密码不一致。")
        return False
    
    success, msg = register_user(username, password, role)
    print(msg)
    return success


def handle_login():
    """
    处理用户登录
    
    Returns:
        tuple: (是否成功, 用户信息)
    """
    print_header("用户登录")
    
    username = get_input("请输入用户名: ")
    password = get_input("请输入密码: ")
    
    success, result = login_user(username, password)
    if success:
        print(f"登录成功！欢迎，{username}")
        return True, result
    else:
        print(result)
        return False, None


def run_admin_loop(user_info):
    """
    运行管理员主循环
    
    Args:
        user_info: 用户信息字典
    """
    username = user_info.get("username")
    
    while True:
        show_admin_menu()
        choice = get_int_input("请选择操作: ", 0, 8)
        
        if choice == 0:
            print("已退出登录。")
            break
        
        elif choice == 1:
            handle_add_activity()
        
        elif choice == 2:
            handle_edit_activity()
        
        elif choice == 3:
            handle_delete_activity()
        
        elif choice == 4:
            print_header("所有活动列表")
            success, activities = get_all_activity_list()
            if success:
                format_activity_list(activities)
            else:
                print(activities)
        
        elif choice == 5:
            handle_filter_activities()
        
        elif choice == 6:
            handle_set_deadline()
        
        elif choice == 7:
            handle_view_activity_detail()
        
        elif choice == 8:
            handle_change_password(username)


def run_student_loop(user_info):
    """
    运行学生主循环
    
    Args:
        user_info: 用户信息字典
    """
    username = user_info.get("username")
    
    while True:
        show_student_menu()
        choice = get_int_input("请选择操作: ", 0, 6)
        
        if choice == 0:
            print("已退出登录。")
            break
        
        elif choice == 1:
            handle_filter_activities()
        
        elif choice == 2:
            handle_view_activity_detail()
        
        elif choice == 3:
            handle_apply_activity(username)
        
        elif choice == 4:
            handle_cancel_apply(username)
        
        elif choice == 5:
            handle_view_my_applications(username)
        
        elif choice == 6:
            handle_change_password(username)
