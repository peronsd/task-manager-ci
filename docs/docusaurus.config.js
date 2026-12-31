const pages = new URL(process.env.PAGES_URL || 'http://localhost:3000/');
const baseUrl = pages.pathname.endsWith('/') ? pages.pathname : pages.pathname + '/';

module.exports = {
  title: 'Task Manager API',
  tagline: 'FastAPI | GitHub Actions',
  url: pages.origin,
  baseUrl,
  trailingSlash: true,
  onBrokenLinks: 'throw',
  i18n: {defaultLocale: 'ru', locales: ['ru']},
  presets: [
    ['classic', {
      docs: {routeBasePath: '/', sidebarPath: require.resolve('./sidebars.js')},
      blog: false,
      theme: {customCss: require.resolve('./src/css/custom.css')}
    }]
  ],
  themeConfig: {
    navbar: {
      title: 'Task Manager',
      items: [
        {to: '/', label: 'Начало', position: 'left'},
        {to: '/api', label: 'API', position: 'left'},
        {to: '/pipeline', label: 'CI/CD', position: 'left'},
        ...(process.env.GITHUB_REPOSITORY ? [
          {href: `https://github.com/${process.env.GITHUB_REPOSITORY}`, label: 'GitHub', position: 'right'}
        ] : [])
      ]
    },
    footer: {style: 'dark', copyright: 'Task Manager · учебный проект CI/CD'}
  }
};
