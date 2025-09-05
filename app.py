import os,json
from collections import Counter
from functools import wraps
from flask import (
    Flask, render_template, request,
    redirect, url_for, session,
    flash, jsonify,current_app
)
from api_orders import fetch_orders_from_api
# —— 导入 ORM 模型 ——
from models import (
    db, User, Cable, Vehicle,
    Order, OrderItem,
    ProcessingResult
)
# —— 导入算法包 ——
from algorithm.utils import draw_vehicle_with_reels
from algorithm.main import run_genetic_algorithm

# —— 辅助：将 Order 对象转为字典 ——
def order_to_dict(o: Order) -> dict:
    from models import Cable
    def match_model(item):
        c = Cable.query.filter_by(
            disc_diameter=item.disc_diameter,
            barrel_diameter=item.barrel_diameter,
            barrel_length=item.barrel_length
        ).first()
        return c.model if c else '未知型号'

    return {
        'id': o.id,
        'date': o.created_at.date().isoformat(),
        'status': o.status,
        'cable_models': [match_model(item) for item in o.items],
        'cost': o.processing.details.get('total_cost', 0) if o.processing else 0
    }

app = Flask(__name__)
app.secret_key = '请换成安全的随机字符串'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cables.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
with app.app_context():
    db.create_all()

# —— 登录保护装饰器 ——
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

# —— 首页 ——
@app.route('/')
def index():
    return redirect(url_for('login'))

# —— 注册 ——
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        u = request.form['username'].strip()
        p = request.form['password']
        if User.query.filter_by(username=u).first():
            flash('用户名已存在', 'danger')
        else:
            user = User(username=u)
            user.set_password(p)
            db.session.add(user)
            db.session.commit()
            flash('注册成功，请登录', 'success')
            return redirect(url_for('login'))
    return render_template('register.html', active='register')

# —— 登录 ——
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = request.form['username'].strip()
        p = request.form['password']
        user = User.query.filter_by(username=u).first()
        if user and user.check_password(p):
            session.clear()
            session['user_id'] = user.id
            flash('登录成功', 'success')
            return redirect(url_for('welcome'))
        flash('用户名或密码错误', 'danger')
    return render_template('login.html', active='login')

# —— 登出 ——
@app.route('/logout')
def logout():
    session.clear()
    flash('已退出登录', 'info')
    return redirect(url_for('login'))


@app.route('/welcome')
@login_required
def welcome():
    return render_template('welcome.html')

# —— 盘具管理 ——
@app.route('/cables')
@login_required
def cables():
    items = Cable.query.all()
    return render_template('cables.html', cables=items, active='cables')

@app.route('/cables/add', methods=['POST'])
@login_required
def add_cable():
    f = request.form
    c = Cable(
        model=f['model'],
        disc_diameter=float(f['disc_diameter']),
        barrel_diameter=float(f['barrel_diameter']),
        barrel_length=float(f['barrel_length'])
    )
    db.session.add(c)
    db.session.commit()
    flash('新增盘具成功', 'success')
    return redirect(url_for('cables'))

@app.route('/cables/edit/<int:cable_id>', methods=['POST'])
@login_required
def edit_cable(cable_id):
    c = Cable.query.get_or_404(cable_id)
    f = request.form
    c.model           = f['model']
    c.disc_diameter   = float(f['disc_diameter'])
    c.barrel_diameter = float(f['barrel_diameter'])
    c.barrel_length   = float(f['barrel_length'])
    db.session.commit()
    flash('盘具更新成功', 'success')
    return redirect(url_for('cables'))

@app.route('/cables/delete/<int:cable_id>', methods=['POST'])
@login_required
def delete_cable(cable_id):
    c = Cable.query.get_or_404(cable_id)
    db.session.delete(c)
    db.session.commit()
    flash('删除盘具成功', 'success')
    return redirect(url_for('cables'))

