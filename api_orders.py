import re
import json
import requests
import click
from datetime import datetime
from flask.cli import with_appcontext
from models import db, Order, OrderItem




def parse_plate_type_name(name: str):
    """
    从 '盘片直径2.0米,桶径1.12米,桶长0.9米' 中提取三个尺寸（单位：mm）。
    """
    pattern = r"盘片直径([\d.]+)米,桶径([\d.]+)米,桶长([\d.]+)米"
    match = re.match(pattern, name or "")
    if not match:
        return None
    return {
        "disc_diameter": float(match.group(1)) ,
        "barrel_diameter": float(match.group(2)) ,
        "barrel_length": float(match.group(3))
    }

@click.command('import_api_orders')
@click.option('--order-id',       help='测试环境：指定 id 参数',       default=None)
@click.option('--lease-order-id', help='测试环境：指定 leaseOrderId', default=None)
@click.option('--start',          help='查询起始日期 (YYYY-MM-DD)',    default='2025-05-01')
@click.option('--end',            help='查询结束日期 (YYYY-MM-DD)',    default='2025-06-01')
@with_appcontext
def import_api_orders(order_id, lease_order_id, start, end):
    """
    从远端 API 拉取订单，并导入本地 Order/OrderItem 表。
    默认只拉取 start~end 区间内的数据，可选传 --order-id/--lease-order-id 测试。
    """

    # 测试时方便多次测试，实际使用时建议删掉，导致每次导入订单时会删除之前已有的订单信息
    OrderItem.query.delete()
    Order.query.delete()
    db.session.commit()
    print("🗑️ 已清空所有 Order 和 OrderItem 数据")

    # 1. 准备请求
    url = "https://api.zjppkj.com/ppkj/getCommonNoticeOrder"
    headers = {"accept": "*/*", "Content-Type": "application/json"}
    payload = {"startTime": start, "endTime": end}
    if order_id:
        payload["id"] = str(order_id)
    if lease_order_id:
        payload["leaseOrderId"] = str(lease_order_id)

    # 2. 发送请求
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=10)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"❌ 拉取远程订单失败：{e}")
        return

    result = resp.json()
    print("DEBUG payload:", json.dumps(result, ensure_ascii=False, indent=2))

    # 3. 业务码检查（200 视为成功）
    if result.get("code") != 200:
        print(f"❌ API 返回错误：{result.get('msg')} (code={result.get('code')})")
        return
    data = result.get("data")
    if not data:
        print("⚠️ 查询结果为空，无需导入")
        return

    # 4. 规范化订单列表
    if isinstance(data, dict) and "detailList" in data:
        orders = [data]
    elif isinstance(data, list):
        orders = data
    else:
        print("❌ 未识别的返回格式，跳过")
        return

    # 5. 遍历导入
    dt_start = datetime.strptime(start, "%Y-%m-%d").date()
    dt_end   = datetime.strptime(end,   "%Y-%m-%d").date()
    for obj in orders:
        ds = obj.get("deliveryDate", "")
        try:
            order_dt = datetime.strptime(ds, "%Y-%m-%d").date()
        except ValueError:
            print(f"❌ 无法解析 deliveryDate: {ds!r}，跳过")
            continue
        if not (dt_start <= order_dt <= dt_end):
            print(f"⚠️ 订单 {obj.get('orderId')} 日期 {order_dt} 超出范围，跳过")
            continue

        raw_id = obj.get("orderId") or obj.get("leaseOrderId") or "0"
        oid = f"{int(raw_id):d}"  # 或者 f"{int(raw_id):03d}"
        # —— 修改结束 ——

        if Order.query.get(oid):
            print(f"⚠️ 订单 {oid} 已存在，跳过")
            continue

        o = Order(id=oid, created_at=order_dt, status="待处理")
        db.session.add(o)

        # 写 OrderItem
        for d in obj.get("detailList", []):
            parsed = parse_plate_type_name(d.get("plateTypeName"))
            if not parsed:
                print(f"❌ 无法解析 plateTypeName：{d.get('plateTypeName')}")
                continue
            oi = OrderItem(order_id        = oid,
                           disc_diameter   = parsed["disc_diameter"],
                           barrel_diameter = parsed["barrel_diameter"],
                           barrel_length   = parsed["barrel_length"],
                           quantity        = d.get("quantity", 1))
            db.session.add(oi)

        db.session.commit()
        print(f"✅ 已导入订单 {oid}")


def fetch_orders_from_api(start='2025-05-01', end='2025-06-01', order_id=None, lease_order_id=None):
    """
    从远程 API 拉取订单，写入数据库，返回成功导入的订单号列表。
    """
    imported = []

    url = "https://api.zjppkj.com/ppkj/getCommonNoticeOrder"
    headers = {"accept": "*/*", "Content-Type": "application/json"}
    payload = {"startTime": start, "endTime": end}
    if order_id:
        payload["id"] = str(order_id)
    if lease_order_id:
        payload["leaseOrderId"] = str(lease_order_id)

    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=10)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"❌ 拉取远程订单失败：{e}")
        return []

    result = resp.json()
    data = result.get("data")
    if not data or result.get("code") != 200:
        return []

    orders = [data] if isinstance(data, dict) else data

    for obj in orders:
        ds = obj.get("deliveryDate", "")
        try:
            order_dt = datetime.strptime(ds, "%Y-%m-%d").date()
        except ValueError:
            continue

        raw_id = obj.get("orderId") or obj.get("leaseOrderId") or "0"
        oid = f"{int(raw_id)}"
        if Order.query.get(oid):
            continue

        o = Order(id=oid, created_at=order_dt, status="待处理")
        db.session.add(o)

        for d in obj.get("detailList", []):
            parsed = parse_plate_type_name(d.get("plateTypeName"))
            if not parsed:
                continue
            oi = OrderItem(
                order_id=oid,
                disc_diameter=parsed["disc_diameter"],
                barrel_diameter=parsed["barrel_diameter"],
                barrel_length=parsed["barrel_length"],
                quantity=d.get("quantity", 1)
            )
            db.session.add(oi)

        db.session.commit()
        imported.append(oid)

    return imported
