// Navigation functionality
export function initNavigation() {
  const navLinks = document.querySelectorAll('.nav-link');
  const pages = document.querySelectorAll('.page');

  navLinks.forEach(link => {
    link.addEventListener('click', (e) => {
      e.preventDefault();
      const targetPage = link.dataset.page;
      
      // Update active nav link
      navLinks.forEach(l => l.classList.remove('active'));
      link.classList.add('active');
      
      // Show target page
      pages.forEach(p => p.classList.remove('active'));
      const page = document.getElementById(`${targetPage}Page`);
      if (page) {
        page.classList.add('active');
      }
      
      // Load history data when switching to history page
      if (targetPage === 'history') {
        window.dispatchEvent(new Event('loadHistory'));
      }
    });
  });
}
