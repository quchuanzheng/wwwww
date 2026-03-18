import data_manage
import user_core
import activity_core
from datetime import datetime

def print_separator(char="-", length=60):
    print(char * length)

def print_header(title):
    print_separator("=")
    print(f"  {title}")
    print_separator("=")

def input_with_prompt(prompt, allow_empty=False):
    while True:
        value = input(prompt).strip()
        if value or allow_empty:
            return value
        print("输入不能为空，请重新输入")

def input_int(prompt, min_val=None, max_val=None):
    while True:
        try:
            value = int(input(prompt).strip())
            if min_val is not None and value < min_val:
                print(f"输入值不能小于 {min_val}")
                continue
            if max_val is not None and value > max_val:
                print(f"输入值不能大于 {max_val}")
                continue
            return value
        except ValueError:
            print("请输入有效的数字")

def input_datetime(prompt):
    while True:
        value = input(prompt).strip()
        if data_manage.check_deadline_format(value):
            return value
        print("时间格式错误，请使用 YYYY-MM-DD HH:MM 格式（如：2024-12-31 18:00）")

def display_activity_list(activities, show_organizer=False):
    if not activities:
        print("暂无活动")
        return
    print(f"{'ID':<4} {'活动名称':<15} {'举办时间':<17} {'地点':<10} {'人数':<8} {'截止时间':<17} {'状态':<12}")
    print_separator("-", 90)
    for a in activities:
        activity_id = a.get("id", "")
        name = a.get("name", "")[:12]
        event_time = a.get("event_time", "")
        location = a.get("location", "")[:8]
        current = len(a.get("participants", []))
        max_p = a.get("max_participants", 0)
        deadline = a.get("deadline", "")
        status = a.get("status", "")
        count_str = f"{current}/{max_p}"
        row = f"{activity_id:<4} {name:<15} {event_time:<17} {location:<10} {count_str:<8} {deadline:<17} {status:<12}"
        if show_organizer:
            row += f" {a.get('organizer', ''):<10}"
        print(row)

def display_activity_detail(activity):
    print_separator("-")
    print(f"活动ID: {activity.get('id')}")
    print(f"活动名称: {activity.get('name')}")
    print(f"举办时间: {activity.get('event_time')}")
    print(f"举办地点: {activity.get('location')}")
    print(f"报名截止时间: {activity.get('deadline')}")
    print(f"活动状态: {activity.get('status')}")
    print(f"人数上限: {activity.get('max_participants')}")
    print(f"已报名人数: {len(activity.get('participants', []))}")
    print(f"组织者: {activity.get('organizer')}")
    print(f"活动描述: {activity.get('description')}")
    participants = activity.get('participants', [])
    if participants:
        print(f"已报名学生: {', '.join(participants)}")
    print_separator("-")

def show_filter_menu():
    print_header("活动筛选")
    print("1. 查看全部活动")
    print("2. 按状态筛选（未截止/已截止）")
    print("3. 按报名人数筛选（未满/已满）")
    print("4. 按举办时间排序")
    print("5. 组合筛选")
    print("0. 返回")
    print_separator()

def get_filter_condition():
    filter_cond = {}
    print("请选择筛选条件：")
    print("1. 仅查看未截止活动")
    print("2. 仅查看已截止活动")
    print("3. 不限状态")
    status_choice = input_int("请选择状态筛选 (1-3): ", 1, 3)
    if status_choice == 1:
        filter_cond["status"] = "未截止"
    elif status_choice == 2:
        filter_cond["status"] = "已截止"
    print("\n请选择报名人数筛选：")
    print("1. 仅查看未满活动")
    print("2. 仅查看已满活动")
    print("3. 不限人数")
    capacity_choice = input_int("请选择人数筛选 (1-3): ", 1, 3)
    if capacity_choice == 1:
        filter_cond["capacity"] = "未满"
    elif capacity_choice == 2:
        filter_cond["capacity"] = "已满"
    print("\n请选择举办时间排序：")
    print("1. 按时间正序（从早到晚）")
    print("2. 按时间倒序（从晚到早）")
    print("3. 不排序")
    time_choice = input_int("请选择排序方式 (1-3): ", 1, 3)
    if time_choice == 1:
        filter_cond["time_order"] = "asc"
    elif time_choice == 2:
        filter_cond["time_order"] = "desc"
    return filter_cond

