"""
自动化测试脚本 - 验证校园社团活动管理系统的核心功能
"""

import os
import json
import sys
from datetime import datetime, timedelta

# 清理数据文件进行全新测试
if os.path.exists("club_data.json"):
    os.remove("club_data.json")
    print("已清理旧数据文件")

# 导入测试模块
from data_manage import (
    init_data_file,
    migrate_old_data,
    check_deadline_format,
    update_activity_status,
    add_activity,
    find_activity,
    get_all_activities
)
from activity_core import (
    add_new_activity,
    edit_exist_activity,
    set_activity_deadline,
    filter_activities,
    apply_for_activity,
    get_activity_status,
    get_all_activity_list
)
from user_core import (
    register_user,
    login_user,
    check_user_apply
)


def test_data_manage():
    """测试数据管理模块"""
    print("\n" + "="*50)
    print("测试数据管理模块")
    print("="*50)
    
    # 测试初始化
    assert init_data_file(), "数据文件初始化失败"
    print("✓ 数据文件初始化成功")
    
    # 测试截止时间格式校验
    assert check_deadline_format("2025-12-31 18:00") == True, "正确格式应通过"
    assert check_deadline_format("2025/12/31 18:00") == False, "错误格式应失败"
    assert check_deadline_format("2025-13-31 18:00") == False, "无效日期应失败"
    assert check_deadline_format("") == False, "空字符串应失败"
    print("✓ 截止时间格式校验功能正常")
    
    # 测试状态更新（使用未来日期）
    future_date = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d %H:%M")
    future_date_full = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d %H:%M")
    past_date = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
    
    test_activities = [
        {"id": 1, "name": "测试活动1", "event_time": future_date_full, "max_count": 10, "current_count": 5, "deadline": future_date},
        {"id": 2, "name": "测试活动2", "event_time": future_date_full, "max_count": 10, "current_count": 10, "deadline": future_date},
        {"id": 3, "name": "测试活动3", "event_time": "2025-01-01 14:00", "max_count": 10, "current_count": 5, "deadline": past_date},  # 已截止
    ]
    
    updated = update_activity_status(test_activities)
    assert updated[0]["status"] == "未截止/未满", f"截止时间未到且未满，实际状态: {updated[0]['status']}"
    assert updated[1]["status"] == "未截止/已满", f"截止时间未到但已满，实际状态: {updated[1]['status']}"
    assert updated[2]["status"] == "已截止", f"截止时间已过，实际状态: {updated[2]['status']}"
    print("✓ 活动状态自动更新功能正常")
    
    # 测试旧数据迁移
    success, msg = migrate_old_data()
    assert success, f"数据迁移失败: {msg}"
    print(f"✓ 数据迁移: {msg}")
    
    print("\n数据管理模块测试通过！")


def test_user_core():
    """测试用户核心模块"""
    print("\n" + "="*50)
    print("测试用户核心模块")
    print("="*50)
    
    # 测试注册
    success, msg = register_user("admin1", "123456", "admin")
    assert success, f"管理员注册失败: {msg}"
    print("✓ 管理员注册成功")
    
    success, msg = register_user("student1", "123456", "student")
    assert success, f"学生注册失败: {msg}"
    print("✓ 学生注册成功")
    
    # 测试重复注册
    success, msg = register_user("admin1", "123456", "admin")
    assert not success, "重复注册应失败"
    print("✓ 重复注册校验正常")
    
    # 测试登录
    success, user = login_user("admin1", "123456")
    assert success, f"登录失败: {user}"
    assert user["role"] == "admin", "角色应为admin"
    print("✓ 管理员登录成功")
    
    success, user = login_user("student1", "123456")
    assert success, f"登录失败: {user}"
    assert user["role"] == "student", "角色应为student"
    print("✓ 学生登录成功")
    
    # 测试错误密码
    success, msg = login_user("admin1", "wrongpass")
    assert not success, "错误密码应失败"
    print("✓ 密码校验正常")
    
    print("\n用户核心模块测试通过！")