# —— 车辆管理 —— #
@app.route('/vehicles')
@login_required
def vehicles():
    items = Vehicle.query.all()
    return render_template('vehicles.html', vehicles=items, active='vehicles')

@app.route('/vehicles/add', methods=['POST'])
@login_required
def add_vehicle():
    f = request.form
    v = Vehicle(
        model = f['model'],
        length= float(f['length']),
        width = float(f['width']),
        height= float(f['height']),
        cost  = float(f['cost'])
    )
    db.session.add(v)
    db.session.commit()
    flash('新增车辆成功', 'success')
    return redirect(url_for('vehicles'))

@app.route('/vehicles/edit/<int:vehicle_id>', methods=['POST'])
@login_required
def edit_vehicle(vehicle_id):
    v = Vehicle.query.get_or_404(vehicle_id)
    f = request.form
    v.model  = f['model']
    v.length = float(f['length'])
    v.width  = float(f['width'])
    v.height = float(f['height'])
    v.cost   = float(f['cost'])
    db.session.commit()
    flash('车辆更新成功', 'success')
    return redirect(url_for('vehicles'))

@app.route('/vehicles/delete/<int:vehicle_id>', methods=['POST'])
@login_required
def delete_vehicle(vehicle_id):
    v = Vehicle.query.get_or_404(vehicle_id)
    db.session.delete(v)
    db.session.commit()
    flash('删除车辆成功', 'success')
    return redirect(url_for('vehicles'))
# —— 订单接取 / API ——
@app.route('/api/orders')
@login_required
def api_orders():
    orders = Order.query.order_by(Order.created_at.desc()).all()
    return jsonify([order_to_dict(o) for o in orders])

@app.route('/api/orders/take', methods=['POST'])
@login_required
def api_take_order():
    oid = request.json.get('order_id')
    o = Order.query.get_or_404(oid)
    if o.status != '待处理':
        return jsonify({'error': '订单不可接取'}), 400
    o.status = '已接取'
    db.session.commit()
    return jsonify({'success': True})

@app.route('/orders')
@login_required
def orders():
    return render_template('orders.html', active='orders')

@app.route('/api/orders/import', methods=['POST'])
@login_required
def api_import_orders():
    data = request.get_json()
    start = data.get('start', '2025-05-01')
    end = data.get('end', '2025-06-01')
    imported = fetch_orders_from_api(start=start, end=end)
    return jsonify({'success': True, 'imported': imported})
## —— 订单处理列表 —— #
@app.route('/orders/process')
@login_required
def process_list():
    taken = Order.query.filter_by(status='已接取') \
                       .order_by(Order.created_at.desc()).all()
    return render_template(
        'process_list.html',
        orders=[order_to_dict(o) for o in taken],
        active='process'
    )


