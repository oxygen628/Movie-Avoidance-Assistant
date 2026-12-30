import json

file_path = "D:/qwen_finetune/data/train.jsonl"

with open(file_path, "r", encoding="utf-8") as f:
    lines = f.readlines()

clean_lines = []
error_count = 0

for i, line in enumerate(lines):
    line = line.strip()
    if not line:
        continue  # 跳过空行

    try:
        data = json.loads(line)

        # 如果缺 messages，直接丢弃
        if "messages" not in data or not isinstance(data["messages"], list):
            print(f"❌ 第 {i + 1} 行缺 messages，已丢弃")
            error_count += 1
            continue

        # 检查 messages 里的 role 和 content
        is_valid = True
        for j, msg in enumerate(data["messages"]):
            if "role" not in msg or msg["role"] is None:
                # 尝试自动补全角色
                guess_role = "system" if j == 0 else ("user" if j == 1 else "assistant")
                msg["role"] = guess_role
                print(f"🔧 第 {i + 1} 行自动补全 role 为: {guess_role}")

            if "content" not in msg or msg["content"] is None:
                msg["content"] = ""
                print(f"🔧 第 {i + 1} 行自动补全空 content")

        if is_valid:
            clean_lines.append(json.dumps(data, ensure_ascii=False) + "\n")

    except json.JSONDecodeError as e:
        print(f"❌ 第 {i + 1} 行 JSON 损坏，已丢弃 (错误: {e})")
        error_count += 1

with open(file_path, "w", encoding="utf-8") as f:
    f.writelines(clean_lines)

print(f"\n✅ 修复完成！共处理 {len(lines)} 行，发现 {error_count} 处严重损坏。")
print(f"最终可用的完美数据有 {len(clean_lines)} 条。")