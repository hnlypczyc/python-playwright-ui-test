# Python + Pytest + Playwright UI 自动化测试框架设计文档

## 1. 设计目标

基于 **Python + Pytest + Playwright** 搭建一套 **通用、稳定、可复用、易集成 CI/CD** 的 UI 自动化测试框架。该框架应满足以下目标：

1. 可作为后续项目的通用模板快速复制使用。
2. 具备标准化分层结构，降低维护成本。
3. 支持测试数据外置、并行执行、多浏览器执行和分布式执行。
4. 可直接接入 Jenkins 持续集成。
5. 具备稳定的失败取证能力，如截图、Trace、日志、视频。

当前框架以 **OrangeHRM Demo** 作为首个落地示例系统：

- **系统名称**：orangehrm
- **基础地址**：`https://opensource-demo.orangehrmlive.com/web/index.php/auth/login`
- **用户名**：`Admin`
- **密码**：`admin123`

---

## 2. 设计原则

### 2.1 通用复用

- 核心框架能力与业务页面对象解耦。
- 新项目只需替换环境配置、页面对象、测试数据和业务用例即可复用。

### 2.2 稳定优先

- 优先使用 Playwright 原生自动等待机制。
- 避免硬编码 `sleep`。
- 默认按用例隔离浏览器上下文，减少并发污染。

### 2.3 分层清晰

将配置、数据、页面对象、测试用例、报告、CI 配置分层管理，职责单一，便于扩展。

### 2.4 数据驱动

- 测试数据独立维护在外部 YAML 文件中。
- 通过**测试函数名称**匹配对应数据。
- 没有匹配数据时，测试用例直接按默认逻辑执行。

### 2.5 可扩展执行

- 支持本地并发。
- 支持多浏览器执行。
- 支持 Jenkins 多节点、多服务器分布式执行。

### 2.6 CI/CD 友好

- 参数化运行。
- 标准化输出报告目录。
- 兼容 Jenkins 工件归档与报告发布。

---

## 3. 技术选型

| 分层 | 技术 | 用途 |
| --- | --- | --- |
| 语言 | Python 3.11+ | 自动化脚本主语言 |
| 测试框架 | Pytest | 用例管理、Fixture、标记、执行控制 |
| UI 引擎 | Playwright | 浏览器自动化、多浏览器支持、自动等待 |
| 并发执行 | pytest-xdist | 多进程并发执行 |
| 报告 | allure-pytest | 结果聚合、附件展示、趋势分析 |
| 配置管理 | YAML + Pydantic | 环境配置、运行参数加载 |
| 日志 | logging | 统一日志输出 |
| 数据驱动 | YAML | 用例数据外置维护 |
| 重跑增强 | pytest-rerunfailures | 处理少量环境波动型失败 |
| CI/CD | Jenkins Pipeline | 持续集成与分布式执行 |

---

## 4. 整体架构

### 4.1 分层架构

```text
tests
  -> 调用页面对象与业务方法，聚焦测试意图
pages
  -> 封装元素定位、页面行为、业务动作
utils
  -> 提供配置、路径、日志、数据加载、浏览器工厂等公共能力
config
  -> 管理环境、账号、浏览器、超时、截图/录像/trace 等配置
test_data
  -> 存放测试用例外部数据
hooks / conftest
  -> 管理 pytest fixture、hook、生命周期、失败取证
reports / logs
  -> 测试执行产物与日志
Jenkinsfile / Dockerfile
  -> CI/CD 与容器化执行入口
```

### 4.2 执行流程

```text
pytest 启动
  -> 读取运行参数与环境配置
  -> 初始化日志与报告目录
  -> 创建 Playwright Browser
  -> 为每个测试创建独立 Browser Context
  -> 根据测试函数名加载 YAML 数据
  -> 执行页面动作与断言
  -> 失败时自动收集截图、Trace、视频
  -> 输出 Allure 结果、日志和工件
  -> Jenkins 归档产物并展示结果
```

---

## 5. 项目目录结构

