# 通过 Vercel 调用 GPT-5

这是 E1 直接生成基线。你的电脑运行 Python，Vercel AI Gateway 转发请求，上游 Azure 提供原版 GPT-5。无需自己开通 Azure 部署、下载模型或部署网站。Python 部分只使用标准库。

## 1. 注册账号

打开 https://vercel.com/signup ，按页面提示用 GitHub 或邮箱注册并完成验证。个人课程项目选择个人免费账户（Hobby），不需要为此开通 Pro 付费套餐，也不需要导入 Git 仓库或创建网站。

进入控制台，选择你的个人账户或团队，打开 AI Gateway。后续创建 Key、查看额度和日志时，要选择同一个账户/团队。

## 2. 查看免费额度

截至 2026-12-24，官方说明免费层每月提供 5 美元 AI Gateway 额度，GPT-5 模型页列明它属于免费额度可用模型。使用免费额度需要先添加有效支付方式。按控制台引导完成验证后，确认自己账户显示的可用余额及型号权限。

先保持自动充值关闭，确认免费额度后再调用。不要为了获取 Key 开通 Pro 或购买其他套餐；如果账户未获得免费额度、被限制使用该型号或要求购买 credits，先查看提示，不要将本文当作账号已经获得额度的保证。购买 Gateway credits 会转入付费层，月度免费额度不再适用。

官方依据：

- https://vercel.com/docs/ai-gateway/getting-started
- https://vercel.com/docs/ai-gateway/pricing
- https://vercel.com/ai-gateway/models/openai/gpt-5

## 3. 创建 AI Gateway API Key

在 AI Gateway 内找到 API Keys，选择 Create API Key。名称可以用 `analects-lexicon`，选择刚才查看额度的同一个账户/团队。也可从官方入门文档点击 Create API Key dialog 直接进入创建窗口：

https://vercel.com/docs/ai-gateway/getting-started#make-your-first-request

创建后立即复制 Key。完整值只会显示一次；若丢失，可撤销旧 Key 并重新创建。不要把它发进聊天、写进脚本或提交到 GitHub。这里需要的是 AI Gateway Key，不是普通 Vercel 账号访问 Token、OpenAI Key 或 Azure Key。

## 4. 在自己电脑上设置 Key

进入同学这份项目：

```bash
cd /Users/yiwei/Downloads/analects-lexicon-agent-main
```

在这个 zsh 终端运行下面两行。粘贴时屏幕不会显示 Key，也不把它写入命令历史：

```zsh
read -rs 'AI_GATEWAY_API_KEY?粘贴 Vercel AI Gateway Key 后按回车：'
export AI_GATEWAY_API_KEY
```

Key 只保存在当前终端环境里；开新终端需要重新设置。它不会被脚本写入结果文件。

## 5. 检查，再试跑

先查询模型目录。这一步不生成词条：

```bash
python3 scripts/run_vercel_gpt5_direct.py --check
```

可以先停在目录检查，不生成词条。目录列出 GPT-5，不等于你已经有推理额度；如果需要实际验证，明确指定只跑一个字即可：

```bash
python3 scripts/run_vercel_gpt5_direct.py --word 道
```

不需要重跑旧的“道、信”两字试验。脚本无参数运行会停止并提示用法，不会自动跑旧名单。

本次已经在 `data/splits/target_words_expanded.json` 准备了三十个新字，不包含原来的道、信。创建好 Key 后，明确指定该文件运行：

```bash
python3 scripts/run_vercel_gpt5_direct.py --targets data/splits/target_words_expanded.json
```

选词策略、可用于报告的方法说明、三十字入选依据及六十条待人工复核的用法对比，见 `evaluation/expanded30/selection/TARGET_SELECTION.md` 和 `selection_evidence.jsonl`。这些是 AI 辅助初筛材料，不是人工已验证的答案。模型只读取不含释义的目标名单；不读取这些研究者材料。

需要复现名单、频数与章节定位时，运行 `python3 scripts/prepare_expanded_targets.py`。它不调用模型，只重新生成目标表和自动选词材料；人工复核结论请写入正式报告或单独的团队复核文件，不直接改自动生成文件。原有两字目标表、章节划分及评审数据保留。

