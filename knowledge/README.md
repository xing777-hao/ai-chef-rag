# AI 私厨知识库

## 数据文件

- `recipes/recipes.jsonl`：300 道完整中文菜谱，一行一条。
- `evaluation/recipe_retrieval_eval.jsonl`：100 条检索评测用例。
- `recipes/*.md`：早期演示文档，保留作参考；存在 JSONL 时不会重复入库。

## 数据粒度与主键

粒度是“一行一份完整菜谱”，主键为 `recipe_id`，格式为 `CNR0001`。
Schema 位于 `app/rag/recipe_schema.py`。

## 来源与许可证

300 道菜谱由项目按中国家常烹饪常识进行原创结构化整理，不复制商业菜谱
网站正文，统一采用 CC0-1.0。`review_status=automated_rule_validated` 表示通过
结构和规则校验，不表示经过专业厨师逐道试做。

## 质量规则

- 固定 300 条，菜谱 ID 和标题唯一。
- 每道菜至少 3 种食材、4 个连续步骤。
- 总时间等于准备时间加烹饪时间。
- 同一道菜内食材不能重复。
- 主食材必须出现在制作步骤中。
- 肉类、海鲜、蛋、菌菇等风险食材必须带安全提示。
- 来源、许可证和审核状态不能为空。

## 维护命令

~~~powershell
python -m scripts.generate_recipe_dataset
python -m scripts.build_recipe_index
python -m scripts.evaluate_recipe_retrieval --mode vector
~~~

修改生成规则后必须依次执行以上三条命令，并检查 `reports` 下的质量与评测报告。