def student_filter_activities():
    while True:
        show_filter_menu()
        choice = input_int("请选择: ", 0, 5)
        if choice == 0:
            break
        elif choice == 1:
            activities = activity_core.filter_activities({})
            display_activity_list(activities)
        elif choice == 2:
            print("\n1. 未截止活动")
            print("2. 已截止活动")
            sub_choice = input_int("请选择: ", 1, 2)
            status = "未截止" if sub_choice == 1 else "已截止"
            activities = activity_core.filter_activities({"status": status})
            display_activity_list(activities)
        elif choice == 3:
            print("\n1. 未满活动")
            print("2. 已满活动")
            sub_choice = input_int("请选择: ", 1, 2)
            capacity = "未满" if sub_choice == 1 else "已满"
            activities = activity_core.filter_activities({"capacity": capacity})
            display_activity_list(activities)
        elif choice == 4:
            print("\n1. 正序（从早到晚）")
            print("2. 倒序（从晚到早）")
            sub_choice = input_int("请选择: ", 1, 2)
            order = "asc" if sub_choice == 1 else "desc"
            activities = activity_core.filter_activities({"time_order": order})
            display_activity_list(activities)
        elif choice == 5:
            filter_cond = get_filter_condition()
            activities = activity_core.filter_activities(filter_cond)
            display_activity_list(activities)
        input("\n按回车键继续...")

def admin_filter_activities():
    while True:
        show_filter_menu()
        choice = input_int("请选择: ", 0, 5)
        if choice == 0:
            break
        elif choice == 1:
            activities = activity_core.filter_activities({})
            display_activity_list(activities, show_organizer=True)
        elif choice == 2:
            print("\n1. 未截止活动")
            print("2. 已截止活动")
            sub_choice = input_int("请选择: ", 1, 2)
            status = "未截止" if sub_choice == 1 else "已截止"
            activities = activity_core.filter_activities({"status": status})
            display_activity_list(activities, show_organizer=True)
        elif choice == 3:
            print("\n1. 未满活动")
            print("2. 已满活动")
            sub_choice = input_int("请选择: ", 1, 2)
            capacity = "未满" if sub_choice == 1 else "已满"
            activities = activity_core.filter_activities({"capacity": capacity})
            display_activity_list(activities, show_organizer=True)
        elif choice == 4:
            print("\n1. 正序（从早到晚）")
            print("2. 倒序（从晚到早）")
            sub_choice = input_int("请选择: ", 1, 2)
            order = "asc" if sub_choice == 1 else "desc"
            activities = activity_core.filter_activities({"time_order": order})
            display_activity_list(activities, show_organizer=True)
        elif choice == 5:
            filter_cond = get_filter_condition()
            activities = activity_core.filter_activities(filter_cond)
            display_activity_list(activities, show_organizer=True)
        input("\n按回车键继续...")

def student_apply_activity(username):
    print_header("报名活动")
    activities = activity_core.filter_activities({"status": "未截止", "capacity": "未满"})
    display_activity_list(activities)
    if not activities:
        print("当前没有可报名的活动")
        input("\n按回车键返回...")
        return
    activity_id = input_int("\n请输入要报名的活动ID (输入0返回): ", 0)
    if activity_id == 0:
        return
    success, msg = activity_core.apply_for_activity(activity_id, username)
    print(msg)
    input("\n按回车键继续...")

def student_cancel_apply(username):
    print_header("取消报名")
    activities = user_core.get_user_applied_activities(username)
    if not activities:
        print("您还没有报名任何活动")
        input("\n按回车键返回...")
        return
    display_activity_list(activities)
    activity_id = input_int("\n请输入要取消报名的活动ID (输入0返回): ", 0)
    if activity_id == 0:
        return
    success, msg = activity_core.cancel_activity_apply(activity_id, username)
    print(msg)
    input("\n按回车键继续...")

def student_view_my_activities(username):
    print_header("我的报名")
    activities = user_core.get_user_applied_activities(username)
    if not activities:
        print("您还没有报名任何活动")
    else:
        display_activity_list(activities)
    input("\n按回车键返回...")

def student_menu(username):
    while True:
        print_header(f"学生端 - {username}")
        print("1. 按条件筛选活动")
        print("2. 报名活动")
        print("3. 取消报名")
        print("4. 查看我的报名")
        print("0. 退出登录")
        print_separator()
        choice = input_int("请选择: ", 0, 4)
        if choice == 0:
            print("已退出登录")
            break
        elif choice == 1:
            student_filter_activities()
        elif choice == 2:
            student_apply_activity(username)
        elif choice == 3:
            student_cancel_apply(username)
        elif choice == 4:
            student_view_my_activities(username)

def admin_add_activity(username):
    print_header("添加活动")
    name = input_with_prompt("请输入活动名称: ")
    event_time = input_datetime("请输入举办时间 (YYYY-MM-DD HH:MM): ")
    location = input_with_prompt("请输入举办地点: ")
    max_participants = input_int("请输入人数上限: ", 1)
    description = input_with_prompt("请输入活动描述: ", allow_empty=True)
    print("\n是否设置报名截止时间？")
    print("1. 设置截止时间")
    print("2. 不设置（默认为举办时间后1天）")
    deadline_choice = input_int("请选择: ", 1, 2)
    deadline = None
    if deadline_choice == 1:
        deadline = input_datetime("请输入报名截止时间 (YYYY-MM-DD HH:MM): ")
    success, msg = activity_core.add_new_activity(name, event_time, location, max_participants, description, username, deadline)
    print(msg)
    input("\n按回车键继续...")

