"""
EdgeAI Pro - 智能任务编排引擎 (AI Agent Workflow)

核心功能：
1. 自然语言任务理解 - 理解用户复杂任务描述
2. 任务自动分解 - 将复杂任务拆解为子任务序列
3. 功能模块映射 - 将子任务映射到120个功能模块
4. 智能执行编排 - 按依赖关系串联执行
5. 结果聚合输出 - 汇总各步骤结果

创新点：
- ReAct (Reasoning + Acting) 推理框架
- 动态任务规划与重规划能力
- 上下文感知的功能选择
- 流水线执行优化
"""

from __future__ import annotations

import json
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, Generator, List, Optional, Tuple

from PIL import Image


class TaskStatus(Enum):
    """任务状态枚举"""
    PENDING = "pending"          # 待执行
    RUNNING = "running"          # 执行中
    COMPLETED = "completed"      # 已完成
    FAILED = "failed"            # 失败
    SKIPPED = "skipped"          # 跳过
    CANCELLED = "cancelled"      # 取消


class StepType(Enum):
    """步骤类型"""
    FEATURE = "feature"          # 调用功能模块
    CONDITION = "condition"      # 条件判断
    LOOP = "loop"                # 循环
    PARALLEL = "parallel"        # 并行执行
    AGGREGATE = "aggregate"      # 结果聚合
    TRANSFORM = "transform"      # 数据转换


@dataclass
class TaskStep:
    """任务步骤"""
    id: str
    name: str
    description: str
    step_type: StepType = StepType.FEATURE
    feature_key: Optional[str] = None       # 关联的功能模块
    dependencies: List[str] = field(default_factory=list)  # 依赖的步骤ID
    params: Dict[str, Any] = field(default_factory=dict)
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[Any] = None
    error: Optional[str] = None
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    retry_count: int = 0
    max_retries: int = 2

    @property
    def duration(self) -> Optional[float]:
        if self.start_time and self.end_time:
            return self.end_time - self.start_time
        return None


@dataclass
class TaskPlan:
    """任务执行计划"""
    id: str
    user_query: str                         # 用户原始请求
    goal: str                               # 解析后的目标
    steps: List[TaskStep] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)  # 执行上下文
    status: TaskStatus = TaskStatus.PENDING
    created_at: float = field(default_factory=time.time)
    completed_at: Optional[float] = None
    final_result: Optional[str] = None

    def get_step(self, step_id: str) -> Optional[TaskStep]:
        for step in self.steps:
            if step.id == step_id:
                return step
        return None

    def get_ready_steps(self) -> List[TaskStep]:
        """获取可以执行的步骤（依赖已满足）"""
        ready = []
        completed_ids = {s.id for s in self.steps if s.status == TaskStatus.COMPLETED}
        for step in self.steps:
            if step.status == TaskStatus.PENDING:
                if all(dep in completed_ids for dep in step.dependencies):
                    ready.append(step)
        return ready

    def is_complete(self) -> bool:
        return all(s.status in (TaskStatus.COMPLETED, TaskStatus.SKIPPED) for s in self.steps)

    def has_failed(self) -> bool:
        return any(s.status == TaskStatus.FAILED for s in self.steps)