```text
python-playwright-ui-test/
|-- config/
|   |-- __init__.py
|   |-- environments.yaml
|   `-- settings.py
|-- docs/
|   `-- FRAMEWORK_DESIGN.md
|-- hooks/
|   `-- pytest_hooks.py
|-- logs/
|   `-- .gitkeep
|-- pages/
|   |-- __init__.py
|   |-- base_page.py
|   |-- auth/
|   |   |-- __init__.py
|   |   `-- login_page.py
|   |-- dashboard/
|   |   |-- __init__.py
|   |   `-- dashboard_page.py
|   `-- common/
|       |-- __init__.py
|       `-- components.py
|-- reports/
|   |-- allure-results/
|   |-- screenshots/
|   |-- traces/
|   `-- videos/
|-- test_data/
|   |-- __init__.py
|   |-- auth/
|   |   `-- test_login.yaml
|   `-- dashboard/
|       `-- test_dashboard.yaml
|-- tests/
|   |-- __init__.py
|   |-- auth/
|   |   `-- test_login.py
|   `-- dashboard/
|       `-- test_dashboard.py
|-- utils/
|   |-- __init__.py
|   |-- assertion_helper.py
|   |-- browser_factory.py
|   |-- data_loader.py
|   |-- logger.py
|   `-- path_helper.py
|-- .gitignore
|-- conftest.py
|-- pytest.ini
|-- requirements.txt
|-- pyproject.toml
|-- Jenkinsfile
`-- Dockerfile
```

---

## 6. 模块详细设计

### 6.1 配置模块 `config`

**职责**

- 管理运行环境。
- 管理浏览器与执行参数。
- 支持 CLI 参数、环境变量、YAML 默认值三层覆盖。

**当前文件**

- `config/environments.yaml`
- `config/settings.py`

**配置优先级**

1. 命令行参数
2. 环境变量
3. YAML 默认值

**推荐配置项**

- 环境名称：`demo`、`test`、`staging`、`prod-like`
- `base_url`
- `credentials`
- `browser`
- `headless`
- `slow_mo`
- `timeout`
- `navigation_timeout`
- `record_video`
- `record_trace`
- `screenshot`
- `workers`
- `retries`

**当前 YAML 示例**

```yaml
default:
  timeout: 10000
  navigation_timeout: 20000
  headless: true
  slow_mo: 0
  browser: chromium
  retries: 1
  workers: 2
  record_video: true
  record_trace: true
  screenshot: only-on-failure
  keep_passed_artifacts: false

demo:
  base_url: https://opensource-demo.orangehrmlive.com/web/index.php/auth/login
  credentials:
    username: Admin
    password: admin123
```

**当前 CLI 参数**

为避免和现有 pytest 插件参数冲突，运行参数统一使用 **`--ui-*`** 前缀：

- `--ui-env`
- `--ui-browser`
- `--ui-headless`
- `--ui-base-url`
- `--ui-slowmo`
- `--ui-timeout`
- `--ui-navigation-timeout`
- `--ui-retries`
- `--ui-workers`
- `--ui-trace`
- `--ui-video`
- `--ui-screenshot`

---

### 6.2 数据驱动模块 `utils.data_loader`

**设计目标**

- 测试数据独立于测试代码维护。
- 数据文件路径与测试文件路径一一对应。
- 数据键名与测试函数名一致。
- 没有数据文件或没有匹配项时，直接返回空字典 `{}`。

**映射规则**

| 测试文件 | 数据文件 |
| --- | --- |
| `tests/auth/test_login.py` | `test_data/auth/test_login.yaml` |
| `tests/dashboard/test_dashboard.py` | `test_data/dashboard/test_dashboard.yaml` |

**示例**

```yaml
test_valid_login:
  username: Admin
  password: admin123
  expected_heading: Dashboard

test_invalid_login:
  username: InvalidUser
  password: invalidPassword
  expected_error: Invalid credentials