def admin_edit_activity():
    print_header("编辑活动")
    activities = data_manage.get_all_activities()
    display_activity_list(activities, show_organizer=True)
    if not activities:
        print("暂无活动")
        input("\n按回车键返回...")
        return
    activity_id = input_int("\n请输入要编辑的活动ID (输入0返回): ", 0)
    if activity_id == 0:
        return
    success, result = activity_core.get_activity_detail(activity_id)
    if not success:
        print(result)
        input("\n按回车键继续...")
        return
    display_activity_detail(result)
    print("\n请选择要编辑的项目：")
    print("1. 活动名称")
    print("2. 举办时间")
    print("3. 举办地点")
    print("4. 人数上限")
    print("5. 活动描述")
    print("6. 修改报名截止时间")
    print("0. 返回")
    edit_choice = input_int("请选择: ", 0, 6)
    if edit_choice == 0:
        return
    update_info = {}
    if edit_choice == 1:
        update_info["name"] = input_with_prompt("请输入新的活动名称: ")
    elif edit_choice == 2:
        update_info["event_time"] = input_datetime("请输入新的举办时间 (YYYY-MM-DD HH:MM): ")
    elif edit_choice == 3:
        update_info["location"] = input_with_prompt("请输入新的举办地点: ")
    elif edit_choice == 4:
        update_info["max_participants"] = input_int("请输入新的人数上限: ", 1)
    elif edit_choice == 5:
        update_info["description"] = input_with_prompt("请输入新的活动描述: ", allow_empty=True)
    elif edit_choice == 6:
        new_deadline = input_datetime("请输入新的报名截止时间 (YYYY-MM-DD HH:MM): ")
        success, msg = activity_core.set_activity_deadline(activity_id, new_deadline)
        print(msg)
        input("\n按回车键继续...")
        return
    if update_info:
        success, msg = activity_core.edit_exist_activity(activity_id, update_info)
        print(msg)
    input("\n按回车键继续...")

def admin_delete_activity():
    print_header("删除活动")
    activities = data_manage.get_all_activities()
    display_activity_list(activities, show_organizer=True)
    if not activities:
        print("暂无活动")
        input("\n按回车键返回...")
        return
    activity_id = input_int("\n请输入要删除的活动ID (输入0返回): ", 0)
    if activity_id == 0:
        return
    confirm = input_with_prompt("确认删除该活动？(y/n): ")
    if confirm.lower() == 'y':
        success, msg = activity_core.delete_activity_by_id(activity_id)
        print(msg)
    else:
        print("已取消删除")
    input("\n按回车键继续...")

def admin_view_activities():
    print_header("查看活动")
    activities = data_manage.get_all_activities()
    display_activity_list(activities, show_organizer=True)
    if activities:
        activity_id = input_int("\n输入活动ID查看详情 (输入0返回): ", 0)
        if activity_id > 0:
            success, result = activity_core.get_activity_detail(activity_id)
            if success:
                display_activity_detail(result)
            else:
                print(result)
    input("\n按回车键返回...")

def admin_menu(username):
    while True:
        print_header(f"管理员端 - {username}")
        print("1. 添加活动")
        print("2. 编辑活动")
        print("3. 删除活动")
        print("4. 按条件筛选活动")
        print("5. 查看所有活动")
        print("0. 退出登录")
        print_separator()
        choice = input_int("请选择: ", 0, 5)
        if choice == 0:
            print("已退出登录")
            break
        elif choice == 1:
            admin_add_activity(username)
        elif choice == 2:
            admin_edit_activity()
        elif choice == 3:
            admin_delete_activity()
        elif choice == 4:
            admin_filter_activities()
        elif choice == 5:
            admin_view_activities()

def login_menu():
    print_header("登录")
    username = input_with_prompt("请输入用户名: ")
    password = input_with_prompt("请输入密码: ")
    success, result = user_core.login_user(username, password)
    if success:
        print(f"登录成功！欢迎 {result['username']}")
        input("\n按回车键进入系统...")
        return result
    else:
        print(result)
        input("\n按回车键继续...")
        return None

def register_menu():
    print_header("注册")
    username = input_with_prompt("请输入用户名: ")
    password = input_with_prompt("请输入密码: ")
    print("请选择角色：")
    print("1. 学生")
    print("2. 管理员")
    role_choice = input_int("请选择: ", 1, 2)
    role = "student" if role_choice == 1 else "admin"
    success, msg = user_core.register_user(username, password, role)
    print(msg)
    input("\n按回车键继续...")

def main_menu():
    while True:
        print_header("校园社团活动管理系统")
        print("1. 登录")
        print("2. 注册")
        print("0. 退出系统")
        print_separator()
        choice = input_int("请选择: ", 0, 2)
        if choice == 0:
            print("感谢使用，再见！")
            break
        elif choice == 1:
            user = login_menu()
            if user:
                if user.get("role") == "admin":
                    admin_menu(user["username"])
                else:
                    student_menu(user["username"])
        elif choice == 2:
            register_menu()
