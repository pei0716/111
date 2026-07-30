import requests
import sys

def test_upload():
    print("=" * 50)
    print("测试文件上传API")
    print("=" * 50)
    
    # 测试文件路径
    test_file_path = input("请输入测试PDF文件路径: ").strip()
    
    if not test_file_path:
        print("未提供文件路径，创建测试文件...")
        test_file_path = "test.pdf"
        with open(test_file_path, "wb") as f:
            f.write(b"%PDF-1.4 test content")
    
    # 上传参数
    file_type = "检验单"
    
    print(f"\n文件路径: {test_file_path}")
    print(f"文件类型: {file_type}")
    print(f"API地址: http://localhost:8000/api/v1/files/upload")
    
    try:
        with open(test_file_path, "rb") as f:
            files = {"file": (test_file_path, f, "application/pdf")}
            data = {"file_type": file_type}
            
            print("\n发送请求...")
            response = requests.post(
                "http://localhost:8000/api/v1/files/upload",
                files=files,
                data=data
            )
            
            print(f"\n状态码: {response.status_code}")
            print(f"响应头: {dict(response.headers)}")
            
            try:
                response_json = response.json()
                print(f"\n响应内容:")
                import json
                print(json.dumps(response_json, indent=2, ensure_ascii=False))
            except:
                print(f"\n响应文本: {response.text}")
            
            if response.status_code == 200:
                print("\n✅ 上传成功！")
            else:
                print(f"\n❌ 上传失败: {response.status_code}")
    
    except FileNotFoundError:
        print(f"\n❌ 文件不存在: {test_file_path}")
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")

def test_list():
    print("\n" + "=" * 50)
    print("测试文件列表API")
    print("=" * 50)
    
    try:
        response = requests.get("http://localhost:8000/api/v1/files/list")
        
        print(f"\n状态码: {response.status_code}")
        
        try:
            response_json = response.json()
            print(f"\n响应内容:")
            import json
            print(json.dumps(response_json, indent=2, ensure_ascii=False))
        except:
            print(f"\n响应文本: {response.text}")
    
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")

if __name__ == "__main__":
    print("\n麻醉科围术期智能辅助决策系统 - API测试工具\n")
    
    while True:
        print("\n选择测试:")
        print("1. 测试文件上传")
        print("2. 测试文件列表")
        print("3. 退出")
        
        choice = input("\n请输入选项 (1-3): ").strip()
        
        if choice == "1":
            test_upload()
        elif choice == "2":
            test_list()
        elif choice == "3":
            print("\n退出测试工具")
            break
        else:
            print("\n无效选项，请重新选择")