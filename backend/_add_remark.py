# coding: utf-8
PATH = r"C:\Users\hjl\.openclaw\workspace\smart_fitness\backend\ai_planner.py"
ADD = """


def workout_coach_remark(exercise: str, reps: int, duration_s: float, avg_form_score=None,
                          user_context: str = "") -> str:
    \"\"\"调 LLM 生成单次训练点评. 失败 fallback 到规则.\"\"\"
    form_str = f"{avg_form_score:.0f}" if avg_form_score is not None else "未评估"
    prompt = (
        f"你是一个简洁的健身教练. 用户刚完成训练:\\n"
        f"- 动作: {exercise}\\n"
        f"- 次数: {reps}\\n"
        f"- 时长: {int(duration_s)} 秒\\n"
        f"- 平均姿势评分: {form_str} 分\\n"
        + (f"\\n用户档案: {user_context}" if user_context else "")
        + "\\n\\n请用 1-2 句中文 (40 字以内) 点评本次训练表现, 给出鼓励或改进建议. 不要客套话, 不要 emoji."
    )
    messages = [
        {"role": "system", "content": "你是直接的健身教练, 说话简短, 不啰嗦."},
        {"role": "user", "content": prompt},
    ]
    try:
        text = _call_llm(messages, temperature=0.7, max_tokens=120, prefer_fast=True)
        if text: return text.strip()
    except Exception as e:
        log.warning(f"workout_coach_remark LLM fail: {e}")
    # fallback
    if avg_form_score is not None and avg_form_score >= 85:
        return f"姿势漂亮! {exercise} {reps} 个一气呵成, 平均评分 {avg_form_score:.0f} 分, 保持这个节奏."
    elif avg_form_score is not None and avg_form_score >= 70:
        return f"完成了 {reps} 个 {exercise}, 评分 {avg_form_score:.0f} 分还有进步空间, 注意核心收紧."
    elif avg_form_score is not None:
        return f"{reps} 个完成, 但 form 评分只有 {avg_form_score:.0f}, 下次放慢节奏盯准动作要点."
    else:
        return f"完成了 {reps} 个 {exercise}, 用时 {int(duration_s)} 秒, 继续保持."
"""
with open(PATH, "a", encoding="utf-8") as f:
    f.write(ADD)
print("workout_coach_remark added,", len(ADD))
