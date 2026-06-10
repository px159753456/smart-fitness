# coding: utf-8
PATH = r"C:\Users\hjl\.openclaw\workspace\smart_fitness\backend\main_v2_extra.py"
data = open(PATH, "r", encoding="utf-8").read()
OLD = """    # 教练点评 (规则模板, 未来可换 LLM)
    if avg_form is not None and avg_form >= 85:
        remark = f"姿势漂亮! {exercise} {reps} 个一气呵成, 平均评分 {avg_form:.0f} 分, 保持这个节奏."
    elif avg_form is not None and avg_form >= 70:
        remark = f"完成了 {reps} 个 {exercise}, 评分 {avg_form:.0f} 分还有进步空间, 注意核心收紧."
    elif avg_form is not None:
        remark = f"{reps} 个完成, 但 form 评分只有 {avg_form:.0f}, 下次放慢节奏盯准动作要点."
    else:
        remark = f"完成了 {reps} 个 {exercise}, 用时 {int(duration_s)} 秒, 继续保持." """.rstrip()
NEW = """    # 教练点评: 优先 LLM (workout_coach_remark 内部已含规则 fallback)
    try:
        import ai_planner
        remark = ai_planner.workout_coach_remark(exercise, reps, duration_s, avg_form)
    except Exception as e:
        log.warning(f"workout_coach_remark fallback: {e}")
        remark = None
    if not remark:
        if avg_form is not None and avg_form >= 85:
            remark = f"姿势漂亮! {exercise} {reps} 个一气呵成, 平均评分 {avg_form:.0f} 分, 保持这个节奏."
        elif avg_form is not None and avg_form >= 70:
            remark = f"完成了 {reps} 个 {exercise}, 评分 {avg_form:.0f} 分还有进步空间, 注意核心收紧."
        elif avg_form is not None:
            remark = f"{reps} 个完成, 但 form 评分只有 {avg_form:.0f}, 下次放慢节奏盯准动作要点."
        else:
            remark = f"完成了 {reps} 个 {exercise}, 用时 {int(duration_s)} 秒, 继续保持." """.rstrip()
print("found:", OLD in data)
data = data.replace(OLD, NEW, 1)
open(PATH, "w", encoding="utf-8").write(data)
print("replaced")
