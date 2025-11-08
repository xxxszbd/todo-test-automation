# Todo 应用自动化测试项目 🚀

这是一个针对 **Todo 待办事项应用** 的自动化测试项目，旨在验证应用核心功能的正确性、稳定性和用户体验。项目采用标准的测试框架和设计模式，完整覆盖了待办事项的添加、删除、状态切换、筛选等核心场景，可作为自动化测试能力的实践展示。

## 项目背景

本项目是为了实践自动化测试流程、验证 Web 应用功能而开发。通过对简单 Todo 应用的全流程测试，体现测试用例设计、异常处理、报告可视化等核心测试能力。

## 技术栈

| 工具 / 框架              | 用途                     |
| ----------------------- | ---------------          |
| Python 3.8+             | 测试脚本开发语言          |
| Pytest                  | 测试用例执行、夹具管理     |
| Selenium                | Web 自动化测试（元素操作） |
| Page Object Model (POM) | 测试代码封装设计模式       |
| pytest-html             | 测试报告生成（可视化）     |
| Flask                   | Todo 应用后端依赖         |

## 测试范围与策略

### 1. 测试范围

***基础功能验证***
* 正常添加待办事项（test_add_valid_todo）
* 标记待办事项为完成 / 未完成（test_toggle_completion）
* 删除待办事项（test_delete_todo）
* 清除所有已完成的待办事项（test_clear_completed）

***筛选功能测试***
* 验证 "全部"、"活跃"、"已完成" 三种筛选条件的正确性（test_filter_functions）

***边界与异常情况处理***
* 纯空格输入的拒绝处理（test_whitespace_rejection）
* 超长文本的显示处理（test_add_long_text_overflow，针对 Bug-TODO-001）
* 多行文本输入的处理（test_add_multiline_text，针对 Bug-TODO-002）

***稳定性与性能测试***
* 快速连续操作的稳定性（test_concurrent_operations，包括批量添加和删除）

***辅助功能验证***
* 截图功能的正常工作（test_screenshot_function）

### 2. 核心设计思路

#### （1）Page Object Model（POM）设计模式

将页面元素和操作封装为独立的 `TodoPage` 类，降低测试脚本与页面结构的耦合度，提高代码复用性和可维护性。

#### （2）测试独立性保障

通过 `clear_all_todos` 方法在每个测试用例执行前后清空待办列表，避免用例间数据依赖，确保测试结果可复现。

#### （3）异常处理机制

* 实现 `retry_on_stale` 装饰器，自动重试因页面刷新导致的「元素过时」异常。

* 测试失败时自动调用 `take_screenshot` 方法，保存失败截图到 `screenshots/` 目录，便于问题定位。

#### （4）参数化测试

使用 `@pytest.mark.parametrize` 批量覆盖多组测试数据，减少重复代码，提高测试效率。

## 项目结构

```
todo_test/

├── web/                  # Todo 应用核心代码

│   └── todo.py           # Flask 启动文件

├── tests/                # 测试用例目录

│   ├── conftest.py       # Pytest 夹具配置（驱动初始化、页面实例化）

│   └── test_todo.py      # 核心测试用例

├── reports/              # 测试报告目录

│   └── report.html       # 可视化测试报告

├── screenshots/          # 测试失败截图目录

├── requirements.txt      # 项目依赖清单

└── README.md             # 项目说明文档（本文档）
```

## 快速开始

### 1. 环境准备

#### （1）克隆仓库
```
git clone https://github.com/xxxszbd/todo-test.git

cd todo-test
```

#### （2）安装依赖

```
\# 创建虚拟环境（可选但推荐）

python -m venv venv

source venv/bin/activate  # Linux/Mac

venv\Scripts\activate     # Windows

\# 安装依赖包

pip install -r requirements.txt
```

### 2. 启动 Todo 应用
```
python app/todo.py

\# 应用将运行在 http://localhost:5000
```

### 3. 执行自动化测试

```
\# 执行所有测试用例，生成 HTML 报告

python -m pytest tests/ -v --tb=short --html=reports/report.html
```

### 4. 查看测试结果

1. 测试报告：打开 `reports/report.html` 文件，可查看用例通过率、执行时间、失败详情及截图。

2. 失败截图：若测试用例失败，截图将自动保存到 `screenshots/` 目录，文件名包含用例名称和时间戳。



## 技术亮点

1. **工程化测试结构**：遵循标准的测试项目目录规范，便于维护和扩展。

2. **POM 设计模式**：封装页面操作，降低代码冗余，适配页面结构变更。

3. **完善的异常处理**：自动重试、失败截图，提升测试稳定性和问题排查效率。

4. **可视化测试报告**：通过 pytest-html 生成直观的报告，清晰展示测试结果。

5. **可复现的测试环境**：明确的依赖清单和执行步骤，确保任何人都能快速运行测试。


## 联系方式
* GitHub：[xxxszbd](https://github.com/xxxszbd)

* 邮箱：1832493951@qq.com