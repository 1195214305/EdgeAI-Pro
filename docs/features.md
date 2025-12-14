# 功能对照表（120 项）

按功能编号 → 实现文件 → Prompt key（config/prompts.py）。

## 智能文档处理（1-15）
- 1 PDF 智能解析 → modules/document/pdf_parser.py | prompt: pdf_parse
- 2 Word 文档分析 → modules/document/doc_analyzer.py | prompt: word_analyze
- 3 图片 OCR 识别 → modules/document/ocr_engine.py | prompt: ocr_extract
- 4 手写体识别 → modules/document/ocr_engine.py | prompt: handwriting_ocr
- 5 表格智能提取 → modules/document/pdf_parser.py | prompt: table_extract
- 6 发票票据识别 → modules/document/invoice_reader.py | prompt: invoice_read
- 7 证件识别系统 → modules/document/id_card_reader.py | prompt: id_card_read
- 8 名片识别管理 → modules/document/id_card_reader.py | prompt: business_card_read
- 9 文档智能摘要 → modules/document/doc_analyzer.py | prompt: doc_summary
- 10 多文档对比分析 → modules/document/doc_comparator.py | prompt: doc_compare
- 11 智能文档生成 → modules/document/doc_generator.py | prompt: doc_generate
- 12 文档格式转换 → modules/document/doc_generator.py | prompt: doc_convert
- 13 文档智能排版 → modules/document/doc_generator.py | prompt: doc_format
- 14 智能纠错润色 → modules/document/doc_analyzer.py | prompt: doc_polish
- 15 多语言翻译 → modules/document/doc_translator.py | prompt: translate

## 智能办公助手（16-33）
- 16 邮件智能撰写 → modules/office/email_assistant.py | prompt: email_write
- 17 邮件回复建议 → modules/office/email_assistant.py | prompt: email_reply
- 18 邮件分类整理 → modules/office/email_assistant.py | prompt: email_classify
- 19 会议纪要生成 → modules/office/meeting_notes.py | prompt: meeting_notes
- 20 日程智能规划 → modules/office/schedule_planner.py | prompt: schedule_plan
- 21 Excel 数据分析 → modules/office/data_analyzer.py | prompt: excel_analyze
- 22 图表智能生成 → modules/office/chart_generator.py | prompt: chart_suggest
- 23 财务报表分析 → modules/office/data_analyzer.py | prompt: financial_analyze
- 24 销售数据分析 → modules/office/data_analyzer.py | prompt: sales_analyze
- 25 数据清洗工具 → modules/office/data_analyzer.py | prompt: data_clean
- 26 数据透视分析 → modules/office/data_analyzer.py | prompt: data_pivot
- 27 项目计划生成 → modules/office/project_manager.py | prompt: project_plan
- 28 任务分解助手 → modules/office/task_decomposer.py | prompt: task_decompose
- 29 风险预警分析 → modules/office/project_manager.py | prompt: risk_analysis
- 30 进度跟踪报告 → modules/office/project_manager.py | prompt: progress_report
- 31 资源调度优化 → modules/office/project_manager.py | prompt: resource_schedule
- 32 团队协作分析 → modules/office/project_manager.py | prompt: team_analysis
- 33 智能会议安排 → modules/office/schedule_planner.py | prompt: meeting_schedule

