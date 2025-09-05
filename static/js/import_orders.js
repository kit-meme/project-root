async function importOrders() {
  const start = document.getElementById('importStart').value;
  const end = document.getElementById('importEnd').value;

  if (!start || !end) {
    alert("请选择开始和结束日期！");
    return;
  }

  const res = await fetch('/api/orders/import', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({start, end})
  });

  const data = await res.json();
  if (data.success) {
    alert(`✅ 已导入 ${data.imported.length} 条订单`);
    document.querySelector('#importModal .btn-close').click();
    loadOrders();  // 重新加载订单
  } else {
    alert("❌ 导入失败：" + (data.error || '未知错误'));
  }
}

// 可选：加载订单函数放这里
async function loadOrders() {
  // 拉所有数据，只保留“待处理”
  const res = await fetch('/api/orders');
  let data = await res.json();
  data = data.filter(o => o.status === '待处理');

  // 1）订单号模糊
  const fid    = document.getElementById('filterId')?.value.trim();
  if (fid) data = data.filter(o => o.id.toString().includes(fid));

  // 2）日期区间
  const fstart = document.getElementById('filterStart')?.value;  // YYYY-MM-DD
  const fend   = document.getElementById('filterEnd')?.value;    // YYYY-MM-DD
  if (fstart || fend) {
    // 设好边界：开始当日 00:00:00，截止当日 23:59:59
    const startDt = fstart
      ? new Date(fstart + 'T00:00:00')
      : new Date(0);                  // 未填开始就用最早
    const endDt   = fend
      ? new Date(fend   + 'T23:59:59')
      : new Date();                   // 未填截止就用现在

    data = data.filter(o => {
      // 把后台的 "YYYY-MM-DD hh:mm:ss" → ISO "YYYY-MM-DDThh:mm:ss"
      const dt = new Date((o.date || '').replace(' ', 'T'));
      return dt >= startDt && dt <= endDt;
    });
  }

  // 3）渲染
  const tbody = document.getElementById('ordersBody');
  if (!data.length) {
    tbody.innerHTML = '<tr><td colspan="4">暂无符合条件的订单</td></tr>';
    return;
  }
  tbody.innerHTML = data.map(o => `
    <tr data-order-no="${o.id}">
      <td>${o.id}</td>
      <td>${o.date}</td>
      <td><span class="badge bg-warning text-dark">${o.status}</span></td>
      <td>
        <button class="btn btn-sm btn-success take-btn">接取</button>
      </td>
    </tr>
  `).join('');
}
document.getElementById('ordersBody')
        .addEventListener('click', e => {
  const btn = e.target.closest('button.take-btn');
  if (!btn) return;
  const row     = btn.closest('tr');
  const orderNo = row.dataset.orderNo;
  take(orderNo, row);
});

async function take(id) {
  await fetch('/api/orders/take', {
    method: 'POST',
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify({order_id: id})
  });
  await loadOrders();
}

document.addEventListener('DOMContentLoaded', () => {
  document.getElementById('btnSearch')?.addEventListener('click', loadOrders);
  loadOrders();
});