```

**加载逻辑**

1. 通过 `request.node` 获取当前测试文件路径和测试函数名。
2. 将 `tests` 目录映射为 `test_data` 目录。
3. 读取同名 YAML 文件。
4. 用测试函数名查找对应数据。
5. 未匹配时返回 `{}`，不阻塞测试执行。

---

### 6.3 页面对象模块 `pages`

**设计目标**

- 统一封装页面元素与业务动作。
- 测试用例不直接操作原始定位器。
- 提升代码可读性与可维护性。

#### 6.3.1 BasePage

`pages/base_page.py` 作为页面对象基类，封装以下通用能力：

- `open(url)`
- `click(selector)`
- `fill(selector, value)`
- `type(selector, value)`
- `wait_for_visible(selector)`
- `get_text(selector)`
- `is_visible(selector)`
- `screenshot(path)`

#### 6.3.2 业务页面对象

当前已实现：

- `LoginPage`
- `DashboardPage`
- `UserDropdownComponent`

#### 6.3.3 定位策略优先级

建议优先级如下：

1. `get_by_role`
2. `get_by_label`
3. `get_by_placeholder`
4. 稳定 CSS 选择器
5. 最后才考虑 XPath

当前 OrangeHRM 示例中为了兼容现有页面结构，使用了稳定的 CSS 定位与文本定位相结合的方式。

---

### 6.4 公共工具模块 `utils`

#### `utils.path_helper.py`

负责：

- 统一项目路径定义
- 统一报告目录定义
- 创建运行时目录
- 生成并发安全的工件文件名

#### `utils.logger.py`

负责：

- 初始化统一日志器
- 输出到控制台和 `logs/automation.log`

#### `utils.browser_factory.py`

负责：

- 根据配置启动 `chromium / firefox / webkit`
- 创建 Browser Context
- 统一设置 viewport、下载、忽略 HTTPS、录像目录等参数

#### `utils.assertion_helper.py`

负责：

- 封装常用 URL / 文本断言
- 便于后续扩展更统一的断言能力

---

### 6.5 Fixture 与 Hook 设计

当前主要入口文件为：

- `conftest.py`
- `hooks/pytest_hooks.py`

**核心 Fixture**

| Fixture | 作用域 | 作用 |
| --- | --- | --- |
| `runtime_config` | session | 加载运行配置 |
| `playwright_instance` | session | 启动 Playwright |
| `playwright_browser` | session | 启动浏览器实例 |
| `browser_context` | function | 每个用例独立上下文 |
| `page` | function | 提供独立页面并处理失败附件 |
| `test_data` | function | 加载当前测试函数对应数据 |
| `logged_in_page` | function | 提供已登录页面基础态 |

**Hook 设计**

`pytest_runtest_makereport` 用于记录：

- `rep_setup`
- `rep_call`
- `rep_teardown`

以便在 Fixture teardown 阶段判断用例是否失败并附加截图/Trace/视频。

**隔离策略**

- 默认：**每条测试一个独立 Browser Context**
- 这样可以避免 Cookie、Session、Storage 污染，适合并发执行

---

### 6.6 报告与失败取证设计

**当前支持**

- 失败截图
- Playwright Trace
- Playwright 视频
- Allure 结果目录
- 自动化日志

**目录约定**

- `reports/allure-results/`
- `reports/screenshots/`
- `reports/traces/`
- `reports/videos/`
- `logs/automation.log`

**设计原则**

- 用例失败时要能快速定位失败原因。
- 工件路径应可被 Jenkins 统一归档。
- 产物命名需支持并发场景，避免冲突。

---

## 7. 测试层设计

### 7.1 测试组织方式

按照业务模块划分：

- `tests/auth`
- `tests/dashboard`
- 后续可扩展：
  - `tests/admin`
  - `tests/pim`
  - `tests/leave`
  - `tests/recruitment`

### 7.2 命名规范

- 测试文件：`test_xxx.py`
- 测试函数：`test_xxx`
- 数据文件：与测试文件同名
- 数据键名：与测试函数同名

### 7.3 当前示例用例

已实现：

1. `test_login_page_displayed`
2. `test_valid_login`
3. `test_invalid_login`
4. `test_dashboard_load_after_login`

其中：

- `test_login_page_displayed` 没有配置数据，直接执行默认逻辑。
- 其余用例通过 YAML 数据文件注入用户名、密码与预期值。

---

## 8. 多浏览器、并发与分布式设计

### 8.1 多浏览器执行

支持：

- Chromium
- Firefox
- WebKit

运行示例：

```bash
pytest tests --ui-browser chromium
pytest tests --ui-browser firefox
pytest tests --ui-browser webkit
```

### 8.2 本地并发执行

通过 `pytest-xdist` 支持本地并发：

```bash
pytest tests -n 4 --ui-env demo --ui-browser chromium
```

**并发设计要求**

- 每个用例使用独立 Browser Context
- 报告与附件命名不可冲突
- 测试间不能依赖共享页面状态

### 8.3 分布式执行

通过 Jenkins Pipeline 的 `parallel` 阶段，可将测试分发到不同节点：

- Node-A：Chromium
- Node-B：Firefox
- Node-C：WebKit

也可按业务模块拆分：

- 节点 A：认证模块
- 节点 B：Dashboard 模块
- 节点 C：Smoke 集合

运行示例：

```bash
pytest tests -n 2 --ui-browser chromium --ui-env demo
```

---

## 9. Jenkins 集成设计

### 9.1 集成目标

- 支持定时和手动触发
- 支持参数化浏览器与环境
- 支持并发和分布式执行
- 支持工件归档和 Allure 结果输出

### 9.2 建议参数

| 参数 | 说明 |
| --- | --- |
| `ENV` | 目标环境 |
| `BROWSER` | 浏览器类型 |
| `HEADLESS` | 是否无头执行 |
| `WORKERS` | xdist 并发数 |
| `TEST_PATH` | 测试目录或文件 |
| `MARKER` | 指定 pytest marker |

### 9.3 当前 Jenkinsfile 流程

```text
Checkout
  -> 安装 Python 依赖
  -> 安装 Playwright 浏览器
  -> 执行 pytest
  -> 归档 reports/ 与 logs/
