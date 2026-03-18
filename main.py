"""
校园社团活动管理系统 - 主入口模块

功能说明：
- 程序启动入口，负责初始化数据和启动主循环
- 程序启动时调用 update_activity_status 确保所有活动状态为最新
- 支持管理员和学生两种角色
- 管理员可管理活动、设置报名截止时间
- 学生可查看活动、报名参加活动

模块结构：
- data_manage.py: 数据层，负责数据持久化
- activity_core.py: 活动业务层，处理活动相关逻辑
- user_core.py: 用户业务层，处理用户相关逻辑
- console_ui.py: 交互层，处理用户界面和输入
"""

from data_manage import init_data_file, migrate_old_data, update_activity_status, get_all_activities
from console_ui import (
    show_main_menu,
    handle_login,
    handle_register,
    run_admin_loop,
    run_student_loop,
    get_int_input
)


def initialize_system():
    """
    系统初始化
    
    1. 初始化数据文件
    2. 迁移旧数据（为没有deadline和status的活动添加默认值）
    3. 更新所有活动状态
    
    Returns:
        bool: 初始化是否成功
    """
    print("正在初始化系统...")
    
    # 初始化数据文件
    if not init_data_file():
        print("数据文件初始化失败！")
        return False
    
    # 迁移旧数据
    success, msg = migrate_old_data()
    if not success:
        print(f"数据迁移失败: {msg}")
        return False
    if msg != "无需迁移数据":
        print(msg)
    
    # 更新所有活动状态
    success, activities = get_all_activities()
    if success:
        update_activity_status(activities)
        print("活动状态已更新。")
    
    print("系统初始化完成！")
    return True


def main():
    """
    主函数 - 程序入口
    
    流程：
    1. 系统初始化
    2. 显示主菜单
    3. 处理用户选择（登录/注册/退出）
    4. 根据角色进入对应的功能循环
    """
    # 系统初始化
    if not initialize_system():
        print("系统启动失败，请检查数据文件。")
        return
    
    print("\n欢迎使用校园社团活动管理系统！")
    
    while True:
        show_main_menu()
        choice = get_int_input("请选择操作: ", 0, 2)
        
        if choice == 0:
            print("感谢使用，再见！")
            break
        
        elif choice == 1:
            # 登录
            success, user_info = handle_login()
            if success:
                role = user_info.get("role", "student")
                if role == "admin":
                    run_admin_loop(user_info)
                else:
                    run_student_loop(user_info)
        
        elif choice == 2:
            # 注册
            handle_register()


if __name__ == "__main__":
    main()
