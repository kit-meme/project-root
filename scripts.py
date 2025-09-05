import random
from datetime import datetime
from models import db, Order, OrderItem, Cable
fake_orders = Order.query.filter(Order.id.like('ORD-%')).all()
for o in fake_orders:
    # 如果你不设置级联删除，最好先删订单项和处理结果
    if o.processing:
        db.session.delete(o.processing)
    for item in o.items:
        db.session.delete(item)
    db.session.delete(o)

db.session.commit()
print(f"已删除 {len(fake_orders)} 个测试订单")

def create_random_orders(n_orders=20,
                         max_items_per_order=8,
                         max_qty_per_item=10):
    """
    随机生成 n_orders 个订单，每个订单：
      - order.id 格式：ORD-YYYYMMDD-序号
      - created_at 为当前 UTC 时间
      - status 初始为 '待处理'
      - 随机挑选 1～max_items_per_order 种不同的 Cable
      - 每种 cable 随机数量 1～max_qty_per_item
    """
    cables = Cable.query.all()
    if not cables:
        print("❌ 请先往 Cable 表里插入盘具参数！")
        return

    today = datetime.utcnow().strftime('%Y%m%d')

    for i in range(1, n_orders + 1):
        oid = f"ORD-{today}-{i:03d}"
        if Order.query.get(oid):
            continue

        o = Order(id=oid,
                  created_at=datetime.utcnow(),
                  status='待处理')
        db.session.add(o)

        chosen = random.sample(cables, k=random.randint(1,
                                        min(max_items_per_order, len(cables))))
        for cab in chosen:
            qty = random.randint(1, max_qty_per_item)
            oi = OrderItem(order_id=oid,
                           disc_diameter=cab.disc_diameter,
                           barrel_diameter=cab.barrel_diameter,
                           barrel_length=cab.barrel_length,
                           quantity=qty)
            db.session.add(oi)

    db.session.commit()
    print(f"✅ 已生成 {n_orders} 个测试订单")