```

### 9.4 当前执行命令

```bash
pytest ${TEST_PATH} -n ${WORKERS} --ui-env ${ENV} --ui-browser ${BROWSER} --ui-headless ${HEADLESS}
```

---

## 10. 稳定性设计

为保证框架长期稳定，执行阶段遵循以下规则：

1. 优先使用 Playwright 自动等待。
2. 避免 `time.sleep()`。
3. 页面元素只在页面对象中维护。
4. 用例层只表达业务动作与断言意图。
5. 每条用例默认独立上下文执行。
6. 失败必须具备截图、Trace、日志等诊断信息。
7. 数据和逻辑解耦，降低修改风险。
8. 对第三方插件冲突敏感的 CLI 参数统一采用 `--ui-*` 前缀。

---

## 11. OrangeHRM 首期业务设计

### 11.1 首批页面对象

- `LoginPage`
- `DashboardPage`
- `UserDropdownComponent`

### 11.2 首批覆盖场景

1. 登录页正常展示
2. 正确账号密码登录成功
3. 错误账号密码登录失败
4. 登录后 Dashboard 加载成功
5. 后续可扩展退出登录、菜单跳转、PIM、Admin 等模块

---

## 12. 编码规范建议

### 12.1 文件命名

- 页面对象：`xxx_page.py`
- 测试文件：`test_xxx.py`
- 工具类：`snake_case`

### 12.2 测试函数命名

- 使用业务语义化命名
- 避免 `test_01` 这类无含义命名

### 12.3 断言规范

- 优先使用 Playwright `expect`
- 可复用断言逐步沉淀到页面对象或工具层

### 12.4 数据规范

- 每个测试函数建议只对应一组主数据键
- 扩展场景可在后续引入参数化结构

---

## 13. 后续扩展方向

该框架后续可继续扩展为：

- API + UI 混合测试
- 数据库校验模块
- 统一鉴权会话缓存
- Docker 化执行
- 远程浏览器/Grid 执行
- 失败消息通知（企业微信、飞书、邮件、Slack）
- 测试结果趋势分析

---

## 14. 风险与控制措施

| 风险 | 描述 | 控制措施 |
| --- | --- | --- |
| 元素定位不稳定 | 页面 DOM 变化导致脚本失败 | 统一收口到页面对象，使用稳定定位策略 |
| 并发互相污染 | 共享状态造成用例互相影响 | 一用例一 Context，必要时准备独立账号 |
| 报告覆盖 | 并发执行时工件重名 | 使用统一命名规则和独立工件目录 |
| 环境差异 | 不同节点浏览器或 Python 版本不一致 | Jenkins 节点统一依赖版本 |
| 数据错配 | 测试函数名与数据键名不一致 | 建立命名规范并在评审时校验 |

---

## 15. 当前实现结论

当前框架已经完成首版落地，并与本设计文档保持一致，已具备：

- 通用 UI 自动化项目骨架
- 配置管理能力
- 页面对象模型
- YAML 数据驱动能力
- Jenkins 集成入口
- 多浏览器与并发扩展基础
- 失败截图 / Trace / 视频取证能力

当前示例用例已覆盖 OrangeHRM 登录主链路，可作为后续业务模块扩展的稳定基线。
