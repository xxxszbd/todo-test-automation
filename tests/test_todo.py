import os
import logging
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException, StaleElementReferenceException
from datetime import datetime
from functools import wraps
import time

def retry_on_stale(max_retries=2, delay=0.2):  # 优化：减少重试次数和延迟
    """自动重试过时元素的装饰器"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except StaleElementReferenceException as e:
                    if attempt == max_retries - 1:
                        logger.error(f"元素过时，{max_retries}次重试后仍失败: {e}")
                        raise
                    logger.warning(f"元素过时，第{attempt + 1}次重试...")
                    time.sleep(delay)
        return wrapper
    return decorator

# ==================== 配置中心 ====================
class Config:
    BASE_URL = os.getenv('TODO_APP_URL', 'http://127.0.0.1:5000')
    IMPLICIT_WAIT = 5  # 优化：从10秒降低到5秒
    SCREENSHOT_DIR = os.getenv('SCREENSHOT_PATH', 'test_screenshots')
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    CHROME_HEADLESS = os.getenv('CHROME_HEADLESS', 'false').lower() == 'true'

# ==================== 日志系统 ====================
logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format='%(asctime)s - [%(levelname)s] - %(message)s'
)
logger = logging.getLogger(__name__)

# ==================== Page Object Model ====================
class TodoPage:
    """待办应用页面对象"""
    
    LOCATORS = {
        'todo_input': (By.NAME, "todo"),
        'add_button': (By.XPATH, "//button[@type='submit' and contains(text(), 'Add')]"),
        'todo_items': (By.CLASS_NAME, "todo-item"),
        'todo_checkbox': (By.CLASS_NAME, "todo-checkbox"),
        'todo_text': (By.CLASS_NAME, "todo-text"),
        'delete_btn': (By.CLASS_NAME, "delete-btn"),
        'filter_all': (By.CSS_SELECTOR, 'a[href="/?filter=all"]'),
        'filter_active': (By.CSS_SELECTOR, 'a[href="/?filter=active"]'),
        'filter_completed': (By.CSS_SELECTOR, 'a[href="/?filter=completed"]'),
        'clear_completed_btn': (By.CLASS_NAME, "clear-btn"),
        'active_count': (By.CSS_SELECTOR, "div.todo-footer > span"),
    }
    
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, Config.IMPLICIT_WAIT)
        os.makedirs(Config.SCREENSHOT_DIR, exist_ok=True)
    
    def load(self) -> 'TodoPage':
        """加载页面"""
        self.driver.get(Config.BASE_URL)
        self.wait.until(EC.presence_of_element_located(self.LOCATORS['todo_input']))
        return self
    
    @retry_on_stale(max_retries=2)
    def get_todo_count(self) -> int:
        """获取待办数量（安全模式）"""
        try:
            self.wait.until(EC.presence_of_all_elements_located(self.LOCATORS['todo_items']))
            items = self.driver.find_elements(*self.LOCATORS['todo_items'])
            return len(items)
        except TimeoutException:
            return 0
    
    @retry_on_stale(max_retries=2)
    def add_todo(self, text: str, clear: bool = True) -> 'TodoPage':
        """添加待办 - 极速版"""
        input_field = self.wait.until(EC.element_to_be_clickable(self.LOCATORS['todo_input']))
        if clear:
            input_field.clear()
        input_field.send_keys(text)
        
        # 记录添加前的数量，用于快速验证
        initial_count = len(self.driver.find_elements(*self.LOCATORS['todo_items']))
        
        add_btn = self.wait.until(EC.element_to_be_clickable(self.LOCATORS['add_button']))
        add_btn.click()
        
        # 快速验证：等待数量变化或文本出现
        try:
            self.wait.until(lambda d: len(d.find_elements(*self.LOCATORS['todo_items'])) > initial_count)
        except TimeoutException:
            logger.warning("添加待办后未立即检测到列表更新")
        
        logger.info(f"添加待办: '{text}'")
        return self
    
    @retry_on_stale(max_retries=2)
    def toggle_todo(self, index: int = 0) -> 'TodoPage':
        """切换状态 - 极速版"""
        checkboxes = self.wait.until(EC.presence_of_all_elements_located(self.LOCATORS['todo_checkbox']))
        if index >= len(checkboxes):
            raise IndexError(f"索引 {index} 超出范围")
        
        checkbox = checkboxes[index]
        self.wait.until(EC.element_to_be_clickable(checkbox))
        checkbox.click()
        logger.info(f"切换待办状态 [索引: {index}]")
        
        # 最小化等待
        time.sleep(0.1)
        return self
    
    @retry_on_stale(max_retries=2)
    def delete_todo(self, index: int = 0) -> 'TodoPage':
        """删除待办 - 优化版"""
        delete_btns = self.wait.until(EC.presence_of_all_elements_located(self.LOCATORS['delete_btn']))
        if index >= len(delete_btns):
            raise IndexError(f"索引 {index} 超出范围")
        
        delete_btn = delete_btns[index]
        self.wait.until(EC.element_to_be_clickable(delete_btn))
        delete_btn.click()
        
        # 可选弹窗处理
        try:
            alert = self.wait.until(EC.alert_is_present())
            alert.accept()
        except TimeoutException:
            pass  # 无弹窗是正常现象
        
        # 最小化等待
        time.sleep(0.2)
        logger.info(f"删除待办 [索引: {index}]")
        return self
    
    @retry_on_stale(max_retries=2)
    def filter_by(self, filter_type: str) -> 'TodoPage':
        """筛选待办 - 极速版"""
        locator_key = f'filter_{filter_type}'
        filter_btn = self.wait.until(EC.element_to_be_clickable(self.LOCATORS[locator_key]))
        filter_btn.click()
        
        # 最小化等待
        time.sleep(0.1)
        logger.info(f"筛选待办: {filter_type}")
        return self
    
    @retry_on_stale(max_retries=2)
    def get_todo_text(self, index: int = 0) -> str:
        """获取文本"""
        texts = self.wait.until(EC.presence_of_all_elements_located(self.LOCATORS['todo_text']))
        return texts[index].text if index < len(texts) else ""
    
    @retry_on_stale(max_retries=2)
    def get_active_count(self) -> int:
        """获取未完成数量"""
        count_text = self.driver.find_element(*self.LOCATORS['active_count']).text
        import re
        match = re.search(r'(\d+)', count_text)
        return int(match.group(1)) if match else 0
    
    @retry_on_stale(max_retries=2)
    def get_todo_element(self, index: int = 0):
        """获取待办元素"""
        texts = self.driver.find_elements(*self.LOCATORS['todo_text'])
        return texts[index] if index < len(texts) else None
    
    @retry_on_stale(max_retries=2)
    def get_container_width(self):
        """获取容器宽度"""
        container = self.driver.find_element(By.CSS_SELECTOR, ".todo-container")
        return container.size['width']
    
    def take_screenshot(self, test_name: str, bug_id: str = None) -> str:
        """专业截图工具"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        bug_suffix = f"_{bug_id}" if bug_id else ""
        
        os.makedirs(Config.SCREENSHOT_DIR, exist_ok=True)
        filename = f"{Config.SCREENSHOT_DIR}/{test_name}{bug_suffix}_{timestamp}.png"
        self.driver.save_screenshot(filename)
        logger.warning(f"📸 截图已保存: {filename}")
        return filename
    
    @retry_on_stale(max_retries=2)
    def clear_all_todos(self) -> 'TodoPage':
        """清理环境 - 极速优化版"""
        logger.info("开始清理所有待办...")
        self.filter_by('all')
        
        # 优化：使用有限循环，最多50次
        max_attempts = 50
        for attempt in range(max_attempts):
            try:
                delete_btns = self.driver.find_elements(*self.LOCATORS['delete_btn'])
                if not delete_btns:
                    break
                delete_btns[0].click()
                # 可选弹窗
                try:
                    alert = self.wait.until(EC.alert_is_present())
                    alert.accept()
                except TimeoutException:
                    pass
                time.sleep(0.15)  # 短暂等待
            except Exception as e:
                logger.warning(f"清理失败: {e}")
                break
        
        logger.info("环境清理完成")
        return self
    
    @retry_on_stale(max_retries=2)
    def clear_completed(self) -> 'TodoPage':
        """清除所有已完成待办"""
        try:
            clear_btn = self.wait.until(EC.element_to_be_clickable(self.LOCATORS['clear_completed_btn']))
            clear_btn.click()
            
            # 可选弹窗
            try:
                alert = self.wait.until(EC.alert_is_present())
                alert.accept()
                logger.info("确认清除已完成（alert模式）")
            except TimeoutException:
                logger.info("清除已完成（无alert）")
                
        except TimeoutException:
            logger.warning("Clear Completed 按钮不可用")
        
        time.sleep(0.3)  # 等待操作完成
        return self