三个 Qwen 脚本也已支持 `--targets`。比较实验使用同一份目标名单。新的三十字实验建议统一使用 `--num-ctx 16384`，给较多候选预览留出空间；原两字试验不重跑，旧默认设置保留。

```bash
python3 scripts/run_direct.py --targets data/splits/target_words_expanded.json --num-ctx 16384
python3 scripts/run_fixed_retrieval.py --targets data/splits/target_words_expanded.json --num-ctx 16384
python3 scripts/run_agent.py --targets data/splits/target_words_expanded.json --num-ctx 16384 --max-revisions 1
```

上面是三种独立实验的命令，按顺序分别运行即可。新的上下文窗口大小会记录在 config.json 中，报告注明三十字扩展使用的实际设置。生成温度、随机种子、检索规则及一次修订的流程沿用同学版本；当前不增加两次修订实验。

## 输出与比较

每次在 `outputs/gpt5_direct/时间编号/` 另建文件夹，保存：

- `config.json`：目标字、平台、请求型号、目录返回的模型信息、生成参数和目标文件哈希。
- `01_request.json`、`01_response.json` 等：逐字保存完整请求及原始响应；认证请求头和 Key 不会写入请求记录。
- `lexicon.jsonl`：每行一个词条，包括中英文释义、模型返回的型号、token 用量和请求耗时。格式可供现有评分准备脚本读取。

在 Vercel 的 AI Gateway Logs 中，按时间及型号查看实际状态、token 用量和费用。日志可能延迟约 90 秒。这里的费用是使用量，是否从免费余额扣除以账户账单为准。

实验设置：

- 请求型号固定为 `openai/gpt-5`，供应商限定为 `azure`，不配置其他模型替代。若服务下线或限流，请求会失败。
- 与 Qwen 直接生成、原 Azure GPT-5 脚本使用相同的中文 system/user 提示词和词条 JSON Schema。GPT-5 使用 reasoning_effort=low、max_completion_tokens=4096，不传 Qwen 的 temperature 和 seed。
- 只提供目标字和《论语》范围，不提供构建集、开发集、测试集、北师大参考义项或检索工具。脚本只能证明没有给它这些项目文件，不能证明预训练时从未见过《论语》。
- 所有生成词条仍为 `unreviewed`；结构检查不代表词义正确。直接生成没有检索证据，`evidence_passage_ids` 为空。
- 保存的模型名称和目录信息来自服务商，不是独立核验的权重版本；可以在报告中写“GPT-5，通过 Vercel AI Gateway 调用，上游限定 Azure”。

## 常见问题

| 提示 | 先检查什么 |
|---|---|
| 没有设置 AI_GATEWAY_API_KEY | 在运行脚本的同一个终端重新设置 Key |
| HTTP 401/403 | 是否拿了 AI Gateway Key、Key 是否有效、是否属于有额度的账户/团队 |
| HTTP 402 或余额/验证提示 | 是否完成支付方式验证、有可用额度、该型号是否允许使用免费额度 |
| HTTP 429 | 触发限流，等一会再手动试跑单字；不要同时批量运行多个脚本 |
| 模型目录没有 GPT-5，或无可用供应商 | 检查平台模型状态；不要换模型后仍把结果记成原版 GPT-5 |
| 生成没有正常结束、返回空内容或解析失败 | 检查原始响应；reasoning token 也占输出上限，失败调用仍可能计费 |

脚本没有自动重试。重复运行会另建文件夹并重新调用所选目标，可能再次消耗额度。中途出错时，已完成词条和已收到的原始响应仍会保留；看到终端“已完成”才表示整批跑完。

新脚本复用同目录 `run_direct.py` 中的提示词、Schema 和校验函数，移动文件时需要一起保留。Qwen 仍使用原来的本地脚本，Azure 旧脚本也保留用于已有部署；本次使用 Vercel 时运行 `run_vercel_gpt5_direct.py`。

接口依据：

- https://vercel.com/docs/ai-gateway/sdks-and-apis/openai-chat-completions
- https://vercel.com/docs/ai-gateway/models-and-providers/provider-options