# 功能模块关键词映射（用于任务理解）
FEATURE_KEYWORDS: Dict[str, List[str]] = {
    # 文档处理
    "pdf_parse": ["pdf", "解析pdf", "读取pdf", "pdf文档"],
    "word_analysis": ["word", "docx", "word文档", "分析word"],
    "ocr_recognition": ["ocr", "文字识别", "图片文字", "识别文字"],
    "handwriting_ocr": ["手写", "手写体", "手写识别"],
    "table_extraction": ["表格", "提取表格", "表格识别"],
    "invoice_recognition": ["发票", "票据", "报销"],
    "id_card_recognition": ["身份证", "证件", "驾照", "护照"],
    "business_card_ocr": ["名片", "名片识别"],
    "document_summary": ["摘要", "总结", "概括", "提炼"],
    "document_comparison": ["对比", "比较", "差异", "版本对比"],
    "document_generation": ["生成文档", "写文档", "创建文档"],
    "format_conversion": ["格式转换", "转换格式", "转pdf", "转word"],
    "document_layout": ["排版", "格式化", "美化文档"],
    "proofreading": ["纠错", "润色", "校对", "语法检查"],
    "translation": ["翻译", "translate", "英译中", "中译英"],

    # 办公助手
    "email_writing": ["写邮件", "邮件撰写", "发邮件"],
    "email_reply": ["回复邮件", "邮件回复"],
    "email_classification": ["邮件分类", "整理邮件"],
    "meeting_minutes": ["会议纪要", "会议记录", "整理会议"],
    "schedule_planning": ["日程", "安排时间", "时间规划"],
    "excel_analysis": ["excel", "分析数据", "表格分析"],
    "chart_generation": ["图表", "生成图表", "数据可视化"],
    "financial_analysis": ["财务分析", "财报", "财务报表"],
    "sales_analysis": ["销售分析", "销售数据", "业绩分析"],
    "data_cleaning": ["数据清洗", "清理数据", "修复数据"],
    "pivot_analysis": ["透视分析", "数据透视", "多维分析"],
    "project_planning": ["项目计划", "甘特图", "项目规划"],
    "task_decomposition": ["任务分解", "拆解任务", "分解任务"],
    "risk_analysis": ["风险分析", "风险预警", "风险评估"],
    "progress_report": ["进度报告", "项目进度", "进度汇报"],
    "resource_optimization": ["资源调度", "资源优化", "资源分配"],
    "team_analysis": ["团队分析", "协作分析", "团队效率"],
    "meeting_scheduling": ["会议安排", "约会议", "安排会议"],

    # 学习助手
    "qa_tutoring": ["答疑", "解答问题", "学习辅导"],
    "concept_explanation": ["讲解", "解释概念", "知识点"],
    "error_analysis": ["错题分析", "错题", "错误分析"],
    "study_planning": ["学习计划", "复习计划", "学习规划"],
    "memory_management": ["记忆", "复习", "遗忘曲线"],
    "question_generation": ["出题", "生成题目", "练习题"],
    "mock_exam": ["模拟考试", "考试", "测验"],
    "essay_review": ["作文批改", "批改作文", "作文评分"],
    "oral_practice": ["口语练习", "口语", "发音练习"],
    "reading_comprehension": ["阅读理解", "阅读练习", "阅读训练"],
    "note_organization": ["整理笔记", "笔记管理", "笔记整理"],
    "mindmap_generation": ["思维导图", "脑图", "知识图谱"],
    "knowledge_linking": ["知识关联", "关联知识", "知识网络"],
    "flashcard_generation": ["复习卡片", "闪卡", "记忆卡"],
    "learning_tracking": ["学习进度", "学习追踪", "进度跟踪"],

    # 创作中心
    "article_writing": ["写文章", "文章创作", "撰写文章"],
    "copywriting": ["文案", "广告语", "营销文案"],
    "script_writing": ["剧本", "写剧本", "剧本创作"],
    "poetry_creation": ["诗词", "写诗", "作诗"],
    "novel_writing": ["小说", "写小说", "小说创作"],
    "speech_writing": ["演讲稿", "写演讲", "演讲"],
    "image_description": ["图片描述", "描述图片", "看图说话"],
    "video_script": ["视频脚本", "拍摄脚本", "短视频"],
    "podcast_script": ["播客文稿", "音频脚本", "播客"],
    "ppt_outline": ["ppt大纲", "演示文稿", "ppt"],
    "poster_copywriting": ["海报文案", "海报", "宣传文案"],
    "social_media_content": ["社交媒体", "朋友圈", "微博文案"],
    "brainstorming": ["头脑风暴", "创意", "点子"],
    "naming": ["起名", "取名", "命名"],
    "plot_generation": ["情节", "故事情节", "剧情"],
    "character_creation": ["角色设定", "人物设定", "角色"],

    # 生活助手
    "health_analysis": ["健康分析", "体检报告", "健康数据"],
    "diet_planning": ["饮食规划", "饮食计划", "营养"],
    "exercise_planning": ["运动计划", "健身计划", "锻炼"],
    "sleep_analysis": ["睡眠分析", "睡眠", "睡眠质量"],
    "medication_reminder": ["用药提醒", "吃药", "药物"],
    "mental_health": ["心理健康", "情绪", "压力管理"],
    "recipe_recommendation": ["食谱", "菜谱", "做菜"],
    "shopping_list": ["购物清单", "购物", "买什么"],
    "budget_management": ["预算管理", "家庭预算", "消费"],
    "home_maintenance": ["家居维护", "家电保养", "维修提醒"],
    "travel_planning": ["旅行规划", "出行计划", "旅游攻略"],
    "gift_recommendation": ["礼物推荐", "送礼", "礼物"],
    "family_activity": ["家庭活动", "聚会", "活动策划"],
    "pet_care": ["宠物护理", "宠物", "养宠"],

    # 专业应用
    "contract_review": ["合同审核", "审合同", "合同"],
    "legal_document": ["法律文书", "起诉状", "法律"],
    "case_search": ["案例检索", "案例分析", "判例"],
    "law_query": ["法规查询", "法律法规", "法条"],
    "financial_report": ["财报分析", "上市公司", "财务报告"],
    "risk_assessment": ["风险评估", "风控", "信用评估"],
    "investment_advice": ["投资建议", "投资策略", "理财"],
    "financial_document": ["金融文档", "金融单据", "金融"],
    "medical_record": ["病历分析", "病历", "医疗记录"],
    "medical_literature": ["医学文献", "医学论文", "医学研究"],
    "medical_imaging": ["医学影像", "x光", "ct"],
    "drug_info": ["药物信息", "药品查询", "用药"],
    "course_design": ["课程设计", "课程大纲", "教学设计"],
    "lesson_plan": ["教案", "备课", "教学教案"],
    "exam_paper": ["试卷", "出试卷", "考试题"],
    "student_analysis": ["学情分析", "学生分析", "学情"],
    "code_review": ["代码审查", "review代码", "代码质量"],
    "tech_documentation": ["技术文档", "api文档", "开发文档"],

    # 图像处理
    "object_recognition": ["物体识别", "识别物体", "图像识别"],
    "face_detection": ["人脸检测", "人脸识别", "人像"],
    "image_quality": ["图片质量", "图像评估", "清晰度"],
    "content_moderation": ["内容审核", "敏感内容", "图片审核"],
    "image_similarity": ["图片相似", "图片对比", "相似度"],
    "image_tagging": ["图片标签", "图像标签", "自动标签"],
    "smart_crop": ["智能裁剪", "图片裁剪", "自动裁剪"],
    "background_analysis": ["背景分析", "图像背景", "背景"],
    "image_text_extraction": ["图片文字", "提取文字", "图文"],
    "screenshot_analysis": ["截图分析", "分析截图", "截图"],
    "product_image": ["产品图片", "商品图", "电商图片"],
    "chart_interpretation": ["图表解读", "读图表", "数据图"],

    # 问答对话
    "knowledge_qa": ["知识问答", "问答", "回答问题"],
    "encyclopedia": ["百科", "百科全书", "详细解释"],
    "common_sense": ["常识", "日常问题", "生活常识"],
    "multi_turn_dialog": ["多轮对话", "对话", "聊天"],
    "tech_consulting": ["技术咨询", "技术问题", "编程问题"],
    "career_consulting": ["职业规划", "职业发展", "工作建议"],
    "startup_consulting": ["创业指导", "创业", "创业建议"],
    "financial_consulting": ["理财咨询", "财务建议", "投资咨询"],
    "realtime_translation": ["实时翻译", "翻译对话", "同声传译"],
    "language_learning": ["语言学习", "学外语", "外语练习"],
    "dialect_understanding": ["方言", "方言理解", "方言转换"],
    "style_conversion": ["风格转换", "文风转换", "语言风格"],
}