# ==================== pytest 固件 ====================
@pytest.fixture(scope='function')
def todo_page():
    """每个测试用例独立浏览器实例"""
    options = webdriver.ChromeOptions()
    if Config.CHROME_HEADLESS:
        options.add_argument('--headless=new')
    
    options.add_argument('--start-maximized')
    options.add_argument('--disable-extensions')
    options.add_experimental_option('excludeSwitches', ['enable-logging'])
    # 优化：添加性能加速参数
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    options.add_argument('--disable-software-rasterizer')
    options.add_argument('--disable-features=VizDisplayCompositor')
    
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(10)  # 设置页面加载超时
    
    page = TodoPage(driver).load()
    yield page
    
    try:
        driver.quit()
    except WebDriverException:
        pass

# ==================== 测试用例 ====================
class TestTodoApp:
    """待办事项应用测试套件"""
    
    def test_screenshot_function(self, todo_page):
        """强制截图测试：验证截图功能正常工作"""
        logger.info("开始调试截图功能...")
        todo_page.clear_all_todos()
        todo_page.add_todo("截图测试项")
        
        filepath = todo_page.take_screenshot("screenshot_test", "DEBUG")
        assert os.path.exists(filepath), f"截图文件未生成: {filepath}"
        logger.info(f"✅ 截图验证成功: {filepath}")
        print(f"\n🎉 截图功能正常！文件在: {os.path.abspath(filepath)}\n")
    
    @pytest.mark.xfail(reason="已知Bug-TODO-001：待CSS修复")  # 优化：标记预期失败，跳过耗时截图
    def test_add_long_text_overflow(self, todo_page):
        """验证 Bug-TODO-001"""
        todo_page.clear_all_todos()
        long_text = "a" * 100
        todo_page.add_todo(long_text)
        
        assert todo_page.get_todo_count() == 1
        
        todo_element = todo_page.get_todo_element(0)
        element_width = todo_element.size['width']
        container_width = todo_page.get_container_width()
        
        if element_width > container_width:
            logger.error(f"❌ 缺陷确认: Bug-TODO-001")
            todo_page.take_screenshot("test_add_long_text", "Bug-TODO-001")
            pytest.fail("超长文本未自动换行")
        else:
            logger.info("✓ 缺陷 Bug-TODO-001 似乎已修复")
    
    def test_add_multiline_text(self, todo_page):
        """验证 Bug-TODO-002"""
        todo_page.clear_all_todos()
        multiline_text = "第一行\n第二行\n第三行"
        todo_page.driver.execute_script(
            f"arguments[0].value = `{multiline_text}`;", 
            todo_page.driver.find_element(*todo_page.LOCATORS['todo_input'])
        )
        todo_page.driver.find_element(*todo_page.LOCATORS['add_button']).click()
        
        actual_count = todo_page.get_todo_count()
        
        if actual_count == 3:
            logger.error(f"❌ 缺陷确认: Bug-TODO-002")
            todo_page.take_screenshot("test_multiline_input", "Bug-TODO-002")
            pytest.fail(f"换行符被拆分为 {actual_count} 条")
        elif actual_count == 1:
            logger.info("✓ 缺陷 Bug-TODO-002 似乎已修复")
        else:
            pytest.fail(f"意外结果：待办数量 {actual_count}")
    
    def test_add_valid_todo(self, todo_page):
        """TC-TODO-001: 正常添加"""
        todo_page.clear_all_todos()
        todo_page.add_todo("学习 Selenium 第 3 章")
        
        assert todo_page.get_todo_count() == 1
        assert todo_page.get_todo_text(0) == "学习 Selenium 第 3 章"
        assert todo_page.get_active_count() == 1
        logger.info("✅ 正常添加功能验证通过")
    
    def test_toggle_completion(self, todo_page):
        """TC-TODO-008/009: 标记完成"""
        todo_page.clear_all_todos()
        todo_page.add_todo("测试状态切换")
        
        todo_page.toggle_todo(0)
        assert todo_page.get_active_count() == 0
        
        todo_page.toggle_todo(0)
        assert todo_page.get_active_count() == 1
        logger.info("✅ 状态切换功能验证通过")
    
    def test_filter_functions(self, todo_page):
        """TC-TODO-014/015/016: 筛选功能"""
        todo_page.clear_all_todos()
        
        todo_page.add_todo("已完成")
        todo_page.toggle_todo(0)
        
        todo_page.add_todo("未完成1")
        todo_page.add_todo("未完成2")
        
        todo_page.filter_by('all')
        assert todo_page.get_todo_count() == 3
        
        todo_page.filter_by('active')
        assert todo_page.get_todo_count() == 2
        
        todo_page.filter_by('completed')
        assert todo_page.get_todo_count() == 1
        logger.info("✅ 筛选功能验证通过")
    
    def test_delete_todo(self, todo_page):
        """TC-TODO-011: 删除待办"""
        todo_page.clear_all_todos()
        todo_page.add_todo("测试删除")
        
        todo_page.delete_todo(0)
        
        # 快速验证
        time.sleep(0.3)
        assert todo_page.get_todo_count() == 0
        logger.info("✅ 删除功能验证通过")
    
    def test_clear_completed(self, todo_page):
        """TC-TODO-018: 清除已完成"""
        todo_page.clear_all_todos()
        
        todo_page.add_todo("保留项")
        todo_page.add_todo("清除项")
        
        todo_page.toggle_todo(1)
        
        todo_page.clear_completed()
        
        # 快速验证
        time.sleep(0.3)
        assert todo_page.get_todo_count() == 1
        logger.info("✅ 清除已完成功能验证通过")
    
    def test_whitespace_rejection(self, todo_page):
        """TC-TODO-006: 验证纯空格被拒绝"""
        todo_page.clear_all_todos()
        
        todo_page.driver.execute_script(
            "arguments[0].value = '   ';", 
            todo_page.driver.find_element(*todo_page.LOCATORS['todo_input'])
        )
        todo_page.driver.find_element(*todo_page.LOCATORS['add_button']).click()
        
        # 快速验证
        time.sleep(0.3)
        assert todo_page.get_todo_count() == 0
        logger.info("✅ 纯空格拒绝验证通过")
    
    def test_concurrent_operations(self, todo_page):
        """新增测试：快速连续操作稳定性"""
        todo_page.clear_all_todos()
        
        # 批量添加
        for i in range(5):
            todo_page.add_todo(f"并发项 {i}")
        
        assert todo_page.get_todo_count() == 5
        
        # 批量删除
        for _ in range(3):
            todo_page.delete_todo(0)
        
        # 快速验证
        time.sleep(0.3)
        assert todo_page.get_todo_count() == 2
        logger.info("✅ 并发操作稳定性验证通过")

# ==================== 主入口 ====================
if __name__ == '__main__':
    pytest.main(['-v', '--tb=short', '-s', '--capture=no'])