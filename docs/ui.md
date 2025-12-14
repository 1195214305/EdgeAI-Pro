# UI 说明（Gradio）

## 页面示意
```mermaid
flowchart LR
    subgraph Tabs[Gradio Tabs]
        FC[功能中心<br/>feature_center_page]
        CHAT[聊天<br/>chat_page]
        KB[知识库<br/>knowledge_base_page]
    end
    FC --> FR[feature_runner<br/>统一执行]
    CHAT --> FR
    KB --> KBM[knowledge_base_page 处理导入/检索]
    KBM --> FR
```
- 功能中心：按编号/分类选择功能 1-120，上传文件/图片/文本并执行。
- 聊天：多轮对话，支持图片+文本输入（多模态）。
- 知识库：本地文件导入、索引、检索问答。

## 结构
- ui/main_interface.py：入口，组装 3 个 Tab（功能中心/聊天/知识库）。
- ui/pages/feature_center_page.py：功能中心，选择功能编号 1-120，上传文件/输入文本，发起执行。
- ui/pages/chat_page.py：多轮聊天，支持图片+文本输入（多模态）。
- ui/pages/knowledge_base_page.py：本地知识库管理（文件导入、索引、检索问答）。
- ui/components/：预留通用组件目录。

## 组件拆分示例（ui/components/）
- chat_panel.py  
  - props：messages(list)、on_send(callable)、on_attach(callable)、loading(bool)  
  - emits：send(text|image|file)、attach(file)  
  - 责任：消息列表渲染、多模态输入框、发送/附件事件触发。
- result_display.py  
  - props：result(text|table|image|filemeta)、on_export(callable)、tabs_enabled(bool)  
  - emits：export(fmt)  
  - 责任：结果卡片/标签页封装，支持文本/表格/图片预览与导出按钮。
- sidebar.py  
  - props：feature_list、active_feature、on_select(callable)、filters  
  - emits：select(feature_id)、filter(type/search)  
  - 责任：功能导航/过滤（分类、搜索功能号）、全局设置入口。

## 交互流程（功能中心）
1) 选择功能编号或分类；自动加载对应 Prompt 模板。
2) 上传文件/图片或输入文本；可追加自定义说明。
3) feature_runner 组装输入并调用模型；返回文本/文件/图片等结果。
4) 可将结果导出（utils/export_utils）或写入知识库。

## 设计约定
- 统一主题与布局，保持 3 个页面的交互一致性。
- 文件上传路径通过 utils/file_handlers 兼容处理。
- 长结果提供复制/导出入口；视觉结果可选预览。

## 后续可扩展
- 桌面客户端：共用核心逻辑，替换前端壳。
- CLI：提供无界面批处理/自动化入口。
- 组件化：拆分聊天面板、结果卡片、侧栏导航为复用组件。
