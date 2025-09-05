document.addEventListener('DOMContentLoaded', () => {
  // 找到每个可折叠的父菜单
  document
    .querySelectorAll('#sidebarMenu .has-treeview > .nav-link[data-bs-toggle="collapse"]')
    .forEach(link => {
      const target = document.querySelector(link.getAttribute('data-bs-target'));
      if (!target) return;

      // 展开完成时给 <li> 加上 menu-open
      target.addEventListener('shown.bs.collapse', () => {
        link.parentElement.classList.add('menu-open');
      });
      // 收起完成时移除 menu-open
      target.addEventListener('hidden.bs.collapse', () => {
        link.parentElement.classList.remove('menu-open');
      });
    });
});
