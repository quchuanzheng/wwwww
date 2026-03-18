import data_manage
import console_ui

def main():
    print("正在初始化系统...")
    data_manage.init_data()
    data_manage.update_activity_status(data_manage.load_data().get("activities", []))
    print("系统初始化完成！\n")
    console_ui.main_menu()

if __name__ == "__main__":
    main()