## 智能学习助手（34-48）
- 34 智能答疑解惑 → modules/learning/qa_tutor.py | prompt: qa_tutor
- 35 知识点讲解 → modules/learning/knowledge_explainer.py | prompt: knowledge_explain
- 36 错题分析系统 → modules/learning/error_analyzer.py | prompt: error_analyze
- 37 学习计划制定 → modules/learning/study_planner.py | prompt: study_plan
- 38 记忆曲线管理 → modules/learning/study_planner.py | prompt: memory_schedule
- 39 智能出题系统 → modules/learning/quiz_generator.py | prompt: quiz_generate
- 40 模拟考试系统 → modules/learning/quiz_generator.py | prompt: exam_simulate
- 41 作文批改系统 → modules/learning/essay_reviewer.py | prompt: essay_review
- 42 口语练习系统 → modules/learning/qa_tutor.py | prompt: speaking_practice
- 43 阅读理解训练 → modules/learning/qa_tutor.py | prompt: reading_comprehension
- 44 笔记智能整理 → modules/learning/note_organizer.py | prompt: note_organize
- 45 思维导图生成 → modules/learning/mindmap_generator.py | prompt: mindmap_generate
- 46 知识关联发现 → modules/learning/knowledge_explainer.py | prompt: knowledge_link
- 47 快速复习卡片 → modules/learning/note_organizer.py | prompt: flashcard_generate
- 48 学习进度追踪 → modules/learning/study_planner.py | prompt: progress_track

## 智能创作中心（49-64）
- 49 文章写作助手 → modules/creative/article_writer.py | prompt: article_write
- 50 文案创作工具 → modules/creative/copywriting.py | prompt: copywriting
- 51 剧本创作助手 → modules/creative/script_writer.py | prompt: script_write
- 52 诗词创作系统 → modules/creative/poetry_creator.py | prompt: poetry_create
- 53 小说写作助手 → modules/creative/article_writer.py | prompt: novel_write
- 54 演讲稿生成器 → modules/creative/article_writer.py | prompt: speech_write
- 55 图片描述生成 → modules/creative/copywriting.py | prompt: image_describe
- 56 视频脚本生成 → modules/creative/script_writer.py | prompt: video_script
- 57 播客文稿生成 → modules/creative/script_writer.py | prompt: podcast_script
- 58 PPT 大纲生成 → modules/creative/ppt_outline.py | prompt: ppt_outline
- 59 海报文案设计 → modules/creative/copywriting.py | prompt: poster_copy
- 60 社交媒体内容 → modules/creative/social_media.py | prompt: social_media
- 61 头脑风暴助手 → modules/creative/brainstorm.py | prompt: brainstorm
- 62 起名取名系统 → modules/creative/brainstorm.py | prompt: naming
- 63 故事情节生成 → modules/creative/script_writer.py | prompt: plot_generate
- 64 角色设定生成 → modules/creative/script_writer.py | prompt: character_create

## 智能生活助手（65-78）
- 65 健康数据分析 → modules/life/health_advisor.py | prompt: health_analyze
- 66 饮食规划助手 → modules/life/diet_planner.py | prompt: diet_plan
- 67 运动计划生成 → modules/life/fitness_coach.py | prompt: fitness_plan
- 68 睡眠分析建议 → modules/life/health_advisor.py | prompt: sleep_analyze
- 69 用药提醒管理 → modules/life/health_advisor.py | prompt: medication_remind
- 70 心理健康助手 → modules/life/health_advisor.py | prompt: mental_health
- 71 食谱推荐系统 → modules/life/recipe_recommender.py | prompt: recipe_recommend
- 72 购物清单生成 → modules/life/recipe_recommender.py | prompt: shopping_list
- 73 家庭预算管理 → modules/life/budget_manager.py | prompt: budget_manage
- 74 家居维护提醒 → modules/life/budget_manager.py | prompt: home_maintenance
- 75 出行规划助手 → modules/life/travel_planner.py | prompt: travel_plan
- 76 礼物推荐系统 → modules/life/travel_planner.py | prompt: gift_recommend
- 77 家庭活动策划 → modules/life/travel_planner.py | prompt: event_plan
- 78 宠物护理助手 → modules/life/pet_care.py | prompt: pet_care