class AgentWorkflow:
    """
    智能任务编排引擎

    核心能力：
    1. 理解用户自然语言描述的复杂任务
    2. 自动分解任务为可执行的步骤序列
    3. 将步骤映射到系统的120个功能模块
    4. 按依赖关系编排执行
    5. 聚合结果返回给用户
    """

    def __init__(self, model_engine=None, feature_runner=None):
        """
        初始化工作流引擎

        Args:
            model_engine: 模型引擎实例（用于任务理解和推理）
            feature_runner: 功能执行器（用于调用120个功能模块）
        """
        self._model_engine = model_engine
        self._feature_runner = feature_runner
        self._plans: Dict[str, TaskPlan] = {}  # 计划缓存
        self._execution_hooks: Dict[str, List[Callable]] = {
            "before_step": [],
            "after_step": [],
            "on_error": [],
            "on_complete": [],
        }

    def register_hook(self, event: str, callback: Callable) -> None:
        """注册执行钩子"""
        if event in self._execution_hooks:
            self._execution_hooks[event].append(callback)

    def _call_hooks(self, event: str, *args, **kwargs) -> None:
        """调用钩子函数"""
        for hook in self._execution_hooks.get(event, []):
            try:
                hook(*args, **kwargs)
            except Exception:
                pass

    def _get_engine(self):
        """获取模型引擎"""
        if self._model_engine is None:
            from core import get_engine
            self._model_engine = get_engine()
        return self._model_engine

    def _get_runner(self):
        """获取功能执行器"""
        if self._feature_runner is None:
            from modules.feature_runner import run_feature
            self._feature_runner = run_feature
        return self._feature_runner

    def understand_task(self, user_query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        理解用户任务意图

        使用ReAct框架进行推理：
        - Thought: 分析用户意图
        - Action: 确定需要的功能
        - Observation: 验证理解是否正确

        Returns:
            {
                "goal": "任务目标描述",
                "sub_tasks": ["子任务1", "子任务2", ...],
                "features": ["feature_key1", "feature_key2", ...],
                "dependencies": {"step2": ["step1"], ...}
            }
        """
        engine = self._get_engine()

        analysis_prompt = f"""你是一个智能任务分析助手。请分析用户的任务请求，并将其分解为具体的执行步骤。

用户请求：{user_query}

可用的功能模块分类：
1. 文档处理：PDF解析、Word分析、OCR识别、表格提取、文档摘要、翻译等
2. 办公助手：邮件撰写、会议纪要、日程规划、Excel分析、图表生成、项目管理等
3. 学习助手：答疑辅导、知识点讲解、错题分析、学习计划、模拟考试等
4. 创作中心：文章写作、文案创作、剧本创作、诗词创作、演讲稿等
5. 生活助手：健康分析、饮食规划、运动计划、旅行规划等
6. 专业应用：合同审核、法律文书、财报分析、医学分析、代码审查等
7. 图像处理：物体识别、人脸检测、图片分析、OCR等
8. 问答对话：知识问答、技术咨询、职业规划等

请以JSON格式输出分析结果：
{{
    "goal": "用一句话描述任务目标",
    "reasoning": "你的分析推理过程",
    "sub_tasks": [
        {{"id": "step1", "name": "步骤名称", "description": "详细描述", "feature_hint": "相关功能关键词"}},
        {{"id": "step2", "name": "步骤名称", "description": "详细描述", "feature_hint": "相关功能关键词", "depends_on": ["step1"]}}
    ],
    "expected_output": "预期的最终输出描述"
}}

注意：
1. 合理分解任务，每个子任务应该对应一个具体功能
2. 明确步骤间的依赖关系
3. 如果任务简单，可以只有一个步骤"""

        response = engine.generate(
            analysis_prompt,
            system_prompt="你是一个专业的任务分析助手，擅长将复杂任务分解为可执行的步骤。请始终以有效的JSON格式响应。"
        )

        # 解析JSON响应
        try:
            # 尝试提取JSON部分
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                json_str = response[json_start:json_end]
                return json.loads(json_str)
        except json.JSONDecodeError:
            pass

        # 解析失败时返回默认结构
        return {
            "goal": user_query,
            "reasoning": "直接执行用户请求",
            "sub_tasks": [
                {
                    "id": "step1",
                    "name": "执行任务",
                    "description": user_query,
                    "feature_hint": self._extract_feature_hint(user_query)
                }
            ],
            "expected_output": "任务执行结果"
        }

    def _extract_feature_hint(self, text: str) -> str:
        """从文本中提取功能提示"""
        text_lower = text.lower()
        for feature_key, keywords in FEATURE_KEYWORDS.items():
            for kw in keywords:
                if kw in text_lower:
                    return feature_key
        return "knowledge_qa"  # 默认使用知识问答

    def _map_to_feature(self, hint: str, description: str) -> str:
        """将任务提示映射到具体功能模块"""
        # 首先检查hint是否直接是feature_key
        if hint in FEATURE_KEYWORDS:
            return hint

        # 否则进行关键词匹配
        combined_text = f"{hint} {description}".lower()
        best_match = None
        best_score = 0

        for feature_key, keywords in FEATURE_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in combined_text)
            if score > best_score:
                best_score = score
                best_match = feature_key

        return best_match or "knowledge_qa"

    def create_plan(self, user_query: str, context: Dict[str, Any] = None) -> TaskPlan:
        """
        创建任务执行计划

        Args:
            user_query: 用户的任务描述
            context: 额外的上下文信息

        Returns:
            TaskPlan: 完整的执行计划
        """
        # 理解任务
        analysis = self.understand_task(user_query, context)

        # 创建计划
        plan_id = str(uuid.uuid4())[:8]
        plan = TaskPlan(
            id=plan_id,
            user_query=user_query,
            goal=analysis.get("goal", user_query),
            context=context or {}
        )

        # 创建步骤
        sub_tasks = analysis.get("sub_tasks", [])
        for task_info in sub_tasks:
            step_id = task_info.get("id", str(uuid.uuid4())[:8])
            feature_hint = task_info.get("feature_hint", "")
            description = task_info.get("description", "")

            step = TaskStep(
                id=step_id,
                name=task_info.get("name", "执行步骤"),
                description=description,
                step_type=StepType.FEATURE,
                feature_key=self._map_to_feature(feature_hint, description),
                dependencies=task_info.get("depends_on", []),
                params=task_info.get("params", {})
            )
            plan.steps.append(step)

        # 缓存计划
        self._plans[plan_id] = plan
        return plan

    def execute_step(self, plan: TaskPlan, step: TaskStep,
                     image: Optional[Image.Image] = None,
                     file_path: Optional[str] = None) -> Any:
        """
        执行单个步骤

        Args:
            plan: 任务计划
            step: 要执行的步骤
            image: 可选的图像输入
            file_path: 可选的文件路径

        Returns:
            步骤执行结果
        """
        step.status = TaskStatus.RUNNING
        step.start_time = time.time()

        self._call_hooks("before_step", plan, step)

        try:
            # 构建输入文本（包含依赖步骤的结果）
            input_text = step.description
            for dep_id in step.dependencies:
                dep_step = plan.get_step(dep_id)
                if dep_step and dep_step.result:
                    input_text += f"\n\n【前置步骤「{dep_step.name}」的结果】\n{dep_step.result}"

            # 调用功能模块
            runner = self._get_runner()
            result = runner(
                step.feature_key,
                text=input_text,
                image=image,
                file_path=file_path,
                params=step.params
            )

            step.result = result
            step.status = TaskStatus.COMPLETED
            step.end_time = time.time()

            self._call_hooks("after_step", plan, step, result)
            return result

        except Exception as e:
            step.error = str(e)
            step.retry_count += 1

            if step.retry_count <= step.max_retries:
                # 重试
                step.status = TaskStatus.PENDING
                return self.execute_step(plan, step, image, file_path)
            else:
                step.status = TaskStatus.FAILED
                step.end_time = time.time()
                self._call_hooks("on_error", plan, step, e)
                raise

    def execute_plan(self, plan: TaskPlan,
                     image: Optional[Image.Image] = None,
                     file_path: Optional[str] = None) -> Generator[Dict[str, Any], None, None]:
        """
        执行完整计划（生成器模式，支持流式反馈）

        Args:
            plan: 任务计划
            image: 可选的图像输入
            file_path: 可选的文件路径

        Yields:
            每个步骤的执行状态和结果
        """
        plan.status = TaskStatus.RUNNING

        yield {
            "type": "plan_start",
            "plan_id": plan.id,
            "goal": plan.goal,
            "total_steps": len(plan.steps)
        }

        while not plan.is_complete() and not plan.has_failed():
            ready_steps = plan.get_ready_steps()

            if not ready_steps:
                # 没有可执行的步骤，可能存在循环依赖
                break

            for step in ready_steps:
                yield {
                    "type": "step_start",
                    "step_id": step.id,
                    "step_name": step.name,
                    "feature": step.feature_key
                }

                try:
                    result = self.execute_step(plan, step, image, file_path)
                    yield {
                        "type": "step_complete",
                        "step_id": step.id,
                        "step_name": step.name,
                        "result": result,
                        "duration": step.duration
                    }
                except Exception as e:
                    yield {
                        "type": "step_error",
                        "step_id": step.id,
                        "step_name": step.name,
                        "error": str(e)
                    }

        # 聚合最终结果
        if plan.is_complete():
            plan.status = TaskStatus.COMPLETED
            plan.completed_at = time.time()
            plan.final_result = self._aggregate_results(plan)

            yield {
                "type": "plan_complete",
                "plan_id": plan.id,
                "final_result": plan.final_result
            }

            self._call_hooks("on_complete", plan)
        else:
            plan.status = TaskStatus.FAILED
            yield {
                "type": "plan_failed",
                "plan_id": plan.id,
                "error": "部分步骤执行失败"
            }

    def _aggregate_results(self, plan: TaskPlan) -> str:
        """聚合所有步骤的结果"""
        results = []
        for step in plan.steps:
            if step.status == TaskStatus.COMPLETED and step.result:
                results.append(f"## {step.name}\n{step.result}")

        if not results:
            return "任务执行完成，但没有产生输出结果。"

        # 如果只有一个步骤，直接返回结果
        if len(results) == 1:
            return results[0].split('\n', 1)[-1]  # 去掉标题

        # 多个步骤，生成汇总
        combined = "\n\n".join(results)

        # 使用模型生成简洁的汇总（可选）
        try:
            engine = self._get_engine()
            summary_prompt = f"""请将以下多个步骤的执行结果整合成一份简洁的汇总报告：

原始任务：{plan.user_query}
目标：{plan.goal}

各步骤结果：
{combined}

请生成一份结构清晰、重点突出的汇总报告。"""

            return engine.generate(
                summary_prompt,
                system_prompt="你是一个专业的报告整合助手，擅长将多个结果整合成清晰的汇总报告。"
            )
        except Exception:
            # 如果汇总失败，直接返回组合结果
            return combined

    def run(self, user_query: str,
            image: Optional[Image.Image] = None,
            file_path: Optional[str] = None,
            context: Dict[str, Any] = None) -> str:
        """
        一键执行任务（简化接口）

        Args:
            user_query: 用户任务描述
            image: 可选图像
            file_path: 可选文件路径
            context: 上下文信息

        Returns:
            最终执行结果
        """
        plan = self.create_plan(user_query, context)

        # 执行并收集结果
        for event in self.execute_plan(plan, image, file_path):
            if event["type"] == "plan_complete":
                return event["final_result"]
            elif event["type"] == "plan_failed":
                raise RuntimeError(event.get("error", "任务执行失败"))

        return plan.final_result or "任务执行完成"

    def run_stream(self, user_query: str,
                   image: Optional[Image.Image] = None,
                   file_path: Optional[str] = None,
                   context: Dict[str, Any] = None) -> Generator[Dict[str, Any], None, None]:
        """
        流式执行任务

        Yields:
            执行过程中的事件
        """
        plan = self.create_plan(user_query, context)
        yield from self.execute_plan(plan, image, file_path)

    def get_plan(self, plan_id: str) -> Optional[TaskPlan]:
        """获取计划详情"""
        return self._plans.get(plan_id)

    def list_plans(self) -> List[TaskPlan]:
        """列出所有计划"""
        return list(self._plans.values())

    def cancel_plan(self, plan_id: str) -> bool:
        """取消计划"""
        plan = self._plans.get(plan_id)
        if plan and plan.status == TaskStatus.RUNNING:
            plan.status = TaskStatus.CANCELLED
            for step in plan.steps:
                if step.status in (TaskStatus.PENDING, TaskStatus.RUNNING):
                    step.status = TaskStatus.CANCELLED
            return True
        return False


# 便捷函数
_global_workflow: Optional[AgentWorkflow] = None


def get_workflow() -> AgentWorkflow:
    """获取全局工作流引擎实例"""
    global _global_workflow
    if _global_workflow is None:
        _global_workflow = AgentWorkflow()
    return _global_workflow


def run_task(user_query: str, **kwargs) -> str:
    """便捷的任务执行函数"""
    return get_workflow().run(user_query, **kwargs)


def run_task_stream(user_query: str, **kwargs) -> Generator[Dict[str, Any], None, None]:
    """便捷的流式任务执行函数"""
    yield from get_workflow().run_stream(user_query, **kwargs)
