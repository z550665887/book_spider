#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
from collections import defaultdict

def process_award_data(data):
    """
    处理奖励数据，过滤和提取user_id
    
    参数:
        data: JSON数据列表
    
    返回:
        处理后的user_id及其对应的submitter信息
    """
    # 需要剔除的submitter列表
    excluded_submitters = ["IINUMA KANA", "房砚清", "赵明宇", "焦昱岐"]
    
    # 需要剔除的remark
    excluded_remark = "生图问题补偿"
    
    # 用于存储user_id对应的submitter集合
    user_submitter_map = defaultdict(set)
    
    # 统计信息
    total_count = len(data)
    filtered_count = 0
    
    print("=" * 80)
    print("开始处理数据...")
    print("=" * 80)
    
    for item in data:
        # 检查是否是konpeito类型
        if item.get("award", {}).get("type") != "konpeito":
            continue
        
        # 检查submitter是否在剔除列表中
        submitter = item.get("submitter", "")
        if submitter in excluded_submitters:
            print(f"⚠️  剔除记录 - submitter: {submitter}, awardId: {item.get('awardId')}")
            continue
        
        # 检查remark是否需要剔除
        remark = item.get("remark", "")
        if remark == excluded_remark:
            print(f"⚠️  剔除记录 - remark: {remark}, awardId: {item.get('awardId')}")
            continue
        
        # 提取userIds
        user_ids = item.get("userIds", [])
        for user_id in user_ids:
            user_submitter_map[user_id].add(submitter)
        
        filtered_count += 1
    
    print("\n" + "=" * 80)
    print(f"处理完成！")
    print(f"总记录数: {total_count}")
    print(f"符合条件的记录数: {filtered_count}")
    print(f"去重后的user_id数量: {len(user_submitter_map)}")
    print("=" * 80)
    
    return user_submitter_map


def display_results(user_submitter_map):
    """
    显示处理结果
    
    参数:
        user_submitter_map: user_id到submitter集合的映射
    """
    print("\n" + "=" * 80)
    print("处理结果 - User ID 及其对应的 Submitter")
    print("=" * 80)
    
    # 按user_id排序
    sorted_users = sorted(user_submitter_map.items())
    
    for idx, (user_id, submitters) in enumerate(sorted_users, 1):
        submitter_list = sorted(list(submitters))
        print(f"\n{idx}. User ID: {user_id}")
        print(f"   Submitters: {', '.join(submitter_list)}")
    
    print("\n" + "=" * 80)
    print("所有去重后的 User IDs:")
    print("=" * 80)
    all_user_ids = sorted(user_submitter_map.keys())
    for user_id in all_user_ids:
        print(f"  - {user_id}")
    
    print("\n" + "=" * 80)


def main():
    """主函数"""
    
    # 示例JSON数据
    sample_data = [
        {
            "status": 1,
            "taskType": 0,
            "awardId": "b1082e14d1ec4250b533b6eaf8556feb",
            "award": {
                "id": "konpeito_default",
                "type": "konpeito"
            },
            "number": 1,
            "userIds": [
                "G10191330"
            ],
            "startTime": 1741171463958,
            "expireTime": 1741174961628,
            "remark": "1",
            "buttonText": "+1",
            "content": "测试",
            "submitter": "王杨杨"
        },
        {
            "status": 1,
            "taskType": 0,
            "awardId": "50eec795f50f4d789b683990ddd9ef4d",
            "award": {
                "id": "konpeito_default",
                "type": "konpeito"
            },
            "number": 100,
            "userIds": [
                "G10191330"
            ],
            "startTime": 1741171361486,
            "expireTime": 1741172400628,
            "remark": "1",
            "buttonText": "+100",
            "content": "测试",
            "submitter": "王杨杨"
        }
    ]
    
    print("\n使用方法:")
    print("-" * 80)
    print("方法1: 使用示例数据运行")
    print("       python process_award_data.py")
    print("\n方法2: 从JSON文件读取")
    print("       修改代码中的 json_file 变量指向你的JSON文件")
    print("-" * 80)
    
    # 如果你有JSON文件，可以取消下面的注释并使用
    # json_file = "your_data.json"
    # try:
    #     with open(json_file, 'r', encoding='utf-8') as f:
    #         data = json.load(f)
    # except FileNotFoundError:
    #     print(f"错误: 找不到文件 {json_file}")
    #     return
    # except json.JSONDecodeError as e:
    #     print(f"错误: JSON解析失败 - {e}")
    #     return
    
    # 使用示例数据
    data = sample_data
    
    # 处理数据
    user_submitter_map = process_award_data(data)
    
    # 显示结果
    display_results(user_submitter_map)
    
    # 可选: 导出结果到JSON文件
    output = {
        "total_users": len(user_submitter_map),
        "users": {
            user_id: list(submitters) 
            for user_id, submitters in user_submitter_map.items()
        }
    }
    
    output_file = "processed_users.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ 结果已导出到: {output_file}")


if __name__ == "__main__":
    main()
