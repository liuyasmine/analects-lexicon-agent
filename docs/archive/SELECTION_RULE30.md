# 明确规则选30字：不使用AI定性判断

本轮采用按构建集章频分组的固定种子随机抽样。算法不调用模型，不阅读英文译文或北师大释义内容，不读取开发集、测试集和模型输出。它只按字形统计和参考义项数量选字。

## 固定规则

1. 输入是原有349章构建集和原始北师大Excel义项表。
2. 统计时排除节号与括号说明，按单字使用OpenCC `t2s`统一简繁。参考词形末尾的数字编号（如为1/为2）去掉后归并；候选义项按不同的“词语ID＋义项ID”计数。
3. 排除已做pilot的道、信；保留构建集至少8个不同章节出现、参考表至少2个候选义项的字，得到73个候选。
4. 按构建集出现章数降序排列；同频按归一化字符的Unicode编码升序排列。前24个为高频组，中间24个为中频组，后25个为低频组。“高低”仅相对于这73个候选。
5. 使用一个 `random.Random(42)`，按高、中、低顺序，每组调用 `sample(group, 10)`。合计30字。最终名单按候选池排序展示，不按抽取次序展示。
6. 同一归并字形有多个原文字形时，模型目标字采用原文中出现章数最多者，同频按Unicode。所有原始字形和参考表词形保留在CSV中。新名单中每个输出原字形本身也至少出现于8章。

整个过程无需AI辅助逐字判断，也没有根据旧名单的得分选择随机种子。**不保证每个入选字在《论语》中实际出现了至少两个不同义项**。应称“30个潜在多用法目标字”，不能把参考表义项数量当作已核查的《论语》义项数。

## 新名单

| 分组 | 入选字 |
|---|---|
| 较高章频组 | 而、君、與、問、知、言、仁、得、下、後 |
| 中等章频组 | 欲、諸、居、德、過、使、非、生、上、師 |
| 较低章频组 | 直、中、將、朝、疾、亡、舉、多、忠、說 |

新旧名单重合12字，新增18字。旧名单、模型结果、道/信pilot及其人工评审均保留，不把旧30字整批结果当作新样本结果。新名单使用 `rule30` 标识。此次仅选字，没有运行任何模型，也没有自动填写释义、核查结论或评分。

## 文件

- `scripts/select_rule30.py`：从原始输入复现候选池和抽样。
- `data/splits/target_words_rule30.json`：新目标名单，不含参考释义。
- `evaluation/rule30/selection/candidates.csv`：完整73字、章频、分组、原始字形和参考词形；`selected=1`为入选，`0`为未抽中。
- `evaluation/rule30/selection/manifest.json`：输入与脚本哈希、种子、软件版本和参考字形映射。
- `evaluation/rule30/selection/METHOD.md`：与本轮实际结果一起生成的方法记录。

CSV保持与同学的格式一致，不额外生成Excel副本。

## 运行与复现

安装项目依赖：

```bash
python3 -m pip install -r requirements.txt
```

当前结果已生成，不必重跑。若要在新目录重现相同名单：

```bash
python3 scripts/select_rule30.py \
  --out evaluation/rule30/selection_reproduced \
  --targets-out data/splits/target_words_rule30_reproduced.json
```

相同输入、软件版本和规则会得到相同候选顺序与名单。脚本拒绝覆盖已有选词记录。不同输入或软件版本应单独记录，不更换种子来获得更好的结果。

后续模型运行统一指定新目标表，例如：

```bash
python3 scripts/run_direct.py --targets data/splits/target_words_rule30.json
python3 scripts/run_fixed_retrieval.py --targets data/splits/target_words_rule30.json
python3 scripts/run_agent.py --targets data/splits/target_words_rule30.json --max-revisions 1
python3 scripts/run_agent.py --targets data/splits/target_words_rule30.json --max-revisions 2
```

选定正式比较的方法和配置后，再单独准备新样本的人工评估材料：

```bash
python3 scripts/prepare_evaluation.py \
  --split test \
  --targets data/splits/target_words_rule30.json \
  --max-per-word 3 --seed 42
```

评估文件将保存在独立的 `evaluation/rule30/test/`，不会覆盖旧的 `expanded30` 或道/信文件。此命令当前没有执行；测试词例不参与选字。后续评分脚本、汇总脚本同样指定新名单，沿用人工0/1/2评分。

## 报告中的准确表述

“本研究在固定构建集中按章统计字形频率，并借助北师大参考表的义项数量形成73个候选字。将候选字按章频排序后分为24、24、25个字的三个组，以固定随机种子42从各组抽取10字，形成30字样本。抽样过程不使用模型语义判断、开发/测试文本或系统成绩。该样本覆盖不同章频水平，其参考多义性尚不能保证在《论语》中全部实现。模型生成与评估均使用独立记录的新名单。”

这条规则是在旧AI定性名单已生成之后制定的修订协议，不能写成项目最初预注册的方法。报告可以把旧名单工作描述为前期探索，明确新样本的制定时间和流程。评价结论限定于这一候选池和抽样方案。