## 专业行业应用（79-96）
- 79 合同审核助手 → modules/professional/legal/contract_reviewer.py | prompt: contract_review
- 80 法律文书生成 → modules/professional/legal/legal_doc_generator.py | prompt: legal_document
- 81 案例检索分析 → modules/professional/legal/case_analyzer.py | prompt: case_analyze
- 82 法规查询系统 → modules/professional/legal/case_analyzer.py | prompt: law_query
- 83 财报智能分析 → modules/professional/finance/financial_analyzer.py | prompt: financial_report
- 84 风险评估系统 → modules/professional/finance/risk_assessor.py | prompt: risk_assess
- 85 投资策略建议 → modules/professional/finance/investment_advisor.py | prompt: investment_advice
- 86 金融文档处理 → modules/professional/finance/financial_analyzer.py | prompt: finance_document
- 87 病历分析助手 → modules/professional/medical/medical_record_analyzer.py | prompt: medical_record
- 88 医学文献阅读 → modules/professional/medical/medical_record_analyzer.py | prompt: medical_literature
- 89 医学影像辅助 → modules/professional/medical/health_report_reader.py | prompt: medical_image
- 90 药物信息查询 → modules/professional/medical/drug_info.py | prompt: drug_info
- 91 课程设计助手 → modules/professional/education/course_designer.py | prompt: course_design
- 92 教案生成系统 → modules/professional/education/lesson_planner.py | prompt: lesson_plan
- 93 试卷生成系统 → modules/professional/education/exam_generator.py | prompt: exam_paper
- 94 学情分析报告 → modules/professional/education/course_designer.py | prompt: student_analysis
- 95 代码审查助手 → modules/professional/developer/code_reviewer.py | prompt: code_review
- 96 技术文档生成 → modules/professional/developer/tech_doc_generator.py | prompt: tech_document

## 图像视觉处理（97-108）
- 97 物体识别系统 → modules/vision/object_detector.py | prompt: object_detect
- 98 人脸检测分析 → modules/vision/face_analyzer.py | prompt: face_analyze
- 99 图像质量评估 → modules/vision/image_quality.py | prompt: image_quality
- 100 图像内容审核 → modules/vision/image_quality.py | prompt: content_moderate
- 101 图像相似度比对 → modules/vision/image_quality.py | prompt: image_similarity
- 102 图像标签生成 → modules/vision/image_tagger.py | prompt: image_tag
- 103 图像智能裁剪 → modules/vision/image_quality.py | prompt: smart_crop
- 104 图像背景分析 → modules/vision/object_detector.py | prompt: background_analyze
- 105 图像文字提取 → modules/document/ocr_engine.py | prompt: image_text_extract
- 106 截图内容分析 → modules/vision/screenshot_analyzer.py | prompt: screenshot_analyze
- 107 产品图片分析 → modules/vision/object_detector.py | prompt: product_image
- 108 图表图像解读 → modules/vision/chart_reader.py | prompt: chart_interpret

## 智能问答与对话（109-120）
- 109 知识问答系统 → modules/chat/knowledge_qa.py | prompt: knowledge_qa
- 110 百科全书模式 → modules/chat/knowledge_qa.py | prompt: encyclopedia
- 111 常识推理问答 → modules/chat/knowledge_qa.py | prompt: commonsense
- 112 多轮对话理解 → modules/chat/multi_turn_chat.py | prompt: multi_turn
- 113 技术咨询助手 → modules/chat/knowledge_qa.py | prompt: tech_consult
- 114 职业规划顾问 → modules/chat/knowledge_qa.py | prompt: career_advice
- 115 创业指导助手 → modules/chat/knowledge_qa.py | prompt: startup_guide
- 116 投资理财顾问 → modules/chat/knowledge_qa.py | prompt: finance_advice
- 117 实时翻译对话 → modules/chat/translator.py | prompt: realtime_translate
- 118 语言学习对话 → modules/chat/language_tutor.py | prompt: language_learn
- 119 方言理解系统 → modules/chat/translator.py | prompt: dialect_understand
- 120 语言风格转换 → modules/chat/style_converter.py | prompt: style_convert

> 提示词均位于 `config/prompts.py`（键名见上），若自定义 Prompt，可在该文件新增键并在 feature_catalog 中映射。