def test_activity_core():
    """测试活动核心模块"""
    print("\n" + "="*50)
    print("测试活动核心模块")
    print("="*50)
    
    # 测试添加活动（带截止时间）
    future_time = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d %H:%M")
    deadline_time = (datetime.now() + timedelta(days=29)).strftime("%Y-%m-%d %H:%M")
    
    success, msg = add_new_activity(
        "篮球比赛", "校园篮球友谊赛", future_time, "体育馆", 20, deadline_time
    )
    assert success, f"添加活动失败: {msg}"
    print("✓ 添加活动成功（带截止时间）")
    
    # 测试截止时间格式错误
    success, msg = add_new_activity(
        "测试活动", "测试", future_time, "教室", 10, "2025/12/31 18:00"
    )
    assert not success, "错误格式应失败"
    print("✓ 截止时间格式校验正常")
    
    # 测试截止时间早于当前时间
    past_time = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
    success, msg = add_new_activity(
        "测试活动", "测试", future_time, "教室", 10, past_time
    )
    assert not success, "早于当前时间应失败"
    print("✓ 截止时间早于当前时间校验正常")
    
    # 测试截止时间晚于举办时间
    late_deadline = (datetime.now() + timedelta(days=31)).strftime("%Y-%m-%d %H:%M")
    success, msg = add_new_activity(
        "测试活动", "测试", future_time, "教室", 10, late_deadline
    )
    assert not success, "晚于举办时间应失败"
    print("✓ 截止时间晚于举办时间校验正常")
    
    # 测试获取所有活动
    success, activities = get_all_activity_list()
    assert success, f"获取活动列表失败: {activities}"
    assert len(activities) >= 1, "应至少有一个活动"
    print(f"✓ 获取活动列表成功，共 {len(activities)} 个活动")
    
    # 测试设置截止时间
    if activities:
        activity_id = activities[0]["id"]
        new_deadline = (datetime.now() + timedelta(days=28)).strftime("%Y-%m-%d %H:%M")
        success, msg = set_activity_deadline(activity_id, new_deadline)
        assert success, f"设置截止时间失败: {msg}"
        print("✓ 修改截止时间成功")
    
    # 测试筛选功能
    success, filtered = filter_activities({"status": "未截止/未满"})
    assert success, f"筛选失败: {filtered}"
    print(f"✓ 按状态筛选成功，找到 {len(filtered)} 个活动")
    
    success, filtered = filter_activities({"time_order": "asc"})
    assert success, f"排序失败: {filtered}"
    print("✓ 按时间排序成功")
    
    success, filtered = filter_activities({"keyword": "篮球"})
    assert success, f"关键词搜索失败: {filtered}"
    print(f"✓ 关键词搜索成功，找到 {len(filtered)} 个活动")
    
    print("\n活动核心模块测试通过！")


def test_apply_flow():
    """测试报名流程"""
    print("\n" + "="*50)
    print("测试报名流程")
    print("="*50)
    
    # 先添加一个可报名的活动
    future_time = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d %H:%M")
    deadline_time = (datetime.now() + timedelta(days=29)).strftime("%Y-%m-%d %H:%M")
    
    success, msg = add_new_activity(
        "编程讲座", "Python编程入门讲座", future_time, "计算机楼301", 50, deadline_time
    )
    assert success, f"添加活动失败: {msg}"
    
    # 获取活动ID
    success, activities = get_all_activity_list()
    activity_id = None
    for act in activities:
        if act["name"] == "编程讲座":
            activity_id = act["id"]
            break
    
    assert activity_id is not None, "未找到测试活动"
    
    # 测试报名检查
    success, msg = check_user_apply("student1", activity_id)
    assert success, f"报名检查失败: {msg}"
    print("✓ 报名检查通过")
    
    # 测试报名
    success, msg = apply_for_activity(activity_id, "student1")
    assert success, f"报名失败: {msg}"
    print("✓ 报名成功")
    
    # 测试重复报名
    success, msg = apply_for_activity(activity_id, "student1")
    assert not success, "重复报名应失败"
    print("✓ 重复报名校验正常")
    
    # 测试获取活动状态
    success, status = get_activity_status(activity_id)
    assert success, f"获取状态失败: {status}"
    print(f"✓ 活动状态: {status}")
    
    print("\n报名流程测试通过！")


def test_data_persistence():
    """测试数据持久化"""
    print("\n" + "="*50)
    print("测试数据持久化")
    print("="*50)
    
    # 检查数据文件是否存在
    assert os.path.exists("club_data.json"), "数据文件不存在"
    print("✓ 数据文件存在")
    
    # 读取数据文件
    with open("club_data.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    
    # 验证数据结构
    assert "users" in data, "缺少users字段"
    assert "activities" in data, "缺少activities字段"
    print("✓ 数据结构正确")
    
    # 验证活动数据包含新字段
    for activity in data["activities"]:
        assert "deadline" in activity, f"活动 {activity.get('id')} 缺少deadline字段"
        assert "status" in activity, f"活动 {activity.get('id')} 缺少status字段"
    print("✓ 所有活动都包含deadline和status字段")
    
    print("\n数据持久化测试通过！")


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*50)
    print("开始自动化测试")
    print("="*50)
    
    try:
        test_data_manage()
        test_user_core()
        test_activity_core()
        test_apply_flow()
        test_data_persistence()
        
        print("\n" + "="*50)
        print("所有测试通过！")
        print("="*50)
        return True
    except AssertionError as e:
        print(f"\n测试失败: {e}")
        return False
    except Exception as e:
        print(f"\n测试出错: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
