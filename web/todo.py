from flask import Flask, request, render_template_string, redirect

app = Flask(__name__)
todos = []  # 存储待办事项的列表

# 页面HTML（包含添加、删除、标记完成、筛选功能）
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Clean To-Do List</title>
    <!-- 引入 Bootstrap 美化样式（无需额外下载，在线加载） -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        /* 自定义样式，让页面更精致 */
        body {
            background-color: #f8f9fa;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 600px;
            margin: 50px auto;
            padding: 0 20px;
        }
        .todo-container {
            background: white;
            border-radius: 12px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.08);
            padding: 30px;
        }
        h1 {
            text-align: center;
            color: #2d3748;
            margin-bottom: 30px;
            font-weight: 600;
        }
        .todo-input-form {
            margin-bottom: 30px;
        }
        .form-control {
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            padding: 12px 18px;
            font-size: 16px;
            transition: border-color 0.3s;
        }
        .form-control:focus {
            border-color: #4f46e5;
            box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1);
            outline: none;
        }
        .btn-primary {
            background-color: #4f46e5;
            border-color: #4f46e5;
            border-radius: 8px;
            padding: 12px 24px;
            font-size: 16px;
            font-weight: 500;
        }
        .btn-primary:hover {
            background-color: #4338ca;
            border-color: #4338ca;
        }
        .filter-buttons {
            display: flex;
            justify-content: center;
            gap: 10px;
            margin-bottom: 25px;
        }
        .filter-btn {
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 14px;
            font-weight: 500;
            transition: all 0.3s;
        }
        .filter-btn.active {
            background-color: #4f46e5;
            color: white;
            border-color: #4f46e5;
        }
        .todo-list {
            list-style: none;
            padding: 0;
            margin: 0;
        }
        .todo-item {
            display: flex;
            align-items: center;
            padding: 15px;
            border-bottom: 1px solid #f1f5f9;
            transition: background-color 0.2s;
        }
        .todo-item:hover {
            background-color: #fafafa;
        }
        .todo-checkbox {
            width: 20px;
            height: 20px;
            cursor: pointer;
            accent-color: #4f46e5;
            margin-right: 15px;
        }
        .todo-text {
            flex: 1;
            font-size: 16px;
            color: #2d3748;
            transition: all 0.3s;
        }
        .todo-text.completed {
            text-decoration: line-through;
            color: #94a3b8;
            opacity: 0.8;
        }
        .delete-btn {
            color: #ef4444;
            background: transparent;
            border: none;
            font-size: 18px;
            cursor: pointer;
            opacity: 0.6;
            transition: opacity 0.2s;
        }
        .delete-btn:hover {
            opacity: 1;
        }
        .todo-footer {
            margin-top: 25px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 14px;
            color: #64748b;
        }
        .clear-btn {
            color: #64748b;
            background: transparent;
            border: none;
            cursor: pointer;
            transition: color 0.2s;
        }
        .clear-btn:hover {
            color: #ef4444;
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="todo-container">
        <h1>My To-Do List</h1>

        <!-- 添加待办表单 -->
        <form method="post" action="/add" class="todo-input-form d-flex gap-2">
            <input type="text" name="todo" class="form-control" placeholder="What needs to be done?" required>
            <button type="submit" class="btn btn-primary">Add</button>
        </form>

        <!-- 筛选按钮 -->
        <div class="filter-buttons">
            <a href="/?filter=all" class="btn btn-outline-secondary filter-btn {% if request.args.get('filter', 'all') == 'all' %}active{% endif %}">All</a>
            <a href="/?filter=active" class="btn btn-outline-secondary filter-btn {% if request.args.get('filter', 'all') == 'active' %}active{% endif %}">Active</a>
            <a href="/?filter=completed" class="btn btn-outline-secondary filter-btn {% if request.args.get('filter', 'all') == 'completed' %}active{% endif %}">Completed</a>
        </div>

        <!-- 待办列表 -->
        <ul class="todo-list">
            {% for todo, done in todos %}
                {% set idx = loop.index0 %}
                <li class="todo-item">
                    <form method="post" action="/toggle/{{idx}}" style="margin: 0; padding: 0;">
                        <input type="checkbox" class="todo-checkbox" onchange="this.form.submit()" {% if done %}checked{% endif %}>
                    </form>
                    <span class="todo-text {% if done %}completed{% endif %}">{{ todo }}</span>
                    <button type="button" class="delete-btn" onclick="window.location.href='/delete/{{idx}}'">×</button>
                </li>
            {% endfor %}
        </ul>

        <!-- 底部统计和清除按钮 -->
        <div class="todo-footer">
            <span>{{ active_count }} items left</span>
            {% if active_count < todos|length %}
                <a href="/clear-completed" class="clear-btn">Clear Completed</a>
            {% endif %}
        </div>
    </div>

    <!-- 引入 Bootstrap 脚本（优化交互） -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
"""

# 首页（展示待办+筛选）
@app.route('/')
def index():
    filter_type = request.args.get('filter', 'all')
    # 筛选逻辑
    if filter_type == 'active':
        filtered_todos = [(t, d) for t, d in todos if not d]
    elif filter_type == 'completed':
        filtered_todos = [(t, d) for t, d in todos if d]
    else:  # all
        filtered_todos = todos
    # 统计未完成数量
    active_count = sum(1 for t, d in todos if not d)
    return render_template_string(HTML, todos=filtered_todos, active_count=active_count)

# 添加待办
@app.route('/add', methods=['POST'])
def add_todo():
    todo_text = request.form.get('todo').strip()
    if todo_text:
        todos.append((todo_text, False))  # (待办文本, 是否完成)
    return redirect('/')

# 标记完成/取消
@app.route('/toggle/<int:idx>', methods=['POST'])
def toggle_todo(idx):
    if 0 <= idx < len(todos):
        todo_text, done = todos[idx]
        todos[idx] = (todo_text, not done)
    return redirect('/' + request.args.get('next', ''))

# 删除待办
@app.route('/delete/<int:idx>')
def delete_todo(idx):
    if 0 <= idx < len(todos):
        todos.pop(idx)
    return redirect('/')

# 清除所有已完成待办
@app.route('/clear-completed')
def clear_completed():
    global todos
    todos = [(t, d) for t, d in todos if not d]
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)