# —— 单个订单处理 —— #
@app.route('/orders/process/<order_id>')
@login_required
def process_order(order_id):
    o = Order.query.get_or_404(order_id)

    # 拒绝未接取且无已处理记录的订单
    if o.status != '已接取' and not o.processing:
        flash('该订单不存在或未接取', 'warning')
        return redirect(url_for('process_list'))

    # —— 判断是否需要重新生成示意图（方案 A） —— #
    need_regen = False
    details    = {}
    if o.processing:
        details = o.processing.details or {}
        img_list = details.get('image_files', [])
        if not img_list:
            # 缓存里没有任何图片
            need_regen = True
        else:
            # 检查每个缓存路径对应的文件是否存在
            static_root = current_app.static_folder
            for rel in img_list:
                abs_path = os.path.join(static_root, rel)
                if not os.path.exists(abs_path):
                    need_regen = True
                    break
    else:
        # 从未处理过，必须生成
        need_regen = True

    if not need_regen:
        # —— 缓存分支：直接读缓存 —— #
        total_cost          = f"{details.get('total_cost', 0):.2f}"
        vehicle_type_counts = details.get('vehicle_type_counts', {})
        vid_to_category     = details.get('vid_to_category', {})
        sites               = details.get('sites', {})
        image_files         = details.get('image_files', [])
    else:
        # —— 重画分支：算法 + 生成 SVG —— #
        # 1) 统计盘具数量（同原逻辑）
        cables = Cable.query.all()
        param2model = {
            (c.disc_diameter, c.barrel_diameter, c.barrel_length): c.model
            for c in cables
        }
        counts = {i: 0 for i in range(1, 11)}
        for item in o.items:
            key = (item.disc_diameter, item.barrel_diameter, item.barrel_length)
            model = param2model.get(key)
            if not model:
                continue
            idx = int(model.split('-')[1])
            counts[idx] += item.quantity
        nums = [counts[i] for i in range(1, 11)]

        # 2) 算法调度
        result   = run_genetic_algorithm(nums, seed=42)
        ids      = result['ids']
        vehicles = result['vehicles']
        cost_val = result['total_cost']

        # 3) 各车型使用数量
        vehicle_categories  = [int(v.category) for v in vehicles]
        vehicle_type_counts = dict(Counter(vehicle_categories))

        # 4) 装载详情 sites/vid_to_category
        sites = {}
        vid_to_category = {}
        for v in vehicles:
            vid = str(v.id)
            vid_to_category[vid] = int(v.category)
            cats = sorted({ reel.category for reel in v.all_reels })
            sites[vid] = cats

        # 5) 生成并搬运 SVG
        static_root = current_app.static_folder
        base_result = os.path.join(static_root, 'result')
        order_dir   = os.path.join(base_result, order_id)
        os.makedirs(order_dir, exist_ok=True)

        image_files = []
        cwd = os.getcwd()
        for v in vehicles:
            os.chdir(static_root)
            draw_vehicle_with_reels(v, save_svg=True)
            os.chdir(cwd)

            fn  = f"vehicle_{v.id}_category_{v.category}.svg"
            src = os.path.join(base_result, fn)
            dst = os.path.join(order_dir, fn)
            if os.path.exists(src):
                os.replace(src, dst)

            rel = os.path.relpath(dst, static_root).replace(os.sep, '/')
            image_files.append(rel)

        # 6) 持久化（更新或新建 ProcessingResult）
        details = {
            'total_cost':           float(cost_val),
            'vehicle_type_counts':  vehicle_type_counts,
            'vid_to_category':      vid_to_category,
            'sites':                sites,
            'image_files':          image_files,
        }
        if o.processing:
            o.processing.details = details
        else:
            pr = ProcessingResult(order_id=o.id, details=details, diagram_path=None)
            db.session.add(pr)
        db.session.commit()

        total_cost = f"{details['total_cost']:.2f}"

    # 渲染页面
    return render_template(
        'order_process.html',
        order                = o,
        total_cost           = total_cost,
        vehicle_type_counts  = vehicle_type_counts,
        vid_to_category      = vid_to_category,
        sites                = sites,
        image_files          = image_files,
        active               = 'process'
    )


@app.route('/orders/archive/<order_id>', methods=['POST'])
@login_required
def archive_order(order_id):
    o = Order.query.get_or_404(order_id)

    if o.status != '已接取':
        flash('⚠️ 只有“已接取”的订单可以归档', 'warning')
        return redirect(url_for('process_order', order_id=order_id))

    o.status = '已处理'
    db.session.commit()
    flash('✅ 订单已归档（状态已更新为“已处理”）', 'success')
    return redirect(url_for('process_order', order_id=order_id))

# —— 历史订单 页面 ——
@app.route('/api/history')
@login_required
def api_history():
    processed = Order.query.filter_by(status='已处理')\
                           .order_by(Order.created_at.desc()).all()
    return jsonify([order_to_dict(o) for o in processed])

@app.route('/history')
@login_required
def history():
    return render_template('history.html', active='history')



if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)

